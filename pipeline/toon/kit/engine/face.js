// THE FACES. The face is a drawing, and the drawing is a list of numbers. Any mood can blend into any other,
// and the lip sync only ever touches the mouth, so a character can be terrified AND talking.
// Canvas units: -100..100 across the face, y down. A new character changes FACE_STYLE, not this code.
export const FACE = { // neutral
  lid: 0,        // upper lid: 0 open, 1 shut
  squint: 0,     // lower lid pushed up by a real smile: 1 = happy closed arc
  wide: 1,       // eye height
  pupil: 1,      // small = shock, big = love
  look: [0, 0],  // where the eyes point, -1..1, right and down
  brow: 0,       // height
  tilt: 0,       // + angry (inner end down), - worried (inner end up)
  skew: 0,       // one brow higher: doubt, mischief
  smile: 0.4,    // corners of the mouth, -1..1
  open: 0, width: 1, teeth: 0,
  wobble: 0,     // trembling lower lip
  blush: 0.6, tear: 0,
};
export const MOODS = {
  neutral: {}, warm: { smile: 0.8, squint: 0.25, brow: 0.15 }, happy: { smile: 1, open: 0.4, squint: 0.3, brow: 0.4 }, joy: { smile: 1, open: 0.85, squint: 1, brow: 0.6, blush: 1 },
  excited: { smile: 1, open: 0.7, wide: 1.12, pupil: 1.15, brow: 0.7, blush: 1 }, worried: { smile: -0.35, tilt: -0.8, brow: 0.35, width: 0.8, pupil: 0.85, look: [0.25, 0.1] },
  scared: { smile: -0.8, open: 0.5, tilt: -1.1, brow: 0.7, wide: 1.15, pupil: 0.55, wobble: 1, blush: 0 }, shocked: { smile: -0.2, open: 0.8, width: 0.55, brow: 1, wide: 1.2, pupil: 0.5, blush: 0 },
  strain: { smile: -0.5, open: 0.4, teeth: 1, width: 1.1, tilt: 0.7, squint: 0.45, lid: 0.2, brow: -0.2, blush: 1 }, angry: { smile: -0.6, tilt: 1.1, lid: 0.25, brow: -0.25 },
  sad: { smile: -0.7, tilt: -1, lid: 0.28, look: [0, 0.5], width: 0.8 }, cry: { smile: -0.9, open: 0.5, tilt: -1.2, squint: 0.4, tear: 1, wobble: 1 },
  think: { smile: 0.05, width: 0.6, look: [0.7, -0.7], skew: 1, brow: 0.3 }, smug: { smile: 0.8, lid: 0.42, skew: 0.8, tilt: 0.3, look: [0.4, 0] }, sleepy: { lid: 0.62, smile: 0.2, brow: -0.1, tilt: -0.3 }, shut: { lid: 1, smile: 0.5 },
};
export const FACE_STYLE = { ink: '#2a1a2e', white: '#fffdf6', iris: '#7a4a2a', pupil: '#24141f', brow: '#3a2436', blush: '#ff8f7a', mouth: '#7a1f35', tongue: '#f0787c', eyeX: 39, eyeY: -12, eyeW: 21, eyeH: 29, mouthY: 40, mouthW: 27, noseY: null };

export const readFace = m => { const { mood, ...rest } = typeof m === 'string' ? { mood: m } : m; if (mood && !(mood in MOODS)) throw new Error(`No mood called "${mood}". Moods: ${Object.keys(MOODS).join(', ')}`); return { ...FACE, ...MOODS[mood], ...rest }; };

