// ep20 · Historia real: Inky, el pulpo que se escapó del acuario (toon3d).
// Two sets: the sea floor at the origin and a public aquarium at x = 20. The octopus jumps between them on cuts.
// Times are absolute seconds from episodes/ep20/timeline.json (caption chunk starts).
import { makeSea } from '../sets/sea.js';
import { makeAquarium } from '../sets/aquarium.js';
import { makeOctopus } from '../animals/octopus.js';

const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const win = (u, a, b, f = 0.25) => sm(a - f, a + f, u) * (1 - sm(b - f, b + f, u));
const AX = 20;

// Inky keyframes: [t, [x,y,z], swim, crawl, squeeze, jump?]  (jump = cut: hold the previous key, then snap)
const K = [
  [0, [19.6, 0, -0.3], 0, 0.4, 0], [2.7, [19.85, 0, -0.25], 0, 0.4, 0],
  [2.75, [21.4, 0, 0.25], 0, 1, 0, 1], [6.5, [22.0, 0, 0.75], 0, 1, 0],
  [6.55, [0.5, 0.3, 0.4], 1, 0, 0, 1], [11.9, [-0.5, 0.4, 0.1], 1, 0, 0],
  [11.95, [0, 0, 0.25], 0, 0.3, 0, 1], [18.4, [0.3, 0, 0.4], 0, 0.3, 0],
  [18.45, [0, 0, 0], 0, 0, 0, 1], [27.1, [0, 0, 0], 0, 0, 0],
  [27.15, [19.6, 0, -0.3], 0, 0, 0, 1], [36.3, [19.6, 0, -0.3], 0, 0, 0],
  [44, [20.1, 0, -0.2], 0, 1, 0], [49.6, [20.1, 0, -0.2], 0, 0, 0],
  [53.5, [19.9, 0, 0.15], 0, 1, 0], [56.8, [19.9, 0, 0.15], 0, 0, 0],
  [58.6, [19.9, 0.6, -0.2], 1, 0, 0], [61.0, [19.7, 0, -0.3], 0, 0, 0],
  [73.7, [19.7, 0, -0.3], 0, 0, 0], [76.9, [20.5, 0.8, -0.3], 1, 0, 0],
  [78.0, [20.85, 1.3, -0.3], 1, 0, 0], [78.9, [21.3, 1.15, -0.05], 1, 0, 0], [80.3, [21.35, 0, 0.15], 0.3, 0.5, 0],
  [84.6, [22.0, 0, 0.75], 0, 1, 0], [87.0, [22.15, 0, 0.88], 0, 0.6, 0], [98.4, [22.15, 0, 0.88], 0, 0, 0],
  [99.6, [22.3, -0.05, 1.0], 0, 0, 0.6], [101.8, [22.3, -0.6, 1.0], 0, 0, 1],
  [101.9, [0.7, 0.4, 0.3], 1, 0, 0, 1], [104.5, [-0.7, 0.5, 0], 1, 0, 0],
  [104.6, [-3, 0.6, -3], 1, 0, 0, 1], [114.7, [-3, 0.6, -3], 1, 0, 0],
  [114.8, [0.9, 0.3, 0.4], 1, 0, 0, 1], [119.4, [-0.8, 0.5, -0.2], 1, 0, 0],
  [119.5, [0, 0, 0.2], 0, 0, 0, 1], [126.1, [0, 0, 0.2], 0, 0, 0],
  [126.2, [22.15, 0, 0.88], 0, 0, 0, 1], [127.2, [22.15, 0, 0.88], 0, 0, 0],
  [128.4, [22.3, -0.05, 1.0], 0, 0, 0.6], [130.6, [22.3, -0.6, 1.0], 0, 0, 1],
  [130.7, [0, 0, 0.35], 0, 0, 0, 1], [135.8, [0, 0, 0.35], 0, 0, 0],
  [135.9, [18.6, 0, 0.35], 0, 1, 0, 1], [138.8, [18.2, 0, 0.0], 0, 1, 0],
  [140.6, [17.9, 1.0, -0.5], 1, 0, 0], [142.2, [17.55, 0.05, -0.6], 0.6, 0, 0], [144.9, [17.6, 0, -0.6], 0, 0.3, 0],
  [145.0, [0.8, 0.4, 0.3], 1, 0, 0, 1], [147.7, [-0.7, 0.6, 0], 1, 0, 0],
  [147.8, [-3, 0.6, -3], 1, 0, 0, 1], [151.9, [-3, 0.6, -3], 1, 0, 0],
  [152.0, [0.7, 0.35, 0.3], 1, 0, 0, 1], [158.5, [-0.6, 0.55, 0.0], 1, 0, 0],
];
function inky(u) {
  let i = K.findLastIndex(k => u >= k[0]); if (i < 0) i = 0;
  const a = K[i], b = K[i + 1];
  if (!b || b[5]) return { p: a[1], swim: a[2], crawl: a[3], sq: a[4] };
  const k = sm(a[0], b[0], u), L = (x, y) => x + (y - x) * k;
  return { p: a[1].map((v, j) => L(v, b[1][j])), swim: L(a[2], b[2]), crawl: L(a[3], b[3]), sq: L(a[4], b[4]) };
}

