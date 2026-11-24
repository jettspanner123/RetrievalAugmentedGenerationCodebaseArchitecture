import React, { useContext, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { Bot, Send, Trash2, RotateCcw, Loader2, Plus, Search, BookOpen, Settings, FileText } from 'lucide-react';
import TanstackQueryClientService from '../../Services/TanstackQueryClientService';
import MarkdownMessageSharedComponent from '../../Shared/Components/MarkdownMessageSharedComponent';
import ThemeToggleSharedComponent from '../../Shared/Components/ThemeToggleSharedComponent';
import KnowledgeBaseManagerStaticComponent from './Components/KnowledgeBaseManagerStaticComponent';
import { ApplicationThemeContext } from '../../Router/ApplicationRouter';
import type ChatCitationInterfaceModel from '../../Models/ChatCitationInterfaceModel';
import KnowledgeAssistantViewModeEnumModel from '../../Models/KnowledgeAssistantViewModeEnumModel';
import dancingAIAgentAnimation from '../../Assets/DancingAIAgentAnimation.webm?url';
import dancingAIAgentMascotAnimation from '../../Assets/DancingAIAgentMascotAnimation.webm?url';

// ===========================================================================
// This screen is a 1:1 port of PLMInfrastructureRegister's
// ChatAssistantSharedComponent (its "full screen" rendered state), reskinned
// as RetreviaKentro's own one-and-only permanent screen rather than a
// toggleable floating overlay. See that project's own component for the
// original source of truth this was built from.
//
// Deliberately NOT ported from the original: the open/close/backdrop/trigger-
// button chrome and the non-fullscreen<->fullscreen toggle (this screen has
// no "closed" state to toggle from), and the clarifying-question tool-call
// flow (no backend equivalent exists for it yet - see CODING-RULES.md's own
// Scope-Discipline rule on not building dead UI for features that don't
// exist). Citations footer is a deliberate ADDITION beyond the original -
// our backend returns structured citations PLM's chat has no equivalent of.
// ===========================================================================

interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant' | 'error';
  text: string;
  timestamp?: string;
  originalQuestion?: string;
  citations?: ChatCitationInterfaceModel[];
}

const SEND_MORPH_SPRING = { type: 'spring' as const, stiffness: 380, damping: 32 };
const MAX_TEXTAREA_HEIGHT_PX = 120;

