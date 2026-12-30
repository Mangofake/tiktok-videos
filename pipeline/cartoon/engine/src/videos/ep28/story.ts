// Timeline of the Animalario giant anteater episode (ep28): 34 shots timed to the voice words (words.json), with the camera grammar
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
const B = [0, 86, 223, 325, 444, 544, 684, 873, 1020, 1164, 1339, 1443, 1569, 1753, 1880, 2029, 2162, 2288, 2417, 2533, 2682, 2790,
  2895, 3040, 3124, 3282, 3396, 3558, 3704, 3799, 3957, 4097, 4262, 4476, TOTAL];
const d = "day", g = "golden";
const PL: [Place, Light][] = [
  ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d],
  ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d],
  ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", d], ["river", g],
  ["river", g], ["river", g], ["river", g], ["river", d],
];
export const SHOTS: ShotDef[] = PL.map(([place, light], i) => ({ id: i + 1, a: B[i], b: B[i + 1], light, place }));
/** crossfades (frames) at place / time-of-day changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 30: 10, 34: 10 };
export const FLASH_AT = 223;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story positions (river) ----------------
export const HERO: V3 = [0, BANK, -14];              // hero anteater on the north bank (faces +x)
export const MOUND: V3 = [1.5, BANK, -14.7];        // the first ant hill, at the snout tip
export const MOUND2: V3 = [9.5, BANK, -15.3];        // the next ant hill
export const LINEUP: V3 = [9, BANK, -14];            // (kept clear for world props)
export const PELLETS: V3 = [-8, BANK, -15.2];        // sand / sniff spot
export const SWIM: V3 = [-14, 0, -4];
export const JAG: V3 = [-21, BANK, -12.2];           // (kept clear)
export const BIRDS: V3 = [16, BANK, -16];            // stand-off with the jaguar
export const NEST: V3 = [24, BANK, -15];             // mother + baby among bushes
export const FISHY: V3 = [6, 0, -3];
export const WADE: V3 = [-10, -0.5, -9.6];
export const SLEEP: V3 = [-4, BANK, -15];            // the sleeping spot (dusk)
export const ANT_M = 0.002;
export const swimPath = (f: number, f0: number, p0: V3, v = 0.35): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
export const walkPath = (f: number, f0: number, p0: V3, v = 0.45): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
const sinkY = (f: number) => f * 0;
export const HEADP = (p: V3): V3 => [p[0] + 0.75, p[1], p[2]]; // anteater head + snout (facing +x)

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
const orb = (t: V3, dist: number, az: number, el: number, lookY = 0): [V3, V3] => {
  const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180;
  return [[t[0] + dist * Math.sin(a) * Math.cos(e), t[1] + lookY + dist * Math.sin(e), t[2] + dist * Math.cos(a) * Math.cos(e)], [t[0], t[1] + lookY, t[2]]];
};
const P = (t: V3, dist: number, az: number, el: number, lookY: number, f0: number, rate = 0.0022, rest: Partial<Cam> = {}, punch = 0, n = 35) =>
  (f: number): Shot => { const [p, l] = orb(t, dist, az, el, lookY); return dolly(p, l, pushK(f, f0, rate, punch, n), { fov: 40, ...rest }); };
const tr = (f0: number, p0: V3, v: number, off: V3, dist: number, az: number, el: number, lookY: number, fov = 40) => (f: number): Shot => {
  const p = add(walkPath(f, f0, p0, v), off), [c, l] = orb(p, dist, az, el, lookY);
  return dolly(c, l, pushK(f, f0, 0.0015), { fov });
};

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: P(add(HEADP(HERO), [0.3, 0, 0]), 3.4, -25, 4, 0.55, 0, 0.003, { fov: 36 }) }, { f: W("diente") - 8, dur: 18, s: P(add(HEADP(HERO), [0.3, 0, 0]), 2.8, -18, 3, 0.5, W("diente"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  2: [{ f: 86, s: P(add(HERO, [0.7, 0, 0]), 6.2, -15, 5, 0.6, 86, 0.0025, { fov: 40 }) }, { f: W("treinta") - 10, dur: 22, s: P(add(HERO, [0.7, 0, 0]), 5.4, -22, 5, 0.6, W("treinta"), 0.003, { fov: 38 }, 0.006, 25) }],
  3: [{ f: 223, s: tr(223, add(HERO, [-3.0, 0, 0]), 0.75, [0.4, 0, 0], 6.5, 20, 6, 0.5, 42) }],
  4: [{ f: 325, s: P(add(HERO, [0.5, 0, 0]), 5.6, -12, 4, 0.6, 325, 0.0025, { fov: 40 }) }, { f: W("loco") - 10, dur: 22, s: P(add(HERO, [0.6, 0, 0]), 4.0, -6, 3, 0.6, W("loco"), 0.003, { fov: 38, roll: -0.04 }, 0.006, 30) }],
  5: [{ f: 444, s: tr(444, add(HERO, [-2.4, 0, 0]), 0.6, [0.3, 0, 0], 5.0, 30, 3, 0.6, 40) }],
  6: [{ f: 544, s: P(add(HEADP(HERO), [0.4, 0, 0]), 3.6, -25, 4, 0.45, 544, 0.003, { fov: 36 }) }],
  7: [{ f: 684, s: P(add(HEADP(HERO), [0.5, 0, 0]), 2.8, -35, 6, 0.4, 684, 0.003, { fov: 34 }) }, { f: W("segundo") - 10, dur: 20, s: P(add(HEADP(HERO), [0.5, 0, 0]), 2.4, -28, 6, 0.4, W("segundo"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  8: [{ f: 873, s: P(add(MOUND, [-0.4, 0, 0.5]), 3.0, -20, 10, 0.45, 873, 0.003, { fov: 36 }) }],
  9: [{ f: 1020, s: tr(1020, add(HERO, [0.5, 0, 0]), 1.0, [0.4, 0, 0], 7.0, 15, 4, 0.6, 40) }],
  10: [{ f: 1164, s: P(add(MOUND2, [-1.6, 0, 0.2]), 6.0, 10, 4, 0.9, 1164, 0.0018, { fov: 40 }) }],
  11: [{ f: 1339, s: P(add(HEADP(HERO), [0.2, 0, 0]), 3.4, -30, 3, 0.6, 1339, 0.003, { fov: 36 }) }, { f: W("mastica") - 8, dur: 18, s: P(add(HEADP(HERO), [0.2, 0, 0]), 2.8, -36, 3, 0.6, W("mastica"), 0.003, { fov: 34, roll: -0.04 }, 0.006, 25) }],
  12: [{ f: 1443, s: P(add(HEADP(HERO), [0.4, 0, 0]), 2.6, -20, 2, 0.5, 1443, 0.003, { fov: 34 }) }],
  13: [{ f: 1569, s: P(add(HERO, [0.3, 0, 0]), 6.0, -15, 4, 0.6, 1569, 0.0025, { fov: 40 }) }],
  14: [{ f: 1753, s: P(add(PELLETS, [0.7, 0, 0.2]), 5.0, 15, 6, 0.4, 1753, 0.0025, { fov: 40 }) }],
  15: [{ f: 1880, s: P(add(PELLETS, [0.5, 0, 0]), 4.6, -15, 4, 0.5, 1880, 0.003, { fov: 36 }) }],
  16: [{ f: 2029, s: P(add(BIRDS, [0.6, 0, 0.3]), 10, 12, 5, 0.7, 2029, 0.0022, { fov: 42 }) }, { f: W("peligroso") - 10, dur: 20, s: P(add(BIRDS, [-0.2, 0, 0]), 4.6, 25, 4, 0.6, W("peligroso"), 0.003, { fov: 38, roll: 0.045 }, 0.006, 25) }],
  17: [{ f: 2162, s: P(add(HERO, [0.4, 0, 0.1]), 2.2, 25, 2, 0.15, 2162, 0.003, { fov: 36 }) }],
  18: [{ f: 2288, s: tr(2288, add(HERO, [-1.0, 0, 0]), 0.5, [0.3, 0, 0], 4.4, 35, 3, 0.4, 40) }],
  19: [{ f: 2417, s: P(add(MOUND2, [-0.6, 0, 0.1]), 4.4, 20, 5, 0.6, 2417, 0.0025, { fov: 40 }) }],
  20: [{ f: 2533, s: P(add(BIRDS, [0.6, 0, 0.2]), 10, 10, 4, 0.9, 2533, 0.0022, { fov: 42 }) }, { f: W("para", 3) - 6, dur: 18, s: P(add(BIRDS, [0.6, 0, 0.1]), 8.0, 15, 4, 1.0, W("para", 3), 0.003, { fov: 40 }, 0.006, 25) }],
  21: [{ f: 2682, s: P(add(BIRDS, [1.6, 0, 0.2]), 9.5, 0, 6, 0.8, 2682, 0.002, { fov: 42 }) }],
  22: [{ f: 2790, s: P(add(HEADP(HERO), [0, 0, 0]), 3.6, -20, 3, 0.6, 2790, 0.0028, { fov: 36 }) }],
  23: [{ f: 2895, s: tr(2895, add(NEST, [-2.5, 0, 0.8]), 0.4, [0.3, 0, 0], 5.6, 15, 5, 0.8, 40) }],
  24: [{ f: 3040, s: P(add(NEST, [0, 0, 0]), 3.8, 15, 10, 0.9, 3040, 0.003, { fov: 36 }) }],
  25: [{ f: 3124, s: P(add(NEST, [0.2, 0, 0]), 5.2, 5, 4, 0.75, 3124, 0.0025, { fov: 40 }) }, { f: W("animal", 2) - 10, dur: 22, s: P(add(NEST, [0.2, 0, 0]), 4.4, 12, 4, 0.75, W("animal", 2), 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  26: [{ f: 3282, s: P(add(NEST, [0, 0, -0.6]), 11, 5, 6, 0.8, 3282, 0.0018, { fov: 42 }) }],
  27: [{ f: 3396, s: P(add(HERO, [0.6, 0, 0]), 5.6, -15, 4, 0.6, 3396, 0.0025, { fov: 40 }) }, { f: W("frio") - 10, dur: 22, s: P(add(HERO, [0.6, 0, 0]), 4.4, -22, 4, 0.6, W("frio"), 0.003, { fov: 38, roll: -0.04 }, 0.006, 25) }],
  28: [{ f: 3558, s: P(add(HEADP(HERO), [0, 0, 0]), 3.6, -20, 3, 0.6, 3558, 0.003, { fov: 36 }) }],
  29: [{ f: 3704, s: P(add(HERO, [0.9, 0, 0.2]), 6.6, -10, 4, 0.9, 3704, 0.0025, { fov: 40 }) }],
  30: [{ f: 3799, s: P(add(SLEEP, [0.3, 0, 0]), 5.2, 20, 8, 0.4, 3799, 0.0025, { fov: 40 }) }],
  31: [{ f: 3957, s: P(add(SLEEP, [-1.4, 0, 0.6]), 11, 100, 6, 0.8, 3957, 0.0018, { fov: 42 }) }],
  32: [{ f: 4097, s: P(add(SLEEP, [0.1, 0, 0]), 3.8, 15, 10, 0.35, 4097, 0.003, { fov: 38 }) }],
  33: [{ f: 4262, s: P(add(SLEEP, [0.2, 0, 0]), 7.5, 10, 7, 0.4, 4262, 0.0018, { fov: 42 }) }],
  34: [{ f: 4476, s: P(add(NEST, [0.3, 0, 0]), 5.2, 20, 4, 0.8, 4476, 0.0025, { fov: 38 }) }, { f: W("sigueme", 2) - 16, dur: 40, s: P(add(NEST, [0.3, 0, -2]), 11, 15, 8, 1.0, W("sigueme", 2), 0.001, { fov: 44 }) }],
};
export const subjectY = { sinkY };

// impact kicks (flip sign every frame, decay over 7 f)
const KICKS: [number, number][] = [[W("diente") / FPS, 0.5], [W("mastica") / FPS, 0.5], [W("jaguar") / FPS, 0.5], [W("boxeador") / FPS, 0.6], [W("frio") / FPS, 0.5]];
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
const CINF = [14, 9, 0, 10, 9, 14, 16, 14, 8, 9, 14, 16, 10, 10, 14, 6, 15, 13, 10, 8, 6, 13, 9, 14, 10, 4, 10, 13, 9, 10, 6, 13, 8, 10];
export const DOF: Dof[] = B.slice(0, -1).map((f, i) => D(f, CINF[i]));
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
