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

// ================================================================ ep27: el hipopótamo
// ---------------- hippo (side, facing right). design 1000 x 600, ground y = 575 ----------------
export type HippoMode = "stand" | "walk" | "open" | "swim" | "graze" | "bounce";
export type HippoOpts = { mode?: HippoMode; phase?: number; light?: number; eyes?: "lid" | "closed" | "wide"; gape?: number; sweat?: number; spin?: number; wet?: boolean; chew?: number; baby?: boolean };
export const HIPPO_W = 1000, HIPPO_H = 600;
const H_SKIN = "#8a7584", H_DARK = "#6c5867", H_BELLY = "#c99aa0", H_PINK = "#e7a4a2", H_MOUTH = "#a8394a", TUSK = "#f7f0dc";
/** sweat colour: clear (just secreted) -> red -> orange-brown with age k (0..1) */
const sweatCol = (k: number) => k < 0.25 ? "#dff3ff" : k < 0.7 ? "#d8262e" : "#e5672a";
export const hippo = (p: Pen, o: HippoOpts = {}) => {
  const { mode = "stand", phase = 0, light = rad(-120), eyes = "lid", gape = mode === "open" ? 1 : 0, sweat = 0, spin = 0, wet = false, chew = 0 } = o;
  const skin = wet ? mul(H_SKIN, [0.84, 0.82, 0.88]) : H_SKIN, ow = 12;
  const swim = mode === "swim";
  const sw = mode === "walk" || mode === "bounce" ? Math.sin(phase * Math.PI * 2) : 0;
  const by = 330;
  const legs = (far: boolean) => {
    if (swim) return;
    const xs = far ? [300, 610] : [240, 560];
    xs.forEach((x0, i) => {
      const s = (i === 0 ? 1 : -1) * (far ? -1 : 1) * sw * 22, top = by + 90, foot = 575;
      const col = far ? mul(H_DARK, [0.86, 0.86, 0.9]) : H_DARK;
      const pts = sup(x0 + s * 0.4, (top + foot) / 2, 46, (foot - top) / 2 + 2, 2.6);
      shape(p, pts, col, light, 50, 9);
      for (const d of [-22, 0, 22]) p.ell(x0 + s + d, foot - 6, 13, 9, "#5a4652", 5); // toes
    });
  };
  legs(true);
  // tail: short, flat, with a bristle tip; spin = propeller blur + flying droppings
  const tx = 135, ty = by - 30;
  if (spin > 0.02) {
    const g = p.g; g.save(); g.globalAlpha = 0.35 + 0.3 * spin;
    p.ell(tx - 20, ty + 6, 58, 58, mul(H_DARK, [1.1, 1.08, 1.1]), 0);
    g.restore();
    const a = phase * Math.PI * 12;
    for (let k = 0; k < 3; k++) { const b = a + (k * Math.PI * 2) / 3; p.line([[tx, ty], [tx - 20 + 52 * Math.cos(b), ty + 6 + 52 * Math.sin(b)]], H_DARK, 18); }
    p.arc(tx - 20, ty + 6, 76, 76, 120, 250, 6); p.arc(tx - 20, ty + 6, 92, 92, 140, 230, 4);
    for (let k = 0; k < 9; k++) {
      const u = (phase * 2 + k / 9) % 1, ang = rad(150 + (k * 47) % 100);
      const d = 50 + u * 120;
      p.ell(Math.max(20, tx - 20 + d * Math.cos(ang)), ty + 6 + d * Math.sin(ang) * 0.8 - 40 * Math.sin(u * Math.PI), 13 - 5 * u, 10 - 4 * u, "#6a4a2e", 4, 0, 360, k * 40);
    }
  } else {
    p.line([[tx + 20, ty], [tx - 22, ty + 30], [tx - 32, ty + 58]], H_DARK, 22);
    for (const d of [-8, 0, 8]) p.stroke([[tx - 32 + d * 0.3, ty + 62], [tx - 40 + d, ty + 84]], 4);
  }
  // body: huge round barrel
  const body = sup(420, by + (swim ? 0 : 0), 300, 178, 2.15, -2);
  shape(p, body, skin, light, 300, ow);
  p.clip(body, () => {
    p.ell(440, by + 180, 280, 70, H_BELLY, 0);
    if (sweat > 0.02) for (let k = 0; k < 16; k++) {
      const x = 200 + (k * 83) % 430, y = by - 120 + (k * 61) % 190, s = 0.6 + ((k * 7) % 5) / 8;
      const age = Math.min(1, sweat * (0.6 + ((k * 13) % 9) / 18));
      if (age > 0.02) { p.ell(x, y, 9 * s, 13 * s, sweatCol(age), 3); p.stroke([[x, y + 12 * s], [x, y + 12 * s + 26 * age]], 7 * s, sweatCol(age)); }
    }
  });
  p.inkRing(body, ow, thickAngle(light), 0.45);
  legs(false);
  for (const [x, y] of [[270, by - 90], [390, by - 125], [520, by - 100]] as P2[]) p.arc(x, y, 34, 12, 200, 330, 5, mul(skin, [0.82, 0.78, 0.84]));
  // head: big cranium near the body + a wide, rounded muzzle in front; the upper jaw lifts by `gape`
  const tilt = mode === "graze" ? 22 : swim ? -4 : 0;
  p.rot = [rad(tilt), 640, by - 40];
  const hx = 735, hy = by - 50;
  const crown = sup(hx - 30, hy - 10, 125, 105, 2.2, 0);
  const g0 = Math.max(0, Math.min(1, gape)) + (mode === "bounce" ? 0 : 0);
  const jawA = -62 * g0 - 6 * chew * (0.5 + 0.5 * Math.sin(phase * 30));
  // lower jaw (stays) with the mouth interior and the lower tusks
  const lower = sup(hx + 95, hy + 78, 128, 52, 2.4, 0);
  if (g0 > 0.05) {
    // mouth interior: the wedge between the lower jaw and the lifted upper jaw (rotated about the hinge)
    const A0 = rad(jawA), hxp = hx - 40, hyp = hy + 40;
    const R2 = (x: number, y: number): P2 => [hxp + (x - hxp) * Math.cos(A0) - (y - hyp) * Math.sin(A0), hyp + (x - hxp) * Math.sin(A0) + (y - hyp) * Math.cos(A0)];
    p.poly([[hxp, hyp], R2(hx + 120, hy + 74), R2(hx + 240, hy + 50), [hx + 228, hy + 46], [hx + 120, hy + 52]], H_MOUTH, 9);
    p.ell(hx + 110, hy + 46, 80, 18, "#e2707a", 0); // tongue
  }
  shape(p, lower, skin, light, 130, ow);
  p.clip(lower, () => p.ell(hx + 95, hy + 110, 130, 34, H_PINK, 0));
  p.inkRing(lower, ow, thickAngle(light), 0.45);
  if (g0 > 0.05) for (const [x, h, w] of [[hx + 175, 130 * g0, 26], [hx + 120, 70 * g0, 18]] as number[][]) {
    p.poly([[x - w, hy + 50], [x + w, hy + 50], [x + w * 0.3, hy + 50 - h], [x - w * 0.6, hy + 50 - h * 0.85]], TUSK, 7);
  }
  // cranium (eyes + ears stay put), then the upper jaw rotating about the hinge
  shape(p, crown, skin, light, 130, ow);
  p.ell(hx - 100, hy - 112, 20, 26, skin, 9, 0, 360, -20); p.ell(hx - 100, hy - 108, 9, 14, H_PINK, 0, 0, 360, -20);
  p.ell(hx - 20, hy - 86, 36, 30, skin, 9); // eye bump
  lidEye(p, hx - 18, hy - 86, 1.6, eyes === "closed", eyes === "wide");
  p.rot = [rad(tilt + jawA), hx - 40, hy + 40];
  const muzzle = sup(hx + 110, hy + 8, 140, 70, 2.5, 0);
  shape(p, muzzle, skin, light, 140, ow);
  p.clip(muzzle, () => p.ell(hx + 140, hy + 60, 120, 30, H_PINK, 0));
  p.inkRing(muzzle, ow, thickAngle(light), 0.45);
  if (g0 > 0.05) for (const x of [hx + 190, hx + 140]) p.poly([[x - 14, hy + 70], [x + 14, hy + 70], [x, hy + 70 + 50 * g0]], TUSK, 6);
  // nostrils on top of the muzzle, ears and eyes high on the head (so it can hide under water)
  p.ell(hx + 200, hy - 44, 22, 26, skin, 9); p.ell(hx + 204, hy - 48, 9, 6, INK, 0, 0, 360, -20);
  if (g0 < 0.05) { p.stroke([[hx - 6, hy + 62], [hx + 120, hy + 66], [hx + 200, hy + 58]], 6); p.arc(hx + 6, hy + 50, 22, 16, 60, 160, 5); }
  if (sweat > 0.02) for (const [x, y] of [[hx - 60, hy - 30], [hx + 30, hy - 20], [hx + 120, hy - 10]] as P2[]) p.ell(x, y, 8, 12, sweatCol(Math.min(1, sweat)), 3);
  p.rot = null;
  if (wet) for (const [x, y] of [[330, by - 160], [560, by - 150]] as P2[]) p.ell(x, y, 7, 10, "#cfeaff", 3);
};

