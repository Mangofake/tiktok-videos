// Animalario cast as lit flat cards in the 3D world (same machinery as the bridge short's cast.ts): one canvas per
// distinct drawing (pool), yaw-only billboards shaded by cardShade(), painted crescent toward the far side of the sun,
// soft multiply contact blobs under everything that stands; cards, effects and blobs live on the NOINK layer.
import * as THREE from "three";
import { Pen, bodyFront, fxContact, INK, KID, Outfit, Expr } from "./toon";
import * as A from "./animals";
import { FPS, SHOTS, V3, W, HERO, PELLETS, BIRDS, NEST, MOUND, MOUND2, SLEEP, ANT_M, walkPath, BANK, add, clamp01, smooth } from "./story";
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

const ant = (out: Stage, cam: CamInfo, i: number, pos: V3, dir: [number, number], o: A.AntOpts, t: number, scale = 1, blob = true) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  const oo = { ...o, light, eyes: o.eyes ?? (blinkAt(t, i) ? "closed" : "lid") } as A.AntOpts;
  out.places.push({ key: `ant|${fk(oo)}`, draw: (p) => A.anteater(p, oo), x: pos[0], y: pos[1], z: pos[2], dw: A.ANT_W, dh: A.ANT_H, m: ANT_M * scale, mirror });
  if (blob) contact(out, pos, 1.9 * scale, 0.6 * scale);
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

