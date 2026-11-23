import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import TanstackQueryKeysCON from '../Constants/TanstackQueryKeysCON';
import KnowledgeBaseQueryService from '../Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService';
import type AskQuestionRequestInterfaceModel from '../Models/AskQuestionRequestInterfaceModel';
import type AskQuestionResponseInterfaceModel from '../Models/AskQuestionResponseInterfaceModel';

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
}
