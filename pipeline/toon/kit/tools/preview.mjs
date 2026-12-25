// node tools/preview.mjs [scene]   opens a local address to watch the scene with its voice and scrub through it. Ctrl+C stops it.
import { serve } from './lib.mjs';
const s = await serve({ port: 4170 }).catch(() => serve()); console.log(`Watch it here: ${s.url}page.html?scene=${process.argv[2] ?? 'hello'}&play\nReload after a change. Ctrl+C to stop.`);
