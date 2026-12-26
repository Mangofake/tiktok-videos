// Timeline of the Animalario capybara episode: 35 shots timed to the voice words (words.json), with the camera grammar
// of the bridge short (cartoon-3d-short): symmetric smootherstep glides 18-40 f, reframes bigger than ~half a frame are
// hard cuts, every hold pushes in 0.15-0.35 %/f (0.6 %/f on punch words), 4-5 deg rolls on emphasis beats, impact
// kicks that flip sign every frame and decay over 7 f, no hand-held float. Places: river (llanos), Japan zoo, town, Rome.
import WORDS from "./words.json";

export const FPS = 30;
export const TOTAL = Math.round((WORDS as { duration: number }).duration * FPS);
export const D0 = 0; // ground height used by build.ts houses
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
const cleanW = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9ñ]/g, "");
/** frame at which word `w` (its nth time) starts in the voice */
export const W = (w: string, nth = 1) => {
  const hit = (WORDS as unknown as { words: [string, number, number][] }).words.filter((x) => cleanW(x[0]) === cleanW(w))[nth - 1];
  if (!hit) throw new Error(`word "${w}" (${nth}) not in words.json`);
  return Math.round(hit[1] * FPS);
};

// ---------------- places (world origins) ----------------
export const BANK = 0.5;          // north/south bank height over the river surface (y = 0)
export const RIVER_Z = 9.5;       // water between z = -9.5 and +9.5
export const JP: V3 = [400, 0, 0];   // Japan zoo
export const TOWN: V3 = [-400, 0, 0]; // colonial town (Venezuela)
export const ROME: V3 = [-800, 0, 0]; // Vatican
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Place = "river" | "japan" | "town" | "rome";
export type ShotDef = { id: number; a: number; b: number; light: Light; place: Place };
const B = [0, 66, 186, 373, 479, 602, 706, 780, 912, 1043, 1134, 1225, 1403, 1553, 1653, 1774, 1894, 2071, 2207, 2348, 2464, 2635,
  2780, 2927, 3048, 3211, 3432, 3540, 3632, 3752, 3891, 3943, 4085, 4239, 4344, TOTAL];
const PL: [Place, Light][] = [
  ["river", "day"], ["town", "day"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"],
  ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "day"],
  ["river", "day"], ["river", "golden"], ["river", "golden"], ["river", "day"], ["river", "day"], ["river", "day"], ["river", "golden"],
  ["japan", "golden"], ["japan", "golden"], ["japan", "golden"], ["japan", "golden"], ["japan", "golden"],
  ["river", "day"], ["town", "day"], ["rome", "golden"], ["rome", "golden"], ["town", "day"], ["river", "day"], ["river", "day"], ["river", "golden"],
];
export const SHOTS: ShotDef[] = PL.map(([place, light], i) => ({ id: i + 1, a: B[i], b: B[i + 1], light, place }));
/** crossfades (frames) at place / time-of-day changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 2: 6, 3: 6, 17: 8, 19: 8, 22: 8, 23: 8, 28: 8, 29: 6, 30: 8, 32: 8, 33: 6, 35: 8 };
export const FLASH_AT = 186;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story positions (river) ----------------
export const HERO: V3 = [0, BANK, -14];              // hero capybara on the north bank
export const LINEUP: V3 = [9, BANK, -14];            // size comparisons
export const PELLETS: V3 = [-8, BANK, -15.2];
export const ENTRY: V3 = [-14, BANK, -13];           // walks into the water from here
export const SWIM: V3 = [-14, 0, -4];                // swimming spot
export const JAG: V3 = [-21, BANK, -12.2];
export const BIRDS: V3 = [16, BANK, -16];
export const FISHY: V3 = [6, 0, -3];                 // swims among fish (dato 5)
/** the walk into the river: x along the bank, then down the slope into the water (shot 10) */
export const entryPath = (f: number): V3 => {
  const u = clamp01((f - 1043) / 80);
  return [ENTRY[0] + 0.6 * u, BANK - 1.0 * smooth((u - 0.45) / 0.55), ENTRY[2] + 6.5 * u];
};
export const DIVE = W("sumerge");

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
/** push-in factor since f0 (the subject grows ~rate per frame); punch raises it with 8 f soft edges for n frames */
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
/** camera around a target: az 0 = from +z (south) looking north, + = from the east; el in degrees */
const orb = (t: V3, dist: number, az: number, el: number, lookY = 0): [V3, V3] => {
  const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180;
  return [[t[0] + dist * Math.sin(a) * Math.cos(e), t[1] + lookY + dist * Math.sin(e), t[2] + dist * Math.cos(a) * Math.cos(e)], [t[0], t[1] + lookY, t[2]]];
};
/** framing that pushes in from frame f0 */
const P = (t: V3, dist: number, az: number, el: number, lookY: number, f0: number, rate = 0.0022, rest: Partial<Cam> = {}, punch = 0, n = 35) =>
  (f: number): Shot => { const [p, l] = orb(t, dist, az, el, lookY); return dolly(p, l, pushK(f, f0, rate, punch, n), { fov: 40, ...rest }); };

