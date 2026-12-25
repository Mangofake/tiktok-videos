// THE LIP SYNC. Each heard word is spelled into mouth shapes, spread over the time the word takes, and scaled by loudness.
import { clamp, mix } from './num.js';
export const MOUTHS = {
  M: { open: 0, width: 0.85, teeth: 0 },      // m b p: the lips MUST close. Miss this and it looks dubbed.
  A: { open: 0.95, width: 0.9, teeth: 0 }, E: { open: 0.5, width: 1.15, teeth: 0 }, O: { open: 0.75, width: 0.6, teeth: 0 }, U: { open: 0.42, width: 0.45, teeth: 0 },
  F: { open: 0.16, width: 0.85, teeth: 1 }, L: { open: 0.45, width: 0.9, teeth: 0 }, S: { open: 0.22, width: 1, teeth: 1 },
};
const PAIRS = [['igh', 'A'], ['oo', 'U'], ['ee', 'E'], ['ea', 'E'], ['ou', 'O'], ['ow', 'O'], ['ai', 'E'], ['ay', 'E'], ['th', 'L'], ['sh', 'U'], ['ch', 'U'], ['wh', 'U'], ['ph', 'F'], ['ck', 'S']];
const LETTER = { a: 'A', e: 'E', i: 'E', o: 'O', u: 'U', y: 'E', h: 'A', m: 'M', b: 'M', p: 'M', f: 'F', v: 'F', w: 'U', q: 'U', j: 'U', l: 'L' }; // the rest = S
const DIGIT = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'], seen = new Map();
export function spell(word) {
  if (seen.has(word)) return seen.get(word);
  let w = word.toLowerCase().replace(/\d/g, d => DIGIT[d]).replace(/[^a-z]/g, ''); if (w.length > 3 && w.endsWith('e')) w = w.slice(0, -1); // silent e
  const out = [];
  while (w) { const p = PAIRS.find(([k]) => w.startsWith(k)), m = p ? p[1] : LETTER[w[0]] ?? 'S'; w = w.slice(p ? p[0].length : 1); if (out.at(-1) !== m) out.push(m); }
  if (!out.length) out.push('S'); seen.set(word, out); return out;
}
// words: [[text, start, end], ...]. Returns a mouth, or null when nobody is talking (then the mood's own mouth shows).
export function mouthAt(words, u, loud = 1) {
  const w = words.find(q => u >= q[1] && u < q[2]); if (!w) return null;
  const s = spell(w[0]), x = clamp((u - w[1]) / Math.max(0.04, w[2] - w[1]), 0, 0.9999) * s.length, i = Math.floor(x), a = MOUTHS[s[i]];
  if (s[i] === 'M') return { ...a }; // closed means closed: no blending
  const b = MOUTHS[s[i + 1]] ?? a, k = s[i + 1] === 'M' ? 0 : clamp((x - i - 0.6) / 0.4) * 0.6, v = clamp(0.45 + 0.75 * loud, 0.4, 1.15);
  return { open: mix(a.open, b.open, k) * v, width: mix(a.width, b.width, k), teeth: a.teeth };
}
