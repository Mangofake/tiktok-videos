// Timeline of the Animalario tapir episode (ep23): 41 shots timed to the voice words (words.json), with the camera grammar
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
export const TOWN: V3 = [-400, 0, 0]; // town (unused in this episode)
export const ROME: V3 = [-800, 0, 0]; // (unused in this episode)
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type Place = "river" | "japan" | "town" | "rome";
export type ShotDef = { id: number; a: number; b: number; light: Light; place: Place };
const B = [0, 52, 114, 219, 285, 372, 522, 650, 677, 799, 940, 1014, 1105, 1197, 1331, 1479, 1604, 1737, 1803, 1936, 2031, 2161, 2243,
  2401, 2521, 2584, 2736, 2837, 2904, 2986, 3087, 3262, 3405, 3496, 3683, 3895, 4095, 4209, 4417, 4598, 4766, TOTAL];
const d = "day", g = "golden";
const PL: [Place, Light][] = [
  ["river", d], ["river", d], ["japan", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d],
  ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d],
  ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d],
  ["river", d], ["river", d], ["river", g], ["river", d], ["japan", d], ["japan", d], ["japan", d], ["japan", d], ["japan", d], ["river", g], ["river", d],
];
export const SHOTS: ShotDef[] = PL.map(([place, light], i) => ({ id: i + 1, a: B[i], b: B[i + 1], light, place }));
/** crossfades (frames) at place / time-of-day changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 3: 6, 33: 8, 34: 8, 35: 8, 40: 8, 41: 8 };
export const FLASH_AT = 219;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story positions (river) ----------------
export const HERO: V3 = [0, BANK, -14];              // hero tapir on the north bank
export const LINEUP: V3 = [9, BANK, -14];            // comparisons
export const PELLETS: V3 = [-8, BANK, -15.2];        // dung piles + sprouts
export const SWIM: V3 = [-14, 0, -4];                // dive spot (jaguar)
export const JAG: V3 = [-21, BANK, -12.2];
export const BIRDS: V3 = [16, BANK, -16];            // the fruit branch
export const NEST: V3 = [24, BANK, -15];             // mother + baby among bushes
export const FISHY: V3 = [6, 0, -3];                 // open-water swimming
export const WADE: V3 = [-10, -0.5, -9.6];           // standing in the shallows
export const TAPIR_M = 0.0022;
export const swimPath = (f: number, f0: number, p0: V3, v = 0.35): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
/** hero walk among the sprouts (shot 29) and mother + baby walk (shot 34) */
export const walkPath = (f: number, f0: number, p0: V3, v = 0.45): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
export const DIVE = W("esconde");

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
export const HEAD = (p: V3, side = 1): V3 => [p[0] + 0.5 * side, p[1], p[2]];
const sinkY = (f: number) => (f < DIVE ? -0.42 : -0.42 - 1.4 * smooth((f - DIVE) / 14));
const tr = (f0: number, p0: V3, v: number, off: V3, dist: number, az: number, el: number, lookY: number, fov = 40) => (f: number): Shot => {
  const p = add(walkPath(f, f0, p0, v), off), [c, l] = orb(p, dist, az, el, lookY);
  return dolly(c, l, pushK(f, f0, 0.0015), { fov });
};

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: P(add(HERO, [0.75, 0, 0]), 3.3, 28, 4, 0.5, 0, 0.003, { fov: 36 }) }],
  2: [{ f: 52, s: tr(52, [SWIM[0] - 1, -0.62, SWIM[2]], 0.3, [0.4, 0, 0], 4.6, 18, 7, 0.6, 40) }],
  3: [{ f: 114, s: P(J(5.7, 0, 1.5), 6.4, 15, 6, 0.95, 114, 0.0025, { fov: 40 }) }, { f: W("pesadillas") - 12, dur: 24, s: P(J(5.6, 0, 1.5), 4.8, 10, 5, 0.9, W("pesadillas"), 0.003, { fov: 38, roll: 0.04 }) }],
  4: [{ f: 219, s: P(add(HERO, [0, 0, -2]), 17, 10, 16, 0.3, 219, 0.0018, { fov: 46 }) }],
  5: [{ f: 285, s: P(add(HERO, [0.2, 0, 0]), 6.0, -12, 4, 0.5, 285, 0.0025, { fov: 40 }) }, { f: W("loco") - 10, dur: 22, s: P(add(HERO, [0.4, 0, 0]), 4.2, -6, 2, 0.5, W("loco"), 0.003, { fov: 38, roll: -0.04 }, 0.006, 30) }],
  6: [{ f: 372, s: P(add(HERO, [0.35, 0, 0]), 5.6, 5, 3, 0.5, 372, 0.0025, { fov: 40 }) }, { f: W("viviente") - 10, dur: 22, s: P(add(HERO, [0.45, 0, 0]), 4.4, 15, 2, 0.5, W("viviente"), 0.003, { fov: 38, roll: 0.04 }) }],
  7: [{ f: 522, s: tr(522, HERO, 0.18, [0.3, 0, 0], 6.5, 35, 5, 0.7, 42) }],
  8: [{ f: 650, s: P(add(LINEUP, [0.6, 0, 0.15]), 8.0, 0, 5, 0.55, 650, 0.003, { fov: 40 }, 0.006, 25) }],
  9: [{ f: 677, s: P(add(LINEUP, [0.3, 0, -2.5]), 13, 0, 6, 1.0, 677, 0.0018, { fov: 42 }) }, { f: W("rinoceronte") - 8, dur: 30, s: P(add(LINEUP, [0.6, 0, -2.5]), 11.5, -6, 6, 1.0, W("rinoceronte"), 0.0022, { fov: 42 }) }],
  10: [{ f: 799, s: P(add(LINEUP, [0.6, 0, 0]), 9.8, 0, 6, 0.5, 799, 0.0022, { fov: 40 }) }, { f: W("doscientos") - 12, dur: 24, s: P(add(LINEUP, [0.6, 0, 0]), 8.8, 10, 7, 0.45, W("doscientos"), 0.0025, { fov: 40 }) }],
  11: [{ f: 940, s: P(add(LINEUP, [0.2, 0, 0]), 5.6, -8, 6, 0.5, 940, 0.0025, { fov: 40 }) }],
  12: [{ f: 1014, s: P(add(HERO, [0, 0, -1]), 13, -15, 10, 0.5, 1014, 0.0018, { fov: 44 }) }],
  13: [{ f: 1105, s: P(add(LINEUP, [1.15, 0, 0.2]), 12.0, 0, 5, 0.9, 1105, 0.0022, { fov: 40 }) }],
  14: [{ f: 1197, s: P(add(HERO, [0.6, 0, 0]), 3.0, 20, 3, 0.65, 1197, 0.0028, { fov: 36 }) }],
  15: [{ f: 1331, s: P(add(HERO, [0.7, 0, 0]), 2.0, 35, 3, 0.5, 1331, 0.0028, { fov: 34 }) }, { f: W("nariz") - 10, dur: 22, s: P(add(HERO, [0.85, 0, 0]), 1.6, 20, 2, 0.45, W("nariz"), 0.003, { fov: 34, roll: 0.04 }) }],
  16: [{ f: 1479, s: P(add(HERO, [0.6, 0, 0]), 2.3, 12, 2, 0.45, 1479, 0.003, { fov: 32 }) }],
  17: [{ f: 1604, s: P(add(BIRDS, [0.55, 0, 0]), 5.0, 15, 6, 1.0, 1604, 0.0025, { fov: 40 }) }, { f: W("boca") - 12, dur: 22, s: P(add(BIRDS, [0.6, 0, 0]), 3.9, 20, 6, 1.0, W("boca"), 0.003, { fov: 38 }) }],
  18: [{ f: 1737, s: tr(1737, [FISHY[0], -0.42, FISHY[2]], 0.35, [0.5, 0.42, 0], 4.2, 20, 6, 0.25, 40) }],
  19: [{ f: 1803, s: P(add(JAG, [2.0, 0, 3.0]), 8.0, 30, 8, 0.6, 1803, 0.0022, { fov: 42 }) }, { f: W("jaguar"), cut: true, s: (f) => P([JAG[0] + 0.25 * (f / FPS - 60.1) + 0.3, JAG[1], JAG[2]], 3.8, 20, 3, 0.45, W("jaguar"), 0.003, { fov: 40 }, 0.006, 25)(f) },
    { f: DIVE - 6, cut: true, s: P([SWIM[0] + 0.4, 0, SWIM[2]], 5.0, 15, 9, 0.3, DIVE - 6, 0.0025, { fov: 40 }) }],
  20: [{ f: 1936, s: tr(1936, [SWIM[0] + 2, -0.6, SWIM[2]], 0.3, [0.4, 0.6, 0], 4.6, 20, 5, 0.1, 40) }],
  21: [{ f: 2031, s: P([SWIM[0] + 5.3, 0, SWIM[2]], 2.3, 15, 5, 0.2, 2031, 0.003, { fov: 34 }) }],
  22: [{ f: 2161, s: P(add(HERO, [0.7, 0, 0]), 2.6, -10, 2, 0.5, 2161, 0.0028, { fov: 34 }) }, { f: W("escuchar") - 12, dur: 24, s: P(add(HERO, [0.75, 0, 0]), 2.1, -18, 2, 0.5, W("escuchar"), 0.003, { fov: 32, roll: -0.045 }, 0.006, 30) }],
  23: [{ f: 2243, s: P(add(WADE, [0.4, 0, 0]), 4.4, 15, 3, 0.95, 2243, 0.0025, { fov: 40 }) }, { f: W("caca") - 6, cut: true, s: P(add(WADE, [0.1, 0, 0]), 3.2, 25, 4, 0.85, W("caca") - 6, 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  24: [{ f: 2401, s: P(add(JAG, [0.4, 0, 0]), 5.4, 20, 4, 0.5, 2401, 0.003, { fov: 40 }) }],
  25: [{ f: 2521, s: P(add(PELLETS, [0, 0, 0.1]), 1.8, 20, 42, 0.0, 2521, 0.003, { fov: 36 }, 0.006, 25) }],
  26: [{ f: 2584, s: P(add(PELLETS, [0, 0, 0]), 7.8, 12, 9, 0.85, 2584, 0.0022, { fov: 40 }) }, { f: W("ciento") - 12, dur: 24, s: P(add(PELLETS, [0, 0, 0.2]), 6.8, 20, 14, 0.6, W("ciento"), 0.0025, { fov: 40 }) }],
  27: [{ f: 2736, s: P(add(PELLETS, [0, 0, 0.1]), 1.4, 20, 50, 0.0, 2736, 0.003, { fov: 34 }, 0.006, 30) }],
  28: [{ f: 2837, s: P(add(PELLETS, [0.4, 0, 0.4]), 4.6, 12, 8, 0.45, 2837, 0.0028, { fov: 40 }) }],
  29: [{ f: 2904, s: tr(2904, add(PELLETS, [-2.5, 0, 1.0]), 0.6, [0.5, 0, 0], 5.6, 20, 6, 0.55, 40) }],
  30: [{ f: 2986, s: P(add(HERO, [0.3, 0, 0]), 6.5, 60, 6, 0.6, 2986, 0.0018, { fov: 42 }) }],
  31: [{ f: 3087, s: P(add(NEST, [0.25, 0, 0]), 2.4, 15, 5, 0.3, 3087, 0.0028, { fov: 36 }) }, { f: W("sandia") - 10, dur: 22, s: P(add(NEST, [0.3, 0, 0]), 1.9, 25, 4, 0.28, W("sandia"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 30) }],
  32: [{ f: 3262, s: P(add(NEST, [-0.4, 0, -0.2]), 5.0, 10, 6, 0.55, 3262, 0.0025, { fov: 40 }) }],
  33: [{ f: 3405, s: P(add(NEST, [0.15, 0, 0]), 2.6, 30, 7, 0.22, 3405, 0.003, { fov: 36 }) }],
  34: [{ f: 3496, s: tr(3496, add(NEST, [-2.5, 0, 0.8]), 0.4, [0.6, 0, 0], 5.6, 12, 5, 0.45, 40) }],
  35: [{ f: 3683, s: P(J(5.7, 0, 1.5), 6.0, 15, 5, 0.95, 3683, 0.0025, { fov: 40 }) }, { f: W("baku") - 10, dur: 22, s: P(J(5.6, 0, 1.5), 4.6, 5, 4, 0.9, W("baku"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 30) }],
  36: [{ f: 3895, s: P(J(-9.5, 0, -8), 10.5, 12, 6, 1.9, 3895, 0.0022, { fov: 42 }) }],
  37: [{ f: 4095, s: P(J(-9.1, 0, -8), 6.6, 22, 4, 1.7, 4095, 0.0028, { fov: 40 }) }],
  38: [{ f: 4209, s: P(J(-8.5, 0, -3.0), 5.2, 8, 5, 1.25, 4209, 0.0022, { fov: 40 }) }, { f: W("baku", 2) - 10, dur: 24, s: P(J(-9.0, 0, -5.5), 10, 8, 6, 1.6, W("baku", 2), 0.002, { fov: 42 }) }],
  39: [{ f: 4417, s: P(J(5.6, 0, 1.5), 5.2, -10, 4, 0.75, 4417, 0.0025, { fov: 40 }) }, { f: W("quinientos") - 12, dur: 22, s: P(J(5.6, 0, 1.5), 4.4, -18, 4, 0.75, W("quinientos"), 0.003, { fov: 38, roll: -0.04 }) }],
  40: [{ f: 4598, s: P(add(HERO, [0.45, 0, 0]), 3.6, 20, 4, 0.5, 4598, 0.0025, { fov: 36 }) }, { f: W("guardian") - 12, dur: 24, s: P(add(HERO, [0.5, 0, 0]), 3.0, 10, 3, 0.5, W("guardian"), 0.003, { fov: 34, roll: 0.04 }) }],
  41: [{ f: 4766, s: P(add(HERO, [0.3, 0, 0]), 8, 10, 6, 0.6, 4766, 0.0015, { fov: 42 }) }, { f: W("sigueme", 2) - 16, dur: 40, s: P(add(HERO, [0.3, 0, -2]), 12, 20, 8, 0.7, W("sigueme", 2), 0.001, { fov: 46 }) }],
};
export const subjectY = { sinkY };

// impact kicks (flip sign every frame, decay over 7 f)
const KICKS: [number, number][] = [[W("caca") / FPS, 0.6], [W("jaguar") / FPS, 0.5], [W("baku") / FPS, 0.6], [W("galleta") / FPS, 0.4]];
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
const CINF = [14, 9, 9, 0, 11, 11, 8, 10, 4, 9, 10, 0, 8, 14, 15, 16, 11, 10, 9, 10, 15, 15, 10, 11, 14, 9, 15, 12, 9, 0, 14, 10, 13, 9, 10, 6, 10, 8, 11, 14, 4];
export const DOF: Dof[] = B.slice(0, -1).map((f, i) => D(f, CINF[i]));
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