// ---------------- comparison cards ----------------
export const CAR_W = 1000, CAR_H = 520; // ground y = 495 (small family car, side)
export const car = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#3f8fd6";
  const body = [[60, 400], [70, 300], [250, 280], [340, 170], [640, 160], [780, 280], [930, 300], [950, 400], [900, 430], [100, 430]] as P2[];
  shape(p, body, col, light, 450, 11, SH_PALE);
  p.poly([[370, 190], [500, 185], [500, 280], [290, 285]], "#cfeaff", 8);
  p.poly([[530, 185], [630, 182], [730, 280], [530, 282]], "#cfeaff", 8);
  p.stroke([[515, 190], [515, 420]], 6);
  p.ell(920, 330, 22, 16, "#ffe27a", 6); p.ell(80, 340, 16, 14, "#ff5a4a", 6);
  for (const x of [250, 760]) { p.ell(x, 430, 80, 80, "#2c2731", 10); p.ell(x, 430, 36, 36, "#c9ccd6", 7); }
};
export const ELEPH_W = 1100, ELEPH_H = 1000; // ground y = 975
export const elephant = (p: Pen, o: { light?: number } = {}) => {
  const { light = rad(-120) } = o, col = "#9aa0b2";
  for (const x of [330, 700]) shape(p, sup(x, 800, 58, 175, 2.6), mul(col, [0.84, 0.84, 0.88]), light, 60, 9);
  p.line([[170, 460], [130, 560], [140, 650]], col, 18);
  const body = sup(500, 500, 340, 230, 2.2, -2);
  shape(p, body, col, light, 340, 11);
  for (const x of [270, 760]) { shape(p, sup(x, 805, 62, 175, 2.6), col, light, 62, 9); p.ell(x + 4, 970, 62, 14, mul(col, [0.8, 0.8, 0.84]), 6); }
  const head = sup(860, 380, 150, 150, 2.1);
  shape(p, head, col, light, 150, 11);
  shape(p, sup(770, 410, 110, 160, 2.0, -8), mul(col, [0.94, 0.92, 0.98]), light, 110, 10); // ear
  p.line([[960, 430], [1010, 560], [990, 700], [1040, 760]], col, 70);
  p.poly([[920, 500], [1010, 560], [930, 530]], "#f4efe0", 7);
  lidEye(p, 900, 340, 1.6);
};
export const WHALE_W = 1400, WHALE_H = 520; // blue-grey whale, side, centred (sits in the water)
export const whale = (p: Pen, o: { light?: number; t?: number } = {}) => {
  const { light = rad(-120), t = 0 } = o, col = "#4f78b8";
  const tail = Math.sin(t * 2) * 30;
  p.poly([[180, 260], [60, 140 + tail], [40, 200 + tail], [110, 270], [40, 340 - tail], [60, 400 - tail]], mul(col, [0.85, 0.85, 0.92]), 10);
  const body = [[160, 270], [400, 150], [900, 120], [1220, 170], [1360, 270], [1320, 380], [1100, 430], [600, 420], [300, 360]] as P2[];
  shape(p, body, col, light, 600, 12, SH_PALE);
  p.clip(body, () => { p.ell(900, 440, 520, 90, "#d8e6f6", 0); for (let k = 0; k < 7; k++) p.stroke([[700 + k * 70, 380], [740 + k * 70, 440]], 5, "#9fb6d6"); });
  p.inkRing(body, 12, thickAngle(light), 0.45);
  p.poly([[640, 370], [720, 470], [760, 380]], mul(col, [0.85, 0.85, 0.92]), 9);
  lidEye(p, 1150, 260, 1.8);
  p.stroke([[1200, 330], [1340, 300]], 6);
  for (let k = 0; k < 3; k++) { const u = (t * 0.8 + k / 3) % 1; p.ell(1080 + 40 * Math.sin(k * 2), 100 - u * 90, 16 + 8 * u, 16 + 8 * u, "#dff4ff", 4); }
};
/** grass tuft the hippo grazes (ground card) 240 x 160, ground y = 135 */
export const tuft = (p: Pen) => { for (let k = 0; k < 9; k++) p.line([[40 + k * 20, 140], [30 + k * 22 + 10 * Math.sin(k), 30 + (k % 3) * 20]], "#6cbf4a", 14); };
/** a ranch gate sign (Colombian hacienda), 700 x 600, ground y = 575 */
export const gate = (p: Pen, o: { broken?: number } = {}) => {
  const wood = "#8b5a2b";
  for (const x of [80, 620]) p.poly([[x - 26, 575], [x + 26, 575], [x + 22, 120], [x - 22, 120]], wood, 9);
  p.poly([[40, 110], [660, 110], [660, 200], [40, 200]], "#c48a4a", 10);
  for (let k = 0; k < 4; k++) p.stroke([[80 + k * 160, 130], [140 + k * 160, 180]], 6, "#8b5a2b");
  const b = o.broken ?? 0;
  p.poly([[110, 330], [590, 330 + 80 * b], [590, 370 + 80 * b], [110, 370]], wood, 8);
  p.poly([[110, 450], [590, 450], [590, 490], [110, 490]], wood, 8);
};


