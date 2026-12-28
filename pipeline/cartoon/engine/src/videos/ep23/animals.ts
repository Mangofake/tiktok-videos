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

// ================================================================ ep23: el tapir
// ---------------- tapir (side, facing right). design 900 x 560, ground y = 535 ----------------
export type TapirMode = "stand" | "walk" | "reach" | "swim" | "lie" | "sniff";
export type TapirKind = "lowland" | "malay" | "baby";
export type TapirOpts = { mode?: TapirMode; kind?: TapirKind; phase?: number; light?: number; eyes?: "lid" | "closed" | "wide"; curl?: number; stripes?: number; wet?: boolean; chew?: number };
export const TAPIR_W = 900, TAPIR_H = 560;
const T_COL: Record<TapirKind, { fur: string; dark: string; belly: string; snout: string }> = {
  lowland: { fur: "#6e5a58", dark: "#4f3f42", belly: "#86716b", snout: "#5a4848" },
  malay: { fur: "#34303a", dark: "#25222a", belly: "#3e3a44", snout: "#2c2931" },
  baby: { fur: "#8a5536", dark: "#6a3f28", belly: "#a06844", snout: "#6f4430" },
};
const CREAM = "#f6ead0", SADDLE = "#f3f0ea";
/** cream stripes + spot rows (baby tapir "watermelon" coat), drawn inside a clip */
const babyCoat = (p: Pen, x0: number, x1: number, y0: number, y1: number, k: number) => {
  if (k <= 0.02) return;
  const g = p.g; g.save(); g.globalAlpha = k;
  const rows = 5;
  for (let r = 0; r < rows; r++) {
    const y = y0 + ((r + 0.5) / rows) * (y1 - y0);
    const pts: P2[] = [];
    for (let x = x0; x <= x1; x += 20) pts.push([x, y + 10 * Math.sin(x / 45 + r)]);
    if (r % 2 === 0) p.stroke(pts, 13, CREAM);
    else for (let x = x0 + 18; x < x1; x += 46) p.ell(x, y + 10 * Math.sin(x / 45 + r), 9, 7, CREAM, 0);
  }
  g.restore();
};
export const tapir = (p: Pen, o: TapirOpts = {}) => {
  const { mode = "stand", kind = "lowland", phase = 0, light = rad(-120), eyes = "lid", curl = 0, stripes = kind === "baby" ? 1 : 0, wet = false, chew = 0 } = o;
  const C = T_COL[kind];
  const fur = wet ? mul(C.fur, [0.82, 0.8, 0.84]) : C.fur;
  const lie = mode === "lie", swim = mode === "swim";
  const by = 330 + (lie ? 70 : 0), ow = 11;
  const sw = mode === "walk" ? Math.sin(phase * Math.PI * 2) : 0;
  const malay = kind === "malay";
  const legs = (far: boolean) => {
    if (lie || swim) return;
    const xs = far ? [262, 586] : [212, 540];
    xs.forEach((x0, i) => {
      const s = (i === 0 ? 1 : -1) * (far ? -1 : 1) * sw * 24, top = by + 70, foot = 535;
      const base = malay ? C.fur : far ? mul(C.dark, [0.88, 0.88, 0.92]) : C.dark;
      const pts = sup(x0 + s * 0.4, (top + foot) / 2, 30, (foot - top) / 2 + 2, 2.5);
      shape(p, pts, base, light, 34, 8);
      if (kind === "baby") p.clip(pts, () => { const g = p.g; g.save(); g.globalAlpha = stripes; for (let k = 0; k < 4; k++) p.ell(x0 + s * 0.4 + (k % 2 ? 8 : -8), top + 40 + k * 26, 7, 5, CREAM, 0); g.restore(); });
      p.ell(x0 + s + 6, foot - 8, 32, 11, "#2c2526", 6); // hoof
    });
  };
  legs(true);
  // stub tail
  p.ell(122, by - 34, 16, 24, C.dark, 8, 0, 360, -30);
  // body: round barrel, back gently arched, rump high and rounded
  const body = sup(380, by, 268, 142, 2.25, -2);
  shape(p, body, fur, light, 270, ow);
  p.clip(body, () => {
    p.ell(400, by + 150, 250, 60, C.belly, 0);
    if (malay) { p.poly([[90, by - 200], [470, by - 200], [430, by - 30], [455, by + 160], [90, by + 160]], SADDLE, 0); }
    if (kind === "baby") babyCoat(p, 110, 640, by - 130, by + 120, stripes);
  });
  p.inkRing(body, ow, thickAngle(light), 0.45);
  legs(false);
  if (!malay) for (const [x, y] of [[250, by - 70], [340, by - 100], [450, by - 80], [310, by + 10]] as P2[]) p.arc(x, y, 26, 10, 200, 330, 4, mul(fur, [0.8, 0.76, 0.8]));
  // head + neck, tilted by mode (reach = lifted toward a branch, sniff = low)
  const tilt = mode === "reach" ? -26 : mode === "sniff" ? 16 : swim ? -6 : 0;
  p.rot = [rad(tilt), 600, by - 30];
  const hx = 655, hy = by - 46 + (lie ? 6 : 0);
  // neck bridge
  shape(p, sup(585, by - 30, 90, 100, 2.2, 0), fur, light, 100, 0);
  const head = sup(hx, hy, 118, 80, 2.3, 10);
  shape(p, head, fur, light, 120, ow);
  if (kind === "baby") p.clip(head, () => babyCoat(p, hx - 120, hx + 120, hy - 70, hy + 70, stripes * 0.9));
  // mane (lowland): short dark crest along the top of the neck
  if (kind === "lowland") p.poly([[520, by - 112], [560, by - 150], [610, by - 132], [640, by - 128], [600, by - 108]], C.dark, 7);
  // proboscis: nose + upper lip, curls by `curl` (-1 droop, 0 forward-down, 1 up)
  const c = curl, ph = mode === "sniff" ? Math.sin(phase * Math.PI * 4) * 0.35 : 0;
  const tx0 = hx + 98, ty0 = hy + 6;
  const tx1 = tx0 + 70, ty1 = ty0 + 30 - 80 * (c + ph * 0.5);
  const tx2 = tx1 + 30 - 30 * Math.max(0, c), ty2 = ty1 + 40 - 110 * (c + ph);
  p.line([[tx0 - 20, ty0], [tx1, ty1], [tx2, ty2]], C.snout, 46);
  p.ell(tx2 + 4, ty2, 22, 18, C.snout, 7); p.dot(tx2 + 14, ty2 - 2, 5);
  // mouth + chin under the trunk
  p.ell(hx + 70, hy + 54, 40 + 6 * chew, 18, mul(fur, [1.06, 1.02, 1.0]), 7);
  p.stroke([[hx + 46, hy + 56], [hx + 92, hy + 50]], 5);
  // ear: upright oval with a white rim
  p.ell(hx - 64, hy - 84, 26, 36, "#f1ece4", 9, 0, 360, -10); p.ell(hx - 64, hy - 80, 15, 24, C.dark, 0, 0, 360, -10);
  lidEye(p, hx + 4, hy - 26, 1.3, eyes === "closed", eyes === "wide");
  p.rot = null;
  if (wet) for (const [x, y] of [[300, by - 130], [520, by - 118]] as P2[]) p.ell(x, y, 6, 9, "#cfeaff", 3);
};
/** snorkel: only the trunk tip and a bit of head above the water line (y = 300 in a 300 x 360 card, water at 300) */
export const SNORK_W = 300, SNORK_H = 360;
export const snorkel = (p: Pen, o: { light?: number; t?: number } = {}) => {
  const { t = 0 } = o, col = T_COL.lowland.fur, sn = T_COL.lowland.snout, w = Math.sin(t * 3) * 5;
  // top of the head just above the water, ear + eye, trunk tilted forward with the nostril at the tip
  p.ell(120, 300, 95, 42, col, 9, 180, 360);
  p.ell(78, 262, 16, 24, "#f1ece4", 7, 0, 360, -15); p.ell(78, 265, 8, 14, T_COL.lowland.dark, 0, 0, 360, -15);
  lidEye(p, 128, 282, 1.0);
  p.line([[190, 296], [232, 262 + w], [262, 226 + w]], sn, 30);
  p.ell(266, 220 + w, 17, 13, sn, 6, 0, 360, -35); p.dot(272, 216 + w, 4); p.dot(262, 222 + w, 4);
  p.ell(150, 304, 140, 14, "#9fd6ea", 5);
};

