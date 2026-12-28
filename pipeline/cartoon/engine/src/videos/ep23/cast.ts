// Animalario cast as lit flat cards in the 3D world (same machinery as the bridge short's cast.ts): one canvas per
// distinct drawing (pool), yaw-only billboards shaded by cardShade(), painted crescent toward the far side of the sun,
// soft multiply contact blobs under everything that stands; cards, effects and blobs live on the NOINK layer.
import * as THREE from "three";
import { Pen, bodyFront, fxContact, INK, KID, Outfit, Expr } from "./toon";
import * as A from "./animals";
import { FPS, SHOTS, V3, W, HERO, LINEUP, PELLETS, SWIM, JAG, BIRDS, FISHY, NEST, WADE, DIVE, TAPIR_M, swimPath, walkPath, BANK, JP, add, clamp01, smooth, subjectY } from "./story";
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

const tap = (out: Stage, cam: CamInfo, i: number, pos: V3, dir: [number, number], o: A.TapirOpts, t: number, scale = 1, blob = true) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  const oo = { ...o, light, eyes: o.eyes ?? (blinkAt(t, i) ? "closed" : "lid") } as A.TapirOpts;
  out.places.push({ key: `tap|${fk(oo)}`, draw: (p) => A.tapir(p, oo), x: pos[0], y: pos[1], z: pos[2], dw: A.TAPIR_W, dh: A.TAPIR_H, m: TAPIR_M * scale, mirror });
  if (blob && pos[1] >= BANK - 0.05) contact(out, pos, 1.6 * scale, 0.55 * scale);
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

// fruit branch over BIRDS (shot 17), sprouts (shots 28-29), bushes are world props
const SPROUTS: V3[] = [[-0.9, 0, 0.5], [0.6, 0, 0.7], [1.4, 0, -0.2], [-1.6, 0, -0.4], [0.1, 0, 1.3], [2.2, 0, 0.6], [-2.4, 0, 0.9], [2.9, 0, -0.5]];
const DUNGS: V3[] = [[0, 0, 0], [-1.6, 0, 0.6], [1.5, 0, 0.9], [2.6, 0, -0.3], [-0.8, 0, 1.6], [0.7, 0, 2.0], [-2.4, 0, -0.6], [1.9, 0, 2.4], [-1.4, 0, 2.6], [3.0, 0, 1.3], [0.4, 0, -1.2]];

