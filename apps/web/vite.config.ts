import { fileURLToPath, URL } from 'node:url';
import { readFileSync } from 'node:fs';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';
import type { ProxyOptions } from 'vite';
// Exercise the production edge CSP in browser regressions, without weakening dev HMR.
const nginx = readFileSync(
  new URL('../../infra/nginx.conf', import.meta.url),
  'utf8',
);
const csp = nginx.match(
  /add_header Content-Security-Policy "([^"]+)" always;/,
)?.[1];
if (!csp) throw new Error('Production CSP missing');
const apiProxy: ProxyOptions = {
  target: process.env.API_PROXY_TARGET ?? 'http://127.0.0.1:8000',
  configure(proxy) {
    proxy.on('proxyReq', (outgoing, request) => {
      outgoing.removeHeader('Forwarded');
      outgoing.setHeader('X-Forwarded-For', request.socket.remoteAddress ?? '');
    });
  },
};
export default defineConfig({
  build: { manifest: true },
  preview: { headers: { 'Content-Security-Policy': csp } },
  plugins: [
    react(),
    tailwindcss(),
    {
      name: 'deny-internal-endpoints',
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          const path = (req.url ?? '').split('?')[0] ?? '';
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
      '/api': apiProxy,
      '/health': apiProxy,
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test-setup.ts'],
    include: ['src/**/*.test.{ts,tsx}'],
  },
});
