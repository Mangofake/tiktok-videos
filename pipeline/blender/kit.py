"""Animalario Blender kit: the reusable half of every Blender ("peli animada") episode.
Import it from an episode script that runs inside Blender (4.2+, tested on 5.3):

    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kit
    A = kit.args()                      # outdir, stills, res %, eevee flag, out mp4
    kit.reset(fps=24, seconds=150)

Everything here was tuned on the meerkat test the owner approved (2027-01-01):
  - real particle fur, ~2.4 cm, coloured from the body's vertex colours (add_fur)
  - neck bone + yaw as a TWIST around each bone's own axis (pose_head) - never tilt the head sideways for a turn
  - warm sun from behind + key/fill + warm rim light, gradient sky; NO world volume (it turned everything brown)
  - 85 mm close-ups at f/2.0-2.2 dollied back (back=1.7), 28-50 mm for wides
  - EEVEE on the owner's NVIDIA: ~3.7 s per 1080x1920 frame with fur (2:30 at 24 fps = ~3.7 h)
The glow + vignette are added later with ffmpeg (see BLENDER.md), not here."""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix

FPS = 24
END = 240


# ------------------------------------------------------------------ setup
def args():
    """-- <outdir> [stills 10,50,...] [res%] [eevee] [mp4 <out.mp4>]"""
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    r = {"eevee": "eevee" in a, "mp4": None, "stills": None, "res": 100}
    a = [x for x in a if x != "eevee"]
    if "mp4" in a: i = a.index("mp4"); r["mp4"] = a[i + 1]; del a[i:i + 2]
    r["out"] = a[0] if a else os.path.join(os.getcwd(), "render")
    if len(a) > 2 and a[1] == "stills": r["stills"] = [int(x) for x in a[2].split(",")]; a = a[:1] + a[3:]
    if len(a) > 1 and a[1].isdigit(): r["res"] = int(a[1])
    os.makedirs(r["out"], exist_ok=True)
    return r


def reset(fps=24, seconds=10.0):
    global FPS, END
    FPS, END = fps, int(round(seconds * fps))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, END - 1
    return sc


