// Small number helpers. Everything on screen is a function of time, so these get used everywhere.
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// goes a little past the target and settles: what makes a pose change feel alive
export const overshoot = (x, s = 1.4) => { x = clamp(x) - 1; return 1 + (s + 1) * x * x * x + s * x * x; };
// the same "random" number for the same input, so frame 100 looks identical every time it is drawn
export const hash = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
// blends numbers, arrays and flat objects of them
export function blend(a, b, k) {
  if (typeof b === 'number') return mix(a ?? 0, b, k);
  if (Array.isArray(b)) return b.map((v, i) => mix(a?.[i] ?? 0, v, k));
  if (b && typeof b === 'object') { const o = { ...a }; for (const n in b) o[n] = blend(a?.[n], b[n], k); return o; }
  return k > 0.5 ? b : a ?? b;
}
