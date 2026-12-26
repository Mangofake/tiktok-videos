// Timeline of Animalario ep20 (Inky, the octopus who escaped the aquarium) in the cartoon style: 32 shots timed to the
// narration words (words.json), with the camera grammar of the cartoon short (smootherstep glides 18-40 f, hard cuts on
// big reframes, every hold pushes in, 4-5 deg rolls on emphasis, impact kicks). Places: the sea off Napier (day), the
// aquarium hall (day / night), the drain pipe, and underwater in the open ocean.
import WORDS from "./words.json";

export const FPS = 30;
export const TOTAL = Math.round((WORDS as { duration: number }).duration * FPS);
export const D0 = 0;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const cleanW = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9ñ]/g, "");
/** frame at which word `w` (its nth time) starts in the voice */
export const W = (w: string, nth = 1) => {
  const hit = (WORDS as unknown as { words: [string, number, number][] }).words.filter((x) => cleanW(x[0]) === cleanW(w))[nth - 1];
  if (!hit) throw new Error(`word "${w}" (${nth}) not in words.json`);
  return Math.round(hit[1] * FPS);
};

// ---------------- places (world origins) ----------------
export const SEA: V3 = [0, 0, 0];       // Hawke Bay off Napier: reef ledge, boat
export const AQ: V3 = [400, 0, 0];      // aquarium hall (floor y = 0)
export const OC: V3 = [-400, 0, 0];     // open ocean, underwater: seabed y = -10, surface y = 0
export const PIPE: V3 = [800, 0, 0];    // the drain pipe (interior)
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const A = (x: number, y: number, z: number): V3 => add(AQ, [x, y, z]);
export const O = (x: number, y: number, z: number): V3 => add(OC, [x, y, z]);
export const S = (x: number, y: number, z: number): V3 => add(SEA, [x, y, z]);
export const Pp = (x: number, y: number, z: number): V3 => add(PIPE, [x, y, z]);

// aquarium layout: the main tank (Inky + Blotchy) faces +z; its glass box spans x -1.6..1.6, y 1.0..2.4, z -6.8..-5.2
export const TANK = { x0: -1.6, x1: 1.6, y0: 1.0, y1: 2.4, z0: -6.8, z1: -5.2 };
export const INKY_T: V3 = A(-0.35, 1.03, -6.05);     // Inky inside the tank
export const BLOT_T: V3 = A(0.85, 1.03, -6.25);      // Blotchy
export const DRAIN: V3 = A(3.6, 0, -3.0);            // floor drain
export const TANK_B: V3 = A(-5.2, 0, -6.0);          // Bermuda story: escapee's tank
export const TANK_C: V3 = A(-8.6, 0, -6.0);          // the neighbours' tank
export const REEF: V3 = S(0, 0.55, -8);              // reef ledge top
export const BOAT: V3 = S(5.2, 0, -5.2);
export const HOLE: V3 = O(3, -8.2, -6);              // rock ring underwater
export const PIPE_OUT: V3 = O(-6, -7.6, -8);         // pipe mouth on the rock wall
/** the pipe: from its top (under the drain) straight down a 1-in-3 slope, 50 m long; radius 0.9 */
export const PIPE_A: V3 = Pp(0, 0, 0), PIPE_B: V3 = Pp(0, -16, -48);
export const pipeAt = (u: number): V3 => [lerp(PIPE_A[0], PIPE_B[0], u), lerp(PIPE_A[1], PIPE_B[1], u), lerp(PIPE_A[2], PIPE_B[2], u)];

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night" | "deep";
export type Place = "sea" | "aqua" | "pipe" | "ocean";
export type ShotDef = { id: number; a: number; b: number; light: Light; place: Place };
const B = [0, 90, 200, 358, 555, 660, 775, 842, 950, 1088, 1190, 1350, 1488, 1700, 1831, 1980, 2140, 2300, 2410, 2530, 2775, 2930, 3020,
  3075, 3138, 3420, 3584, 3765, 3930, 4060, 4340, 4560, TOTAL];
