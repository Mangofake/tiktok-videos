// Not a film: the model sheet. Second 0-3 = front, three-quarter, side, back; 4 onward = every mood; then every mouth.
import * as cast from '../characters/index.js';
import { MOODS } from '../engine/face.js';
import { MOUTHS } from '../engine/lips.js';
import { POSES } from '../engine/poses.js';
const name = new URLSearchParams(location.search).get('who') ?? Object.keys(cast)[0], moods = Object.keys(MOODS), mouths = Object.keys(MOUTHS), poses = Object.keys(POSES);
let who, mark;
export const LABELS = ['front', 'three-quarter', 'side', 'back', ...moods, ...mouths.map(m => 'mouth ' + m), ...poses.map(p => 'pose ' + p)];
export default {
  length: LABELS.length,
  build({ scene, sky, box, toon, sun }) { if (!cast[name]) throw new Error(`No character "${name}" in characters/index.js. There is: ${Object.keys(cast).join(', ')}`); sun.position.set(-2, 3.5, 4); sky('#dfe9ee', '#f6efe2'); box(12, 0.2, 12, toon(0xe9dfd0, 0xc8b8d8), [0, -0.1, 0], { px: 0 }); who = cast[name](); mark = who.rig.joints; return { cast: { who } }; },
  direct() {
    const H = mark.top[1] * 1.22, head = mark.head[1] + (mark.top[1] - mark.head[1]) * 0.55, body = { from: [0, H * 0.55, H * 1.95], look: [0, H * 0.5, 0], fov: 32 }, close = { from: [0, head, H * 1.15], look: [0, head, 0], fov: 32 }, M = moods.length, P = 4 + M + mouths.length;
    return { start: { who: { life: false } }, shots: [{ at: 0, ...body }, { at: 4, ...close }, { at: P, ...body }], acts: { who: [
      ...[0, 0.7, Math.PI / 2, Math.PI].map((turn, i) => ({ at: i, turn, ease: 0.01 })), { at: 4, turn: 0, ease: 0.01 }, ...moods.map((m, i) => ({ at: 4 + i, face: m, ease: 0.01 })), ...mouths.map((m, i) => ({ at: 4 + M + i, face: { ...MOUTHS[m] }, ease: 0.01 })), ...poses.map((p, i) => ({ at: P + i, pose: p, face: 'warm', ease: 0.01 })) ] } };
  },
};
