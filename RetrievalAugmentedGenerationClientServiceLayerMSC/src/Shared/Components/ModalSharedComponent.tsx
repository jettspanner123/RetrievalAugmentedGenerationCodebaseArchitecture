import React, { useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'motion/react';
import { X } from 'lucide-react';

// Trimmed port of PLMInfrastructureRegister's ModalSharedComponent.tsx,
// keeping only what this project currently needs (portal, backdrop blur,
// motion/react slide-up, header/body/footer slots) - see research.md §6 in
// specs/002-knowledge-base-manager/ for what was deliberately dropped.
export interface ModalSharedComponentProps {
  isOpen: boolean;
  onClose: () => void;
  title?: React.ReactNode;
  children: React.ReactNode;
  footer?: React.ReactNode;
  /** false while a blocking operation (e.g. an in-progress batch upload) must
   * prevent the user from closing the modal via backdrop click, Escape, or
   * the header's close button. Defaults to true. */
  dismissible?: boolean;
}

export default function ModalSharedComponent({
  isOpen,
  onClose,
  title,
  children,
  footer,
  dismissible = true,
}: ModalSharedComponentProps): React.JSX.Element | null {
  useEffect(() => {
    if (!isOpen || !dismissible) return;
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, dismissible, onClose]);

  useEffect(() => {
    document.body.style.overflow = isOpen ? 'hidden' : '';
    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen]);

  if (typeof document === 'undefined') return null;

  return createPortal(
    <AnimatePresence>
      {isOpen && (
        <motion.div
          key="modal-portal-container"
          className="fixed inset-0 z-50 flex items-start justify-center p-6 overflow-y-auto"
          initial={{ opacity: 1 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 1 }}
        >
          <motion.div
            key="modal-backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
            onClick={() => dismissible && onClose()}
            className="fixed inset-0 bg-slate-900/60 dark:bg-black/60 backdrop-blur-sm"
          />

          <motion.div
            key="modal-dialog-card"
            initial={{ y: 40, opacity: 0, scale: 0.98 }}
            animate={{ y: 0, opacity: 1, scale: 1 }}
            exit={{ y: 20, opacity: 0, scale: 0.98 }}
            transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
            className="relative w-full max-w-lg my-8 bg-white dark:bg-[#171717] hairline-border-strong rounded-2xl shadow-2xl z-10 flex flex-col"
          >
            {title && (
              <div className="px-5 py-4 border-b border-slate-200 dark:border-zinc-800/80 flex items-center justify-between gap-3">
                <h2 className="text-sm font-semibold text-slate-900 dark:text-zinc-100">
                  {title}
                </h2>
                {dismissible && (
                  <button
                    type="button"
                    onClick={onClose}
                    aria-label="Close"
                    className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 dark:text-zinc-500 dark:hover:text-zinc-300 hover:bg-slate-100 dark:hover:bg-zinc-800 transition-colors cursor-pointer"
                  >
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>
            )}

            <div className="p-5 flex-1 overflow-y-auto max-h-[70vh]">{children}</div>

            {footer && (
              <div className="px-5 py-3.5 border-t border-slate-200 dark:border-zinc-800/80 bg-slate-50/50 dark:bg-[#171717]">
                {footer}
              </div>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>,
    document.body
  );
}
