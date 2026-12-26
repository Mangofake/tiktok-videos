// Animalario animals in the toon.ts construction (same Pen, same plum INK, thick-thin outline weighted away from the
// light, soft painted crescent toward the far side, deadpan lidded eyes, no blush, no catchlights). Side views face
// +x (screen right); the card is mirrored for the other direction. Every design canvas keeps the ground at H - 25.
import { Pen, INK, mul, thickAngle } from "./toon";

type P2 = [number, number];
type C3 = [number, number, number];
const rad = (d: number) => (d * Math.PI) / 180;
const SH_FUR: C3 = [0.74, 0.68, 0.74];
const SH_PALE: C3 = [0.8, 0.78, 0.86];

/** superellipse contour (n = squareness), rotated by rot degrees; clockwise on screen */
export const sup = (cx: number, cy: number, a: number, b: number, n = 2.2, rot = 0, N = 64): P2[] => {
  const r = rad(rot), out: P2[] = [];
  for (let i = 0; i < N; i++) {
    const t = (i / N) * Math.PI * 2, c = Math.cos(t), s = Math.sin(t);
    const x = a * Math.sign(c) * Math.abs(c) ** (2 / n), y = b * Math.sign(s) * Math.abs(s) ** (2 / n);
    out.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]);
  }
  return out;
};
/** a shape in the house style: crescent fill + thick-thin plum ring */
const shape = (p: Pen, pts: P2[], col: string, light: number, R: number, ow = 10, sh: C3 = SH_FUR) => {
  p.shadedFill(pts, col, mul(col, sh), light, R, 0.45, 0.95, 1.3);
  p.inkRing(pts, ow, thickAngle(light), 0.45);
};
const lidEye = (p: Pen, x: number, y: number, s: number, closed = false, wide = false) => {
  if (closed) { p.arc(x, y + 2 * s, 8 * s, 4 * s, 20, 160, 3.8 * s); return; }
  if (wide) { p.ell(x, y, 6 * s, 7.5 * s, INK, 0); return; }
  p.ell(x, y - s, 7 * s, 6 * s, INK, 0, 0, 180); p.stroke([[x - 9 * s, y - s], [x + 9 * s, y - s]], 3.8 * s); // deadpan lid
};

