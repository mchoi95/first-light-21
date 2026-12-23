import { defineConfig } from 'vite'; import fs from 'node:fs';
// public/map holds the packed city (about 300 MB, kept on the gh-pages branch); public/_ld is a local working folder and never ships
export default defineConfig({ base: './', server: { watch: { ignored: ['**/public/_ld/**', '**/public/map/**', '**/dist/**'] } }, build: { assetsInlineLimit: 0, copyPublicDir: false, chunkSizeWarningLimit: 1500 },
  plugins: [{ name: 'public-without-workfiles', apply: 'build', closeBundle() { for (const f of fs.readdirSync('public')) if (f !== '_ld') fs.cpSync('public/' + f, 'dist/' + f, { recursive: true }); fs.writeFileSync('dist/.nojekyll', ''); } }] });
