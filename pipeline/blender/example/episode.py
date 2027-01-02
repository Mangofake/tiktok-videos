"""Example Blender episode: the 10 s meerkat test the owner approved (2027-01-01), written on the kit.
A real episode copies this file to episodes/epNN/blender/episode.py and replaces the four EPISODE blocks
(colours + bare spots, rig + weights, set, BEATS/SHOTS timed to timeline.json). Everything else comes from kit.py.

Run inside Blender (next to kit.py, the animal's .npz and, for real episodes, timeline.json):
  blender -b -P episode.py -- <outdir> [stills 30,100] [res%] [eevee] [mp4 <out.mp4>]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..")):
    if os.path.exists(os.path.join(p, "kit.py")): sys.path.insert(0, p)
import bpy  # noqa: F401  (loads mathutils when run with the pip bpy module)
import numpy as np
from mathutils import Vector
import kit
from kit import lerp, smooth, sstep, eback

A = kit.args()
SECONDS = 10.0                       # real episodes: kit.timeline(".../timeline.json")["total"]
sc = kit.reset(24, SECONDS); FPS = kit.FPS

# ================================================================ EPISODE: the animal, its colours, bare spots
NPZ = next(os.path.join(d, "meerkat.npz") for d in (HERE, os.getcwd()) if os.path.exists(os.path.join(d, "meerkat.npz")))
hero, V = kit.load_mesh(NPZ, "Meerkat"); x, y, z = V.T
TAN = np.array([0.60, 0.38, 0.19]); CREAM = np.array([0.88, 0.72, 0.50]); DARK = np.array([0.20, 0.12, 0.07]); BLACK = np.array([0.05, 0.04, 0.04])
col = np.tile(TAN, (len(V), 1))
def mix(c, w, k=1.0): return col * (1 - k * w[:, None]) + c * k * w[:, None]
belly = np.clip((-y - 0.02) / 0.10, 0, 1) * (z > 0.15) * (z < 0.74); col = mix(CREAM, belly)
face = np.clip((-y - 0.08) / 0.08, 0, 1) * (z > 0.72); col = mix(CREAM, face, 0.6)
col = mix(DARK, (y > 0.02) * (z > 0.18) * (z < 0.62) * (0.5 + 0.5 * np.sin(z * 95)) ** 3 * 0.55)      # back stripes
EYES = [(0.058 * s, -0.108, 0.852) for s in (1, -1)]
for s in (1, -1):
    d = np.sqrt((x - 0.058 * s) ** 2 + ((y + 0.105) * 0.8) ** 2 + ((z - 0.845) * 1.2) ** 2); col = mix(DARK, np.clip((0.075 - d) / 0.025, 0, 1))  # eye patches
    de = np.sqrt((x - 0.125 * s) ** 2 + (y - 0.035) ** 2 + (z - 0.86) ** 2); col = mix(DARK, np.clip((0.045 - de) / 0.015, 0, 1))         # ears
col = mix(BLACK, np.clip((y - 0.42) / 0.06, 0, 1) * (z < 0.08))        # tail tip
col = mix(DARK, np.clip((-y - 0.19) / 0.04, 0, 1), 0.8)                 # snout
kit.paint(hero, col); kit.skin(hero)

# ================================================================ EPISODE: rig + weights (soft bands across joints)
rig = kit.armature([("root", (0, 0, 0), (0, 0, 0.08), None), ("hips", (0, 0.02, 0.16), (0, 0.01, 0.45), "root"),
                    ("chest", (0, 0.01, 0.45), (0, 0, 0.66), "hips"), ("neck", (0, 0, 0.60), (0, -0.01, 0.74), "chest"),
                    ("head", (0, -0.01, 0.74), (0, -0.02, 0.98), "neck"),
                    ("armL", (0.095, -0.06, 0.57), (0.066, -0.145, 0.43), "chest"), ("armR", (-0.095, -0.06, 0.57), (-0.066, -0.145, 0.43), "chest"),
                    ("tail1", (0, 0.14, 0.13), (0, 0.27, 0.04), "hips"), ("tail2", (0, 0.27, 0.04), (0, 0.52, 0.025), "tail1")])
W = {}
W["armL"] = np.clip((0.06 - kit.segdist(V, (0.095, -0.06, 0.57), (0.066, -0.145, 0.43))) / 0.03, 0, 1) * (x > 0.03)
W["armR"] = np.clip((0.06 - kit.segdist(V, (-0.095, -0.06, 0.57), (-0.066, -0.145, 0.43))) / 0.03, 0, 1) * (x < -0.03)
tailm = (y > 0.13) * (z < 0.16)
W["tail1"] = tailm * np.clip((0.33 - y) / 0.08, 0, 1); W["tail2"] = tailm * np.clip((y - 0.25) / 0.08, 0, 1)
notarm = 1 - np.maximum(W["armL"], W["armR"])
W["head"] = kit.band(z, 0.70, 0.80) * notarm
W["neck"] = kit.band(z, 0.55, 0.66) * (1 - W["head"]) * notarm
W["chest"] = kit.band(z, 0.36, 0.50) * (1 - W["head"] - W["neck"]) * notarm * (1 - tailm)
W["root"] = np.clip((0.06 - z) / 0.04, 0, 1) * (1 - tailm)
W["hips"] = np.clip(1 - sum(W.values()), 0, 1)
kit.skin_to(hero, rig, W)
# fur: none on the eyes, the nose or the snout tip; shorter on the face, longer on the back and tail
dens = np.ones(len(V))
for ec in EYES: dens *= np.clip((np.linalg.norm(V - np.array(ec), axis=1) - 0.048) / 0.02, 0, 1)
dens *= np.clip((np.linalg.norm(V - np.array((0, -0.243, 0.805)), axis=1) - 0.03) / 0.03, 0, 1) * np.clip((-y - 0.215) / -0.03, 0, 1)
length = (0.45 + 0.35 * np.clip((y + 0.02) / 0.1, 0, 1) + 0.5 * tailm * np.clip((y - 0.15) / 0.3, 0, 1)) * (1 - 0.45 * face)
kit.add_fur(hero, dens, length / 1.3, count=20000 if A["stills"] else 40000, children=6 if A["stills"] else 9)
gaze = kit.eyes(rig, EYES, 0.040)
nose, _ = kit.mat("Nose", (0.03, 0.02, 0.02), 0.25, **{"Coat Weight": 0.6})
kit.parent_bone(kit.sphere("Nose", (0, -0.243, 0.805), 0.024, nose), rig, "head")
family = kit.static_copies([hero] + [o for o in sc.objects if o.name.split(".")[0] in ("Sclera", "Iris", "Pupil", "HL", "Nose")], "Family")

# ================================================================ EPISODE: the set (desert at sunset)
kit.sky("sunset"); L = kit.lights("sunset")
BURROWS = [(0.0, 0.0), (-0.78, 0.55), (-1.25, 1.25), (1.55, 1.35), (0.30, 1.75)]; ROCK = (0.95, 0.45)
def height(gx, gy):
    r = math.hypot(gx - 0.3, gy - 1.2)
    zz = (0.55 * math.sin(gx * 0.35 + 0.6 * math.sin(gy * 0.2)) * math.cos(gy * 0.28) + max(0, gy - 6) * 0.12) * sstep(4.5, 9.0, r)
    for bx, by in BURROWS: zz += 0.07 * math.exp(-((math.hypot(gx - bx, gy - by) - 0.24) / 0.09) ** 2)   # mound rings
    return zz
kit.ground(height, m=kit.sand_mat())
hole, _ = kit.mat("Hole", (0.02, 0.012, 0.008), 1.0)
for bx, by in BURROWS: kit.hole((bx, by, -0.025), 0.19, hole)
random.seed(7); rockm, _ = kit.mat("Rock", (0.52, 0.36, 0.26), 0.8)
kit.rock((ROCK[0], ROCK[1], 0.0), 0.42, rockm, 0.62)
for i in range(14):
    a = random.uniform(0, 6.28); d = random.uniform(1.5, 5)
    kit.rock((0.3 + d * math.cos(a), 3.0 + d * math.sin(a), 0), random.uniform(0.08, 0.35), rockm, random.uniform(0.4, 0.8), 3)
bark, _ = kit.mat("Bark", (0.16, 0.10, 0.07), 0.9); leaf, _ = kit.mat("Leaf", (0.24, 0.32, 0.12), 0.8)
for i in range(9): kit.tree((random.uniform(-14, 14), random.uniform(12, 26)), random.uniform(2.5, 4.0), bark, leaf)

# ================================================================ EPISODE: animation beats (times in seconds)
def hero_pose(t):
    """(x, y, z, sx, sz, yaw, pitch, eye, blink) at time t. Real episodes time these to timeline.json chunks."""
    bx, by = BURROWS[0]; rx, ry = ROCK; rtop = 0.33
    yaw = pitch = 0.0; eye = 1.0; sx = sz = 1.0
    if t < 0.8: X, Y, Z = bx, by, -1.12
    elif t < 1.6: X, Y, Z = bx, by, lerp(-1.12, -0.46, eback((t - 0.8) / 0.8))                 # pops out of the burrow
    elif t < 3.2:
        X, Y, Z = bx, by, -0.46 + 0.006 * math.sin(t * 6)
        yaw = math.radians(35) * sstep(1.7, 2.0, t) - math.radians(70) * sstep(2.3, 2.6, t) + math.radians(35) * sstep(2.9, 3.1, t)
    elif t < 3.45:                                                                             # anticipation squash
        k = (t - 3.2) / 0.25; X, Y, Z = bx, by, lerp(-0.46, -0.56, smooth(k)); sz = 1 - 0.08 * smooth(k); sx = 1 + 0.05 * smooth(k)
    elif t < 3.95:                                                                             # jump onto the rock (stretch)
        k = (t - 3.45) / 0.5; X, Y = lerp(bx, rx, smooth(k)), lerp(by, ry, smooth(k))
        Z = lerp(-0.56, rtop, k) + 0.55 * math.sin(math.pi * k); st = math.sin(math.pi * min(1, k * 1.4)); sz = 1 + 0.14 * st; sx = 1 - 0.07 * st
    elif t < 7.3:                                                                              # sentinel on the rock
        X, Y, Z = rx, ry, rtop
        land = (t - 3.95) / 0.18
        if land < 1: sq = math.sin(math.pi * land); sz = 1 - 0.13 * sq; sx = 1 + 0.07 * sq
        sz *= 1 + 0.012 * math.sin(t * 5)
        yaw = math.radians(25) * math.sin((t - 4.2) * 1.1) * sstep(4.2, 4.8, t) * (1 - sstep(6.6, 6.8, t))
        pitch = -math.radians(22) * sstep(6.7, 6.9, t); eye = 1 + 0.18 * sstep(6.75, 6.85, t)
    elif t < 7.95:                                                                             # alarm: dives back in
        k = (t - 7.3) / 0.65; X, Y = lerp(rx, bx, smooth(k)), lerp(ry, by, smooth(k))
        Z = lerp(rtop, -1.12, k ** 1.6) + 0.35 * math.sin(math.pi * min(1, k * 1.3)); sz = 1.12; sx = 0.94; eye = 1.18
    elif t < 8.9: X, Y, Z = bx, by, -1.12
    else: X, Y, Z = bx, by, lerp(-1.12, -0.62, eback((t - 8.9) / 0.5))                        # peeks out again
    blink = t % 2.7 < 0.1 or abs(t - 9.6) < 0.06
    return X, Y, Z, sx, sz, yaw, pitch, eye, blink

for f in range(kit.END + 1):
    t = f / FPS; X, Y, Z, sx, sz, yaw, pitch, eye, blink = hero_pose(t)
    rig.location = (X, Y, Z); rig.scale = (sx, sx, sz); rig.keyframe_insert("location", frame=f); rig.keyframe_insert("scale", frame=f)
    kit.pose_head(rig, f, yaw, pitch)
    for n, ph in (("tail1", 0), ("tail2", 0.6)): kit.key_rot(rig, n, f, (0, 0, 0.25 * math.sin(t * 3 + ph)))
    for n, s in (("armL", 1), ("armR", -1)): kit.key_rot(rig, n, f, (0.08 * math.sin(t * 4 + s), 0, 0))
    kit.blink_key(gaze, f, blink, eye)

for i, (bi, tp, rot) in enumerate([(1, 4.5, -25), (2, 5.0, 20), (3, 5.4, -40), (4, 5.9, 10)]):   # the family pops up
    bx, by = BURROWS[bi]; o = kit.instance(family, (bx, by, -1.0), math.radians(rot), 0.96 + 0.05 * (i % 2))
    for f in range(kit.END + 1):
        t = f / FPS; up = eback((t - tp) / 0.45) if t > tp else 0.0; down = sstep(7.3 + 0.08 * i, 7.5 + 0.08 * i, t)
        o.location = (bx, by, lerp(-1.0, -0.20 - 0.05 * i, up) * (1 - down) - down); o.keyframe_insert("location", frame=f)

# ================================================================ EPISODE: shots (hard cuts; every shot moves)
def head(t): X, Y, Z, *_ = hero_pose(t); return Vector((X, Y, Z + 0.82))
kit.shot("C1", 0.0, 3.2, 85, [(0.0, (0.45, -1.75, 0.24)), (3.2, (0.36, -1.40, 0.21))], lambda t: Vector((0, 0, max(0.05, head(t).z - 0.05))), 2.2, 1.7)
kit.shot("C2", 3.2, 4.25, 35, [(3.2, (-0.9, -2.0, 0.6)), (4.25, (-0.6, -1.9, 0.95))], lambda t: head(t) - Vector((0, 0, 0.3)), 4)
kit.shot("C3", 4.25, 7.3, 85, [(4.25, (ROCK[0] - 1.5, ROCK[1] - 1.1, 0.35)), (5.7, (ROCK[0] - 0.6, ROCK[1] - 1.7, 0.30)), (7.3, (ROCK[0] + 0.5, ROCK[1] - 1.55, 0.38))],
         lambda t: head(t) - Vector((0, 0, 0.18)), 2.0, 1.7)
kit.shot("C4", 7.3, 8.6, 28, [(7.3, (0.6, -3.2, 1.6)), (8.6, (0.5, -4.6, 2.3))], lambda t: Vector((0.1, 1.0, 0.1)), 8)
kit.shot("C5", 8.6, 10.0, 85, [(8.6, (0.42, -1.8, 0.30)), (10.0, (0.36, -1.5, 0.27))], lambda t: Vector((0, 0, max(0.05, head(t).z - 0.1))), 2.2, 1.7)

kit.render_setup(A)
kit.render(A, "meerkat_example")
