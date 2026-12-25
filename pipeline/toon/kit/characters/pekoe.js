// PEKOE, the example character. "He can keep everyone warm, but every time he gets excited, he boils over."
// Read this file top to bottom before you make your own: bones, shapes, colours, face, and the one thing only he can do.
import * as THREE from 'three';
import { smin, smax, sphere, ellipsoid, stick, block, mesh } from '../engine/sculpt.js';
import { toon, ink } from '../engine/look.js';
import { makeRig } from '../engine/rig.js';
import { printFace } from '../engine/facemap.js';
import { hash, smooth } from '../engine/num.js';

// 1. Bones. Big head, short legs. Left side only; the right is mirrored.
const AY = 0.630;
export const JOINTS = {
  hips: [0, 0.37, 0], chest: [0, 0.50, 0], neck: [0, 0.665, 0], head: [0, 0.70, 0], top: [0, 1.15, 0],
  shoulder: [0.115, AY, 0], elbow: [0.245, AY, 0], wrist: [0.375, AY, 0], fingers: [[[0.440, AY, 0.027], [0.500, AY, 0.031]], [[0.444, AY, 0], [0.508, AY, 0]], [[0.440, AY, -0.027], [0.496, AY, -0.031]]], thumb: [[0.400, AY, 0.034], [0.436, AY, 0.072]],
  hip: [0.068, 0.34, 0], knee: [0.072, 0.20, 0.004], ankle: [0.074, 0.075, 0], toe: [0.076, 0.03, 0.10],
};
// 2. Shapes.
const C = [0, 0.945, 0]; // middle of the kettle
const kettle = (x, y, z) => smax(ellipsoid(x, y, z, C, [0.275, 0.235, 0.255]), 0.755 - y, 0.07);
const band = (x, y, z) => smax(smax(kettle(x, y, z) - 0.005, y - 0.785, 0.006), 0.745 - y, 0.004);
const spout = (x, y, z) => smax(smin(stick(x, y, z, [0.20, 0.90, 0], [0.335, 0.975, 0], 0.072, 0.048), stick(x, y, z, [0.335, 0.975, 0], [0.385, 1.085, 0], 0.048, 0.036), 0.05), y - 1.095 + (x - 0.38) * 0.35, 0.006);
const spoutRim = (x, y, z) => { const d = y - 1.088 + (x - 0.38) * 0.35; return Math.hypot(Math.hypot(x - 0.386, z) - 0.036, d) - 0.011; };
const handle = (x, y, z) => { const r = Math.hypot(x, (y - 1.10) * 0.86); return y < 1.10 ? Math.hypot(Math.abs(x) - 0.235, Math.max(0, 1.02 - y), z) - 0.016 : Math.hypot(r - 0.235, z) - 0.016; };
const grip = (x, y, z) => smax(Math.hypot(Math.hypot(x, (y - 1.10) * 0.86) - 0.235, z) - 0.029, Math.abs(x) - 0.105, 0.02);
const lid = (x, y, z) => smin(smax(ellipsoid(x, y, z, [0, 1.145, 0], [0.168, 0.062, 0.160]), 1.140 - y, 0.012), Math.hypot(Math.hypot(x, z) - 0.158, (y - 1.146)) - 0.013, 0.012);
const knob = (x, y, z) => smin(sphere(x, y, z, [0, 1.240, 0], 0.031), stick(x, y, z, [0, 1.19, 0], [0, 1.23, 0], 0.017), 0.014);
const sweater = (X, y, z) => {
  const x = Math.abs(X), knit = 0.0014 * Math.sin(x * 130); let d = ellipsoid(x, y, z, [0, 0.51, 0], [0.150, 0.185, 0.128]);
  d = smin(d, stick(x, y, z, [0.09, AY - 0.005, 0], [0.355, AY, 0], 0.058, 0.050) + knit * (x > 0.15 ? 1 : 0), 0.03);
  return smax(smax(d, x - 0.362, 0.012), 0.36 - y, 0.01);
};
const cuff = (x, y, z) => smax(Math.hypot(y - AY, z) - 0.055, Math.abs(x - 0.352) - 0.018, 0.012);
const collar = (x, y, z) => Math.hypot(Math.hypot(x, z * 1.08) - 0.098, (y - 0.715) * 0.8) - 0.040;
const trousers = (X, y, z) => {
  const x = Math.abs(X); let d = ellipsoid(x, y, z, [0, 0.40, 0], [0.163, 0.135, 0.142]);
  d = smin(d, stick(x, y, z, [0.070, 0.33, 0], [0.074, 0.12, 0], 0.076, 0.070), 0.035);
  return smax(smax(d, 0.105 - y, 0.012), y - 0.465, 0.01);
};
const bib = (x, y, z) => smax(smax(Math.abs(sweater(x, y, z)) - 0.010, block(x, y, z, [0, 0.505, 0.1], [0.078, 0.066, 0.14], 0.02), 0.006), -z, 0.01);
const strap = (x, y, z) => smax(Math.abs(sweater(x, y, z)) - 0.009, Math.abs(x - 0.072 + (y - 0.56) * -0.12) - 0.016, 0.006);
const straps = (x, y, z) => smax(strap(Math.abs(x), y, z), 0.45 - y, 0.004);
const turnup = (x, y, z) => smax(Math.abs(Math.hypot(x - 0.074, z) - 0.070) - 0.011, Math.abs(y - 0.122) - 0.017, 0.008);
const boot = (x, y, z) => smax(smin(stick(x, y, z, [0.074, 0.13, 0], [0.075, 0.07, 0], 0.052), stick(x, y, z, [0.075, 0.058, 0], [0.078, 0.050, 0.075], 0.054, 0.056), 0.03), 0.02 - y, 0.008);
const sole = (x, y, z) => smax(stick(x, 0, z, [0.075, 0, -0.006], [0.078, 0, 0.078], 0.059, 0.062), Math.abs(y - 0.014) - 0.014, 0.008);
const hand = (x, y, z) => {
  let d = smin(stick(x, y, z, [0.352, AY, 0], [0.385, AY, 0], 0.028, 0.030), block(x, y, z, [0.415, AY, 0], [0.036, 0.022, 0.042], 0.021), 0.02);
  let f = 1; for (const [a, b] of JOINTS.fingers) f = Math.min(f, stick(x, y, z, a, b, 0.0165, 0.0155));
  return smin(smin(d, f, 0.010), stick(x, y, z, ...JOINTS.thumb, 0.018, 0.0155), 0.014);
};
let G; const shapes = () => G ??= { // sculpted once, shared by every Pekoe in the scene
  kettle: mesh(kettle, [-0.30, 0.70, -0.28], [0.30, 1.21, 0.28], 0.010), band: mesh(band, [-0.24, 0.72, -0.23], [0.24, 0.82, 0.23], 0.006), spout: mesh(spout, [0.10, 0.80, -0.10], [0.45, 1.12, 0.10], 0.0065), rim: mesh(spoutRim, [0.32, 1.05, -0.06], [0.45, 1.13, 0.06], 0.004),
  handle: mesh(handle, [-0.27, 0.98, -0.03], [0.27, 1.41, 0.03], 0.0055), grip: mesh(grip, [-0.13, 1.27, -0.045], [0.13, 1.43, 0.045], 0.0055), lid: mesh(lid, [-0.19, 1.11, -0.19], [0.19, 1.23, 0.19], 0.006), knob: mesh(knob, [-0.045, 1.155, -0.045], [0.045, 1.29, 0.045], 0.005),
  sweater: mesh(sweater, [-0.39, 0.33, -0.15], [0.39, 0.72, 0.15], 0.007), cuff: mesh(cuff, [0.32, 0.56, -0.07], [0.385, 0.70, 0.07], 0.005), collar: mesh(collar, [-0.16, 0.64, -0.15], [0.16, 0.79, 0.15], 0.006), trousers: mesh(trousers, [-0.18, 0.08, -0.16], [0.18, 0.49, 0.16], 0.007),
  bib: mesh(bib, [-0.10, 0.42, -0.02], [0.10, 0.59, 0.16], 0.0045), straps: mesh(straps, [-0.12, 0.43, -0.15], [0.12, 0.72, 0.15], 0.0045), turnup: mesh(turnup, [-0.02, 0.09, -0.095], [0.17, 0.155, 0.095], 0.005), boot: mesh(boot, [0.005, 0, -0.07], [0.15, 0.20, 0.15], 0.006), sole: mesh(sole, [0, -0.02, -0.08], [0.155, 0.045, 0.16], 0.006), hand: mesh(hand, [0.31, 0.58, -0.06], [0.54, 0.68, 0.10], 0.0042),
};

