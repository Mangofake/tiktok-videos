// node tools/check.mjs   is everything here that the kit needs?
import fs from 'node:fs'; import path from 'node:path'; import { spawnSync } from 'node:child_process'; import { KIT, findBrowser, has } from './lib.mjs';
const py = [process.env.PYTHON, 'python3', 'python'].filter(Boolean).find(p => spawnSync(p, ['-c', 'import faster_whisper'], { stdio: 'ignore' }).status === 0);
const rows = [
  ['Node 22 or newer', +process.versions.node.split('.')[0] >= 22, 'https://nodejs.org', true], ['three.js', fs.existsSync(path.join(KIT, 'node_modules/three/package.json')), 'npm install', true], ['Chrome, Edge or Chromium', !!findBrowser(), 'install one, or set BROWSER_PATH', true],
  ['ffmpeg (for video)', has('ffmpeg'), { win32: 'winget install Gyan.FFmpeg', darwin: 'brew install ffmpeg' }[process.platform] ?? 'sudo apt install ffmpeg', true], ['faster-whisper (only for a real voice)', !!py, 'pip install faster-whisper', false],
];
for (const [name, ok, fix] of rows) console.log(`${ok ? 'ok     ' : 'MISSING'} ${name}${ok ? '' : '   ->  ' + fix}`); process.exitCode = rows.some(r => r[3] && !r[1]) ? 1 : 0;