// camera: shot(at, target, azimuth, distance, height, fov, {to target, daz, dd, night, shake})
const SH = [];
function shot(at, t, az, d, h, fov = 40, o = {}) {
  const f = (tt, a, dd) => [tt[0] + Math.sin(a) * dd, tt[1] + h * (dd / d), tt[2] + Math.cos(a) * dd];
  const t2 = o.to ?? t, az2 = az + (o.daz ?? 0.12), d2 = d * (o.dd ?? 0.9);
  SH.push({ at, from: f(t, az, d), look: t, fov, to: { from: f(t2, az2, d2), look: t2 }, shake: o.shake ?? 0, night: !!o.night });
}
const N = { night: true };
shot(0, [19.7, 0.2, -0.3], 0.2, 1.8, 0.45, 40, N);
shot(1.4, [19.65, 0.15, -0.3], -0.3, 1.0, 0.25, 38, N);
shot(2.75, [21.6, 0.05, 0.4], 0.5, 1.5, 0.8, 40, { ...N, to: [22.0, 0.05, 0.75] });
shot(4.4, [21.8, 0.05, 0.55], 1.0, 1.0, 0.35, 40, { ...N, to: [22.0, 0.05, 0.75] });
shot(6.6, [0, 0.35, 0.25], 0, 2.4, 0.4, 42);
shot(8.9, [21.9, 0, 0.65], 0.3, 1.6, 1.4, 40, N);
shot(10.2, [22.3, 0, 1.0], 0.6, 0.9, 0.9, 40, N);
shot(11.95, [0, 0.2, 0.25], 0, 3.2, 0.9, 42);
shot(14.5, [0.1, 0.2, 0.3], 0.6, 1.4, 0.35, 38);
shot(16.3, [0.2, 0.25, 0.3], -0.7, 2.8, 0.6, 42);
shot(18.45, [0, 0.25, 0], 0.3, 2.0, 0.7, 40);
shot(22.1, [0, 0.2, 0], -0.4, 1.2, 0.35, 38);
shot(25.9, [0, 0.2, 0], 0.2, 2.6, 1.6, 40, { dd: 1.25 });
shot(27.15, [20, 0.55, -0.3], 0.1, 3.4, 0.6, 42);
shot(30.3, [19.6, 0.15, -0.3], -0.35, 1.4, 0.35, 38);
shot(33.3, [19.6, 0.18, -0.3], 0.25, 0.7, 0.12, 38);
shot(36.3, [20, 0.45, -0.3], -0.2, 3.0, 0.5, 42);
shot(39.7, [19.8, 0.15, -0.3], 0.4, 1.2, 0.35, 40, { to: [20.1, 0.15, -0.2] });
shot(42.5, [20.0, 0.1, -0.3], 0.1, 1.0, 1.8, 42);
shot(45.1, [20.5, 0.1, -0.55], -0.3, 0.8, 0.25, 38);
shot(47.8, [20.3, 0.15, -0.4], 0.3, 1.6, 0.45, 40);
shot(49.6, [20.0, 0.15, 0.05], 0, 1.0, 0.15, 38, { to: [19.9, 0.15, 0.15] });
shot(52.0, [19.9, 0.15, 0.15], 0.5, 1.2, 0.3, 38);
shot(54.0, [20, 0.3, -0.2], -0.4, 2.2, 0.8, 40, { dd: 0.75 });
shot(56.8, [19.9, 0.5, -0.2], 0.2, 1.6, 0.5, 40);
shot(61.0, [20, 0.55, -0.3], 0.15, 3.4, 1.0, 42, N);
shot(64.2, [19.7, 0.15, -0.3], -0.3, 1.2, 0.35, 38, N);
shot(66.2, [20.6, 1.1, -0.3], 0.45, 2.4, 1.6, 40, N);
shot(69.7, [20.85, 1.1, -0.3], 0.25, 1.4, 1.3, 40, N);
shot(71.5, [19.7, 0.2, -0.3], 0.1, 0.9, 0.1, 38, N);
shot(73.7, [20.1, 0.5, -0.3], 0.4, 1.8, 0.3, 40, { ...N, to: [20.5, 0.8, -0.3] });
shot(76.9, [20.85, 1.15, -0.25], 0.7, 1.6, 0.3, 40, { ...N, to: [21.3, 1.0, -0.05] });
shot(78.7, [21.3, 0.5, 0.05], 0.9, 2.0, 0.2, 42, N);
shot(80.4, [21.5, 0.08, 0.3], 1.3, 1.2, 0.2, 40, { ...N, to: [21.9, 0.08, 0.65] });
shot(82.7, [21.6, 0.3, 0.4], 0.3, 3.0, 1.2, 42, N);
shot(84.6, [22.15, 0.08, 0.9], 0.2, 1.1, 0.45, 40, N);
shot(87.4, [22.25, 0, 0.95], 0.3, 0.8, 1.4, 42, N);
shot(89.2, [22.15, 0.1, 0.88], -0.6, 0.8, 0.1, 38, { ...N, shake: 0.6 });
shot(92.5, [22.25, 0.03, 0.95], 0.5, 0.9, 0.8, 40, N);
shot(96.7, [22.15, 0.1, 0.9], 0.1, 1.0, 0.3, 38, N);
shot(98.4, [22.3, 0, 1.0], 0.2, 0.9, 1.2, 42, { ...N, dd: 0.8 });
shot(101.9, [0, 0.45, 0.15], 0.2, 2.6, 0.2, 42);
shot(104.6, [20, 0.45, -0.3], -0.1, 2.8, 0.6, 42);
shot(108.1, [21.7, 0, 0.5], 0.3, 2.6, 1.7, 42, { daz: 0.3 });
shot(112.0, [22.3, 0, 1.0], 0.5, 1.2, 1.0, 40);
shot(114.8, [0, 0.4, 0.1], 0, 3.4, 0.5, 42, { dd: 0.75 });
shot(116.9, [-0.4, 0.45, 0], 0.7, 1.6, 0.2, 40);
shot(119.5, [0, 0.25, 0.2], 0, 1.8, 0.4, 40);
shot(121.4, [0, 0.3, 0.2], 0.3, 1.1, 0.25, 38);
shot(124.0, [0, 0.22, 0.25], -0.2, 0.85, 0.05, 38);
shot(126.2, [22.2, 0.03, 0.9], 0.3, 1.0, 0.9, 40);
shot(128.2, [22.3, 0, 1.0], 0.1, 0.75, 1.3, 42);
shot(130.7, [0, 0.3, 0.35], 0, 0.85, 0.1, 38);
shot(133.8, [0, 0.25, 0.35], 0.5, 1.4, 0.3, 40);
shot(135.9, [18.45, 0.15, 0.2], 0.6, 1.5, 0.45, 40, { to: [18.2, 0.15, 0.0] });
shot(138.9, [17.9, 0.6, -0.4], 0.3, 1.8, 0.3, 40, { to: [17.6, 0.5, -0.55] });
shot(141.5, [17.55, 0.3, -0.6], 0.1, 1.3, 0.25, 38);
shot(143.1, [18.8, 0.5, -0.4], 0.1, 3.6, 0.8, 42);
shot(145.0, [0, 0.45, 0.15], -0.3, 2.4, 0.4, 42);
shot(147.8, [20.5, 0.25, -0.5], 0.2, 1.2, 0.4, 40);
shot(150.0, [20, 0.55, -0.3], -0.2, 3.0, 0.9, 42);
shot(152.0, [0, 0.4, 0.2], 0.2, 2.4, 0.4, 42, { dd: 1.25 });
shot(155.0, [0, 0.4, 0.1], -0.3, 3.2, 1.0, 42);

