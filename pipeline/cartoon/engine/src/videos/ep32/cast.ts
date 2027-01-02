// Animalario cast as lit flat cards in the 3D world (same machinery as the bridge short's cast.ts): one canvas per
// distinct drawing (pool), yaw-only billboards shaded by cardShade(), painted crescent toward the far side of the sun,
// soft multiply contact blobs under everything that stands; cards, effects and blobs live on the NOINK layer.
import * as THREE from "three";
import { Pen, bodyFront, fxContact, INK, KID, Outfit, Expr } from "./toon";
import * as A from "./animals";
import { FPS, V3, W, HERO, SHORE, GUEST, GUEST2, PILE, RAFT, KELP, HIST, RANGERP, DIVE, REEF, OT_M, FLOAT_Y, BANK, add, clamp01, swimP, surfP } from "./story";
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

/** the sea otter card: floating poses sit on the water (no contact blob), the sitting pose stands on the shore */
const otter = (out: Stage, cam: CamInfo, i: number, pos: V3, dir: [number, number], o: A.OtOpts, t: number, scale = 1) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  const oo = { ...o, light, eyes: o.eyes ?? (blinkAt(t, i) ? "closed" : "lid") } as A.OtOpts;
  out.places.push({ key: `ot|${fk(oo)}`, draw: (p) => A.seaOtter(p, oo), x: pos[0], y: pos[1], z: pos[2], dw: A.OT_W, dh: A.OT_H, m: OT_M * scale, mirror });
  if (o.mode === "sit") contact(out, pos, 0.75 * scale, 0.32 * scale);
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
const VISITOR: Outfit = { jacket: "#e2453c", pants: "#3b5b9a", boots: "#4a3426", hat: "hair", hair: "#2a2226" };
void bodyFront; void INK; void KID;

/** scale a floating card about its waterline so a smaller otter still floats (card base moves up with the scale) */
const fy = (sc: number) => FLOAT_Y * sc;
const kelpMatAt = (out: Stage, x: number, z: number, w: number, seed: number, k = 1) =>
  out.fx.push({ key: `kelp|${q(seed, 4)}|${q(k, 10)}`, cw: 512, ch: 512, draw: (p) => A.kelpMat(p, seed, k), x, y: 0.012, z, w, h: w, flat: true, rot: seed });
const stalk = (out: Stage, cam: CamInfo, x: number, z: number, t: number, seed: number, k = 1, m = 0.0013) => {
  const kk = q(k, 10), tt = q(t % 6, 6);
  out.places.push({ key: `stalk|${kk}|${tt}|${q(seed, 4)}`, draw: (p) => A.kelpStalk(p, { k: kk, t: tt, seed }), x, y: -15 * m, z, dw: 300, dh: 900, m, mirror: false });
  void cam;
};
const urchinOn = (out: Stage, cam: CamInfo, x: number, y: number, z: number, t: number, s = 1) =>
  card(out, cam, `urch|${q((t * 2) % 1, 6)}`, (p) => A.urchin(p, { t: q((t * 2) % 1, 6) }), [x, y, z], 200, 200, 0.0028 * s, [1, 0], 0);
const splash = (out: Stage, t: number, x: number, z: number, w = 0.9, t0 = 0) => {
  const u = t - t0; if (u < 0 || u > 0.6) return;
  out.fx.push({ key: `spl${q(u / 0.6, 12)}`, cw: 300, ch: 300, draw: (p) => fxSplashP(p, u / 0.6), x, y: 0.25, z, w, h: w, soft: true });
};
const fxSplashP = (p: Pen, u: number) => { for (let k = 0; k < 9; k++) { const a = Math.PI * (0.1 + 0.8 * k / 8), r = 40 + 110 * u; p.ell(150 + Math.cos(a) * r, 250 - Math.sin(a) * r * 1.3 + 160 * u * u, 16 * (1 - u) + 4, 20 * (1 - u) + 4, "#eaf8ff", 4); } };
/** the raft: otters floating around RAFT (n = how many are shown, grown one by one) */
const RAFT_SPOTS: [number, number][] = [[0, 0], [-1.6, 0.9], [1.5, 1.0], [-2.9, -0.4], [2.8, -0.2], [-0.6, -1.2], [1.0, -1.5], [-3.6, 1.7], [3.8, 1.6], [-1.9, -2.3], [2.2, -2.6], [0.2, 2.0], [-4.8, 0.4], [4.9, 0.6], [-3.0, -3.1], [3.4, -3.4], [0.0, -3.2], [-5.6, -1.6], [5.6, -1.4]];
const raft = (out: Stage, cam: CamInfo, f: number, t: number, n: number, t0 = -1, skip: number[] = [], eyes?: "closed") => {
  for (let k = 0; k < Math.min(n, RAFT_SPOTS.length); k++) {
    if (skip.includes(k)) continue;
    const s = t0 >= 0 ? popK(f, t0 + k * 4) : 1; if (s <= 0) continue;
    const [dx, dz] = RAFT_SPOTS[k], sc = 0.92 + 0.12 * hh(k, 2);
    otter(out, cam, 40 + k, [RAFT[0] + dx, fy(sc * s), RAFT[2] + dz], k % 3 === 1 ? [-1, 0] : [1, 0], { mode: "back", phase: t + k, eyes: eyes ?? (hh(k, 5) < 0.4 ? "closed" : undefined), kelp: hh(k, 7) < 0.3 ? 1 : 0 }, t, sc * s);
  }
};

