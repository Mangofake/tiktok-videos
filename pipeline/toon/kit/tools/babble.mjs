// node tools/babble.mjs scripts/hello.txt [--pitch 300]
// A made-up cartoon voice, built from nothing, so you can direct a scene (or test the lip sync) before you have a real voice.
import fs from 'node:fs'; import path from 'node:path'; import { KIT, readArgs, fail } from './lib.mjs'; import { readScript, saveVoice } from './voice.mjs'; import { spell } from '../engine/lips.js'; import { hash } from '../engine/num.js';
const a = readArgs({ pitch: '' }), file = a._[0] ?? fail('Which script? For example: npm run babble -- scripts/hello.txt'), base = +(a.pitch ?? 300), RATE = 32000, name = path.basename(file, '.txt'), out = []; if (!(base >= 60 && base <= 600)) fail('--pitch is between 60 and 600');
const TONE = { A: [850, 1500], E: [450, 2400], O: [520, 950], U: [360, 850], L: [420, 1300], M: [280, 900], F: [0, 0], S: [0, 0] }, TIME = { A: 0.095, E: 0.085, O: 0.095, U: 0.085, L: 0.06, M: 0.06, F: 0.055, S: 0.05 };
let n = 0, phase = 0; const quiet = s => { for (let i = 0; i < s * RATE; i++) out.push(0); }, now = () => +(out.length / RATE).toFixed(3);
const lines = readScript(file).map((l, li) => {
  quiet((li ? 0.35 : 0.45) + l.pause); const W = l.text.split(' '), asks = /\?["']?$/.test(l.text), shout = /!/.test(l.text) ? 1.12 : 1;
  return { ...l, words: W.map((w, wi) => {
    const start = now(), s = spell(w), k = wi / Math.max(1, W.length - 1), f0 = base * shout * (1.08 - 0.16 * k + (asks ? 0.3 * k * k : 0)) * (0.94 + 0.14 * hash(n++));
    for (const m of s) { const N = Math.round(TIME[m] * RATE), [f1, f2] = TONE[m]; for (let i = 0; i < N; i++) { const env = Math.min(1, i / 160, (N - i) / 220); let v; if (f1) { phase += f0 * (1 + 0.012 * Math.sin(out.length / RATE * 36)) / RATE; v = 0; for (let h = 1; h <= 14 && h * f0 < 5000; h++) { const f = h * f0; v += Math.sin(phase * h * 2 * Math.PI) * (Math.exp(-(((f - f1) / 260) ** 2)) + 0.5 * Math.exp(-(((f - f2) / 420) ** 2)) + 0.06) / Math.sqrt(h); } v *= m === 'M' ? 0.10 : 0.26; } else v = (hash(out.length) - 0.5) * (m === 'S' ? 0.13 : 0.07); out.push(v * (0.55 + 0.45 * env) * env); } }
    const end = now(); quiet(/[.!?]["']?$/.test(w) ? 0.28 : /,$/.test(w) ? 0.16 : 0.035); return [w, start, end];
  }) };
});
quiet(0.2); const b = Buffer.alloc(44 + out.length * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + out.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(out.length * 2, 40);
out.forEach((v, i) => b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v)) * 32000), 44 + i * 2)); fs.writeFileSync(path.join(KIT, 'voice', name + '.wav'), b); saveVoice(name, name + '.wav', out, RATE, lines);
