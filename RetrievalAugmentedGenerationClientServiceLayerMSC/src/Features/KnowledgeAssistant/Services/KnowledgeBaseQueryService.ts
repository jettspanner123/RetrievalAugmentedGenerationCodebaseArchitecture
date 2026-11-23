import ApplicationNetworkAPICON from '../../../Constants/ApplicationNetworkAPICON';
import type AskQuestionRequestInterfaceModel from '../../../Models/AskQuestionRequestInterfaceModel';
import type AskQuestionResponseInterfaceModel from '../../../Models/AskQuestionResponseInterfaceModel';
import type ChatConversationSummaryInterfaceModel from '../../../Models/ChatConversationSummaryInterfaceModel';
import type ChatMessageInterfaceModel from '../../../Models/ChatMessageInterfaceModel';

// Shape of the project-wide APIResponse<T> envelope every Orchestrator
// endpoint returns (CODING-RULES.md §12) - Data is only present on success.
interface ApiResponseEnvelope<T> {
  Status: boolean;
  Message: string;
  Data: T | null;
  Errors: string[];
}

export default class KnowledgeBaseQueryService {
  public static current: KnowledgeBaseQueryService = new KnowledgeBaseQueryService();

  public async askQuestion(
    request: AskQuestionRequestInterfaceModel
  ): Promise<AskQuestionResponseInterfaceModel> {
    const response = await fetch(
      `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/KnowledgeBaseQuery/AskQuestion`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          Question: request.question,
          ConversationId: request.conversationId,
        }),
      }
    );

    const envelope = await this.unwrapResponse<{
      ConversationId: string;
      Question: string;
      Answer: string;
      Citations: {
        DocumentId: string;
        DocumentName: string;
        StoragePath: string | null;
        ChunkIndex: number;
        ContentSnippet: string;
        RelevanceScore: number;
      }[];
      CreatedAt: string;
    }>(response);

    return {
      conversationId: envelope.ConversationId,
      question: envelope.Question,
      answer: envelope.Answer,
      citations: envelope.Citations.map((citation) => ({
        documentId: citation.DocumentId,
        documentName: citation.DocumentName,
        storagePath: citation.StoragePath,
        chunkIndex: citation.ChunkIndex,
        contentSnippet: citation.ContentSnippet,
        relevanceScore: citation.RelevanceScore,
      })),
      createdAt: envelope.CreatedAt,
    };
  }

  public async getConversations(): Promise<ChatConversationSummaryInterfaceModel[]> {
    const response = await fetch(
      `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/KnowledgeBaseQuery/GetConversations`
    );

    const conversations = await this.unwrapResponse<
      { Id: string; Title: string; CreatedAt: string; UpdatedAt: string }[]
    >(response);

    return conversations.map((conversation) => ({
      id: conversation.Id,
      title: conversation.Title,
      updatedAt: conversation.UpdatedAt,
    }));
  }

  public async getConversationMessages(
    conversationId: string
  ): Promise<ChatMessageInterfaceModel[]> {
    const response = await fetch(
      `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/KnowledgeBaseQuery/GetConversationMessages?conversationId=${conversationId}`
    );

    const messages = await this.unwrapResponse<
      {
        Id: string;
        ConversationId: string;
        Role: 'user' | 'assistant';
        Content: string;
        Citations: {
          DocumentId: string;
          DocumentName: string;
          StoragePath: string | null;
          ChunkIndex: number;
          ContentSnippet: string;
          RelevanceScore: number;
        }[];
        CreatedAt: string;
      }[]
    >(response);

    return messages.map((message) => ({
      id: message.Id,
      role: message.Role,
      text: message.Content,
      createdAt: message.CreatedAt,
      citations: message.Citations.map((citation) => ({
        documentId: citation.DocumentId,
        documentName: citation.DocumentName,
        storagePath: citation.StoragePath,
        chunkIndex: citation.ChunkIndex,
        contentSnippet: citation.ContentSnippet,
        relevanceScore: citation.RelevanceScore,
      })),
    }));
  }

  // Unwraps the APIResponse<T> envelope - throws an Error (built from the
  // envelope's own Message/Errors) on either an HTTP-level failure or a
  // Status:false business-logic failure, so the existing TanStack Query
  // onError handlers already wired into the UI keep working unchanged.
  private async unwrapResponse<T>(response: Response): Promise<T> {
    const envelope = (await response.json()) as ApiResponseEnvelope<T>;

    if (!response.ok || !envelope.Status || envelope.Data === null) {
      const detail = envelope.Errors?.length > 0 ? ` (${envelope.Errors.join(', ')})` : '';
      throw new Error(`${envelope.Message || 'Request failed.'}${detail}`);
    }

    return envelope.Data;
  }
}