const PL: [Place, Light][] = [
  ["aqua", "night"], ["aqua", "night"], ["aqua", "night"],
  ["sea", "day"], ["sea", "day"], ["sea", "day"], ["sea", "day"], ["aqua", "day"], ["aqua", "day"],
  ["aqua", "day"], ["aqua", "day"], ["aqua", "day"], ["aqua", "day"], ["aqua", "day"],
  ["aqua", "night"], ["aqua", "night"], ["aqua", "night"], ["aqua", "night"], ["aqua", "night"], ["aqua", "night"],
  ["aqua", "night"], ["aqua", "night"], ["pipe", "night"], ["ocean", "deep"], ["aqua", "day"], ["ocean", "deep"],
  ["ocean", "deep"], ["ocean", "deep"], ["aqua", "day"], ["aqua", "night"], ["aqua", "day"], ["ocean", "deep"],
];
export const SHOTS: ShotDef[] = PL.map(([place, light], i) => ({ id: i + 1, a: B[i], b: B[i + 1], light, place }));
export const XFADE: Record<number, number> = { 4: 8, 8: 8, 15: 10, 24: 6, 25: 8, 26: 8, 29: 8, 30: 8, 31: 8, 32: 10 };
export const FLASH_AT = 358;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- moving subjects ----------------
/** lid opening (0 closed .. 1 = a 14 cm gap), night shots only */
export const lidGap = (f: number) => (f < 1980 ? (f < 1831 && f >= 0 && f < 358 ? 1 : 0) : f < W("abierta") - 6 ? 0 : smooth((f - (W("abierta") - 6)) / 24));
/** Inky's escape path: out over the lid edge, down the tank's right side, across the floor to the drain */
export const escapeAt = (f: number): { p: V3; mode: "reach" | "crawl" | "idle" | "squeeze"; s: number } => {
  if (f < 2300) return { p: A(1.25, 1.03, -6.0), mode: "reach", s: 1 };
  if (f < 2410) { const u = smooth((f - 2300) / 100); return { p: [AQ[0] + lerp(1.55, 1.95, u), lerp(2.35, 0, u), -6.0 + lerp(0, 0.9, u)], mode: "crawl", s: 1 }; }
  if (f < 2530) { const u = (f - 2410) / 120; return { p: [AQ[0] + lerp(1.95, 3.15, u), 0, lerp(-5.1, -3.3, u)], mode: "crawl", s: 1 }; }
  if (f < 2930) return { p: [DRAIN[0] - 0.42, 0, DRAIN[2] - 0.05], mode: "idle", s: 1 };
  const u = smooth((f - 2930) / 80); return { p: [DRAIN[0], -0.9 * u, DRAIN[2]], mode: "squeeze", s: 1 - 0.35 * u };
};

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mixC = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mixC(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
/** camera around a target: az 0 = from +z looking toward -z, + = from the east (+x); el in degrees */
const orb = (t: V3, dist: number, az: number, el: number, lookY = 0): [V3, V3] => {
  const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180;
  return [[t[0] + dist * Math.sin(a) * Math.cos(e), t[1] + lookY + dist * Math.sin(e), t[2] + dist * Math.cos(a) * Math.cos(e)], [t[0], t[1] + lookY, t[2]]];
};
const P = (t: V3, dist: number, az: number, el: number, lookY: number, f0: number, rate = 0.0022, rest: Partial<Cam> = {}, punch = 0, n = 35) =>
  (f: number): Shot => { const [p, l] = orb(t, dist, az, el, lookY); return dolly(p, l, pushK(f, f0, rate, punch, n), { fov: 40, ...rest }); };
/** follow a moving target */
const F = (tf: (f: number) => V3, dist: number, az: number, el: number, lookY: number, rest: Partial<Cam> = {}) =>
  (f: number): Shot => { const [p, l] = orb(tf(f), dist, az, el, lookY); return { pos: p, look: l, fov: 40, ...rest }; };
const esc = (f: number) => escapeAt(f).p;
const swimAway = (f: number): V3 => { const u = (f - 3420) / 164; return O(-1 + 3.2 * u, -6.4 + 0.8 * u, -5 - 4 * u); };
export const inkyOcean = (f: number): V3 => (f < 3584 ? swimAway(f) : f < 3765 ? O(0.4 + 0.002 * (f - 3584), -6.6, -6) : f < 3930 ? O(HOLE[0] - OC[0] - 1.5 + 3.0 * smooth((f - 3800) / 90), -8.35, -6) : O(0, -8.6, -5.6));
export const pipeU = (f: number) => clamp01((f - 3020) / 55);

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: P(A(0.8, 1.7, -6), 5.0, 18, 8, 0, 0, 0.0024, { fov: 42 }) }, { f: W("acuario") - 10, dur: 30, s: P(A(1.25, 1.8, -6), 2.6, 25, 14, 0.2, W("acuario"), 0.003, { fov: 38 }) }],
  2: [{ f: 90, s: F((f) => A(2.0 + 0.4 * smooth((f - 90) / 110), 0, -4.6 + 0.4 * smooth((f - 90) / 110)), 2.2, 40, 4, 0.25, { fov: 40, roll: 0.04 }) }],
  3: [{ f: 200, s: P(add(INKY_T, [0, 0, 0]), 2.1, 6, 4, 0.55, 200, 0.003, { fov: 36 }) }, { f: W("final") - 8, dur: 22, s: P(INKY_T, 1.25, 0, 2, 0.58, W("final"), 0.003, { fov: 34, roll: -0.045 }, 0.006, 30) }],
  4: [{ f: 358, s: P(REEF, 16, -10, 12, 0.4, 358, 0.0018, { fov: 44 }) }, { f: W("pania") - 16, dur: 30, s: P(REEF, 4.2, 15, 8, 0.4, W("pania"), 0.0025, { fov: 40 }) }],
  5: [{ f: 555, s: P(add(REEF, [1.4, 0, -0.2]), 3.6, 25, 10, 0.4, 555, 0.0025, { fov: 40 }) }, { f: W("trampa") - 6, cut: true, s: P(add(REEF, [1.4, 0, -0.2]), 2.2, 5, 6, 0.4, W("trampa") - 6, 0.003, { fov: 38, roll: 0.04 }, 0.006, 30) }],
  6: [{ f: 660, s: P(add(REEF, [1.4, 0, -0.2]), 1.35, -10, 4, 0.45, 660, 0.003, { fov: 34 }) }],
  7: [{ f: 775, s: P(add(BOAT, [0.8, 0, 0]), 4.8, 15, 8, 1.2, 775, 0.0022, { fov: 40 }) }],
  8: [{ f: 842, s: P(A(0.4, 0, -5.4), 10, 8, 12, 1.5, 842, 0.0018, { fov: 44 }) }],
  9: [{ f: 950, s: P(A(0.6, 0, -4.6), 4.2, 25, 8, 1.6, 950, 0.0022, { fov: 40 }) }, { f: W("cualquiera") - 14, dur: 26, s: P(INKY_T, 1.4, 5, 2, 0.58, W("cualquiera"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 30) }],
  10: [{ f: 1088, s: P(INKY_T, 2.4, -12, 4, 0.55, 1088, 0.0025, { fov: 38 }) }],
  11: [{ f: 1190, s: P(add(INKY_T, [0.35, 0, 0]), 2.0, 20, 2, 0.6, 1190, 0.0028, { fov: 36 }) }, { f: W("limites") - 12, dur: 24, s: P(add(INKY_T, [0.6, 0, 0]), 1.6, 30, 2, 0.6, W("limites"), 0.003, { fov: 34, roll: -0.04 }) }],
  12: [{ f: 1350, s: P(add(INKY_T, [0.6, 0, -0.1]), 2.8, 0, 4, 0.5, 1350, 0.0022, { fov: 38 }) }, { f: W("blotchy") - 10, dur: 22, s: P(BLOT_T, 1.5, 10, 4, 0.45, W("blotchy"), 0.003, { fov: 34 }) }],
  13: [{ f: 1488, s: P(add(INKY_T, [0.15, 0, 0.45]), 2.2, 0, 2, 0.5, 1488, 0.003, { fov: 36 }) }, { f: W("estudiando") - 12, dur: 30, s: P(A(0, 1.7, -6), 4.4, 30, 6, 0, W("estudiando"), 0.0018, { fov: 40 }) }],
  14: [{ f: 1700, s: P(add(INKY_T, [0.15, 0, 0.45]), 2.4, -6, 3, 0.5, 1700, 0.0025, { fov: 38 }, 0.005, 30) }],
  15: [{ f: 1831, s: P(A(0, 0, -5), 9, -25, 12, 1.4, 1831, 0.0018, { fov: 44 }) }],
  16: [{ f: 1980, s: P(A(1.1, 2.1, -5.7), 2.6, 20, 22, 0, 1980, 0.0025, { fov: 38 }) }, { f: W("rendija") - 10, dur: 22, s: P(A(1.4, 2.35, -5.8), 1.7, 30, 28, 0, W("rendija"), 0.003, { fov: 36, roll: 0.045 }, 0.006, 30) }],
  17: [{ f: 2140, s: P(A(1.2, 2.05, -5.4), 2.6, 5, 6, 0, 2140, 0.0025, { fov: 38 }) }, { f: W("puerta") - 10, dur: 22, s: P(A(1.35, 2.2, -5.4), 1.9, 15, 6, 0, W("puerta"), 0.003, { fov: 36 }, 0.006, 30) }],
  18: [{ f: 2300, s: F(esc, 2.8, 50, 6, 0.4, { fov: 40 }) }],
  19: [{ f: 2410, s: F(esc, 1.8, 70, 3, 0.25, { fov: 38, roll: -0.03 }) }],
  20: [{ f: 2530, s: P(add(DRAIN, [-0.3, 0, 0]), 3.0, 70, 12, 0.3, 2530, 0.0022, { fov: 38 }) }, { f: W("agujero") - 8, dur: 22, s: P(add(DRAIN, [-0.3, 0, 0]), 2.1, 55, 20, 0.25, W("agujero"), 0.003, { fov: 36 }, 0.006, 30) },
    { f: W("reglas") - 20, dur: 26, s: P(add(DRAIN, [-0.42, 0, -0.05]), 1.3, 60, 6, 0.45, W("reglas"), 0.003, { fov: 34, roll: 0.045 }) }],
  21: [{ f: 2775, s: P(DRAIN, 1.1, 10, 62, 0, 2775, 0.003, { fov: 36 }) }],
  22: [{ f: 2930, s: P(DRAIN, 1.6, 40, 24, 0.1, 2930, 0.003, { fov: 38 }) }],
  23: [{ f: 3020, s: (f) => { const u = pipeU(f), p = pipeAt(Math.max(0, u - 0.06)), l = pipeAt(Math.min(1, u + 0.04)); return { pos: [p[0], p[1] + 0.25, p[2]], look: [l[0], l[1] - 0.1, l[2]], fov: 56, roll: 0.06 * Math.sin(f / 5) }; } }],
  24: [{ f: 3075, s: P(add(PIPE_OUT, [2.0, 0, 0]), 3.8, 20, 6, 0.6, 3075, 0.003, { fov: 42 }) }],
  25: [{ f: 3138, s: P(A(0, 0, -4.8), 7.6, 0, 8, 1.3, 3138, 0.002, { fov: 44 }) }, { f: W("rastro") - 10, cut: true, s: P(A(2.2, 0, -4.6), 3.6, 60, 30, 0, W("rastro") - 10, 0.0022, { fov: 40 }) },
    { f: W("desague", 2) - 14, dur: 28, s: P(DRAIN, 2.2, 40, 34, 0, W("desague", 2), 0.0025, { fov: 38 }) }],
  26: [{ f: 3420, s: F((f) => add(swimAway(f), [-0.6, 0, 0.4]), 4.6, 160, 4, 0.4, { fov: 42 }) }],
  27: [{ f: 3584, s: P(O(0.5, -6.6, -6), 2.2, 10, 4, 0.5, 3584, 0.0025, { fov: 38 }) }, { f: W("pico") - 10, dur: 22, s: P(O(0.6, -6.6, -6), 1.3, 0, 0, 0.5, W("pico"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 30) }],
  28: [{ f: 3765, s: P(HOLE, 3.4, 15, 6, 0.4, 3765, 0.0025, { fov: 40 }) }],
  29: [{ f: 3930, s: P(A(0.75, 0, -5.1), 3.4, 85, 4, 1.45, 3930, 0.0022, { fov: 40 }) }, { f: W("caras") - 10, dur: 22, s: P(A(0.75, 0, -5.1), 2.6, 95, 3, 1.45, W("caras"), 0.0025, { fov: 38, roll: -0.04 }) }],
  30: [{ f: 4060, s: P(A(-6.9, 0, -6), 6.5, 15, 10, 1.6, 4060, 0.002, { fov: 42 }) }, { f: W("comerse") - 14, dur: 26, s: P(add(TANK_C, [0, 0, 0]), 2.6, 10, 8, 1.6, W("comerse"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 30) }],
  31: [{ f: 4340, s: P(A(0.6, 0, -5.2), 6.0, -10, 10, 1.5, 4340, 0.0018, { fov: 42 }) }, { f: W("vigilarian") - 14, dur: 26, s: P(A(0.75, 0, -5.1), 3.0, 85, 4, 1.45, W("vigilarian"), 0.0025, { fov: 38 }) }],
  32: [{ f: 4560, s: P(O(0, -8.6, -5.6), 2.6, 0, 4, 0.5, 4560, 0.0025, { fov: 38 }) }, { f: W("sigueme", 2) - 16, dur: 34, s: P(O(0, -8.6, -5.6), 4.6, 10, 6, 0.8, W("sigueme", 2), 0.0015, { fov: 42 }) }],
};

// impact kicks (flip sign every frame, decay over 7 f)
const KICKS: [number, number][] = [[W("trampa") / FPS, 0.5], [W("puerta") / FPS, 0.5], [W("reglas") / FPS, 0.6], [W("mar", 2) / FPS, 0.6], [W("pico") / FPS, 0.5]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f), a = kickAt(f / FPS);
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a;
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};

// ---------------- lens: depth of field ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
const D = (f: number, cInf: number, dur?: number): Dof => ({ f, cInf, dur });
export const DOF: Dof[] = [
  D(0, 9), D(90, 12), D(200, 15), D(358, 0), D(W("pania") - 16, 10, 30), D(555, 12), D(660, 15), D(775, 6), D(842, 0), D(950, 9), D(1088, 13),
  D(1190, 14), D(1350, 12), D(1488, 16), D(W("estudiando") - 12, 8, 30), D(1700, 14), D(1831, 0), D(1980, 13), D(2140, 12), D(2300, 10),
  D(2410, 13), D(2530, 11), D(2775, 12), D(2930, 12), D(3020, 0), D(3075, 8), D(3138, 10), D(3420, 6), D(3584, 12), D(3765, 9),
  D(3930, 13), D(4060, 8), D(4340, 6), D(W("vigilarian") - 14, 12, 26), D(4560, 12), D(W("sigueme", 2) - 16, 6, 34),
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
