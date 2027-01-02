// Timeline of the Animalario sea otter episode (ep32): 36 shots timed to the voice words (words.json), with the camera grammar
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
const B = [0, 103, 181, 262, 345, 487, 615, 718, 870, 1000, 1097, 1215, 1335, 1422, 1561, 1620, 1692, 1826, 1905, 2069, 2182, 2326, 2441,
  2598, 2737, 2830, 2959, 3082, 3204, 3331, 3411, 3526, 3627, 3777, 3872, 4058, 4144, 4270, 4420, TOTAL];
const d = "day", g = "golden";
// golden hour: the hook, the history beat, dato 4 (sleeping at dusk) and the outro; day elsewhere
const GOLD = new Set([1, 2, 3, 4, 23, 26, 27, 28, 29, 30, 31, 38, 39]);
const PL: [Place, Light][] = B.slice(0, -1).map((_, i) => ["river", GOLD.has(i + 1) ? g : d]);
export const SHOTS: ShotDef[] = PL.map(([place, light], i) => ({ id: i + 1, a: B[i], b: B[i + 1], light, place }));
/** crossfades (frames) at time-of-day changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 5: 10, 23: 12, 24: 10, 26: 12, 32: 10, 38: 12 };
export const FLASH_AT = 181;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story positions (water y = 0 between z = -9.5 and +9.5; north bank grass at z <= -11.1) ----------------
export const OT_M = 0.0017;                          // sea otter card: 1000 px = 1.7 m (the otter ~1.25 m nose to tail)
export const FLOAT_Y = -0.12;                        // card base for floating poses (waterline 545 px sits on y = 0)
export const HERO: V3 = [0, FLOAT_Y, -5];            // the hero otter floating on its back
export const SHORE: V3 = [-4, BANK, -12.2];          // sitting on the rocky shore (grooming, pouch)
export const GUEST: V3 = [-3.05, BANK, -12.55];      // the person beside it / the food pile
export const PILE: V3 = [-4.6, BANK, -12.3];
export const GUEST2: V3 = [-3.6, BANK, -12.5];        // the person beside the food pile (dato 2)
export const RAFT: V3 = [14, FLOAT_Y, -3];           // the raft (group) of otters
export const KELP: V3 = [-16, FLOAT_Y, -4.5];        // kelp patch + reef rocks with urchins
export const HIST: V3 = [30, FLOAT_Y, -7.2];           // the history beat (few otters) + ranger on the shore
export const RANGERP: V3 = [31.2, BANK, -11.9];
export const DIVE: V3 = [6, FLOAT_Y, -4.2];
// kept for world.ts clearing (prop culling around story spots)
export const LINEUP: V3 = [14, BANK, -13], PELLETS: V3 = [-16, BANK, -13], BIRDS: V3 = [30, BANK, -13], NEST: V3 = [70, BANK, -16];
export const JAG: V3 = [6, BANK, -13], EDGE: V3 = SHORE, CROCP: V3 = GUEST, BESIDE: V3 = PILE;
/** reef rocks poking out of the water in the kelp patch: [x, z, top height] */
/** urchin clusters on the floating kelp canopy: [x, z, card base height] (review: reef rocks read as slabs, dropped) */
export const REEF: [number, number, number][] = [[-17.0, -5.7, -0.03], [-14.7, -6.5, -0.03], [-15.8, -7.5, -0.03], [-18.4, -6.9, -0.03]];
export const swimPath = (f: number, f0: number, p0: V3, v = 0.35): V3 => [p0[0] + v * (f - f0) / FPS, p0[1], p0[2]];
export const walkPath = swimPath;
const sinkY = (f: number) => f * 0;
/** head / body look points of a floating otter card at p (facing +x) and of the sitting one */
export const FH = (p: V3): V3 => [p[0] + 0.52, 0.2, p[2]];
export const FB = (p: V3): V3 => [p[0] + 0.15, 0.1, p[2]];
export const SH = (p: V3): V3 => [p[0], p[1] + 0.72, p[2]];
export const SB = (p: V3): V3 => [p[0], p[1] + 0.42, p[2]];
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
  { const dd = wider(dist); return (f: number): Shot => { const [p, l] = orb(t, dd, az, el, lookY + LIFT * dd); return dolly(p, l, pushK(f, f0, rate, punch, n), { fov: 40, ...rest }); }; }
/** frame the subject a little below centre so the sticker band (y 400-880) stays clear of faces */
const LIFT = 0.075;
/** review pass 1: every framing opened up (close-ups were cramming the face under the stickers) */
const wider = (d: number) => d < 2 ? d * 1.75 : d < 3.5 ? d * 1.4 : d * 1.15;
/** follow a moving point */
const fol = (path: (f: number) => V3, f0: number, dist0: number, az: number, el: number, lookY: number, fov = 40) => (f: number): Shot => {
  const dist = wider(dist0);
  const [c, l] = orb(path(f), dist, az, el, lookY + LIFT * dist);
  return dolly(c, l, pushK(f, f0, 0.0012), { fov });
};
export const swimP = (f: number) => swimPath(f, 718, add(HERO, [-1.6, 0, 0.6]), 0.42);
export const surfP = (f: number) => swimPath(f, 1620, add(DIVE, [0.2, 0, 0.2]), 0.3);

