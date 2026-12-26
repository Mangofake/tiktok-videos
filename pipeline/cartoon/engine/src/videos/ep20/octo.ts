// Episode 20 cast drawings in the Animalario house style (toon.ts Pen, plum INK, thick-thin outline away from the light,
// painted crescent toward the far side, deadpan lidded eyes, no blush, no catchlights). Every canvas keeps the ground
// (where the arms rest) at H - 25.
import { Pen, INK, mul, thickAngle } from "./toon";
import { sup } from "./animals";

type P2 = [number, number];
type C3 = [number, number, number];
const rad = (d: number) => (d * Math.PI) / 180;
const SH: C3 = [0.72, 0.62, 0.74];
const shape = (p: Pen, pts: P2[], col: string, light: number, R: number, ow = 10, sh: C3 = SH) => {
  p.shadedFill(pts, col, mul(col, sh), light, R, 0.45, 0.95, 1.3);
  p.inkRing(pts, ow, thickAngle(light), 0.45);
};

// ---------------- octopus (3/4 front). design 700 x 620, ground y = 595 ----------------
export type OctoMode = "idle" | "reach" | "swim" | "squeeze" | "wave" | "crawl";
export type OctoOpts = { mode?: OctoMode; phase?: number; light?: number; col?: string; eyes?: "lid" | "closed" | "wide" | "happy"; scars?: boolean; look?: number; spots?: boolean; reach?: number };
export const OCTO_W = 700, OCTO_H = 620;
export const INKY = "#e0663e", BLOTCHY = "#c9875a", BERMUDA = "#b9496e";

