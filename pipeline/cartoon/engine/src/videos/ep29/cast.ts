// Animalario cast as lit flat cards in the 3D world (same machinery as the bridge short's cast.ts): one canvas per
// distinct drawing (pool), yaw-only billboards shaded by cardShade(), painted crescent toward the far side of the sun,
// soft multiply contact blobs under everything that stands; cards, effects and blobs live on the NOINK layer.
import * as THREE from "three";
import { Pen, bodyFront, fxContact, INK, KID, Outfit, Expr } from "./toon";
import * as A from "./animals";
import { FPS, SHOTS, V3, W, HERO, PELLETS, BIRDS, NEST, MOUND, MOUND2, LINEUP, CROCP, BESIDE, EDGE, ARM_M, walkPath, BANK, add, clamp01, hop, wadeP, floatP, fleeP } from "./story";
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
/** a card: design size dw x dh (ground at dh - 25), m = metres per design unit, facing = world x/z direction the drawing's
 *  right side points to (side views); front = always face the camera unmirrored */
export type Place = { key: string; draw: (p: Pen) => void; x: number; y: number; z: number; dw: number; dh: number; m: number; mirror?: boolean; lit?: boolean; roll?: number };
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean };
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun: THREE.Vector3 };
export type Stage = { places: Place[]; fx: FxPlace[] };

const q = (v: number, n = 120) => Math.round(v * n) / n;
const fk = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));
const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
/** canvas angle the sun comes FROM on a card facing the camera (45-degree steps keep the texture cache small) */
const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = cam.sun.dot(cam.right) * (mirror ? -1 : 1), sy = -cam.sun.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};
const mirrorOf = (cam: CamInfo, dx: number, dz: number) => dx * cam.right.x + dz * cam.right.z < 0;
/** blink: lids shut for 4 f every 0.5-2.3 s (seeded) */
const blinkAt = (t: number, i: number) => {
  let s = 0.3 + hh(i, 3) * 1.2, k = 0;
  while (s < t + 1) { if (t >= s && t < s + 4 / FPS) return true; s += 0.5 + 1.8 * hh(i, 10 + k++); }
  return false;
};

const arm = (out: Stage, cam: CamInfo, i: number, pos: V3, dir: [number, number], o: A.ArmOpts, t: number, scale = 1, blob = true) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  const oo = { ...o, light, eyes: o.eyes ?? (blinkAt(t, i) ? "closed" : "lid") } as A.ArmOpts;
  out.places.push({ key: `arm|${fk(oo)}`, draw: (p) => A.armadillo(p, oo), x: pos[0], y: pos[1], z: pos[2], dw: A.ARM_W, dh: A.ARM_H, m: ARM_M * scale, mirror });
  if (blob) contact(out, [pos[0], Math.min(pos[1], BANK), pos[2]], 0.85 * scale, 0.32 * scale);
};
const contact = (out: Stage, pos: V3, w: number, h: number) =>
  out.fx.push({ key: "blob|contact", cw: 128, ch: 128, draw: (p) => fxContact(p, "#5c6478"), x: pos[0], y: pos[1] + 0.02, z: pos[2], w, h, flat: true });
const card = (out: Stage, cam: CamInfo, key: string, draw: (p: Pen, light: number) => void, pos: V3, dw: number, dh: number, m: number, dir: [number, number] = [1, 0], blob = 0) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  out.places.push({ key: `${key}|${q(light, 4)}`, draw: (p) => draw(p, light), x: pos[0], y: pos[1], z: pos[2], dw, dh, m, mirror });
  if (blob) contact(out, pos, blob, blob * 0.45);
};
const person = (out: Stage, cam: CamInfo, i: number, o: Outfit, pos: V3, t: number, opts: { expr?: Expr; mode?: "stand" | "sit" | "stroll"; phase?: number; look?: number; wave?: number; headTilt?: number } = {}, scale = 1) => {
  const light = light2D(cam, false), fo = { mode: "stand" as const, ...opts, light, seed: (i % 7) + 1, blink: blinkAt(t, i + 50) };
  out.places.push({ key: `P|${fk(o)}|${fk(fo)}`, draw: (p) => bodyFront(p, o, fo), x: pos[0], y: pos[1], z: pos[2], dw: 600, dh: 1000, m: 0.00216 * scale });
  if (opts.mode !== "sit") contact(out, pos, 0.75 * scale, 0.4 * scale);
};
/** pop-in scale for something that appears at frame a (6-frame spring) */
const popK = (f: number, a: number) => { const u = clamp01((f - a) / 6); return u <= 0 ? 0 : u < 1 ? Math.sin(u * Math.PI * 0.5) * (1 + 0.25 * Math.sin(u * Math.PI)) : 1; };
const bub = (out: Stage, t: number, x: number, z: number, w = 0.35, sp = 0.8) =>
  out.fx.push({ key: `bub${q((t * sp) % 1, 30)}`, cw: 200, ch: 300, draw: (p) => A.bubbles(p, q((t * sp) % 1, 30)), x, y: 0.05, z, w, h: w * 1.45, soft: true });

