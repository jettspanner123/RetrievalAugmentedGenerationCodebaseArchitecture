import React, { useState } from 'react';
import { FileText, FolderOpen, Plus, Search } from 'lucide-react';
import TanstackQueryClientService from '../../../Services/TanstackQueryClientService';
import DocumentUploadModalController from './DocumentUploadModalController';

// Renders in place of the chat pane's messages/input-bar region when the
// sidebar's "Knowledge Base" button is active - see
// KnowledgeAssistantScreenController's own `viewMode` toggle. Not a modal,
// not cross-feature-reusable, so it lives here rather than under
// Shared/Components (CODING-RULES.md §2).
function FormatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function KnowledgeBaseManagerStaticComponent(): React.JSX.Element {
  const documentsQuery = TanstackQueryClientService.current.knowledgeBase.useDocumentsQuery();
  const [isUploadModalOpen, setIsUploadModalOpen] = useState<boolean>(false);
  const [searchQuery, setSearchQuery] = useState<string>('');

  const trimmedSearchQuery = searchQuery.trim().toLowerCase();
  const filteredDocuments = (documentsQuery.data ?? []).filter((document) =>
    document.fileName.toLowerCase().includes(trimmedSearchQuery)
  );

  return (
    <div
      style={{ paddingLeft: 344 }}
      className="absolute inset-0 pt-14 pr-6 pb-6 overflow-y-auto transition-[padding] duration-300 ease-in-out"
    >
      <div className="flex items-center justify-between gap-3 mb-4">
        <div>
          <h1 className="text-sm font-semibold text-slate-900 dark:text-zinc-100">
            Knowledge Base
          </h1>
          <p className="text-xs text-slate-500 dark:text-zinc-400 mt-0.5">
            Files already indexed for the assistant to search.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setIsUploadModalOpen(true)}
          className="shrink-0 flex items-center gap-1.5 px-3 py-2 rounded-xl bg-[#0C2086] text-white text-xs font-semibold hover:bg-[#081765] transition-colors cursor-pointer"
        >
          <Plus className="w-3.5 h-3.5" />
          Add Files
        </button>
      </div>

      <DocumentUploadModalController
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
      />

      {documentsQuery.data && documentsQuery.data.length > 0 && (
        <div className="relative mb-4">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-400 dark:text-zinc-500 pointer-events-none" />
          <input
            type="text"
            name="knowledgeBaseDocumentSearch"
            value={searchQuery}
            onChange={(event) => setSearchQuery(event.target.value)}
            placeholder="Search indexed files"
            className="w-full max-w-sm pl-9 pr-3 py-2 rounded-xl bg-white dark:bg-zinc-900 hairline-border text-xs text-slate-700 dark:text-zinc-300 placeholder:text-slate-400 dark:placeholder:text-zinc-500 focus:outline-none focus:ring-2 focus:ring-[#0C2086] dark:focus:ring-blue-400"
          />
        </div>
      )}

      {documentsQuery.isLoading ? (
        <p className="text-xs text-slate-400 dark:text-zinc-500 text-center py-12">Loading…</p>
      ) : documentsQuery.data && documentsQuery.data.length === 0 ? (
        <div className="flex flex-col items-center justify-center text-center gap-2 py-16 text-slate-400 dark:text-zinc-500">
          <FolderOpen className="w-8 h-8" />
          <p className="text-sm font-medium text-slate-700 dark:text-zinc-300">
            No files indexed yet
          </p>
          <p className="text-xs max-w-[260px]">
            Add a file to start building the knowledge base.
          </p>
        </div>
      ) : filteredDocuments.length === 0 ? (
        <p className="text-xs text-slate-400 dark:text-zinc-500 text-center py-12">
          No files match "{searchQuery.trim()}".
        </p>
      ) : (
        <div className="space-y-1.5">
          {filteredDocuments.map((document) => (
            <div
              key={document.id}
              className="flex items-center gap-3 px-3.5 py-2.5 rounded-xl bg-slate-50 dark:bg-zinc-900/60 hairline-border"
            >
              <div className="w-8 h-8 rounded-lg bg-slate-100 dark:bg-zinc-800 flex items-center justify-center text-slate-500 dark:text-zinc-400 shrink-0">
                <FileText className="w-4 h-4" />
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-xs font-semibold text-slate-800 dark:text-zinc-200 truncate">
                  {document.fileName}
                </p>
                <p className="text-[11px] text-slate-400 dark:text-zinc-500">
                  {document.fileExtension.replace('.', '').toUpperCase()} ·{' '}
                  {FormatFileSize(document.fileSize)} · {document.chunkCount} chunks ·{' '}
                  {new Date(document.createdAt).toLocaleDateString()}
                </p>
              </div>
              <span className="text-[10px] font-medium px-2 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 shrink-0">
                {document.status}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
