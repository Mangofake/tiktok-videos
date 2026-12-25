// THE SHAPES. A shape is a function: give it a point, it answers "how far to the surface?" (negative = inside).
// Shapes melt together with smin and carve each other with smax. mesh() then wraps the result in triangles.
import * as THREE from 'three';

export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k / 4; }; // join, soft by k
export const smax = (a, b, k) => -smin(-a, -b, k);                                                                           // cut, soft by k

export const sphere = (x, y, z, c, r) => Math.hypot(x - c[0], y - c[1], z - c[2]) - r;
export function ellipsoid(x, y, z, c, r) {
  const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2], k = Math.hypot(a, b, d);
  return k < 1e-6 ? -Math.min(...r) : k * (k - 1) / Math.hypot(a / r[0], b / r[1], d / r[2]);
}
// a rounded stick from a to b, radius ra at a and rb at b: arms, legs, fingers, spouts, tails
export function stick(x, y, z, a, b, ra, rb = ra) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2];
  const t = Math.min(1, Math.max(0, (px * dx + py * dy + pz * dz) / (dx * dx + dy * dy + dz * dz)));
  return Math.hypot(px - dx * t, py - dy * t, pz - dz * t) - (ra + (rb - ra) * t);
}
export function block(x, y, z, c, half, r) {
  const a = Math.abs(x - c[0]) - half[0] + r, b = Math.abs(y - c[1]) - half[1] + r, d = Math.abs(z - c[2]) - half[2] + r;
  return Math.hypot(Math.max(a, 0), Math.max(b, 0), Math.max(d, 0)) + Math.min(Math.max(a, b, d), 0) - r;
}

// shape function -> smooth triangle mesh (surface nets). The box min..max must contain the whole shape with a cell to spare.
// step = detail: 0.008 for a body, 0.004 for a hand. Halving it takes about 8 times longer.
export function mesh(shape, min, max, step) {
  const [nx, ny, nz] = [0, 1, 2].map(i => Math.ceil((max[i] - min[i]) / step) + 1);
  const at = (i, j, k) => i + nx * (j + ny * k), V = new Float32Array(nx * ny * nz);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const v = V[at(i, j, k)] = shape(min[0] + i * step, min[1] + j * step, min[2] + k * step);
    if (v < 0 && (!i || !j || !k || i === nx - 1 || j === ny - 1 || k === nz - 1)) throw new Error(`mesh(): the shape sticks out of its box near ${[min[0] + i * step, min[1] + j * step, min[2] + k * step].map(n => n.toFixed(2))}. Make min/max bigger.`);
  }
  const pos = [], nor = [], idx = [], cell = new Int32Array(V.length).fill(-1), e = step / 2;
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let n = 0; const sum = [0, 0, 0];
    for (let axis = 0; axis < 3; axis++) for (let q = 0; q < 4; q++) { // the 12 edges of this cell
      const o = [0, 0, 0]; o[(axis + 1) % 3] = q & 1; o[(axis + 2) % 3] = q >> 1; const p = [...o]; p[axis] = 1;
      const a = V[at(i + o[0], j + o[1], k + o[2])], b = V[at(i + p[0], j + p[1], k + p[2])];
      if ((a < 0) === (b < 0)) continue;
      o[axis] = a / (a - b); sum[0] += o[0]; sum[1] += o[1]; sum[2] += o[2]; n++;
    }
    if (!n) continue;
    cell[at(i, j, k)] = pos.length / 3;
    const x = min[0] + (i + sum[0] / n) * step, y = min[1] + (j + sum[1] / n) * step, z = min[2] + (k + sum[2] / n) * step;
    const g = [shape(x + e, y, z) - shape(x - e, y, z), shape(x, y + e, z) - shape(x, y - e, z), shape(x, y, z + e) - shape(x, y, z - e)], l = Math.hypot(...g) || 1;
    pos.push(x, y, z); nor.push(g[0] / l, g[1] / l, g[2] / l);
  }
  if (!pos.length) throw new Error('mesh(): nothing inside the box. Check the shape and min/max.');
  const stride = [1, nx, nx * ny];
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const p = at(i, j, k), inside = V[p] < 0;
    for (let axis = 0; axis < 3; axis++) {
      if (inside === (V[p + stride[axis]] < 0)) continue;
      const u = stride[(axis + 1) % 3], v = stride[(axis + 2) % 3], [a, b, c, d] = [cell[p - u - v], cell[p - v], cell[p], cell[p - u]];
      if (inside) idx.push(a, b, c, a, c, d); else idx.push(a, c, b, a, d, c);
    }
  }
  const G = new THREE.BufferGeometry();
  G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); G.setIndex(idx);
  return G;
}

// left hand -> right hand
export function mirror(G) {
  const g = G.clone(), p = g.attributes.position, n = g.attributes.normal, i = g.index.array;
  for (let v = 0; v < p.count; v++) { p.setX(v, -p.getX(v)); n.setX(v, -n.getX(v)); }
  for (let t = 0; t < i.length; t += 3) [i[t + 1], i[t + 2]] = [i[t + 2], i[t + 1]];
  return g;
}
