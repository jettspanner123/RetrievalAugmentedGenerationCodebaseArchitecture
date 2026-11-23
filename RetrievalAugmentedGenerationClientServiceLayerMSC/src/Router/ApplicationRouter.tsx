import React, { useEffect, useState } from 'react';
import { createRootRoute, createRoute, createRouter, RouterProvider, Outlet } from '@tanstack/react-router';
import { getCurrentWebview } from '@tauri-apps/api/webview';
import ApplicationRouteCON from '../Constants/ApplicationRouteCON';
import ApplicationThemeUtility from '../Utilities/ApplicationThemeUtility';
import KnowledgeAssistantScreenRoute from '../Routes/KnowledgeAssistantScreenRoute';
import CustomTitleBarSharedComponent from '../Shared/Components/CustomTitleBarSharedComponent';

// 1.25 = 125% page zoom, applied once on startup - requires the
// `core:webview:allow-set-webview-zoom` permission (not in
// `core:webview:default`), see capabilities/default.json.
const STARTUP_ZOOM_FACTOR = 1.25;

// ==========================================
// Root Route & Theme Shell
// ==========================================
const rootRoute = createRootRoute({
  component: RootLayout,
});

function RootLayout(): React.JSX.Element {
  const [currentTheme, setCurrentTheme] = useState<string>(() => {
    const saved = ApplicationThemeUtility.current.getSavedTheme();
    ApplicationThemeUtility.current.applyTheme(saved);
    return saved;
  });

  useEffect(() => {
    ApplicationThemeUtility.current.applyTheme(currentTheme);
  }, [currentTheme]);

  useEffect(() => {
    getCurrentWebview().setZoom(STARTUP_ZOOM_FACTOR);
  }, []);

  const handleToggleTheme = (): void => {
    const next = ApplicationThemeUtility.current.toggleTheme(currentTheme);
    setCurrentTheme(next);
  };

  return (
    <ApplicationThemeContext.Provider value={{ currentTheme, handleToggleTheme }}>
      <div className="fixed inset-0 flex flex-col bg-white dark:bg-[#0c0c0e]">
        <CustomTitleBarSharedComponent title="RetreviaKentro" />
        {/* The one screen below renders into this flex-1 region rather than
            the raw viewport, so it never has to know the title bar exists -
            see its own root element using `absolute inset-0` (relative to
            this wrapper) instead of `fixed inset-0` (relative to the
            viewport), which would otherwise draw underneath the title bar. */}
        <div className="flex-1 relative overflow-hidden">
          <Outlet />
        </div>
      </div>
    </ApplicationThemeContext.Provider>
  );
}

// Minimal context so the one screen below the root route can read/toggle
// theme without prop-drilling through the router - intentionally tiny
// (two fields) rather than a full Zustand store, since nothing else in
// this app needs this state yet.
export interface ApplicationThemeContextValue {
  currentTheme: string;
  handleToggleTheme: () => void;
}

export const ApplicationThemeContext = React.createContext<ApplicationThemeContextValue>({
  currentTheme: 'dark',
  handleToggleTheme: () => {},
});

// ==========================================
// Route Tree
// ==========================================
const knowledgeAssistantRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: ApplicationRouteCON.KNOWLEDGE_ASSISTANT,
  component: KnowledgeAssistantScreenRoute,
});

const routeTree = rootRoute.addChildren([knowledgeAssistantRoute]);

const router = createRouter({ routeTree });

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router;
  }
}

export default function ApplicationRouter(): React.JSX.Element {
  return <RouterProvider router={router} />;
}
