// PUBLIC AQUARIUM set for the Animalario "toon3d" style: tiled floor, back wall, a glass tank with water, gravel, rocks and
// a sliding lid, a floor drain, a wet trail from the tank to the drain, and a small neighbour tank with fish.
// makeAquarium(kit, { at: [x, 0, z] }) builds it and returns { at, tank, drain, nb, update(u, s) }.
//   tank: inner floor is y = 0 (the octopus can rest on it), inner x -1.1..1.1, z -0.9..0.3 around `at`, top y = 1.1.
//   s = { lid 0..1 (lid slides toward -x, opening a gap at the +x end), trail 0..1 (wet trail appears from tank to drain), flee 0..1 (fish dart away) }
export function makeAquarium({ scene, toon, box, ball, tube, ink, THREE }, { at = [20, 0, 0] } = {}) {
  const A = (x, y, z) => [at[0] + x, at[1] + y, at[2] + z];
  const tile = toon(0x7d8fb0, 0x5a5f98), tile2 = toon(0x93a4c4, 0x6a70a8), wall = toon(0x3d5d8c, 0x34407a), frame = toon(0x2b2f3d, 0x40406a),
    gravel = toon(0xe8cf9a, 0x9a90b8), rock = toon(0x8a90a8, 0x6a70a8), plant = toon(0x5fb36a, 0x3a7a9a), hole = toon(0x0c0d14, 0x20203a),
    metal = toon(0xb8c2d0, 0x7a80a8), wet = toon(0xbfe9ff, 0x8ab0e0, { transparent: true }), fishM = toon(0xffb43a, 0xc0607a), fish2 = toon(0x5ad1ff, 0x5a70c0);
  wet.opacity = 0.75;
  const glass = toon(0xcff3ff, 0x9ad0e8, { transparent: true }); glass.opacity = 0.16; glass.depthWrite = false;
  const water = toon(0x4fb6e0, 0x3a6ab0, { transparent: true }); water.opacity = 0.18; water.depthWrite = false;
  // room
  box(9, 0.3, 8, tile, A(0, -0.15, -0.5), { px: 0 });
  for (let i = -4; i <= 4; i++) for (let j = -4; j <= 3; j++) if ((i + j) % 2 === 0) box(0.98, 0.012, 0.98, tile2, A(i, 0.002, j - 0.5 + 0.5), { px: 0 });
  box(9, 4.5, 0.2, wall, A(0, 2.25, -2.3), { px: 1.5 });
  for (const x of [-3, -1.5, 1.5, 3]) box(0.9, 0.5, 0.04, toon(0x2a6fae, 0x304a8a), A(x, 2.2, -2.18), { px: 1.4 }); // dim wall panels
  // the tank (glass walls, water, gravel, rocks, plant, black frame, lid)
  const T = { cx: 0, cz: -0.3, w: 2.2, d: 1.2, h: 1.1 };
  const g = new THREE.Mesh(new THREE.BoxGeometry(T.w + 0.06, T.h + 0.04, T.d + 0.06), glass); g.position.set(...A(0, T.h / 2, T.cz)); scene.add(g); ink(g, 2.2);
  const wtr = new THREE.Mesh(new THREE.BoxGeometry(T.w, T.h * 0.88, T.d), water); wtr.position.set(...A(0, T.h * 0.44, T.cz)); scene.add(wtr);
  box(T.w, 0.03, T.d, gravel, A(0, 0.0, T.cz), { px: 0 });
  for (const [x, z, r] of [[-0.85, -0.75, 0.16], [0.8, -0.78, 0.2], [0.1, -0.82, 0.12]]) ball(r, rock, A(x, r * 0.35, T.cz + z + 0.3), { px: 1.8 });
  for (const [x, z] of [[-0.95, -0.8], [0.95, -0.7]]) for (let i = 0; i < 3; i++) tube(0.015, 0.025, 0.5 + 0.12 * i, plant, A(x + 0.05 * i, 0.25 + 0.06 * i, T.cz + z + 0.3), { turn: [0, 0, -0.2 + 0.2 * i], px: 1.4 });
  for (const [w, h, d, x, y, z] of [[T.w + 0.1, 0.06, 0.06, 0, T.h, T.d / 2], [T.w + 0.1, 0.06, 0.06, 0, T.h, -T.d / 2], [T.w + 0.1, 0.08, 0.08, 0, 0.02, T.d / 2], [T.w + 0.1, 0.08, 0.08, 0, 0.02, -T.d / 2],
    [0.06, T.h, 0.06, T.w / 2, T.h / 2, T.d / 2], [0.06, T.h, 0.06, -T.w / 2, T.h / 2, T.d / 2], [0.06, T.h, 0.06, T.w / 2, T.h / 2, -T.d / 2], [0.06, T.h, 0.06, -T.w / 2, T.h / 2, -T.d / 2]])
    box(w, h, d, frame, A(x, y, T.cz + z), { px: 1.2 });
  const lid = box(T.w + 0.12, 0.05, T.d + 0.12, frame, A(0, T.h + 0.06, T.cz), { px: 1.6 });
  // floor drain with a grate ring
  const D = A(2.3, 0, 1.0);
  const dr = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.012, 40), hole); dr.position.set(D[0], 0.008, D[2]); scene.add(dr); ink(dr, 1.6);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.025, 10, 40), metal); ring.rotation.x = Math.PI / 2; ring.position.set(D[0], 0.012, D[2]); scene.add(ring); ink(ring, 1.4);
  // wet trail: puddles from the tank's +x side to the drain
  const P0 = A(1.25, 0, 0.1), N = 12;
  const puddles = Array.from({ length: N }, (_, i) => { const k = i / (N - 1), m = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 10), wet);
    m.scale.set(0.09 + 0.03 * ((i * 7) % 3), 0.006, 0.07 + 0.02 * ((i * 5) % 3)); m.position.set(P0[0] + (D[0] - P0[0]) * k + 0.06 * Math.sin(i * 2.1), 0.01, P0[2] + (D[2] - P0[2]) * k + 0.05 * Math.cos(i * 1.7)); scene.add(m); m.visible = false; return m; });
  // neighbour tank (smaller, to the left) with three fish
  const NB = { x: -2.5, z: -0.6, w: 1.0, h: 0.8, d: 0.7 };
  const g2 = new THREE.Mesh(new THREE.BoxGeometry(NB.w, NB.h, NB.d), glass); g2.position.set(...A(NB.x, NB.h / 2, NB.z)); scene.add(g2); ink(g2, 2);
  const w2 = new THREE.Mesh(new THREE.BoxGeometry(NB.w - 0.04, NB.h * 0.85, NB.d - 0.04), water); w2.position.set(...A(NB.x, NB.h * 0.43, NB.z)); scene.add(w2);
  box(NB.w, 0.03, NB.d, gravel, A(NB.x, 0.0, NB.z), { px: 0 });
  box(NB.w + 0.06, 0.06, 0.06, frame, A(NB.x, NB.h, NB.z + NB.d / 2), { px: 1.2 }); box(NB.w + 0.06, 0.06, 0.06, frame, A(NB.x, 0.02, NB.z + NB.d / 2), { px: 1.2 });
  const fish = [0, 1, 2].map(i => { const f = new THREE.Group(); scene.add(f); const m = i === 1 ? fish2 : fishM;
    const b = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), m); b.scale.set(0.09, 0.055, 0.03); f.add(b); ink(b, 1.4);
    const t = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.07, 12), m); t.rotation.z = Math.PI / 2; t.position.x = -0.11; f.add(t); ink(t, 1.2);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), toon(0x101014, 0x303040)); e.position.set(0.055, 0.012, 0.026); f.add(e); return f; });
  return {
    at, tank: T, drain: D, nb: { x: at[0] + NB.x, z: at[2] + NB.z },
    update(u, s = {}) {
      lid.position.x = at[0] - 0.5 * (s.lid ?? 0);
      const tr = s.trail ?? 0; puddles.forEach((m, i) => { m.visible = tr > i / N; });
      const fl = s.flee ?? 0;
      fish.forEach((f, i) => { const a = u * (0.7 + 0.2 * i) + i * 2.1, r = 0.3 - 0.12 * fl;
        f.position.set(at[0] + NB.x + r * Math.cos(a) - 0.25 * fl, 0.25 + 0.15 * i + 0.03 * Math.sin(u * 3 + i) + 0.2 * fl, at[2] + NB.z + 0.18 * Math.sin(a));
        f.rotation.y = -Math.atan2(Math.cos(a), -Math.sin(a)); });
    },
  };
}
