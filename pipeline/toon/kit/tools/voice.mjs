// How a voice becomes voice/<name>.json: { audio, duration, fps, loud: [...], lines: [{ who, text, start, end, words: [[word, start, end]] }] }
import fs from 'node:fs'; import path from 'node:path'; import { KIT, fail } from './lib.mjs';
export const clean = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
// script file: a blank line between lines. "pekoe: Hi" names the speaker. [whispers] tags are ignored. (pause 1.2) is for the babble voice.
export function readScript(file) {
  if (!fs.existsSync(file)) fail('No script at ' + file); const lines = []; let pause = 0;
  for (const block of fs.readFileSync(file, 'utf8').replace(/\r/g, '').split(/\n\s*\n/)) {
    const text = block.replace(/\(pause ([\d.]+)\)/g, (_, s) => { pause += +s; return ''; }).replace(/\[[^\]]*\]/g, ' ').replace(/\s+/g, ' ').trim(); if (!text) continue;
    const m = /^([a-z][\w-]*): (.+)$/.exec(text); lines.push({ who: m?.[1] ?? null, text: m?.[2] ?? text, pause }); pause = 0;
  }
  if (!lines.length) fail('The script is empty: ' + file); return lines;
}
export function loudness(samples, rate, fps = 30) { const hop = rate / fps, e = []; for (let i = 0; i < samples.length / hop; i++) { let s = 0, n = 0; for (let j = Math.floor(i * hop); j < Math.min(samples.length, (i + 1) * hop); j++, n++) s += samples[j] ** 2; e.push(Math.sqrt(s / Math.max(1, n))); } const top = [...e].filter(v => v > 0.005).sort((a, b) => a - b); const ref = top[Math.floor(top.length * 0.92)] || 1; return e.map(v => +Math.min(1.3, v / ref).toFixed(2)); }
export function saveVoice(name, audio, samples, rate, lines) { const f = path.join(KIT, 'voice', name + '.json'); fs.writeFileSync(f, JSON.stringify({ audio, duration: +(samples.length / rate).toFixed(3), fps: 30, loud: loudness(samples, rate), lines: lines.map(l => ({ who: l.who, text: l.text, start: l.words[0][1], end: l.words.at(-1)[2], words: l.words })) })); console.log(`voice/${name}.json: ${lines.length} lines, ${lines.reduce((n, l) => n + l.words.length, 0)} words, ${(samples.length / rate).toFixed(1)} s`); }
