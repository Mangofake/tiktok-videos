"""3D style text layer. Reads raw rgb24 1080x1920 frames from stdin (frames FIRST..FIRST+COUNT-1), draws one word at a
time (center, y=1300), pills with check/warning/info icons (top, y=300), big gold numbers (y=560), footer and fades,
and writes bgra frames to stdout.
  overlay.py EP_DIR FIRST COUNT
EP_DIR/overlay.json = {"pills": [[scene, from_chunk, to_chunk|null, "TEXT", "ok"|"warn"|"info"], ...],
                       "big":   [[scene, from_chunk, to_chunk|null, "TEXT"], ...]}
to_chunk null = until the end of the scene; scene "outro" with null = until the end of the video."""
import sys, json, math, re
import numpy as np
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import render_lib as L
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
EP = sys.argv[1]
TL = json.load(open(os.path.join(EP, "timeline.json")))
OV = json.load(open(os.path.join(EP, "overlay.json")))
SC = {s["name"]: s for s in TL["scenes"]}
def ev(scene, i): s = SC[scene]; return s["start"] + (s["chunks"][i] if i < len(s["chunks"]) else s["dur"])
def end(scene): s = SC[scene]; return s["start"] + s["dur"]

# words with times, proportional to length inside each caption chunk
WORDS = []
for a, b, text in TL["caps"]:
    ws = text.split()
    lens = [max(2, len(re.sub(r"[*!]", "", w))) for w in ws]
    tot = sum(lens); t = a
    for w, n in zip(ws, lens):
        d = (b - a) * n / tot
        hl = w.startswith("*") or w.startswith("!")
        WORDS.append((t, t + d, re.sub(r"[*!]", "", w).upper(), hl))
        t += d

OK, WARN, INFO = "ok", "warn", "info"
def span(scene, c0, c1):
    return ev(scene, c0), (ev(scene, c1) if c1 is not None else (TL["total"] if scene == SC_LAST else end(scene)))
SC_LAST = TL["scenes"][-1]["name"]
PILLS = [(*span(sc, c0, c1), text, kind) for sc, c0, c1, text, kind in OV.get("pills", [])]
BIG = [(*span(sc, c0, c1), text) for sc, c0, c1, text in OV.get("big", [])]

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eback(x):
    x = min(1, max(0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def icon(ctx, x, y, kind, a):
    r = 22
    col = {OK: (0.25, 0.75, 0.35), WARN: (0.98, 0.78, 0.15), INFO: (0.3, 0.6, 0.95)}[kind]
    ctx.set_source_rgba(*col, a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.08, 0.08, 0.1, a); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == OK:
        ctx.move_to(x - 10, y + 1); ctx.line_to(x - 3, y + 8); ctx.line_to(x + 11, y - 8); ctx.stroke()
    elif kind == WARN:
        ctx.move_to(x, y - 11); ctx.line_to(x, y + 3); ctx.stroke(); ctx.arc(x, y + 11, 3, 0, 2 * math.pi); ctx.fill()
    else:
        ctx.arc(x, y - 10, 3, 0, 2 * math.pi); ctx.fill(); ctx.move_to(x, y - 2); ctx.line_to(x, y + 11); ctx.stroke()

def pill(ctx, T):
    for a, b, text, kind in PILLS:
        if not (a - 0.01 <= T < b + 0.2): continue
        k = ease((T - a) / 0.25) * (1 - ease((T - b) / 0.2))
        s = 0.7 + 0.3 * eback((T - a) / 0.35)
        L.font(ctx, 40, True); w = L.tw(ctx, text) + 110; h = 76
        ctx.save(); ctx.translate(W / 2, 300); ctx.scale(s, s)
        ctx.set_source_rgba(0, 0, 0, 0.35 * k); L.rrect(ctx, -w / 2 + 4, -h / 2 + 6, w, h, h / 2); ctx.fill()
        ctx.set_source_rgba(0.07, 0.07, 0.09, 0.82 * k); L.rrect(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.fill()
        ctx.set_source_rgba(0.98, 0.8, 0.2, k); ctx.set_line_width(4); L.rrect(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.stroke()
        icon(ctx, -w / 2 + 44, 0, kind, k)
        ctx.set_source_rgba(1, 1, 1, k); ctx.move_to(-w / 2 + 80, 14); ctx.show_text(text)
        ctx.restore()

def big(ctx, T):
    for a, b, text in BIG:
        if not (a <= T < b + 0.25): continue
        k = ease((T - a) / 0.2) * (1 - ease((T - b) / 0.25))
        s = 0.5 + 0.5 * eback((T - a) / 0.4)
        ctx.save(); ctx.translate(W / 2, 560); ctx.scale(s, s)
        L.font(ctx, 190, True); w = L.tw(ctx, text)
        ctx.move_to(-w / 2, 65); ctx.text_path(text)
        ctx.set_source_rgba(0, 0, 0, 0.6 * k); ctx.set_line_width(22); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
        g = cairo.LinearGradient(0, -80, 0, 70); g.add_color_stop_rgba(0, 1, 0.92, 0.45, k); g.add_color_stop_rgba(1, 1, 0.68, 0.12, k)
        ctx.set_source(g); ctx.fill()
        ctx.restore()

def word(ctx, T):
    cur = None
    for wd in WORDS:
        if wd[0] <= T < wd[1] + 0.12: cur = wd
    if not cur: return
    a, b, text, hl = cur
    s = 0.75 + 0.25 * eback((T - a) / 0.18)
    ctx.save(); ctx.translate(W / 2, 1300); ctx.scale(s, s)
    L.font(ctx, 96, True); w = L.tw(ctx, text)
    ctx.move_to(-w / 2, 34); ctx.text_path(text)
    ctx.set_source_rgba(0, 0, 0, 0.9); ctx.set_line_width(16); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgb(*((1, 0.84, 0.2) if hl else (1, 1, 1))); ctx.fill()
    ctx.restore()

def main():
    first, count = int(sys.argv[2]), int(sys.argv[3])
    L.STYLE = "ilustrado"
    n = W * H * 3
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    buf = np.ndarray(shape=(H, W, 4), dtype=np.uint8, buffer=surf.get_data())
    out = sys.stdout.buffer
    for i in range(count):
        raw = sys.stdin.buffer.read(n)
        if len(raw) < n: break
        rgb = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        buf[:, :, 0] = rgb[:, :, 2]; buf[:, :, 1] = rgb[:, :, 1]; buf[:, :, 2] = rgb[:, :, 0]; buf[:, :, 3] = 255
        surf.mark_dirty()
        T = (first + i) / FPS
        ctx = cairo.Context(surf)
        big(ctx, T); pill(ctx, T); word(ctx, T)
        L.footer(ctx)
        fin = ease(T / 0.4); fout = ease((TL["total"] - T) / 0.8)
        k = min(fin, fout)
        if k < 1: ctx.set_source_rgba(0, 0, 0, 1 - k); ctx.paint()
        surf.flush()
        out.write(bytes(buf))
    out.flush()

if __name__ == "__main__":
    main()
