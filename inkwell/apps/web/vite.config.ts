import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

const BUILD_ID = Date.now().toString(36);

export default defineConfig({
  define: { __BUILD_ID__: JSON.stringify(BUILD_ID) },
  plugins: [react(), tailwindcss(), { name: 'inkwell-build-id', transformIndexHtml: (html) => html.replace('%BUILD_ID%', BUILD_ID) }],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': { target: 'http://127.0.0.1:4747', changeOrigin: false },
    },
  },
  build: { outDir: 'dist', sourcemap: true },
});