def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def sstep(a, b, x): return smooth((x - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def eback(x):
    x = max(0.0, min(1.0, x)); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


# ------------------------------------------------------------------ materials
def mat(name, col, rough=0.5, **kw):
    """Principled material. kw: any Principled input name, e.g. **{"Coat Weight": 1}."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        if k in b.inputs: b.inputs[k].default_value = v
    return m, b


def emissive(name, col, strength):
    m, b = mat(name, col, 0.5)
    if "Emission Color" in b.inputs: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength
    return m


# ------------------------------------------------------------------ hero mesh, colours, fur
def load_mesh(npz, name="Hero", decimate=0.45):
    D = np.load(npz); me = bpy.data.meshes.new(name); me.from_pydata(D["v"].tolist(), [], D["f"].tolist()); me.update()
    o = link(bpy.data.objects.new(name, me)); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if decimate < 1:
        d = o.modifiers.new("dec", "DECIMATE"); d.ratio = decimate; bpy.ops.object.modifier_apply(modifier="dec")
    for p in o.data.polygons: p.use_smooth = True
    return o, np.array([v.co[:] for v in o.data.vertices])


def paint(o, col):
    """col: (Nverts, 3) linear RGB. Writes 'fur' (point, float) for the skin and 'furc' (corner, byte) that the
    particle hair reads in both EEVEE and Cycles."""
    col = np.clip(col, 0, 1)
    ca = o.data.color_attributes.new("fur", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
    cb = o.data.color_attributes.new("furc", "BYTE_COLOR", "CORNER")
    lv = np.zeros(len(o.data.loops), dtype=np.int64); o.data.loops.foreach_get("vertex_index", lv)
    cb.data.foreach_set("color", np.concatenate([col[lv], np.ones((len(lv), 1))], 1).astype(np.float32).ravel())
    o.data.color_attributes.active_color = cb
    try: o.data.color_attributes.render_color_index = list(o.data.color_attributes).index(cb)
    except Exception: pass


def skin(o, sheen=0.35, rough=0.62):
    """Body material under the fur (vertex colours + fine bump)."""
    m, b = mat("Skin", (0.8, 0.6, 0.35), rough, **{"Subsurface Weight": 0.10, "Sheen Weight": sheen, "Specular IOR Level": 0.3})
    N, L = m.node_tree.nodes, m.node_tree.links
    ac = N.new("ShaderNodeVertexColor"); ac.layer_name = "fur"; L.new(ac.outputs["Color"], b.inputs["Base Color"])
    if "Subsurface Radius" in b.inputs: b.inputs["Subsurface Radius"].default_value = (0.02, 0.012, 0.008)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 3
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.002
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    o.data.materials.append(m); return m


def vgroup(o, name, w):
    g = o.vertex_groups.new(name=name)
    for i in np.nonzero(w > 0.003)[0]: g.add([int(i)], float(w[i]), "REPLACE")
    return g


def add_fur(o, density, length, fur_cm=2.4, count=40000, children=9, comb=(0.0, 0.3, -0.8), tip_tint=(0.55, 0.45, 0.32)):
    """Particle fur on o. density/length: per-vertex 0..1 arrays (0 = bare: eyes, nose, paw pads).
    comb: direction the fur lies in object space (default: back and down). Must be called AFTER the armature
    modifier exists. Measured: hair key length = 4 x |velocity factors| -> HK scales them to fur_cm.
    Returns the ParticleSettings (shared by copies of o)."""
    vgroup(o, "fur_density", np.asarray(density)); vgroup(o, "fur_length", np.clip(np.asarray(length), 0, 1))
    hs = bpy.data.particles.new("Fur_" + o.name)
    def hset(**kw):
        for k, v in kw.items():
            try: setattr(hs, k, v)
            except Exception as ex: print("fur attr", k, ex)
    hset(type="HAIR", use_advanced_hair=True, count=count, emit_from="FACE", use_emit_random=True, hair_step=4, display_step=3,
         render_step=3, child_type="INTERPOLATED", rendered_child_count=children, child_percent=children, child_length=0.9,
         child_length_threshold=0.3, clump_factor=0.3, clump_shape=0.0, roughness_1=0.0012, roughness_endpoint=0.0010,
         roughness_2=0.0, child_radius=0.04, root_radius=1.0, tip_radius=0.0, radius_scale=0.0012, use_close_tip=True,
         tangent_factor=0.0, use_rotations=True, rotation_mode="NOR")
    HK = fur_cm / 100 / 4 / 1.15
    hset(normal_factor=0.75 * HK, object_align_factor=(comb[0] * HK, comb[1] * HK, comb[2] * HK), factor_random=0.18 * HK)
    hm = bpy.data.materials.new("Hair_" + o.name); hm.use_nodes = True; N = hm.node_tree.nodes; L = hm.node_tree.links
    pb = N["Principled BSDF"]
    vc = N.new("ShaderNodeVertexColor"); vc.layer_name = "furc"
    hi = N.new("ShaderNodeHairInfo"); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "SCREEN"
    L.new(vc.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (*tip_tint, 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.5; L.new(hi.outputs["Intercept"], mr.inputs["Value"])
    mt = N.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = 0.45
    L.new(mr.outputs["Result"], mt.inputs[0]); L.new(mt.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Roughness"].default_value = 0.45
    for k, v in (("Sheen Weight", 0.4), ("Specular IOR Level", 0.35)):
        if k in pb.inputs: pb.inputs[k].default_value = v
    o.data.materials.append(hm)
    ps = o.modifiers.new("Fur", "PARTICLE_SYSTEM").particle_system; ps.settings = hs
    ps.vertex_group_density = "fur_density"; ps.vertex_group_length = "fur_length"
    hset(material_slot=hm.name)
    return hs


# ------------------------------------------------------------------ rig
def armature(bones, name="Rig"):
    """bones: [(name, head, tail, parent or None)]. Y of each bone runs head->tail, so a twist around the bone
    (rotation_euler[1]) turns a head left/right without tilting it."""
    arm = bpy.data.armatures.new(name); rig = link(bpy.data.objects.new(name, arm))
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    for n, h, t, p in bones:
        b = arm.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def band(v, a, b): return np.clip((v - a) / (b - a), 0, 1)


def segdist(P, a, b):
    a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def skin_to(o, rig, W):
    """W: {bone: per-vertex weights}. Normalised here. Use soft bands (kit.band) across joints, never hard 0/1."""
    tot = sum(W.values()) + 1e-6
    for n, w in W.items(): vgroup(o, n, w / tot)
    md = o.modifiers.new("Arm", "ARMATURE"); md.object = rig; o.parent = rig
    return md


def parent_bone(o, rig, b):
    bpy.context.view_layer.update(); pb = rig.pose.bones[b]
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = b
    o.matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted()


def key_rot(rig, bone, f, xyz):
    b = rig.pose.bones[bone]; b.rotation_mode = "XYZ"; b.rotation_euler = xyz; b.keyframe_insert("rotation_euler", frame=f)


def pose_head(rig, f, yaw, pitch=0.0, tilt=0.0, chest="chest", neck="neck", head="head"):
    """Look left/right (yaw, radians, + = its left) and up/down (pitch). Split over chest/neck/head as twists."""
    key_rot(rig, head, f, (pitch * 0.6, yaw * 0.5, tilt - yaw * 0.08))
    key_rot(rig, neck, f, (pitch * 0.4, yaw * 0.35, 0))
    if chest: key_rot(rig, chest, f, (0.04 * math.sin(f / FPS * 2.5), yaw * 0.15, 0))


# ------------------------------------------------------------------ eyes
def sphere(name, loc, r, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.active_object; o.name = name; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o


def eyes(rig, centres, r=0.04, iris=(0.22, 0.11, 0.05), head="head", look=(0, -1, 0)):
    """Big glossy cartoon eyes. centres: eyeball centres; look: direction the pupils face. Returns the gaze empties
    (scale z -> 0.12 for a blink, uniform scale 1.18 for surprise)."""
    white, _ = mat("Sclera", (0.95, 0.94, 0.92), 0.15, **{"Coat Weight": 1.0})
    irm, _ = mat("Iris", iris, 0.1, **{"Coat Weight": 1.0})
    pup, _ = mat("Pupil", (0.01, 0.01, 0.01), 0.05, **{"Coat Weight": 1.0})
    hl = emissive("HL", (1, 1, 1), 3.0)
    lk = Vector(look).normalized(); out = []
    for c in centres:
        c = Vector(c); e = link(bpy.data.objects.new("Gaze", None)); e.location = c; parent_bone(e, rig, head); out.append(e)
        side = 1 if c.x >= 0 else -1
        parts = [sphere("Sclera", c, r, white), sphere("Iris", c + lk * (0.55 * r) + Vector((0.075 * r * side, 0, 0.05 * r)), 0.65 * r, irm),
                 sphere("Pupil", c + lk * (0.85 * r) + Vector((0.1 * r * side, 0, 0.05 * r)), 0.4 * r, pup),
                 sphere("HL", c + lk * (1.0 * r) + Vector((-0.2 * r * side, 0, 0.35 * r)), 0.16 * r, hl, 12)]
        for o in parts:
            bpy.context.view_layer.update(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return out


def blink_key(gaze, f, blink, wide=1.0):
    for e in gaze:
        e.scale = (wide, wide, wide * (0.12 if blink else 1.0)); e.keyframe_insert("scale", frame=f)


def static_copies(objs, name="Crowd"):
    """Rest-pose copies (fur kept, armature dropped) in a collection, for families/herds via instance()."""
    col = bpy.data.collections.new(name); bpy.context.view_layer.update()
    for o in objs:
        c = o.copy(); c.parent = None; c.matrix_world = o.matrix_world.copy()
        for m_ in list(c.modifiers):
            if m_.type == "ARMATURE": c.modifiers.remove(m_)
        col.objects.link(c)
    return col


def instance(col, loc=(0, 0, 0), rot_z=0.0, s=1.0):
    o = link(bpy.data.objects.new("Inst", None)); o.instance_type = "COLLECTION"; o.instance_collection = col
    o.location = loc; o.rotation_euler = (0, 0, rot_z); o.scale = (s, s, s); return o


# ------------------------------------------------------------------ world + light presets
SKIES = {   # (horizon, top, strength)
    "sunset": ((1.0, 0.55, 0.30), (0.22, 0.42, 0.85), 0.55),
    "day": ((0.78, 0.86, 0.98), (0.20, 0.45, 0.92), 0.75),
    "night": ((0.10, 0.12, 0.25), (0.01, 0.02, 0.06), 0.35),
    "jungle": ((0.75, 0.88, 0.80), (0.28, 0.55, 0.78), 0.65),
}


def sky(preset="sunset"):
    hz, top, st = SKIES[preset]
    w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; T.nodes.clear()
    out = T.nodes.new("ShaderNodeOutputWorld"); bg = T.nodes.new("ShaderNodeBackground")
    tc = T.nodes.new("ShaderNodeTexCoord"); sp = T.nodes.new("ShaderNodeSeparateXYZ"); cr = T.nodes.new("ShaderNodeValToRGB")
    mr = T.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.6
    T.links.new(tc.outputs["Generated"], sp.inputs[0]); T.links.new(sp.outputs["Z"], mr.inputs["Value"]); T.links.new(mr.outputs["Result"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (*hz, 1); cr.color_ramp.elements[1].color = (*top, 1); cr.color_ramp.elements[1].position = 0.75
    T.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = st; T.links.new(bg.outputs[0], out.inputs[0])
    return bg


def area(name, loc, target, energy, size, col):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = col
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    return o


def lights(preset="sunset", subject=(0.5, 0.5, 0.35)):
    """Sun from behind the subject (natural rim), warm key, cool fill, warm rim area light.
    Returns dict of light objects so shots can move them (e.g. key/rim follow the hero)."""
    P = {"sunset": dict(sun=4.8, suncol=(1.0, 0.66, 0.40), el=10, key=60, rim=140),
         "day": dict(sun=5.5, suncol=(1.0, 0.93, 0.82), el=45, key=40, rim=80),
         "night": dict(sun=0.6, suncol=(0.55, 0.65, 1.0), el=30, key=25, rim=60),
         "jungle": dict(sun=4.0, suncol=(1.0, 0.9, 0.72), el=40, key=45, rim=90)}[preset]
    s = bpy.data.lights.new("Sun", "SUN"); s.energy = P["sun"]; s.color = P["suncol"]; s.angle = math.radians(3)
    so = link(bpy.data.objects.new("Sun", s)); so.rotation_euler = (math.radians(90 - P["el"]), 0, math.radians(160))
    sub = Vector(subject)
    return {"sun": so,
            "key": area("Key", sub + Vector((-2.1, -2.7, 1.25)), sub, P["key"], 2.5, (1.0, 0.9, 0.78)),
            "fill": area("Fill", sub + Vector((2.0, -2.5, 0.65)), sub, P["key"] * 0.3, 4, (0.55, 0.7, 1.0)),
            "rim": area("Rim", sub + Vector((-0.1, 1.9, 1.15)), sub + Vector((0, -0.2, 0.35)), P["rim"], 1.2, (1.0, 0.72, 0.45))}


def follow(light, f, subject, offset):
    """Keep a key/rim light at a fixed offset from a moving subject (call every frame you key)."""
    light.location = Vector(subject) + Vector(offset); light.keyframe_insert("location", frame=f)
    light.rotation_euler = (Vector(subject) - light.location).to_track_quat("-Z", "Y").to_euler(); light.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ terrain + props
def ground(height, size=80, res=260, m=None):
    """height(x, y) -> z. Returns the ground object."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=size); g = bpy.context.active_object
    for v in g.data.vertices: v.co.z = height(v.co.x, v.co.y)
    bpy.ops.object.shade_smooth()
    if m: g.data.materials.append(m)
    return g


def sand_mat(c0=(0.78, 0.45, 0.22), c1=(0.98, 0.70, 0.40), ripples=True, name="Sand"):
    m, b = mat(name, c1, 0.9); N, L = m.node_tree.nodes, m.node_tree.links
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.0; n1.inputs["Detail"].default_value = 6
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1)
    L.new(n1.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"])
    if ripples:
        wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 6
        b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.25
        L.new(wv.outputs["Fac"], b2.inputs["Height"]); L.new(b2.outputs["Normal"], b.inputs["Normal"])
    return m


def grass_mat(): return sand_mat((0.18, 0.32, 0.10), (0.45, 0.62, 0.22), False, "Grass")


def rock(loc, r, m, squash=0.6, det=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=det, radius=r, location=loc); o = bpy.context.active_object
    o.scale = (1.0, 0.9, squash); t = bpy.data.textures.new("rn", "CLOUDS"); t.noise_scale = r * 0.8
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = r * 0.25
    s = o.modifiers.new("s", "SUBSURF"); s.levels = 1; s.render_levels = 1
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o


def tree(loc, h, trunk_m, leaf_m, crown=1.8, flat=0.22):
    """Stylised acacia/umbrella tree (flat=0.22) or round tree (flat=0.8)."""
    x, y = loc[0], loc[1]
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09 * h / 3, depth=h, location=(x, y, h / 2)); bpy.context.active_object.data.materials.append(trunk_m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=crown, location=(x, y, h)); c = bpy.context.active_object; c.scale = (1.0, 0.8, flat)
    bpy.ops.object.shade_smooth(); c.data.materials.append(leaf_m); return c


def hole(loc, r, m):
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r, fill_type="NGON", location=loc)
    bpy.context.active_object.data.materials.append(m); return bpy.context.active_object


