import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath } from 'node:url';

export default defineConfig(({ mode }) => {
  const serverDirectory = fileURLToPath(new URL('../server', import.meta.url));
  const backendPort = loadEnv(mode, serverDirectory, 'PORT').PORT || '5001';

  return {
    plugins: [react()],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      }
    },
    server: {
      port: 3000,
      proxy: {
        '/api': {
          target: `http://127.0.0.1:${backendPort}`,
          changeOrigin: true,
          configure: (proxy) => {
            proxy.on('error', (err) => {
              console.warn('[Vite Proxy] Backend connection warning:', err.message);
            });
          }
        }
      }
    }
  };
});