// ================================================================ ep28: el oso hormiguero gigante
// ---------------- giant anteater (side, facing right). design 1000 x 800, ground y = 775 ----------------
export type AntMode = "stand" | "walk" | "eat" | "rear" | "sleep" | "sniff";
export type AntOpts = { mode?: AntMode; phase?: number; light?: number; eyes?: "lid" | "closed" | "wide"; tongue?: number; rider?: boolean; blanket?: number; swish?: number; cold?: number };
export const ANT_W = 1150, ANT_H = 800;
const A_FUR = "#8f857a", A_DARK = "#655c55", A_LEG = "#ece5d8", A_BAND = "#2a2426", A_EDGE = "#f4efe6", A_SNOUT = "#7c7168", A_TAIL = "#5c534c";
const antTail = (p: Pen, light: number, x: number, y: number, k: number, up: number, sw: number) => {
  // big bushy fan of long hair (k = size, up = lift angle in degrees, sw = swish)
  const a0 = rad(180 + up + sw * 12);
  const pts: P2[] = [];
  for (let i = 0; i <= 16; i++) {
    const u = i / 16, ang = a0 + (u - 0.5) * 1.1, r = (230 + 40 * Math.sin(u * Math.PI)) * k;
    pts.push([x + Math.cos(ang) * r, y + Math.sin(ang) * r * 0.9 + 60 * k * u]);
  }
  const fan: P2[] = [[x + 10, y - 30 * k], ...pts, [x + 10, y + 60 * k]];
  shape(p, fan, A_TAIL, light, 200 * k, 10);
  for (let i = 1; i < 15; i += 2) { const [px, py] = pts[i]; p.stroke([[x + (px - x) * 0.35, y + (py - y) * 0.35 + 10], [px + (px - x) * 0.04, py + (py - y) * 0.04]], 5, mul(A_TAIL, [0.7, 0.68, 0.72])); }
};
export const anteater = (p: Pen, o: AntOpts = {}) => {
  const { mode = "stand", phase = 0, light = rad(-120), eyes = "lid", tongue = 0, rider = false, blanket = 0, swish = 0 } = o;
  const g = p.g, ow = 11;
  const rear = mode === "rear", sleep = mode === "sleep";
  g.save(); g.translate(130, 0);
  if (rear) {
    // standing up on the hind legs, tail as a prop behind, arms wide with the claws out
    antTail(p, light, 330, 640, 1.3, -10, 0);
    for (const x of [300, 380]) { shape(p, sup(x, 690, 40, 90, 2.4), A_DARK, light, 50, 9); for (const d of [-16, 4, 24]) p.ell(x + d, 770, 12, 8, "#3a3230", 4); }
    const torso: P2[] = [[270, 640], [250, 480], [300, 320], [380, 250], [450, 270], [470, 420], [440, 620], [360, 680]];
    shape(p, torso, A_FUR, light, 260, ow);
    p.clip(torso, () => { p.poly([[250, 330], [480, 260], [480, 320], [250, 400]], A_EDGE, 0); p.poly([[250, 350], [480, 280], [480, 305], [250, 378]], A_BAND, 0); });
    p.inkRing(torso, ow, thickAngle(light), 0.45);
    for (const [sx, a] of [[-1, -50], [1, 50]] as [number, number][]) {
      const ax = 360 + sx * 150, ay = 330;
      const arm = sup(ax, ay, 34, 100, 2.3, a);
      shape(p, arm, A_LEG, light, 50, 9);
      p.clip(arm, () => p.ell(ax + sx * 40, ay - 50, 50, 22, A_BAND, 0, 0, 360, a));
      p.inkRing(arm, 9, thickAngle(light), 0.45);
      for (const d of [-20, 0, 20]) { const bx = ax + sx * 70 + d * 0.6, byy = ay - 85 + d * sx * 0.4; p.poly([[bx - 8, byy], [bx + 8, byy], [bx + sx * 40, byy - 60]], "#efe4c8", 5); }
    }
    p.rot = [rad(40), 400, 250];
    shape(p, sup(410, 230, 62, 52, 2.1, 0), A_FUR, light, 62, ow);
    shape(p, [[450, 196], [650, 222], [650, 240], [450, 266]], A_SNOUT, light, 120, ow);
    p.ell(652, 231, 9, 11, "#2a2426", 5);
    p.ell(380, 184, 14, 16, A_FUR, 8);
    lidEye(p, 425, 218, 0.95, false, eyes === "wide");
    p.rot = null;
    g.restore();
    return;
  }
  const by = sleep ? 600 : 470;
  const sw = mode === "walk" ? Math.sin(phase * Math.PI * 2) : 0;
  // tail first (behind the body) unless it is a blanket
  if (!sleep && !rear) antTail(p, light, 240, by - 30, 1.45, 16, Math.sin(phase * 6) * swish);
  const legs = (far: boolean) => {
    if (sleep || rear) return;
    const hind = far ? 300 : 260, fore = far ? 620 : 580, foot = 775;
    for (const [x0, front, sgn] of [[hind, false, 1], [fore, true, -1]] as [number, boolean, number][]) {
      const s = sgn * (far ? -1 : 1) * sw * 22, top = by + 60;
      const col = front ? (far ? mul(A_LEG, [0.86, 0.85, 0.88]) : A_LEG) : (far ? mul(A_DARK, [0.86, 0.86, 0.9]) : A_DARK);
      const pts = sup(x0 + s * 0.4, (top + foot) / 2, front ? 38 : 44, (foot - top) / 2 + 2, 2.4);
      shape(p, pts, col, light, 50, 9);
      if (front) {
        p.clip(pts, () => p.poly([[x0 - 60, foot - 120], [x0 + 60, foot - 140], [x0 + 60, foot - 95], [x0 - 60, foot - 75]], A_BAND, 0)); // black bracelet
        p.inkRing(pts, 9, thickAngle(light), 0.45);
        // knuckle walk: the long claws fold inward under the paw
        for (const d of [-16, 8]) p.poly([[x0 + s + d + 10, foot - 22], [x0 + s + d - 58, foot - 40], [x0 + s + d - 46, foot - 10]], "#efe4c8", 5);
      } else for (const d of [-20, 0, 20]) p.ell(x0 + s + d + 14, foot - 6, 12, 8, "#3a3230", 4);
    }
  };
  legs(true);
  // body: long, high at the shoulders
  const body: P2[] = sleep ? sup(470, by, 250, 125, 2.2, 0) : [[220, by - 10], [300, by - 120], [470, by - 175], [600, by - 165], [690, by - 110], [700, by + 20], [600, by + 95], [380, by + 100], [240, by + 70]];
  shape(p, body, A_FUR, light, 260, ow);
  p.clip(body, () => {
    // the black-and-white diagonal band from the chest over the shoulder
    p.poly([[560, by - 220], [640, by - 220], [470, by + 140], [380, by + 140]], A_EDGE, 0);
    p.poly([[580, by - 220], [625, by - 220], [455, by + 140], [405, by + 140]], A_BAND, 0);
    p.ell(300, by + 10, 120, 110, mul(A_FUR, [0.86, 0.84, 0.86]), 0); // darker rump
    for (let k = 0; k < 7; k++) p.stroke([[260 + k * 50, by - 90 + (k % 2) * 30], [285 + k * 50, by - 60 + (k % 2) * 30]], 4, mul(A_FUR, [0.78, 0.74, 0.78]));
  });
  p.inkRing(body, ow, thickAngle(light), 0.45);
  legs(false);
  // head: small, then a long tapering tube snout; tilt by mode
  const tilt = mode === "eat" || mode === "sniff" ? 34 + (mode === "sniff" ? 6 * Math.sin(phase * 8) : 0) : sleep ? 20 : rear ? 30 : 4;
  const hx = sleep ? 690 : 700, hy = sleep ? by - 40 : by - 80;
  p.rot = [rad(tilt), hx - 20, hy + 10];
  shape(p, sup(hx + 20, hy, 70, 58, 2.1, 0), A_FUR, light, 70, ow);
  const snout: P2[] = [[hx + 60, hy - 38], [hx + 300, hy - 6], [hx + 300, hy + 14], [hx + 60, hy + 46]];
  shape(p, snout, A_SNOUT, light, 150, ow);
  p.ell(hx + 302, hy + 4, 10, 12, "#2a2426", 5); // mouth/nose tip
  if (tongue > 0.02) {
    const L = 260 * tongue, w = Math.sin(phase * 20) * 18;
    p.line([[hx + 300, hy + 10], [hx + 300 + L * 0.5, hy + 22 + w], [hx + 300 + L, hy + 30 - w]], "#e5708a", 9);
  }
  p.ell(hx - 10, hy - 52, 16, 18, A_FUR, 8); // small round ear
  lidEye(p, hx + 40, hy - 14, 1.0, eyes === "closed" || sleep, eyes === "wide");
  p.rot = null;
  if (sleep) { // the tail swings up and over the body like a blanket
    const k = Math.max(0, Math.min(1, blanket));
    antTail(p, light, 250, by - 20 - 40 * k, 1.25, -200 * k, 0);
  }
  if (rider) { // the baby on the back, its band lined up with the mother's
    g.save(); g.translate(330 - 0.45 * 130, by - 470); g.scale(0.45, 0.45);
    anteater(p, { mode: "stand", light, eyes: o.eyes, tongue: 0 });
    g.restore();
  }
  g.restore();
};
/** an ant hill / termite mound, 400 x 420, ground y = 395 */
export const mound = (p: Pen, o: { open?: number } = {}) => {
  const pts: P2[] = [[30, 395], [90, 220], [150, 90], [210, 40], [260, 90], [320, 220], [370, 395]];
  shape(p, pts, "#c48a52", rad(-120), 200, 10);
  p.clip(pts, () => { for (let k = 0; k < 9; k++) p.stroke([[60 + k * 35, 395], [100 + k * 26, 120 + (k % 3) * 40]], 5, "#a06a3a"); });
  if ((o.open ?? 0) > 0.05) p.ell(250, 190, 40 * (o.open ?? 0), 28 * (o.open ?? 0), "#4a2a1a", 6);
};
/** a few ants (unlit card) 200 x 120 */
export const ants = (p: Pen, t: number) => { for (let k = 0; k < 6; k++) { const x = 20 + ((k * 37 + t * 60) % 160), y = 30 + (k * 23) % 70; p.ell(x, y, 9, 6, "#2a1a14", 0); p.ell(x + 10, y, 6, 5, "#2a1a14", 0); } };