# ------------------------------------------------------------------ cameras
def shot(name, t0, t1, lens, keys, target, fstop=3.5, back=1.0):
    """One camera for [t0, t1). keys: [(t, (x, y, z)), ...] positions (smoothstep between);
    target(t) -> Vector the camera looks at and focuses on. back: dolly factor in xy away from the target
    (use 1.7 with 85 mm close-ups). Every shot should move (creep in/out, drift, crane) - no static holds."""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 24; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    co = link(bpy.data.objects.new(name, cd))
    for f in range(int(t0 * FPS), int(math.ceil(t1 * FPS)) + 1):
        t = f / FPS
        i = max([j for j in range(len(keys)) if keys[j][0] <= t] or [0])
        (ta, pa), (tb, pb) = keys[i], keys[min(i + 1, len(keys) - 1)]
        p = Vector(pa).lerp(Vector(pb), smooth((t - ta) / max(1e-3, tb - ta)))
        l = Vector(target(t)); p = Vector((l.x + (p.x - l.x) * back, l.y + (p.y - l.y) * back, p.z))
        co.location = p; co.rotation_euler = (l - p).to_track_quat("-Z", "Y").to_euler(); cd.dof.focus_distance = (l - p).length
        co.keyframe_insert("location", frame=f); co.keyframe_insert("rotation_euler", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)
    m = bpy.context.scene.timeline_markers.new(name, frame=int(round(t0 * FPS))); m.camera = co
    if bpy.context.scene.camera is None or t0 == 0: bpy.context.scene.camera = co
    return co