export default {
  voice: 'ep', tail: 0.8,
  build(kit) {
    const { scene, sun, light, THREE } = kit;
    const sea = makeSea(kit);
    const aq = makeAquarium(kit, { at: [AX, 0, 0] });
    const octo = makeOctopus(kit), blot = makeOctopus(kit);
    // crayfish pot (trap) around the origin of the sea
    const net = kit.toon(0x3a3f4f, 0x40406a), trap = new THREE.Group(); scene.add(trap);
    for (const y of [0.02, 0.55]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.02, 8, 48), net); r.rotation.x = Math.PI / 2; r.position.y = y; trap.add(r); kit.ink(r, 1.4); }
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, b = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.55, 6), net); b.position.set(0.6 * Math.sin(a), 0.285, 0.6 * Math.cos(a)); trap.add(b); kit.ink(b, 1.2); }
    const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 4, 6), kit.toon(0xd8c08a, 0x9a8aa0)); rope.position.set(0.3, 2.5, -0.2); rope.rotation.z = 0.15; trap.add(rope); kit.ink(rope, 1.2);
    const seaFog = scene.fog.color.clone(), seaLit = light.lit.value.clone(), seaShade = light.shade.value.clone(), seaRim = light.rim.value.clone(), sun0 = sun.position.clone();
    const set = (fog, lit, shade, rim, near, far) => { scene.fog.color.set(fog); light.lit.value.set(...lit); light.shade.value.set(...shade); light.rim.value.set(...rim); scene.fog.near = near; scene.fog.far = far; };
    return {
      cast: {},
      update(u) {
        const s = SH[Math.max(0, SH.findLastIndex(x => u >= x.at))], inAq = s.look[0] > 10;
        if (!inAq) { scene.fog.color.copy(seaFog); light.lit.value.copy(seaLit); light.shade.value.copy(seaShade); light.rim.value.copy(seaRim); scene.fog.near = 3.2; scene.fog.far = 11; sun.position.copy(sun0); sun.target.position.set(0, 0, 0); }
        else {
          if (s.night) set(0x10203c, [0.62, 0.7, 0.95], [0.48, 0.55, 0.9], [0.12, 0.2, 0.38], 4.5, 14);
          else set(0x9cb6d2, [1.02, 1.0, 1.0], [0.88, 0.9, 1.05], [0.05, 0.06, 0.1], 6, 16);
          sun.position.set(sun0.x + AX, sun0.y, sun0.z); sun.target.position.set(AX, 0, 0);
        }
        sun.target.updateMatrixWorld();
        sea(u);
        aq.update(u, { lid: sm(66.4, 68.4, u) * (1 - sm(119.4, 119.5, u)), trail: (u >= 8.8 && u < 11.95) ? 1 : sm(108.6, 112.8, u) * (u < 119.5 ? 1 : 0), flee: win(u, 141.4, 145, 0.5) });
        trap.visible = u >= 18.45 && u < 27.15;
        const k = inky(u), k2 = inky(u + 0.3), vx = k2.p[0] - k.p[0], vz = k2.p[2] - k.p[2], spd = Math.hypot(vx, vz);
        const look0 = (u >= 49.6 && u < 61) || (u >= 130.7 && u < 136) ? 0 : 0.25 * Math.sin(u * 0.4);
        const yaw = spd > 0.02 && k.crawl > 0.2 ? Math.atan2(vx, vz) : look0;
        const q = k.sq, sc = k.p[0] > 10 ? 0.55 : 1;
        octo.update(u, { scale: [sc * (1 - 0.6 * q), sc * (1 + 0.35 * q), sc * (1 - 0.6 * q)], pos: k.p, vel: [vx, k2.p[1] - k.p[1], vz], yaw, swim: k.swim, crawl: k.crawl,
          xray: win(u, 121.6, 126.0, 0.2), beak: win(u, 123.3, 126.0, 0.1), hearts: false,
          flash: win(u, 13.3, 14.4, 0.15) + win(u, 35.0, 36.0, 0.15) + win(u, 146.6, 147.6, 0.15) + win(u, 89.3, 90.3, 0.15),
          pale: 0.35 * win(u, 22.0, 27.1, 0.3) });
        blot.update(u + 1.7, { scale: [0.4, 0.4, 0.4], pos: [AX + 0.5, 0, -0.55], yaw: -0.4 + 0.2 * Math.sin(u * 0.3), pale: 0.45 });
      },
    };
  },
  direct({ length }) {
    return { shots: SH.map(({ night, ...s }) => s), acts: {} };
  },
};
