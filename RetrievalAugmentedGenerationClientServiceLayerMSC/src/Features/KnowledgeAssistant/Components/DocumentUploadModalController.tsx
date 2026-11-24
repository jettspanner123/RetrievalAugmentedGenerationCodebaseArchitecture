import React, { useRef, useState } from 'react';
import { Upload, FileText, CheckCircle2, AlertCircle, Copy, Loader2 } from 'lucide-react';
import ModalSharedComponent from '../../../Shared/Components/ModalSharedComponent';
import TanstackQueryClientService from '../../../Services/TanstackQueryClientService';
import DocumentUploadFileStatusEnumModel from '../../../Models/DocumentUploadFileStatusEnumModel';
import DocumentUploadStageEnumModel from '../../../Models/DocumentUploadStageEnumModel';

export interface DocumentUploadModalControllerProps {
  isOpen: boolean;
  onClose: () => void;
}

// Extensions the backend's DocumentIngestionAssertion already accepts
// (CODING-RULES.md §10) - kept in sync with that list, not re-derived.
const ACCEPTED_FILE_EXTENSIONS =
  '.txt,.md,.markdown,.pdf,.docx,.doc,.xlsx,.xls,.pptx,.ppt,.csv,.json,.xml,.html,.png,.jpg,.jpeg,.webp,.bmp,.tiff';

// Local, component-only UI state for one row - not a global data model (same
// precedent as KnowledgeAssistantScreenController's own local `ChatMessage`
// interface), so it stays here rather than in src/Models/.
interface UploadRowState {
  fileIndex: number;
  fileName: string;
  stage: DocumentUploadStageEnumModel;
  currentChunk: number | null;
  totalChunks: number | null;
  status: DocumentUploadFileStatusEnumModel | null;
  errorMessage: string | null;
}

export default function DocumentUploadModalController({
  isOpen,
  onClose,
}: DocumentUploadModalControllerProps): React.JSX.Element {
  const [rows, setRows] = useState<UploadRowState[]>([]);
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const uploadDocumentsBatchStream =
    TanstackQueryClientService.current.knowledgeBase.useUploadDocumentsBatchStreamAction();

  const handleFilesSelected = async (fileList: FileList): Promise<void> => {
    const files = Array.from(fileList);

    setRows(
      files.map((file, index) => ({
        fileIndex: index,
        fileName: file.name,
        stage: DocumentUploadStageEnumModel.Queued,
        currentChunk: null,
        totalChunks: null,
        status: null,
        errorMessage: null,
      }))
    );
    setIsUploading(true);

    try {
      for await (const frame of uploadDocumentsBatchStream(files)) {
        if (frame.kind === 'progress') {
          setRows((previous) =>
            previous.map((row) =>
              row.fileIndex === frame.event.fileIndex
                ? {
                    ...row,
                    stage: frame.event.stage,
                    currentChunk: frame.event.currentChunk,
                    totalChunks: frame.event.totalChunks,
                  }
                : row
            )
          );
        } else if (frame.kind === 'fileComplete') {
          setRows((previous) =>
            previous.map((row) =>
              row.fileIndex === frame.event.fileIndex
                ? { ...row, status: frame.event.status, errorMessage: frame.event.errorMessage }
                : row
            )
          );
        }
      }
    } finally {
      setIsUploading(false);
    }
  };

  const handleModalClose = (): void => {
    if (isUploading) return;
    setRows([]);
    onClose();
  };

  const describeRow = (row: UploadRowState): string => {
    if (row.status === DocumentUploadFileStatusEnumModel.Failed) {
      return row.errorMessage ?? 'Failed to ingest this file.';
    }
    if (row.status === DocumentUploadFileStatusEnumModel.Duplicate) {
      return 'Already indexed.';
    }
    if (row.status === DocumentUploadFileStatusEnumModel.Completed) {
      return 'Added to knowledge base.';
    }
    if (
      row.stage === DocumentUploadStageEnumModel.Embedding &&
      row.currentChunk !== null &&
      row.totalChunks !== null
    ) {
      return `Embedding ${row.currentChunk} / ${row.totalChunks}`;
    }
    return row.stage;
  };

  return (
    <ModalSharedComponent
      isOpen={isOpen}
      onClose={handleModalClose}
      dismissible={!isUploading}
      title="Add Files to Knowledge Base"
    >
      <div className="space-y-4">
        <input
          type="file"
          ref={fileInputRef}
          multiple
          accept={ACCEPTED_FILE_EXTENSIONS}
          onChange={(event) => {
            if (event.target.files && event.target.files.length > 0) {
              void handleFilesSelected(event.target.files);
            }
            event.target.value = '';
          }}
          className="hidden"
        />

        {rows.length === 0 ? (
          <div
            onClick={() => fileInputRef.current?.click()}
            className="p-8 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center text-center cursor-pointer border-slate-300 dark:border-zinc-800 bg-slate-50/60 dark:bg-zinc-900/40 hover:border-slate-400 dark:hover:border-zinc-700 transition-colors"
          >
            <Upload className="w-6 h-6 text-slate-400 dark:text-zinc-500 mb-2" />
            <p className="text-xs font-semibold text-slate-700 dark:text-zinc-300">
              Click to choose one or more files
            </p>
            <p className="text-[11px] text-slate-400 dark:text-zinc-500 mt-1">
              PDF, Word, Excel, PowerPoint, text, Markdown, or image files
            </p>
          </div>
        ) : (
          <div className="space-y-2">
            {rows.map((row) => (
              <div
                key={row.fileIndex}
                className="flex items-center gap-3 px-3.5 py-2.5 rounded-xl bg-slate-50 dark:bg-zinc-900/60 hairline-border"
              >
                <div className="w-7 h-7 rounded-lg bg-slate-100 dark:bg-zinc-800 flex items-center justify-center text-slate-500 dark:text-zinc-400 shrink-0">
                  <FileText className="w-3.5 h-3.5" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-semibold text-slate-800 dark:text-zinc-200 truncate">
                    {row.fileName}
                  </p>
                  <p className="text-[11px] text-slate-400 dark:text-zinc-500 truncate">
                    {describeRow(row)}
                  </p>
                </div>
                {row.status === null ? (
                  <Loader2 className="w-4 h-4 text-slate-400 dark:text-zinc-500 animate-spin shrink-0" />
                ) : row.status === DocumentUploadFileStatusEnumModel.Failed ? (
                  <AlertCircle className="w-4 h-4 text-rose-500 shrink-0" />
                ) : row.status === DocumentUploadFileStatusEnumModel.Duplicate ? (
                  <Copy className="w-4 h-4 text-amber-500 shrink-0" />
                ) : (
                  <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0" />
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </ModalSharedComponent>
  );
}
