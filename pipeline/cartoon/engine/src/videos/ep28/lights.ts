// Light presets per time of day. The sun is CAMERA-RELATIVE and frozen per shot (world.ts update()):
// az = degrees from the shot camera's forward axis (0 = sun straight ahead = backlight, +90 = screen right,
// 180 = behind camera), el = elevation. lit/shade/lift are LINEAR RGB multipliers for shade.ts (may exceed 1).
// Field names follow lighting.md 9.1 exactly (the CHAR and POST agents read them); values are tuned on renders.
type C3 = [number, number, number];
export type LightPreset = {
  az: number; el: number;
  lit: C3; shade: C3; lift: C3; lambert: number; sideK: number; term: number;      // world two-tone (shade.ts)
  charTint: C3; charShade: number; charGrad: number; bodyGrad: number; sideTint: C3; // character cards (cast.ts)
  blob: C3; actorShadow: boolean;                                                    // contact blobs / card shadows
  top: string; hor: string; skyCurve: C3; fog: string; fogNear: number; fogFar: number; sunDisc: string; // depth.md 6.5
  sunCol: string; sunI: number; sky: string; ground: string; hemiI: number;         // three lights (unpatched mats only)
  bias: number; normalBias: number;
};
export type LightName = "day" | "golden" | "night" | "deep";
export const LIGHTS: Record<LightName, LightPreset> = {
  day: {
    az: 75, el: 48,
    lit: [1.58, 1.5, 1.33], shade: [0.3, 0.29, 0.36], lift: [0.05, 0.06, 0.11], lambert: 0.35, sideK: 0.84, term: 0.2,
    charTint: [1.0, 0.94, 0.92], charShade: 0.86, charGrad: 0.07, bodyGrad: 0.2, sideTint: [0.92, 0.90, 0.96],
    blob: [0.62, 0.58, 0.58], actorShadow: false,
    top: "#3e7fd2", hor: "#b8d0ec", skyCurve: [0.0, 0.5, 0.6], fog: "#b8d0ec", fogNear: 25, fogFar: 300, sunDisc: "#000000",
    sunCol: "#fff3e0", sunI: 2.8, sky: "#dcecff", ground: "#b49a78", hemiI: 0.55,
    bias: -0.00025, normalBias: 0.015,
  },
  golden: {
    az: 35, el: 24,
    lit: [1.5, 0.68, 0.24], shade: [0.15, 0.15, 0.3], lift: [0.04, 0.06, 0.17], lambert: 0.35, sideK: 0.82, term: 0.07,
    charTint: [1.0, 0.78, 0.56], charShade: 0.88, charGrad: 0.1, bodyGrad: 0.25, sideTint: [0.85, 0.80, 0.95],
    blob: [0.75, 0.74, 0.9], actorShadow: false,
    top: "#6a4f8c", hor: "#ffd08a", skyCurve: [0.05, 0.6, 1.0], fog: "#efb489", fogNear: 50, fogFar: 380, sunDisc: "#ffcf9e",
    sunCol: "#ffab5e", sunI: 5.5, sky: "#d8b0b8", ground: "#8a6a60", hemiI: 0.5,
    bias: -0.0006, normalBias: 0.03,
  },
  // moonlit aquarium at night: cool blue key from above, deep blue-violet shade, dark blue fog
  night: {
    az: 40, el: 55,
    lit: [0.62, 0.78, 1.15], shade: [0.1, 0.12, 0.24], lift: [0.03, 0.05, 0.12], lambert: 0.35, sideK: 0.84, term: 0.15,
    charTint: [0.72, 0.82, 1.08], charShade: 0.86, charGrad: 0.08, bodyGrad: 0.2, sideTint: [0.8, 0.85, 1.0],
    blob: [0.4, 0.42, 0.6], actorShadow: false,
    top: "#0b1430", hor: "#1d2a55", skyCurve: [0.0, 0.5, 0.6], fog: "#16203f", fogNear: 14, fogFar: 60, sunDisc: "#000000",
    sunCol: "#9fb8ff", sunI: 1.6, sky: "#3a4f8a", ground: "#1a2038", hemiI: 0.4,
    bias: -0.00025, normalBias: 0.015,
  },
  // underwater: teal-blue key from the surface, blue fog that swallows the distance
  deep: {
    az: 20, el: 70,
    lit: [0.85, 1.18, 1.28], shade: [0.12, 0.26, 0.36], lift: [0.02, 0.08, 0.12], lambert: 0.35, sideK: 0.84, term: 0.18,
    charTint: [0.88, 1.0, 1.05], charShade: 0.88, charGrad: 0.08, bodyGrad: 0.2, sideTint: [0.85, 0.95, 1.0],
    blob: [0.45, 0.6, 0.7], actorShadow: false,
    top: "#1f8fb8", hor: "#2a7fa8", skyCurve: [0.0, 0.5, 0.6], fog: "#2a86ad", fogNear: 4, fogFar: 46, sunDisc: "#000000",
    sunCol: "#d8fbff", sunI: 2.2, sky: "#9fe6ff", ground: "#2a5a6a", hemiI: 0.5,
    bias: -0.00025, normalBias: 0.015,
  },
};