// ---------------- capybara (side, facing right). design 900 x 560, ground y = 535 ----------------
export type CapyMode = "stand" | "walk" | "graze" | "lie" | "swim" | "chew" | "teeth" | "nose";
export type CapyOpts = { mode?: CapyMode; phase?: number; light?: number; eyes?: "lid" | "closed" | "wide"; mouth?: number; young?: boolean; wet?: boolean };
export const CAPY_W = 900, CAPY_H = 560;
const FUR = "#b2774a", FUR_D = "#8c5a36", BELLY = "#c69466", NOSE = "#5b3a2a", EAR_IN = "#7a4a35", TOOTH = "#f1e2b0";
export const capybara = (p: Pen, o: CapyOpts = {}) => {
  const { mode = "stand", phase = 0, light = rad(-120), eyes = "lid", mouth = 0, wet = false } = o;
  const fur = wet ? mul(FUR, [0.78, 0.74, 0.76]) : FUR;
  const lie = mode === "lie", swim = mode === "swim" || mode === "nose", graze = mode === "graze";
  const dy = lie ? 62 : 0, ow = 11;
  const by = 352 + dy;
  // far legs first (darker), then body, near legs
  const legs = (far: boolean) => {
    if (lie || swim) return;
    const sw = mode === "walk" ? Math.sin(phase * Math.PI * 2) : 0;
    const xs = far ? [262, 548] : [212, 508], col = far ? mul(FUR_D, [0.85, 0.85, 0.9]) : FUR_D;
    xs.forEach((x0, i) => {
      const s = (i === 0 ? 1 : -1) * (far ? -1 : 1) * sw * 22, top = by + 92, foot = 535;
      const pts = sup(x0 + s * 0.4, (top + foot) / 2 - 6, 26, (foot - top) / 2 + 4, 2.6);
      shape(p, pts, col, light, 30, 8);
      p.ell(x0 + s + 10, foot - 6, 34, 12, mul(col, [0.8, 0.8, 0.85]), 7);
    });
  };
  legs(true);
  // body: boxy barrel, rump high, no tail
  const body = sup(370, by, 262, 150, 2.5, -3);
  shape(p, body, fur, light, 260, ow);
  p.clip(body, () => { p.ell(390, by + 150, 240, 70, mul(BELLY, [1, 1, 1]), 0); }); // pale belly band
  p.inkRing(body, ow, thickAngle(light), 0.45);
  legs(false);
  // fur strokes
  for (const [x, y] of [[250, by - 60], [330, by - 95], [430, by - 70], [300, by + 10], [470, by - 10]] as P2[]) p.arc(x, y, 26, 10, 200, 330, 4, mul(fur, [0.78, 0.74, 0.78]));
  // head: big blunt block with the eyes, ears and nostrils on top (+ neck tilt for grazing)
  const tilt = graze ? 34 : mode === "nose" ? -12 : mode === "teeth" ? -6 : 0;
  p.rot = [rad(tilt), 590, by - 30];
  const hx = 652, hy = by - 62 + (lie ? 8 : 0);
  const head = sup(hx, hy, 132, 92, 2.6, -8);
  shape(p, head, fur, light, 130, ow);
  // ear (small, round, on top)
  p.ell(hx - 72, hy - 92, 24, 28, fur, 9); p.ell(hx - 72, hy - 90, 11, 15, EAR_IN, 0);
  // eye high on the head
  lidEye(p, hx - 2, hy - 44, 1.5, eyes === "closed", eyes === "wide");
  // snout: nostril on top, mouth line
  p.ell(hx + 106, hy - 30, 10, 6, NOSE, 0, 0, 360, -20);
  const open = mode === "teeth" ? 1 : Math.max(0, Math.min(1, mouth));
  if (open > 0.05) {
    p.poly([[hx + 56, hy + 40], [hx + 128, hy + 24], [hx + 124, hy + 44 + 44 * open], [hx + 62, hy + 48 + 34 * open]], "#4a1e22", 7);
    if (mode === "teeth") { p.poly([[hx + 88, hy + 26], [hx + 130, hy + 18], [hx + 128, hy + 96], [hx + 90, hy + 100]], TOOTH, 7); p.stroke([[hx + 109, hy + 22], [hx + 109, hy + 98]], 5); }
  } else p.stroke([[hx + 70, hy + 48], [hx + 118, hy + 40]], 5);
  if (mode === "chew") p.ell(hx + 20, hy + 34, 36, 22, mul(fur, [1.05, 1.0, 0.98]), 7); // round cheek (food coming back up)
  p.rot = null;
  if (wet) for (const [x, y] of [[300, by - 120], [520, by - 108]] as P2[]) p.ell(x, y, 6, 9, "#cfeaff", 3);
};

