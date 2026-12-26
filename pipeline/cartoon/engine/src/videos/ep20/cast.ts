// Animalario cast as lit flat cards in the 3D world (same machinery as the bridge short's cast.ts): one canvas per
// distinct drawing (pool), yaw-only billboards shaded by cardShade(), painted crescent toward the far side of the sun,
// soft multiply contact blobs under everything that stands; cards, effects and blobs live on the NOINK layer.
import * as THREE from "three";
import { Pen, bodyFront, fxContact, INK, Outfit, Expr } from "./toon";
import * as A from "./animals";
import * as Oc from "./octo";
import { FPS, SHOTS, V3, W, add, clamp01, smooth, lerp, AQ, A as AQP, O as OCP, INKY_T, BLOT_T, DRAIN, TANK_B, TANK_C, REEF, BOAT, PIPE_OUT, escapeAt, inkyOcean, pipeAt, pipeU } from "./story";
import { NOINK } from "./ink";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";

// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>(); private free: Entry[] = []; private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) { const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw }; this.reqs.push(r); return r; }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g)); e.tex.needsUpdate = true; this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
const UNIT = new THREE.PlaneGeometry(1, 1);
/** lit flat character card (cardShade), unit quad scaled per drawing, base on the ground */
export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(UNIT, this.mat); this.mesh.customDepthMaterial = this.dmat;
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  bind() { const t = this.r?.tex; if (t) { this.mat.map = t; this.dmat.map = t; } }
}
/** unlit effect card: hard cut-out, soft see-through, or a multiply ground blob */
export class Fx {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(UNIT, this.mat); this.mesh.visible = false; this.mesh.layers.set(NOINK); parent.add(this.mesh);
  }
  use(soft: boolean) { this.mesh.material = soft ? this.soft : this.mat; }
  bind() {
    const t = this.r?.tex; if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    } else { this.mat.map = t; this.soft.map = t; this.mesh.renderOrder = 0; }
  }
}

// ---------------- placements ----------------
/** a card: design size dw x dh (ground at dh - 25), m = metres per design unit */
export type Place = { key: string; draw: (p: Pen) => void; x: number; y: number; z: number; dw: number; dh: number; m: number; mirror?: boolean; lit?: boolean; roll?: number };
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean };
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun: THREE.Vector3 };
export type Stage = { places: Place[]; fx: FxPlace[] };

const q = (v: number, n = 120) => Math.round(v * n) / n;
const fk = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));
const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = cam.sun.dot(cam.right) * (mirror ? -1 : 1), sy = -cam.sun.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};
const mirrorOf = (cam: CamInfo, dx: number, dz: number) => dx * cam.right.x + dz * cam.right.z < 0;
const blinkAt = (t: number, i: number) => {
  let s = 0.3 + hh(i, 3) * 1.2, k = 0;
  while (s < t + 1) { if (t >= s && t < s + 4 / FPS) return true; s += 0.5 + 1.8 * hh(i, 10 + k++); }
  return false;
};
const contact = (out: Stage, pos: V3, w: number, h: number) =>
  out.fx.push({ key: "blob|contact", cw: 128, ch: 128, draw: (p) => fxContact(p, "#5c6478"), x: pos[0], y: pos[1] + 0.02, z: pos[2], w, h, flat: true });
