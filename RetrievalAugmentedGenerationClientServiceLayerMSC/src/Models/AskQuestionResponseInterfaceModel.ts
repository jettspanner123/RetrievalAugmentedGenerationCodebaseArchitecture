import type ChatCitationInterfaceModel from './ChatCitationInterfaceModel';

// Mirrors the backend's QueryResponseDTO.
export default interface AskQuestionResponseInterfaceModel {
  conversationId: string;
  question: string;
  answer: string;
  citations: ChatCitationInterfaceModel[];
  createdAt: string;
}