// ---------------- relatives / comparisons ----------------
export const HORSE_W = 900, HORSE_H = 900; // ground y = 875
export const horse = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#b06a3a", dark = "#4a2a1c";
  for (const x of [300, 600]) shape(p, sup(x, 700, 28, 180, 2.6), mul(col, [0.82, 0.8, 0.84]), light, 40, 8);
  p.line([[200, 420], [140, 480], [130, 600]], dark, 40);
  const body = sup(440, 450, 260, 120, 2.2);
  shape(p, body, col, light, 260, 10);
  for (const x of [260, 640]) { shape(p, sup(x, 705, 30, 180, 2.6), col, light, 40, 8); p.ell(x + 6, 868, 34, 14, "#2c2526", 6); }
  // neck + head
  p.poly([[600, 420], [680, 250], [760, 230], [760, 330], [690, 480]], col, 10);
  const head = sup(780, 260, 110, 52, 2.2, 30);
  shape(p, head, col, light, 110, 10);
  p.poly([[660, 250], [700, 200], [720, 250], [700, 320], [660, 420]], dark, 7); // mane
  p.ell(720, 196, 14, 26, col, 7);
  lidEye(p, 760, 236, 1.4); p.dot(862, 318, 6);
};
export const RHINO_W = 1000, RHINO_H = 700; // ground y = 675
export const rhino = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#9a9aa2";
  for (const x of [300, 640]) shape(p, sup(x, 590, 50, 90, 2.6), mul(col, [0.84, 0.84, 0.88]), light, 50, 9);
  const body = sup(470, 410, 320, 180, 2.4);
  shape(p, body, col, light, 320, 11);
  p.arc(420, 360, 120, 120, 200, 260, 6, mul(col, [0.8, 0.8, 0.84])); p.arc(560, 360, 100, 120, 220, 300, 6, mul(col, [0.8, 0.8, 0.84]));
  for (const x of [250, 690]) { shape(p, sup(x, 595, 54, 92, 2.6), col, light, 54, 9); }
  const head = sup(820, 420, 150, 100, 2.2, 14);
  shape(p, head, col, light, 150, 11);
  p.poly([[900, 380], [960, 250], [940, 395]], "#e9e2cf", 8); p.poly([[860, 360], [880, 300], [895, 368]], "#e9e2cf", 7);
  p.ell(740, 320, 20, 34, col, 8, 0, 360, -20);
  lidEye(p, 800, 400, 1.4); p.stroke([[900, 480], [950, 470]], 5);
};
export const PIG_W = 600, PIG_H = 420; // ground y = 395
export const pig = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#f2a7b4";
  for (const x of [190, 400]) { shape(p, sup(x, 350, 24, 48, 2.4), mul(col, [0.86, 0.82, 0.86]), light, 30, 7); }
  p.arc(90, 230, 26, 22, 160, 520, 7);
  const body = sup(290, 260, 200, 110, 2.1);
  shape(p, body, col, light, 200, 10, SH_PALE);
  for (const x of [160, 430]) shape(p, sup(x, 355, 26, 46, 2.4), col, light, 30, 7);
  const head = sup(470, 230, 82, 74, 2.0);
  shape(p, head, col, light, 82, 10, SH_PALE);
  p.poly([[430, 160], [450, 120], [480, 165]], col, 7);
  p.ell(548, 240, 30, 34, "#f6bcc6", 8); p.dot(542, 232, 5); p.dot(554, 248, 5);
  lidEye(p, 490, 210, 1.2);
};
export const PERSON3_NOTE = "three people use bodyFront";

