// Poses are written as where the hands go, so they work for long arms and short arms alike.
// hand: [out, up, forward] in arm lengths from the shoulder. elbow: which way it points. wrist: [twist, swing, bend] in radians.
// curl: fingers then thumb, 0 = straight, 1 = fist. chest, hips, head: [nod forward, turn to their left, lean] in radians. shift: move the hips (metres).
export const REST = {
  shift: [0, 0, 0], hips: [0, 0, 0], chest: [0, 0, 0], head: [0, 0, 0],
  handL: [0.36, -0.86, 0.14], handR: [0.36, -0.86, 0.14], elbowL: [0.7, -0.2, -0.8], elbowR: [0.7, -0.2, -0.8],
  wristL: [0, 0, 0], wristR: [0, 0, 0], curlL: [0.3, 0.35, 0.4, 0.2], curlR: [0.3, 0.35, 0.4, 0.2], footL: [0, 0, 0, 0], footR: [0, 0, 0, 0],
};
const FIST = [1, 1, 1, 0.9], FLAT = [0, 0.02, 0.06, 0], POINT = [0, 1, 1, 0.8], SOFT = [0.15, 0.25, 0.35, 0.1];
export const POSES = {
  rest: {},
  // both hands talk, palms half up: the workhorse for a host
  explain: { handL: [0.42, -0.42, 0.66], handR: [0.42, -0.5, 0.6], wristL: [-1.2, 0, 0.2], wristR: [-1.0, 0, 0.2], curlL: SOFT, curlR: SOFT, chest: [0.04, 0.06, 0] },
  offer: { handL: [0.5, -0.3, 0.72], handR: [0.5, -0.3, 0.72], wristL: [-2.5, 0, 0.1], wristR: [-2.5, 0, 0.1], curlL: SOFT, curlR: SOFT, chest: [0.08, 0, 0], head: [-0.05, 0, 0.06] },
  // wave: palm to camera, u makes it move
  wave: u => ({ handR: [0.80 + 0.12 * Math.sin(u * 11), 0.46, 0.3], elbowR: [1, -1, 0], wristR: [-1.5, 0, -0.18 * Math.sin(u * 11 - 0.6)], curlR: FLAT, chest: [0, 0, 0.05], head: [0, 0, -0.08] }),
  point: { handR: [0.12, 0.04, 0.98], elbowR: [1, -0.6, 0], curlR: POINT, chest: [0.06, 0.2, 0], head: [0.03, -0.12, 0] },
  up: { handR: [0.42, 0.42, 0.55], elbowR: [0.8, -1, 0], wristR: [-1.2, 0, 0], curlR: POINT, head: [-0.06, 0, 0.05] },
  think: { handR: [-0.12, 0.22, 0.66], elbowR: [0.6, -1, 0.2], wristR: [-0.5, 0, 0], curlR: [0.35, 0.9, 0.95, 0.2], handL: [-0.12, -0.52, 0.5], elbowL: [1, -0.4, 0], curlL: SOFT, chest: [0.02, -0.08, 0.04], head: [-0.06, 0.16, 0.1] },
  cheer: { handL: [0.62, 0.78, 0.12], handR: [0.62, 0.78, 0.12], elbowL: [1, -0.4, 0], elbowR: [1, -0.4, 0], curlL: FIST, curlR: FIST, chest: [-0.12, 0, 0], head: [-0.12, 0, 0] },
  shrug: { handL: [0.72, -0.2, 0.5], handR: [0.72, -0.2, 0.5], elbowL: [0.2, -1, -0.2], elbowR: [0.2, -1, -0.2], wristL: [-2.5, 0, 0.2], wristR: [-2.5, 0, 0.2], curlL: SOFT, curlR: SOFT, head: [0.02, 0, 0.16] },
  heart: { handR: [-0.42, -0.22, 0.52], elbowR: [1, -0.5, 0.2], curlR: SOFT, chest: [0.05, 0, 0], head: [0.08, 0, 0.1] },
  hipsHands: { handL: [0.22, -0.72, 0.12], handR: [0.22, -0.72, 0.12], elbowL: [1, 0, -0.1], elbowR: [1, 0, -0.1], curlL: FIST, curlR: FIST, chest: [-0.08, 0, 0] },
  brace: { handL: [0.34, -0.04, 0.6], handR: [0.34, -0.04, 0.6], elbowL: [1, -0.7, 0], elbowR: [1, -0.7, 0], wristL: [-0.6, 0, 0.5], wristR: [-0.6, 0, 0.5], curlL: FLAT, curlR: FLAT, chest: [-0.16, 0, 0], head: [0.06, 0, 0], shift: [0, -0.03, -0.03] },
  lean: { handL: [0.3, -0.7, 0.35], handR: [0.3, -0.7, 0.35], chest: [0.26, 0, 0], head: [-0.16, 0, 0.05], shift: [0, -0.015, 0.02] },
  slump: { handL: [0.16, -0.92, 0.24], handR: [0.16, -0.92, 0.24], chest: [0.24, 0, 0], head: [0.10, 0, 0.05], shift: [0, -0.02, 0], curlL: SOFT, curlR: SOFT },
};
// name, { ...numbers }, function of time, or a list of those laid over each other: ['explain', { head: [0, 0.3, 0] }]
export function readPose(p, u) {
  let o = { ...REST };
  for (let q of Array.isArray(p) ? p : [p]) {
    if (typeof q === 'string') { if (!(q in POSES)) throw new Error(`No pose called "${q}". Poses: ${Object.keys(POSES).join(', ')}`); q = POSES[q]; }
    if (typeof q === 'function') q = q(u);
    for (const n in q) if (!(n in REST)) throw new Error(`Unknown pose part "${n}". Parts: ${Object.keys(REST).join(', ')}`);
    o = { ...o, ...q };
  }
  return o;
}
