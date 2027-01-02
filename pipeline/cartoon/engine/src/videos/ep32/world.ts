// The whole episode as one three.js scene in the bridge short's look (sky shader, camera-relative sun frozen per shot,
// two-tone materials, fog = horizon colour, painted textures, cartoon Kenney vegetation, ink-ready geometry):
// the llanos river (most shots), a Japanese zoo hot spring, a colonial Venezuelan town and the Vatican.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { Batch, boxGeo, V, lam, Kit, Ray, prop, house, setSight } from "./build";
import { bed, ctex, grassHD, cobbleHD, stoneHD, beamHD, waterNear, waterFar, cloudHD, rng } from "./paint";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, LFB, twoTone, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, SHOTS, ShotDef, camAt, BANK, RIVER_Z, JP, TOWN, ROME, HERO, LINEUP, PELLETS, BIRDS, JAG, NEST, EDGE, CROCP, BESIDE, REEF, V3 } from "./story";

// ---------------- assets (Kenney Nature Kit, CC0) ----------------
const KENNEY = ["tree_palm", "tree_palmTall", "tree_palmBend", "tree_oak", "tree_default", "tree_fat", "tree_cone", "plant_bushLarge", "plant_bush", "plant_bushDetailed",
  "rock_largeA", "rock_largeB", "rock_largeC", "rock_largeD", "rock_smallA", "rock_smallC", "rock_smallFlatA", "flower_redA", "flower_yellowA", "flower_purpleA", "grass_large", "grass", "lily_large", "stump_round", "log"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const loader = new GLTFLoader();
    kitP = Promise.all(KENNEY.map((n) => loader.loadAsync(staticFile(`animalario/kenney/${n}.glb`)).then((g) => [n, g.scene] as const).catch(() => [n, null] as const)))
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kit);
  }
  return kitP;
};

const discTex = () => ctex("sunDisc", 128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "#fff"); gr.addColorStop(0.6, "#fff"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
const haloTex = () => ctex("sunHalo", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,255,0.55)"); gr.addColorStop(0.25, "rgba(255,255,255,0.18)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });

/** the film's sight lines (lens -> look point, plus four edge rays), for prop()/house() culling */
const sightLines = (): Ray[] => {
  const out: Ray[] = [];
  for (const s of SHOTS) for (let f = s.a - 6; f < s.b + 6; f += 3) {
    const c = camAt(s.id, Math.max(0, f)), o = V(...c.pos), look = V(...c.look);
    const fw = look.clone().sub(o), len = fw.length(); fw.normalize();
    const rt = fw.clone().cross(V(0, 1, 0)).normalize(), up = rt.clone().cross(fw);
    const ty = Math.tan((c.fov * Math.PI) / 360), tx = ty * (9 / 16);
    for (const [sx, sy] of [[0, 0], [-0.6, 0], [0.6, 0], [0, 0.6], [0, -0.4]])
      out.push({ o, d: fw.clone().addScaledVector(rt, sx * tx).addScaledVector(up, sy * ty), len, core: sx === 0 && sy === 0 });
  }
  return out;
};
function quadUp(x0: number, x1: number, z0: number, z1: number, u: number, v: number, y = 0) {
  const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, y, (z0 + z1) / 2);
  const uv = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * u, uv.getY(i) * v);
  return g;
}
/** sloped bank strip from (z0, y0) to (z1, y1) across x0..x1 */
function slope(x0: number, x1: number, z0: number, y0: number, z1: number, y1: number, u: number) {
  const g = new THREE.BufferGeometry(), p = [x0, y0, z0, x1, y0, z0, x1, y1, z1, x0, y1, z1], dz = z1 - z0;
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, u, 0, u, 1, 0, 1], 2));
  g.setIndex(dz > 0 ? [0, 2, 1, 0, 3, 2] : [0, 1, 2, 0, 2, 3]); g.computeVertexNormals(); return g;
}
const WATER_DECL = `#include <common>
varying vec3 vWP;
uniform vec3 wNearC, wMidC, wFarC, wCrest, wTrough, wGlint, wShade;
uniform sampler2D wNearTex, wFarTex;
uniform float wTime;`;
const WATER_COL = `
  vec3 wV = vWP - cameraPosition;
  float wd = length(wV);
  float wDep = asin(clamp(-wV.y / wd, 0.0, 1.0));
  float wf = 1.0 - smoothstep(0.0, 0.42, wDep);
  vec3 wc = mix(mix(wNearC, wMidC, smoothstep(0.0, 0.55, wf)), wFarC, smoothstep(0.55, 1.0, wf));
  vec2 wp = vWP.xz + vec2(0.35 * wTime, 0.0);
  vec4 mk = mix(texture2D(wNearTex, wp / 8.0), texture2D(wFarTex, wp / 40.0 + 0.37), smoothstep(25.0, 90.0, wd));
  wc = mix(wc, wTrough, mk.g * 0.6);
  wc = mix(wc, wCrest, mk.r * 0.7);
  wc = mix(wc, wGlint, mk.b * (0.3 + 0.5 * wf));
  diffuseColor.rgb = wc;`;

