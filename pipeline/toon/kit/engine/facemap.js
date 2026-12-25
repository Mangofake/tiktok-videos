// Prints the face drawing onto the front of a sculpted head, so it bends with the shape.
import * as THREE from 'three';
import { toon } from './look.js';
import { drawFace } from './face.js';
// head: a mesh made with rig.attach. center: [x, y] of the face in that mesh. size: how wide the drawing is, in metres.
export function printFace(head, { center, size, style, shade = 0xc8b0d0, pixels = 1024 }) {
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = pixels; const ctx = canvas.getContext('2d'), map = new THREE.CanvasTexture(canvas); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const G = head.geometry.clone(), p = G.attributes.position, n = G.attributes.normal, uv = [], front = [];
  for (let i = 0; i < p.count; i++) { uv.push(0.5 + (p.getX(i) - center[0]) / size, 0.5 + (p.getY(i) - center[1]) / size); p.setXYZ(i, p.getX(i) + n.getX(i) * 0.0015, p.getY(i) + n.getY(i) * 0.0015, p.getZ(i) + n.getZ(i) * 0.0015); }
  const I = G.index.array, inside = i => Math.abs(uv[i * 2] - 0.5) < 0.49 && Math.abs(uv[i * 2 + 1] - 0.5) < 0.49;
  for (let i = 0; i < I.length; i += 3) if (n.getZ(I[i]) > 0.1 && [0, 1, 2].every(q => inside(I[i + q]))) front.push(I[i], I[i + 1], I[i + 2]);
  G.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(front);
  const m = new THREE.Mesh(G, toon(0xffffff, shade, { map, transparent: true, depthWrite: false })); m.renderOrder = 2; head.add(m);
  let last = ''; return face => { const key = JSON.stringify(face); if (key === last) return; last = key; drawFace(ctx, face, style); map.needsUpdate = true; };
}
