import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import TanstackQueryKeysCON from '../Constants/TanstackQueryKeysCON';
import DocumentIngestionService from '../Features/KnowledgeAssistant/Services/DocumentIngestionService';
import KnowledgeBaseQueryService from '../Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService';
import type AskQuestionRequestInterfaceModel from '../Models/AskQuestionRequestInterfaceModel';
import type AskQuestionResponseInterfaceModel from '../Models/AskQuestionResponseInterfaceModel';
import DocumentUploadFileStatusEnumModel from '../Models/DocumentUploadFileStatusEnumModel';
import type { DocumentUploadStreamEventTypeModel } from '../Models/DocumentUploadStreamEventTypeModel';

// Central query hub - all server state (currently: mocked, see
// KnowledgeBaseQueryService's own provenance note) flows through here, same
// convention as this project's sibling apps.
export default class TanstackQueryClientService {
  public static current: TanstackQueryClientService = new TanstackQueryClientService();

  public readonly knowledgeAssistant = {
    useAskQuestionMutation: (options?: {
      onSuccess?: (data: AskQuestionResponseInterfaceModel) => void;
      onError?: (error: Error) => void;
    }) => {
      const queryClient = useQueryClient();
      return useMutation({
        mutationFn: (request: AskQuestionRequestInterfaceModel) =>
          KnowledgeBaseQueryService.current.askQuestion(request),
        onSuccess: async (data) => {
          await queryClient.invalidateQueries({ queryKey: TanstackQueryKeysCON.KNOWLEDGE_BASE_CONVERSATIONS });
          options?.onSuccess?.(data);
        },
        onError: (error: Error) => {
          options?.onError?.(error);
        },
      });
    },

    useConversationsQuery: (enabled: boolean = true) => {
      return useQuery({
        queryKey: TanstackQueryKeysCON.KNOWLEDGE_BASE_CONVERSATIONS,
        queryFn: () => KnowledgeBaseQueryService.current.getConversations(),
        staleTime: 1000 * 30,
        enabled,
      });
    },

    useLoadConversationMessagesMutation: () => {
      return useMutation({
        mutationFn: (conversationId: string) =>
          KnowledgeBaseQueryService.current.getConversationMessages(conversationId),
      });
    },
  };

  public readonly knowledgeBase = {
    useDocumentsQuery: () => {
      return useQuery({
        queryKey: TanstackQueryKeysCON.KNOWLEDGE_BASE_DOCUMENTS,
        queryFn: () => DocumentIngestionService.current.getDocuments(),
        staleTime: 1000 * 30,
      });
    },

    // Returns a callable (not a mutation) because the underlying call is a
    // stream of many progress updates rather than one request/response -
    // TanStack Query's useMutation has no first-class support for that, so
    // this hook's only job is to hand the modal controller a function that
    // still goes through this hub (per CODING-RULES.md §8) and still
    // invalidates the documents list on each successfully-ingested file.
    useUploadDocumentsBatchStreamAction: () => {
      const queryClient = useQueryClient();
      return async function* (
        files: File[]
      ): AsyncGenerator<DocumentUploadStreamEventTypeModel> {
        for await (const frame of DocumentIngestionService.current.uploadDocumentsBatchStream(
          files
        )) {
          if (
            frame.kind === 'fileComplete' &&
            frame.event.status !== DocumentUploadFileStatusEnumModel.Failed
          ) {
            await queryClient.invalidateQueries({
              queryKey: TanstackQueryKeysCON.KNOWLEDGE_BASE_DOCUMENTS,
            });
          }
          yield frame;
        }
      };
    },
  };
}
