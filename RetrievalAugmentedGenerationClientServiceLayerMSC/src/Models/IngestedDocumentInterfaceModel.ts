// Mirrors the backend's IngestedDocumentDTO - one document already indexed
// in the knowledge base, as returned by GetDocuments and by each batch
// upload's fileComplete event (see KnowledgeBaseManagerComponent).
export default interface IngestedDocumentInterfaceModel {
  id: string;
  fileName: string;
  fileExtension: string;
  fileSize: number;
  mimeType: string;
  contentHash: string;
  status: string;
  storagePath: string | null;
  chunkCount: number;
  createdAt: string;
}