const Hh = FH(HERO), Hb = FB(HERO), Sh = SH(SHORE), Sb = SB(SHORE);
const k1 = (w: string, nth = 1, pre = 8) => W(w, nth) - pre;

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: P(add(Hh, [-0.12, 0, 0]), 1.6, 14, 8, 0, 0, 0.003, { fov: 36 }) }, { f: k1("bolsillo"), dur: 18, s: P(add(Hb, [0.25, 0, 0]), 1.3, 10, 12, 0, W("bolsillo"), 0.003, { fov: 34 }, 0.006, 25) }],
  2: [{ f: 103, s: P(add(Hb, [0.32, 0.02, 0]), 1.15, -8, 14, 0, 103, 0.003, { fov: 34 }) }, { f: k1("piedra"), dur: 18, s: P(add(Hb, [0.3, 0.03, 0]), 0.95, -4, 16, 0, W("piedra"), 0.003, { fov: 32, roll: 0.04 }, 0.006, 25) }],
  3: [{ f: 181, s: P(add(RAFT, [0.3, 0.1, 0.2]), 7.5, 6, 9, 0.1, 181, 0.0022, { fov: 40 }) }],
  4: [{ f: 262, s: P(add(Hh, [-0.1, 0, 0]), 1.5, 22, 7, 0, 262, 0.0028, { fov: 36 }) }, { f: k1("loco"), dur: 20, s: P(add(Hh, [-0.05, 0, 0]), 1.2, 26, 7, 0, W("loco"), 0.003, { fov: 34, roll: -0.04 }, 0.006, 30) }],
  5: [{ f: 345, s: P(Sb, 3.0, 8, 6, 0.05, 345, 0.0022, { fov: 40 }) }, { f: k1("denso"), dur: 20, s: P(Sb, 2.3, 4, 6, 0.1, W("denso"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  6: [{ f: 487, s: P(add(Sb, [0.05, 0.05, 0]), 1.35, 16, 6, 0.22, 487, 0.003, { fov: 34 }) }],
  7: [{ f: 615, s: P(add(SHORE, [0.45, 0.5, -0.15]), 3.4, 0, 6, 0, 615, 0.0022, { fov: 40 }) }, { f: k1("persona"), dur: 22, s: P(add(SHORE, [0.45, 0.55, -0.15]), 3.1, -6, 6, 0, W("persona"), 0.003, { fov: 40 }, 0.005, 25) }],
  8: [{ f: 718, s: fol((f) => add(FH(swimP(f)), [-0.2, 0, 0]), 718, 2.6, 18, 7, 0, 40) }],
  9: [{ f: 870, s: P(add(Hb, [0.05, 0, 0]), 2.4, -14, 8, 0, 870, 0.0025, { fov: 40 }) }, { f: k1("helada"), dur: 20, s: P(add(Hb, [0.2, 0, 0]), 1.8, -10, 9, 0, W("helada"), 0.003, { fov: 38 }, 0.005, 25) }],
  10: [{ f: 1000, s: P(add(Hb, [0.2, 0.02, 0]), 1.6, 12, 32, 0, 1000, 0.003, { fov: 36 }) }],
  11: [{ f: 1097, s: P(add(Hb, [0.1, 0, 0]), 3.0, -38, 10, 0.05, 1097, 0.0022, { fov: 40 }) }],
  12: [{ f: 1215, s: P(add(Hb, [0.15, 0, 0]), 2.6, 18, 7, 0, 1215, 0.0022, { fov: 40 }) }],
  13: [{ f: 1335, s: P(add(Hh, [-0.05, 0, 0]), 1.35, 8, 26, 0, 1335, 0.003, { fov: 35 }) }, { f: k1("cuarta"), dur: 20, s: P(add(Hh, [-0.05, 0, 0]), 1.1, 4, 28, 0, W("cuarta"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  14: [{ f: 1422, s: P([-4.6, BANK + 0.45, -12.4], 5.8, 0, 7, 0, 1422, 0.0022, { fov: 40 }) }, { f: k1("quince"), dur: 20, s: P([-4.6, BANK + 0.4, -12.4], 5.4, 2, 8, 0, W("quince"), 0.003, { fov: 40, roll: -0.04 }, 0.005, 25) }],
  15: [{ f: 1561, s: P(add(DIVE, [0, 0.2, 0]), 2.6, 12, 9, 0, 1561, 0.0025, { fov: 38 }) }],
  16: [{ f: 1620, s: fol((f) => add(FB(surfP(f)), [0.15, 0, 0]), 1620, 2.0, 8, 7, 0, 38) }],
  17: [{ f: 1692, s: P(add(Hb, [0.2, 0, 0]), 2.2, -34, 18, 0, 1692, 0.0025, { fov: 40 }) }, { f: k1("energia"), dur: 20, s: P(add(Hh, [-0.1, 0, 0]), 1.5, -30, 18, 0, W("energia"), 0.003, { fov: 36 }, 0.005, 25) }],
  18: [{ f: 1826, s: P(add(Hh, [-0.05, 0, 0]), 1.2, -18, 6, 0, 1826, 0.003, { fov: 34 }) }],
  19: [{ f: 1905, s: P(add(KELP, [1.0, 0.2, -0.4]), 6.5, 6, 9, 0, 1905, 0.0022, { fov: 40 }) }],
  20: [{ f: 2069, s: P([-15.6, 0.15, -6.4], 2.6, 10, 11, 0, 2069, 0.0025, { fov: 38 }) }],
  21: [{ f: 2182, s: P([-15.8, 0.15, -6.0], 3.6, -8, 12, 0, 2182, 0.0022, { fov: 40 }) }, { f: k1("desierto"), dur: 20, s: P([-15.8, 0.15, -6.0], 3.0, -4, 12, 0, W("desierto"), 0.003, { fov: 38, roll: 0.04 }, 0.006, 25) }],
  22: [{ f: 2326, s: P(add(KELP, [0.8, 0.15, -0.8]), 3.2, 14, 9, 0, 2326, 0.0025, { fov: 40 }) }],
  23: [{ f: 2441, s: P(add(HIST, [0.2, 0.1, 0]), 3.9, 8, 8, 0.0, 2441, 0.0018, { fov: 40 }) }, { f: k1("mil", 2), dur: 22, s: P(add(HIST, [0.2, 0.1, 0]), 3.3, 4, 8, 0.0, W("mil", 2), 0.003, { fov: 40 }, 0.005, 25) }],
  24: [{ f: 2598, s: P([30.5, 0.45, -9.0], 5.0, 2, 9, 0, 2598, 0.0022, { fov: 40 }) }],
  25: [{ f: 2737, s: P(add(Hh, [-0.05, 0, 0]), 1.3, 24, 7, 0, 2737, 0.003, { fov: 35 }) }, { f: k1("adorable"), dur: 20, s: P(add(Hh, [-0.05, 0, 0]), 1.1, 28, 7, 0, W("adorable"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  26: [{ f: 2830, s: P(add(Hb, [0.1, 0, 0]), 2.8, 8, 9, 0, 2830, 0.0022, { fov: 40 }) }],
  27: [{ f: 2959, s: P(add(Hb, [0.05, 0, 0]), 2.0, -16, 12, 0, 2959, 0.0025, { fov: 38 }) }, { f: k1("cobija"), dur: 20, s: P(add(Hb, [0.05, 0, 0]), 1.7, -12, 12, 0, W("cobija"), 0.003, { fov: 36 }, 0.005, 25) }],
  28: [{ f: 3082, s: P(add(RAFT, [0.2, 0.1, 0.3]), 4.6, 10, 10, 0, 3082, 0.0018, { fov: 40 }) }],
  29: [{ f: 3204, s: P(add(RAFT, [-2.0, 0.2, 1.6]), 2.6, 6, 9, 0, 3204, 0.0025, { fov: 38 }) }, { f: k1("patas", 2), dur: 20, s: P(add(RAFT, [-1.95, 0.22, 1.6]), 2.1, 2, 9, 0, W("patas", 2), 0.003, { fov: 36, roll: -0.04 }, 0.005, 25) }],
  30: [{ f: 3331, s: P(add(FB(RAFT), [2.7, 0.05, 1.8]), 2.2, 14, 10, 0, 3331, 0.0025, { fov: 38 }) }],
  31: [{ f: 3411, s: P([RAFT[0] - 0.2, 0.2, RAFT[2] + 2.6], 1.4, -10, 8, 0, 3411, 0.003, { fov: 35 }) }, { f: k1("corcho"), dur: 20, s: P([RAFT[0] - 0.2, 0.2, RAFT[2] + 2.6], 1.15, -6, 8, 0, W("corcho"), 0.003, { fov: 34, roll: 0.04 }, 0.006, 25) }],
  32: [{ f: 3526, s: P(add(Hb, [0.2, 0, 0]), 2.6, 10, 8, 0, 3526, 0.0022, { fov: 40 }) }],
  33: [{ f: 3627, s: P(Sb, 2.6, 6, 6, 0.05, 3627, 0.0022, { fov: 40 }) }, { f: k1("bolsillo", 2), dur: 20, s: P(add(Sb, [0.15, 0, 0]), 1.9, 10, 6, 0, W("bolsillo", 2), 0.003, { fov: 36, roll: 0.04 }, 0.006, 25) }],
  34: [{ f: 3777, s: P(add(SHORE, [0.1, 0.42, 0]), 1.4, 12, 5, 0.1, 3777, 0.003, { fov: 34 }) }],
  35: [{ f: 3872, s: P(add(Hb, [0.25, 0.05, 0]), 1.8, 16, 12, 0, 3872, 0.0025, { fov: 38 }) }, { f: k1("golpea"), dur: 16, s: P(add(Hb, [0.25, 0.08, 0]), 1.4, 12, 12, 0, W("golpea"), 0.003, { fov: 36, roll: -0.04 }, 0.006, 25) }],
  36: [{ f: 4058, s: P(add(RAFT, [0.2, 0.1, 0.4]), 5.5, -8, 9, 0, 4058, 0.0022, { fov: 40 }) }],
  37: [{ f: 4144, s: P(add(Sb, [0, 0.1, 0]), 1.9, -10, 6, 0, 4144, 0.0025, { fov: 38 }) }],
  38: [{ f: 4270, s: P(add(Hb, [0.1, 0, 0]), 2.6, 10, 8, 0, 4270, 0.0022, { fov: 40 }) }],
  39: [{ f: 4420, s: P(add(RAFT, [0.3, 0.1, 0.4]), 4.6, 12, 7, 0, 4420, 0.0022, { fov: 38 }) }, { f: k1("sigueme", 2, 16), dur: 40, s: P(add(RAFT, [0.3, 0.2, -1]), 8, 14, 10, 0.4, W("sigueme", 2), 0.001, { fov: 44 }) }],
};
export const subjectY = { sinkY };

// impact kicks (flip sign every frame, decay over 7 f)
const KICKS: [number, number][] = [[W("piedra") / FPS, 0.5], [W("denso") / FPS, 0.5], [W("quince") / FPS, 0.5], [W("desierto") / FPS, 0.5], [W("mil", 2) / FPS, 0.5], [W("golpea") / FPS, 0.6], [W("romperlas") / FPS, 0.5]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
// ---------------- cinematography (kit/cine.ts): drone establishers, orbits, low hero angles, dolly zooms, whip pans
// (low only on the shore shots: on the water it would put the lens under the surface)
export const MOVES: Record<number, Move> = {
  1: { crane: 2.2 }, 2: { vertigo: 1.5 }, 3: { crane: 1.8, sweep: 24 }, 4: { roll: 4 }, 5: { crane: 1.6, low: true }, 6: { vertigo: 1.5 },
  7: { sweep: -24, low: true }, 8: { sweep: 20 }, 9: { sweep: -26, whipOut: 1 }, 10: { whipIn: 1, roll: 3 }, 11: { sweep: 22 }, 12: { sweep: -28 },
  13: { roll: -4 }, 14: { roll: -3 }, 15: { shake: 0.4, whipOut: -1 }, 16: { whipIn: -1, sweep: 18 }, 17: { sweep: -20 }, 18: { shake: 0.5, roll: 3 },
  19: { crane: 2.2 }, 20: { sweep: 26 }, 21: { vertigo: 1.5, shake: 0.4 }, 22: { sweep: -30 }, 23: { crane: 1.6, sweep: 18 }, 24: { sweep: -18 },
  25: { roll: -4 }, 26: { sweep: 26 }, 27: { sweep: -22, whipOut: 1 }, 28: { whipIn: 1, crane: 1.5 }, 29: { sweep: 20 }, 30: { roll: 3 },
  31: { sweep: -20 }, 32: { sweep: 24 }, 33: { low: true, sweep: -18, whipOut: -1 }, 34: { whipIn: -1, roll: 3 }, 35: { vertigo: 1.45, shake: 0.5 }, 36: { crane: 1.5, sweep: 24 },
  37: { low: true, sweep: -20 }, 38: { sweep: 26 }, 39: { crane: 1.3 },
};
export const whipAt = (f: number) => whipBlur(f, SHOTS, MOVES);
export const IMPACTS = KICKS.map(([t]) => Math.round(t * FPS));
const DATOS = [1, 2, 4, 6, 7].map((n) => { try { return W("dato", n); } catch { return -1; } }).filter((x) => x >= 0);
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
const CINF = [14, 14, 0, 14, 9, 14, 8, 10, 10, 12, 8, 9, 14, 8, 10, 12, 10, 14, 0, 10, 8, 9, 4, 6, 14, 9, 11, 4, 10, 11, 14, 9, 9, 14, 11, 6, 11, 9, 6];
export const DOF: Dof[] = B.slice(0, -1).map((f, i) => D(f, CINF[i]));
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
