// EXAMPLE toon3d scene (Animalario ep template): a real octopus on the sea floor. Narration is voice-over.
// Rest -> x-ray with three hearts -> jet swim, the middle heart stops -> walks along the bottom -> colour flash.
// Copy this file to episodes/epNN/toon/scene.js and change the cues in direct() and the choreography in update().
import { makeSea } from '../sets/sea.js';
import { makeOctopus } from '../animals/octopus.js';

const T = {}; // cue times, filled in by direct()
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const bez = (p0, c1, c2, p3, t) => p0.map((_, i) => (1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * c1[i] + 3 * (1 - t) * t * t * c2[i] + t ** 3 * p3[i]);

export default {
  voice: 'ep', tail: 0.8,
  build(kit) {
    const sea = makeSea(kit), octo = makeOctopus(kit);
    function path(u) {
      const s0 = T.nada - 0.15, s1 = T.l4 + 0.25, s2 = T.l5 + 1.1, P0 = [0, 0, 0], P1 = [-0.72, 0, 0.12], P2 = [0.45, 0, 0.55];
      if (u < s0) return P0;
      if (u < s1) return bez(P0, [-0.05, 0.95, -0.35], [-0.75, 0.75, -0.15], P1, sm(s0, s1, u));
      if (u < s2) return lerp3(P1, P2, sm(s1, s2, u));
      return P2;
    }
    return {
      cast: {},
      update(u) {
        sea(u);
        const swim = sm(T.nada - 0.15, T.nada + 0.25, u) * (1 - sm(T.l4 - 0.7, T.l4 - 0.1, u));
        const crawl = sm(T.l4 + 0.15, T.l4 + 0.5, u) * (1 - sm(T.l5 + 0.9, T.l5 + 1.4, u));
        const p = path(u), pn = path(u + 0.04);
        const walkYaw = Math.atan2(1.17, 0.43), restYaw = u > T.l5 + 1.1 ? 0.35 : 0;
        octo.update(u, { pos: p, vel: [pn[0] - p[0], pn[1] - p[1], pn[2] - p[2]], yaw: restYaw + (walkYaw - restYaw) * crawl, swim, crawl,
          xray: sm(T.tres - 0.25, T.tres + 0.15, u) * (1 - sm(T.l4 - 0.2, T.l4 + 0.25, u)),
          stop: sm(T.det - 0.15, T.det + 0.1, u) * (1 - sm(T.l4, T.l4 + 0.3, u)),
          flash: sm(T.l5 + 0.1, T.l5 + 0.4, u) * (1 - sm(T.l5 + 0.9, T.l5 + 1.4, u)) });
      },
    };
  },
  direct({ line, word, length }) {
    Object.assign(T, { l2: line(2), tres: word('tres'), l3: line(3), nada: word('nada'), det: word('detiene'), l4: line(4), l5: line(5), end: length });
    return {
      shots: [
        { at: 0, from: [0.05, 0.75, 3.0], look: [0, 0.16, 0], fov: 38, to: { from: [0.05, 0.62, 2.4], look: [0, 0.2, 0] } },
        { at: line(2) - 0.1, from: [0.7, 0.85, 1.55], look: [0, 0.3, -0.08], fov: 36, to: { from: [0.52, 0.78, 1.3] } },
        { at: line(3) - 0.1, from: [0.7, 0.75, 3.3], look: [-0.3, 0.45, -0.1], fov: 46, to: { from: [0.25, 0.7, 3.1], look: [-0.55, 0.35, 0] } },
        { at: line(4) - 0.1, from: [0.3, 0.42, 2.6], look: [-0.25, 0.15, 0.2], fov: 44, to: { from: [0.95, 0.42, 2.7], look: [0.35, 0.15, 0.45] } },
        { at: line(5) - 0.1, from: [0.85, 0.75, 2.9], look: [0.45, 0.2, 0.4], fov: 40, to: { from: [0.75, 0.7, 2.6] } },
      ],
      acts: {},
    };
  },
};
