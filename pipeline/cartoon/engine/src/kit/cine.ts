// Cinematography kit for cartoon episodes (shared by every episode). Applied ON TOP of an episode's camAt():
//   camAt(id, f) -> enhance(cam, f, shot.a, shot.b, MOVES[id])
// Moves (all smootherstep-eased, deterministic):
//   crane   : establishing drone shot: starts `crane` x higher/farther and descends onto the framing in the first 70% of the shot
//   sweep   : orbit the look point by `sweep` degrees across the shot (reveals depth / parallax)
//   low     : hero angle: camera dropped to just above the ground, looking slightly up
//   vertigo : dolly zoom: camera pulls back by factor `vertigo` while the FOV narrows so the subject keeps its size
//   shake   : hand-held tension (amplitude in degrees), smooth noise, not random jitter
//   whipOut / whipIn : whip-pan transition across the cut (+1 right, -1 left); the blur comes from whipBlur(f)
//   roll    : dutch angle in degrees (eased in over 20 f)
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export type Move = { crane?: number; sweep?: number; low?: boolean; vertigo?: number; shake?: number; whipOut?: number; whipIn?: number; roll?: number };

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const WHIP_N = 6;

const rotY = (p: V3, c: V3, a: number): V3 => {
  const dx = p[0] - c[0], dz = p[2] - c[2], s = Math.sin(a), co = Math.cos(a);
  return [c[0] + dx * co - dz * s, p[1], c[2] + dx * s + dz * co];
};
const noise = (t: number, seed: number) => Math.sin(t * 1.7 + seed) * 0.6 + Math.sin(t * 3.1 + seed * 2.3) * 0.3 + Math.sin(t * 5.3 + seed * 0.7) * 0.1;

export function enhance(c: Cam, f: number, a: number, b: number, m: Move | undefined, fps = 30): Cam {
  if (!m) return c;
  let pos = [...c.pos] as V3, look = [...c.look] as V3, fov = c.fov, roll = c.roll;
  const u = (f - a) / Math.max(1, b - a);
  if (m.crane) {                                     // start high & far, land on the framing
    const k = 1 - glide(u / 0.7);
    const d: V3 = [pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]];
    const s = 1 + (m.crane - 1) * k;
    pos = [look[0] + d[0] * s, look[1] + d[1] * s + Math.hypot(d[0], d[2]) * 0.35 * k * (m.crane - 1), look[2] + d[2] * s];
  }
  if (m.sweep) pos = rotY(pos, look, (glide(u) - 0.5) * (m.sweep * Math.PI) / 180);
  if (m.low) { const dy = pos[1] - look[1]; pos = [pos[0], look[1] - 0.18 + Math.min(0, dy) * 0.2, pos[2]]; look = [look[0], look[1] + 0.12, look[2]]; }
  if (m.vertigo) {
    const k = glide(u), s = 1 + (m.vertigo - 1) * k;
    const d: V3 = [pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]];
    const t0 = Math.tan((fov * Math.PI) / 360);
    pos = [look[0] + d[0] * s, look[1] + d[1] * s, look[2] + d[2] * s];
    fov = (Math.atan(t0 / s) * 360) / Math.PI;
  }
  if (m.roll) roll += ((m.roll * Math.PI) / 180) * glide((f - a) / 20);
  if (m.shake) {
    const t = f / fps, A = (m.shake * Math.PI) / 180;
    const yaw = noise(t * 2.2, 1.3) * A, pitch = noise(t * 2.2, 7.1) * A * 0.7;
    look = rotY(look, pos, yaw); look = [look[0], look[1] + pitch * Math.hypot(look[0] - pos[0], look[2] - pos[2]), look[2]];
    roll += noise(t * 1.6, 4.2) * A * 0.4;
  }
  // whip pans: yaw the view fast around the camera across the cut
  const yawAt = (k: number, dir: number) => dir * (Math.PI / 180) * 70 * k;
  if (m.whipOut && f >= b - WHIP_N) look = rotY(look, pos, yawAt(glide((f - (b - WHIP_N)) / WHIP_N) ** 1.5, m.whipOut));
  if (m.whipIn && f < a + WHIP_N) look = rotY(look, pos, yawAt(1 - glide((f - a) / WHIP_N), -m.whipIn));
  return { pos, look, fov, roll };
}

/** 0..1 motion-blur strength for whip pans at frame f (for the CSS/SVG blur on the canvas layer). */
export function whipBlur(f: number, shots: { a: number; b: number; id: number }[], moves: Record<number, Move>): number {
  for (const s of shots) {
    const m = moves[s.id]; if (!m) continue;
    if (m.whipOut && f >= s.b - WHIP_N && f < s.b) return Math.sin(((f - (s.b - WHIP_N)) / WHIP_N) * Math.PI * 0.5 + Math.PI * 0.5 * 0) * 1;
    if (m.whipIn && f >= s.a && f < s.a + WHIP_N) return 1 - (f - s.a) / WHIP_N;
  }
  return 0;
}
