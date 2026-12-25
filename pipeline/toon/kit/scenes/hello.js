// The example scene: ten-odd seconds, four shots, one joke. A scene is two functions:
// build() makes the world and the cast, direct() says who does what, when, and where the camera is.
import { pekoe } from '../characters/index.js';

export default {
  voice: 'hello', tail: 1,
  build({ scene, sun, light, toon, box, ball, tube, spin, sky, THREE }) {
    scene.fog = new THREE.Fog(0xffd9a8, 3.5, 13); light.lit.value.set(1.04, 1.0, 0.93); light.shade.value.set(0.96, 0.92, 1.05); light.rim.value.set(0.16, 0.10, 0.04); sun.position.set(-2.6, 3.4, 3.4);
    sky('#8fd0ea', '#ffe3b4');
    const wood = toon(0xe0995a, 0xb87a98), tile = toon(0xfff0d8, 0xd0a8c0), tile2 = toon(0xf7b7a0, 0xc890b0), frame = toon(0xfffaf0, 0xc4b0d8), blue = toon(0x4a86c8, 0x9090d0), white = toon(0xfffdf5, 0xc0b4dc), green = toon(0x6fae5a, 0x7a90a8), clay = toon(0xd9714a, 0xb07090);
    box(9, 0.3, 2.6, wood, [0, -0.15, 0.1]); // the counter: he is kettle-sized, so the kitchen is huge
    for (let i = 0; i < 16; i++) for (let j = 0; j < 7; j++) { const x = (i - 7.5) * 0.52, y = 0.27 + j * 0.52; if (Math.abs(x - 0.52) < 1.2 && y > 0.6) continue; box(0.5, 0.5, 0.08, (i + j) % 4 ? tile : tile2, [x, y, -1.2], { px: 1.2 }); }
    box(2.7, 0.12, 0.42, frame, [0.52, 0.56, -1.08]); for (const x of [-0.72, 0.52, 1.76]) box(0.1, 3.3, 0.14, frame, [x, 2.2, -1.16]); box(2.5, 0.08, 0.12, frame, [0.52, 1.75, -1.16]); // window
    for (const [x, y, r, c] of [[-3, -1.6, 3.2, 0x9cc77a], [2.4, -2.2, 3.8, 0x86b86c], [6, -1.4, 3.4, 0xa9d088]]) ball(r, toon(c, 0x90a0c0), [x, y, -9], { px: 0 });
    spin([[0, 0], [0.30, 0], [0.34, 0.05], [0.36, 0.62], [0.33, 0.62], [0.31, 0.08], [0, 0.06]], blue, [1.18, 0, -0.35]); box(0.05, 0.3, 0.07, blue, [1.62, 0.34, -0.35]); for (const y of [0.18, 0.48]) box(0.16, 0.06, 0.07, blue, [1.56, y, -0.35]); tube(0.325, 0.325, 0.01, toon(0x9a5a34, 0xb08090), [1.18, 0.52, -0.35], { px: 0 }); // a mug of tea
    for (const [x, y, z, r] of [[-0.98, 0.08, 0.18, 0.2], [-0.80, 0.08, 0.02, -0.3], [-0.90, 0.24, 0.10, 0.5]]) box(0.16, 0.16, 0.16, white, [x, y, z], { turn: [0, r, 0] }); // sugar
    spin([[0, 0], [0.17, 0], [0.23, 0.34], [0.25, 0.34], [0.25, 0.41], [0.2, 0.41], [0, 0.36]], clay, [-1.35, 0, -0.55]); for (let i = 0; i < 11; i++) { const a = i * 2.4, r = 0.06 + 0.018 * i; ball(0.105 - i * 0.003, green, [-1.35 + Math.cos(a) * r, 0.5 + 0.035 * (11 - i), -0.55 + Math.sin(a) * r], { px: 2 }); } // basil
    return { cast: { pekoe: pekoe() } };
  },
  direct({ line, lineEnd, word, length }) {
    return {
      shots: [
        { at: 0, from: [0.15, 0.92, 3.0], look: [0.08, 0.74, 0], fov: 32, to: { from: [0.1, 0.95, 2.35], look: [0.06, 0.80, 0] } },
        { at: line(2) - 0.15, from: [-0.62, 0.96, 1.72], look: [0.06, 0.86, 0], fov: 32, to: { from: [-0.5, 0.96, 1.6] } },
        { at: line(3) - 0.15, from: [0.05, 0.98, 1.75], look: [0.05, 0.93, 0], fov: 32, to: { from: [0.03, 0.98, 1.3], look: [0.05, 0.98, 0] } },
        { at: line(4) - 0.1, from: [0.25, 0.72, 2.5], look: [0.06, 0.90, 0], fov: 36, shake: 1.6 },
        { at: line(5) - 0.6, from: [0.3, 0.98, 1.85], look: [0.05, 0.84, 0], fov: 32, to: { from: [0.18, 0.98, 1.6] } },
      ],
      acts: { pekoe: [
        { at: 0, pose: 'rest', face: 'warm', heat: 0.12 }, { at: 0.12, pose: 'wave', face: 'happy' }, { at: word('Pekoe'), pose: 'heart', face: 'warm' }, { at: word('kettle') - 0.15, pose: 'hipsHands', face: 'smug' },
        { at: line(2) - 0.1, pose: 'offer', face: 'warm' }, { at: word("that's"), pose: 'shrug', face: 'smug' },
        { at: line(3) - 0.1, pose: 'think', face: 'worried', heat: 0.3 }, { at: word('excited') - 0.1, pose: 'lean', face: 'excited' }, { at: lineEnd(3) + 0.1, pose: 'brace', face: 'strain', heat: 0.85, ease: 0.6 },
        { at: line(4) - 0.1, pose: 'cheer', face: 'joy', heat: 1, ease: 0.2 },
        { at: line(5) - 0.6, pose: 'slump', face: 'sad', heat: 0.15, ease: 0.3 }, { at: word('your') - 0.1, pose: 'point', face: 'happy', heat: 0.1 }, { at: word('who') - 0.1, pose: 'explain', face: 'excited' }, { at: lineEnd(5) + 0.1, pose: 'hipsHands', face: 'warm' },
      ] },
    };
  },
};