# ------------------------------------------------------------------ render
def render_setup(A, exposure=-0.35, samples_gpu=96):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        for dt in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                pr.compute_device_type = dt; pr.get_devices()
                if any(d.type == dt for d in pr.devices):
                    for d in pr.devices: d.use = True
                    sc.cycles.device = "GPU"; print("GPU:", dt); break
            except Exception: pass
    except Exception as e: print("no gpu", e)
    sc.cycles.samples = samples_gpu if sc.cycles.device == "GPU" else 24; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = A["res"]
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = exposure
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.render.use_persistent_data = True
    if A["eevee"]:
        for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try: sc.render.engine = eng; break
            except Exception: pass
        ee = sc.eevee
        for k, v in (("taa_render_samples", 64), ("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2),
                     ("shadow_step_count", 8), ("use_gtao", True), ("use_motion_blur", True)):
            if hasattr(ee, k):
                try: setattr(ee, k, v)
                except Exception: pass
        try: ee.ray_tracing_options.resolution_scale = "2"
        except Exception: pass
    print("ENGINE:", sc.render.engine)


def render(A, name="episode"):
    """Stills (PNG) for checks, or every frame (JPEG q95, resumable: existing frames are skipped), then the
    silent mp4 when A['mp4'] is set."""
    sc = bpy.context.scene
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(A["out"], name + ".blend"))
    still = A["stills"] is not None
    sc.render.image_settings.file_format = "PNG" if still else "JPEG"
    if not still: sc.render.image_settings.quality = 95
    frames = A["stills"] if still else range(END)
    for f in frames:
        p = os.path.join(A["out"], f"f{f:04d}.{'png' if still else 'jpg'}")
        if not still and os.path.exists(p) and os.path.getsize(p) > 1000: continue
        sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    if A["mp4"] and not still: encode(A["out"], A["mp4"])
    print("DONE")


