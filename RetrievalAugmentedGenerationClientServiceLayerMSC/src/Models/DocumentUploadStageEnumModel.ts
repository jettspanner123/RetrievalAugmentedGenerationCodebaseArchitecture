// Mirrors the backend's UploadStageLiteral - one file's current ingestion
// stage within a batch upload, as reported by the batch stream's `progress`
// events (see contracts/document-ingestion-batch-stream-api.md). `Queued` is
// a frontend-only default for a row that has no event yet - the backend
// never emits it.
enum DocumentUploadStageEnumModel {
  Queued = 'Queued',
  Uploading = 'Uploading',
  Parsing = 'Parsing',
  Chunking = 'Chunking',
  Embedding = 'Embedding',
  Saving = 'Saving',
}

export default DocumentUploadStageEnumModel;
