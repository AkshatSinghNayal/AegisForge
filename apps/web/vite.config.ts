import { fileURLToPath, URL } from 'node:url';
import { readFileSync } from 'node:fs';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';
// Exercise the production edge CSP in browser regressions, without weakening dev HMR.
const nginx = readFileSync(
  new URL('../../infra/nginx.conf', import.meta.url),
  'utf8',
);
const csp = nginx.match(
  /add_header Content-Security-Policy "([^"]+)" always;/,
)?.[1];
if (!csp) throw new Error('Production CSP missing');
export default defineConfig({
  preview: { headers: { 'Content-Security-Policy': csp } },
  plugins: [
    react(),
    tailwindcss(),
    {
      name: 'deny-internal-endpoints',
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          const path = (req.url ?? '').split('?')[0];
          if (path === '/metrics' || path.startsWith('/internal/')) {
            res.statusCode = 404;
            res.end();
            return;
          }
          next();
        });
      },
    },
  ],
  envDir: '../..',
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    proxy: {
      '/api': process.env.API_PROXY_TARGET ?? 'http://127.0.0.1:8000',
      '/health': process.env.API_PROXY_TARGET ?? 'http://127.0.0.1:8000',
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test-setup.ts'],
    include: ['src/**/*.test.{ts,tsx}'],
  },
});
