// SEA FLOOR set for the Animalario "toon3d" style: sand, rocks, swaying kelp, coral fans, light rays, rising bubbles.
// makeSea(kit) builds it into kit.scene and returns update(u). The open sand around x -1..1, z -0.5..1 is free for the animal.
export function makeSea({ scene, sun, light, toon, box, ball, tube, sky, ink, THREE }) {
    // ---------------- the sea floor (same set as before)
    scene.fog = new THREE.Fog(0x2f8fb0, 3.2, 11); light.lit.value.set(0.98, 1.02, 1.06); light.shade.value.set(0.86, 0.96, 1.12); light.rim.value.set(0.06, 0.14, 0.18); sun.position.set(-1.2, 4.2, 3.0);
    sky('#0f4f7a', '#46b6c8');
    const sand = toon(0xf0d6a0, 0x8aa0c8), rock = toon(0x8a90a8, 0x6a70a8), rock2 = toon(0x6f7896, 0x5a6098), kelp = toon(0x5fb36a, 0x3a7a9a), kelp2 = toon(0x88c95a, 0x4a8a8a),
      coral = toon(0xff8fa8, 0xb06aa0), coral2 = toon(0xffc04a, 0xc07888), bubble = toon(0xe8fbff, 0x9ad0e8), ray = new THREE.MeshBasicMaterial({ color: 0xbff4ff, transparent: true, opacity: 0.1, depthWrite: false, fog: false });
    box(14, 0.3, 10, sand, [0, -0.15, -2]);
    for (const [x, z, r] of [[-2.2, -1.4, 0.35], [-2.7, -0.6, 0.22], [2.3, -1.2, 0.42], [1.7, -2.6, 0.5], [-1.2, -3.0, 0.6], [3.2, -0.2, 0.25], [-3.4, -2.2, 0.5], [0.15, -0.75, 0.28]]) ball(r, r > 0.4 ? rock2 : rock, [x, r * 0.45, z], { px: 2.2 });
    for (const [x, z, r] of [[-1.3, -0.6, 0.12], [1.2, -0.3, 0.1], [1.4, 0.6, 0.08]]) ball(r, rock, [x, r * 0.3, z], { px: 1.8 });
    const kelps = [];
    for (const [x, z, h, m] of [[-1.7, -1.6, 2.2, kelp], [-1.95, -1.25, 1.6, kelp2], [1.9, -1.8, 2.6, kelp], [2.2, -1.5, 1.8, kelp2], [-3.0, -3.2, 3.0, kelp], [3.0, -3.0, 2.8, kelp2], [0.9, -3.4, 2.4, kelp]]) {
      const grp = new THREE.Group(); grp.position.set(x, 0, z); scene.add(grp); const segs = []; let parent = grp;
      for (let i = 0; i < 6; i++) { const s = new THREE.Group(); s.position.y = i ? h / 6 : 0; parent.add(s); const t = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, h / 6, 8), m); t.position.y = h / 12; s.add(t); ink(t, 2);
        const leaf = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), m); leaf.scale.set(0.14, h / 14, 0.03); leaf.position.set(i % 2 ? 0.1 : -0.1, h / 12, 0); leaf.rotation.z = i % 2 ? -0.5 : 0.5; s.add(leaf); ink(leaf, 1.6); segs.push(s); parent = s; }
      kelps.push({ segs, ph: x * 1.3 + z });
    }
    for (const [x, z, s, m] of [[-1.15, -0.95, 1, coral], [1.35, -0.8, 0.8, coral2], [-0.55, -2.2, 1.2, coral2], [2.7, -0.9, 1.1, coral]])
      for (let i = 0; i < 5; i++) { const a = -0.9 + i * 0.45; tube(0.025 * s, 0.035 * s, 0.42 * s, m, [x + Math.sin(a) * 0.15 * s, 0.2 * s, z], { turn: [0, 0, a] }); ball(0.06 * s, m, [x + Math.sin(a) * 0.32 * s, 0.4 * s * Math.cos(a * 0.6), z], { px: 1.6 }); }
    const rays = [-1.4, -0.4, 0.8, 1.9].map((x, i) => { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.7, 8, 16, 1, true), ray); g.position.set(x, 4, -2.5 - i * 0.3); g.rotation.z = 0.22; scene.add(g); return g; });
    const bubbles = Array.from({ length: 18 }, (_, i) => ball(0.02 + 0.03 * ((i * 37) % 7) / 7, bubble, [0, -5, 0], { px: 1.4 }));

  return u => {
    kelps.forEach(({ segs, ph }) => segs.forEach((s, i) => { s.rotation.z = 0.07 * Math.sin(u * 1.3 + ph + i * 0.5); s.rotation.x = 0.04 * Math.sin(u * 1.1 + ph * 0.7 + i * 0.4); }));
    rays.forEach((g, i) => { g.material.opacity = 0.07 + 0.04 * Math.sin(u * 0.8 + i * 1.9); });
    bubbles.forEach((b, i) => { const life = 4 + (i % 5), t = (u / life + i / 18) % 1, x0 = [-1.6, -0.9, 1.3, 1.9, -2.4, 2.6][i % 6]; b.position.set(x0 + 0.08 * Math.sin(u * 3 + i), 0.1 + t * 3.2, -1.2 - (i % 3) * 0.7); });
  };
}
