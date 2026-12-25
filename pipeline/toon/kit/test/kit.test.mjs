// These guard the things an audience notices. node --test, no browser needed.
import test from 'node:test'; import assert from 'node:assert/strict'; import * as THREE from 'three';
import { spell, mouthAt, MOUTHS } from '../engine/lips.js'; import { mesh, sphere, ellipsoid, smin, mirror } from '../engine/sculpt.js'; import { makeRig, walkFeet } from '../engine/rig.js'; import { POSES, readPose } from '../engine/poses.js'; import { readFace } from '../engine/face.js'; import { JOINTS } from '../characters/pekoe.js'; import { makeActor } from '../engine/actor.js';
const near = (a, b, tol, msg) => assert.ok(Math.abs(a - b) <= tol, `${msg}: ${a} vs ${b}`), worldOf = b => b.getWorldPosition(new THREE.Vector3());

test('lips close completely on m, b and p, however loud it is', () => {
  for (const w of ['mama', 'baby', 'puppy']) { const s = spell(w), n = s.length; assert.equal(s[0], 'M'); assert.equal(mouthAt([[w, 0, 1]], 0.5 / n, 1.3).open, 0); }
});
test('the mouth moves only while a word is being said', () => { const w = [['hello', 1, 1.4]]; assert.equal(mouthAt(w, 0.9), null); assert.equal(mouthAt(w, 1.41), null); assert.ok(mouthAt(w, 1.05).open > 0); });
test('every word gets a mouth, also numbers and odd spelling', () => { for (const w of ['9', "don't", '...', 'Shh!', 'café']) for (const m of spell(w)) assert.ok(MOUTHS[m], w); });
test('louder opens wider', () => assert.ok(mouthAt([['ah', 0, 1]], 0.3, 1).open > mouthAt([['ah', 0, 1]], 0.3, 0.2).open));

test('a sculpted shape is closed and faces outwards (holes and flipped faces break the ink line)', () => {
  const f = (x, y, z) => smin(sphere(x, y, z, [0, 0, 0], 0.2), ellipsoid(x, y, z, [0.2, 0.1, 0], [0.1, 0.15, 0.1]), 0.05);
  for (const G of [mesh(f, [-0.3, -0.3, -0.3], [0.4, 0.4, 0.3], 0.02), mirror(mesh(f, [-0.3, -0.3, -0.3], [0.4, 0.4, 0.3], 0.02))]) {
    const I = G.index.array, P = G.attributes.position, edges = new Map(), v = i => new THREE.Vector3().fromBufferAttribute(P, i); let volume = 0;
    for (let i = 0; i < I.length; i += 3) { const t = [I[i], I[i + 1], I[i + 2]]; t.forEach((a, q) => { const b = t[(q + 1) % 3]; edges.set(`${a}>${b}`, (edges.get(`${a}>${b}`) ?? 0) + 1); }); volume += v(t[0]).dot(v(t[1]).cross(v(t[2]))) / 6; }
    for (const e of edges.keys()) { const [a, b] = e.split('>'); assert.equal(edges.get(`${b}>${a}`), edges.get(e), 'open edge'); } assert.ok(volume > 0.03, 'inside out');
  }
});
test('a shape that does not fit its box is refused, not silently cut', () => assert.throws(() => mesh((x, y, z) => sphere(x, y, z, [0, 0, 0], 1), [-0.5, -0.5, -0.5], [0.5, 0.5, 0.5], 0.1), /sticks out/));

test('hands go where the pose says', () => {
  const rig = makeRig(JOINTS), reach = JOINTS.wrist[0] - JOINTS.shoulder[0];
  for (const [name, h] of [['cheer', POSES.cheer.handL], ['heart', POSES.heart.handR], ['think', POSES.think.handR]]) {
    const s = POSES[name].handR === h ? 'R' : 'L', k = s === 'L' ? 1 : -1; rig.pose({ ...readPose(name, 0), chest: [0, 0, 0], hips: [0, 0, 0], shift: [0, 0, 0] }); rig.root.updateMatrixWorld(true);
    const p = worldOf(rig.bones['Hand' + s]), len = Math.min(1, 0.999 / Math.hypot(...h)); near(p.x, (JOINTS.shoulder[0] + h[0] * len * reach) * k, 0.003, name + ' x'); near(p.y, JOINTS.shoulder[1] + h[1] * len * reach, 0.003, name + ' y'); near(p.z, h[2] * len * reach, 0.003, name + ' z');
  }
});
test('feet stay on the floor when the body crouches and leans', () => {
  const rig = makeRig(JOINTS); rig.pose({ ...readPose('rest', 0), shift: [0.02, -0.05, 0.02], hips: [0.15, 0.2, 0] }); rig.root.updateMatrixWorld(true);
  for (const [s, k] of [['L', 1], ['R', -1]]) { const a = worldOf(rig.bones['Foot' + s]); near(a.x, JOINTS.ankle[0] * k, 0.003, 'x'); near(a.y, JOINTS.ankle[1], 0.003, 'y'); near(a.z, 0, 0.003, 'z'); const up = new THREE.Vector3(0, 1, 0).applyQuaternion(rig.bones['Foot' + s].getWorldQuaternion(new THREE.Quaternion())); near(up.y, 1, 0.001, 'sole flat'); }
});
test('walking feet do not slide: a planted foot keeps its place on the ground', () => { let d0 = null; for (let d = 0.01; d < 0.24; d += 0.01) { const f = walkFeet(d, 0.5).footL; assert.equal(f[1], 0); const place = d + f[2]; d0 ??= place; near(place, d0, 1e-9, 'slid'); } });

const actor = (cues, o) => makeActor({ name: 'x', rig: makeRig(JOINTS), face() {} }, cues, o);
test('the same moment always looks the same, in any order (so frames can be drawn alone)', () => { const c = [{ at: 0, pose: 'wave', face: 'happy' }, { at: 1, pose: 'think', face: 'worried', move: [0.5, 0, 0.3] }], a = actor(c), b = actor(c), first = JSON.stringify(a(1.3)); for (const u of [4, 0.2, 2.7]) b(u); assert.equal(JSON.stringify(b(1.3)), first); });
test('talking changes the mouth and leaves the feeling alone: scared stays scared', () => { const f = actor([{ at: 0, face: 'scared' }], { words: [['oh', 1, 2]], loud: () => 1 })(1.6).face, m = readFace('scared'); for (const n of ['tilt', 'brow', 'smile']) near(f[n], m[n], 1e-9, n); assert.ok(f.open > 0.3); });
test('mistakes in a scene are named, not ignored', () => { assert.throws(() => readPose('wavee', 0), /No pose called "wavee"/); assert.throws(() => readPose({ handl: [0, 0, 0] }, 0), /Unknown pose part/); assert.throws(() => readFace('hapy'), /No mood called/); assert.throws(() => actor([{ pose: 'rest' }]), /no time/); });