// ---------------- baku: the mythical dream eater (side, facing right). design 1000 x 760, ground y = 735 ----------------
export const BAKU_W = 1000, BAKU_H = 760;
export const baku = (p: Pen, o: { light?: number; t?: number } = {}) => {
  const { light = rad(-120), t = 0 } = o;
  const body = "#8e7fc8", belly = "#c9bff0", tiger = "#f0a23a";
  // tiger legs (orange with black stripes) and big paws
  for (const [x, far] of [[300, 1], [620, 1], [250, 0], [570, 0]] as [number, number][]) {
    const leg = sup(x, 600, 46, 120, 2.4);
    shape(p, leg, far ? mul(tiger, [0.85, 0.82, 0.86]) : tiger, light, 50, 9);
    p.clip(leg, () => { for (let k = 0; k < 4; k++) p.stroke([[x - 50, 520 + k * 40], [x + 50, 530 + k * 40]], 12, INK); });
    p.ell(x + 10, 720, 58, 22, tiger, 8);
    for (const d of [-26, 0, 26]) p.stroke([[x + 10 + d, 708], [x + 14 + d, 730]], 5);
  }
  // cow tail with a tuft
  p.stroke([[160, 380], [100, 440], [90, 520]], 12, INK); p.ell(88, 540, 22, 30, "#4a3a6a", 7);
  // bear body
  const b = sup(450, 400, 290, 170, 2.2, -3);
  shape(p, b, body, light, 290, 11);
  p.clip(b, () => p.ell(470, 560, 260, 70, belly, 0));
  p.inkRing(b, 11, thickAngle(light), 0.45);
  // elephant head with trunk and tusks, rhino ears
  const hx = 780, hy = 300;
  shape(p, sup(hx, hy, 130, 120, 2.0), body, light, 130, 11);
  p.poly([[hx - 90, hy - 90], [hx - 60, hy - 190], [hx - 20, hy - 100]], body, 9);
  const sw = Math.sin(t * 2) * 20;
  p.line([[hx + 100, hy + 20], [hx + 160, hy + 120], [hx + 150 + sw, hy + 220], [hx + 110 + sw, hy + 250]], body, 50);
  p.poly([[hx + 60, hy + 80], [hx + 150, hy + 150], [hx + 70, hy + 105]], "#f4efe0", 7);
  p.ell(hx + 20, hy - 30, 16, 18, INK, 0); p.dot(hx + 26, hy - 36, 5, "#fff");
  // little stars around it (magic creature)
  for (let i = 0; i < 4; i++) { const a = t * 1.5 + i * 1.6; p.dot(450 + 380 * Math.cos(a) * 0.9, 220 + 120 * Math.sin(a), 8, "#ffe27a"); }
};

