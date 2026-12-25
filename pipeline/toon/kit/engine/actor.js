// THE ACTING. An actor gets a list of cues and works out one exact pose and face for any moment u.
// cue = { at, pose, face, ease, move: [x, y, z], turn, take, ...anything else goes to the character as an extra (heat, glow, ...) }
import { clamp, mix, smooth, overshoot, hash, blend } from './num.js';
import { readPose } from './poses.js';
import { readFace } from './face.js';
import { mouthAt } from './lips.js';
import { walkFeet } from './rig.js';

export function makeActor(character, cues, { words = [], loud = () => 0, at = [0, 0, 0], turn = 0, seed = 1, life = true } = {}) {
  cues = cues.map(c => ({ ...c })).sort((a, b) => a.at - b.at);
  for (const c of cues) if (!Number.isFinite(c.at)) throw new Error(`A cue for ${character.name} has no time: ${JSON.stringify(c)}`);
  const KEYS = new Set(['at', 'pose', 'face', 'ease', 'move', 'turn', 'take']), pick = key => cues.filter(c => c[key] !== undefined);
  const poses = pick('pose'), faces = pick('face'), moves = pick('move'), turns = pick('turn'), extras = [...new Set(cues.flatMap(c => Object.keys(c).filter(k => !KEYS.has(k))))];
  // value of a track at u: blends out of the previous cue into the current one
  const track = (list, read, first, u, time, curve) => { let v = first; for (const c of list) { if (u < c.at) break; v = blend(v, read(c), curve(clamp((u - c.at) / (c.ease ?? time)))); } return v; };
  const blinkAt = i => i * 3.1 + 1.2 + hash(i + seed * 31) * 1.7; // when blink i starts

  return function act(u) {
    const p = track(poses, c => readPose(c.pose, u), readPose('rest', u), u, 0.42, x => overshoot(x)), f = track(faces, c => readFace(c.face), readFace('neutral'), u, 0.2, x => smooth(0, 1, x)), e = loud(u);
    // where they stand; a move walks there without sliding
    let pos = [...at], ry = turn;
    for (const c of turns) if (u >= c.at) ry = mix(ry, c.turn, smooth(0, 1, (u - c.at) / (c.ease ?? 0.5)));
    for (const c of moves) {
      if (u < c.at) break;
      const d = c.move.map((v, i) => v - pos[i]), dist = Math.hypot(d[0], d[2]), T = c.take ?? Math.max(0.6, dist / 0.7), k = clamp((u - c.at) / T);
      if (k < 1) { const w = walkFeet(k * dist, 0.34), on = smooth(0, 0.12, k) * (1 - smooth(0.88, 1, k)), go = Math.atan2(d[0], d[2]); ry = mix(ry, go, on); for (const n in w) p[n] = p[n].map((v, i) => v + w[n][i] * on); }
      pos = pos.map((v, i) => v + d[i] * k);
    }
    // life: breath, a nod with the voice, small eye darts, blinks
    if (life) {
      const breath = Math.sin(u * 1.9 + seed); p.chest = [p.chest[0] + 0.012 * breath, p.chest[1], p.chest[2] + 0.012 * Math.sin(u * 0.8 + seed)]; p.shift = [p.shift[0], p.shift[1] + 0.002 * breath, p.shift[2]];
      p.head = [p.head[0] + 0.07 * e * Math.sin(u * 7.3 + seed), p.head[1] + 0.03 * Math.sin(u * 0.9 + seed * 2), p.head[2] + 0.02 * Math.sin(u * 1.3 + seed)];
      const dart = Math.floor(u / 0.85 + hash(seed)); f.look = [f.look[0] + (hash(dart + seed) - 0.5) * 0.14, f.look[1] + (hash(dart * 3 + seed) - 0.5) * 0.08];
      const b0 = Math.floor((u - 1.2) / 3.1); for (const i of [b0 - 1, b0]) { const t = (u - blinkAt(i)) / 0.17; if (i >= 0 && t > 0 && t < 1 && f.squint < 0.6) f.lid = Math.max(f.lid, Math.sin(Math.PI * t) > 0.55 ? 1 : 0.5); }
    }
    // the voice takes the mouth, the mood keeps everything else
    const m = mouthAt(words, u, e); if (m) { f.open = m.open; f.width = m.width; f.teeth = m.teeth; }
    character.rig.root.position.set(...pos); character.rig.root.rotation.y = ry; character.rig.pose(p); character.face(f);
    const x = {}; for (const n of extras) x[n] = track(cues.filter(c => c[n] !== undefined), c => c[n], 0, u, 0.5, q => smooth(0, 1, q));
    character.update?.(u, x);
    return { pose: p, face: f, extras: x, position: pos };
  };
}
