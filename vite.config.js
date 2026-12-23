import { defineConfig } from 'vite';
export default defineConfig({ base: './', server: { watch: { ignored: ['**/public/_ld/**', '**/public/map/**', '**/dist/**'] } }, build: { assetsInlineLimit: 0, chunkSizeWarningLimit: 1500 } });
