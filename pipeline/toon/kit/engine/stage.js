// Puts a scene together: world + cast + voice + camera. The result is frame(u): draw the film at u seconds, any order, always the same.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { LIGHT, SCREEN, toon, ink } from './look.js';
import { smooth, blend } from './num.js';
import { makeActor } from './actor.js';

// ready-made ways to put simple things in a world
export function props(parent) {
  const add = (geo, mat, at = [0, 0, 0], { px = 2.5, turn } = {}) => { const m = new THREE.Mesh(geo, mat); m.position.set(...at); if (turn) m.rotation.set(...turn); m.castShadow = m.receiveShadow = true; parent.add(m); if (px) ink(m, px); return m; };
  return { add,
    box: (w, h, d, mat, at, o) => add(new RoundedBoxGeometry(w, h, d, 3, Math.min(w, h, d) * 0.18), mat, at, o),
    ball: (r, mat, at, o) => add(new THREE.SphereGeometry(r, 40, 28), mat, at, o),
    tube: (top, bottom, h, mat, at, o) => add(new THREE.CylinderGeometry(top, bottom, h, 48), mat, at, o),
    spin: (profile, mat, at, o) => add(new THREE.LatheGeometry(profile.map(p => new THREE.Vector2(...p)), 56), mat, at, o), // cups, vases, lamps: [[radius, height], ...]
    sky: (top, bottom, r = 40) => { const c = document.createElement('canvas'); c.width = 4; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0.25, top); g.addColorStop(0.62, bottom); x.fillStyle = g; x.fillRect(0, 0, 4, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false })); parent.add(m); return m; } };
}

export async function stage(scene, { width, height }) {
  const silent = { duration: scene.length ?? 5, lines: [], loud: [], fps: 30 };
  const voice = scene.voice ? await fetch(`voice/${scene.voice}.json`, { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error(`voice/${scene.voice}.json is missing. Make it first: see "Voice" in SKILL.md`); return r.json(); }) : silent;
  const words = voice.lines.flatMap(l => l.words), length = Math.max(scene.length ?? 0, voice.duration + (scene.tail ?? 0.8));
  const loud = u => voice.loud[Math.floor(u * voice.fps)] ?? 0, clean = s => s.toLowerCase().replace(/[^a-z0-9']/g, '');
  // times to hang cues on: line(2) = when line 2 starts, word('boil') = when it is said, word('the', 3) = its third time
  const cue = {
    length, line: n => { const l = voice.lines[n - 1]; if (!l) throw new Error(`There is no line ${n}: the voice has ${voice.lines.length}`); return l.start; }, lineEnd: n => { cue.line(n); return voice.lines[n - 1].end; },
    word: (w, nth = 1) => { const q = words.filter(x => clean(x[0]) === clean(w))[nth - 1]; if (!q) throw new Error(`"${w}"${nth > 1 ? ` (time ${nth})` : ''} is not in the voice`); return q[1]; },
  };

  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(width, height); R.shadowMap.enabled = true; SCREEN.set(width, height); document.body.appendChild(R.domElement);
  const S = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, width / height, 0.05, 200), sun = new THREE.DirectionalLight(0xffffff, Math.PI);
  sun.position.set(-2.2, 4, 3.2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = 0.02; Object.assign(sun.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -2.5, near: 0.1, far: 14 }); S.add(sun, sun.target);
  LIGHT.lit.value.set(1, 1, 1); LIGHT.shade.value.set(1, 1, 1); LIGHT.rim.value.set(0, 0, 0);
  const built = await scene.build({ THREE, scene: S, sun, light: LIGHT, toon, ink, ...props(S) }), plan = scene.direct(cue), names = Object.keys(built.cast ?? {});
  const actors = names.map((n, i) => { const c = built.cast[n]; S.add(c.rig.root); const mine = voice.lines.filter(l => !l.who || l.who === n); if (!plan.acts?.[n]) throw new Error(`direct() has no acts for "${n}"`); return makeActor(c, plan.acts[n], { words: mine.flatMap(l => l.words), loud: u => mine.some(l => u >= l.start && u < l.end) ? loud(u) : 0, seed: i + 1, ...plan.start?.[n] }); });
  const shots = [...plan.shots].sort((a, b) => a.at - b.at); if (!shots.length || shots[0].at > 0) throw new Error('The first shot must start at 0');
  const shotAt = u => shots.findLastIndex(s => u >= s.at);

  function frame(u) {
    const i = Math.max(0, shotAt(u)), s = shots[i], end = shots[i + 1]?.at ?? length, k = smooth(0, 1, (u - s.at) / (s.take ?? end - s.at)), v = { from: s.from, look: s.look, fov: s.fov ?? 32 }, c = s.to ? blend(v, s.to, k) : v;
    const state = Object.fromEntries(actors.map((a, n) => [names[n], a(u)])); built.update?.(u, state);
    const q = (s.shake ?? 0) * 0.01; camera.position.set(c.from[0] + q * Math.sin(u * 47), c.from[1] + q * Math.sin(u * 61 + 1), c.from[2]); camera.fov = c.fov * (width < height ? 1.25 : 1); camera.updateProjectionMatrix(); camera.lookAt(c.look[0], c.look[1], c.look[2]);
    R.render(S, camera); return { shot: i + 1, state };
  }
  return { frame, length, voice, canvas: R.domElement };
}
