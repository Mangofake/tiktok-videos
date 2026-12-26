// Animalario cast as lit flat cards in the 3D world (same machinery as the bridge short's cast.ts): one canvas per
// distinct drawing (pool), yaw-only billboards shaded by cardShade(), painted crescent toward the far side of the sun,
// soft multiply contact blobs under everything that stands; cards, effects and blobs live on the NOINK layer.
import * as THREE from "three";
import { Pen, bodyFront, fxContact, townsfolk, INK, Outfit, Expr } from "./toon";
import * as A from "./animals";
import { FPS, SHOTS, V3, W, HERO, LINEUP, PELLETS, SWIM, JAG, BIRDS, FISHY, DIVE, entryPath, BANK, JP, TOWN, ROME, add, clamp01, smooth, subjectY } from "./story";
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

const CAPY_M = 0.00185;
const capy = (out: Stage, cam: CamInfo, i: number, pos: V3, dir: [number, number], o: A.CapyOpts, t: number, scale = 1, blob = true) => {
  const mirror = mirrorOf(cam, dir[0], dir[1]), light = light2D(cam, mirror);
  const oo = { ...o, light, eyes: o.eyes ?? (blinkAt(t, i) ? "closed" : "lid") } as A.CapyOpts;
  out.places.push({ key: `capy|${fk(oo)}`, draw: (p) => A.capybara(p, oo), x: pos[0], y: pos[1], z: pos[2], dw: A.CAPY_W, dh: A.CAPY_H, m: CAPY_M * scale, mirror });
  if (blob && pos[1] >= BANK - 0.05) contact(out, pos, 1.3 * scale, 0.5 * scale);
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

// outfits (our own cast)
const RANGER: Outfit = { jacket: "#8a7a4a", pants: "#5a5040", boots: "#4a3426", hat: "cap", cap: "#5e6b3a", buttons: "#e8c45a" };
const KEEPER: Outfit = { jacket: "#3f7a4a", pants: "#3b3f52", boots: INK, hat: "cap", cap: "#e2a33c", buttons: "#f1efe6" };
const PRIEST: Outfit = { jacket: "#2b2731", pants: "#2b2731", boots: INK, hat: "hair", hair: "#4a3426", buttons: "#2b2731" };
const PRIEST2: Outfit = { ...PRIEST, hair: "#9a9a9a", build: "stout", moustache: "#9a9a9a" };
const POPE: Outfit = { jacket: "#f4f1ea", pants: "#f4f1ea", boots: "#b8322c", hat: "cap", cap: "#f4f1ea", buttons: "#e8c45a", sash: "#e8c45a", build: "stout" };

// the herd on the north bank (wide shots): deterministic spots clear of the story spots
const HERD: { p: V3; mode: A.CapyMode; dir: [number, number]; s: number }[] = [];
for (let i = 0; i < 80; i++) {
  const x = -26 + hh(i, 1) * 52, z = -12.8 - hh(i, 2) * 17;
  const near = [HERO, LINEUP, PELLETS, BIRDS, JAG].some((s) => Math.hypot(s[0] - x, s[2] - z) < 4.5) || Math.hypot(-14 - x, -13 - z) < 4;
  if (near) continue;
  const m = hh(i, 4), mode: A.CapyMode = m < 0.45 ? "graze" : m < 0.75 ? "stand" : "lie";
  HERD.push({ p: [x, BANK, z], mode, dir: hh(i, 5) < 0.5 ? [1, 0] : [-1, 0], s: hh(i, 6) < 0.25 ? 0.6 : 0.95 + 0.1 * hh(i, 7) });
}
// extra capybaras that only join the dry-season gathering (shot 8, "se juntan hasta cien")
const HERD2: typeof HERD = [];
for (let i = 0; i < 200 && HERD2.length < 100; i++) {
  const x = -16 + hh(i, 11) * 34, z = -13.5 - hh(i, 12) * 15;
  if (Math.hypot(HERO[0] - x, HERO[2] - z) < 3 || [...HERD, ...HERD2].some((h) => Math.hypot(h.p[0] - x, h.p[2] - z) < 1.15)) continue;
  const m = hh(i, 14), mode: A.CapyMode = m < 0.5 ? "graze" : m < 0.8 ? "stand" : "lie";
  HERD2.push({ p: [x, BANK, z], mode, dir: hh(i, 15) < 0.5 ? [1, 0] : [-1, 0], s: hh(i, 16) < 0.25 ? 0.6 : 0.95 + 0.1 * hh(i, 17) });
}
const GATHER = [...HERD, ...HERD2].map((h, i) => ({ h, i, o: Math.hypot(h.p[0] - 1, h.p[2] + 19) + 6 * hh(i, 21) })).sort((a, b) => a.o - b.o);
const gathering = (out: Stage, cam: CamInfo, t: number, f: number) => {
  const f0 = W("juntan") - 2, f1 = W("cien") + 4, base = 16, n = GATHER.length;
  GATHER.forEach(({ h, i }, k) => {
    const a = k < base ? -99 : f0 + ((k - base) / (n - base)) * (f1 - f0);
    const u = Math.min(1, Math.max(0, (f - a) / 6));
    if (u <= 0) return;
    const pop = u < 1 ? Math.sin(u * Math.PI * 0.5) * (1 + 0.25 * Math.sin(u * Math.PI)) : 1;
    capy(out, cam, 100 + i, h.p, h.dir, { mode: h.mode }, t, h.s * pop);
  });
};
const herd = (out: Stage, cam: CamInfo, t: number, n = HERD.length) => HERD.slice(0, n).forEach((h, i) => capy(out, cam, 100 + i, h.p, h.dir, { mode: h.mode }, t, h.s));
const swimmers: V3[] = [[-6, 0, -5.5], [3, 0, -6.5], [12, 0, -4.8], [-20, 0, -6]];

/** everything on stage for shot id at time t (seconds since frame 0) */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] }, f = Math.round(t * FPS), s = SHOTS[id - 1];
  const after = (w: number) => f >= w - 2; // reactions land 0-3 f before the word
  if (s.place === "river") {
    const wide = [3, 8, 17, 22, 33, 35].includes(id);
    if (id === 8) gathering(out, cam, t, f);
    else if (wide || [1, 4, 9, 15].includes(id)) herd(out, cam, t, wide ? HERD.length : 18);
    if (wide) swimmers.forEach((p, i) => capy(out, cam, 200 + i, [p[0] + 0.3 * t % 6, -0.36, p[2]], [1, 0], { mode: "swim", wet: true }, t, 0.95, false));
    if ([1, 3, 4, 8, 9, 15, 17, 18, 19, 22, 33, 35].includes(id)) {
      const mode: A.CapyMode = id === 17 ? "graze" : id === 18 ? "chew" : id === 19 ? "teeth" : id === 4 && after(W("grande")) ? "stand" : "stand";
      const mouth = id === 18 ? 0.5 + 0.5 * Math.sin(t * 12) : 0;
      capy(out, cam, 1, HERO, [1, 0], { mode, mouth, eyes: id === 15 && after(W("escuchar")) ? "wide" : undefined }, t);
    }
    if ([5, 6, 7, 33].includes(id)) {
      capy(out, cam, 2, LINEUP, [1, 0], { mode: "stand" }, t);
      if (id === 5 || id === 33) person(out, cam, 3, RANGER, add(LINEUP, [1.9, 0, 0.25]), t, { expr: id === 33 ? "smile" : "neutral", look: -0.6 });
      if (id === 6) {
        card(out, cam, "dog", (p, light) => A.dog(p, { light }), add(LINEUP, [2.0, 0, 0.15]), A.DOG_W, A.DOG_H, 0.0016, [-1, 0], 0.9);
        if (after(W("cuyo"))) card(out, cam, "cuy", (p, light) => A.cuy(p, { light }), add(LINEUP, [0.35, 0, 0.75]), A.CUY_W, A.CUY_H, 0.0015, [1, 0], 0.35);
      }
      if (id === 7) card(out, cam, "beaver", (p, light) => A.beaver(p, { light }), add(LINEUP, [-1.7, 0, 0.25]), A.BEAVER_W, A.BEAVER_H, 0.0017, [1, 0], 0.7);
    }
    if (id === 10) { const p0 = entryPath(f), u = clamp01((f - 1043) / 80); capy(out, cam, 4, p0, [0.1, 1], { mode: p0[1] < 0 ? "swim" : "walk", phase: t * 1.6, wet: u > 0.7 }, t); }
    if (id === 11) {
      out.fx.push({ key: "foot", cw: 520, ch: 520, draw: (p) => A.webbedFoot(p), x: -12, y: BANK + 0.03, z: -12.6, w: 0.42, h: 0.42, flat: true, rot: 0.3 });
      if (after(W("pato"))) card(out, cam, "duck", (p, light) => A.duck(p, { light }), [-10.9, BANK, -12.7], A.DUCK_W, A.DUCK_H, 0.0016, [-1, 0], 0.4);
    }
    if (id === 12) capy(out, cam, 5, [SWIM[0] + 0.1 * (t - 40.8), -0.46, SWIM[2]], [1, 0], { mode: "swim", wet: true }, t, 1, false);
    if (id === 13) {
      card(out, cam, `jag|${f >= W("sumerge") ? "w" : "l"}`, (p, light) => A.jaguar(p, { light, crouch: 0.5, eyes: f >= DIVE + 10 ? "wide" : "lid", phase: t * 0.6 }), [JAG[0] + 0.25 * (t - 46.8), JAG[1], JAG[2]], A.JAG_W, A.JAG_H, 0.0019, [1, 0], 1.6);
      const y = subjectY.sinkY(f);
      if (y > -1.6) capy(out, cam, 5, [SWIM[0], y, SWIM[2]], [1, 0], { mode: "swim", wet: true, eyes: f > DIVE - 8 ? "wide" : undefined }, t, 1, false);
      if (f >= DIVE + 4) out.fx.push({ key: `bub${q((t * 0.8) % 1, 30)}`, cw: 200, ch: 300, draw: (p) => A.bubbles(p, q((t * 0.8) % 1, 30)), x: SWIM[0] + 0.3, y: 0.05, z: SWIM[2], w: 0.35, h: 0.5, soft: true });
    }
    if (id === 14) {
      capy(out, cam, 5, [SWIM[0] + 0.3, -0.56, SWIM[2]], [1, 0], { mode: "nose", wet: true, eyes: "closed" }, t, 1, false);
      out.fx.push({ key: `bub${q((t * 0.5) % 1, 30)}`, cw: 200, ch: 300, draw: (p) => A.bubbles(p, q((t * 0.5) % 1, 30)), x: SWIM[0] + 1.0, y: 0.05, z: SWIM[2], w: 0.2, h: 0.3, soft: true });
    }
    if (id === 16) {
      out.fx.push({ key: "pellets", cw: 320, ch: 160, draw: (p) => A.pellets(p), x: PELLETS[0], y: BANK + 0.03, z: PELLETS[2] + 0.1, w: 0.36, h: 0.18, flat: true });
      capy(out, cam, 6, add(PELLETS, [0.62, 0, 0]), [-1, 0], { mode: "graze", mouth: f > W("caca") ? 0.4 + 0.4 * Math.sin(t * 10) : 0 }, t);
    }
    if (id === 20 || id === 21) {
      capy(out, cam, 7, BIRDS, [1, 0], { mode: "lie", eyes: id === 21 && after(W("acuesta")) ? "closed" : undefined }, t);
      // two birds land on the back on "suben", then peck the ticks
      const land = W("suben"), spots: V3[] = [[-0.3, 0.47, 0.02], [0.15, 0.5, 0.03], [-0.05, 0.49, 0.04]];
      spots.forEach((d, i) => {
        const t0 = i < 2 ? 0 : (land - 6) / FPS, u = clamp01((t - t0) / 0.6), fly = i < 2 ? 0 : id === 20 ? -1 : u < 1 ? 1 - u : 0;
        if (fly < 0) return;
        const from: V3 = [d[0] - 1.4, d[1] + 1.2, d[2]], pos: V3 =
          [BIRDS[0] + d[0] + (from[0] - d[0]) * (1 - smooth(u)), BIRDS[1] + d[1] + (from[1] - d[1]) * (1 - smooth(u)), BIRDS[2] + d[2]];
        const peck = id === 21 && u >= 1 ? Math.max(0, Math.sin(t * 7 + i * 2)) : 0;
        void fly;
        card(out, cam, `bird|${q(peck, 4)}|${fly ? 1 : 0}`, (p, light) => A.bird(p, { light, peck, fly: fly ? 1 : 0 }), pos, A.BIRD_W, A.BIRD_H, 0.001, [i ? -1 : 1, 0]);
      });
    }
    if (id === 28 || id === 34) {
      capy(out, cam, 8, [FISHY[0] + 0.15 * (t - s.a / FPS), -0.42, FISHY[2]], [1, 0], { mode: "swim", wet: true }, t, 1, false);
      for (let i = 0; i < 4; i++) {
        const per = 1.3 + 0.3 * i, u = ((t + i * 0.47) % per) / per, x = FISHY[0] - 0.8 + i * 0.7 + u * 0.9, y = -0.15 + 0.6 * Math.sin(u * Math.PI), z = FISHY[2] + (i % 2 ? 0.7 : -0.8);
        if (u < 0.8) card(out, cam, `fish|${i % 2}`, (p, light) => A.fish(p, { light, col: i % 2 ? "#7fb0c8" : "#c9a24a" }), [x, y, z], A.FISH_W, A.FISH_H, 0.0011, [1, 0]);
      }
    }
  }
  if (s.place === "japan") {
    const J = (x: number, y: number, z: number): V3 => add(JP, [x, y, z]);
    const pool: V3[] = [[-1.6, 0, -6.4], [0.6, 0, -5.4], [2.0, 0, -7.2], [-0.4, 0, -8.0], [1.4, 0, -4.6]];
    if (id !== 24 && id !== 25) pool.forEach((p, i) => capy(out, cam, 300 + i, J(p[0], -0.12, p[2]), [i % 2 ? -1 : 1, 0], { mode: "swim", wet: true, eyes: i === 1 && blinkAt(t, 9) ? "closed" : i % 2 ? "closed" : undefined }, t, i === 4 ? 0.6 : 1, false));
    for (let i = 0; i < 6; i++) { const u = ((t * 0.18 + i / 6) % 1); out.fx.push({ key: `steam${q(u, 20)}`, cw: 300, ch: 300, draw: (p) => A.puff(p, q(u, 20)), x: JP[0] - 2 + (i % 3) * 2, y: 0.5 + u * 2.2, z: -6 + (i < 3 ? -1 : 1), w: 1.6 + u, h: 1.6 + u, soft: true }); }
    if (id === 24 || id === 25) {
      const walk = id === 24 ? Math.min(1, (t - 97.6) / 3) : 1;
      person(out, cam, 10, KEEPER, J(5 + 2.5 * walk, 0, 3.2), t, { expr: id === 25 && after(W("capibaras", 2)) ? "grin" : "neutral", mode: id === 24 ? "stroll" : "stand", phase: t * 1.1, wave: id === 25 ? 0.6 : undefined, look: -0.5 });
      if (id === 25) {
        for (let i = 0; i < 3; i++) { const u = ((t * 1.4 + i / 3) % 1); out.fx.push({ key: `spray${q(u, 20)}`, cw: 300, ch: 300, draw: (p) => A.puff(p, q(u, 20)), x: JP[0] + 7.3 - u * 0.9, y: 0.9 - u * 0.8, z: 2.8 - u * 0.4, w: 0.4 + u * 0.4, h: 0.4 + u * 0.4, soft: true }); }
        const t1 = W("capibaras", 2) / FPS;
        [[7.7, 2.0], [8.7, 2.6]].forEach(([x, z], i) => {
          const u = clamp01((t - t1 - i * 0.3) / 1.2), sx = x - 1.6 + 1.6 * smooth(u);
          capy(out, cam, 320 + i, J(sx, 0, z), [1, 0], { mode: u >= 1 ? "lie" : "walk", phase: t * 1.6, eyes: u >= 1 ? "closed" : undefined }, t, 0.9);
        });
      } else [[3.0, 1.0], [2.0, 2.4]].forEach(([x, z], i) => capy(out, cam, 330 + i, J(x, 0, z), [1, 0], { mode: "graze" }, t, 0.95));
    }
  }
  if (s.place === "town") {
    const T = (x: number, y: number, z: number): V3 => add(TOWN, [x, y, z]);
    if (id === 2 || id === 32) {
      [[4.9, -5.2], [6.0, -5.35], [7.1, -5.2]].forEach(([x, z], i) => person(out, cam, 20 + i, townsfolk(i * 2 + 1), T(x, 0, z), t, { mode: "sit", expr: i === 2 ? "smile" : "neutral", look: 0.3 * (i - 1) }));
      out.fx.push({ key: "plate", cw: 520, ch: 300, draw: (p) => A.plate(p), x: TOWN[0] + 6, y: 0.93, z: -4, w: 0.55, h: 0.32, flat: true, rot: 0.2 });
    }
    if (id === 29) {
      person(out, cam, 30, PRIEST, T(-5.0, 0, -10), t, { expr: "stern", look: 0.6 });
      person(out, cam, 31, PRIEST2, T(-3.0, 0, -10.3), t, { expr: after(W("vaticano")) ? "smile" : "neutral", look: -0.5, wave: after(W("escribieron")) ? 0.4 : undefined });
      out.fx.push({ key: "letter", cw: 420, ch: 520, draw: (p) => A.letter(p), x: TOWN[0] - 4, y: 0.92, z: -10, w: 0.4, h: 0.5, flat: true, rot: 0.2 });
    }
  }
  if (s.place === "rome") {
    const R = (x: number, y: number, z: number): V3 => add(ROME, [x, y, z]);
    const yes = f >= W("si", 3) - 2;
    person(out, cam, 40, POPE, R(0, 0, -8), t, { expr: yes ? "relief_open" : id === 30 ? "neutral" : "smile", look: 0.2, headTilt: yes ? 0.08 * Math.sin(t * 10) : 0 });
    out.fx.push({ key: "letter", cw: 420, ch: 520, draw: (p) => A.letter(p), x: ROME[0] + 0.32, y: 1.05, z: -7.7, w: 0.26, h: 0.32 });
    if (id === 30) for (let i = 0; i < 4; i++) person(out, cam, 41 + i, PRIEST, R(-6 + i * 4, 0, -16 - (i % 2) * 2), t, { mode: "stroll", phase: t * 0.9 + i * 0.3, expr: "neutral" });
  }
  return out;
};