const card = (out: Stage, cam: CamInfo, key: string, draw: (p: Pen, light: number) => void, pos: V3, dw: number, dh: number, m: number, dir: [number, number] = [1, 0], blob = 0) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  out.places.push({ key: `${key}|${q(light, 4)}`, draw: (p) => draw(p, light), x: pos[0], y: pos[1], z: pos[2], dw, dh, m, mirror });
  if (blob) contact(out, pos, blob, blob * 0.45);
};
const person = (out: Stage, cam: CamInfo, i: number, o: Outfit, pos: V3, t: number, opts: { expr?: Expr; mode?: "stand" | "sit" | "stroll"; phase?: number; look?: number; wave?: number; headTilt?: number } = {}) => {
  const light = light2D(cam, false), fo = { mode: "stand" as const, ...opts, light, seed: (i % 7) + 1, blink: blinkAt(t, i + 50) };
  out.places.push({ key: `P|${fk(o)}|${fk(fo)}`, draw: (p) => bodyFront(p, o, fo), x: pos[0], y: pos[1], z: pos[2], dw: 600, dh: 1000, m: 0.00216 });
  if (opts.mode !== "sit") contact(out, pos, 0.75, 0.4);
};
const OCTO_M = 0.00115;
/** an octopus card; arms move with t, eyes blink unless set */
const octo = (out: Stage, cam: CamInfo, i: number, pos: V3, o: Oc.OctoOpts, t: number, scale = 1, dir: [number, number] = [1, 0]) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  const oo: Oc.OctoOpts = { ...o, light, phase: q((o.phase ?? t * 0.45) % 1, 24), eyes: o.eyes ?? (blinkAt(t, i) ? "closed" : "lid") };
  out.places.push({ key: `octo|${fk(oo)}`, draw: (p) => Oc.octopus(p, oo), x: pos[0], y: pos[1], z: pos[2], dw: Oc.OCTO_W, dh: Oc.OCTO_H, m: OCTO_M * scale, mirror });
};

const KEEPER: Outfit = { jacket: "#3f7a4a", pants: "#3b3f52", boots: INK, hat: "cap", cap: "#e2a33c", buttons: "#f1efe6" };
const VET: Outfit = { jacket: "#3a7fb0", pants: "#2f3b52", boots: INK, hat: "hair", hair: "#4a3426", buttons: "#f1efe6" };
const KEEPER2: Outfit = { jacket: "#3f7a4a", pants: "#3b3f52", boots: INK, hat: "hair", hair: "#2b2024", buttons: "#f1efe6", build: "stout" };
const FISHER: Outfit = { jacket: "#f2c230", pants: "#2f3b52", boots: INK, hat: "cap", cap: "#f2c230", buttons: "#2f3b52", moustache: "#6a4a30" };

/** fish swimming in the back display tanks (aquarium shots) */
const backFish = (out: Stage, cam: CamInfo, t: number) => {
  for (let k = 0; k < 4; k++) for (let j = 0; j < 3; j++) {
    const u = ((t * (0.08 + 0.03 * j) + hh(k * 3 + j, 2)) % 1), dir = j % 2 ? 1 : -1, x = AQ[0] - 9 + k * 6 + (dir > 0 ? -1.5 + 3 * u : 1.5 - 3 * u);
    card(out, cam, `bfish|${(k + j) % 3}`, (p, light) => A.fish(p, { light, col: ["#f2a33c", "#7fb0c8", "#e2534a"][(k + j) % 3] }), [x, 1.5 + 0.35 * j + 0.08 * Math.sin(t * 2 + j), -12.6 + (j - 1) * 0.3], A.FISH_W, A.FISH_H, 0.0007, [dir, 0]);
  }
};
const bubbles = (out: Stage, key: string, x: number, y: number, z: number, t: number, s = 1) =>
  out.fx.push({ key: `bub${key}${q((t * 0.8) % 1, 30)}`, cw: 200, ch: 300, draw: (p) => A.bubbles(p, q((t * 0.8) % 1, 30)), x, y, z, w: 0.35 * s, h: 0.5 * s, soft: true });
const trailFx = (out: Stage, k: number) => {
  // wet trail from the tank's right side to the drain (top view, flat), k = how much of it exists
  const a: V3 = AQP(1.95, 0, -5.1), b = DRAIN, mid: V3 = [(a[0] + b[0]) / 2, 0.012, (a[2] + b[2]) / 2], len = Math.hypot(b[0] - a[0], b[2] - a[2]);
  if (k <= 0) return;
  out.fx.push({ key: `trail|${q(k, 10)}`, cw: 900, ch: 200, draw: (p) => Oc.trail(p, k), x: mid[0], y: 0.012, z: mid[2], w: len, h: 0.4, flat: true, rot: -Math.atan2(b[2] - a[2], b[0] - a[0]) });
};
const KELP: V3[] = [[-3, -10, -8.5], [2.5, -10, -9.5], [-5.5, -10, -4], [5.5, -10, -3.5], [-1.5, -10, -11], [4.5, -10, -7.5], [-7, -10, -9], [7, -10, -10]];