const J = (x: number, y: number, z: number): V3 => add(JP, [x, y, z]);
const T = (x: number, y: number, z: number): V3 => add(TOWN, [x, y, z]);
const R = (x: number, y: number, z: number): V3 => add(ROME, [x, y, z]);
export const HEAD = (p: V3, side = 1): V3 => [p[0] + 0.4 * side, p[1], p[2]];
const sinkY = (f: number) => (f < DIVE ? -0.36 : -0.36 - 1.4 * smooth((f - DIVE) / 14));

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: P(add(HERO, [0.15, 0, 0]), 5.2, 15, 6, 0.38, 0, 0.0028, { fov: 40 }) }, { f: 30, dur: 30, s: P(HEAD(HERO), 1.9, 30, 4, 0.42, 30, 0.003, { fov: 36, roll: 0.04 }) }],
  2: [{ f: 66, s: P(T(6, 0, -4.6), 5.0, 0, 14, 0.9, 66, 0.0025, { fov: 40 }) }, { f: W("cuaresma") - 12, dur: 24, s: P(T(6, 0.6, -4.6), 3.6, 0, 11, 0.85, W("cuaresma"), 0.002, { fov: 36 }, 0.006, 30) }],
  3: [{ f: 186, s: P([0, BANK, -20], 30, 10, 34, 0, 186, 0.0018, { fov: 46 }) }, { f: W("ultimo") - 14, dur: 28, s: P([0, BANK, -18], 18, 25, 22, 0.4, W("ultimo"), 0.002, { fov: 44, roll: -0.035 }) }],
  4: [{ f: 373, s: P(add(HERO, [-0.3, 0, 0]), 6.2, 8, 2, 0.4, 373, 0.003, { fov: 40 }) }, { f: W("grande") - 10, dur: 22, s: P(add(HERO, [-0.1, 0, 0]), 4.8, 0, -2, 0.4, W("grande"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 30) }],
  5: [{ f: 479, s: P(add(LINEUP, [1.0, 0, 0]), 7.0, 0, 6, 0.85, 479, 0.0022, { fov: 40 }) }, { f: W("sesenta") - 12, dur: 24, s: P(add(LINEUP, [1.0, 0, 0]), 5.6, 12, 8, 0.75, W("sesenta"), 0.0025, { fov: 40 }) }],
  6: [{ f: 602, s: P(add(LINEUP, [1.05, 0, 0]), 6.4, -8, 6, 0.4, 602, 0.0022, { fov: 40 }) }, { f: W("cuyo") - 6, cut: true, s: P(add(LINEUP, [0.4, 0, 0.75]), 1.7, 20, 4, 0.16, W("cuyo") - 6, 0.003, { fov: 36, roll: -0.04 }) }],
  7: [{ f: 706, s: P(add(LINEUP, [-0.75, 0, 0.1]), 8.2, 10, 6, 0.45, 706, 0.0025, { fov: 40 }, 0.006, 30) }],
  8: [{ f: 780, s: P([0, BANK, -22], 22, -15, 30, 0, 780, 0.0018, { fov: 44 }) }, { f: W("cien") - 16, dur: 34, s: P([0, BANK, -24], 32, -5, 40, 0, W("cien"), 0.0012, { fov: 46 }) }],
  9: [{ f: 912, s: P(HEAD(HERO), 1.8, 40, 6, 0.42, 912, 0.0025, { fov: 36 }) }, { f: W("esconde") - 10, dur: 24, s: P(HEAD(HERO), 1.45, 55, 3, 0.42, W("esconde"), 0.003, { fov: 34, roll: 0.04 }) }],
  10: [{ f: 1043, s: (f) => { const p = entryPath(f); return dolly([p[0] + 3.2, 1.1, p[2] + 3.6], [p[0] + 0.2, 0.3, p[2]], pushK(f, 1043, 0.002), { fov: 42 }); } }],
  11: [{ f: 1134, s: P([-12, BANK, -12.6], 1.3, 10, 40, 0, 1134, 0.003, { fov: 34 }) }, { f: W("pato") - 12, dur: 22, s: P([-11.2, BANK, -12.6], 2.2, 15, 25, 0.2, W("pato"), 0.0025, { fov: 38 }) }],
  12: [{ f: 1225, s: P(add(HEAD(SWIM), [0.35, 0, 0]), 3.8, 25, 6, 0.3, 1225, 0.0025, { fov: 38 }) }, { f: W("escondido") - 14, dur: 26, s: P(add(HEAD(SWIM), [0.3, 0, 0]), 2.6, 10, 4, 0.25, W("escondido"), 0.003, { fov: 36, roll: -0.04 }) }],
  13: [{ f: 1403, s: P(add(JAG, [2.0, 0, 3.0]), 8.0, 30, 8, 0.6, 1403, 0.0022, { fov: 42 }) }, { f: W("jaguar"), cut: true, s: P(add(JAG, [0.35, 0, 0]), 5.4, 20, 3, 0.45, W("jaguar"), 0.003, { fov: 40 }, 0.006, 25) },
    { f: DIVE - 4, cut: true, s: P([-17, 0.2, -7], 9, 20, 9, 0.6, DIVE - 4, 0.0025, { fov: 40 }) }],
  14: [{ f: 1553, s: P(add(SWIM, [0.75, 0, 0]), 1.6, 20, 2, 0.05, 1553, 0.0028, { fov: 34 }) }],
  15: [{ f: 1653, s: P(HEAD(HERO), 1.8, 0, 2, 0.42, 1653, 0.0025, { fov: 34 }) }, { f: W("escuchar") - 12, dur: 24, s: P(HEAD(HERO), 1.45, -10, 2, 0.42, W("escuchar"), 0.003, { fov: 32, roll: -0.045 }, 0.006, 30) }],
  16: [{ f: 1774, s: P(add(PELLETS, [0.35, 0, 0]), 3.0, 20, 16, 0.25, 1774, 0.0025, { fov: 40 }) }, { f: W("caca") - 4, cut: true, s: P(add(PELLETS, [0.1, 0, 0]), 1.5, 25, 18, 0.12, W("caca") - 4, 0.003, { fov: 36, roll: 0.04 }, 0.006, 25) }],
  17: [{ f: 1894, s: P([2, BANK, -16], 9, -25, 12, 0.6, 1894, 0.002, { fov: 42 }) }, { f: W("veces") - 14, dur: 28, s: P(HERO, 3.4, 15, 6, 0.4, W("veces"), 0.0025, { fov: 40 }) }],
  18: [{ f: 2071, s: P(HEAD(HERO), 2.0, 25, 4, 0.4, 2071, 0.0028, { fov: 36 }) }, { f: W("vaca") - 10, dur: 22, s: P(HEAD(HERO), 1.5, 10, 2, 0.4, W("vaca"), 0.003, { fov: 34, roll: 0.04 }) }],
  19: [{ f: 2207, s: P(add(HERO, [0.6, 0, 0]), 1.2, 35, 2, 0.38, 2207, 0.003, { fov: 34 }, 0.006, 30) }],
  20: [{ f: 2348, s: P(add(BIRDS, [0, 0, 0]), 4.2, 15, 10, 0.4, 2348, 0.0022, { fov: 40 }) }, { f: W("silla") - 12, dur: 24, s: P(BIRDS, 3.0, 25, 14, 0.4, W("silla"), 0.0025, { fov: 38, roll: -0.04 }) }],
  21: [{ f: 2464, s: P(add(BIRDS, [-0.2, 0, 0]), 1.6, 20, 18, 0.5, 2464, 0.003, { fov: 34 }) }, { f: W("acuesta") - 12, dur: 24, s: P(BIRDS, 2.6, 10, 12, 0.35, W("acuesta"), 0.0025, { fov: 38 }) }],
  22: [{ f: 2635, s: P([4, BANK, -16], 10, 20, 14, 0.4, 2635, 0.0015, { fov: 42 }) }, { f: W("bonito") - 16, dur: 36, s: P([4, BANK, -21], 14, 35, 9, 0.7, W("bonito"), 0.001, { fov: 46 }) }],
  23: [{ f: 2780, s: P(J(0, 0, -6), 26, 20, 26, 1, 2780, 0.0018, { fov: 44 }) }, { f: W("termales") - 14, dur: 28, s: P(J(0, 0, -6), 11, 10, 18, 0.5, W("termales"), 0.002, { fov: 42 }) }],
  24: [{ f: 2927, s: P(J(7, 0, 2), 10, 30, 14, 1, 2927, 0.002, { fov: 42 }) }, { f: W("zoologico") - 12, dur: 24, s: P(J(7.5, 0, 2), 6.5, 10, 10, 1, W("zoologico"), 0.0022, { fov: 40, roll: 0.035 }) }],
  25: [{ f: 3048, s: P(J(8.5, 0, 2.5), 4.4, 25, 10, 1.0, 3048, 0.0025, { fov: 40 }) }, { f: W("capibaras", 2) - 10, cut: true, s: P(J(7.9, 0, 2.3), 3.4, 40, 14, 0.35, W("capibaras", 2) - 10, 0.0028, { fov: 38 }, 0.006, 30) }],
  26: [{ f: 3211, s: P(J(-1, 0.25, -6), 3.2, 15, 8, 0.35, 3211, 0.0025, { fov: 38 }) }, { f: W("yuzu") - 12, cut: true, s: P(J(0.6, 0.25, -5.4), 1.6, 25, 6, 0.42, W("yuzu") - 12, 0.003, { fov: 34, roll: 0.04 }, 0.006, 30) }],
  27: [{ f: 3432, s: P(J(0, 0, -6), 8, 0, 18, 0.5, 3432, 0.0015, { fov: 42 }) }, { f: W("zoologicos") - 14, dur: 30, s: P(J(0, 0, -6), 12, -10, 24, 0.5, W("zoologicos"), 0.001, { fov: 44 }) }],
  28: [{ f: 3540, s: P(HEAD(FISHY), 3.4, 20, 4, 0.25, 3540, 0.0028, { fov: 40 }, 0.006, 30) }],
  29: [{ f: 3632, s: P(T(-4, 0, -10), 8.6, 15, 10, 1.0, 3632, 0.0022, { fov: 40 }) }, { f: W("vaticano") - 12, dur: 22, s: P(T(-4, 0.9, -10), 2.4, 5, 30, 0.1, W("vaticano"), 0.0025, { fov: 36 }) }],
  30: [{ f: 3752, s: P(R(0, 0, -40), 78, 8, 6, 18, 3752, 0.0016, { fov: 44 }) }, { f: W("patas") - 10, cut: true, s: P(R(0, 0, -8), 3.8, 15, 6, 1.35, W("patas") - 10, 0.0025, { fov: 40 }) }],
  31: [{ f: 3891, s: P(R(0, 0, -8), 2.2, 10, 4, 1.55, 3891, 0.003, { fov: 36, roll: 0.045 }, 0.006, 30) }],
  32: [{ f: 3943, s: P(T(6, 0, -4.6), 5.2, 0, 14, 0.9, 3943, 0.0022, { fov: 40 }) }, { f: W("cuaresma", 2) - 12, dur: 24, s: P(T(6, 0.6, -4.6), 3.6, 0, 11, 0.85, W("cuaresma", 2), 0.0025, { fov: 36 }) }],
  33: [{ f: 4085, s: P([2, BANK, -20], 16, -20, 20, 0.4, 4085, 0.0018, { fov: 44 }) }, { f: W("regulada") - 12, dur: 24, s: P(add(LINEUP, [2.4, 0, 0.3]), 4.0, -10, 6, 0.9, W("regulada"), 0.0022, { fov: 40 }) }],
  34: [{ f: 4239, s: P(HEAD(FISHY), 3.6, 30, 4, 0.25, 4239, 0.0025, { fov: 40 }) }, { f: W("pez") - 10, dur: 22, s: P(HEAD(FISHY), 2.4, 15, 3, 0.25, W("pez"), 0.003, { fov: 36, roll: -0.045 }, 0.006, 30) }],
  35: [{ f: 4344, s: P([0, BANK, -16], 12, 10, 10, 0.5, 4344, 0.0015, { fov: 42 }) }, { f: W("sigueme") - 16, dur: 40, s: P([0, BANK, -22], 15, 20, 9, 0.7, W("sigueme"), 0.001, { fov: 46 }) }],
};
export const subjectY = { sinkY };

