// THE BONES. One skeleton for any two-legged character: you give the joint positions, it gives you bones,
// skinning, and hands and feet that go where you tell them.
// Characters stand in a T (arms straight out), face +z. L is THEIR left, which is +x. Units are metres.
import * as THREE from 'three';
import { stick, mirror } from './sculpt.js';
import { ink } from './look.js';
import { clamp, blend } from './num.js';

const V = a => new THREE.Vector3(...a), X = new THREE.Vector3(1, 0, 0);

// Two-bone reach: where does the elbow (or knee) go so the end lands on the target? pole = which way it bends.
export function bend(from, target, l1, l2, pole) {
  const to = target.clone().sub(from), d = clamp(to.length(), Math.abs(l1 - l2) + 1e-4, (l1 + l2) * 0.999), dir = to.normalize();
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const side = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize();
  return { mid: from.clone().addScaledVector(dir, a).addScaledVector(side, h), end: from.clone().addScaledVector(dir, d) };
}

// joints, left side only: { hips, chest, neck, head, top, shoulder, elbow, wrist, fingers: [[base, tip], ...], thumb: [base, tip], hip, knee, ankle, toe }
export function makeRig(J) {
  const root = new THREE.Group(), bones = {}, segs = {}, list = [];
  const bone = (name, parent, a, b) => {
    const o = new THREE.Bone(), pa = parent ? segs[parent].a : [0, 0, 0]; o.name = name; o.position.set(a[0] - pa[0], a[1] - pa[1], a[2] - pa[2]);
    (parent ? bones[parent] : root).add(o); bones[name] = o; segs[name] = { i: list.length, a, b }; list.push(o);
  };
  bone('Hips', null, J.hips, J.chest); bone('Chest', 'Hips', J.chest, J.neck); bone('Neck', 'Chest', J.neck, J.head); bone('Head', 'Neck', J.head, J.top);
  for (const [s, k] of [['L', 1], ['R', -1]]) {
    const f = p => [p[0] * k, p[1], p[2]], half = (a, b) => a.map((v, i) => (v + b[i]) / 2), hand = J.fingers[0][0];
    bone('Arm' + s, 'Chest', f(J.shoulder), f(J.elbow)); bone('Fore' + s, 'Arm' + s, f(J.elbow), f(J.wrist)); bone('Hand' + s, 'Fore' + s, f(J.wrist), f([hand[0], J.wrist[1], J.wrist[2]]));
    J.fingers.forEach(([a, b], i) => { bone(`F${i}a${s}`, 'Hand' + s, f(a), f(half(a, b))); bone(`F${i}b${s}`, `F${i}a${s}`, f(half(a, b)), f(b)); });
    bone('Thumb' + s, 'Hand' + s, f(J.thumb[0]), f(J.thumb[1]));
    bone('Leg' + s, 'Hips', f(J.hip), f(J.knee)); bone('Shin' + s, 'Leg' + s, f(J.knee), f(J.ankle)); bone('Foot' + s, 'Shin' + s, f(J.ankle), f(J.toe));
  }
  root.updateMatrixWorld(true);
  const skeleton = new THREE.Skeleton(list), arm = [V(J.shoulder).distanceTo(V(J.elbow)), V(J.elbow).distanceTo(V(J.wrist))], leg = [V(J.hip).distanceTo(V(J.knee)), V(J.knee).distanceTo(V(J.ankle))];
  const finish = (m, px) => { m.castShadow = m.receiveShadow = true; if (px) ink(m, px); return m; };

  // soft parts (cloth, limbs): every point follows its nearest bones
  function skin(geo, mat, names, px = 3) {
    const G = geo.clone(), P = G.attributes.position, si = [], sw = [];
    for (let v = 0; v < P.count; v++) {
      const w = names.map(n => [segs[n].i, Math.max(0.004, stick(P.getX(v), P.getY(v), P.getZ(v), segs[n].a, segs[n].b, 0)) ** -6]).sort((a, b) => b[1] - a[1]).slice(0, 4);
      while (w.length < 4) w.push([0, 0]);
      const sum = w.reduce((t, q) => t + q[1], 0); for (const q of w) { si.push(q[0]); sw.push(q[1] / sum); }
    }
    G.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); G.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
    const m = new THREE.SkinnedMesh(G, mat); root.add(m); m.bind(skeleton, new THREE.Matrix4()); m.frustumCulled = false; return finish(m, px);
  }
  // the same soft part on both sides; names without L or R
  const skinPair = (geo, mat, names, px) => [skin(geo, mat, names.map(n => n + 'L'), px), skin(mirror(geo), mat, names.map(n => n + 'R'), px)];
  // hard parts (a hat, a badge): stuck to one bone. to = a Group inside that bone, if the part must move on its own
  function attach(geo, mat, name, px = 3, to = bones[name]) { const G = geo.clone(), a = segs[name].a; G.translate(-a[0], -a[1], -a[2]); const m = new THREE.Mesh(G, mat); to.add(m); return finish(m, px); }

  // Pose = plain numbers. Hands: [out, up, forward] from the shoulder, 1 = one full arm length. See poses.js.
  function pose(p) {
    list.forEach(b => b.rotation.set(0, 0, 0));
    const hips = bones.Hips; hips.position.set(J.hips[0] + p.shift[0], J.hips[1] + p.shift[1], J.hips[2] + p.shift[2]);
    hips.rotation.set(...p.hips); bones.Chest.rotation.set(...p.chest); bones.Neck.rotation.set(...p.head.map(v => v * 0.35)); bones.Head.rotation.set(...p.head.map(v => v * 0.65));
    hips.updateMatrix(); const toHips = hips.matrix.clone().invert();
    for (const [s, k] of [['L', 1], ['R', -1]]) {
      const aim = (name, dir, parentQ) => { const q = new THREE.Quaternion().setFromUnitVectors(X.clone().multiplyScalar(k), dir.normalize()); bones[name].quaternion.copy(parentQ.clone().invert().multiply(q)); return q; };
      { // arm, in chest space
        const [out, up, fwd] = p['hand' + s], S = V(J.shoulder).setX(J.shoulder[0] * k), reach = arm[0] + arm[1];
        const { mid, end } = bend(S, S.clone().add(new THREE.Vector3(out * k, up, fwd).multiplyScalar(reach)), ...arm, new THREE.Vector3(p['elbow' + s][0] * k, p['elbow' + s][1], p['elbow' + s][2]));
        const qa = aim('Arm' + s, mid.clone().sub(S), new THREE.Quaternion()); aim('Fore' + s, end.sub(mid), qa);
        const w = p['wrist' + s]; bones['Hand' + s].rotation.set(w[0], w[1] * k, w[2] * k);
        J.fingers.forEach((_, i) => { const c = p['curl' + s][i]; bones[`F${i}a${s}`].rotation.z = -1.35 * c * k; bones[`F${i}b${s}`].rotation.z = -1.55 * c * k; });
        const t = p['curl' + s][J.fingers.length] ?? 0; bones['Thumb' + s].rotation.set(0, 0.8 * t * k, -0.6 * t * k);
      }
      { // leg: the foot stays where it is in the world while the hips move
        const H = V(J.hip).setX(J.hip[0] * k), A = V(J.ankle).setX(J.ankle[0] * k), f = p['foot' + s], side = v => v.setX(v.x * k).normalize(), thigh = side(V(J.knee).sub(V(J.hip))), shin = side(V(J.ankle).sub(V(J.knee)));
        const target = A.add(new THREE.Vector3(f[0] * k, f[1], f[2])).applyMatrix4(toHips), h = H.sub(V(J.hips));
        const { mid, end } = bend(h, target, ...leg, new THREE.Vector3(0.15 * k, 0, 1));
        const ql = new THREE.Quaternion().setFromUnitVectors(thigh, mid.clone().sub(h).normalize()), qs = new THREE.Quaternion().setFromUnitVectors(shin, end.sub(mid).normalize());
        bones['Leg' + s].quaternion.copy(ql); bones['Shin' + s].quaternion.copy(ql.clone().invert().multiply(qs));
        bones['Foot' + s].quaternion.copy(hips.quaternion.clone().multiply(qs).invert()).multiply(new THREE.Quaternion().setFromAxisAngle(X, f[3] ?? 0)); // sole flat on the floor
      }
    }
  }
  return { root, bones, joints: J, skin, skinPair, attach, pose };
}
// a walk that does not slide: while a foot is down it moves back exactly as fast as the body moves forward
export function walkFeet(distance, stride = 0.5, lift = 0.07) {
  const foot = off => { const c = distance / stride + off, q = c - Math.floor(c), h = stride / 4; if (q < 0.5) return [0, 0, h - q * 2 * (2 * h), 0]; const t = (q - 0.5) * 2; return [0, Math.sin(Math.PI * t) * lift, -h + 2 * h * t, Math.sin(Math.PI * t) * 0.45]; };
  return { footL: foot(0), footR: foot(0.5), shift: [0, -0.012 - 0.012 * Math.cos(distance / stride * 4 * Math.PI), 0] };
}
export { blend };
