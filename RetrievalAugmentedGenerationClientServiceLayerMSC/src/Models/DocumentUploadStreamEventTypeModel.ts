import type DocumentUploadBatchSummaryInterfaceModel from './DocumentUploadBatchSummaryInterfaceModel';
import type DocumentUploadFileResultInterfaceModel from './DocumentUploadFileResultInterfaceModel';
import type DocumentUploadProgressEventInterfaceModel from './DocumentUploadProgressEventInterfaceModel';

// One parsed frame from a batch upload's SSE stream, discriminated by which
// of the three event kinds it is (see
// contracts/document-ingestion-batch-stream-api.md).
export type DocumentUploadStreamEventTypeModel =
  | { kind: 'progress'; event: DocumentUploadProgressEventInterfaceModel }
  | { kind: 'fileComplete'; event: DocumentUploadFileResultInterfaceModel }
  | { kind: 'batchComplete'; event: DocumentUploadBatchSummaryInterfaceModel };