/** everything on stage for shot id at time t (seconds since frame 0) */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] }, f = Math.round(t * FPS), s = SHOTS[id - 1];
  const after = (w: number) => f >= w - 2; // reactions land 0-3 f before the word
  const sniff = (k = 1) => ({ mode: "sniff" as const, phase: t * 0.5 * k });
  if (s.place === "river") {
    // the hero on the bank
    if ([1, 4, 5, 6, 12, 14, 15, 16, 22, 30, 40, 41].includes(id)) {
      const o: A.TapirOpts = id === 16 ? { mode: "sniff", phase: t * 0.8, curl: 0.3 + 0.5 * Math.sin(t * 3) }
        : id === 15 ? { mode: "stand", curl: 0.2 * Math.sin(t * 2.5) }
        : id === 1 ? { ...sniff(1.2), curl: 0.15 }
        : id === 22 ? { mode: "stand", eyes: after(W("escuchar")) ? "wide" : undefined, curl: after(W("escuchar")) ? 0.6 : 0 }
        : id === 30 || id === 41 ? { mode: "stand" } : { mode: "stand", curl: 0.1 * Math.sin(t * 1.3) };
      tap(out, cam, 1, HERO, [1, 0], o, t);
    }
    if (id === 7) tap(out, cam, 1, walkPath(f, 522, HERO, 0.18), [1, 0], { mode: "walk", phase: t * 0.9 }, t);
    if (id === 2) { const p = walkPath(f, 52, [SWIM[0] - 1, -0.62, SWIM[2]], 0.3); tap(out, cam, 2, p, [1, 0], { mode: "walk", phase: t * 0.8, wet: true }, t, 1, false); bub(out, t, p[0] + 0.6, p[2], 0.3); }
    if ([8, 9, 10, 11, 13].includes(id)) {
      tap(out, cam, 3, LINEUP, [1, 0], { mode: "stand", curl: id === 8 && after(W("cerdo")) ? 0.4 : 0 }, t);
      if (id === 8) { const k = popK(f, 654); if (k > 0) card(out, cam, "pig", (p, light) => A.pig(p, { light }), add(LINEUP, [1.6, 0, 0.35]), A.PIG_W, A.PIG_H, 0.0022 * k, [-1, 0], 0.8 * k); }
      if (id === 9) {
        const kh = popK(f, W("caballo") - 3), kr = popK(f, W("rinoceronte") - 3);
        if (kh > 0) card(out, cam, "horse", (p, light) => A.horse(p, { light }), add(LINEUP, [-1.0, 0, -3.0]), A.HORSE_W, A.HORSE_H, 0.0026 * kh, [1, 0], 1.8 * kh);
        if (kr > 0) card(out, cam, "rhino", (p, light) => A.rhino(p, { light }), add(LINEUP, [2.0, 0, -7.0]), A.RHINO_W, A.RHINO_H, 0.0048 * kr, [-1, 0], 2.8 * kr);
      }
      if (id === 10 || id === 11) person(out, cam, 3, RANGER, add(LINEUP, [1.9, 0, 0.25]), t, { expr: "neutral", look: -0.6 });
      if (id === 13) [[1.65, 0.3], [2.3, 0.05], [2.95, 0.32]].forEach(([x, z], i) => {
        const k = popK(f, W("tres") + 4 + i * 4); if (k > 0) person(out, cam, 60 + i, [RANGER, VISITOR, VISITOR2][i], add(LINEUP, [x, 0, z]), t, { expr: i === 1 ? "shock" : "neutral", look: -0.5 }, k);
      });
    }
    if (id === 12) { tap(out, cam, 1, HERO, [1, 0], { mode: "stand" }, t); }
    if (id === 17) {
      const reach = after(W("ramas")), bite = after(W("boca"));
      tap(out, cam, 4, BIRDS, [1, 0], { mode: reach ? "reach" : "stand", curl: reach ? (bite ? 0.4 : 1) : 0, chew: bite ? 0.5 + 0.5 * Math.sin(t * 10) : 0 }, t);
      out.fx.push({ key: `branch${bite ? 1 : 0}`, cw: 360, ch: 360, draw: (p) => A.branch(p, { bite: bite ? 1 : 0 }), x: BIRDS[0] + 1.0, y: BANK + 1.6, z: BIRDS[2] + 0.05, w: 1.0, h: 1.0 });
      if (!bite && after(W("hojas"))) out.fx.push({ key: "leaf", cw: 120, ch: 120, draw: (p) => p.ell(60, 60, 40, 18, "#5fb84a", 6, 0, 360, 30), x: BIRDS[0] + 0.85 - 0.1 * (t % 1), y: BANK + 1.2 - 0.5 * ((t * 1.2) % 1), z: BIRDS[2] + 0.2, w: 0.2, h: 0.2 });
    }
    if (id === 18) { const p = swimPath(f, 1737, [FISHY[0], -0.42, FISHY[2]], 0.35); tap(out, cam, 5, p, [1, 0], { mode: "swim", wet: true, curl: 0.3 }, t, 1, false); }
    if (id === 19) {
      card(out, cam, `jag|${f >= DIVE ? "w" : "l"}`, (p, light) => A.jaguar(p, { light, crouch: 0.5, eyes: f >= DIVE + 10 ? "wide" : "lid", phase: t * 0.6 }), [JAG[0] + 0.25 * (t - 60.1), JAG[1], JAG[2]], A.JAG_W, A.JAG_H, 0.0019, [1, 0], 1.6);
      const y = subjectY.sinkY(f);
      if (y > -1.6) tap(out, cam, 5, [SWIM[0], y, SWIM[2]], [1, 0], { mode: "swim", wet: true, eyes: f > DIVE - 8 ? "wide" : undefined, curl: 0.3 }, t, 1, false);
      if (f >= DIVE + 4) bub(out, t, SWIM[0] + 0.4, SWIM[2], 0.35);
    }
    if (id === 20) { const p = walkPath(f, 1936, [SWIM[0] + 2, -0.72, SWIM[2]], 0.3); tap(out, cam, 6, p, [1, 0], { mode: "walk", phase: t * 0.8, wet: true }, t, 1, false); bub(out, t, p[0] + 0.5, p[2], 0.3, 1.1); }
    if (id === 21) {
      out.fx.push({ key: `snork${q((t * 2) % (Math.PI * 2), 8)}`, cw: A.SNORK_W, ch: A.SNORK_H, draw: (p) => A.snorkel(p, { t: q((t * 2) % (Math.PI * 2), 8) }), x: SWIM[0] + 5.2, y: 0.2, z: SWIM[2], w: 0.5, h: 0.6 });
      bub(out, t, SWIM[0] + 5.0, SWIM[2] + 0.1, 0.2, 0.5);
    }
    if (id === 23) { tap(out, cam, 7, WADE, [1, 0], { mode: "stand", wet: true, curl: 0.1, eyes: after(W("caca")) ? "closed" : undefined }, t, 1, false); if (after(W("agua"))) bub(out, t, WADE[0] - 0.6, WADE[2] + 0.1, 0.3, 1.4); }
    if (id === 24) {
      card(out, cam, "jag|sniff", (p, light) => A.jaguar(p, { light, crouch: 0.8, eyes: "lid", phase: t * 0.4 }), [JAG[0] + 0.15 * (t - 80), JAG[1], JAG[2]], A.JAG_W, A.JAG_H, 0.0019, [1, 0], 1.6);
      // the tapir drifts away downstream in the water, far behind the jaguar's nose
      tap(out, cam, 8, [JAG[0] + 6 + 0.3 * (t - 80), -0.42, -5], [1, 0], { mode: "swim", wet: true }, t, 1, false);
    }
    if ([25, 26, 27, 28].includes(id)) {
      (id === 26 ? DUNGS : [DUNGS[0]]).forEach((d, i) => out.fx.push({ key: `dung${id === 27 ? 1 : 0}`, cw: 360, ch: 220, draw: (p) => A.dung(p, id === 27 || id === 28 ? 1 : 0.0), x: PELLETS[0] + d[0], y: BANK + 0.03 + i * 0.001, z: PELLETS[2] + d[2] + 0.1, w: id === 26 ? 0.8 : 0.55, h: id === 26 ? 0.5 : 0.34, flat: true, rot: 0.3 * i }));
      if (id === 26) {
        person(out, cam, 70, SCIENTIST, add(PELLETS, [-0.9, 0, -0.7]), t, { expr: after(W("encontraron")) ? "grin" : "neutral", look: 0.4 });
        person(out, cam, 71, SCIENTIST2, add(PELLETS, [0.9, 0, -0.6]), t, { expr: "neutral", look: -0.4 });
      }
      if (id === -25) for (let i = 0; i < 4; i++) { const u = ((t * 0.9 + i / 4) % 1); out.fx.push({ key: `spark${q(u, 10)}`, cw: 300, ch: 300, draw: (p) => A.puff(p, q(u, 10)), x: PELLETS[0] - 0.2 + (i % 2) * 0.4, y: BANK + 0.2 + u * 0.4, z: PELLETS[2] + 0.2, w: 0.25, h: 0.25, soft: true }); }
    }
    if (id === 28 || id === 29) SPROUTS.forEach((d, i) => {
      const a = (id === 28 ? 2837 : 2837) + 6 + i * 6, g = id === 29 ? 1 : clamp01((f - a) / 24);
      if (g > 0) card(out, cam, `sprout|${q(g, 10)}`, (p) => A.sprout(p, { g: q(g, 10) }), add(PELLETS, d), A.SPROUT_W, A.SPROUT_H, 0.0042 * (0.8 + 0.3 * (i % 3) / 2));
    });
    if (id === 29) tap(out, cam, 9, walkPath(f, 2904, add(PELLETS, [-2.5, 0, 1.0]), 0.6), [1, 0], { mode: "walk", phase: t * 1.3 }, t);
    if ([31, 32, 33, 34].includes(id)) {
      const fade = id === 34 ? 1 - 0.85 * smooth((f - W("rayas", 2)) / 40) : 1;
      if (id === 31) tap(out, cam, 10, NEST, [1, 0], { kind: "baby", ...sniff(1.4), curl: 0.2 }, t, 0.42);
      if (id === 32) { tap(out, cam, 11, add(NEST, [-1.25, 0, -0.5]), [1, 0], { mode: "stand", curl: 0.2 }, t); tap(out, cam, 10, NEST, [1, 0], { kind: "baby", mode: "stand" }, t, 0.42); }
      if (id === 33) tap(out, cam, 10, NEST, [1, 0], { kind: "baby", mode: "lie", eyes: "closed" }, t, 0.42);
      if (id === 34) {
        const p = walkPath(f, 3496, add(NEST, [-2.5, 0, 0.8]), 0.4), grow = 0.42 + 0.25 * smooth((f - W("miniatura") + 10) / 30);
        tap(out, cam, 11, add(p, [-0.2, 0, -0.9]), [1, 0], { mode: "walk", phase: t * 0.9 }, t);
        tap(out, cam, 10, add(p, [0.9, 0, 0]), [1, 0], { kind: "baby", mode: "walk", phase: t * 1.4, stripes: q(fade, 20) }, t, grow);
      }
    }
  }
  if (s.place === "japan") {
    const J = (x: number, y: number, z: number): V3 => add(JP, [x, y, z]);
    // Malayan tapir by the pool (shots 3, 35, 39) and a second one bathing
    if ([3, 35, 39].includes(id)) {
      tap(out, cam, 20, J(6, 0, 1.5), [-1, 0], { kind: "malay", mode: id === 39 ? "stand" : "sniff", phase: t * 0.5, curl: id === 39 && after(W("galleta")) ? 0.5 : 0.1 }, t);
      tap(out, cam, 21, J(1.0, -0.25, -6.0), [1, 0], { kind: "malay", mode: "swim", wet: true, eyes: "closed" }, t, 1, false);
      for (let i = 0; i < 2; i++) person(out, cam, 22 + i, [VISITOR, VISITOR2][i], J(9.4 + i * 0.9, 0, 4.2 + i * 0.3), t, { expr: "smile", look: -0.7, wave: i ? 0.5 : undefined });
    }
    if ([36, 37, 38].includes(id)) {
      const k = id === 36 ? popK(f, W("monstruo") - 3) : 1;
      if (k > 0) card(out, cam, `baku|${q((t * 2) % 6.283, 6)}`, (p, light) => A.baku(p, { light, t: q((t * 2) % 6.283, 6) }), J(-9.5, 0, -8), A.BAKU_W, A.BAKU_H, 0.0034 * k, [1, 0], 2.4 * k);
      if (id === 38) {
        const scared = !after(W("baku", 2));
        person(out, cam, 30, NIGHTKID, J(-8.5, 0, -3.0), t, { expr: scared ? "nervous" : "smile", look: -0.6, wave: after(W("baku", 2)) ? 0.7 : undefined }, 0.85);
      }
    }
    for (let i = 0; i < 6; i++) { const u = ((t * 0.18 + i / 6) % 1); out.fx.push({ key: `steam${q(u, 20)}`, cw: 300, ch: 300, draw: (p) => A.puff(p, q(u, 20)), x: JP[0] - 2 + (i % 3) * 2, y: 0.5 + u * 2.2, z: -6 + (i < 3 ? -1 : 1), w: 1.6 + u, h: 1.6 + u, soft: true }); }
  }
  return out;
};