// ---------------- props for the tapir episode ----------------
/** a tapir dung pile with seeds poking out, 360 x 220 (flat ground card) */
export const dung = (p: Pen, seeds = 1) => {
  for (const [x, y, rx, a] of [[120, 140, 70, 0], [220, 135, 64, 10], [170, 100, 60, -5], [150, 165, 70, 0], [240, 170, 50, 20]] as [number, number, number, number][]) p.ell(x, y, rx, rx * 0.6, "#5e4630", 7, 0, 360, a);
  if (seeds > 0) for (let i = 0; i < 12; i++) p.ell(100 + (i * 37) % 170, 95 + (i * 23) % 90, 8, 6, "#e9c46a", 3, 0, 360, i * 30);
};
/** a seedling that grows with g = 0..1, 200 x 300, ground y = 275 */
export const SPROUT_W = 200, SPROUT_H = 300;
export const sprout = (p: Pen, o: { g?: number; light?: number } = {}) => {
  const g = Math.max(0.05, Math.min(1, o.g ?? 1)), top = 275 - 220 * g;
  p.ell(100, 275, 50, 12, "#6b4a30", 6);
  p.line([[100, 275], [100, top]], "#5aa53a", 10);
  if (g > 0.25) { p.ell(70, top + 30 * g, 34 * g, 16 * g, "#79c94a", 6, 0, 360, -30); p.ell(130, top + 20 * g, 34 * g, 16 * g, "#79c94a", 6, 0, 360, 30); }
  if (g > 0.6) p.ell(100, top - 10, 20 * g, 26 * g, "#8fdc5a", 6);
};
/** a fruit branch the tapir reaches for, 360 x 360 (unlit card) */
export const branch = (p: Pen, o: { bite?: number } = {}) => {
  p.line([[10, 80], [180, 120], [340, 100]], "#6a4a2c", 22);
  for (const [x, y, a] of [[80, 120, 30], [150, 160, 70], [230, 150, 110], [300, 130, 70], [200, 90, -20]] as [number, number, number][]) p.ell(x, y, 46, 20, "#5fb84a", 6, 0, 360, a);
  if (!o.bite) { p.ell(260, 200, 26, 26, "#ff8a3a", 7); p.ell(160, 210, 24, 24, "#ff8a3a", 7); }
};