def encode(frames_dir, out_mp4):
    """JPEG frames -> H.264 mp4 with Blender's own sequencer (the owner's PC has no ffmpeg)."""
    files = sorted(x for x in os.listdir(frames_dir) if x.startswith("f") and x.endswith(".jpg"))
    s = bpy.data.scenes.new("Encode"); s.render.fps = FPS; s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.resolution_percentage = 100; s.frame_start = 1; s.frame_end = len(files)
    s.view_settings.view_transform = "Standard"
    ed = s.sequence_editor_create()
    coll = ed.strips if hasattr(ed, "strips") else ed.sequences
    st = coll.new_image("frames", os.path.join(frames_dir, files[0]), 1, 1)
    for fn in files[1:]: st.elements.append(fn)
    st.frame_final_duration = len(files)
    r = s.render
    try: r.image_settings.media_type = "VIDEO"   # Blender 5.x
    except Exception: pass
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"
    r.ffmpeg.audio_codec = "NONE"; r.filepath = out_mp4; r.use_sequencer = True
    bpy.ops.render.render(animation=True, scene=s.name)
    print("ENCODED", out_mp4)


def timeline(path):
    """timeline.json (pipeline/timeline.py) -> {"total": s, "scenes": [{"name", "start", "end", "chunks": [abs times]}]}.
    Time every beat and cut to these (a reaction lands 0-3 frames before its word)."""
    import json
    T = json.load(open(path)); out = []
    for s in T["scenes"]:
        out.append({"name": s["name"], "start": s["start"], "end": s["start"] + s["dur"], "chunks": [s["start"] + c for c in s.get("chunks", [])]})
    return {"total": T["total"], "scenes": out}
