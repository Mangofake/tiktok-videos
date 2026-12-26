// Ep20 world in the cartoon-short look (sky shader, camera-relative sun frozen per shot, two-tone materials, fog = horizon
// colour, painted textures, ink-ready geometry): the sea off Napier with a reef ledge and a fishing boat, the aquarium
// hall (main tank with a sliding lid, two side tanks, a wall of display tanks, a floor drain), the drain pipe, and the
// open ocean underwater (seabed, kelp, a rock ring, the pipe mouth).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { Batch, boxGeo, V, lam, Kit, Ray, prop, setSight } from "./build";
import { ctex, stoneHD, waterNear, waterFar, cloudHD, rng } from "./paint";
import { LIGHTS, LOOK, LightPreset, LightName } from "./lights";
import { TONE, CHAR, LFB, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, SHOTS, ShotDef, camAt, AQ, OC, SEA, TANK, TANK_B, TANK_C, REEF, BOAT, HOLE, PIPE_OUT, PIPE_A, PIPE_B, A, O, S, lidGap } from "./story";

const KENNEY = ["rock_largeA", "rock_largeB", "rock_largeC", "rock_largeD", "rock_smallA", "rock_smallC", "tree_palm", "tree_default", "tree_oak"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const loader = new GLTFLoader();
    kitP = Promise.all(KENNEY.map((n) => loader.loadAsync(staticFile(`animalario/kenney/${n}.glb`)).then((g) => [n, g.scene] as const).catch(() => [n, null] as const)))
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kit);
  }
  return kitP;
};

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

const tiles = () => ctex("aqTiles", 1024, 1024, (g, r) => {
  g.fillStyle = "#b9c3c9"; g.fillRect(0, 0, 1024, 1024);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const k = 0.94 + r() * 0.1; g.fillStyle = `rgb(${Math.round(198 * k)},${Math.round(208 * k)},${Math.round(214 * k)})`; g.fillRect(x * 128 + 5, y * 128 + 5, 118, 118); }
});
const wallTex = () => ctex("aqWall", 1024, 1024, (g, r) => {
  g.fillStyle = "#3f6a8c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(120,190,230,${0.05 + r() * 0.08})`; g.beginPath(); g.arc(r() * 1024, r() * 1024, 30 + r() * 90, 0, 7); g.fill(); }
  g.fillStyle = "#2f5677"; g.fillRect(0, 900, 1024, 124);
});
const sandTex = () => ctex("seaSand", 1024, 1024, (g, r) => {
  g.fillStyle = "#d9c08c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${150 + r() * 60},${130 + r() * 40},${90 + r() * 30},0.35)`; g.fillRect(r() * 1024, r() * 1024, 3 + r() * 5, 2 + r() * 3); }
  for (let i = 0; i < 18; i++) { g.strokeStyle = "rgba(170,140,95,0.35)"; g.lineWidth = 6; g.beginPath(); const y = r() * 1024; g.moveTo(0, y); for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + Math.sin(x / 90 + i) * 14); g.stroke(); }
});

export class World {
  root = new THREE.Group();
  private pool = new Pool(); private actors: Actor[] = []; private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private WU: Record<string, THREE.IUniform>;
  private sunCache = new Map<number, THREE.Vector3>();
  private clouds: THREE.Mesh[] = []; private cloudMaps: THREE.Texture[];
  private lid: THREE.Mesh; private surf: THREE.Mesh; private seaWater: THREE.Mesh;
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

