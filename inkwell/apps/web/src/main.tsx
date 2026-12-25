import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { RouterProvider } from '@tanstack/react-router';
import { StrictMode, useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import './theme/tokens.css';
import { router } from './app/router';
import { useConfig } from './lib/queries';
import { ErrorBoundary } from './app/ErrorBoundary';

// After a rebuild, lazily loaded chunks from the previous build no longer exist. Vite reports this as
// vite:preloadError; reload once so the page picks up the new build instead of a dead click.
window.addEventListener('vite:preloadError', (e) => {
  e.preventDefault();
  const key = 'inkwell:reloaded-for-chunk';
  if (sessionStorage.getItem(key) !== location.href) {
    sessionStorage.setItem(key, location.href);
    location.reload();
  }
});

// A tab left open across a rebuild keeps running old code. Compare our build id with the server's and reload once.
void fetch('/api/health', { headers: { 'X-Inkwell-Client': '1' } })
  .then((r) => r.json() as Promise<{ build?: string | null }>)
  .then((h) => {
    if (h.build && h.build !== __BUILD_ID__ && sessionStorage.getItem('inkwell:reloaded-for-build') !== h.build) {
      sessionStorage.setItem('inkwell:reloaded-for-build', h.build);
      location.reload();
    }
  })
  .catch(() => {});

const qc = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false, staleTime: 2_000 } },
});

/** Applies runtime theme tokens (accent color) from config. */
function ThemeBridge() {
  const { data } = useConfig();
  useEffect(() => {
    const accent = data?.config.theme.accent;
    if (!accent) return;
    const root = document.documentElement.style;
    root.setProperty('--color-accent', accent);
    root.setProperty('--color-accent-hover', `color-mix(in srgb, ${accent} 88%, white)`);
    root.setProperty('--color-accent-active', `color-mix(in srgb, ${accent} 85%, black)`);
    root.setProperty('--color-accent-text', `color-mix(in srgb, ${accent} 45%, white)`);
  }, [data?.config.theme.accent]);
  return null;
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={qc}>
      <ThemeBridge />
      <ErrorBoundary>
        <RouterProvider router={router} />
      </ErrorBoundary>
    </QueryClientProvider>
  </StrictMode>,
);

// Boot reached a working bundle — reset the stale-chunk reload budget (see router.lazyRetry).
sessionStorage.removeItem('inkwell:chunk-reloads');
