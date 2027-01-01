// Timeline of the Animalario armadillo episode (ep29): 36 shots timed to the voice words (words.json), with the camera grammar
// of the bridge short (cartoon-3d-short): symmetric smootherstep glides 18-40 f, reframes bigger than ~half a frame are
// hard cuts, every hold pushes in 0.15-0.35 %/f (0.6 %/f on punch words), 4-5 deg rolls on emphasis beats, impact
// kicks that flip sign every frame and decay over 7 f, no hand-held float. Places: river (llanos), Japan zoo, town, Rome.
import WORDS from "./words.json";
import { enhance, whipBlur, Move } from "../../kit/cine";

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
const B = [0, 79, 181, 252, 332, 448, 581, 733, 828, 1005, 1099, 1236, 1379, 1523, 1661, 1809, 1950, 2031, 2215, 2303, 2460, 2583, 2713,
  2827, 2969, 3084, 3202, 3368, 3484, 3702, 3840, 3960, 4120, 4221, 4354, 4522, TOTAL];
const d = "day", g = "golden";
// light variety (remaster): golden hour for the hook, dato 3 and the outro; day elsewhere
const GOLD = new Set([1, 2, 3, 18, 19, 34, 35, 36]);
const PL: [Place, Light][] = B.slice(0, -1).map((_, i) => ["river", GOLD.has(i + 1) ? g : d]);
export const SHOTS: ShotDef[] = PL.map(([place, light], i) => ({ id: i + 1, a: B[i], b: B[i + 1], light, place }));
/** crossfades (frames) at place / time-of-day changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 18: 10, 20: 10, 34: 12 };
export const FLASH_AT = 181;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story positions (river, north bank; water edge at z ~ -10.7) ----------------
export const HERO: V3 = [0, BANK, -14];              // hero armadillo (faces +x)
export const MOUND: V3 = [1.6, BANK, -15.0];         // termite mound behind the hero
export const MOUND2: V3 = [-6.6, BANK, -15.9];       // the mound at the dig spot
export const LINEUP: V3 = [9, BANK, -14];            // the three-banded armadillo
export const PELLETS: V3 = [-8, BANK, -15.2];        // sniff + dig spot
export const SWIM: V3 = [-14, 0, -4];
export const JAG: V3 = [-21, BANK, -12.2];           // (kept clear)
export const BIRDS: V3 = [16, BANK, -16];            // jump spot (table, jaguar)
export const NEST: V3 = [24, BANK, -15];             // mother + quadruplets among bushes
export const CROCP: V3 = [0.9, BANK, -15.2];        // crocodile on the bank (faces -x)
export const BESIDE: V3 = [-0.1, BANK, -12.7];       // armadillo beside the crocodile
export const EDGE: V3 = [-4, BANK, -11.5];           // at the water's edge
export const FISHY: V3 = [-3.0, -0.14, -7.0];        // floating across
export const WADE: V3 = [-10, -0.5, -9.6];
export const SLEEP: V3 = [-4, BANK, -15];
export const ARM_M = 0.001;                          // armadillo: ~0.9 m nose to tail
/** ground height on the north bank incl. the sand slope into the river (grass ends at z = -11.1, bed -2.5 at z = -8.9) */
export const groundY = (z: number) => z <= -11.1 ? BANK : z >= -8.9 ? -2.5 : BANK - (z + 11.1) * (3 / 2.2);
export const swimPath = (f: number, f0: number, p0: V3, v = 0.35): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
export const walkPath = (f: number, f0: number, p0: V3, v = 0.45): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
/** walking into the river (+z) along the bank slope, down to the bed */
export const wadePath = (f: number, f0: number, p0: V3, v = 0.42): V3 => { const z = p0[2] + v * Math.max(0, f - f0) / FPS; return [p0[0], Math.max(-1.6, groundY(z)), z]; };
const sinkY = (f: number) => f * 0;
export const HEADP = (p: V3): V3 => [p[0] + 0.33, p[1], p[2]]; // armadillo head (facing +x)
/** jump height (m) for a startle hop starting at frame f0: up ~0.95 m and back in 22 f */
export const hop = (f: number, f0: number, h = 0.95, n = 22) => { const u = (f - f0) / n; return u <= 0 || u >= 1 ? 0 : h * 4 * u * (1 - u); };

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
/** follow a moving point (any path) */
const fol = (path: (f: number) => V3, f0: number, dist: number, az: number, el: number, lookY: number, fov = 40, yk = 1) => (f: number): Shot => {
  const p = path(f), q: V3 = [p[0], BANK + (p[1] - BANK) * yk, p[2]], [c, l] = orb(q, dist, az, el, lookY);
  return dolly(c, l, pushK(f, f0, 0.0012), { fov });
};
const H = HEADP(HERO), MID = add(HERO, [0.05, 0, 0]);
export const wadeP = (f: number) => wadePath(f, 2303 + 6, add(EDGE, [0, 0, 0.1]), 0.36);
export const floatP = (f: number) => swimPath(f, 2583, FISHY, 0.32);
export const fleeP = (f: number) => walkPath(f, W("escapar") - 6, add(BIRDS, [0, 0, 0]), -1.4);

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: P(add(H, [-0.05, 0, 0]), 1.5, 18, 6, 0.3, 0, 0.003, { fov: 36 }) }, { f: W("hueso") - 8, dur: 18, s: P(add(H, [-0.1, 0, 0]), 1.2, 12, 8, 0.3, W("hueso"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  2: [{ f: 79, s: P(add(NEST, [0.75, 0, 0.45]), 5.0, 4, 7, 0.32, 79, 0.0022, { fov: 40 }) }, { f: W("cuatrillizos") - 8, dur: 22, s: P(add(NEST, [0.8, 0, 0.45]), 4.6, 8, 7, 0.3, W("cuatrillizos"), 0.003, { fov: 38 }, 0.006, 25) }],
  3: [{ f: 181, s: tr(181, add(HERO, [-1.6, 0, 0]), 0.45, [0.1, 0, 0], 3.0, 18, 5, 0.25, 40) }],
  4: [{ f: 252, s: P(MID, 2.8, 12, 5, 0.25, 252, 0.0025, { fov: 40 }) }, { f: W("loco") - 10, dur: 22, s: P(add(H, [-0.1, 0, 0]), 1.6, 20, 5, 0.2, W("loco"), 0.003, { fov: 38, roll: -0.04 }, 0.006, 30) }],
  5: [{ f: 332, s: P(add(H, [-0.05, 0, 0]), 1.5, 22, 5, 0.3, 332, 0.003, { fov: 36 }) }],
  6: [{ f: 448, s: P(MID, 3.0, -10, 6, 0.3, 448, 0.0022, { fov: 40 }) }, { f: W("armado") - 10, dur: 20, s: P(MID, 2.4, -4, 5, 0.28, W("armado"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  7: [{ f: 581, s: P(add(HERO, [-0.05, 0, 0]), 1.25, 8, 22, 0.36, 581, 0.0022, { fov: 36 }) }, { f: W("hueso", 2) - 8, dur: 30, s: P(add(HERO, [0.05, 0, 0]), 1.05, -12, 26, 0.38, W("hueso", 2), 0.003, { fov: 34 }) }],
  8: [{ f: 733, s: P(add(BESIDE, [0.25, 0, -0.5]), 3.9, 0, 8, 0.42, 733, 0.0022, { fov: 40 }) }, { f: W("cocodrilo") - 8, dur: 20, s: P(add(BESIDE, [0.3, 0, -0.6]), 3.5, -5, 8, 0.45, W("cocodrilo"), 0.003, { fov: 40, roll: 0.035 }, 0.006, 25) }],
  9: [{ f: 828, s: P(add(HERO, [-0.02, 0, 0]), 1.3, 0, 10, 0.3, 828, 0.0025, { fov: 36 }) }, { f: W("nueve", 2) - 10, dur: 22, s: P(add(HERO, [-0.02, 0, 0]), 1.1, 4, 12, 0.32, W("nueve", 2), 0.003, { fov: 34, roll: -0.035 }, 0.006, 25) }],
  10: [{ f: 1005, s: P(MID, 2.1, 10, 5, 0.22, 1005, 0.0025, { fov: 38 }) }],
  11: [{ f: 1099, s: tr(1099, add(HERO, [-2.2, 0, 0.3]), 0.42, [0.1, 0, 0], 3.4, 14, 6, 0.28, 40) }],
  12: [{ f: 1236, s: P(add(H, [-0.05, 0, 0]), 1.5, 20, 5, 0.3, 1236, 0.003, { fov: 36 }) }, { f: W("bolita") - 8, dur: 18, s: P(add(H, [-0.1, 0, 0]), 1.25, 26, 5, 0.3, W("bolita"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  13: [{ f: 1379, s: P(MID, 2.4, 6, 5, 0.25, 1379, 0.0025, { fov: 40 }) }, { f: W("puede", 2) - 10, dur: 20, s: P(add(H, [-0.1, 0, 0]), 1.5, 15, 5, 0.22, W("puede", 2), 0.003, { fov: 36, roll: -0.04 }, 0.006, 25) }],
  14: [{ f: 1523, s: P(add(LINEUP, [-0.4, 0, 0.15]), 3.9, 6, 6, 0.3, 1523, 0.0022, { fov: 40 }) }],
  15: [{ f: 1661, s: P(add(LINEUP, [0.05, 0, 0]), 1.6, 10, 10, 0.24, 1661, 0.0025, { fov: 36 }) }, { f: W("encajan") - 8, dur: 20, s: P(add(LINEUP, [0.15, 0, 0]), 1.2, 18, 10, 0.24, W("encajan"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  16: [{ f: 1809, s: P(add(LINEUP, [0.3, 0, 0.05]), 3.0, 0, 8, 0.3, 1809, 0.0025, { fov: 40 }) }],
  17: [{ f: 1950, s: P(add(EDGE, [0.1, 0, 0]), 2.9, 30, 6, 0.3, 1950, 0.0025, { fov: 40 }) }],
  18: [{ f: 2031, s: tr(2031, add(EDGE, [-1.9, 0, 0]), 0.36, [0.1, 0, 0], 2.9, 20, 6, 0.25, 40) }],
  19: [{ f: 2215, s: P(add(HEADP(EDGE), [-0.05, 0, 0]), 1.35, 22, 5, 0.3, 2215, 0.003, { fov: 36 }) }, { f: W("seis") - 8, dur: 18, s: P(add(HEADP(EDGE), [-0.1, 0, 0]), 1.1, 28, 5, 0.3, W("seis"), 0.003, { fov: 34, roll: -0.04 }, 0.006, 25) }],
  20: [{ f: 2303, s: fol(wadeP, 2303, 3.2, 15, 10, 0.15, 40, 0.5) }],
  21: [{ f: 2460, s: P(add(EDGE, [0.2, 0, 0.2]), 2.8, 15, 7, 0.25, 2460, 0.0025, { fov: 40 }) }, { f: W("aire") - 8, dur: 20, s: P(add(EDGE, [0.1, 0, 0]), 2.0, 22, 6, 0.22, W("aire"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  22: [{ f: 2583, s: fol(floatP, 2583, 3.0, 10, 10, 0.12, 40) }],
  23: [{ f: 2713, s: P(add(H, [-0.05, 0, 0]), 1.7, 15, 5, 0.3, 2713, 0.0025, { fov: 38 }) }, { f: W("animados") - 10, dur: 20, s: P(add(H, [-0.1, 0, 0]), 1.3, 22, 5, 0.3, W("animados"), 0.003, { fov: 36, roll: -0.04 }, 0.006, 25) }],
  24: [{ f: 2827, s: P(add(BIRDS, [0.05, 0, 0]), 3.8, 8, 6, 0.7, 2827, 0.0022, { fov: 40 }) }],
  25: [{ f: 2969, s: P(add(BIRDS, [0.3, 0, -0.2]), 5.0, 6, 6, 0.75, 2969, 0.002, { fov: 40 }) }],
  26: [{ f: 3084, s: P(add(BIRDS, [0.75, 0, -0.15]), 6.8, 6, 6, 0.55, 3084, 0.0018, { fov: 40 }) }],
  27: [{ f: 3202, s: P(add(HEADP(PELLETS), [-0.05, 0, 0]), 1.5, 18, 8, 0.3, 3202, 0.003, { fov: 36 }) }, { f: W("veinte") - 8, dur: 20, s: P(add(HEADP(PELLETS), [-0.05, 0, 0]), 1.2, 24, 10, 0.3, W("veinte"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  28: [{ f: 3368, s: P(add(PELLETS, [0.2, 0, 0]), 2.8, 14, 7, 0.32, 3368, 0.0025, { fov: 40 }) }],
  29: [{ f: 3484, s: P(add(NEST, [0.4, 0, 0.3]), 3.4, 6, 7, 0.3, 3484, 0.0022, { fov: 40 }) }, { f: W("cuatrillizos", 2) - 10, dur: 22, s: P(add(NEST, [0.4, 0, 0.35]), 2.6, 12, 8, 0.25, W("cuatrillizos", 2), 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  30: [{ f: 3702, s: P(add(HEADP(NEST), [-0.1, 0, 0]), 1.6, 20, 6, 0.3, 3702, 0.0028, { fov: 36 }) }],
  31: [{ f: 3840, s: P(add(NEST, [1.17, 0, 0.8]), 3.6, 4, 10, 0.2, 3840, 0.0025, { fov: 38 }) }],
  32: [{ f: 3960, s: P(add(NEST, [0.1, 0, 0]), 2.4, 14, 6, 0.25, 3960, 0.0022, { fov: 40 }) }],
  33: [{ f: 4120, s: P(add(NEST, [1.17, 0, 0.8]), 3.2, 8, 12, 0.18, 4120, 0.003, { fov: 36 }) }],
  34: [{ f: 4221, s: P(add(NEST, [1.3, 0, 0.85]), 3.9, 8, 8, 0.22, 4221, 0.0022, { fov: 40 }) }],
  35: [{ f: 4354, s: P(add(NEST, [0.85, 0, 0.5]), 5.0, 10, 8, 0.35, 4354, 0.0022, { fov: 40 }) }],
  36: [{ f: 4522, s: P(add(NEST, [0.85, 0, 0.5]), 4.6, 14, 6, 0.35, 4522, 0.0022, { fov: 38 }) }, { f: W("sigueme", 2) - 16, dur: 40, s: P(add(NEST, [0.5, 0, -1]), 7, 15, 9, 0.6, W("sigueme", 2), 0.001, { fov: 44 }) }],
};
export const subjectY = { sinkY };

// impact kicks (flip sign every frame, decay over 7 f)
const KICKS: [number, number][] = [[W("hueso") / FPS, 0.5], [W("cocodrilo") / FPS, 0.5], [W("puede", 2) / FPS, 0.5], [W("salta") / FPS, 0.6], [W("golpe") / FPS, 0.5], [W("cuatrillizos", 2) / FPS, 0.5]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
// ---------------- cinematography (kit/cine.ts): drone establishers, orbits, low hero angles, dolly zooms, whip pans
export const MOVES: Record<number, Move> = {
  1: { crane: 2.4 }, 2: { sweep: 30 }, 3: { low: true }, 4: { sweep: -26 }, 5: { vertigo: 1.6 }, 6: { low: true },
  7: { shake: 0.5, roll: 3 }, 8: { sweep: 34 }, 9: { roll: 4 }, 10: { sweep: 20, whipOut: 1 }, 11: { whipIn: 1, low: true }, 12: { vertigo: 1.5 },
  13: { low: true, sweep: -15 }, 14: { crane: 1.5 }, 15: { sweep: 30 }, 16: { whipOut: -1 }, 17: { whipIn: -1, sweep: 20 }, 18: { low: true },
  19: { roll: -4 }, 20: { crane: 1.6 }, 21: { sweep: -30 }, 22: { shake: 0.4 }, 23: { vertigo: 1.45 }, 24: { crane: 2.0 },
  25: { sweep: 24, shake: 0.3 }, 26: { low: true }, 27: { sweep: -24 }, 28: { whipOut: 1 }, 29: { whipIn: 1, sweep: 18 }, 30: { vertigo: 1.5 },
  31: { sweep: 30 }, 32: { low: true }, 33: { roll: 4 }, 34: { sweep: -20 }, 35: { crane: 1.4 }, 36: { sweep: 25 },
};
export const whipAt = (f: number) => whipBlur(f, SHOTS, MOVES);
export const IMPACTS = KICKS.map(([t]) => Math.round(t * FPS));
const DATOS = [1, 2, 3, 4, 5].map((n) => { try { return W("dato", n); } catch { return -1; } }).filter((x) => x >= 0);
export const BARS: [number, number][] = [[0, FLASH_AT], ...DATOS.map((x): [number, number] => [x - 40, x + 30])];
export const camAt = (id: number, f: number): Cam => {
  const s0 = SHOTS[id - 1];
  const c = enhance(run(CAMS[id], f), f, s0.a, s0.b, MOVES[id]) as Cam, a = kickAt(f / FPS);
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
const CINF = [14, 9, 8, 10, 14, 9, 14, 6, 14, 12, 8, 14, 10, 8, 14, 10, 10, 9, 14, 4, 10, 8, 14, 10, 8, 6, 14, 10, 9, 14, 12, 10, 14, 10, 8, 8];
export const DOF: Dof[] = B.slice(0, -1).map((f, i) => D(f, CINF[i]));
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