// ---------------- jaguar (side, crouched stalk, facing right). design 1100 x 620, ground y = 595 ----------------
export const JAG_W = 1100, JAG_H = 620;
export const jaguar = (p: Pen, o: { light?: number; crouch?: number; eyes?: "lid" | "wide"; phase?: number } = {}) => {
  const { light = rad(-120), crouch = 0.4, eyes = "lid", phase = 0 } = o;
  const col = "#e0a03a", dark = "#3a2618", by = 330 + 70 * crouch;
  const sw = Math.sin(phase * Math.PI * 2) * 18;
  for (const [x, s] of [[330, 1], [700, -1]] as [number, number][]) shape(p, sup(x + s * sw * 0.3 + 25, (by + 80 + 595) / 2, 30, (595 - by - 80) / 2 + 6, 2.4), mul(col, [0.8, 0.78, 0.8]), light, 40, 8);
  // tail
  p.line([[200, by - 20], [110, by - 70], [70, by - 150], [100, by - 190]], col, 34);
  const body = sup(520, by, 330, 125, 2.3, -2);
  shape(p, body, col, light, 330, 11);
  p.clip(body, () => {
    for (let i = 0; i < 26; i++) { const x = 250 + (i * 97) % 560, y = by - 90 + ((i * 53) % 170); p.arc(x, y, 22, 18, 0, 300, 7, dark); p.dot(x + 2, y + 2, 5, dark); }
    p.ell(520, by + 115, 300, 40, "#f3dcae", 0);
  });
  p.inkRing(body, 11, thickAngle(light), 0.45);
  for (const [x, s] of [[300, -1], [740, 1]] as [number, number][]) shape(p, sup(x + s * sw * 0.3, (by + 80 + 595) / 2, 32, (595 - by - 80) / 2 + 6, 2.4), col, light, 40, 8);
  // head
  const hx = 860, hy = by - 50 - 30 * crouch;
  const head = sup(hx, hy, 100, 82, 2.1, 0);
  shape(p, head, col, light, 100, 11);
  p.ell(hx - 40, hy - 78, 24, 22, col, 9); p.ell(hx + 34, hy - 80, 22, 20, col, 9);
  for (const [x, y] of [[hx - 30, hy - 30], [hx + 10, hy - 42], [hx + 40, hy - 20], [hx - 50, hy + 10]] as P2[]) p.dot(x, y, 7, dark);
  p.ell(hx + 60, hy + 34, 40, 26, "#f3dcae", 6);
  p.ell(hx + 84, hy + 22, 12, 9, "#3a1e1e", 0);
  lidEye(p, hx + 34, hy - 6, 1.6, false, eyes === "wide");
  p.stroke([[hx + 54, hy + 56], [hx + 92, hy + 50]], 5);
};