/** everything on stage for shot id at time t (seconds since frame 0) */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] }, f = Math.round(t * FPS), s = SHOTS[id - 1];
  const after = (w: number) => f >= w - 2;
  const ramp = (a: number, b: number) => q(clamp01((f - a) / Math.max(1, b - a)), 12);
  const flick = (k = 1) => q(0.55 + 0.45 * Math.sin(t * 15.7 * k), 8); // tongue in and out (~150 / min)
  // hero at the first mound
  if ([1, 2, 4, 6, 7, 8, 11, 12, 13, 17, 22, 27, 28, 29].includes(id)) {
    const o: A.AntOpts =
      [1, 2, 6, 7, 8].includes(id) ? { mode: "eat", tongue: id === 6 ? q(ramp(W("mide") - 4, W("sesenta") + 8), 10) : flick(id === 7 ? 1.4 : 1), phase: t }
      : id === 11 ? { mode: "stand", eyes: after(W("mastica")) ? "wide" : undefined }
      : id === 12 ? { mode: "stand" }
      : id === 13 ? { mode: "sniff", phase: t }
      : id === 17 ? { mode: "stand" }
      : id === 22 ? { mode: "stand", eyes: "closed" }
      : id === 27 ? { mode: "stand", eyes: after(W("frio")) ? "wide" : undefined }
      : id === 28 ? { mode: "stand", eyes: "closed" }
      : { mode: "stand" };
    ant(out, cam, 1, HERO, [1, 0], o, t);
  }
  if ([1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 17, 22, 27, 28, 29].includes(id)) moundAt(out, cam, MOUND, [1, 2, 6, 7, 8].includes(id) ? 1 : 0.6);
  if ([1, 2, 7, 8].includes(id)) antsAt(out, t, MOUND[0] - 0.4, BANK + 0.4, MOUND[2] + 0.5, id === 8 ? 0.5 : 0.35);
  if (id === 3) ant(out, cam, 1, walkPath(f, 223, add(HERO, [-3.0, 0, 0]), 0.75), [1, 0], { mode: "walk", phase: t * 1.2 }, t);
  if (id === 5) ant(out, cam, 1, walkPath(f, 444, add(HERO, [-2.4, 0, 0]), 0.6), [1, 0], { mode: "walk", phase: t * 1.1 }, t);
  if (id === 9) ant(out, cam, 1, walkPath(f, 1020, add(HERO, [0.5, 0, 0]), 1.0), [1, 0], { mode: "walk", phase: t * 1.3 }, t);
  if ([9, 10, 19].includes(id)) moundAt(out, cam, MOUND2, id === 19 ? q(ramp(W("abre", 2) - 4, W("piedra")), 6) : 0.2);
  if (id === 10) ant(out, cam, 2, add(MOUND2, [-1.4, 0, 0.7]), [1, 0], { mode: "sniff", phase: t }, t);
  if (id === 19) { ant(out, cam, 2, add(MOUND2, [-1.4, 0, 0.7]), [1, 0], { mode: "eat", tongue: flick(), phase: t }, t); if (after(W("abre", 2))) antsAt(out, t, MOUND2[0] - 0.4, BANK + 0.4, MOUND2[2] + 0.6, 0.4); }
  if (id === 13) { const k = popK(f, W("pajaro") - 3); if (k > 0) card(out, cam, "bird", (p, light) => A.bird(p, { light, peck: 0.3 * Math.sin(t * 6) > 0 ? 1 : 0 }), add(HERO, [-1.6, 0, 0.6]), A.BIRD_W, A.BIRD_H, 0.0016 * k, [1, 0]); }
  if (id === 14 || id === 15) ant(out, cam, 3, PELLETS, [1, 0], { mode: "sniff", phase: t, eyes: id === 15 && after(W("tu")) ? "wide" : undefined }, t);
  if (id === 15) { const k = popK(f, W("tu") - 3); if (k > 0) person(out, cam, 4, VISITOR, add(PELLETS, [1.7, 0, 0.9]), t, { expr: "shock", look: -0.6 }, k); }
  if (id === 16 || id === 20 || id === 21) {
    const rear = id === 21 || (id === 20 && after(W("para", 3)));
    ant(out, cam, 5, BIRDS, [1, 0], { mode: rear ? "rear" : "stand", eyes: id === 16 && after(W("peligroso")) || rear ? "wide" : undefined }, t);
    const jx = id === 21 ? 2.1 + 0.45 * (t - 2682 / FPS) : 2.1;
    if (id !== 16 || after(W("peligroso") - 20)) card(out, cam, `jag|${id === 21 ? "w" : "l"}`, (p, light) => A.jaguar(p, { light, crouch: id === 21 ? 0.2 : 0.6, eyes: id === 21 ? "wide" : "lid", phase: t * 0.6 }), add(BIRDS, [jx, 0, -0.2]), A.JAG_W, A.JAG_H, 0.0019, [id === 21 ? 1 : -1, 0], 1.6);
  }
  if (id === 18) { const p = walkPath(f, 2288, add(HERO, [-1.0, 0, 0]), 0.5); ant(out, cam, 1, p, [1, 0], { mode: "walk", phase: t * 1.0 }, t); }
  if ([23, 24, 25, 26, 34].includes(id)) {
    const p = id === 23 ? walkPath(f, 2895, add(NEST, [-2.5, 0, 0.8]), 0.4) : id === 26 ? walkPath(f, 3282, add(NEST, [-2.6, 0, 0.4]), 0.3) : NEST;
    ant(out, cam, 6, p, [1, 0], { mode: id === 23 || id === 26 ? "walk" : "stand", phase: t * 1.0, rider: true }, t);
    if (id === 26) card(out, cam, "jag|far", (p2, light) => A.jaguar(p2, { light, crouch: 0.4, eyes: "lid", phase: t * 0.5 }), add(NEST, [3.2, 0, -1.8]), A.JAG_W, A.JAG_H, 0.0019, [1, 0], 1.6);
  }
  if (id === 29) { const k = popK(f, W("tuyo") - 3); if (k > 0) person(out, cam, 7, VISITOR2, add(HERO, [1.9, 0, 0.6]), t, { expr: "smile", look: -0.6 }, k); }
  if ([30, 31, 32, 33].includes(id)) {
    const bl = id === 32 ? q(ramp(W("tapa") - 6, W("cobija") + 4), 12) : id === 33 ? 1 : 0;
    ant(out, cam, 8, SLEEP, [1, 0], { mode: "sleep", blanket: bl }, t);
    if (id === 31) [[-3.0, 1.4], [-3.8, 1.0]].forEach(([x, z], i) => person(out, cam, 9 + i, i ? SCIENTIST : RANGER, add(SLEEP, [x, 0, z]), t, { expr: "neutral", look: 0.6 }));
  }
  return out;
};