export function drawFace(ctx, face, style = {}) {
  const f = { ...FACE, ...face }, s = { ...FACE_STYLE, ...style }, size = ctx.canvas.width, k = size / 200;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, size, size); ctx.setTransform(k, 0, 0, k, size / 2, size / 2); ctx.lineCap = ctx.lineJoin = 'round';
  const line = (w, c = s.ink) => { ctx.lineWidth = w; ctx.strokeStyle = c; ctx.stroke(); };

  for (const side of [-1, 1]) {
    ctx.save(); ctx.translate(side * s.eyeX, s.eyeY);
    const W = s.eyeW, H = s.eyeH * f.wide, inner = -side; // inner = towards the nose
    if (f.squint > 0.88) { ctx.beginPath(); ctx.moveTo(-W, 6); ctx.quadraticCurveTo(0, -H * 0.95, W, 6); line(5); }
    else if (f.lid > 0.9) { ctx.beginPath(); ctx.moveTo(-W, 4); ctx.quadraticCurveTo(0, H * 0.5, W, 4); line(5); }
    else {
      const eye = new Path2D(); eye.ellipse(0, 0, W, H, 0, 0, 7);
      const top = -H + f.lid * H * 2, slope = inner * f.tilt * 7 * (f.lid > 0.05 || f.tilt > 0.5 ? 1 : 0), low = H - f.squint * H * 0.75;
      const drop = Math.max(0, f.tilt) * 5, lidL = top - slope + drop, lidR = top + slope + drop; // upper lid line, left and right end
      ctx.save(); ctx.beginPath(); ctx.moveTo(-W - 9, lidL); ctx.lineTo(W + 9, lidR); ctx.lineTo(W + 9, low + 8); ctx.quadraticCurveTo(0, low - 6 - f.squint * 22, -W - 9, low + 8); ctx.closePath(); ctx.clip();
      ctx.fillStyle = s.white; ctx.fill(eye); ctx.save(); ctx.clip(eye);
      const px = f.look[0] * W * 0.42 - side * 2, py = f.look[1] * H * 0.4 + 1, r = W * 0.76 * f.pupil;
      ctx.beginPath(); ctx.ellipse(px, py, r, r * 1.18, 0, 0, 7); ctx.fillStyle = s.iris; ctx.fill();
      ctx.beginPath(); ctx.ellipse(px, py - r * 0.1, r * 0.76, r * 0.92, 0, 0, 7); ctx.fillStyle = s.pupil; ctx.fill();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(px - r * 0.34, py - r * 0.48, r * 0.32, r * 0.38, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(px + r * 0.36, py + r * 0.5, r * 0.15, r * 0.17, 0, 0, 7); ctx.fill();
      ctx.restore(); ctx.lineWidth = 3.4; ctx.strokeStyle = s.ink; ctx.stroke(eye); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.rect(-W - 9, -H - 9, 2 * W + 18, 2 * H + 18); ctx.clip(); ctx.save(); ctx.clip(eye); // lids: a line where they cut the eye
      if (f.lid > 0.05 || f.tilt > 0.5) { ctx.beginPath(); ctx.moveTo(-W - 9, lidL); ctx.lineTo(W + 9, lidR); line(5.5); }
      if (f.squint > 0.05) { ctx.beginPath(); ctx.moveTo(-W - 9, low + 8); ctx.quadraticCurveTo(0, low - 6 - f.squint * 22, W + 9, low + 8); line(4); }
      ctx.restore(); ctx.restore();
      if (f.lid < 0.5) { ctx.beginPath(); ctx.ellipse(0, 0, W, H, 0, Math.PI * 1.13, Math.PI * 1.87); ctx.save(); ctx.beginPath(); ctx.moveTo(-W - 9, lidL); ctx.lineTo(W + 9, lidR); ctx.lineTo(W + 9, H); ctx.lineTo(-W - 9, H); ctx.clip(); ctx.beginPath(); ctx.ellipse(0, 0, W, H, 0, Math.PI * 1.13, Math.PI * 1.87); line(6); ctx.restore(); }
    }
    if (f.tear) { ctx.fillStyle = '#9fe0ff'; ctx.beginPath(); ctx.ellipse(side * W * 0.5, H + 6, 6 * f.tear, 9 * f.tear, 0, 0, 7); ctx.fill(); line(2.6); }
    ctx.save(); ctx.translate(0, -s.eyeH - 13 - f.brow * 10 - (side > 0 ? f.skew * 7 : 0)); ctx.rotate(-inner * -f.tilt * 0.3); ctx.beginPath(); ctx.moveTo(-15, 3); ctx.quadraticCurveTo(0, -5, 15, 3); line(6.5, s.brow); ctx.restore();
    if (f.blush) { ctx.fillStyle = s.blush; ctx.beginPath(); ctx.ellipse(side * 19, s.eyeH + 11, 13 * Math.sqrt(f.blush), 7.5 * Math.sqrt(f.blush), 0, 0, 7); ctx.fill(); }
    ctx.restore();
  }

  const W = s.mouthW * f.width, y = s.mouthY, corner = -f.smile * 7, mid = f.smile * 6;
  if (f.open < 0.07) { ctx.beginPath(); ctx.moveTo(-W, y + corner); ctx.bezierCurveTo(-W * 0.4, y + mid + f.wobble * 5, W * 0.4, y + mid - f.wobble * 5, W, y + corner - f.skew * 4); line(4.6); return; }
  const bottom = y + Math.max(mid, -1) + f.open * 34, up = y + mid * 0.35 - (f.smile < 0 ? 5 + f.open * 14 : 0), M = new Path2D();
  M.moveTo(-W, y + corner); M.quadraticCurveTo(0, up, W, y + corner);
  M.bezierCurveTo(W * 1.02, y + f.open * 22, W * 0.6, bottom, 0, bottom - f.wobble * 5); M.bezierCurveTo(-W * 0.6, bottom, -W * 1.02, y + f.open * 22, -W, y + corner); M.closePath();
  ctx.fillStyle = s.mouth; ctx.fill(M); ctx.save(); ctx.clip(M);
  ctx.fillStyle = s.tongue; ctx.beginPath(); ctx.ellipse(0, bottom + 3, W * 0.68, 6 + f.open * 11, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#fff'; ctx.fillRect(-W - 4, y - 30, 2 * W + 8, 30 + (up - y) * 0.5 + corner * 0.3 + 4 + f.open * 4 + f.teeth * 50);
  if (f.teeth > 0.7) { ctx.beginPath(); ctx.moveTo(-W, (y + corner + bottom) / 2); ctx.lineTo(W, (y + corner + bottom) / 2); for (let i = -2; i <= 2; i++) { ctx.moveTo(i * W * 0.36, y - 20); ctx.lineTo(i * W * 0.36, bottom + 4); } line(2.2); }
  ctx.restore(); ctx.lineWidth = 4.2; ctx.strokeStyle = s.ink; ctx.stroke(M);
}