export class World {
  root = new THREE.Group();
  private pool = new Pool(); private actors: Actor[] = []; private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private WU: Record<string, THREE.IUniform>; private HU: Record<string, THREE.IUniform>;
  private sunDisc: THREE.Sprite; private sunHalo: THREE.Sprite; private sunCache = new Map<number, THREE.Vector3>();
  private cloudMaps: Record<"day" | "golden", THREE.Texture[]>; private clouds: THREE.Mesh[] = [];
  private yuzu: { m: THREE.Mesh; x: number; z: number; ph: number }[] = []; private yuzuHead: THREE.Mesh;
  private riverMat: THREE.MeshLambertMaterial | null = null;
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

  constructor(kit: Kit) {
    const R = this.root, r = rng(7);
    setSight(sightLines());
    // ---- sky + light (as the bridge short) ----
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el)); c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat); this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(6.0, 4.4, 2.4), fog: false, depthWrite: false }));
    this.sunHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex(), color: new THREE.Color(1, 1, 1), fog: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending }));
    this.sunDisc.renderOrder = -0.5; this.sunHalo.renderOrder = 5;
    for (const m of [this.sunDisc, this.sunHalo]) { m.frustumCulled = false; m.layers.set(NOINK); R.add(m); }
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)) };
    for (const c0 of [[0, 0], JP, TOWN, ROME] as number[][]) for (let i = 0; i < 9; i++) {
      const a = (i / 9) * Math.PI * 2 + 0.3, d = 520 + (i % 3) * 60;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30; m.position.set(c0[0] + Math.cos(a) * d, 110 + (i % 4) * 36, Math.sin(a) * d); m.scale.set(w, w / 2, 1); m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }
    const b = new Batch();
    const grass = lam("grassHD", () => ({ map: grassHD() })), cobble = lam("cobbleHD", () => ({ map: cobbleHD() })), mud = lam("bed", () => ({ map: bed() }));
    const sand = lam("sandBank", () => ({ color: "#c9a874" })), wood = lam("beamHD", () => ({ map: beamHD() }));
    const white = lam("stuccoWhite", () => ({ map: stoneHD("stuccoW", ["#f1ebdd", "#ece4d3", "#f4efe3", "#e8dfcc"], "#cfc5b0") }));
    const stone = lam("romeStone", () => ({ map: stoneHD("romeStone", ["#e2d6c0", "#d8ccb4", "#e8decb", "#cfc2a8"], "#b0a38c") }));
    const red = lam("toriiRed", () => ({ color: "#c8412f" })), dark = lam("toriiBlack", () => ({ color: "#2e2a2e" }));
    const cloth = lam("tablecloth", () => ({ color: "#efe9da" })), dome = lam("domeLead", () => ({ color: "#8e9aa6" }));

    // ================= RIVER (llanos) =================
    for (const s of [-1, 1]) {
      const zn = s * (RIVER_Z + 1.6), zf = s * 600;
      b.add(s < 0 ? quadUp(-250, 250, zf, zn, 125, 150, BANK) : quadUp(-250, 250, zn, zf, 125, 150, BANK), grass);
      b.add(slope(-250, 250, zn, BANK, s * (RIVER_Z - 0.6), -2.5, 125), sand);
    }
    b.add(quadUp(-250, 250, -RIVER_Z, RIVER_Z, 63, 5, -2.5), lam("bedSea", () => ({ color: "#1d5f86" }))); void mud;
    const keep: V3[] = [HERO, LINEUP, PELLETS, BIRDS, JAG, NEST, EDGE, CROCP, BESIDE, [-14, BANK, -13], [-12, BANK, -12.6]];
    const clear = (x: number, z: number, rad = 4.5) => keep.every((k) => Math.hypot(k[0] - x, k[2] - z) > rad);
    // far tree line (palms + round trees) behind the herd, a few on the south bank
    for (let i = 0; i < 70; i++) {
      const x = -180 + r() * 360, z = -40 - r() * 60, kind = r();
      if (!clear(x, z)) continue;
      prop(b, kit, kind < 0.55 ? "tree_cone" : kind < 0.8 ? "tree_default" : "tree_fat", x, BANK, z, 7 + r() * 6, r() * 6); // a cool coastal pine forest (ep32)
    }
    for (let i = 0; i < 26; i++) { const x = -60 + r() * 120, z = -20 - r() * 18; if (clear(x, z, 6)) prop(b, kit, r() < 0.5 ? "plant_bushLarge" : "plant_bush", x, BANK, z, 1.0 + r() * 1.2, r() * 6); }
    for (let i = 0; i < 30; i++) { const x = -150 + r() * 300, z = 16 + r() * 50; prop(b, kit, r() < 0.6 ? "tree_cone" : "tree_default", x, BANK, z, 6 + r() * 5, r() * 6); }
    for (let i = 0; i < 40; i++) { const x = -50 + r() * 100, z = -11.6 - r() * 22; if (clear(x, z, 3)) prop(b, kit, ["flower_redA", "flower_yellowA", "grass_large", "grass", "rock_smallA"][i % 5], x, BANK, z, 0.35 + r() * 0.3, r() * 6); }
    // ep32: rocky shore along the water line (no lily pads on the sea) + reef rocks poking out in the kelp patch
    // (shore rock row dropped in review: it read as a purple wall in golden light)
    void REEF; // (reef rocks dropped in review: they read as slabs)
    // bushes around the nest (mother + baby, dato 4): dappled cover behind and beside, the front stays open
    for (const [dx, dz, sc, k] of [[-2.6, -1.6, 1.5, 0], [1.6, -2.2, 1.8, 1], [3.2, -0.6, 1.2, 0], [-3.8, 0.2, 1.1, 1], [0.2, -3.4, 2.0, 0], [4.4, -2.8, 1.6, 1]] as number[][])
      prop(b, kit, k ? "plant_bushLarge" : "plant_bushDetailed", NEST[0] + dx, BANK, NEST[2] + dz, sc, dx);
    // river water: its own mesh so the ripples can drift (bridge water shader)
    const wNear = waterNear(), wFar = waterFar();
    for (const t of [wNear, wFar]) { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 16; t.needsUpdate = true; }
    this.WU = {
      wNearC: { value: new THREE.Color() }, wMidC: { value: new THREE.Color() }, wFarC: { value: new THREE.Color() }, wCrest: { value: new THREE.Color() }, wTrough: { value: new THREE.Color() }, wGlint: { value: new THREE.Color() },
      wShade: { value: new THREE.Vector3(0.5, 0.56, 0.72) }, wNearTex: { value: wNear }, wFarTex: { value: wFar }, wTime: { value: 0 },
    };
    const waterMat = (U: Record<string, THREE.IUniform>, key: string) => {
      const m = new THREE.MeshLambertMaterial({ color: 0xffffff });
      m.onBeforeCompile = (sh) => {
        Object.assign(sh.uniforms, U);
        sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWP;").replace("#include <project_vertex>", "#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
        sh.fragmentShader = sh.fragmentShader.replace("#include <common>", WATER_DECL).replace("#include <map_fragment>", WATER_COL)
          .replace("#include <lights_fragment_begin>", "float sunVis = 1.0;\n" + LFB)
          .replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\n  reflectedLight.directDiffuse = diffuseColor.rgb * mix(wShade, vec3(1.0), sunVis);\n  reflectedLight.indirectDiffuse = vec3(0.0);");
      };
      m.customProgramCacheKey = () => key; return m;
    };
    const river = new THREE.Mesh(quadUp(-250, 250, -RIVER_Z - 0.4, RIVER_Z + 0.4, 1, 1, 0), waterMat(this.WU, "river1")); river.receiveShadow = true; R.add(river);
    { const m = river.material as THREE.MeshLambertMaterial; m.transparent = true; m.opacity = 0.7; m.depthWrite = false; river.renderOrder = 2; } this.riverMat = river.material as THREE.MeshLambertMaterial; // clear river: the hippo walks on the bed

    // ================= JAPAN ZOO (hot spring) =================
    const J = (x: number, z: number) => [JP[0] + x, JP[2] + z] as const;
    { const [x0, z0] = J(0, 0); b.add(quadUp(x0 - 120, x0 + 120, z0 - 120, z0 + 120, 60, 60, 0), cobble); }
    // stone pool: rocks around a warm pool
    for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2, [x, z] = J(Math.cos(a) * 4.4, -6 + Math.sin(a) * 3.4); prop(b, kit, ["rock_largeA", "rock_largeB", "rock_largeC", "rock_largeD"][i % 4], x, -0.1, z, 0.7 + 0.35 * ((i * 7) % 3) / 2, a); }
    this.HU = { ...this.WU, wNearC: { value: new THREE.Color() }, wMidC: { value: new THREE.Color() }, wFarC: { value: new THREE.Color() }, wCrest: { value: new THREE.Color() }, wTrough: { value: new THREE.Color() }, wGlint: { value: new THREE.Color() } };
    const hot = new THREE.Mesh(new THREE.CircleGeometry(1, 64).rotateX(-Math.PI / 2), waterMat(this.HU, "hot1"));
    hot.position.set(JP[0], 0.25, JP[2] - 6); hot.scale.set(4.2, 1, 3.2); hot.receiveShadow = true; R.add(hot);
    const puddle = new THREE.Mesh(new THREE.CircleGeometry(1, 48).rotateX(-Math.PI / 2), waterMat(this.HU, "hot2"));
    puddle.position.set(JP[0] + 8.4, 0.03, JP[2] + 2.4); puddle.scale.set(1.5, 1, 1.0); R.add(puddle);
    // yuzu fruit floating in the pool (+ one on a capybara's head in shot 26)
    const yz = twoTone(new THREE.MeshLambertMaterial({ color: "#f2b928" }));
    for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.085, 18, 12), yz); const a = r() * Math.PI * 2, d = 0.4 + r() * 0.85; this.yuzu.push({ m, x: JP[0] + Math.cos(a) * d * 3.6, z: JP[2] - 6 + Math.sin(a) * d * 2.6, ph: r() * 6 }); m.castShadow = true; R.add(m); }
    this.yuzuHead = new THREE.Mesh(new THREE.SphereGeometry(0.09, 18, 12), yz); this.yuzuHead.visible = false; R.add(this.yuzuHead);
    // torii gate behind the pool, wooden fence, pines
    { const [x, z] = J(0, -16);
      for (const s of [-1, 1]) { const g = new THREE.CylinderGeometry(0.22, 0.26, 5.2, 20); b.add(g, red, new THREE.Matrix4().makeTranslation(x + s * 2.6, 2.6, z)); }
      b.add(boxGeo(V(x - 3.6, 4.6, z - 0.3), V(x + 3.6, 5.0, z + 0.3)), red); b.add(boxGeo(V(x - 4.0, 5.25, z - 0.35), V(x + 4.0, 5.6, z + 0.35)), dark);
      b.add(boxGeo(V(x - 3.0, 3.8, z - 0.18), V(x + 3.0, 4.05, z + 0.18)), red); }
    for (let i = -7; i <= 7; i++) { const [x, z] = J(i * 2, -12); b.add(boxGeo(V(x - 0.08, 0, z - 0.08), V(x + 0.08, 1.2, z + 0.08)), wood); }
    { const [x, z] = J(0, -12); for (const y of [0.45, 1.0]) b.add(boxGeo(V(x - 14, y, z - 0.05), V(x + 14, y + 0.12, z + 0.05)), wood); }
    for (let i = 0; i < 22; i++) { const a = r() * Math.PI * 2, d = 18 + r() * 40, [x, z] = J(Math.cos(a) * d, -10 + Math.sin(a) * d * 0.7 - 10); prop(b, kit, r() < 0.65 ? "tree_cone" : "tree_fat", x, 0, z, 5 + r() * 5, r() * 6); }
    { const [x, z] = J(16, -4); house(b, x, z, -Math.PI / 2, 8, 6, 3.6, 3, 0); }

    // ================= TOWN (colonial Venezuela) =================
    const T = (x: number, z: number) => [TOWN[0] + x, TOWN[2] + z] as const;
    { const [x0, z0] = T(0, 0); b.add(quadUp(x0 - 150, x0 + 150, z0 - 150, z0 + 150, 75, 75, 0), cobble); }
    { const [x, z] = T(0, -26); // the church: white facade, two bell towers, a cross
      b.add(boxGeo(V(x - 7, 0, z - 6), V(x + 7, 11, z + 4), 2), white);
      for (const s of [-1, 1]) { b.add(boxGeo(V(x + s * 8.8 - 1.8, 0, z - 5), V(x + s * 8.8 + 1.8, 17, z + 4.2), 2), white); const cap = new THREE.ConeGeometry(2.4, 3.2, 4); cap.rotateY(Math.PI / 4); b.add(cap, lam("roofTerracotta", () => ({ color: "#c46a4a" })), new THREE.Matrix4().makeTranslation(x + s * 8.8, 18.6, z - 0.4)); }
      b.add(boxGeo(V(x - 2.2, 0, z + 4), V(x + 2.2, 5.2, z + 4.15)), lam("doorWood", () => ({ color: "#5a3a26" })));
      b.add(boxGeo(V(x - 0.15, 11, z + 0.8), V(x + 0.15, 14.5, z + 1.1)), dark); b.add(boxGeo(V(x - 1.1, 13.0, z + 0.8), V(x + 1.1, 13.3, z + 1.1)), dark);
      const ped = new THREE.ConeGeometry(7.6, 3.2, 3); ped.rotateY(Math.PI / 6); ped.scale(1, 1, 0.12); b.add(ped, white, new THREE.Matrix4().makeTranslation(x, 12.4, z + 3.6)); }
    for (let i = 0; i < 6; i++) { const [x, z] = T(-26 + i * 10.4, 22); house(b, x, z, Math.PI, 9, 7, 6.5 + (i % 3), i, 0); }
    for (let i = 0; i < 3; i++) { const [x, z] = T(-24, -2 - i * 10); house(b, x, z, Math.PI / 2, 9, 7, 7, i + 2, 0); const [x2, z2] = T(24, -2 - i * 10); house(b, x2, z2, -Math.PI / 2, 9, 7, 7, i + 4, 0); }
    for (let i = 0; i < 8; i++) { const [x, z] = T(-14 + r() * 28, 6 + r() * 6); prop(b, kit, "tree_palm", x, 0, z, 6 + r() * 3, r() * 6); }

    // ================= ROME (the Vatican) =================
    { const [x0, z0] = [ROME[0], ROME[2]]; b.add(quadUp(x0 - 150, x0 + 150, z0 - 150, z0 + 150, 75, 75, 0), cobble);
      const z = z0 - 40;
      b.add(boxGeo(V(x0 - 24, 0, z - 14), V(x0 + 24, 14, z + 10), 2), stone);
      for (let i = -5; i <= 5; i++) b.add(new THREE.CylinderGeometry(0.7, 0.8, 12, 20), stone, new THREE.Matrix4().makeTranslation(x0 + i * 4, 6, z + 11));
      b.add(boxGeo(V(x0 - 23, 12, z + 10), V(x0 + 23, 14.5, z + 12.2)), stone);
      b.add(new THREE.CylinderGeometry(10, 10, 9, 48), stone, new THREE.Matrix4().makeTranslation(x0, 18.5, z - 2));
      b.add(new THREE.SphereGeometry(10, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), dome, new THREE.Matrix4().makeTranslation(x0, 23, z - 2));
      b.add(new THREE.CylinderGeometry(1.6, 1.6, 3.5, 24), stone, new THREE.Matrix4().makeTranslation(x0, 34.6, z - 2));
      b.add(new THREE.ConeGeometry(1.8, 2.4, 24), dome, new THREE.Matrix4().makeTranslation(x0, 37.5, z - 2));
      b.add(boxGeo(V(x0 - 0.12, 38.5, z - 2.12), V(x0 + 0.12, 41, z - 1.88)), dark);
      // obelisk in the square
      b.add(new THREE.CylinderGeometry(0.5, 1.1, 18, 4), stone, new THREE.Matrix4().makeTranslation(x0 - 12, 9, z0 - 18));
      for (let i = 0; i < 6; i++) { const x = x0 - 40 + i * 16; prop(b, kit, "tree_cone", x, 0, z0 - 70, 9, 0); } }
    b.build(R);
  }

  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id); if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) { const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1; fx += x / n; fz += z / n; }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const az = THREE.MathUtils.degToRad(L.az), el = THREE.MathUtils.degToRad(L.el);
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize(); this.sunCache.set(id, v); return v;
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light], K = LOOK[s.light];
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    // ---- light rig: camera-relative sun frozen per shot, two-tone uniforms, shadow fit ----
    const sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    let Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 10, 95); if (s.light === "golden") Rr = Math.max(Rr, 24);
    this.sun.position.copy(focus).addScaledVector(sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad; CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    // ---- sky, fog, sun disc, clouds ----
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar; scene.fog = this.fog; scene.background = null;
    const showSun = s.light === "golden";
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900); this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7)));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(24)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(1.3);
    }
    for (let i = 0; i < this.clouds.length; i++) { const m = this.clouds[i]; m.lookAt(cam.position.x, m.position.y, cam.position.z); (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps[s.light][i % 4]; }
    // ---- water colours: river (LOOK) and the hot spring (warm teal) ----
    const wc = K.water, Wu = this.WU, Hu = this.HU;
    untone(wc.near, Wu.wNearC.value); untone(wc.mid, Wu.wMidC.value); untone(wc.far, Wu.wFarC.value);
    untone(wc.crest, Wu.wCrest.value); untone(wc.trough, Wu.wTrough.value); untone(wc.glint, Wu.wGlint.value);
    Wu.wShade.value.set(...wc.shade); Wu.wTime.value = t;
    if (this.riverMat) this.riverMat.opacity = 0.96; // ep32: the sea is not see-through
    untone("#7fc9c0", Hu.wNearC.value); untone("#6cb8b4", Hu.wMidC.value); untone("#a7d8cf", Hu.wFarC.value);
    untone("#d8f2ea", Hu.wCrest.value); untone("#4f9a98", Hu.wTrough.value); untone("#ffffff", Hu.wGlint.value);
    for (const y of this.yuzu) y.m.visible = false;
    for (const y of this.yuzu) y.m.position.set(y.x + 0.05 * Math.sin(t * 0.7 + y.ph), 0.28 + 0.012 * Math.sin(t * 2.1 + y.ph), y.z + 0.05 * Math.cos(t * 0.6 + y.ph));
    const head = false; void f;
    this.yuzuHead.visible = head; if (head) this.yuzuHead.position.set(JP[0] + 0.6 + 0.28, 0.62, JP[2] - 5.4);
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right, sun: sunDir });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0; const used: Actor[] = [];
    for (const p of st.places) {
      const wM = p.dw * p.m, hM = p.dh * p.m;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + hM * 0.5, p.z), Math.max(wM, hM)))) continue;
      const a = this.actor(ai++), d = cam.position.distanceTo(this.v.set(p.x, p.y + hM * 0.4, p.z)) / Math.max(0.3, hM);
      const k = Math.min(2048 / p.dw, d < 2.2 ? 1.6 : d < 5 ? 1.0 : d < 12 ? 0.55 : 0.3);
      a.r = this.pool.req(p.key, Math.round(p.dw * k), Math.round(p.dh * k), k, p.draw);
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y + (p.dh / 2 - 25) * p.m, p.z);
      a.mesh.rotation.set(0, Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -wM : wM, hM, 1);
      a.mesh.castShadow = L.actorShadow;
      used.push(a);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    let fi = 0; const fused: Fx[] = [];
    for (const p of st.fx) {
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y, p.z), Math.max(p.w, p.h)))) continue;
      const e = this.fx(fi++);
      e.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw); e.use(!!p.soft); e.mesh.visible = true;
      e.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) e.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0); else { e.mesh.quaternion.copy(cam.quaternion); e.mesh.rotateZ(p.rot ?? 0); }
      e.mesh.scale.set(p.w, p.h, 1); fused.push(e);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const e of fused) e.bind();
    return focus;
  }
}