/** one tapered arm along a centre line; suckers on the left side of travel */
const arm = (p: Pen, c: P2[], w0: number, col: string, light: number, suck = true) => {
  const n = c.length, L: P2[] = [], R: P2[] = [];
  for (let i = 0; i < n; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
    const w = w0 * (1 - 0.82 * (i / (n - 1))) + 2;
    L.push([c[i][0] - (dy / l) * w, c[i][1] + (dx / l) * w]); R.push([c[i][0] + (dy / l) * w, c[i][1] - (dx / l) * w]);
  }
  const pts = [...L, ...R.reverse()];
  shape(p, pts, col, light, 60, 8);
  if (suck) for (let i = 2; i < n - 2; i += 2) { const [x, y] = L[i], w = w0 * (1 - 0.82 * (i / (n - 1))); p.ell(x * 0.6 + c[i][0] * 0.4, y * 0.6 + c[i][1] * 0.4, Math.max(3, w * 0.32), Math.max(3, w * 0.28), mul(col, [1.18, 1.2, 1.15]), 3); }
};
/** centre line from (x, y) heading at angle a0 (deg, 0 = right, 90 = down), turning by curl deg in total, ending in a curled tip */
const tent = (x: number, y: number, a0: number, len: number, curl: number, n = 16): P2[] => {
  const out: P2[] = []; let a = rad(a0), px = x, py = y;
  for (let i = 0; i < n; i++) {
    out.push([px, py]);
    const u = i / (n - 1), k = u < 0.7 ? 0.35 : 1.0 + 2.4 * (u - 0.7) / 0.3;
    a += (rad(curl) / n) * k; px += Math.cos(a) * (len / n); py += Math.sin(a) * (len / n);
  }
  return out;
};
export const octopus = (p: Pen, o: OctoOpts = {}) => {
  const { mode = "idle", phase = 0, light = rad(-120), col = INKY, eyes = "lid", scars = false, look = 0, spots = false, reach = 1 } = o;
  const wob = (i: number, k = 1) => Math.sin(phase * Math.PI * 2 + i * 1.3) * 10 * k;
  const sq = mode === "squeeze" ? 0.55 : 1, cx = 350, my = mode === "crawl" ? 300 : mode === "swim" ? 250 : 240;
  const armCol = mul(col, [0.96, 0.92, 0.94]), armFar = mul(col, [0.8, 0.74, 0.82]);
  const baseY = my + 120;
  // ---- arms behind the mantle (far ones darker) ----
  type ArmDef = [number, number, number, number, number]; // base dx, start angle, length, curl, width
  let defs: ArmDef[];
  if (mode === "swim") defs = [[-50, 112, 330, -20, 26], [-25, 106, 350, -12, 26], [25, 100, 350, 12, 26], [50, 94, 330, 20, 26], [-38, 116, 300, -28, 24], [-10, 108, 320, -8, 24], [10, 100, 320, 8, 24], [38, 92, 300, 28, 24]];
  else if (mode === "crawl") defs = [[-60, 170, 260, -60, 30], [-30, 140, 230, -50, 30], [30, 40, 230, 50, 30], [60, 10, 260, 60, 30], [-45, 120, 190, -70, 26], [-15, 100, 170, -60, 26], [15, 80, 170, 60, 26], [45, 60, 190, 70, 26]];
  else defs = [[-70, 150, 250, -80, 30], [-40, 120, 270, -70, 30], [40, 60, 270, 70, 30], [70, 30, 250, 80, 30], [-50, 110, 230, -90, 26], [-15, 95, 240, -60, 26], [15, 85, 240, 60, 26], [50, 70, 230, 90, 26]];
  if (mode === "squeeze") defs = defs.map(([dx, a, l, c, w]) => [dx * 0.4, 90 + (a - 90) * 0.25, l * 1.05, c * 0.4, w * 0.75]);
  defs.forEach(([dx, a, len, curl, w], i) => {
    const far = i >= 4, colA = far ? armFar : armCol;
    let aa = a + wob(i, mode === "swim" ? 0.4 : 1) * 0.6, cc = curl + wob(i + 4, 1.2);
    let ll = len;
    if (mode === "reach" && i === 3) { aa = -38; cc = 30; ll = 260 + 170 * reach; }
    if (mode === "wave" && i === 3) { aa = -70 + wob(9, 2.5); cc = 120; ll = 230; }
    const bx = cx + dx * sq, by = baseY + (far ? -18 : 0);
    arm(p, tent(bx, by, aa, ll, cc), w * (mode === "squeeze" ? 0.8 : 1), colA, light, !far);
  });
  // ---- mantle (head): big soft dome, tilted when swimming ----
  if (mode === "swim") p.rot = [rad(28), cx, my + 80];
  const mant = sup(cx, my - 40, 150 * sq, 170, 2.1, 0);
  shape(p, mant, col, light, 170, 11);
  p.clip(mant, () => { p.ell(cx - 40 * sq, my - 120, 46 * sq, 60, mul(col, [1.12, 1.1, 1.08]), 0); }); // soft highlight band
  p.inkRing(mant, 11, thickAngle(light), 0.45);
  if (spots) for (const [x, y, r] of [[-60, -90, 16], [30, -120, 12], [70, -40, 14], [-30, -20, 11], [10, -170, 10]] as [number, number, number][]) p.ell(cx + x * sq, my + y, r, r * 0.8, mul(col, [0.82, 0.78, 0.86]), 0);
  if (scars) { const sc = mul(col, [1.25, 1.18, 1.12]); p.stroke([[cx + 40 * sq, my - 150], [cx + 90 * sq, my - 95]], 6, sc); p.stroke([[cx - 95 * sq, my - 60], [cx - 50 * sq, my - 105]], 6, sc); p.stroke([[cx + 64 * sq, my - 140], [cx + 54 * sq, my - 116]], 4, sc); }
  // eyes on the lower mantle, with raised sockets
  const ey = my + 40, ex = 62 * sq;
  for (const s of [-1, 1]) {
    const x = cx + s * ex;
    p.ell(x, ey + 4, 40 * sq + 6, 34, mul(col, [1.06, 1.04, 1.0]), 8);
    if (eyes === "closed") p.arc(x, ey + 6, 18, 8, 20, 160, 6);
    else if (eyes === "happy") p.arc(x, ey + 14, 18, 12, 200, 340, 6);
    else if (eyes === "wide") { p.ell(x, ey, 22, 24, "#fff7e8", 6); p.ell(x + look * 8, ey + 2, 10, 12, INK, 0); }
    else { p.ell(x, ey + 2, 22, 18, "#fff7e8", 6); p.ell(x + look * 8, ey + 6, 12, 7, INK, 0); p.stroke([[x - 24, ey - 4], [x + 24, ey - 4]], 6); }
  }
  // siphon (little funnel on the side) + mouth line
  p.ell(cx + 120 * sq, ey + 30, 16, 12, mul(col, [0.9, 0.86, 0.9]), 7);
  p.rot = null;
};

// ---------------- lobster trap (side view). design 700 x 520, ground y = 495 ----------------
export const TRAP_W = 700, TRAP_H = 520;
export const trap = (p: Pen, o: { light?: number; open?: boolean } = {}) => {
  const { light = rad(-120) } = o;
  const wood = "#9a6a3e", net = "#3d4d52";
  // back frame, then mesh, then front frame
  const arch = (x0: number, x1: number, yTop: number): P2[] => { const out: P2[] = []; for (let i = 0; i <= 24; i++) { const t = Math.PI * (i / 24); out.push([x0 + (x1 - x0) * (1 - Math.cos(t)) / 2, 495 - (495 - yTop) * Math.sin(t)]); } return out; };
  for (let i = 0; i < 9; i++) { const x = 70 + i * 70; p.stroke([[x, 495], [x, 495 - 330 * Math.sin(Math.PI * (i + 0.5) / 9.4)]], 5, net); }
  for (let j = 1; j < 5; j++) p.stroke(arch(50 + j * 6, 650 - j * 6, 495 - j * 70).slice(2, -2), 5, net);
  p.line(arch(50, 650, 160), wood, 16); p.line([[40, 495], [660, 495]], wood, 22);
  for (const x of [50, 350, 650]) p.line([[x, 495], [x, x === 350 ? 160 : 470]], wood, 14);
  void light;
};