/** everything on stage for shot id at time t */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] }, f = Math.round(t * FPS), s = SHOTS[id - 1];
  const after = (w: number) => f >= w - 2;
  if (s.place === "aqua") {
    backFish(out, cam, t);
    out.fx.push({ key: "drain", cw: 300, ch: 300, draw: (p) => Oc.drain(p), x: DRAIN[0], y: 0.011, z: DRAIN[2], w: 0.42, h: 0.42, flat: true });
    const night = s.light === "night";
    // the main tank's residents
    const inkyHome = ![2, 18, 19, 20, 21, 22, 25, 29, 30, 31].includes(id) && !(id === 1);
    if (inkyHome) {
      const o: Oc.OctoOpts =
        id === 3 ? { eyes: after(W("final")) ? "wide" : undefined, look: 0 } :
        id === 9 ? { scars: true, eyes: after(W("curaron")) ? "happy" : undefined, look: -0.6 } :
        id === 10 ? { eyes: "happy" } :
        id === 11 ? { mode: "reach", reach: clamp01((f - 1220) / 60), eyes: "wide", look: 1 } :
        id === 14 ? { mode: "wave", eyes: "happy", phase: (t * 0.9) % 1 } :
        id === 16 ? { look: 0.6, eyes: after(W("rendija")) ? "wide" : undefined } :
        id === 17 ? { mode: "reach", reach: clamp01((f - 2150) / (W("puerta") - 2150)), look: 1, eyes: "wide" } :
        { look: id === 13 ? 0 : 0.3 };
      const pos: V3 = id === 16 || id === 17 ? AQP(1.15, 1.55, -5.55) : id === 11 ? add(INKY_T, [0.2, 0, 0.25]) : id === 13 || id === 14 ? add(INKY_T, [0.15, 0, 0.45]) : INKY_T;
      octo(out, cam, 1, pos, { scars: id <= 9, ...o }, t, id === 13 || id === 14 ? 1.05 : 1);
    }
    if (id === 1) octo(out, cam, 1, AQP(1.25, 1.03, -6.0), { mode: "reach", reach: clamp01(f / 70), look: 1, eyes: "wide" }, t);
    if (id === 2) octo(out, cam, 1, AQP(2.0 + 0.4 * smooth((f - 90) / 110), 0, -4.6 + 0.4 * smooth((f - 90) / 110)), { mode: "crawl", phase: (t * 1.2) % 1 }, t);
    if ([18, 19, 20, 21, 22].includes(id)) {
      const e = escapeAt(f);
      octo(out, cam, 1, e.p, { mode: e.mode, reach: 1, phase: e.mode === "crawl" ? (t * 1.2) % 1 : undefined, eyes: id >= 20 ? "wide" : undefined, look: id >= 20 ? 0.7 : 0.4 }, t, e.s);
    }
    if (id === 19) trailFx(out, clamp01((f - 2410) / 120));
    if (id === 20 || id === 21 || id === 22) trailFx(out, 1);
    if (id === 25) trailFx(out, 1);
    // Blotchy, the smaller octopus sharing the tank
    const blotNow = (id >= 12 && id <= 31 && ![18, 19, 20, 21, 22, 30].includes(id)) && !(id === 12 && !after(W("blotchy") - 30));
    if (blotNow) {
      const pos: V3 = id === 29 || id === 31 ? add(BLOT_T, [-0.4, 0, 0.75]) : BLOT_T;
      const pop = id === 12 ? smooth((f - (W("blotchy") - 30)) / 8) : 1;
      octo(out, cam, 2, pos, { col: Oc.BLOTCHY, spots: true, eyes: night ? "closed" : id === 29 || id === 31 ? "wide" : undefined, look: id === 29 || id === 31 ? 0.8 : -0.4 }, t, 0.68 * pop, [-1, 0]);
    }
    // people
    if (id === 8) { person(out, cam, 10, KEEPER, AQP(-2.4, 0, -4.2), t, { expr: "smile", look: 0.5 }); person(out, cam, 11, VET, AQP(2.5, 0, -4.0), t, { expr: "neutral", look: -0.5 }); }
    if (id === 9) person(out, cam, 11, VET, AQP(1.3, 0, -4.5), t, { expr: after(W("curaron")) ? "smile" : "neutral", look: -0.7 });
    if (id === 15) { person(out, cam, 10, KEEPER, AQP(-2.6 - 0.25 * (t - 61), 0, -3.8), t, { expr: "neutral", mode: "stroll", phase: t * 1.1, look: -0.4 }); card(out, cam, "mop", (p, light) => Oc.mop(p, { light }), AQP(-1.9 - 0.25 * (t - 61), 0, -3.7), Oc.MOP_W, Oc.MOP_H, 0.0016); }
    if (id === 25) {
      person(out, cam, 10, KEEPER, AQP(-0.9, 0, -4.2), t, { expr: after(W("vacio")) ? "shock" : "neutral", look: 0.4 });
      person(out, cam, 12, KEEPER2, AQP(1.0, 0, -4.0), t, { expr: after(W("rastro")) ? "shock" : "neutral", look: after(W("siguieron")) ? 0.9 : -0.3 });
    }
    if (id === 29) person(out, cam, 11, VET, AQP(1.15, 0, -4.7), t, { expr: after(W("caras")) ? "grin" : "smile", look: -0.8 });
    if (id === 31) person(out, cam, 12, KEEPER2, AQP(1.05, 0, -4.7), t, { expr: after(W("vigilarian")) ? "stern" : "neutral", look: -0.8, headTilt: 0.06 });
    if (id === 30) {
      // Bermuda: an octopus climbs out of its tank, over the gap, into the neighbours' tank
      const u = clamp01((f - W("escapaba")) / (W("comerse") - W("escapaba"))), arc = Math.sin(Math.PI * u);
      const p: V3 = [lerp(TANK_B[0], TANK_C[0] + 0.5, smooth(u)), 1.03 + 1.6 * arc, TANK_B[2]];
      octo(out, cam, 3, p, { col: Oc.BERMUDA, mode: u > 0 && u < 1 ? "crawl" : u >= 1 ? "idle" : "reach", reach: 0.6, eyes: u >= 1 && after(W("comerse")) ? "happy" : "wide", look: -1 }, t, 0.9, [-1, 0]);
      card(out, cam, "crab", (p2, light) => Oc.crab(p2, { light, phase: t }), [TANK_C[0] - 0.4, 1.07, TANK_C[2] + 0.2], Oc.CRAB_W, Oc.CRAB_H, 0.0012);
      for (let j = 0; j < 2; j++) { const uu = (t * 0.15 + j * 0.5) % 1; card(out, cam, `cfish|${j}`, (p2, light) => A.fish(p2, { light, col: j ? "#f2a33c" : "#7fb0c8" }), [TANK_C[0] - 0.8 + 1.6 * uu, 1.6 + 0.3 * j, TANK_C[2] - 0.2], A.FISH_W, A.FISH_H, 0.0008, [1, 0]); }
    }
  }
  if (s.place === "sea") {
    const trapAt: V3 = add(REEF, [1.4, 0, -0.2]);
    if (id === 4) octo(out, cam, 1, REEF, { eyes: undefined, look: 0.3 }, t, 1.05);
    if (id === 5 || id === 6) {
      const caught = id === 6 || after(W("trampa"));
      octo(out, cam, 1, caught ? add(trapAt, [0, 0.02, -0.08]) : add(REEF, [0.6 + 0.6 * clamp01((f - 555) / 70), 0, 0]), { scars: id === 6, eyes: id === 6 ? "lid" : caught ? "wide" : undefined, look: id === 6 ? -0.4 : 0.6, mode: caught ? "squeeze" : "crawl", phase: (t * 1.1) % 1 }, t, 0.85);
      card(out, cam, "trap", (p, light) => Oc.trap(p, { light }), add(trapAt, [0, 0, 0.12]), Oc.TRAP_W, Oc.TRAP_H, 0.0016);
    }
    if (id === 7) {
      person(out, cam, 20, FISHER, add(BOAT, [0.4, 0.6, 0.1]), t, { expr: "smile", look: 0.4, wave: after(W("rescato")) ? 0.5 : undefined });
      card(out, cam, "trap", (p, light) => Oc.trap(p, { light }), add(BOAT, [1.25, 0.6, 0.15]), Oc.TRAP_W, Oc.TRAP_H, 0.0011);
      octo(out, cam, 1, add(BOAT, [1.25, 0.62, 0.05]), { mode: "squeeze", eyes: "wide", look: -0.5 }, t, 0.6);
    }
  }
  if (s.place === "pipe") {
    const u = pipeU(f), p = pipeAt(u);
    octo(out, cam, 1, [p[0], p[1] - 0.85, p[2]], { mode: "swim", eyes: "wide", phase: (t * 2) % 1 }, t, 0.9);
    bubbles(out, "p", p[0] + 0.2, p[1] - 0.1, p[2] + 0.4, t, 1.2);
  }
  if (s.place === "ocean") {
    KELP.forEach((k, i) => card(out, cam, `kelp|${q(((t * 0.25 + i * 0.13) % 1), 24)}`, (p, light) => Oc.kelp(p, { light, phase: q(((t * 0.25 + i * 0.13) % 1), 24) }), OCP(k[0], k[1], k[2]), Oc.KELP_W, Oc.KELP_H, 0.0062));
    for (let i = 0; i < 5; i++) out.fx.push({ key: "ray", cw: 200, ch: 800, draw: (p) => Oc.ray(p), x: OCP(-6 + i * 3.2, 0, 0)[0], y: -4.5, z: -9 - (i % 2) * 2, w: 2.4, h: 10, soft: true, rot: 0.12 });
    for (let j = 0; j < 6; j++) { const u = (t * 0.06 + j * 0.09) % 1; card(out, cam, `ofish|${j % 2}`, (p, light) => A.fish(p, { light, col: j % 2 ? "#f2c23c" : "#7fb0c8" }), OCP(-8 + 16 * u, -5 + 0.4 * Math.sin(j * 2.1) - (j % 3) * 0.35, -9.5 + (j % 3) * 0.4), A.FISH_W, A.FISH_H, 0.0009, [1, 0]); }
    if (id === 24) {
      const u = clamp01((f - 3080) / 50), p: V3 = add(PIPE_OUT, [1.2 + 1.5 * smooth(u), 0.15 + 0.4 * u, 0.3 * u]);
      octo(out, cam, 1, p, { mode: u < 1 ? "swim" : "idle", eyes: u < 1 ? "wide" : "happy", phase: (t * 2) % 1 }, t, 0.95);
      bubbles(out, "o", PIPE_OUT[0] + 1.2, PIPE_OUT[1] + 0.8, PIPE_OUT[2] + 0.2, t, 1.6);
    }
    if ([26, 27, 28, 32].includes(id)) {
      const p = inkyOcean(f);
      const o: Oc.OctoOpts = id === 26 ? { mode: "swim", eyes: "happy", phase: (t * 1.4) % 1 } : id === 28 ? { mode: f > 3800 && f < 3890 ? "squeeze" : "idle", eyes: "wide" } : id === 32 ? { mode: "wave", eyes: "happy", phase: (t * 0.9) % 1 } : { eyes: after(W("pico")) ? "wide" : undefined, look: 0.2 };
      octo(out, cam, 1, p, o, t, 1);
      if (id === 26) bubbles(out, "s", p[0] - 0.3, p[1] + 0.9, p[2], t, 0.8);
    }
  }
  return out;
};
