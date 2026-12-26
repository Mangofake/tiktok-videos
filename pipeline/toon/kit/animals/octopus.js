// OCTOPUS for the Animalario "toon3d" style: a real octopus (no human pose, no face that talks) in the kit's cartoon light.
// makeOctopus(kit) adds it to kit.scene and returns { O, update(u, s) }.
// s = { pos: [x,y,z], yaw, beak 0..1 (x-ray shows the beak), hearts: false (hide hearts in x-ray), scale: [x,y,z] (whole animal, bubbles follow), swim 0..1, crawl 0..1, xray 0..1 (see-through body + 3 hearts), stop 0..1 (middle heart stops),
//       flash 0..1 (dark-red colour wave), vel: [x,y,z] (travel direction while swimming), pale 0..1 }
import { mesh, smin, smax, sphere, ellipsoid } from '../engine/sculpt.js';
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export function makeOctopus({ scene, toon, ink, THREE }) {
  const bubbleM = toon(0xe8fbff, 0x9ad0e8);
  const jetBubbles = Array.from({ length: 14 }, (_, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.012 + 0.012 * (i % 3), 16, 10), bubbleM); m.position.y = -5; scene.add(m); ink(m, 1.2); return m; });
  // Local frame: +z is where it looks, y up; the mantle (body sac) rises behind the head.
    const BASE = new THREE.Color(0xe0644c), DARK = new THREE.Color(0xa8302a), PALE = new THREE.Color(0xf6d8c8);
    const skin = toon(0xe0644c, 0xa05a98), spotM = toon(0xb8402f, 0x8a4a8a), suckerM = toon(0xffdcc8, 0xc8a0c0), eyeM = toon(0xf4e7a0, 0xc0a0a0), pupilM = toon(0x1a1416, 0x403040),
      body = toon(0xe0644c, 0xa05a98, { transparent: true }), heartM = toon(0xff2f5a, 0xb03070), heartOff = toon(0x8c8a9c, 0x7070a0), shine = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const O = new THREE.Group(); scene.add(O); // whole animal: position + orientation
    const B = new THREE.Group(); O.add(B); B.position.set(0, 0.2, 0); // head + mantle, scaled for breathing / jetting around the head
    const sac = (x, y, z) => smin(ellipsoid(x, y, z, [0, 0, 0.02], [0.17, 0.14, 0.16]), ellipsoid(x, y, z, [0, 0.16, -0.17], [0.19, 0.22, 0.22]), 0.09)
      + 0.006 * Math.sin(x * 38 + y * 22) * Math.sin(z * 31) * (y > 0.08 ? 1 : 0);
    const SP = [[0.1, 0.3, -0.2, 0.04], [-0.08, 0.33, -0.12, 0.035], [0.15, 0.18, -0.3, 0.04], [-0.15, 0.2, -0.28, 0.04], [0.0, 0.36, -0.22, 0.03], [0.05, 0.1, -0.36, 0.035], [-0.12, 0.08, 0.1, 0.025], [0.13, 0.05, 0.11, 0.022]];
    const spots = (x, y, z) => { let s = 1; for (const [a, b, c, r] of SP) s = Math.min(s, sphere(x, y, z, [a, b, c], r)); return smax(Math.abs(sac(x, y, z)) - 0.004, s, 0.004); };
    const sacMesh = new THREE.Mesh(mesh(sac, [-0.23, -0.17, -0.42], [0.23, 0.42, 0.21], 0.008), body); B.add(sacMesh); ink(sacMesh, 3);
    const spotMesh = new THREE.Mesh(mesh(spots, [-0.22, -0.05, -0.41], [0.22, 0.41, 0.15], 0.005), spotM); B.add(spotMesh); ink(spotMesh, 1.2);
    const eyes = [-1, 1].map(k => { // raised eye turrets on the sides, horizontal slit pupils
      const g = new THREE.Group(); g.position.set(0.115 * k, 0.085, 0.06); g.rotation.y = 0.55 * k; B.add(g);
      const turret = new THREE.Mesh(new THREE.SphereGeometry(0.058, 28, 20), skin); g.add(turret); ink(turret, 2.2);
      const ball_ = new THREE.Mesh(new THREE.SphereGeometry(0.046, 28, 20), eyeM); ball_.position.set(0, 0.012, 0.022); g.add(ball_); ink(ball_, 1.6);
      const pupil = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), pupilM); pupil.scale.set(0.026, 0.009, 0.01); pupil.position.set(0, 0.014, 0.066); g.add(pupil);
      const hl = new THREE.Mesh(new THREE.SphereGeometry(0.007, 10, 8), shine); hl.position.set(0.012 * k, 0.03, 0.064); g.add(hl);
      const lid = new THREE.Mesh(new THREE.SphereGeometry(0.05, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), skin); lid.position.set(0, 0.012, 0.022); g.add(lid); ink(lid, 1.4);
      return { lid };
    });
    const hearts = [[0, 0.17, -0.16, 0.05], [-0.075, 0.12, -0.12, 0.034], [0.075, 0.12, -0.12, 0.034]].map(([x, y, z, r], i) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), i === 0 ? heartM : heartM); m.position.set(x, y, z); m.scale.set(r, r * 1.15, r * 0.9); B.add(m); ink(m, 1.4); m.visible = false; return { m, r };
    });
    const heart0off = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), heartOff); heart0off.position.copy(hearts[0].m.position); heart0off.scale.copy(hearts[0].m.scale); B.add(heart0off); ink(heart0off, 1.4); heart0off.visible = false;
    // beak: the only hard part of the body (shown in x-ray with s.beak)
    const beakM = toon(0x2a2228, 0x403040), beak = new THREE.Group(); beak.position.set(0, -0.05, 0.04); B.add(beak);
    [[0.05, 1], [0.04, -1]].forEach(([r, k]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, 0.1, 16), beakM); c.rotation.x = k > 0 ? 0 : Math.PI; c.position.y = 0.028 * k; beak.add(c); ink(c, 1.4); });
    beak.visible = false;

    // eight tentacles: tubes whose vertices are rewritten every frame; the ink line shares the geometry, so it follows
    const N = 48, RS = 10, L = 0.86;
    const arms = Array.from({ length: 8 }, (_, i) => {
      const a = (i + 0.5) / 8 * Math.PI * 2, geo = new THREE.BufferGeometry(), pos = new Float32Array((N + 1) * (RS + 1) * 3), idx = [];
      for (let k = 0; k < N; k++) for (let j = 0; j < RS; j++) { const p = k * (RS + 1) + j, q = p + RS + 1; idx.push(p, p + 1, q, q, p + 1, q + 1); }
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setIndex(idx);
      const m = new THREE.Mesh(geo, skin); m.frustumCulled = false; m.castShadow = true; O.add(m); ink(m, 2.4);
      const suck = Array.from({ length: 11 }, () => { const s = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), suckerM); O.add(s); return s; });
      return { a, geo, pos, m, suck, ph: i * 2.17 };
    });
    const V = (x, y, z) => new THREE.Vector3(x, y, z), up = V(0, 1, 0);
    const radius = s => 0.038 * Math.pow(1 - s, 1.05) + 0.004;
    const MANTLE_AXIS = V(0, 0.75, -0.66).normalize();

    function armPoints(arm, u, w) { // w: { swim, crawl, groundY } -> N+1 points in O's local frame
      const out = V(Math.sin(arm.a), 0, Math.cos(arm.a)), base = V(out.x * 0.1, 0.12, out.z * 0.1 + 0.02), ds = L / N;
      const pts = [], p = base.clone();
      let dir = out.clone().multiplyScalar(0.55).add(V(0, -0.84, 0)).normalize();
      const trail = MANTLE_AXIS.clone().negate().multiplyScalar(0.95).add(out.clone().multiplyScalar(0.32)).normalize();
      dir.lerp(trail, w.swim).normalize();
      const stepLift = w.crawl * Math.max(0, Math.sin(u * 7 + arm.ph * 2.3)) ;
      pts.push(p.clone());
      for (let k = 0; k < N; k++) {
        const s = k / N, side = V().crossVectors(dir, up); if (side.lengthSq() < 1e-6) side.set(1, 0, 0); side.normalize();
        const curlTip = (1 - w.swim) * (9 + 4 * Math.sin(u * 0.9 + arm.ph)) * sm(0.55, 1, s);  // tips curl up and in, like a real octopus at rest
        const wave = (2.2 + 1.6 * w.swim) * Math.sin(s * 6.5 - u * (1.8 + 5 * w.swim) + arm.ph) * (0.35 + s) + 1.4 * Math.sin(arm.ph * 3.1) * (1 - w.swim);
        const lift = -stepLift * 2.2 * Math.sin(Math.PI * Math.min(1, s * 1.6)); // crawling: lift part of the arm
        dir.applyAxisAngle(side, (curlTip + lift) * ds * 1.0);
        dir.applyAxisAngle(up, wave * ds * 1.0);
        if (w.swim > 0.5) dir.lerp(trail, 0.05).normalize();
        p.addScaledVector(dir, ds);
        const floor = w.groundY + radius(s) * 0.9;
        if (w.swim < 0.5 && p.y < floor) { p.y = floor; if (dir.y < 0) { dir.y *= 0.2; dir.normalize(); } }
        pts.push(p.clone());
      }
      return pts;
    }
    function writeTube(arm, pts) {
      const P = arm.pos; let n = null;
      for (let k = 0; k <= N; k++) {
        const t = (k < N ? pts[k + 1].clone().sub(pts[k]) : pts[k].clone().sub(pts[k - 1])).normalize();
        if (!n) { n = V().crossVectors(t, up); if (n.lengthSq() < 1e-6) n.set(1, 0, 0); n.normalize(); } else { n.addScaledVector(t, -n.dot(t)).normalize(); }
        const b = V().crossVectors(t, n), r = radius(k / N);
        for (let j = 0; j <= RS; j++) { const th = j / RS * Math.PI * 2, c = Math.cos(th) * r, s_ = Math.sin(th) * r, o = (k * (RS + 1) + j) * 3;
          P[o] = pts[k].x + n.x * c + b.x * s_; P[o + 1] = pts[k].y + n.y * c + b.y * s_; P[o + 2] = pts[k].z + n.z * c + b.z * s_; }
      }
      arm.geo.attributes.position.needsUpdate = true; arm.geo.computeVertexNormals(); arm.geo.computeBoundingSphere();
      arm.suck.forEach((s, j) => { const sk = 0.12 + j * 0.075, k = Math.min(N - 1, Math.round(sk * N)), t = pts[k + 1].clone().sub(pts[k]).normalize();
        const down = V(0, -1, 0).addScaledVector(t, t.y).normalize(), r = radius(sk); s.position.copy(pts[k]).addScaledVector(down, r * 0.82); s.scale.setScalar(r * 0.42); });
    }


  return {
    O,
    update(u, s) {
      const swim = s.swim ?? 0, crawl = s.crawl ?? 0, xray = s.xray ?? 0, stop = s.stop ?? 0, flash = s.flash ?? 0, p = s.pos ?? [0, 0, 0];
      const bob = crawl * 0.02 * Math.abs(Math.sin(u * 7));
      O.position.set(p[0], p[1] + bob + 0.12 * swim, p[2]);
      const q = new THREE.Quaternion().setFromAxisAngle(up, s.yaw ?? 0), vel = V(...(s.vel ?? [0, 0, 0]));
      if (swim > 0.01 && vel.lengthSq() > 1e-8) { const hv = vel.clone(); hv.y = Math.max(hv.y, 0) * 0.6 + 0.15 * Math.hypot(hv.x, hv.z); const qs = new THREE.Quaternion().setFromUnitVectors(MANTLE_AXIS, hv.normalize()); q.slerp(qs, swim * 0.8); }
      O.quaternion.copy(q);
      if (s.scale) O.scale.set(...s.scale);
      const jet = swim * Math.max(0, Math.sin(u * 7));
      B.scale.set(1 + 0.025 * Math.sin(u * 2.4) - 0.1 * jet, 1 + 0.03 * Math.sin(u * 2.4) - 0.06 * jet, 1 + 0.025 * Math.sin(u * 2.4) - 0.1 * jet);
      jetBubbles.forEach((b, i) => { const t = (u * 1.5 + i / 14) % 1; const w = O.localToWorld(V(0, 0.06 - 0.25 * t, 0.12 + 0.35 * t + 0.03 * Math.sin(i * 3))); b.position.copy(w); b.visible = swim > 0.2; b.scale.setScalar((1 + t) * 0.6 * O.scale.x); });
      const groundY = -O.position.y;
      arms.forEach(arm => writeTube(arm, armPoints(arm, u, { swim, crawl, groundY })));
      const blink = ph => { const x = (u + ph) % 3.7; return x < 0.12 ? Math.sin(x / 0.12 * Math.PI) : 0; };
      eyes.forEach((e, i) => { const b = blink(i * 0.03 + 1.1); e.lid.rotation.x = -Math.PI / 2 + (1 - b) * -0.9; e.lid.visible = b > 0.02; });
      body.opacity = 1 - 0.5 * xray; body.depthWrite = xray < 0.05; spotM.transparent = true; spotM.opacity = 1 - 0.7 * xray;
      hearts.forEach(({ m, r }, i) => { m.visible = xray > 0.05 && !(i === 0 && stop > 0.5); const beat = 1 + 0.22 * Math.max(0, Math.sin(u * 13 + i * 0.6)) ** 3; m.scale.set(r * beat, r * 1.15 * beat, r * 0.9 * beat); });
      heart0off.visible = xray > 0.05 && stop > 0.5 && s.hearts !== false;
      if (s.hearts === false) hearts.forEach(({ m }) => { m.visible = false; });
      beak.visible = xray > 0.05 && (s.beak ?? 0) > 0.5; beak.scale.setScalar(1 + 0.25 * Math.max(0, Math.sin(u * 6)) * (s.beak ?? 0));
      const c = BASE.clone().lerp(PALE, 0.55 * Math.max(stop, s.pale ?? 0)).lerp(DARK, 0.7 * flash * (0.5 + 0.5 * Math.sin(u * 9)));
      skin.color.copy(c); body.color.copy(c.clone().lerp(new THREE.Color(0xffc2b4), 0.75 * xray));
    },
  };
}