// ---------------- crab (front). design 360 x 260, ground y = 235 ----------------
export const CRAB_W = 360, CRAB_H = 260;
export const crab = (p: Pen, o: { light?: number; phase?: number } = {}) => {
  const { light = rad(-120), phase = 0 } = o; const c = "#d9472f";
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) p.line([[180 + s * 60, 170 + i * 12], [180 + s * (120 + i * 14), 200 + i * 10], [180 + s * (140 + i * 16), 235]], mul(c, [0.85, 0.8, 0.85]), 10);
  for (const s of [-1, 1]) { const ry = Math.sin(phase * 6 + s) * 8; p.line([[180 + s * 70, 150], [180 + s * 120, 110 + ry]], c, 14); shape(p, sup(180 + s * 135, 95 + ry, 34, 26, 2, s * 20), c, light, 30, 8); }
  shape(p, sup(180, 165, 100, 58, 2.2), c, light, 90, 9);
  for (const s of [-1, 1]) { p.stroke([[180 + s * 24, 120], [180 + s * 30, 92]], 6); p.ell(180 + s * 30, 86, 10, 10, "#fff7e8", 5); p.ell(180 + s * 31, 87, 4, 4, INK, 0); }
};

// ---------------- mop + bucket (cleaning). design 360 x 700, ground y = 675 ----------------
export const MOP_W = 360, MOP_H = 700;
export const mop = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o;
  p.line([[230, 40], [170, 560]], "#c8a46a", 14);
  shape(p, [[110, 560], [230, 560], [250, 640], [90, 640]], "#e9e4d6", light, 60, 8);
  shape(p, [[30, 520], [150, 520], [140, 675], [40, 675]], "#3f7ac0", light, 80, 9);
  p.arc(90, 520, 62, 40, 200, 340, 6);
};

// ---------------- floor drain grate (top view, for flat fx). 300 x 300 ----------------
export const drain = (p: Pen) => {
  p.ell(150, 150, 140, 140, "#8d96a0", 10); p.ell(150, 150, 110, 110, "#141a22", 8);
  for (let i = -2; i <= 2; i++) p.stroke([[150 + i * 36, 54], [150 + i * 36, 246]], 10, "#8d96a0");
};
/** wet trail (top view): blotches along x. 900 x 200 */
export const trail = (p: Pen, k = 1) => {
  for (let i = 0; i < 9 * k; i++) p.ell(60 + i * 92, 100 + Math.sin(i * 1.7) * 26, 46, 24, "rgba(120,160,200,0.55)", 0);
};
/** sun-ray shaft for underwater shots (soft card). 200 x 800 */
export const ray = (p: Pen) => {
  const g = p.g, gr = g.createLinearGradient(0, 0, 0, 800);
  gr.addColorStop(0, "rgba(220,250,255,0.55)"); gr.addColorStop(1, "rgba(220,250,255,0)");
  g.fillStyle = gr; g.beginPath(); g.moveTo(70, 0); g.lineTo(130, 0); g.lineTo(200, 800); g.lineTo(0, 800); g.closePath(); g.fill();
};
/** kelp frond (soft sway). 260 x 1000, ground y = 975 */
export const KELP_W = 260, KELP_H = 1000;
export const kelp = (p: Pen, o: { phase?: number; light?: number } = {}) => {
  const { phase = 0, light = rad(-120) } = o;
  const c: P2[] = []; for (let i = 0; i <= 20; i++) { const u = i / 20; c.push([130 + Math.sin(phase * Math.PI * 2 + u * 4) * 40 * u, 975 - u * 930]); }
  const L: P2[] = [], R: P2[] = [];
  c.forEach(([x, y], i) => { const w = 22 * (1 - 0.6 * (i / 20)) + 8; L.push([x - w, y]); R.push([x + w, y]); });
  shape(p, [...L, ...R.reverse()], "#4f9a4a", light, 60, 8);
  for (let i = 3; i < 20; i += 4) { const [x, y] = c[i]; shape(p, sup(x + (i % 8 ? 40 : -40), y, 34, 16, 2, i % 8 ? 25 : -25), "#5fb05a", light, 30, 6); }
};
