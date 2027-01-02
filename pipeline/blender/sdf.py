"""Sculpt an animal as a signed distance field (blended ellipsoids + capsules) and mesh it with marching cubes.
Runs in the container (numpy + scikit-image), NOT inside Blender. Units: 1.0 = the animal's standing height,
z up, the animal faces -y (toward the default camera). Output: an .npz with v (verts) and f (faces) for kit.load_mesh().

    from sdf import ell, cap, smin, build
    def body(p): ...            # return the distance, negative inside
    build(body, (-0.3, 0.3), (-0.35, 0.6), (0, 1.0), "animal.npz")

Tips: smin radius k 0.02-0.06 melts parts together (bigger = softer); keep every part >= 2 grid steps thick;
ellipsoid radii are half-sizes. Pixar look = big head (30-40 % of height), big eyes, short limbs, round shapes."""
import numpy as np
from skimage.measure import marching_cubes


def ell(p, c, r):
    """Ellipsoid centred at c with half-sizes r (approximate distance, fine for blending)."""
    q = (p - np.asarray(c)) / np.asarray(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.asarray(r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def cap(p, a, b, r):
    """Capsule from a to b with radius r (legs, arms, tails, necks)."""
    a, b = np.asarray(a, float), np.asarray(b, float); pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)[..., None]; return np.linalg.norm(pa - ba * h, axis=-1) - r


def cone(p, a, b, ra, rb):
    """Tapered capsule: radius ra at a, rb at b (horns, beaks, tapering tails)."""
    a, b = np.asarray(a, float), np.asarray(b, float); pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)[..., None]; return np.linalg.norm(pa - ba * h, axis=-1) - (ra + (rb - ra) * h[..., 0])


def smin(a, b, k):
    """Smooth union: melts two shapes together over distance k."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    """Smooth subtraction helper: smax(a, -b, k) carves b out of a (mouths, eye sockets)."""
    return -smin(-a, -b, k)


def build(fn, xr, yr, zr, out, step=0.0045):
    """Sample fn on a grid over the ranges (x, y, z) and write the mesh to out (.npz). Returns (v, f)."""
    xs = np.arange(xr[0], xr[1], step); ys = np.arange(yr[0], yr[1], step); zs = np.arange(zr[0], zr[1], step)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); P = np.stack([X, Y, Z], -1).astype(np.float32)
    D = np.empty(X.shape, np.float32)
    for i in range(0, len(xs), 16): D[i:i + 16] = fn(P[i:i + 16])
    v, f, _, _ = marching_cubes(D, 0.0, spacing=(step, step, step)); v += np.array([xs[0], ys[0], zs[0]])
    v, f = v.astype(np.float32), f.astype(np.int32)
    np.savez_compressed(out, v=v, f=f)
    print("mesh", v.shape, f.shape, "bounds", v.min(0).round(3), v.max(0).round(3))
    return v, f
