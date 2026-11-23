import React, { useEffect, useState } from 'react';
import { getCurrentWindow } from '@tauri-apps/api/window';
import { Minus, Square, Copy, X } from 'lucide-react';
import wePlmLogoImage from '../../Assets/Images/WePlmLogoImage.png';

const appWindow = getCurrentWindow();

export interface CustomTitleBarSharedComponentProps {
  title: string;
}

// Replaces the native OS title bar (decorations: false in tauri.conf.json).
// The left region carries `data-tauri-drag-region` so the window can still be
// moved by dragging it, and double-clicking it toggles maximize natively
// (handled by Tauri itself via `core:window:default`'s own
// allow-internal-toggle-maximize - no extra wiring needed for that part).
// The button cluster sits OUTSIDE the drag region as a sibling, per Tauri's
// own documented pattern, so clicks there don't also start a window drag.
export default function CustomTitleBarSharedComponent({
  title,
}: CustomTitleBarSharedComponentProps): React.JSX.Element {
  const [isMaximized, setIsMaximized] = useState<boolean>(false);

  useEffect(() => {
    let unlisten: (() => void) | undefined;

    appWindow.isMaximized().then(setIsMaximized);

    appWindow
      .onResized(() => {
        appWindow.isMaximized().then(setIsMaximized);
      })
      .then((stopListening) => {
        unlisten = stopListening;
      });

    return () => {
      unlisten?.();
    };
  }, []);

  return (
    <div className="h-9 shrink-0 flex items-stretch bg-slate-50 dark:bg-zinc-950/80 hairline-border select-none">
      <div data-tauri-drag-region className="flex-1 flex items-center gap-2 px-3 min-w-0">
        <img
          src={wePlmLogoImage}
          alt=""
          className="w-4 h-4 rounded-sm pointer-events-none select-none shrink-0"
        />
        <span className="text-xs font-semibold text-slate-700 dark:text-zinc-300 truncate pointer-events-none">
          {title}
        </span>
      </div>
      <div className="flex items-stretch shrink-0">
        <button
          type="button"
          aria-label="Minimize"
          title="Minimize"
          onClick={() => appWindow.minimize()}
          className="w-11 flex items-center justify-center text-slate-600 dark:text-zinc-400 hover:bg-slate-200/70 dark:hover:bg-zinc-800/70 transition-colors cursor-pointer"
        >
          <Minus className="w-3.5 h-3.5" />
        </button>
        <button
          type="button"
          aria-label={isMaximized ? 'Restore' : 'Maximize'}
          title={isMaximized ? 'Restore' : 'Maximize'}
          onClick={() => appWindow.toggleMaximize()}
          className="w-11 flex items-center justify-center text-slate-600 dark:text-zinc-400 hover:bg-slate-200/70 dark:hover:bg-zinc-800/70 transition-colors cursor-pointer"
        >
          {isMaximized ? <Copy className="w-3 h-3" /> : <Square className="w-3 h-3" />}
        </button>
        <button
          type="button"
          aria-label="Close"
          title="Close"
          onClick={() => appWindow.close()}
          className="w-11 flex items-center justify-center text-slate-600 dark:text-zinc-400 hover:bg-rose-600 hover:text-white dark:hover:bg-rose-600 transition-colors cursor-pointer"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
