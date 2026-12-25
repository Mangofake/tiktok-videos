// node tools/still.mjs <scene> 0.5 2 3.7      one picture per time, plus out/<scene>_sheet.jpg with all of them
// node tools/still.mjs <scene>                12 pictures spread over the scene
// node tools/still.mjs sheet --who pekoe      the character's model sheets: turnaround, moods, mouths, poses
import fs from 'node:fs'; import path from 'node:path'; import { KIT, serve, openFilm, readArgs, readSize, fail } from './lib.mjs';
const a = readArgs({ size: '', who: '' }), [scene, ...times] = a._, isSheet = scene === 'sheet'; if (!scene) fail('Which scene? For example: npm run still -- hello 1 2.5');
const size = readSize(a.size, isSheet ? '640x640' : '960x540'), out = path.join(KIT, 'out'); fs.mkdirSync(out, { recursive: true });
const server = await serve(), film = await openFilm(server, scene, { ...size, query: a.who ? '&who=' + encodeURIComponent(a.who) : '' }).catch(e => { server.close(); fail(e.message); });
try {
  const length = await film.run('__film.length'), labels = await film.run('__film.labels ?? null'), T = times.length ? times.map(Number) : labels ? labels.map((_, i) => i + 0.9) : Array.from({ length: 12 }, (_, i) => (i + 0.5) * length / 12);
  if (T.some(t => !(t >= 0 && t <= length))) throw new Error(`Times must be between 0 and ${length.toFixed(2)}`);
  const save = async (list, name, cols) => { // draws every time into one picture, with its label
    const data = await film.run(`(() => { const T = ${JSON.stringify(list)}, w = ${size.width}, h = ${size.height}, k = Math.min(1, 2400 / (w * ${cols})), c = document.createElement('canvas'), x = c.getContext('2d'); c.width = Math.round(w * k) * ${cols}; c.height = Math.round(h * k) * Math.ceil(T.length / ${cols}); x.fillStyle = '#efe8dc'; x.fillRect(0, 0, c.width, c.height); T.forEach(([t, name], i) => { __film.frame(t); const X = (i % ${cols}) * Math.round(w * k), Y = Math.floor(i / ${cols}) * Math.round(h * k); x.drawImage(__film.canvas, X, Y, w * k, h * k); if (name) { x.font = '600 20px system-ui'; x.lineWidth = 5; x.strokeStyle = '#fff'; x.fillStyle = '#2a1a2e'; x.strokeText(name, X + 12, Y + 28); x.fillText(name, X + 12, Y + 28); } }); return c.toDataURL('image/jpeg', 0.9).split(',')[1]; })()`);
    const f = path.join(out, name + '.jpg'); fs.writeFileSync(f, Buffer.from(data, 'base64')); console.log(path.relative(process.cwd(), f)); };
  if (labels && !times.length) { const L = T.map((t, i) => [t, labels[i]]), who = a.who || 'first', p = L.findIndex(q => q[1].startsWith('pose ')); await save(L.slice(0, 4), `${who}_turn`, 4); await save(L.slice(4, p), `${who}_faces`, 6); await save(L.slice(p), `${who}_poses`, 5); }
  else { if (times.length) for (const t of T) await save([[t, '']], `${scene}_${t.toFixed(2)}`, 1); if (T.length > 1) await save(T.map(t => [t, t.toFixed(2) + ' s']), `${scene}_sheet`, 3); }
} catch (e) { console.error(e.message); process.exitCode = 1; } finally { await film.close(); server.close(); }