/** world-only look per light (sky stops by elevation in degrees, river colours, cloud palette). All colours are
 *  ON-SCREEN targets under the current PBR-Neutral tone map; world.ts pre-inverts the tone map (shade.ts untone). */
export type WorldLook = {
  sky: { c: string[]; e: number[] };                         // 5 stops: c[i] at elevation e[i] (deg), smoothstep between
  water: { near: string; mid: string; far: string; crest: string; trough: string; glint: string; shade: C3 };
  bounce: C3;                                                 // shade.ts uBounce: albedo x bounce on shaded faces turned to the lens
  sat: number;                                                // shade.ts uSat: world albedo saturation (1 = as painted)
  cloud: { lit: string; mid: string; shade: string };
};
export const LOOK: Record<LightName, WorldLook> = {
  day: {
    // depth.md 2.2: horizon #9fb6e6 just above the skyline, upper sky #5e93d9 at ~20 deg (grade: frame top #5997e2)
    sky: { c: ["#b8d0ec", "#9cbfea", "#6a9fe0", "#4f8cdb", "#3373cc"], e: [0, 3, 8, 16, 40] },
    water: { near: "#22a7b6", mid: "#167fb2", far: "#1a5596", crest: "#7ddfe8", trough: "#0e4a80", glint: "#ffffff", shade: [0.5, 0.56, 0.72] },
    cloud: { lit: "#fbf8f1", mid: "#e1e5f3", shade: "#c3cbe9" },
    bounce: [0, 0, 0],
    sat: 1.08,
  },
  golden: {
    // sunset, not dusk: #ffd08a horizon, peach/orange through ~10 deg, warm rose at 20, muted warm mauve only near the top
    // (the golden grade adds ~+11/255 blue to shadows/mids, so these lean warm)
    sky: { c: ["#ffc47c", "#f7ae78", "#e8967c", "#c4848e", "#8a6f8a"], e: [0, 4, 10, 20, 40] },
    water: { near: "#1e3a6e", mid: "#355f96", far: "#d4a48e", crest: "#d9a088", trough: "#16294f", glint: "#ffe2b0", shade: [0.42, 0.46, 0.72] },
    cloud: { lit: "#ffd2a8", mid: "#f2a08f", shade: "#a98fc4" },
    bounce: [0.04, 0.02, 0.0],
    sat: 1.1,
  },
  night: {
    sky: { c: ["#1d2a55", "#18234a", "#121c3d", "#0e1733", "#0b1430"], e: [0, 3, 8, 16, 40] },
    water: { near: "#1a4f7a", mid: "#143f68", far: "#0f2f52", crest: "#4f86b8", trough: "#0b2440", glint: "#bcd6ff", shade: [0.45, 0.5, 0.7] },
    cloud: { lit: "#3a4a78", mid: "#2c3a63", shade: "#1f2a4c" },
    bounce: [0, 0, 0.02],
    sat: 1.0,
  },
  deep: {
    sky: { c: ["#2a7fa8", "#2a86ad", "#3a9cc0", "#5ab6d4", "#8fd6ea"], e: [0, 3, 8, 16, 40] },
    water: { near: "#3fb0cf", mid: "#2c93b8", far: "#1f6f96", crest: "#bff2ff", trough: "#1a5f80", glint: "#ffffff", shade: [0.55, 0.65, 0.75] },
    cloud: { lit: "#bff2ff", mid: "#8fd6ea", shade: "#5ab6d4" },
    bounce: [0, 0.02, 0.03],
    sat: 1.05,
  },
};