/** everything on stage for shot id at time t (seconds since frame 0) */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] }, f = Math.round(t * FPS);
  const after = (w: number) => f >= w - 2;
  const ramp = (a: number, b: number) => q(clamp01((f - a) / Math.max(1, b - a)), 12);
  const R: [number, number] = [1, 0], Lf: [number, number] = [-1, 0];
  const hero = (o: A.OtOpts, pos: V3 = HERO) => otter(out, cam, 1, pos, R, { mode: "back", phase: t, ...o }, t);
  const sit = (o: A.OtOpts) => otter(out, cam, 2, SHORE, R, { mode: "sit", phase: t, ...o }, t);
  // ambient kelp mats around the hero spot and the raft (a kelp bed)
  const bed = () => { for (const [x, z, w, s] of [[-1.8, -6.4, 1.6, 0.3], [2.2, -6.8, 1.9, 1.2], [-3.8, -7.4, 1.5, 2.1], [4.2, -7.6, 1.6, 3.7]] as number[][]) kelpMatAt(out, HERO[0] + x, HERO[2] + (z + 5), w, s); };
  const bedRaft = () => { for (const [x, z, w, s] of [[-4, -2.4, 2.0, 0.6], [3, -3.8, 2.2, 1.4], [-1, -4.6, 1.6, 2.2], [6, -2.4, 1.8, 3.1], [-7, -3.2, 1.7, 4.4]] as number[][]) kelpMatAt(out, RAFT[0] + x, RAFT[2] + z, w, s); };
  if ([1, 2, 4, 9, 10, 11, 12, 13, 17, 18, 25, 26, 27, 32, 35, 38].includes(id)) bed();
  if ([3, 28, 29, 30, 31, 36, 39].includes(id)) bedRaft();
  // ---- hook: the pouch + the favourite rock ----
  if (id === 1) hero({ paws: after(W("bolsillo")) ? "up" : "chest", item: after(W("bolsillo")) ? "rock" : null, eyes: after(W("brazo")) ? "open" : undefined });
  if (id === 2) hero({ paws: "chest", item: after(W("piedra") - 4) ? null : "rock", chestRock: after(W("piedra") - 4), eyes: after(W("favorita")) ? "closed" : "open", mouth: after(W("favorita")) ? 0.6 : 0 });
  if (id === 3) { raft(out, cam, f, t, 9); hero({ paws: "chest", chestRock: true }, add(RAFT, [0, FLOAT_Y - RAFT[1], 0])); }
  if (id === 4) hero({ paws: "bang", phase: t, item: "clam", chestRock: true, eyes: after(W("loco")) ? "wide" : undefined });
  // ---- dato 1: the fur ----
  if (id === 5) sit({ paws: "chest", fluff: after(W("denso")) ? 1 : 0, eyes: after(W("denso")) ? "open" : undefined });
  if (id === 6) sit({ paws: "rub", fluff: 1 });
  if (id === 7) { sit({ paws: "chest", eyes: after(W("cabeza")) ? "open" : undefined }); const k = popK(f, W("persona") - 4); if (k > 0) person(out, cam, 3, VISITOR, GUEST, t, { expr: after(W("cabeza")) ? "grin" : "neutral", look: -1 }, k); }
  if (id === 8) { const p = swimP(f); otter(out, cam, 1, [p[0], FLOAT_Y, p[2]], R, { mode: "swim", phase: t }, t); }
  if (id === 9) hero({ paws: "chest", fluff: 1, eyes: after(W("helada")) ? "closed" : undefined });
  if (id === 10) hero({ paws: "rub", fluff: 1 });
  if (id === 11) hero({ paws: "chest", eyes: "open" });
  // ---- dato 2: eats a quarter of its weight ----
  if (id === 12) hero({ paws: "eat", item: "crab", mouth: q(0.5 + 0.5 * Math.sin(t * 9), 4) });
  if (id === 13) hero({ paws: "eat", item: "clam", mouth: q(0.5 + 0.5 * Math.sin(t * 9), 4), eyes: after(W("peso")) ? "wide" : undefined });
  if (id === 14) {
    person(out, cam, 3, VISITOR, GUEST2, t, { expr: after(W("quince")) ? "shock" : "neutral", look: -1 });
    const n = after(W("quince") - 4) ? Math.min(14, 1 + Math.floor((f - W("quince") + 4) / 3)) : 0;
    if (n > 0) card(out, cam, `pile|${n}`, (p, light) => A.foodPile(p, { light, n }), PILE, 700, 420, 0.0015, R, 0.8);
    otter(out, cam, 2, add(PILE, [-0.85, 0, -0.15]), R, { mode: "sit", phase: t, eyes: after(W("dia", 2)) ? "wide" : undefined }, t, 0.8);
  }
  if (id === 15) { const k = ramp(1561 + 6, 1620 - 8); otter(out, cam, 1, DIVE, R, { mode: "dive", dive: k, phase: t }, t); splash(out, t, DIVE[0] + 0.1, DIVE[2], 1.1, (1561 + 4) / FPS); }
  if (id === 16) { const p = surfP(f); otter(out, cam, 1, [p[0], FLOAT_Y, p[2]], R, { mode: "swim", phase: t, item: after(W("cangrejos")) ? (after(W("erizos")) ? "urchin" : after(W("almejas")) ? "clam" : "crab") : null }, t); splash(out, t, p[0] + 0.5, p[2], 0.8, 1620 / FPS); }
  if (id === 17) hero({ paws: "eat", item: "urchin", mouth: q(0.5 + 0.5 * Math.sin(t * 10), 4) });
  if (id === 18) hero({ paws: "chest", eyes: "open" });
  // ---- dato 3: the kelp forest keeper ----
  const kelpAll = (k: number, n = 9) => {
    const spots = [[-1.6, -1.4], [-0.6, -2.0], [0.6, -1.6], [1.6, -2.2], [-2.4, -0.6], [2.6, -0.8], [-0.2, -2.9], [1.2, -3.2], [-1.4, -3.4]];
    spots.slice(0, n).forEach(([dx, dz], i) => stalk(out, cam, KELP[0] + dx, KELP[2] + dz, t, i * 1.7, k * (0.75 + 0.25 * hh(i, 4))));
    for (const [dx, dz, w, s] of [[-1, -1.2, 1.8, 0.2], [1.3, -2.0, 2.0, 1.1], [0.2, -3.0, 1.7, 2.3], [-2.6, -2.4, 1.5, 3.4]]) kelpMatAt(out, KELP[0] + dx, KELP[2] + dz, w, s, k);
  };
  const urchinsOnReef = (n: number, t0 = -1) => {
    for (const [x, z] of REEF) kelpMatAt(out, x, z, 1.4, x, 0.6);
    let c = 0;
    for (const [x, z, top] of REEF) for (const [dx, dz] of [[0, 0], [0.32, 0.16], [-0.3, 0.2], [0.14, -0.3], [-0.18, -0.26]]) {
      if (c >= n) return; const s = t0 >= 0 ? popK(f, t0 + c * 3) : 1; c++;
      if (s > 0) urchinOn(out, cam, x + dx, top - 0.05, z + dz, t + c, s);
    }
  };
  if (id === 19) { kelpAll(1); otter(out, cam, 1, add(KELP, [0.6, 0, 0.4]), R, { mode: "back", phase: t, paws: "chest" }, t); }
  if (id === 20) { kelpAll(1 - 0.55 * ramp(W("comen") - 4, 2182)); urchinsOnReef(6); }
  if (id === 21) { kelpAll(0.45 * (1 - ramp(W("multiplican"), W("pelado") + 6)), 9); urchinsOnReef(20, W("multiplican") - 4); }
  if (id === 22) {
    const eat = after(W("come", 3) - 4), grow = ramp(W("bosque", 1) - 6, 2441 - 10);
    kelpAll(0.05 + 0.95 * grow); urchinsOnReef(eat ? Math.max(0, 20 - Math.floor((f - W("come", 3)) / 2)) : 20);
    otter(out, cam, 1, add(KELP, [0.9, 0, 0.5]), R, { mode: "back", phase: t, paws: "eat", item: "urchin", mouth: q(0.5 + 0.5 * Math.sin(t * 10), 4) }, t);
  }
  // ---- the history: nearly gone, protected, back ----
  if (id === 23) { const n = after(W("desaparecen")) ? 2 : 6; for (let k = 0; k < n; k++) otter(out, cam, 60 + k, [HIST[0] + [0, -2.4, 2.2, -4.2, 3.9, 1.2][k], FLOAT_Y, HIST[2] + [0, 1.1, -1.2, -0.5, 0.8, 1.8][k]], k % 2 ? Lf : R, { mode: "back", phase: t + k, eyes: "closed" }, t); }
  if (id === 24) {
    person(out, cam, 4, RANGER, RANGERP, t, { expr: after(W("protegieron")) ? "grin" : "neutral", look: 1, wave: after(W("volvieron")) ? 1 : 0 });
    const n = after(W("volvieron") - 4) ? Math.min(7, 2 + Math.floor((f - W("volvieron") + 4) / 5)) : 2;
    for (let k = 0; k < n; k++) { const s = k < 2 ? 1 : popK(f, W("volvieron") - 4 + (k - 2) * 5); otter(out, cam, 60 + k, [HIST[0] + [0, -1.1, 1.0, -1.8, 1.7, -0.6, 0.5][k], fy(s), HIST[2] + [0, 0.6, 0.8, 0.1, 0.2, 1.2, 1.4][k]], k % 2 ? Lf : R, { mode: k === 1 ? "swim" : "back", phase: t + k }, t, s); }
  }
  if (id === 25) hero({ paws: "hug", eyes: after(W("adorable")) ? "closed" : "open" });
  // ---- dato 4: sleeping on the water ----
  if (id === 26) hero({ paws: "chest", eyes: "closed" });
  if (id === 27) hero({ paws: "chest", eyes: "closed", kelp: ramp(W("enrolla") - 4, W("cobija") + 4) });
  if (id === 28) { raft(out, cam, f, t, after(W("balsas") - 6) ? 19 : 4, W("balsas") - 6, [], "closed"); }
  if (id === 29) {
    raft(out, cam, f, t, 19, -1, [], "closed");
    const k = popK(f, W("toman") - 6);
    if (k > 0) card(out, cam, `pair|${q((t * 0.4) % 1, 8)}`, (p, light) => A.otterPair(p, { light, phase: q((t * 0.4) % 1, 8) * 6 }), [RAFT[0] - 2.6, -75 * OT_M * k, RAFT[2] + 1.6], A.OTPAIR_W, A.OTPAIR_H, OT_M * k, R, 0);
  }
  if (id === 30) { raft(out, cam, f, t, 19, -1, [], "closed"); otter(out, cam, 5, [RAFT[0] + 2.7, FLOAT_Y, RAFT[2] + 1.8], R, { mode: "back", phase: t, paws: "hug", pup: true, eyes: "closed" }, t); }
  if (id === 31) { const k = popK(f, 3411); card(out, cam, `pup|${q(t % 3, 8)}`, (p, light) => A.pupFloat(p, { light, phase: q(t % 3, 8), eyes: after(W("corcho")) ? "open" : "lid" }), [RAFT[0] - 0.2, FLOAT_Y * 0.55, RAFT[2] + 2.6], A.OT_W, A.OT_H, OT_M * 0.55 * k, R, 0); }
  // ---- dato 5: the pouch + the rock tool ----
  if (id === 32) hero({ paws: "chest", chestRock: true, item: "clam", eyes: after(W("herramientas")) ? "open" : undefined });
  if (id === 33) sit({ paws: "chest", pouch: ramp(W("brazo", 2) - 4, W("bolsillo", 2) + 4), eyes: after(W("pliegue")) ? "open" : undefined });
  if (id === 34) sit({ paws: "chest", pouch: 1, eyes: after(W("piedra", 2)) ? "wide" : "open" });
  if (id === 35) {
    const bang = after(W("golpea") - 10), broken = after(W("romperlas") + 4);
    hero({ paws: bang && !broken ? "bang" : "chest", phase: (f - W("golpea") + 10) / FPS, chestRock: true, item: broken ? "broken" : "clam", eyes: broken ? "wide" : undefined });
  }
  if (id === 36) { raft(out, cam, f, t, 9); for (const k of [0, 2, 4]) otter(out, cam, 80 + k, [RAFT[0] + RAFT_SPOTS[k][0], FLOAT_Y, RAFT[2] + RAFT_SPOTS[k][1] + 0.05], R, { mode: "back", paws: "bang", item: "clam", chestRock: true, phase: t + k * 0.3 }, t); }
  if (id === 37) sit({ paws: after(W("guarda", 3) - 4) ? "chest" : "up", item: after(W("guarda", 3) - 4) ? null : "rock", pouch: after(W("guarda", 3) - 4) ? 1 : 0, eyes: after(W("bien")) ? "open" : undefined });
  // ---- outro ----
  if (id === 38) hero({ paws: "chest", chestRock: true, eyes: after(W("favorita", 2)) ? "closed" : undefined, mouth: after(W("favorita", 2)) ? 0.5 : 0 });
  if (id === 39) { raft(out, cam, f, t, 19); }
  return out;
};
