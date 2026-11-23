// Mirrors the backend's CitationDTO - one referenced document chunk backing
// part of an assistant's answer, rendered in the citations footer under the
// message (see KnowledgeAssistantScreenController).
export default interface ChatCitationInterfaceModel {
  documentId: string;
  documentName: string;
  storagePath: string | null;
  chunkIndex: number;
  contentSnippet: string;
  relevanceScore: number;
}
