// THE CARTOON LIGHT. Three ideas: (1) every colour has a lit version and a shade version with a hard edge between them,
// (2) the shade is a colour, never just darker, (3) an ink line of constant thickness goes round everything.
import * as THREE from 'three';

const U = value => ({ value });
export const SCREEN = new THREE.Vector2(1920, 1080);
// Shared by every material, so one change relights the whole world. Set them in a scene's build().
export const LIGHT = { lit: U(new THREE.Color(1, 1, 1)), shade: U(new THREE.Color(1, 1, 1)), rim: U(new THREE.Color(0, 0, 0)) };
export const INK = 0x2a1a2e;

const ramp = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255, 255, 255, 255, 255]), 2, 1, THREE.RGBAFormat);
ramp.minFilter = ramp.magFilter = THREE.NearestFilter; ramp.needsUpdate = true;

// color = in the light. shade = what the colour is multiplied by in shadow: tinted (purple, blue, wine), not grey.
export function toon(color, shade = 0xa890c0, options = {}) {
  const m = new THREE.MeshToonMaterial({ color, gradientMap: ramp, ...options }), uShade = U(new THREE.Color(shade));
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uShade, uLit: LIGHT.lit, uShadeAll: LIGHT.shade, uRim: LIGHT.rim });
    s.fragmentShader = 'uniform vec3 uShade, uLit, uShadeAll, uRim;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `
      vec3 base_ = max(diffuseColor.rgb, vec3(1e-3));
      float lit_ = smoothstep(0.35, 0.5, dot(reflectedLight.directDiffuse / base_, vec3(0.3333))); // light AND cast shadows
      float edge_ = smoothstep(0.78, 0.84, 1.0 - abs(dot(normalize(normal), normalize(vViewPosition))));
      outgoingLight = mix(diffuseColor.rgb * uShade * uShadeAll, diffuseColor.rgb * uLit, lit_) + uRim * edge_ * lit_;
      #include <opaque_fragment>`);
  };
  return m;
}
// The ink line: the same mesh again, inside out, pushed outwards by a fixed number of pixels.
function inkMaterial(px) {
  const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uScreen: U(SCREEN), uPx: U(px) });
    s.vertexShader = 'uniform vec2 uScreen; uniform float uPx;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      #ifdef USE_SKINNING
        vec3 n_ = -normalize(transformedNormal); // three.js flips it for the back side
      #else
        vec3 n_ = normalize(normalMatrix * normal);
      #endif
      vec2 dir_ = normalize((projectionMatrix * vec4(n_, 0.0)).xy * uScreen + 1e-6);
      gl_Position.xy += dir_ * uPx * (min(uScreen.x, uScreen.y) / 1080.0) * 2.0 / uScreen * gl_Position.w;`);
  };
  return m;
}
export function ink(m, px = 3) {
  let line;
  if (m.isSkinnedMesh) { line = new THREE.SkinnedMesh(m.geometry, inkMaterial(px)); line.bind(m.skeleton, m.bindMatrix); m.parent.add(line); }
  else { line = new THREE.Mesh(m.geometry, inkMaterial(px)); m.add(line); }
  line.frustumCulled = false; return line;
}
