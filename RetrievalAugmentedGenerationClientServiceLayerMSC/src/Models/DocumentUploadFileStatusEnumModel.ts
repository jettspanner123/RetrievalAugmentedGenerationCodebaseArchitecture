// Mirrors the backend's UploadFileResultDTO.Status literal - one file's
// terminal outcome within a batch upload (see
// contracts/document-ingestion-batch-stream-api.md's `fileComplete` event).
enum DocumentUploadFileStatusEnumModel {
  Completed = 'Completed',
  Duplicate = 'Duplicate',
  Failed = 'Failed',
}

export default DocumentUploadFileStatusEnumModel;