// impact kicks (flip sign every frame, decay over 7 f)
const KICKS: [number, number][] = [[W("caca") / FPS, 0.6], [W("si", 3) / FPS, 0.8], [W("jaguar") / FPS, 0.5], [W("pez") / FPS, 0.6]];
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
// cInf px at 1080 (lensblur.ts): CU 12-16, MS 10-12, wides/aerials 0. Focus = the camera look point unless given.
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
const D = (f: number, cInf: number, dur?: number): Dof => ({ f, cInf, dur });
export const DOF: Dof[] = [
  D(0, 14), D(66, 10), D(186, 0), D(373, 13), D(479, 10), D(602, 10), D(W("cuyo") - 6, 15), D(706, 11), D(780, 0), D(912, 15),
  D(1043, 8), D(1134, 15), D(1225, 12), D(1403, 9), D(1553, 15), D(1653, 15), D(1774, 12), D(1894, 6), D(2071, 14), D(2207, 16),
  D(2348, 10), D(2464, 14), D(2635, 0), D(2780, 0), D(2927, 7), D(3048, 10), D(3211, 13), D(3432, 0), D(3540, 13), D(3632, 10),
  D(3752, 0), D(W("patas") - 10, 11), D(3891, 14), D(3943, 11), D(4085, 0), D(W("regulada") - 12, 10, 24), D(4239, 13), D(4344, 6),
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
