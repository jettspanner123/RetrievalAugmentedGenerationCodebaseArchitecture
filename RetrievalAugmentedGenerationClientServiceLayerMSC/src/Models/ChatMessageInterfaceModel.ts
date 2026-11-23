import type ChatCitationInterfaceModel from './ChatCitationInterfaceModel';

// Mirrors the backend's MessageDTO - one persisted message within a
// conversation's full history, returned when resuming a past conversation
// from the sidebar.
export default interface ChatMessageInterfaceModel {
  id: string;
  role: 'user' | 'assistant';
  text: string;
  createdAt: string;
  citations: ChatCitationInterfaceModel[];
}