// ---------------- small cast: bird, dog, beaver, guinea pig, duck ----------------
export const BIRD_W = 260, BIRD_H = 260; // ground y = 235
export const bird = (p: Pen, o: { light?: number; peck?: number; fly?: number } = {}) => {
  const { light = rad(-120), peck = 0, fly = 0 } = o;
  const back = "#8a7d4f", belly = "#f0c93a", head = "#9b9ca6";
  if (!fly) { p.stroke([[118, 195], [112, 235]], 5); p.stroke([[140, 195], [146, 235]], 5); }
  p.poly([[72, 150], [20, 128], [26, 158], [70, 172]], mul(back, [0.85, 0.85, 0.9]), 6);
  const body = sup(128, 165, 60, 40, 2.1, -10);
  shape(p, body, back, light, 60, 7);
  p.clip(body, () => p.ell(140, 192, 56, 30, belly, 0));
  p.inkRing(body, 7, thickAngle(light), 0.45);
  if (fly) { p.poly([[110, 150], [60, 60 - 40 * fly], [150, 140]], back, 6); }
  const hx = 178 + 10 * peck, hy = 122 + 46 * peck;
  shape(p, sup(hx, hy, 32, 29, 2.1), head, light, 32, 7);
  p.poly([[hx + 26, hy - 4], [hx + 54 + 6 * peck, hy + 6 + 6 * peck], [hx + 26, hy + 12]], "#2a2a2e", 4);
  p.stroke([[hx - 26, hy - 6], [hx + 18, hy - 6]], 5, "#4a4a52");
  p.dot(hx + 6, hy - 4, 5);
};
export const DOG_W = 800, DOG_H = 640; // ground y = 615
export const dog = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#e3c07c";
  for (const x of [250, 520]) shape(p, sup(x, 520, 30, 92, 2.4), mul(col, [0.86, 0.84, 0.86]), light, 40, 8);
  p.line([[150, 330], [90, 280], [80, 230]], col, 34);
  const body = sup(380, 360, 250, 110, 2.2);
  shape(p, body, col, light, 250, 10);
  for (const x of [210, 560]) { shape(p, sup(x, 525, 32, 92, 2.4), col, light, 40, 8); p.ell(x + 10, 610, 40, 12, mul(col, [0.8, 0.78, 0.8]), 7); }
  const head = sup(640, 230, 105, 92, 2.0);
  shape(p, head, col, light, 105, 10);
  p.ell(735, 262, 52, 38, mul(col, [1.04, 1.0, 0.96]), 8); p.ell(778, 248, 16, 12, "#3a2626", 0);
  p.ell(585, 230, 34, 70, mul(col, [0.82, 0.72, 0.66]), 8, 0, 360, 12);
  lidEye(p, 668, 200, 1.6); p.arc(745, 290, 18, 8, 20, 160, 5);
};
export const BEAVER_W = 700, BEAVER_H = 420; // ground y = 395
export const beaver = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#7a5032";
  const tail = sup(120, 360, 110, 34, 2.2, 8);
  shape(p, tail, "#4b3d36", light, 110, 8);
  p.clip(tail, () => { for (let i = 0; i < 9; i++) p.stroke([[30 + i * 24, 330], [50 + i * 24, 395]], 3, "#3a2e2a"); });
  const body = sup(330, 290, 170, 100, 2.0);
  shape(p, body, col, light, 170, 10);
  for (const x of [270, 410]) p.ell(x, 385, 38, 14, mul(col, [0.7, 0.66, 0.7]), 7);
  const head = sup(520, 230, 82, 70, 2.0);
  shape(p, head, col, light, 82, 10);
  p.ell(478, 170, 16, 16, col, 7); lidEye(p, 540, 210, 1.3);
  p.ell(596, 238, 11, 8, "#2a1c1c", 0);
  p.poly([[560, 280], [584, 278], [582, 314], [562, 316]], "#e9a64a", 5);
};
export const CUY_W = 380, CUY_H = 280; // ground y = 255
export const cuy = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o;
  const body = sup(180, 180, 140, 70, 2.0);
  shape(p, body, "#f4efe6", light, 140, 9, SH_PALE);
  p.clip(body, () => { p.ell(110, 150, 70, 60, "#b06a34", 0); p.ell(250, 160, 50, 50, "#3a2a24", 0); });
  p.inkRing(body, 9, thickAngle(light), 0.45);
  p.ell(282, 130, 16, 14, "#b06a34", 7); lidEye(p, 296, 160, 1.1); p.ell(320, 178, 8, 6, "#5a3a3a", 0);
  for (const x of [130, 250]) p.ell(x, 250, 22, 8, "#e8c8b0", 5);
};
export const DUCK_W = 380, DUCK_H = 420; // ground y = 395
export const duck = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o;
  for (const x of [160, 220]) { p.stroke([[x, 330], [x, 385]], 8, "#e98a2a"); p.poly([[x - 26, 395], [x + 30, 395], [x + 4, 380]], "#f19a34", 5); }
  const body = sup(180, 280, 130, 74, 2.1, -8);
  shape(p, body, "#f6f3ea", light, 130, 9, SH_PALE);
  p.poly([[60, 250], [20, 220], [40, 270]], "#f6f3ea", 8);
  shape(p, sup(282, 168, 56, 52, 2.0), "#f6f3ea", light, 56, 9, SH_PALE);
  p.poly([[322, 172], [372, 182], [324, 198]], "#f2a53a", 6);
  lidEye(p, 298, 150, 1.2);
};