export function makePekoe() {
  const g = shapes(), rig = makeRig(JOINTS);
  // 3. Colours: lit colour, then what the shade is tinted with.
  const enamel = toon(0x35b8ad, 0x8f8fd0), glove = toon(0x35b8ad, 0x8f8fd0), cream = toon(0xfff3dc, 0xc8a8cc), wood = toon(0xd9843b, 0xb06a86), coral = toon(0xff7a5c, 0xc07098), wool = toon(0xffcb57, 0xd08a80), cloth = toon(0x6b4a8c, 0x9088c8), leather = toon(0x8a5238, 0xa07898), brass = toon(0xffd873, 0xc88878);
  const head = rig.attach(g.kettle, enamel, 'Head');
  rig.attach(g.band, cream, 'Head', 1.8); rig.attach(g.spout, enamel, 'Head'); rig.attach(g.rim, cream, 'Head', 1.8); rig.attach(g.handle, brass, 'Head', 2.2); rig.attach(g.grip, wood, 'Head', 2.4);
  const top = new THREE.Group(); rig.bones.Head.add(top); rig.attach(g.lid, cream, 'Head', 2.6, top); rig.attach(g.knob, coral, 'Head', 2.4, top); // the lid moves on its own
  const arms = ['Hips', 'Chest', 'ArmL', 'ForeL', 'ArmR', 'ForeR'];
  rig.skin(g.sweater, wool, arms); rig.skinPair(g.cuff, wool, ['Fore'], 2); rig.attach(g.collar, wool, 'Chest', 2.6);
  rig.skin(g.trousers, cloth, ['Hips', 'LegL', 'ShinL', 'LegR', 'ShinR']); rig.skin(g.bib, cloth, ['Hips', 'Chest'], 2); rig.skin(g.straps, cloth, ['Hips', 'Chest'], 2); rig.skinPair(g.turnup, cream, ['Shin'], 1.8);
  rig.skinPair(g.boot, leather, ['Foot'], 2.6); rig.skinPair(g.sole, cream, ['Foot'], 2); rig.skinPair(g.hand, glove, ['Fore', 'Hand', 'F0a', 'F0b', 'F1a', 'F1b', 'F2a', 'F2b', 'Thumb'], 2.4);
  for (const k of [-1, 1]) { let z = 0.2; while (z > 0 && bib(0.056 * k, 0.548, z) > 0) z -= 0.001; const b = new THREE.SphereGeometry(0.011, 20, 14); b.translate(0.056 * k, 0.548, z); rig.attach(b, brass, 'Chest', 1.6); }
  // 4. Face.
  const face = printFace(head, { center: [0, 0.945 - 0.70], size: 0.47, style: { iris: '#8a4b2c', blush: '#ff9d8c', eyeY: -19, mouthY: 25 } });
  // 5. His own thing: heat, 0..1. The lid rattles, steam comes out, the enamel goes red.
  const steamMat = toon(0xffffff, 0xc8c4ec), puffs = Array.from({ length: 16 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), steamMat), line = ink(m, 2); line.material.depthWrite = false; line.renderOrder = 5; m.renderOrder = 6; rig.bones.Head.add(m); return m; });
  const cold = enamel.color.clone(), pale = new THREE.Color(0xffc9a8), hot = new THREE.Color(0xf0553f); // teal straight to red would pass through grey, so it goes through pale peach
  return {
    name: 'pekoe', rig, face,
    update(u, { heat = 0 }) {
      const h = Math.max(0, heat), hop = Math.max(0, h - 0.35) / 0.65; enamel.color.copy(cold).lerp(pale, smooth(0.4, 0.62, h)).lerp(hot, smooth(0.55, 0.9, h));
      top.position.y = hop * 0.05 * Math.abs(Math.sin(u * 19)); top.rotation.z = hop * 0.13 * Math.sin(u * 23);
      if (h > 0.5) { rig.bones.Head.rotation.z += (h - 0.5) * 0.05 * Math.sin(u * 53); rig.bones.Head.rotation.x += (h - 0.5) * 0.04 * Math.sin(u * 47); }
      puffs.forEach((m, i) => { // each puff loops on its own clock; from the lid only when he really boils
        const life = 1.1, t = u / life + i / puffs.length, age = t - Math.floor(t), n = Math.floor(t) * 16 + i, fromLid = i % 2 === 1, power = fromLid ? hop : Math.min(1, h * 1.6);
        const r = power * 0.088 * Math.sin(Math.PI * Math.min(1, age * 1.05)) * (0.7 + 0.6 * hash(n)); m.visible = r > 0.004; m.scale.setScalar(Math.max(r, 1e-4));
        const a = hash(n + 9) * 6.283; if (fromLid) m.position.set(Math.cos(a) * (0.16 + age * 0.22), 0.46 + age * 0.26 * (0.5 + h), Math.sin(a) * (0.12 + age * 0.12)); else m.position.set(0.39 + age * 0.16 * (0.4 + h) + (hash(n) - 0.5) * 0.05, 0.42 + age * 0.40 * (0.5 + h), (hash(n + 3) - 0.5) * 0.08);
      });
    },
  };
}
