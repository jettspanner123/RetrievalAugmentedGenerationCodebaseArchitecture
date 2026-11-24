import ApplicationNetworkAPICON from '../../../Constants/ApplicationNetworkAPICON';
import DocumentUploadFileStatusEnumModel from '../../../Models/DocumentUploadFileStatusEnumModel';
import DocumentUploadStageEnumModel from '../../../Models/DocumentUploadStageEnumModel';
import type DocumentUploadBatchSummaryInterfaceModel from '../../../Models/DocumentUploadBatchSummaryInterfaceModel';
import type DocumentUploadFileResultInterfaceModel from '../../../Models/DocumentUploadFileResultInterfaceModel';
import type DocumentUploadProgressEventInterfaceModel from '../../../Models/DocumentUploadProgressEventInterfaceModel';
import type { DocumentUploadStreamEventTypeModel } from '../../../Models/DocumentUploadStreamEventTypeModel';
import type IngestedDocumentInterfaceModel from '../../../Models/IngestedDocumentInterfaceModel';
import ServerSentEventParserUtility from '../../../Utilities/ServerSentEventParserUtility';

// Shape of the project-wide APIResponse<T> envelope every Orchestrator
// endpoint returns (CODING-RULES.md §12) - Data is only present on success.
interface ApiResponseEnvelope<T> {
  Status: boolean;
  Message: string;
  Data: T | null;
  Errors: string[];
}

interface IngestedDocumentWireModel {
  Id: string;
  FileName: string;
  FileExtension: string;
  FileSize: number;
  MimeType: string;
  ContentHash: string;
  Status: string;
  StoragePath: string | null;
  ChunkCount: number;
  CreatedAt: string;
}

interface UploadProgressEventWireModel {
  FileIndex: number;
  FileName: string;
  Stage: string;
  CurrentChunk: number | null;
  TotalChunks: number | null;
}

interface UploadFileResultWireModel {
  FileIndex: number;
  FileName: string;
  Status: string;
  Document: IngestedDocumentWireModel | null;
  ChunksCreated: number;
  ErrorMessage: string | null;
}

interface BatchUploadSummaryWireModel {
  TotalFiles: number;
  SucceededCount: number;
  DuplicateCount: number;
  FailedCount: number;
}

export default class DocumentIngestionService {
  public static current: DocumentIngestionService = new DocumentIngestionService();

  public async getDocuments(): Promise<IngestedDocumentInterfaceModel[]> {
    const response = await fetch(
      `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/DocumentIngestion/GetDocuments`
    );

    const documents = await this.unwrapResponse<IngestedDocumentWireModel[]>(response);

    return documents.map((document) => this.mapWireDocument(document));
  }

  // Uploads a batch of files via a single multipart request and yields one
  // DocumentUploadStreamEventTypeModel per SSE frame as the backend streams
  // them (see contracts/document-ingestion-batch-stream-api.md). A
  // whole-request validation failure (e.g. zero files) comes back as the
  // normal JSON APIResponse envelope instead of a stream - detected via
  // Content-Type rather than HTTP status, since every endpoint in this
  // project returns 200 regardless of its Status:true/false body (see
  // APIResponse.Succeeded/Failed's own statusCode parameter, which is
  // unused at the HTTP level).
  public async *uploadDocumentsBatchStream(
    files: File[]
  ): AsyncGenerator<DocumentUploadStreamEventTypeModel> {
    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));

    const response = await fetch(
      `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/DocumentIngestion/UploadDocumentsBatchStream`,
      { method: 'POST', body: formData }
    );

    const contentType = response.headers.get('content-type') ?? '';
    if (!contentType.includes('text/event-stream')) {
      const envelope = (await response.json()) as ApiResponseEnvelope<null>;
      throw new Error(envelope.Message || 'Batch upload request failed.');
    }

    for await (const frame of ServerSentEventParserUtility.current.parseStream(response)) {
      if (frame.data === '[DONE]') break;

      if (frame.event === 'progress') {
        const wire = JSON.parse(frame.data) as UploadProgressEventWireModel;
        yield { kind: 'progress', event: this.mapProgressEvent(wire) };
      } else if (frame.event === 'fileComplete') {
        const wire = JSON.parse(frame.data) as UploadFileResultWireModel;
        yield { kind: 'fileComplete', event: this.mapFileResult(wire) };
      } else if (frame.event === 'batchComplete') {
        const wire = JSON.parse(frame.data) as BatchUploadSummaryWireModel;
        yield { kind: 'batchComplete', event: this.mapBatchSummary(wire) };
      }
    }
  }

  private mapProgressEvent(
    wire: UploadProgressEventWireModel
  ): DocumentUploadProgressEventInterfaceModel {
    return {
      fileIndex: wire.FileIndex,
      fileName: wire.FileName,
      stage: wire.Stage as DocumentUploadStageEnumModel,
      currentChunk: wire.CurrentChunk,
      totalChunks: wire.TotalChunks,
    };
  }

  private mapFileResult(wire: UploadFileResultWireModel): DocumentUploadFileResultInterfaceModel {
    return {
      fileIndex: wire.FileIndex,
      fileName: wire.FileName,
      status: wire.Status as DocumentUploadFileStatusEnumModel,
      document: wire.Document ? this.mapWireDocument(wire.Document) : null,
      chunksCreated: wire.ChunksCreated,
      errorMessage: wire.ErrorMessage,
    };
  }

  private mapBatchSummary(
    wire: BatchUploadSummaryWireModel
  ): DocumentUploadBatchSummaryInterfaceModel {
    return {
      totalFiles: wire.TotalFiles,
      succeededCount: wire.SucceededCount,
      duplicateCount: wire.DuplicateCount,
      failedCount: wire.FailedCount,
    };
  }

  private mapWireDocument(document: IngestedDocumentWireModel): IngestedDocumentInterfaceModel {
    return {
      id: document.Id,
      fileName: document.FileName,
      fileExtension: document.FileExtension,
      fileSize: document.FileSize,
      mimeType: document.MimeType,
      contentHash: document.ContentHash,
      status: document.Status,
      storagePath: document.StoragePath,
      chunkCount: document.ChunkCount,
      createdAt: document.CreatedAt,
    };
  }

  // Unwraps the APIResponse<T> envelope - throws an Error (built from the
  // envelope's own Message/Errors) on either an HTTP-level failure or a
  // Status:false business-logic failure (see KnowledgeBaseQueryService.ts's
  // own identical helper).
  private async unwrapResponse<T>(response: Response): Promise<T> {
    const envelope = (await response.json()) as ApiResponseEnvelope<T>;

    if (!response.ok || !envelope.Status || envelope.Data === null) {
      const detail = envelope.Errors?.length > 0 ? ` (${envelope.Errors.join(', ')})` : '';
      throw new Error(`${envelope.Message || 'Request failed.'}${detail}`);
    }

    return envelope.Data;
  }
}
