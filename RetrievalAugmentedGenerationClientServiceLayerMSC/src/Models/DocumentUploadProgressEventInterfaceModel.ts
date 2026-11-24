import type DocumentUploadStageEnumModel from './DocumentUploadStageEnumModel';

// Mirrors the backend's UploadProgressEventDTO - one `progress` SSE frame
// from a batch upload stream (see
// contracts/document-ingestion-batch-stream-api.md).
export default interface DocumentUploadProgressEventInterfaceModel {
  fileIndex: number;
  fileName: string;
  stage: DocumentUploadStageEnumModel;
  currentChunk: number | null;
  totalChunks: number | null;
}