export default function KnowledgeAssistantScreenController(): React.JSX.Element {
  const { currentTheme, handleToggleTheme } = useContext(ApplicationThemeContext);

  const [draftMessage, setDraftMessage] = useState<string>('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [sidebarSearchQuery, setSidebarSearchQuery] = useState<string>('');
  const [viewMode, setViewMode] = useState<KnowledgeAssistantViewModeEnumModel>(
    KnowledgeAssistantViewModeEnumModel.Chat
  );
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  // The one user message currently mid-morph, if any - see the original
  // component's own extensive comment on how this "iMessage send" effect
  // works; unchanged here.
  const [flyingMessage, setFlyingMessage] = useState<{ id: string; text: string } | null>(null);
  const [ghostPhase, setGhostPhase] = useState<'at-input' | 'in-list'>('at-input');

  const inputBarRef = useRef<HTMLDivElement | null>(null);
  const [inputBarHeight, setInputBarHeight] = useState<number>(0);

  useEffect(() => {
    const el = inputBarRef.current;
    if (!el) return;
    const observer = new ResizeObserver(() => {
      setInputBarHeight(el.offsetHeight);
    });
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const askQuestionMutation = TanstackQueryClientService.current.knowledgeAssistant.useAskQuestionMutation();
  const conversationsQuery = TanstackQueryClientService.current.knowledgeAssistant.useConversationsQuery();
  const loadConversationMessagesMutation =
    TanstackQueryClientService.current.knowledgeAssistant.useLoadConversationMessagesMutation();

  const scrollToBottom = (behavior: ScrollBehavior = 'smooth'): void => {
    messagesEndRef.current?.scrollIntoView({ behavior });
  };

  useEffect(() => {
    scrollToBottom('smooth');
  }, [messages, askQuestionMutation.isPending]);

  useLayoutEffect(() => {
    document.body.style.overflow = 'hidden';
    const focusTimer = setTimeout(() => inputRef.current?.focus(), 200);
    return () => {
      document.body.style.overflow = '';
      clearTimeout(focusTimer);
    };
  }, []);

  const resetTextareaHeight = (): void => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto';
    }
  };

  const handleDraftChange = (value: string): void => {
    setDraftMessage(value);
    const textarea = inputRef.current;
    if (!textarea) return;
    textarea.style.height = 'auto';
    textarea.style.height = `${Math.min(textarea.scrollHeight, MAX_TEXTAREA_HEIGHT_PX)}px`;
  };

  const sendMessage = (questionText: string): void => {
    const trimmed = questionText.trim();
    if (!trimmed || askQuestionMutation.isPending) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      sender: 'user',
      text: trimmed,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setDraftMessage('');
    resetTextareaHeight();

    setGhostPhase('at-input');
    setFlyingMessage({ id: userMessage.id, text: trimmed });

    requestAnimationFrame(() => {
      setMessages((previous) => [...previous, userMessage]);
      setGhostPhase('in-list');
    });

    askQuestionMutation.mutate(
      { question: trimmed, conversationId: conversationId ?? undefined },
      {
        onSuccess: (data) => {
          setConversationId(data.conversationId);

          setMessages((previous) => [
            ...previous,
            {
              id: crypto.randomUUID(),
              sender: 'assistant',
              text: data.answer,
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              citations: data.citations,
            },
          ]);
        },
        onError: (error: Error) => {
          setMessages((previous) => [
            ...previous,
            {
              id: crypto.randomUUID(),
              sender: 'error',
              text: error.message || 'Failed to get an answer. Please try again.',
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              originalQuestion: trimmed,
            },
          ]);
        },
      }
    );
  };

  const handleSend = (): void => {
    sendMessage(draftMessage);
  };

  const handleRetry = (question: string): void => {
    sendMessage(question);
  };

  const handleClearChat = (): void => {
    setMessages([]);
    setConversationId(null);
  };

  const handleSelectConversation = (id: string): void => {
    if (id === conversationId || loadConversationMessagesMutation.isPending) return;

    loadConversationMessagesMutation.mutate(id, {
      onSuccess: (loadedMessages) => {
        setConversationId(id);
        setMessages(
          loadedMessages.map((message) => ({
            id: message.id,
            sender: message.role,
            text: message.text,
            timestamp: new Date(message.createdAt).toLocaleTimeString([], {
              hour: '2-digit',
              minute: '2-digit',
            }),
            citations: message.citations,
          }))
        );
      },
    });
  };

  return (
    <div
      role="main"
      aria-label="RetreviaKentro Knowledge Assistant"
      className="absolute inset-0 bg-white dark:bg-[#0c0c0e] flex flex-col overflow-hidden"
    >
      {/* Conversation history sidebar - always visible (this screen has no
          "non-fullscreen" size to collapse down to). */}
      <div className="absolute inset-y-0 left-0 w-80 z-[5] bg-slate-50 dark:bg-zinc-950/60 border-r border-slate-200 dark:border-zinc-800 flex flex-col">
        <div className="p-3 border-b border-slate-200 dark:border-zinc-800 shrink-0 space-y-2">
          <div className="flex items-center gap-2.5 pb-1 h-[3rem]">
            <video
              autoPlay
              loop
              muted
              playsInline
              className="w-16 h-16 object-contain pointer-events-none select-none shrink-0"
            >
              <source src={dancingAIAgentMascotAnimation} type="video/webm" />
            </video>
            <div className="flex flex-col min-w-0 -translate-x-[15px]">
              <span className="text-sm font-semibold text-slate-800 dark:text-zinc-100 truncate">
                RetreviaKentro
              </span>
              <span className="text-[11px] text-slate-400 dark:text-zinc-500 truncate">
                Knowledge Assistant
              </span>
            </div>
          </div>
          {/* UI-only - not wired to filter the conversation list yet. */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-400 dark:text-zinc-500 pointer-events-none" />
            <input
              type="text"
              name="knowledgeAssistantConversationSearch"
              value={sidebarSearchQuery}
              onChange={(event) => setSidebarSearchQuery(event.target.value)}
              placeholder="Search"
              className="w-full pl-9 pr-3 py-2 rounded-xl bg-white dark:bg-zinc-900 hairline-border text-xs text-slate-700 dark:text-zinc-300 placeholder:text-slate-400 dark:placeholder:text-zinc-500 focus:outline-none focus:ring-2 focus:ring-[#0C2086] dark:focus:ring-blue-400"
            />
          </div>
          <button
            type="button"
            onClick={() =>
              setViewMode((previous) =>
                previous === KnowledgeAssistantViewModeEnumModel.Chat
                  ? KnowledgeAssistantViewModeEnumModel.KnowledgeBase
                  : KnowledgeAssistantViewModeEnumModel.Chat
              )
            }
            className={`w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl text-xs font-semibold transition-colors cursor-pointer ${
              viewMode === KnowledgeAssistantViewModeEnumModel.KnowledgeBase
                ? 'bg-[#0C2086] text-white hover:bg-[#081765]'
                : 'bg-slate-100/60 dark:bg-zinc-800/40 text-slate-600 dark:text-zinc-400 hover:bg-slate-200/60 dark:hover:bg-zinc-700/50'
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            Knowledge Base
          </button>
          <button
            type="button"
            onClick={handleClearChat}
            className="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl bg-[#0C2086] text-white text-xs font-semibold hover:bg-[#081765] transition-colors cursor-pointer"
          >
            <Plus className="w-3.5 h-3.5" />
            New Conversation
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-2 space-y-0.5">
          {conversationsQuery.data && conversationsQuery.data.length === 0 ? (
            <p className="text-xs text-slate-400 dark:text-zinc-500 text-center py-6 px-3">
              No past conversations yet.
            </p>
          ) : (
            conversationsQuery.data?.map((conversation) => (
              <button
                key={conversation.id}
                type="button"
                onClick={() => handleSelectConversation(conversation.id)}
                disabled={loadConversationMessagesMutation.isPending}
                className={`w-full text-left px-3 py-2.5 rounded-xl text-xs truncate transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed ${
                  conversation.id === conversationId
                    ? 'bg-slate-200 dark:bg-zinc-800 text-slate-900 dark:text-white font-semibold'
                    : 'text-slate-600 dark:text-zinc-400 hover:bg-slate-100 dark:hover:bg-zinc-900'
                }`}
              >
                {conversation.title}
              </button>
            ))
          )}
        </div>
        <div className="p-3 border-t border-slate-200 dark:border-zinc-800 shrink-0">
          <button
            type="button"
            className="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl bg-slate-100/60 dark:bg-zinc-800/40 text-slate-600 dark:text-zinc-400 text-xs font-semibold hover:bg-slate-200/60 dark:hover:bg-zinc-700/50 transition-colors cursor-pointer"
          >
            <Settings className="w-3.5 h-3.5" />
            Settings
          </button>
        </div>
      </div>

      {/* Header actions: Clear chat + Theme toggle. */}
      <div className="absolute top-3 right-3 z-10 flex items-center gap-2">
        {viewMode === KnowledgeAssistantViewModeEnumModel.Chat && messages.length > 0 && (
          <button
            type="button"
            onClick={handleClearChat}
            title="Clear chat history"
            aria-label="Clear chat history"
            className="p-2 rounded-full bg-white dark:bg-[#0c0c0e] shadow-md text-slate-400 hover:text-rose-600 dark:text-zinc-500 dark:hover:text-rose-400 hover:bg-slate-100 dark:hover:bg-zinc-800 transition-colors cursor-pointer"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}
        <ThemeToggleSharedComponent currentTheme={currentTheme} onToggle={handleToggleTheme} />
      </div>

      {viewMode === KnowledgeAssistantViewModeEnumModel.KnowledgeBase && (
        <KnowledgeBaseManagerStaticComponent />
      )}

      {/* Messages */}
      <div
        hidden={viewMode !== KnowledgeAssistantViewModeEnumModel.Chat}
        style={{ paddingBottom: inputBarHeight + 16, paddingLeft: 344 }}
        className="flex-1 overflow-y-auto pr-6 pt-14 transition-[padding] duration-300 ease-in-out"
      >
        <div className={`w-full space-y-4 ${messages.length === 0 ? 'h-full' : ''}`}>
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center gap-3 text-slate-400 dark:text-zinc-500">
              <video
                autoPlay
                loop
                muted
                playsInline
                className="w-[200px] h-[200px] object-contain pointer-events-none select-none"
              >
                <source src={dancingAIAgentAnimation} type="video/webm" />
              </video>
              <div className="space-y-1">
                <p className="text-sm font-medium text-slate-700 dark:text-zinc-300">
                  How can I help you today?
                </p>
                <p className="text-xs max-w-[260px] text-slate-400 dark:text-zinc-500">
                  Ask any questions about your organization's documents and knowledge base.
                </p>
              </div>
            </div>
          ) : (
            messages.map((message) => {
              if (message.sender === 'user') {
                if (flyingMessage?.id === message.id && ghostPhase === 'in-list') {
                  return (
                    <div key={message.id} className="flex flex-col items-end gap-1">
                      <motion.div
                        layoutId={`chat-send-morph-${message.id}`}
                        onLayoutAnimationComplete={() => setFlyingMessage(null)}
                        transition={SEND_MORPH_SPRING}
                        style={{ backgroundColor: '#0C2086', color: '#ffffff', borderRadius: 16 }}
                        className="max-w-[80%] text-xs px-4 py-2.5 break-words shadow-sm leading-relaxed whitespace-pre-wrap"
                      >
                        {message.text}
                      </motion.div>
                      {message.timestamp && (
                        <span className="text-[10px] text-slate-400 dark:text-zinc-500 px-1">
                          {message.timestamp}
                        </span>
                      )}
                    </div>
                  );
                }

                return (
                  <div key={message.id} className="flex flex-col items-end gap-1">
                    <div className="max-w-[80%] rounded-2xl rounded-br-sm bg-[#0C2086] text-white text-xs px-4 py-2.5 break-words shadow-sm leading-relaxed whitespace-pre-wrap">
                      {message.text}
                    </div>
                    {message.timestamp && (
                      <span className="text-[10px] text-slate-400 dark:text-zinc-500 px-1">
                        {message.timestamp}
                      </span>
                    )}
                  </div>
                );
              }

              if (message.sender === 'error') {
                return (
                  <div key={message.id} className="flex items-start gap-2.5 max-w-[85%]">
                    <div className="w-7 h-7 rounded-lg bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-900 flex items-center justify-center text-rose-600 dark:text-rose-400 shrink-0 mt-0.5">
                      <Bot className="w-3.5 h-3.5" />
                    </div>
                    <div className="flex flex-col items-start gap-1.5">
                      <div className="rounded-2xl rounded-tl-sm bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 text-rose-700 dark:text-rose-300 text-xs px-4 py-2.5 break-words shadow-sm leading-relaxed">
                        <p>{message.text}</p>
                        {message.originalQuestion && (
                          <button
                            type="button"
                            onClick={() => handleRetry(message.originalQuestion!)}
                            disabled={askQuestionMutation.isPending}
                            className="mt-2 inline-flex items-center gap-1.5 text-[11px] font-medium text-rose-700 dark:text-rose-300 hover:text-rose-900 dark:hover:text-rose-100 underline underline-offset-2 cursor-pointer disabled:opacity-50"
                          >
                            <RotateCcw className="w-3 h-3" />
                            Retry
                          </button>
                        )}
                      </div>
                      {message.timestamp && (
                        <span className="text-[10px] text-slate-400 dark:text-zinc-500 px-1">
                          {message.timestamp}
                        </span>
                      )}
                    </div>
                  </div>
                );
              }

              // Assistant message - no bubble, no avatar, full width
              // (ChatGPT/Claude-style). Markdown-rendered since the
              // assistant answers in Markdown. Citations footer is an
              // addition beyond the PLM reference - see this file's own
              // provenance note at the top.
              return (
                <div key={message.id} className="w-full flex flex-col items-start gap-1">
                  <div className="w-full text-sm text-slate-800 dark:text-zinc-200 break-words leading-relaxed">
                    <MarkdownMessageSharedComponent text={message.text} />
                  </div>
                  {message.citations && message.citations.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mt-1">
                      {message.citations.map((citation, index) => (
                        <span
                          key={`${message.id}-citation-${index}`}
                          title={citation.contentSnippet}
                          className="inline-flex items-center gap-1 text-[10px] px-2 py-1 rounded-full hairline-border text-slate-500 dark:text-zinc-400 bg-slate-50 dark:bg-zinc-900/60"
                        >
                          <FileText className="w-3 h-3" />
                          {citation.documentName}
                          <span className="text-slate-300 dark:text-zinc-600">
                            · {Math.round(citation.relevanceScore * 100)}%
                          </span>
                        </span>
                      ))}
                    </div>
                  )}
                  {message.timestamp && (
                    <span className="text-[10px] text-slate-400 dark:text-zinc-500 px-1">
                      {message.timestamp}
                    </span>
                  )}
                </div>
              );
            })
          )}

          {askQuestionMutation.isPending && (
            <div className="flex items-start gap-2.5 max-w-[85%]">
              <div className="w-7 h-7 rounded-lg bg-slate-100 dark:bg-zinc-800 hairline-border flex items-center justify-center text-[#0C2086] dark:text-blue-400 shrink-0 mt-0.5">
                <Bot className="w-3.5 h-3.5" />
              </div>
              <div className="rounded-2xl rounded-tl-sm bg-slate-100 dark:bg-zinc-800 text-slate-600 dark:text-zinc-300 text-xs px-4 py-3 shadow-sm flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-slate-500 dark:bg-zinc-400 animate-bounce [animation-delay:-0.3s]" />
                <span className="w-1.5 h-1.5 rounded-full bg-slate-500 dark:bg-zinc-400 animate-bounce [animation-delay:-0.15s]" />
                <span className="w-1.5 h-1.5 rounded-full bg-slate-500 dark:bg-zinc-400 animate-bounce" />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} className="h-1" />
        </div>
      </div>

      {/* Floating input bar. */}
      <div
        ref={inputBarRef}
        hidden={viewMode !== KnowledgeAssistantViewModeEnumModel.Chat}
        style={{ left: 320 }}
        className="absolute bottom-0 right-0 px-6 pb-6 pt-2 pointer-events-none z-[6]"
      >
        <div className="max-w-4xl mx-auto relative flex items-end gap-2 px-3 py-2 rounded-full bg-white dark:bg-[#1b1b1b] hairline-border-strong shadow-lg pointer-events-auto">
          <AnimatePresence>
            {flyingMessage && ghostPhase === 'at-input' && (
              <motion.div
                layoutId={`chat-send-morph-${flyingMessage.id}`}
                transition={SEND_MORPH_SPRING}
                style={{ backgroundColor: 'rgba(12, 32, 134, 0)', color: 'inherit', borderRadius: 9999 }}
                className="absolute inset-0 px-3.5 py-2.5 text-sm text-slate-900 dark:text-zinc-100 whitespace-pre-wrap break-words overflow-hidden pointer-events-none"
              >
                {flyingMessage.text}
              </motion.div>
            )}
          </AnimatePresence>
          {/* Placeholder, left of the textarea - no attachment feature
              exists in this chat yet, so no behavior is wired to it. */}
          <button
            type="button"
            aria-label="Add"
            className="h-10 w-10 shrink-0 rounded-full bg-slate-100/60 dark:bg-zinc-800/40 text-slate-500 dark:text-zinc-400 flex items-center justify-center hover:bg-slate-200/60 dark:hover:bg-zinc-700/50 transition-colors cursor-pointer"
          >
            <Plus className="w-4 h-4" />
          </button>
          <textarea
            ref={inputRef}
            name="knowledgeAssistantMessage"
            rows={1}
            value={draftMessage}
            disabled={askQuestionMutation.isPending}
            onChange={(event) => handleDraftChange(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                handleSend();
              }
            }}
            placeholder={askQuestionMutation.isPending ? 'Assistant is thinking…' : 'Message the assistant…'}
            style={{ maxHeight: MAX_TEXTAREA_HEIGHT_PX }}
            className="flex-1 min-h-10 py-2 px-3.5 rounded-3xl bg-transparent text-sm text-slate-900 dark:text-zinc-100 placeholder:text-slate-400 dark:placeholder:text-zinc-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#0C2086] dark:focus-visible:ring-blue-400 disabled:opacity-60 resize-none overflow-y-auto"
          />
          <button
            type="button"
            onClick={handleSend}
            disabled={!draftMessage.trim() || askQuestionMutation.isPending}
            aria-label="Send message"
            className="h-10 w-10 shrink-0 rounded-full bg-[#0C2086] text-white flex items-center justify-center disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer hover:bg-[#081765] transition-colors"
          >
            {askQuestionMutation.isPending ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
