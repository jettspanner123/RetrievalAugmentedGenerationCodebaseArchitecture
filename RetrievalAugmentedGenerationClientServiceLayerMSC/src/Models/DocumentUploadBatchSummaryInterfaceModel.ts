// Mirrors the backend's BatchUploadSummaryDTO - the final `batchComplete`
// SSE frame from a batch upload stream (see
// contracts/document-ingestion-batch-stream-api.md).
export default interface DocumentUploadBatchSummaryInterfaceModel {
  totalFiles: number;
  succeededCount: number;
  duplicateCount: number;
  failedCount: number;
}