// ================================================================ ep29: el armadillo de nueve bandas
export type ArmMode = "stand" | "walk" | "sniff" | "dig" | "jump" | "float" | "bend";
export type ArmKind = "nine" | "three" | "baby";
export type ArmOpts = { mode?: ArmMode; kind?: ArmKind; phase?: number; light?: number; eyes?: "lid" | "closed" | "wide"; wet?: boolean; puff?: number; bend?: number };
export const ARM_W = 1000, ARM_H = 640; // ground y = 615, facing right
const ARM_COL: Record<ArmKind, { shell: string; band: string; skin: string; dark: string; scute: string }> = {
  nine: { shell: "#b49a80", band: "#8a705c", skin: "#e2c3ab", dark: "#6e5646", scute: "#c9b196" },
  three: { shell: "#c9a25e", band: "#94723a", skin: "#e6cfa6", dark: "#6e5430", scute: "#dcb978" },
  baby: { shell: "#e9b8a8", band: "#cc928a", skin: "#f3d2c4", dark: "#a8706a", scute: "#f2c8ba" },
};
/** the domed shell outline: top of a superellipse, flat skirt at the bottom (clockwise on screen) */
const domePts = (cx: number, cy: number, a: number, b: number, skirt: number): P2[] => {
  const out: P2[] = [];
  for (let i = 0; i <= 40; i++) { const t = Math.PI + (i / 40) * Math.PI, c = Math.cos(t), s = Math.sin(t); out.push([cx + a * Math.sign(c) * Math.abs(c) ** (2 / 2.4), cy + b * Math.sign(s) * Math.abs(s) ** (2 / 2.4)]); }
  out.push([cx + a * 0.98, cy + skirt], [cx + a * 0.5, cy + skirt + 10], [cx - a * 0.5, cy + skirt + 10], [cx - a * 0.98, cy + skirt]);
  return out;
};
export const armadillo = (p: Pen, o: ArmOpts = {}) => {
  const { mode = "stand", kind = "nine", phase = 0, light = rad(-120), eyes = "lid", wet = false, puff = 0, bend = 0 } = o;
  const C0 = ARM_COL[kind], ow = 11;
  const C = wet ? { ...C0, shell: mul(C0.shell, [0.8, 0.78, 0.82]), scute: mul(C0.scute, [0.8, 0.78, 0.82]) } : C0;
  const jump = mode === "jump", float = mode === "float", walk = mode === "walk", dig = mode === "dig";
  const nBands = kind === "three" ? 3 : kind === "baby" ? 9 : 9;
  const bob = walk ? Math.abs(Math.sin(phase * Math.PI * 2)) * -8 : 0;
  const cx = 470, cy = 470 + bob, a = 250, b = 210, skirt = 40;
  const sw = walk ? Math.sin(phase * Math.PI * 2) : dig ? Math.sin(phase * Math.PI * 2 * 3) : 0;
  const footY = 615;
  // tail behind everything: tapering ringed cone
  const tailLen = kind === "three" ? 90 : 230;
  const tx0 = cx - a + 25, ty0 = cy + 10, tup = jump ? -40 : float ? -60 : 0;
  const tail: P2[] = [[tx0, ty0 - 34], [tx0 - tailLen * 0.55, ty0 + 30 + tup * 0.5], [tx0 - tailLen, ty0 + 70 + tup], [tx0 - tailLen + 6, ty0 + 84 + tup], [tx0 - tailLen * 0.5, ty0 + 66 + tup * 0.5], [tx0 + 10, ty0 + 36]];
  shape(p, tail, C.shell, light, 150, 9);
  p.clip(tail, () => { for (let k = 1; k < 8; k++) { const u = k / 8; p.stroke([[tx0 - tailLen * u, ty0 - 30 + 90 * u + tup * u], [tx0 - tailLen * u + 6, ty0 + 50 + 30 * u + tup * u]], 5, C.band); } });
  p.inkRing(tail, 9, thickAngle(light), 0.45);
  // legs
  const legs = (far: boolean) => {
    if (float) { // paddling legs sticking out under the inflated belly
      for (const [x, s] of [[cx - 140, 1], [cx + 140, -1]] as [number, number][]) { const k = Math.sin(phase * 10 + s + (far ? 1 : 0)) * 20; shape(p, sup(x + k + (far ? 30 : 0), cy + 150, 26, 40, 2.3, 20 * s), far ? mul(C.skin, [0.8, 0.8, 0.85]) : C.skin, light, 40, 8); }
      return;
    }
    const col = far ? mul(C.dark, [0.85, 0.85, 0.9]) : C.dark;
    for (const [x0, sgn, front] of [[cx - 150 + (far ? 40 : 0), 1, false], [cx + 130 + (far ? 40 : 0), -1, true]] as [number, number, boolean][]) {
      const s = sgn * (far ? -1 : 1) * sw * 22;
      let top = cy + 20, foot = footY, dx = s;
      if (jump) { foot = cy + 200; dx = front ? 30 : -30; }
      if (dig && front && !far) { foot = footY - 70 - 40 * Math.max(0, sw); dx = 50 + 30 * sw; }
      const pts: P2[] = [[x0 - 34, top], [x0 + 34, top], [x0 + 28 + dx, foot - 18], [x0 - 28 + dx, foot - 18]];
      shape(p, pts, col, light, 50, 9);
      for (const d of [-18, 0, 18]) p.poly([[x0 + dx + d - 7, foot - 22], [x0 + dx + d + 9, foot - 22], [x0 + dx + d + 20, foot + (jump ? -4 : 0)], [x0 + dx + d - 2, foot - 4]], "#efe4c8", 5);
    }
  };
  legs(true);
  // inflated belly (swallowed air) under the shell
  if (float || puff > 0.01) { const k = float ? 1 : puff; shape(p, sup(cx + 10, cy + skirt + 40 * k, a * 0.85, 60 + 70 * k, 2.1), C.skin, light, 200, ow, SH_PALE); }
  // shell (bend: the front half tips down at the bands, like an accordion)
  const dome = domePts(cx, cy, a, b, skirt);
  const bandL = kind === "three" ? cx - 70 : cx - 110, bandR = kind === "three" ? cx + 70 : cx + 130;
  if (bend > 0.01) p.rot = [rad(14 * bend), bandL, cy + skirt];
  shape(p, dome, C.shell, light, a, ow);
  p.clip(dome, () => {
    // skin-coloured hairy skirt along the bottom edge
    p.poly([[cx - a - 10, cy + skirt - 18], [cx + a + 10, cy + skirt - 18], [cx + a + 10, cy + skirt + 30], [cx - a - 10, cy + skirt + 30]], mul(C.shell, [0.86, 0.84, 0.86]), 0);
    // scutes on the shoulder and hip shields: little rounded tiles in rows
    for (let r = 0; r < 6; r++) for (let k = 0; k < 14; k++) {
      const y = cy - b + 40 + r * 42, x = cx - a + 20 + k * 38 + (r % 2) * 19;
      if (x > bandL - 10 && x < bandR + 10) continue;
      p.ell(x, y, 13, 11, C.scute, 3, 0, 360);
    }
    // the bands: curved stripes across the middle, each with a row of small tiles
    const n = nBands, wB = (bandR - bandL) / n;
    for (let i = 0; i < n; i++) {
      const x = bandL + (i + 0.5) * wB;
      const pts: P2[] = []; for (let j = 0; j <= 12; j++) { const u = j / 12; pts.push([x + Math.sin(u * Math.PI) * 6, cy - b - 10 + u * (b + skirt + 20)]); }
      p.stroke(pts, 7, C.band);
      for (let j = 0; j < 5; j++) p.ell(x - wB * 0.28, cy - b + 50 + j * 46, wB * 0.16, 12, mul(C.scute, [0.95, 0.93, 0.95]), 2.5);
    }
  });
  p.inkRing(dome, ow, thickAngle(light), 0.45);
  // head: shielded wedge with a long pointed snout, tall ears
  const tilt = mode === "sniff" ? 26 + 5 * Math.sin(phase * 9) : dig ? 34 : jump ? -18 : float ? -10 : 6;
  const hx = cx + a - 30, hy = cy - 10;
  p.rot = [rad(tilt + 14 * bend), hx, hy];
  const earH = kind === "three" ? 40 : 82;
  const ear = sup(hx + 30, hy - 70 - earH * 0.4, 26, earH * 0.55, 2.0, -20);
  shape(p, ear, C.skin, light, 50, 8, SH_PALE);
  p.clip(ear, () => p.ell(hx + 36, hy - 70 - earH * 0.4, 12, earH * 0.4, mul(C.skin, [0.82, 0.7, 0.72]), 0, 0, 360, -20));
  p.inkRing(ear, 8, thickAngle(light), 0.45);
  const head: P2[] = [[hx - 20, hy - 70], [hx + 70, hy - 66], [hx + 190, hy - 14], [hx + 236, hy + 14], [hx + 232, hy + 34], [hx + 190, hy + 40], [hx + 60, hy + 56], [hx - 20, hy + 50]];
  shape(p, head, C.skin, light, 140, ow, SH_PALE);
  p.clip(head, () => { // the head shield on top
    p.poly([[hx - 30, hy - 80], [hx + 200, hy - 30], [hx + 200, hy - 8], [hx + 120, hy - 14], [hx - 30, hy - 10]], C.shell, 0);
    for (let k = 0; k < 5; k++) p.ell(hx + 10 + k * 34, hy - 50 + k * 8, 11, 9, C.scute, 3);
  });
  p.inkRing(head, ow, thickAngle(light), 0.45);
  p.ell(hx + 228, hy + 22, 11, 12, mul(C.skin, [0.7, 0.5, 0.52]), 5); // nose tip
  const s = kind === "baby" ? 1.35 : 1.05;
  lidEye(p, hx + 74, hy - 8, s, eyes === "closed", eyes === "wide" || jump);
  p.rot = null;
  legs(false);
  if (wet) for (const [x, y] of [[cx - 80, cy - b + 10], [cx + 120, cy - b + 30]] as P2[]) p.ell(x, y, 6, 9, "#cfeaff", 3);
};
/** a three-banded armadillo rolled into a ball, 520 x 520, ground y = 495; close 0..1 brings head + tail shields into the gap */
export const triBall = (p: Pen, o: { light?: number; close?: number; spin?: number } = {}) => {
  const { light = rad(-120), close = 1, spin = 0 } = o, C = ARM_COL.three, cx = 260, cy = 290, R = 200;
  p.rot = [spin, cx, cy];
  const ball = sup(cx, cy, R, R, 2, 0);
  shape(p, ball, C.shell, light, R, 11);
  p.clip(ball, () => {
    for (let r = 0; r < 10; r++) for (let k = 0; k < 10; k++) { const x = cx - R + 20 + k * 42 + (r % 2) * 21, y = cy - R + 20 + r * 42; p.ell(x, y, 15, 13, C.scute, 3); }
    for (const dx of [-40, 0, 40]) p.stroke([[cx + dx - 30, cy - R], [cx + dx + 20, cy], [cx + dx - 30, cy + R]], 9, C.band);
  });
  p.inkRing(ball, 11, thickAngle(light), 0.45);
  // the gap at the front is plugged by the head shield (top) and the tail shield (bottom): like a door
  const k = Math.max(0, Math.min(1, close));
  const gx = cx + R * 0.72, gy = cy + 10;
  p.poly([[gx - 10 + 40 * (1 - k), gy - 70 - 40 * (1 - k)], [gx + 70, gy - 40], [gx + 60, gy + 4], [gx - 20 + 40 * (1 - k), gy]], C.scute, 8);
  p.poly([[gx - 20 + 40 * (1 - k), gy + 6], [gx + 60, gy + 8], [gx + 40, gy + 70 + 40 * (1 - k)], [gx - 16 + 40 * (1 - k), gy + 64]], mul(C.scute, [0.9, 0.88, 0.9]), 8);
  p.rot = null;
};
/** crocodile (side, facing right, resting on the bank), 1300 x 420, ground y = 395 */
export const CROC_W = 1300, CROC_H = 420;
export const croc = (p: Pen, o: { light?: number; open?: number } = {}) => {
  const { light = rad(-120), open = 0 } = o, col = "#5e8a4a", belly = "#c9d38a", dark = "#3f6236";
  const leg = (x: number, c: string) => { p.poly([[x - 26, 320], [x + 26, 320], [x + 44, 392], [x - 6, 392]], c, 8); for (const d of [0, 16, 32]) p.stroke([[x + d, 392], [x + d + 12, 396]], 6); };
  for (const x of [400, 780]) leg(x, mul(col, [0.8, 0.8, 0.85]));
  const tail: P2[] = [[60, 330], [330, 250], [340, 360], [70, 350]];
  shape(p, tail, col, light, 150, 9);
  const body = sup(560, 300, 260, 70, 2.6);
  shape(p, body, col, light, 260, 10);
  p.clip(body, () => { p.ell(560, 360, 250, 30, belly, 0); for (let k = 0; k < 11; k++) p.poly([[340 + k * 42, 236], [358 + k * 42, 214], [376 + k * 42, 236]], dark, 4); });
  p.inkRing(body, 10, thickAngle(light), 0.45);
  for (let k = 0; k < 6; k++) p.poly([[90 + k * 42, 304 - k * 9], [106 + k * 42, 284 - k * 9], [122 + k * 42, 300 - k * 9]], dark, 4);
  // head + jaws
  p.rot = [rad(-14 * open), 830, 300];
  p.poly([[780, 236], [1000, 258], [1240, 288], [1256, 310], [780, 318]], col, 10);
  for (const x of [1010, 1150]) p.dot(x, 268 + (x - 1000) * 0.1, 6, dark);
  p.rot = null;
  p.poly([[800, 320], [1250, 322], [1240, 345], [820, 352]], mul(col, [0.9, 0.92, 0.9]), 10);
  for (let k = 0; k < 8; k++) p.poly([[880 + k * 44, 320], [892 + k * 44, 338], [904 + k * 44, 320]], "#fff", 3);
  p.ell(900, 262, 26, 20, col, 8); lidEye(p, 902, 262, 0.9);
  for (const x of [340, 720]) leg(x, col);
};
/** a wooden table (side), 600 x 520, ground y = 495, top at y ~ 210 (75 cm when m = 0.0026) */
export const table = (p: Pen) => {
  p.poly([[40, 200], [560, 200], [560, 236], [40, 236]], "#c8843f", 9);
  for (const x of [80, 490]) p.poly([[x, 236], [x + 30, 236], [x + 30, 495], [x, 495]], "#a8692f", 8);
  p.poly([[110, 270], [490, 270], [490, 290], [110, 290]], "#a8692f", 6);
};
/** dirt clods flying from the claws (unlit), 300 x 240, t = 0..1 */
export const dirt = (p: Pen, t: number) => { for (let k = 0; k < 7; k++) { const u = (t + k / 7) % 1, x = 40 + 240 * u, y = 200 - 260 * u + 300 * u * u; p.ell(x - k * 6, y, 14 - k, 11 - k, "#7a5232", 4); } };
/** a football (soccer ball), 300 x 320, ground y = 295 */
export const football = (p: Pen, o: { spin?: number } = {}) => {
  const cx = 150, cy = 165, R = 130, s = o.spin ?? 0;
  p.ell(cx, cy, R, R, "#fbfbf6", 10);
  const pent = (x: number, y: number, r: number, a0: number): P2[] => Array.from({ length: 5 }, (_, i) => [x + r * Math.cos(a0 + i * 1.2566), y + r * Math.sin(a0 + i * 1.2566)] as P2);
  p.clip(sup(cx, cy, R, R, 2), () => {
    p.poly(pent(cx, cy, 38, s - Math.PI / 2), "#2a2426", 0);
    for (let i = 0; i < 5; i++) { const a = s - Math.PI / 2 + i * 1.2566 + 0.628; p.poly(pent(cx + Math.cos(a) * 112, cy + Math.sin(a) * 112, 36, a), "#2a2426", 0); p.stroke([[cx + Math.cos(a - 0.628) * 38, cy + Math.sin(a - 0.628) * 38], [cx + Math.cos(a - 0.628) * 90, cy + Math.sin(a - 0.628) * 90]], 5); }
  });
  p.ell(cx, cy, R, R, null, 10);
  p.arc(cx - 50, cy - 60, 40, 30, 200, 280, 10, "#ffffff");
};

