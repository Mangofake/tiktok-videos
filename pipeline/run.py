"""Render an episode.
  python3 pipeline/run.py EPISODE_DIR stills 3.5 14 24      -> EPISODE_DIR/still_<T>.png  (check these before rendering)
  python3 pipeline/run.py EPISODE_DIR render                -> EPISODE_DIR/final.mp4 (needs timeline.json, voice.wav)
Scenes render in 2 parallel processes, then are joined and mixed with music + voice."""
import sys, os, json, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_lib as L

ep = os.path.abspath(sys.argv[1]); mode = sys.argv[2]
TL = json.load(open(os.path.join(ep, "timeline.json")))
EV = {s["name"]: s["chunks"] for s in TL["scenes"]}
CAPS = [(a, b, L.c(*d.split())) for a, b, d in TL["caps"]]
spec = importlib.util.spec_from_file_location("scenes", os.path.join(ep, "scenes.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
built = {n: (bg, fn) for n, bg, fn in mod.build(EV)}
SC = [(s["name"], s["start"], s["dur"], *built[s["name"]]) for s in TL["scenes"]]

S_JSON = json.load(open(os.path.join(ep, "script.json")))
L.STYLE = S_JSON.get("style", "neon")

def draw_frame(ctx, idx, T):
    name, T0, dur, bg, fn = SC[idx]
    t = T - T0
    ctx.save(); fn(ctx, t, T, dict(bg=bg)); ctx.restore()
    if L.STYLE == "vector":
        import v2
        v2.caption2(ctx, T, CAPS, dark=name in getattr(mod, "LIGHT", set()) or getattr(mod, "is_light", lambda n, t: False)(name, t))
        if S_JSON.get("brand", True): L.footer(ctx)
        if idx == len(SC) - 1: L.fade(ctx, t, dur, fin=0.0, fout=0.7)      # hard cuts; only the very end fades
        return
    if L.STYLE in ("ilustrado", "3d"): L.caption_ilustrado(ctx, T, CAPS)
    else: L.caption(ctx, T, CAPS)
    if S_JSON.get("brand", True): L.footer(ctx)
    L.fade(ctx, t, dur, fin=0.22 if idx else 0.0, fout=0.22 if idx < len(SC) - 1 else 0.7)

def render_scene(idx):
    name, T0, dur, bg, fn = SC[idx]
    n = int(round(dur * L.FPS))
    tmp = os.path.join(ep, f"_{idx:02d}.tmp.mp4"); fin = os.path.join(ep, f"_{idx:02d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{L.W}x{L.H}", "-r", str(L.FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(L.FPS), tmp],
                         stdin=subprocess.PIPE)
    surf = L.cairo.ImageSurface(L.cairo.FORMAT_ARGB32, L.W, L.H)
    for i in range(n):
        ctx = L.cairo.Context(surf); draw_frame(ctx, idx, T0 + i / L.FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, fin)
    else: sys.exit(f"scene {name} failed")

if mode == "stills":
    for T in map(float, sys.argv[3:]):
        idx = max(i for i, s in enumerate(SC) if s[1] <= T)
        surf = L.cairo.ImageSurface(L.cairo.FORMAT_ARGB32, L.W, L.H)
        draw_frame(L.cairo.Context(surf), idx, T); surf.write_to_png(os.path.join(ep, f"still_{T}.png"))
elif mode == "_part":
    for i in map(int, sys.argv[3:]): render_scene(i)
elif mode == "render":
    idx = list(range(len(SC)))
    procs = [subprocess.Popen([sys.executable, __file__, ep, "_part", *map(str, idx[k::2])]) for k in (0, 1)]
    if any(p.wait() for p in procs): sys.exit("render failed")
    with open(os.path.join(ep, "_list.txt"), "w") as f:
        for i in idx: f.write(f"file '_{i:02d}.mp4'\n")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(ep, "_list.txt"), "-c", "copy", os.path.join(ep, "_video.mp4")])
    subprocess.check_call([sys.executable, os.path.join(HERE, "audio.py"), ep])
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(ep, "_video.mp4"), "-i", os.path.join(ep, "_mix.wav"),
                           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(ep, "final.mp4")])
    for fn in os.listdir(ep):
        if fn.startswith("_") and os.path.isfile(os.path.join(ep, fn)): os.remove(os.path.join(ep, fn))
    print("wrote", os.path.join(ep, "final.mp4"))