// ---------------- props / effect drawings (unlit cards) ----------------
export const webbedFoot = (p: Pen) => { // 520 x 520: a capybara front foot, four toes joined by a membrane
  const col = FUR_D, web = "#b78a6e";
  p.poly([[110, 330], [150, 210], [210, 160], [270, 150], [330, 170], [390, 215], [420, 330], [260, 420]], web, 9);
  for (const [x, y, a] of [[150, 205, -30], [225, 150, -10], [305, 152, 10], [380, 205, 30]] as [number, number, number][]) {
    shape(p, sup(x, y, 30, 60, 2.2, a), col, rad(-120), 40, 8);
    p.ell(x + Math.sin(rad(a)) * 52, y - Math.cos(rad(a)) * 52, 14, 18, "#3a2a22", 0, 0, 360, a);
  }
  shape(p, sup(265, 380, 150, 90, 2.0), col, rad(-120), 150, 10);
};
export const pellets = (p: Pen) => { // 320 x 160: a little pile of capybara droppings
  const pts: [number, number, number][] = [[80, 120, 0], [130, 128, 20], [180, 118, -10], [230, 126, 15], [110, 92, -20], [165, 90, 8], [210, 96, 30]];
  for (const [x, y, a] of pts) p.ell(x, y, 26, 18, "#4a3324", 6, 0, 360, a);
};
export const letter = (p: Pen) => { // 420 x 520: folded letter with lines and a red wax seal
  p.poly([[40, 40], [380, 30], [392, 480], [52, 490]], "#f3ead2", 9);
  for (let i = 0; i < 9; i++) p.stroke([[80, 100 + i * 36], [80 + 240 + ((i * 37) % 60), 96 + i * 36]], 5, "#7a6a5a");
  p.ell(300, 420, 44, 44, "#b8322c", 7); p.ell(300, 420, 22, 22, "#8f2420", 0);
};
export const plate = (p: Pen) => { // 520 x 300: Lent dish (salted capybara with lime)
  p.ell(260, 200, 230, 70, "#f4f1ea", 9);
  p.ell(260, 190, 170, 46, "#e9e3d6", 0);
  p.ell(240, 178, 120, 38, "#9a5a34", 8); for (let i = 0; i < 5; i++) p.stroke([[160 + i * 40, 165], [180 + i * 40, 190]], 4, "#6e3c22");
  p.ell(360, 170, 34, 26, "#9ccc4a", 7); p.ell(360, 170, 16, 12, "#c9e88a", 0);
};
export const puff = (p: Pen, t: number) => { // 300 x 300 steam/breath cloud, t = 0..1 age (soft card)
  const a = Math.max(0, 1 - t), g = p.g;
  g.save(); g.globalAlpha = 0.55 * a;
  for (const [x, y, r] of [[150, 160, 70], [100, 180, 50], [200, 175, 55], [150, 120, 55]] as [number, number, number][]) {
    const gr = g.createRadialGradient(x, y, 0, x, y, r * (1 + t * 0.6));
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * (1 + t * 0.6), 0, Math.PI * 2); g.fill();
  }
  g.restore();
};
export const bubbles = (p: Pen, t: number) => { // 200 x 300 rising bubbles (unlit card)
  for (let i = 0; i < 6; i++) { const y = 280 - ((t * 260 + i * 47) % 260), x = 100 + 40 * Math.sin(i * 2.1 + t * 6); p.ell(x, y, 10 + (i % 3) * 4, 10 + (i % 3) * 4, "#dff4ff", 4); }
};
export const ticks = (p: Pen) => { for (const [x, y] of [[40, 40], [90, 60], [60, 100]] as P2[]) { p.ell(x, y, 10, 8, "#3a2420", 0); } }; // 140 x 140

export const FISH_W = 420, FISH_H = 240; // fish leaping out of the river (side, facing right), centred
export const fish = (p: Pen, o: { light?: number; col?: string } = {}) => {
  const { light = rad(-120), col = "#7fb0c8" } = o;
  p.poly([[70, 120], [10, 60], [20, 120], [10, 180]], mul(col, [0.85, 0.85, 0.9]), 8);
  const body = sup(220, 120, 160, 70, 2.0);
  shape(p, body, col, light, 160, 9, SH_PALE);
  p.clip(body, () => p.ell(230, 160, 150, 34, "#e8f2f4", 0));
  p.inkRing(body, 9, thickAngle(light), 0.45);
  p.poly([[200, 60], [250, 20], [270, 62]], mul(col, [0.85, 0.85, 0.9]), 7);
  lidEye(p, 320, 100, 1.2); p.stroke([[360, 130], [378, 128]], 5);
};