// outfits (our own cast)
const RANGER: Outfit = { jacket: "#8a7a4a", pants: "#5a5040", boots: "#4a3426", hat: "cap", cap: "#5e6b3a", buttons: "#e8c45a" };
const SCIENTIST: Outfit = { jacket: "#f1efe6", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#4a3426", buttons: "#9ab" };
const SCIENTIST2: Outfit = { jacket: "#f1efe6", pants: "#5a5040", boots: INK, hat: "cap", cap: "#3f7a4a", buttons: "#9ab" };
const VISITOR: Outfit = { jacket: "#e2453c", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#2a2226" };
const VISITOR2: Outfit = { jacket: "#3fa0c8", pants: "#3b3f52", boots: INK, hat: "cap", cap: "#e2a33c" };
const NIGHTKID: Outfit = { ...KID, jacket: "#8fb8f0", pants: "#8fb8f0", hat: "hair", hair: "#2a2226" }; // pyjamas

const moundAt = (out: Stage, cam: CamInfo, pos: V3, open = 0) => card(out, cam, `mound|${q(open, 4)}`, (p) => A.mound(p, { open }), pos, 400, 420, 0.0024, [1, 0], 0.9);
const antsAt = (out: Stage, t: number, x: number, y: number, z: number, w = 0.4) => out.fx.push({ key: `ants${q((t * 2) % 1, 10)}`, cw: 200, ch: 120, draw: (p) => A.ants(p, q((t * 2) % 1, 10)), x, y, z, w, h: w * 0.6 });
const dirtAt = (out: Stage, t: number, x: number, y: number, z: number, w = 0.35) => out.fx.push({ key: `dirt${q((t * 3) % 1, 12)}`, cw: 300, ch: 240, draw: (p) => A.dirt(p, q((t * 3) % 1, 12)), x, y, z, w, h: w * 0.8 });
const hole = (out: Stage, pos: V3, w: number) => out.fx.push({ key: "blob|hole", cw: 128, ch: 128, draw: (p) => fxContact(p, "#3a2618"), x: pos[0], y: pos[1] + 0.025, z: pos[2], w, h: w * 0.5, flat: true });

/** everything on stage for shot id at time t (seconds since frame 0) */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] }, f = Math.round(t * FPS);
  const after = (w: number) => f >= w - 2;
  const ramp = (a: number, b: number) => q(clamp01((f - a) / Math.max(1, b - a)), 12);
  const R: [number, number] = [1, 0], Lf: [number, number] = [-1, 0];
  // ---- the hero on the bank (termite mound behind) ----
  if ([1, 4, 5, 6, 7, 9, 10, 12, 13, 23].includes(id)) {
    const o: A.ArmOpts =
      id === 10 ? { mode: "bend", bend: q(0.5 + 0.5 * Math.sin((f - 1005) / FPS * 3.2 - 1.57), 10) }
      : id === 13 ? { mode: "bend", bend: after(W("puede", 2)) ? 0.35 : q(0.6 * clamp01((f - W("enrollan")) / 20), 10), eyes: after(W("puede", 2)) ? "wide" : undefined }
      : id === 12 ? { mode: "stand", eyes: after(W("bolita")) ? "wide" : undefined }
      : id === 1 ? { mode: "stand", eyes: after(W("cuatrillizos")) ? "wide" : undefined }
      : id === 7 ? { mode: "sniff", phase: t }
      : id === 23 ? { mode: "stand", eyes: after(W("animados")) ? "wide" : undefined }
      : { mode: "stand" };
    arm(out, cam, 1, HERO, R, o, t);
  }
  if ([1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 23].includes(id)) moundAt(out, cam, MOUND, 0.3);
  if (id === 3) arm(out, cam, 1, walkPath(f, 181, add(HERO, [-1.6, 0, 0]), 0.45), R, { mode: "walk", phase: t * 2.2 }, t);
  if (id === 11) arm(out, cam, 1, walkPath(f, 1099, add(HERO, [-2.2, 0, 0.3]), 0.42), R, { mode: "walk", phase: t * 2.2 }, t);
  // ---- crocodile comparison ----
  if (id === 8) {
    arm(out, cam, 2, BESIDE, R, { mode: "stand", eyes: after(W("cocodrilo") + 6) ? "wide" : undefined }, t);
    card(out, cam, "croc", (p, light) => A.croc(p, { light, open: after(W("cocodrilo")) ? q(0.5 + 0.5 * Math.sin(t * 5), 6) : 0 }), CROCP, A.CROC_W, A.CROC_H, 0.0019, Lf, 1.9);
  }
  // ---- the three-banded armadillo ----
  if (id === 14) {
    arm(out, cam, 3, add(LINEUP, [-0.95, 0, 0.35]), R, { mode: "stand", eyes: after(W("solo")) ? "wide" : undefined }, t);
    const k = popK(f, W("dos", 2) - 3);
    if (k > 0 && !after(W("cierran") + 4)) arm(out, cam, 4, LINEUP, R, { kind: "three", mode: "stand" }, t, 0.6 * k);
    if (after(W("cierran") + 4)) card(out, cam, "tri|1", (p, light) => A.triBall(p, { light, close: 1 }), LINEUP, 520, 520, 0.00072, R, 0.3);
  }
  if (id === 15) {
    const roll = after(W("cabeza") - 6);
    if (!roll) arm(out, cam, 4, LINEUP, R, { kind: "three", mode: "stand" }, t, 0.6);
    else card(out, cam, `tri|${q(ramp(W("encajan") - 10, W("puerta") + 4), 8)}`, (p, light) => A.triBall(p, { light, close: ramp(W("encajan") - 10, W("puerta") + 4) }), LINEUP, 520, 520, 0.00072, R, 0.3);
  }
  if (id === 16) {
    const rollX = 0.25 * Math.max(0, t - W("mascota") / FPS);
    card(out, cam, `tri|r${q(-rollX * 4, 6)}`, (p, light) => A.triBall(p, { light, close: 1, spin: -rollX * 4 }), add(LINEUP, [rollX * 0.4, 0, 0]), 520, 520, 0.00072, R, 0.3);
    const k = popK(f, W("mundial") - 3);
    if (k > 0) card(out, cam, `ball|${q(t * 2, 4)}`, (p) => A.football(p, { spin: t * 2 }), add(LINEUP, [-0.5, 0, 0.1]), 300, 320, 0.0008 * k, R, 0.25);
  }
  // ---- crossing the river ----
  if (id === 17) arm(out, cam, 5, EDGE, R, { mode: "sniff", phase: t }, t);
  if (id === 18) { const p = walkPath(f, 2031, add(EDGE, [-1.9, 0, 0]), 0.36); arm(out, cam, 5, [Math.min(p[0], EDGE[0]), p[1], p[2]], R, { mode: p[0] < EDGE[0] ? "walk" : "stand", phase: t * 2 }, t); }
  if (id === 19) arm(out, cam, 5, EDGE, R, { mode: "stand", eyes: after(W("respiracion")) ? "closed" : undefined }, t);
  if (id === 20) {
    const p = wadeP(f), under = p[1] < -0.3;
    arm(out, cam, 5, p, R, { mode: "walk", phase: t * 1.6, wet: p[1] < 0.1, eyes: under ? "closed" : undefined }, t, 1, p[1] > 0.2);
    if (under) bub(out, t, p[0], p[2], 0.22, 1.2);
  }
  if (id === 21) arm(out, cam, 5, EDGE, R, { mode: "stand", puff: ramp(W("aire") - 2, W("aire") + 26), eyes: after(W("aire") + 26) ? "closed" : undefined }, t);
  if (id === 22) arm(out, cam, 5, floatP(f), R, { mode: "float", phase: t, wet: true }, t, 1, false);
  // ---- the startle jump ----
  if (id === 24) {
    const j = hop(f, W("salta") - 2);
    arm(out, cam, 6, [BIRDS[0], BIRDS[1] + j, BIRDS[2]], R, { mode: j > 0.02 ? "jump" : f < W("asusta") ? "sniff" : "stand", phase: t, eyes: after(W("asusta")) ? "wide" : undefined }, t, 1, false);
    contact(out, BIRDS, 0.85 * (1 - 0.5 * Math.min(1, j)), 0.32 * (1 - 0.5 * Math.min(1, j)));
  }
  if (id === 25) {
    const j = Math.max(hop(f, W("saltar") - 2), hop(f, W("golpe") + 4), hop(f, W("mesa") - 4));
    arm(out, cam, 6, [BIRDS[0], BIRDS[1] + j, BIRDS[2]], R, { mode: j > 0.02 ? "jump" : "stand", phase: t, eyes: "wide" }, t, 1, false);
    contact(out, BIRDS, 0.85 * (1 - 0.5 * Math.min(1, j)), 0.32);
    if (after(W("mesa") - 6)) card(out, cam, "table", (p) => A.table(p), add(BIRDS, [0.95, 0, -0.45]), 600, 520, 0.00263 * popK(f, W("mesa") - 6), R, 0);
  }
  if (id === 26) {
    const flee = after(W("escapar") - 6), j = hop(f, W("sorprende") - 4);
    const p = flee ? fleeP(f) : [BIRDS[0], BIRDS[1] + j, BIRDS[2]] as V3;
    arm(out, cam, 6, p, flee ? Lf : R, { mode: flee ? "walk" : j > 0.02 ? "jump" : "stand", phase: t * 3, eyes: "wide" }, t, 1, !(j > 0.02));
    card(out, cam, `jag|${after(W("sorprende")) ? "w" : "l"}`, (p2, light) => A.jaguar(p2, { light, crouch: after(W("sorprende")) ? 0.1 : 0.6, eyes: after(W("sorprende")) ? "wide" : "lid", phase: t * 0.6 }), add(BIRDS, [1.4, 0, -0.3]), A.JAG_W, A.JAG_H, 0.0014, Lf, 1.3);
  }
  // ---- nose + digging ----
  if (id === 27 || id === 28) {
    const digging = id === 28;
    arm(out, cam, 7, PELLETS, R, digging ? { mode: "dig", phase: t } : { mode: "sniff", phase: t }, t);
    moundAt(out, cam, MOUND2, 0.2);
    if (digging) { hole(out, add(PELLETS, [0.62, 0, 0.05]), 0.26 + 0.2 * ramp(3368, 3480)); dirtAt(out, t, PELLETS[0] + 0.3, BANK + 0.18, PELLETS[2] + 0.15, 0.5); }
    if (digging && after(W("imaginas"))) antsAt(out, t, PELLETS[0] + 0.62, BANK + 0.05, PELLETS[2] + 0.15, 0.18);
  }
  // ---- mother + quadruplets ----
  const babies = (n: number, kind: A.ArmKind, sc: number, opts: (k: number) => A.ArmOpts = () => ({ mode: "stand" }), pop0 = -1) => {
    for (let k = 0; k < n; k++) {
      const s = pop0 >= 0 ? popK(f, pop0 + k * 6) : 1; if (s <= 0) continue;
      arm(out, cam, 20 + k, add(NEST, [0.72 + k * 0.3, 0, 0.75 + (k % 2) * 0.1]), R, { kind, ...opts(k) }, t, sc * s);
    }
  };
  if ([2, 29, 30, 32, 35, 36].includes(id)) {
    arm(out, cam, 9, NEST, R, { mode: "stand", eyes: id === 32 ? "closed" : id === 29 && after(W("cuatrillizos", 2)) ? "wide" : undefined }, t);
    if (id === 2) babies(4, "nine", 0.42, () => ({ mode: "stand" }), W("cuatrillizos") - 3);
    if (id === 29) babies(4, "nine", 0.42, () => ({ mode: "stand" }), W("cuatrillizos", 2) - 3);
    if (id === 35 || id === 36) babies(4, "nine", 0.5, (k) => ({ mode: "walk", phase: t * 2 + k * 0.25 }));
  }
  if (id === 31) babies(4, "nine", 0.42);
  if (id === 33) babies(4, "baby", 0.36, (k) => ({ mode: "stand", eyes: k === 1 ? "closed" : undefined }));
  if (id === 34) {
    for (let k = 0; k < 4; k++) arm(out, cam, 30 + k, add(NEST, [0.2 + k * 0.7 + 0.1 * Math.sin(t + k), 0, 0.6 + (k % 2) * 0.5]), k % 2 ? Lf : R, { mode: k % 2 ? "walk" : "sniff", phase: t * 2 + k }, t, 0.55);
    antsAt(out, t, NEST[0] + 1.2, BANK + 0.04, NEST[2] + 1.1, 0.2);
  }
  return out;
};