// ================================================================ ep32: la nutria marina (sea otter)
// design 1000 x 640, facing right. Float modes ("back", "swim", "dive") draw nothing below the waterline WL = 545
// (place the card at y = OT_FLOAT_Y so WL sits on the water); "sit" stands on the ground line y = 615.
export type OtMode = "back" | "swim" | "dive" | "sit";
export type OtPaws = "chest" | "rub" | "bang" | "eat" | "hold" | "hug" | "up";
export type OtItem = null | "rock" | "clam" | "crab" | "urchin" | "rockclam" | "broken";
export type OtOpts = { mode?: OtMode; paws?: OtPaws; phase?: number; light?: number; eyes?: "lid" | "closed" | "wide" | "open"; item?: OtItem;
  chestRock?: boolean; pup?: boolean; kelp?: number; pouch?: number; dive?: number; fluff?: number; wet?: boolean; mouth?: number };
export const OT_W = 1000, OT_H = 640, OT_WL = 545;
const OT = { fur: "#6e4a34", dark: "#4f3324", belly: "#8a6044", face: "#e3cfb0", faceD: "#c9ae8a", nose: "#2a1a1a", pad: "#3a2620" };
const otEye = (p: Pen, x: number, y: number, s: number, e: "lid" | "closed" | "wide" | "open") => {
  if (e === "closed") { p.arc(x, y + 2 * s, 9 * s, 5 * s, 20, 160, 4.2 * s); return; }
  if (e === "wide" || e === "open") { p.ell(x, y, 8.5 * s, 9.5 * s, INK, 0); p.ell(x + 2.5 * s, y - 3 * s, 2.6 * s, 2.6 * s, "#ffffff", 0); return; }
  lidEye(p, x, y, s);
};
/** the held / carried things: rock, clam, crab, urchin (centred at x, y, size s) */
export const otThing = (p: Pen, kind: OtItem, x: number, y: number, s = 1, light = rad(-120)) => {
  if (!kind) return;
  if (kind === "rock" || kind === "rockclam") shape(p, sup(x, y + (kind === "rockclam" ? 18 * s : 0), 46 * s, 28 * s, 2.3, -8), "#8e96a4", light, 46 * s, 7 * s, SH_PALE);
  if (kind === "clam" || kind === "rockclam" || kind === "broken") {
    const cy = y - (kind === "rockclam" ? 20 * s : 0);
    if (kind === "broken") { // two open halves + the food inside
      p.ell(x - 30 * s, cy, 30 * s, 20 * s, "#e9d7b4", 6 * s, 0, 360, -30); p.ell(x + 30 * s, cy, 30 * s, 20 * s, "#e9d7b4", 6 * s, 0, 360, 30);
      p.ell(x, cy + 2 * s, 18 * s, 12 * s, "#f4a9a0", 5 * s); return;
    }
    const pts: P2[] = []; for (let i = 0; i <= 20; i++) { const a = Math.PI + (i / 20) * Math.PI; pts.push([x + 38 * s * Math.cos(a), cy + 30 * s * Math.sin(a)]); }
    pts.push([x + 30 * s, cy + 12 * s], [x - 30 * s, cy + 12 * s]);
    shape(p, pts, "#e9d7b4", light, 40 * s, 6 * s, SH_PALE);
    for (const d of [-20, -7, 7, 20]) p.stroke([[x, cy + 10 * s], [x + d * s * 1.4, cy - 24 * s]], 3 * s, "#b89a72");
  }
  if (kind === "crab") {
    for (const sg of [-1, 1]) for (let k = 0; k < 3; k++) p.stroke([[x + sg * 26 * s, y + (k * 8 - 4) * s], [x + sg * (48 + k * 4) * s, y + (10 + k * 10) * s]], 6 * s, "#c8452e");
    for (const sg of [-1, 1]) { p.stroke([[x + sg * 24 * s, y - 8 * s], [x + sg * 44 * s, y - 30 * s]], 7 * s, "#c8452e"); p.ell(x + sg * 50 * s, y - 38 * s, 14 * s, 11 * s, "#e0573a", 5 * s); }
    shape(p, sup(x, y, 34 * s, 22 * s, 2.2), "#e0573a", light, 34 * s, 7 * s);
    for (const sg of [-1, 1]) p.dot(x + sg * 10 * s, y - 16 * s, 5 * s, INK);
  }
  if (kind === "urchin") urchinAt(p, x, y, 30 * s);
};
const urchinAt = (p: Pen, x: number, y: number, r: number, t = 0) => {
  for (let i = 0; i < 22; i++) { const a = (i / 22) * Math.PI * 2 + 0.1 * Math.sin(t * 3 + i), L = r * (1.55 + 0.12 * ((i * 7) % 3)); p.stroke([[x + r * 0.6 * Math.cos(a), y + r * 0.6 * Math.sin(a)], [x + L * Math.cos(a), y + L * Math.sin(a)]], Math.max(2.5, r * 0.11), "#4a2a66"); }
  p.ell(x, y, r, r * 0.92, "#7b4aa0", Math.max(3, r * 0.14));
  p.ell(x - r * 0.3, y - r * 0.35, r * 0.28, r * 0.2, "#a47ac8", 0);
};
/** fluffy outline: superellipse with little scallops (pup fur) */
const fluffy = (cx: number, cy: number, a: number, b: number, n = 26, amp = 0.06): P2[] => {
  const base = sup(cx, cy, a, b, 2.1, 0, 96);
  return base.map(([x, y], i) => { const k = 1 + amp * Math.abs(Math.sin((i / 96) * Math.PI * n)); return [cx + (x - cx) * k, cy + (y - cy) * k] as P2; });
};
export const seaOtter = (p: Pen, o: OtOpts = {}) => {
  const { mode = "back", paws = "chest", phase = 0, light = rad(-120), eyes = "lid", item = null, chestRock = false, pup = false, kelp = 0, pouch = 0, dive = 0, fluff = 0, wet = true, mouth = 0 } = o;
  const C = { ...OT }, ow = 11;
  const WL = OT_WL, g = p.g;
  const ripples = (x0: number, x1: number) => { for (let k = 0; k < 3; k++) { const y = WL - 4 + k * 0; const xa = x0 - k * 40, xb = x1 + k * 40; const pts: P2[] = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push([xa + (xb - xa) * u, y - 3 * Math.sin(u * 20 + phase * 4 + k)]); } p.stroke(pts, 7 - k * 2, k === 0 ? "#eaf8ff" : "#cbeefc"); } };
  if (mode === "sit") { otterSit(p, o); return; }
  g.save(); g.beginPath(); g.rect(-50, -50, OT_W + 100, WL + 50); g.clip();
  if (mode === "back") {
    const bob = Math.sin(phase * 2.2) * 5, by = 492 + bob;
    // tail: flat paddle lying on the water to the left
    shape(p, sup(170, WL - 14 + bob * 0.3, 120, 24, 2.2, -4), C.dark, light, 120, 9);
    // hind flippers sticking up out of the water
    const fl = (x: number, y: number, r: number, c: string) => { const pts = sup(x, y, 30, 60, 2.0, r); shape(p, pts, c, light, 60, 8); for (const d of [-12, 0, 12]) p.stroke([[x + d * 0.6, y + 30], [x + d, y - 40]], 3, mul(c, [0.8, 0.8, 0.85])); };
    fl(300, by - 84 + Math.sin(phase * 3) * 6, -28, mul(C.dark, [0.85, 0.85, 0.9]));
    fl(345, by - 74 + Math.sin(phase * 3 + 1) * 6, -12, C.dark);
    // body: long belly-up barrel
    const body = sup(530, by, 300, 96, 2.3, 0);
    shape(p, body, C.fur, light, 300, ow);
    p.clip(body, () => { p.ell(560, by - 88, 250, 40, C.belly, 0); if (fluff > 0) for (let k = 0; k < 18; k++) p.arc(330 + k * 24, by - 60 + 14 * Math.sin(k * 1.7), 14, 7, 200, 340, 4, mul(C.belly, [1.15, 1.1, 1.05])); });
    p.inkRing(body, ow, thickAngle(light), 0.45);
    for (const [x, y] of [[380, by - 40], [470, by - 60], [560, by - 64], [640, by - 50]] as P2[]) p.arc(x, y, 22, 8, 200, 330, 4, mul(C.fur, [0.78, 0.74, 0.78]));
    // kelp wrapped across the belly (0..1 = how far round)
    if (kelp > 0.01) { // kelp draped across the belly like a blanket, trailing off into the water
      const k = Math.min(1, kelp), xa = 700 - 380 * k;
      for (const [dy, col] of [[-4, "#8a7a2c"], [24, "#a08c34"]] as [number, string][]) {
        const pts: P2[] = []; for (let i = 0; i <= 16; i++) { const x = 700 - (700 - xa) * (i / 16); pts.push([x, by - 92 + dy + 8 * Math.sin(i * 0.9 + phase)]); }
        p.band(pts, col, 26, 5, "round");
      }
      if (k > 0.5) for (const [lx, r] of [[640, -25], [540, 20], [440, -15]] as number[][]) p.ell(lx, by - 104, 30, 11, "#b09a40", 5, 0, 360, r);
      p.band([[xa, by - 80], [xa - 80, WL - 10], [xa - 260, WL - 4]], "#8a7a2c", 22, 5, "round");
    }
    if (chestRock) otThing(p, "rock", 600, by - 100, 1, light);
    if (pup) otterPup(p, { light, x: 560, y: by - 120, s: 0.62, eyes: eyes === "closed" ? "closed" : "lid", phase, onMom: true });
    // head: raised, facing the camera three-quarters, pale face
    const hx = 815, hy = 398 + bob;
    const head = sup(hx, hy, 98, 88, 2.1, -6);
    p.ell(hx - 76, hy - 70, 20, 16, C.face, 8); // ear
    shape(p, head, C.face, light, 98, ow, SH_PALE);
    p.clip(head, () => { p.ell(hx - 80, hy + 50, 80, 60, C.faceD, 0); });
    p.inkRing(head, ow, thickAngle(light), 0.45);
    // muzzle + nose + whiskers
    p.ell(hx + 42, hy + 36, 48, 32, "#f1e2c8", 7);
    p.ell(hx + 50, hy + 18, 17, 12, C.nose, 0);
    if (mouth > 0.05) p.ell(hx + 44, hy + 56, 14, 10 * mouth + 4, "#5a2028", 5); else p.arc(hx + 44, hy + 46, 14, 9, 20, 160, 4.5);
    for (const sg of [-1, 1]) for (let k = 0; k < 3; k++) p.stroke([[hx + 42 + sg * 30, hy + 32 + k * 8], [hx + 42 + sg * 78, hy + 24 + k * 14]], 2.5, "#f8f2e6");
    otEye(p, hx - 12, hy - 14, 1.25, eyes); otEye(p, hx + 56, hy - 18, 1.15, eyes);
    // front paws
    const paw = (x: number, y: number) => { p.ell(x, y, 26, 20, C.dark, 8); };
    const arm = (x0: number, y0: number, x1: number, y1: number) => { p.band([[x0, y0], [x1, y1]], C.fur, 34, 8, "round"); paw(x1, y1); };
    if (paws === "chest" || paws === "hug") { arm(640, by - 60, 690, by - 98); arm(700, by - 50, 740, by - 92); otThing(p, item, 715, by - 118, 0.9, light); }
    if (paws === "rub") { const k = Math.sin(phase * 10) * 26; arm(660, by - 60, 560 + k, by - 112); arm(710, by - 50, 630 - k, by - 104);
      for (let j = 0; j < 5; j++) p.arc(470 + j * 40, by - 100 - 6 * Math.sin(phase * 10 + j), 16, 8, 200, 340, 4, mul(C.belly, [1.2, 1.12, 1.05])); }
    if (paws === "eat") { const k = Math.abs(Math.sin(phase * 6)) * 10; otThing(p, item, hx + 30, hy + 80 - k, 0.75, light); arm(690, by - 60, hx + 10, hy + 86 - k); arm(720, by - 50, hx + 58, hy + 84 - k); }
    if (paws === "bang") { // clam held up, banged down onto the chest rock
      const u = 0.5 + 0.5 * Math.cos(phase * Math.PI * 2 * 1.6), y = by - 130 - 120 * u;
      otThing(p, "rock", 600, by - 100, 1, light);
      otThing(p, item ?? "clam", 612, y - 40, 0.9, light); arm(640, by - 60, 590, y - 20); arm(700, by - 50, 640, y - 14);
    }
    if (paws === "up") { otThing(p, item, 680, by - 230, 1.0, light); arm(640, by - 60, 650, by - 200); arm(700, by - 50, 712, by - 196); }
    if (paws === "hold") { arm(700, by - 50, 740, by - 92); arm(600, by - 70, 520, by - 200); }
    ripples(40, 960);
  }
  if (mode === "swim") { // belly down: back hump, head up and forward, wake behind
    const bob = Math.sin(phase * 6) * 4, by = 548 + bob;
    const body = sup(480, by, 300, 86, 2.3, 0);
    shape(p, body, C.fur, light, 300, ow);
    p.band([[180, by - 10], [60, by - 4]], C.dark, 30, 7, "round");
    const hx = 835, hy = 462 + bob;
    p.ell(hx - 60, hy - 64, 18, 15, C.face, 8);
    const head = sup(hx, hy, 86, 76, 2.1, 8); shape(p, head, C.face, light, 86, ow, SH_PALE);
    p.clip(head, () => p.ell(hx - 70, hy + 40, 70, 60, C.faceD, 0)); p.inkRing(head, ow, thickAngle(light), 0.45);
    p.ell(hx + 62, hy + 20, 38, 28, "#f1e2c8", 7); p.ell(hx + 84, hy + 4, 15, 11, C.nose, 0);
    for (let k = 0; k < 3; k++) p.stroke([[hx + 80, hy + 24 + k * 8], [hx + 140, hy + 16 + k * 14]], 2.5, "#f8f2e6");
    otEye(p, hx + 18, hy - 18, 1.2, eyes);
    otThing(p, item, hx + 70, hy + 60, 0.8, light);
    for (let k = 0; k < 4; k++) { const x = 200 - k * 50; p.stroke([[x, WL - 6 - k * 2], [x - 60, WL - 18 - k * 6]], 5, "#eaf8ff"); p.stroke([[x, WL - 2], [x - 60, WL + 8]], 5, "#eaf8ff"); }
    ripples(120, 940);
  }
  if (mode === "dive") { // head first down: rump, tail and flippers up out of the water, dive = 0..1 (1 = nearly gone)
    const d = Math.min(1, dive), sink = d * 150;
    const rump = sup(520, WL - 50 + sink, 130, 96, 2.2, -30);
    shape(p, rump, C.fur, light, 130, ow);
    shape(p, sup(410, WL - 190 + sink * 0.8, 34, 110, 2.2, -28), C.dark, light, 110, 9);
    for (const [x, y, r] of [[560, WL - 170, 20], [630, WL - 150, 44]] as number[][]) { const pts = sup(x, y + sink, 40, 78, 2.0, r); shape(p, pts, C.dark, light, 64, 8); }
    for (let k = 0; k < 7; k++) { const a = Math.PI + (k / 6) * Math.PI, r = 180 + 30 * Math.sin(phase * 8 + k); p.ell(520 + r * Math.cos(a) * 1.1, WL - 20 + r * 0.25 * Math.sin(a), 14, 10, "#eaf8ff", 4); }
    ripples(200, 840);
  }
  g.restore();
  if (wet && mode !== "dive") for (const [x, y] of [[420, 400], [700, 380]] as P2[]) p.ell(x, y, 5, 8, "#cfeaff", 3);
};
/** sitting upright on a rock, front view (ground y = 615); pouch 0..1 lifts the near arm and shows the skin pocket */
const otterSit = (p: Pen, o: OtOpts) => {
  const { paws = "chest", phase = 0, light = rad(-120), eyes = "lid", item = null, pouch = 0, fluff = 0, mouth = 0 } = o;
  const C = OT, ow = 11, cx = 500;
  shape(p, sup(cx + 170, 596, 130, 24, 2.2, 4), C.dark, light, 130, 9); // tail on the ground
  for (const sg of [-1, 1]) { const x = cx + sg * 80; shape(p, sup(x, 600, 60, 20, 2.2), C.dark, light, 60, 8); }
  const body = sup(cx, 420, 160, 190, 2.2, 0);
  shape(p, body, C.fur, light, 190, ow);
  p.clip(body, () => { p.ell(cx, 450, 110, 150, C.belly, 0); if (fluff > 0) for (let k = 0; k < 14; k++) p.arc(cx - 120 + (k % 7) * 40, 360 + Math.floor(k / 7) * 80, 16, 8, 200, 340, 4, mul(C.belly, [1.2, 1.12, 1.05])); });
  p.inkRing(body, ow, thickAngle(light), 0.45);
  // pouch: loose fold of skin under the near arm with the rock + a clam inside
  const k = Math.min(1, Math.max(0, pouch));
  if (k > 0.01) {
    const px = cx + 95, py = 400;
    shape(p, sup(px, py, 60 * (0.6 + 0.4 * k), 56 * (0.6 + 0.4 * k), 2.1, 0), mul(C.belly, [1.08, 1.02, 1.0]), light, 60, 8, SH_PALE);
    p.arc(px, py - 20, 44 * k, 18 * k, 190, 350, 7, C.dark);
    otThing(p, "rock", px - 6, py - 26 - 20 * k, 0.6 * k, light); otThing(p, "clam", px + 22, py - 24 - 10 * k, 0.5 * k, light);
  }
  // head
  const hy = 182 + Math.sin(phase * 2) * 3;
  for (const sg of [-1, 1]) p.ell(cx + sg * 82, hy - 66, 20, 16, C.face, 8);
  const head = sup(cx, hy, 104, 92, 2.1, 0);
  shape(p, head, C.face, light, 104, ow, SH_PALE); p.inkRing(head, ow, thickAngle(light), 0.45);
  p.ell(cx, hy + 40, 54, 34, "#f1e2c8", 7); p.ell(cx, hy + 22, 18, 12, C.nose, 0);
  if (mouth > 0.05) p.ell(cx, hy + 58, 14, 10 * mouth + 4, "#5a2028", 5); else p.arc(cx, hy + 48, 14, 9, 20, 160, 4.5);
  for (const sg of [-1, 1]) for (let j = 0; j < 3; j++) p.stroke([[cx + sg * 34, hy + 36 + j * 8], [cx + sg * 92, hy + 28 + j * 14]], 2.5, "#f8f2e6");
  otEye(p, cx - 40, hy - 14, 1.25, eyes); otEye(p, cx + 40, hy - 14, 1.25, eyes);
  // arms
  const paw = (x: number, y: number) => p.ell(x, y, 26, 20, C.dark, 8);
  const arm = (x0: number, y0: number, x1: number, y1: number) => { p.band([[x0, y0], [x1, y1]], C.fur, 36, 8, "round"); paw(x1, y1); };
  if (paws === "rub") { const j = Math.sin(phase * 10) * 14; arm(cx - 110, 320, cx - 80 + j, hy + 40); arm(cx + 110, 320, cx + 80 - j, hy + 40); }
  else if (paws === "up") { otThing(p, item, cx, 250, 1.1, light); arm(cx - 110, 330, cx - 44, 270); arm(cx + 110, 330, cx + 44, 270); }
  else {
    arm(cx - 110, 320, cx - 40, 380);
    if (k > 0.01) arm(cx + 110, 320, cx + 190, 250 - 20 * k); else arm(cx + 110, 320, cx + 40, 380);
    otThing(p, item, cx, 360, 0.9, light);
  }
};
/** pup: a fluffy tan ball with a big head (floats high "like a cork"); x, y = centre, s = scale */
export const otterPup = (p: Pen, o: { light?: number; x?: number; y?: number; s?: number; eyes?: "lid" | "closed" | "wide" | "open"; phase?: number; onMom?: boolean } = {}) => {
  const { light = rad(-120), x = 500, y = 440, s = 1, eyes = "lid", phase = 0 } = o, fur = "#b48a62", face = "#ecdcc0";
  const bob = Math.sin(phase * 3) * 4 * s;
  const body = fluffy(x - 40 * s, y + bob, 150 * s, 92 * s, 30, 0.07);
  shape(p, body, fur, light, 150 * s, 9 * s, SH_PALE);
  const hx = x + 110 * s, hy = y - 40 * s + bob;
  for (const sg of [-1, 1]) p.ell(hx + sg * 56 * s, hy - 60 * s, 14 * s, 12 * s, face, 6 * s);
  const head = fluffy(hx, hy, 86 * s, 80 * s, 24, 0.06);
  shape(p, head, face, light, 86 * s, 9 * s, SH_PALE);
  p.ell(hx, hy + 30 * s, 36 * s, 24 * s, "#f8eedc", 6 * s); p.ell(hx, hy + 16 * s, 13 * s, 9 * s, OT.nose, 0);
  p.arc(hx, hy + 38 * s, 10 * s, 7 * s, 20, 160, 4 * s);
  otEye(p, hx - 30 * s, hy - 12 * s, 1.15 * s, eyes); otEye(p, hx + 30 * s, hy - 12 * s, 1.15 * s, eyes);
};
/** a pup floating on its own (cork), 1000 x 640 card, waterline OT_WL */
export const pupFloat = (p: Pen, o: { light?: number; phase?: number; eyes?: "lid" | "closed" | "wide" | "open" } = {}) => {
  const g = p.g, ph = o.phase ?? 0; g.save(); g.beginPath(); g.rect(-50, -50, OT_W + 100, OT_WL + 50); g.clip();
  otterPup(p, { light: o.light, x: 480, y: OT_WL - 70 + Math.sin(ph * 2.4) * 10, s: 1.35, eyes: o.eyes, phase: ph });
  for (let k = 0; k < 2; k++) { const pts: P2[] = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push([140 + 700 * u, OT_WL - 4 - 3 * Math.sin(u * 20 + ph * 4 + k)]); } p.stroke(pts, 7 - k * 2, "#eaf8ff"); }
  g.restore();
};
/** two otters floating side by side holding paws (1000 x 900 card, waterline 800) */
export const OTPAIR_W = 1000, OTPAIR_H = 900;
export const otterPair = (p: Pen, o: { light?: number; phase?: number; eyes?: "lid" | "closed" } = {}) => {
  const g = p.g, ph = o.phase ?? 0;
  g.save(); g.translate(60, 140); g.scale(0.86, 0.86); seaOtter(p, { mode: "back", paws: "chest", light: o.light, phase: ph + 1.3, eyes: o.eyes ?? "closed" }); g.restore();
  g.save(); g.translate(0, 255); seaOtter(p, { mode: "back", paws: "chest", light: o.light, phase: ph, eyes: o.eyes ?? "closed" }); g.restore();
  // the joined paws between them (back otter's arm reaches down, front otter's reaches up)
  p.band([[560, 520], [566, 618]], OT.fur, 30, 7, "round"); p.band([[590, 690], [575, 632]], OT.fur, 34, 8, "round");
  p.ell(566, 622, 26, 20, OT.dark, 8); p.ell(578, 634, 26, 20, OT.dark, 8);
};
/** a sea urchin on a rock top (200 x 200, ground y = 175); chew 0..1 wiggles the spines */
export const urchin = (p: Pen, o: { t?: number } = {}) => urchinAt(p, 100, 130, 42, o.t ?? 0);
/** a floating kelp mat seen from above (512 x 512, flat card): blades + round floats; k = 0..1 size (eaten -> regrown) */
export const kelpMat = (p: Pen, seed: number, k = 1) => {
  if (k <= 0.02) return;
  const cx = 256, cy = 256;
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + seed, L = (120 + 90 * hh2(i, seed)) * k;
    const pts: P2[] = []; for (let j = 0; j <= 8; j++) { const u = j / 8; pts.push([cx + Math.cos(a + 0.3 * Math.sin(u * 4 + i)) * L * u, cy + Math.sin(a + 0.3 * Math.sin(u * 4 + i)) * L * u]); }
    p.band(pts, i % 2 ? "#8a7a2c" : "#a08c34", 30 * k + 6, 5, "round");
  }
  for (let i = 0; i < 6; i++) { const a = i * 1.1 + seed; p.ell(cx + Math.cos(a) * 60 * k, cy + Math.sin(a) * 60 * k, 16 * k + 4, 16 * k + 4, "#b09a40", 5); }
};
const hh2 = (i: number, s: number) => { const v = Math.sin(i * 91.7 + s * 47.3) * 43758.5453; return v - Math.floor(v); };
/** a standing kelp stalk poking up from the water (300 x 900, waterline at y 860): stipe + float bulb + blades */
export const kelpStalk = (p: Pen, o: { k?: number; t?: number; seed?: number } = {}) => {
  const k = Math.max(0, Math.min(1, o.k ?? 1)), t = o.t ?? 0, s = o.seed ?? 0; if (k < 0.03) return;
  const top = 860 - 760 * k, sway = Math.sin(t * 1.3 + s) * 18 * k;
  const stem: P2[] = []; for (let j = 0; j <= 10; j++) { const u = j / 10; stem.push([150 + sway * u * u + 10 * Math.sin(u * 5 + s), 860 - (860 - top) * u]); }
  p.band(stem, "#7d6a26", 20, 5, "round");
  for (let j = 1; j <= 6; j++) { const u = j / 7, [x, y] = stem[Math.round(u * 10)]; const sg = j % 2 ? 1 : -1; p.band([[x, y], [x + sg * 70 * k, y - 30 * k], [x + sg * 110 * k, y - 10 * k]], "#a08c34", 26 * k + 4, 5, "round"); }
  const [bx, by] = stem[10]; p.ell(bx, by, 24 * k + 6, 24 * k + 6, "#b3a044", 6);
};
/** a pile of food (crabs, clams, urchins), 700 x 420, ground y = 395; n = how many pieces are shown */
export const foodPile = (p: Pen, o: { light?: number; n?: number } = {}) => {
  const light = o.light ?? rad(-120), n = o.n ?? 14;
  const spots: [OtItem, number, number][] = [["clam", 120, 360], ["crab", 230, 355], ["urchin", 350, 350], ["clam", 470, 360], ["crab", 580, 355], ["urchin", 170, 290], ["clam", 290, 290],
    ["crab", 410, 290], ["clam", 530, 290], ["urchin", 240, 225], ["crab", 360, 225], ["clam", 470, 225], ["urchin", 300, 160], ["crab", 410, 160]];
  spots.slice(0, n).forEach(([k, x, y]) => otThing(p, k, x, y, 1.15, light));
};
