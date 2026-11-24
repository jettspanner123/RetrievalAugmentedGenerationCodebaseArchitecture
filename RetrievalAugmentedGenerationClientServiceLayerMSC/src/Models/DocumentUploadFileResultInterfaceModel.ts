import type DocumentUploadFileStatusEnumModel from './DocumentUploadFileStatusEnumModel';
import type IngestedDocumentInterfaceModel from './IngestedDocumentInterfaceModel';

// Mirrors the backend's UploadFileResultDTO - one `fileComplete` SSE frame
// from a batch upload stream (see
// contracts/document-ingestion-batch-stream-api.md).
export default interface DocumentUploadFileResultInterfaceModel {
  fileIndex: number;
  fileName: string;
  status: DocumentUploadFileStatusEnumModel;
  document: IngestedDocumentInterfaceModel | null;
  chunksCreated: number;
  errorMessage: string | null;
}