  constructor(kit: Kit) {
    const R = this.root, r = rng(11);
    setSight(sightLines());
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
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    this.cloudMaps = [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud));
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2 + 0.3, d = 520 + (i % 3) * 60;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30; m.position.set(SEA[0] + Math.cos(a) * d, 90 + (i % 4) * 36, Math.sin(a) * d); m.scale.set(w, w / 2, 1); m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }
    const b = new Batch(), bNo = new Batch();
    const rock = lam("reefRock", () => ({ map: stoneHD("reefRock", ["#8d8a80", "#827f76", "#97948a", "#7a776f"], "#5f5c55") }));
    const sand = lam("seaSand", () => ({ map: sandTex() }));
    const floor = lam("aqTiles", () => ({ map: tiles() })), wall = lam("aqWall", () => ({ map: wallTex() }));
    const cab = lam("tankCab", () => ({ color: "#3b4652" })), frame = lam("tankFrame", () => ({ color: "#20262e" })), lidM = lam("tankLid", () => ({ color: "#55606c" }));
    const hullW = lam("hullWhite", () => ({ color: "#f1ebdd" })), hullR = lam("hullRed", () => ({ color: "#c8412f" })), deck = lam("deckWood", () => ({ color: "#9a6a3e" }));
    const _pd = 0; void _pd;
    const hill = lam("coastHill", () => ({ color: "#5f8f4a" })), pipeM = lam("pipeGrey", () => ({ color: "#8a939c" })), pipeD = lam("pipeDark", () => ({ color: "#4a525a" }));
    pipeM.side = THREE.DoubleSide; pipeD.side = THREE.DoubleSide;
    const glassMat = new THREE.MeshBasicMaterial({ color: "#8fe2f7", transparent: true, opacity: 0.09, depthWrite: false, side: THREE.DoubleSide });

    // ================= SEA (Hawke Bay) =================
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
    this.seaWater = new THREE.Mesh(quadUp(SEA[0] - 600, SEA[0] + 600, -600, 600, 1, 1, 0), waterMat(this.WU, "sea1")); this.seaWater.receiveShadow = true; R.add(this.seaWater);
    // reef ledge: a low rock table breaking the surface, boulders around it
    b.add(new THREE.CylinderGeometry(3.2, 3.6, 1.4, 40), rock, new THREE.Matrix4().makeTranslation(REEF[0], REEF[1] - 0.7, REEF[2]));
    for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, d = 3.2 + r() * 2.5; prop(b, kit, ["rock_largeA", "rock_largeB", "rock_largeC", "rock_largeD"][i % 4], REEF[0] + Math.cos(a) * d, -0.4, REEF[2] + Math.sin(a) * d * 0.8, 0.8 + r() * 0.9, a); }
    for (let i = 0; i < 6; i++) prop(b, kit, "rock_smallA", REEF[0] - 2.4 + i * 0.6, REEF[1], REEF[2] - 1.6 + (i % 2) * 0.4, 0.25, i);
    // the coast of Napier far away: green hills, a few trees on the shore
    for (let i = 0; i < 9; i++) { const g = new THREE.SphereGeometry(1, 24, 12); g.scale(70 + r() * 60, 18 + r() * 22, 40); b.add(g, hill, new THREE.Matrix4().makeTranslation(SEA[0] - 320 + i * 80, -6, -280 - r() * 40)); }
    // fishing boat: hull, red stripe, deck, small cabin
    { const [x, , z] = BOAT;
      b.add(boxGeo(V(x - 1.7, -0.2, z - 0.65), V(x + 1.7, 0.55, z + 0.65)), hullW); b.add(boxGeo(V(x - 1.72, 0.3, z - 0.67), V(x + 1.72, 0.42, z + 0.67)), hullR);
      const bow = new THREE.ConeGeometry(0.65, 1.1, 4); bow.rotateZ(-Math.PI / 2); bow.rotateX(Math.PI / 4); bow.scale(1, 1.06, 1); b.add(bow, hullW, new THREE.Matrix4().makeTranslation(x + 2.2, 0.18, z));
      b.add(boxGeo(V(x - 1.6, 0.55, z - 0.55), V(x + 1.6, 0.6, z + 0.55)), deck);
      b.add(boxGeo(V(x - 1.4, 0.6, z - 0.45), V(x - 0.4, 1.45, z + 0.45)), hullW); b.add(boxGeo(V(x - 1.5, 1.45, z - 0.55), V(x - 0.3, 1.55, z + 0.55)), hullR); }

    // ================= AQUARIUM HALL =================
    b.add(quadUp(AQ[0] - 15, AQ[0] + 15, -15, 15, 8, 8, 0), floor);
    for (const [x0, x1, z0, z1] of [[-15, 15, -15, -14.6], [-15, 15, 14.6, 15], [-15, -14.6, -15, 15], [14.6, 15, -15, 15]]) bNo.add(boxGeo(V(AQ[0] + x0, 0, z0), V(AQ[0] + x1, 6.5, z1), 4), wall);
    bNo.add(boxGeo(V(AQ[0] - 15, 6.5, -15), V(AQ[0] + 15, 6.8, 15)), lam("aqCeil", () => ({ color: "#2a3e52" })));
    const tank = (cx: number, cz: number, w: number, glassTop = TANK.y1, lid = true) => {
      const x0 = cx - w / 2, x1 = cx + w / 2, z0 = cz - 0.8, z1 = cz + 0.8, y0 = TANK.y0, y1 = glassTop;
      b.add(boxGeo(V(x0 - 0.1, 0, z0 - 0.1), V(x1 + 0.1, y0, z1 + 0.1)), cab);
      b.add(boxGeo(V(x0, y0, z0), V(x1, y0 + 0.07, z1)), sand);
      const e = 0.045;
      for (const [x, z] of [[x0, z0], [x1, z0], [x0, z1], [x1, z1]]) b.add(boxGeo(V(x - e, y0, z - e), V(x + e, y1, z + e)), frame);
      for (const y of [y0 + 0.07, y1]) { b.add(boxGeo(V(x0 - e, y - e, z1 - e), V(x1 + e, y + e, z1 + e)), frame); b.add(boxGeo(V(x0 - e, y - e, z0 - e), V(x1 + e, y + e, z0 + e)), frame);
        b.add(boxGeo(V(x0 - e, y - e, z0 - e), V(x0 + e, y + e, z1 + e)), frame); b.add(boxGeo(V(x1 - e, y - e, z0 - e), V(x1 + e, y + e, z1 + e)), frame); }
      const water = new THREE.Mesh(new THREE.BoxGeometry(w - 0.06, y1 - y0 - 0.2, 1.54), glassMat); water.position.set(cx, (y0 + y1 - 0.2) / 2 + 0.03, cz); water.layers.set(NOINK); water.renderOrder = 3; R.add(water);
      for (let i = 0; i < 3; i++) prop(b, kit, "rock_smallC", x0 + 0.3 + i * (w - 0.6) / 2, y0 + 0.07, z0 + 0.3 + (i % 2) * 0.3, 0.22, i * 2);
      if (!lid) return;
      if (cx !== AQ[0]) b.add(boxGeo(V(x0 - 0.05, y1, z0 - 0.05), V(x1 + 0.05, y1 + 0.07, z1 + 0.05)), lidM);
    };
    tank(AQ[0], (TANK.z0 + TANK.z1) / 2, TANK.x1 - TANK.x0);
    this.lid = new THREE.Mesh(new THREE.BoxGeometry(TANK.x1 - TANK.x0 + 0.1, 0.07, 1.7), twoToneLid(lidM)); this.lid.castShadow = true; this.lid.receiveShadow = true; R.add(this.lid);
    tank(TANK_B[0], TANK_B[2], 1.6, TANK.y1, false); tank(TANK_C[0], TANK_C[2], 2.2, TANK.y1, true);
    for (let i = 0; i < 4; i++) tank(AQ[0] - 9 + i * 6, -12.6, 3.6, 3.0, true);
    // ================= PIPE =================
    { const a = V(...PIPE_A), c = V(...PIPE_B), d = c.clone().sub(a), L = d.length();
      const tube = new THREE.CylinderGeometry(0.9, 0.9, L, 32, 1, true); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.clone().normalize());
      const m = new THREE.Matrix4().compose(a.clone().add(c).multiplyScalar(0.5), q, V(1, 1, 1));
      bNo.add(tube, pipeM, m);
      for (let i = 1; i < 17; i++) { const rg = new THREE.TorusGeometry(0.86, 0.06, 8, 32); rg.rotateX(Math.PI / 2); const p = a.clone().addScaledVector(d, i / 17); bNo.add(rg, pipeD, new THREE.Matrix4().compose(p, q, V(1, 1, 1))); } }
    // ================= OCEAN (underwater) =================
    b.add(quadUp(OC[0] - 220, OC[0] + 220, -220, 220, 80, 80, -10), sand);
    for (let i = 0; i < 40; i++) { const x = OC[0] - 30 + r() * 60, z = -20 - r() * 30; prop(b, kit, ["rock_largeA", "rock_largeB", "rock_largeC", "rock_largeD"][i % 4], x, -10, z, 1.5 + r() * 3.5, r() * 6); }
    for (let i = 0; i < 14; i++) { const x = OC[0] - 14 + r() * 28, z = -2 - r() * 10; if (Math.hypot(x - HOLE[0], z - HOLE[2]) > 2.2 && Math.hypot(x - OC[0], z + 6) > 2.5) prop(b, kit, r() < 0.5 ? "rock_largeB" : "rock_smallA", x, -10, z, 0.6 + r() * 1.2, r() * 6); }
    // rock wall with the pipe mouth
    for (let i = 0; i < 7; i++) b.add(new THREE.DodecahedronGeometry(2.2 + r() * 1.4, 1), rock, new THREE.Matrix4().makeTranslation(PIPE_OUT[0] - 3 + (i % 4) * 1.4, -9 + Math.floor(i / 4) * 2.4, PIPE_OUT[2] - 2.5 - r()));
    { const g = new THREE.CylinderGeometry(0.75, 0.75, 3, 28, 1, true); g.rotateZ(Math.PI / 2); bNo.add(g, pipeM, new THREE.Matrix4().makeTranslation(PIPE_OUT[0] - 0.5, PIPE_OUT[1] + 0.6, PIPE_OUT[2]));
      const g2 = g.clone(); g2.scale(-0.98, 0.98, 0.98); bNo.add(g2, pipeD, new THREE.Matrix4().makeTranslation(PIPE_OUT[0] - 0.5, PIPE_OUT[1] + 0.6, PIPE_OUT[2]));
      const rim = new THREE.TorusGeometry(0.78, 0.09, 10, 32); rim.rotateY(Math.PI / 2); b.add(rim, pipeD, new THREE.Matrix4().makeTranslation(PIPE_OUT[0] + 1.0, PIPE_OUT[1] + 0.6, PIPE_OUT[2])); }
    // the rock ring (a hole the octopus fits through) on a rock pile
    { const ring = new THREE.TorusGeometry(0.62, 0.3, 14, 36); b.add(ring, rock, new THREE.Matrix4().makeTranslation(HOLE[0], HOLE[1] + 0.25, HOLE[2]));
      for (let i = 0; i < 4; i++) prop(b, kit, "rock_largeC", HOLE[0] - 1 + i * 0.7, -10, HOLE[2] - 0.6 + (i % 2) * 0.5, 1.4, i); }
    // water surface seen from below
    this.surf = new THREE.Mesh(quadUp(OC[0] - 200, OC[0] + 200, -200, 200, 1, 1, 0), new THREE.MeshBasicMaterial({ color: "#4fb4d4", side: THREE.DoubleSide, fog: true }));
    this.surf.layers.set(NOINK); R.add(this.surf);
    b.build(R); bNo.build(R, false);
    void S; void A; void O;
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
    const t = f / FPS, s = SHOTS[id - 1], LN = s.light as LightName, L = LIGHTS[LN], K = LOOK[LN];
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 10, 95);
    this.sun.position.copy(focus).addScaledVector(sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad; CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar; scene.fog = this.fog; scene.background = s.place === "ocean" || s.place === "pipe" ? this.fog.color : null;
    const under = s.place === "ocean", sea = s.place === "sea";
    this.sky.visible = !under; this.surf.visible = under; this.seaWater.visible = sea;
    for (const m of this.clouds) { m.visible = sea; m.lookAt(cam.position.x, m.position.y, cam.position.z); }
    const wc = K.water, Wu = this.WU;
    untone(wc.near, Wu.wNearC.value); untone(wc.mid, Wu.wMidC.value); untone(wc.far, Wu.wFarC.value);
    untone(wc.crest, Wu.wCrest.value); untone(wc.trough, Wu.wTrough.value); untone(wc.glint, Wu.wGlint.value);
    Wu.wShade.value.set(...wc.shade); Wu.wTime.value = t;
    // the main tank's lid: closed by day, slid left by the gap at night
    const g = s.light === "night" ? lidGap(f) : 0;
    this.lid.position.set(AQ[0] - 0.3 * g, TANK.y1 + 0.035, (TANK.z0 + TANK.z1) / 2);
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
      const e2 = this.fx(fi++);
      e2.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw); e2.use(!!p.soft); e2.mesh.visible = true;
      e2.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) e2.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0); else { e2.mesh.quaternion.copy(cam.quaternion); e2.mesh.rotateZ(p.rot ?? 0); }
      e2.mesh.scale.set(p.w, p.h, 1); fused.push(e2);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const e3 of fused) e3.bind();
    return focus;
  }
}
const twoToneLid = (m: THREE.Material) => m;
