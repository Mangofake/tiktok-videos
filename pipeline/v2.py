"""Animalario 'ilustrado v2' toolkit: the look studied from the reference short (2026-12-31).
Big glossy 'vinyl toy' subjects, toy people, full-bleed halftone backdrops, a new scene every ~2-3 s with hard cuts,
top captions revealed word by word (next word ghosted), lime digital chips and counters.
Import after render_lib:  from render_lib import *;  from v2 import *"""
import math
import cairocffi as cairo
from render_lib import W, H, lerp, clamp, ease, eout, eback, rgb, mul, rrect, tw, halftone

CAP_FONT = "Montserrat Black"
CHIP_FONT = "Space Mono"
LIME = (226, 255, 58)
INK = (18, 18, 22)
HL = (240, 52, 44)          # caption highlight red

def f_(ctx, face, size, bold=True):
    ctx.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def ap(t, t0, d=0.25): return ease((t - t0) / d)
def pop(t, t0, d=0.35): return 0.55 + 0.45 * eback((t - t0) / d) if t >= t0 else 0.0

# ------------------------------------------------------------------ camera
def cam2(ctx, t, dur, z0=1.0, z1=1.05, cx=W / 2, cy=960, punch=None):
    """Slow creep-in for the whole shot; optional punch = time of a 4-frame 'punch zoom' (+7%) that settles back."""
    z = lerp(z0, z1, ease(t / max(dur, 0.1)))
    if punch is not None and t >= punch:
        k = (t - punch) / 0.35
        if k < 1: z *= 1 + 0.07 * (1 - k) ** 2 if k > 0.12 else 1 + 0.07 * (k / 0.12)
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def shake(ctx, t, t0, amp=14, d=0.25):
    if t0 <= t < t0 + d:
        k = 1 - (t - t0) / d; s = 1 if int((t - t0) * 30) % 2 else -1
        ctx.translate(s * amp * k, -s * amp * 0.5 * k)

# ------------------------------------------------------------------ backdrops (full bleed, always with halftone)
def vgrad(ctx, top, bot, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *rgb(top)[:3]); g.add_color_stop_rgb(1, *rgb(bot)[:3])
    ctx.set_source(g); ctx.paint()

def vignette(ctx, a=0.55, r0=420, r1=1250, cy=960):
    g = cairo.RadialGradient(W / 2, cy, r0, W / 2, cy, r1); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.set_source(g); ctx.paint()

def sunburst(ctx, T, c1=(40, 70, 220), c2=(28, 48, 180), cx=W / 2, cy=980, n=22, spin=0.05):
    ctx.set_source_rgb(*rgb(c2)[:3]); ctx.paint()
    ctx.set_source_rgb(*rgb(c1)[:3]); R = 2600; a0 = T * spin
    for i in range(n):
        a = a0 + i * 2 * math.pi / n; b = a + math.pi / n
        ctx.move_to(cx, cy); ctx.line_to(cx + R * math.cos(a), cy + R * math.sin(a)); ctx.line_to(cx + R * math.cos(b), cy + R * math.sin(b)); ctx.close_path()
    ctx.fill()
    g = cairo.RadialGradient(cx, cy, 80, cx, cy, 700); g.add_color_stop_rgba(0, 1, 1, 1, 0.22); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g); ctx.paint()
    halftone(ctx, a=0.10, cell=14); vignette(ctx, 0.45)

def dark_room(ctx, col=(24, 20, 30), spot=(255, 240, 210), sx=W / 2, sy=1120, a=0.18):
    ctx.set_source_rgb(*rgb(col)[:3]); ctx.paint()
    g = cairo.RadialGradient(sx, sy, 20, sx, sy, 640); g.add_color_stop_rgba(0, *rgb(spot, a)); g.add_color_stop_rgba(1, *rgb(spot, 0))
    ctx.set_source(g); ctx.paint(); halftone(ctx, a=0.12, cell=12); vignette(ctx, 0.6)

def xray_grid(ctx, col=(12, 46, 44), line=(40, 110, 100)):
    ctx.set_source_rgb(*rgb(col)[:3]); ctx.paint()
    ctx.set_source_rgba(*rgb(line, 0.35)); ctx.set_line_width(2)
    for x in range(0, W, 60): ctx.move_to(x, 0); ctx.line_to(x, H)
    for y in range(0, H, 60): ctx.move_to(0, y); ctx.line_to(W, y)
    ctx.stroke(); vignette(ctx, 0.65)

def paper(ctx, col=(238, 232, 220)):
    ctx.set_source_rgb(*rgb(col)[:3]); ctx.paint(); halftone(ctx, a=0.05, cell=12); vignette(ctx, 0.18)

# ------------------------------------------------------------------ 'vinyl toy' gloss pass
_tmp = {}
def toy(ctx, draw, light=0.26, shade=0.30, dots=0.16, rim=True):
    """Draw something through `draw(c)` and give it the glossy toy look: soft top-left highlight, darker bottom,
    halftone dots in the shade and a thin dark rim. Works for any drawer in render_lib."""
    s = _tmp.get("s")
    if s is None: s = _tmp["s"] = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    c.set_matrix(ctx.get_matrix()); draw(c); s.flush()
    ctx.save(); ctx.identity_matrix()
    if rim:   # soft dark outline: offset copies of the alpha
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 4)):
            ctx.set_source_rgba(0.08, 0.04, 0.06, 0.55); ctx.mask_surface(s, dx, dy)
    ctx.set_source_surface(s, 0, 0); ctx.paint()
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    # highlight from the top-left, shade toward the bottom of the subject's box
    x0, y0, x1, y1 = _bbox(s)
    if x1 > x0:
        gl = cairo.LinearGradient(x0, y0, x0 + (x1 - x0) * 0.45, y0 + (y1 - y0) * 0.55)
        gl.add_color_stop_rgba(0, 1, 1, 1, light); gl.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(gl); ctx.mask_surface(s, 0, 0)
        gs = cairo.LinearGradient(0, y0 + (y1 - y0) * 0.45, 0, y1)
        gs.add_color_stop_rgba(0, 0, 0, 0.05, 0); gs.add_color_stop_rgba(1, 0.05, 0, 0.1, shade)
        ctx.set_source(gs); ctx.mask_surface(s, 0, 0)
        if dots > 0:
            ds = _tmp.get("d")
            if ds is None:
                ds = _tmp["d"] = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); dc = cairo.Context(ds)
                dc.set_source_rgba(0, 0, 0, 1)
                for yy in range(0, H, 10):
                    for xx in range((yy // 10) % 2 * 5, W, 10): dc.arc(xx, yy, 2.2, 0, 6.283); dc.fill()
            gm = cairo.LinearGradient(0, y0 + (y1 - y0) * 0.55, 0, y1); gm.add_color_stop_rgba(0, 0, 0, 0, 0); gm.add_color_stop_rgba(1, 0, 0, 0, dots)
            # dots only where the subject is, fading in toward its bottom
            m = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); mc = cairo.Context(m)
            mc.set_source_surface(ds, 0, 0); mc.mask_surface(s, 0, 0)
            ctx.set_source(gm); ctx.mask_surface(m, 0, 0)
    ctx.restore()

def _bbox(s):
    import numpy as np
    a = np.ndarray((H, W * 4), np.uint8, s.get_data())[:, 3::4]
    ys = np.nonzero(a.max(1))[0]; xs = np.nonzero(a.max(0))[0]
    if len(ys) == 0: return 0, 0, 0, 0
    return int(xs[0]), int(ys[0]), int(xs[-1]), int(ys[-1])

# ------------------------------------------------------------------ toy people (Playmobil-like)
SKINS = [(242, 198, 160), (214, 160, 120), (170, 112, 76), (120, 80, 56)]
def toy_person(ctx, x, y, s, T=0.0, shirt=(40, 80, 200), pants=(40, 44, 70), skin=SKINS[0], hair=(70, 44, 30),
               face="smile", arm_up=0.0, hat=None, coat=False, a=1.0, phase=0.0, glasses=False):
    """Standing toy figure, feet at (x, y), ~560*s tall. face: smile|o|worried|shock."""
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y + 3 * s * math.sin(T * 2 + phase)); ctx.scale(s, s)
    if a < 1: ctx.push_group()
    def fill(col, k=1.0): ctx.set_source_rgb(*rgb(mul(col, k))[:3])
    # legs + shoes
    fill(pants); rrect(ctx, -70, -210, 64, 200, 14); ctx.fill(); rrect(ctx, 6, -210, 64, 200, 14); ctx.fill()
    fill((36, 30, 30)); rrect(ctx, -78, -26, 78, 26, 10); ctx.fill(); rrect(ctx, 0, -26, 78, 26, 10); ctx.fill()
    # torso
    g = cairo.LinearGradient(-90, 0, 90, 0); g.add_color_stop_rgb(0, *rgb(mul(shirt, 1.15))[:3]); g.add_color_stop_rgb(1, *rgb(mul(shirt, 0.78))[:3])
    ctx.set_source(g); ctx.move_to(-84, -200); ctx.line_to(84, -200); ctx.line_to(74, -400); ctx.curve_to(40, -420, -40, -420, -74, -400); ctx.close_path(); ctx.fill()
    if coat:
        ctx.set_source_rgb(0.96, 0.96, 0.96); ctx.move_to(-84, -200); ctx.line_to(-20, -200); ctx.line_to(-10, -405); ctx.line_to(-74, -400); ctx.close_path(); ctx.fill()
        ctx.move_to(84, -200); ctx.line_to(20, -200); ctx.line_to(10, -405); ctx.line_to(74, -400); ctx.close_path(); ctx.fill()
    fill(shirt, 0.6); ctx.set_line_width(5); ctx.move_to(-80, -215); ctx.line_to(80, -215); ctx.stroke()
    # arms
    for side in (-1, 1):
        up = arm_up if side == -1 else 0.0
        ang = math.radians(8) + up * math.radians(150) + (0.08 * math.sin(T * 6) if up > 0 else 0)
        ctx.save(); ctx.translate(side * 86, -390); ctx.rotate(-side * ang)
        fill(shirt if not coat else (240, 240, 240), 0.92); rrect(ctx, -22, 0, 44, 170, 20); ctx.fill()
        fill(skin); ctx.arc(0, 184, 24, 0, 6.283); ctx.fill(); ctx.restore()
    # head
    fill(skin); rrect(ctx, -22, -440, 44, 40, 8); ctx.fill()
    gh = cairo.RadialGradient(-30, -560, 10, 0, -520, 120)
    gh.add_color_stop_rgb(0, *rgb(mul(skin, 1.12))[:3]); gh.add_color_stop_rgb(1, *rgb(mul(skin, 0.9))[:3])
    ctx.set_source(gh); ctx.arc(0, -520, 100, 0, 6.283); ctx.fill()
    fill(skin, 0.92); ctx.arc(-98, -515, 16, 0, 6.283); ctx.fill(); ctx.arc(98, -515, 16, 0, 6.283); ctx.fill()
    # hair cap
    fill(hair); ctx.arc(0, -528, 104, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); ctx.fill()
    ctx.move_to(-104, -528); ctx.curve_to(-106, -470, -92, -455, -86, -452); ctx.line_to(-80, -528); ctx.fill()
    ctx.move_to(104, -528); ctx.curve_to(106, -470, 92, -455, 86, -452); ctx.line_to(80, -528); ctx.fill()
    # face
    for ex in (-36, 36):
        ctx.set_source_rgb(0.08, 0.06, 0.06)
        if face == "shock": ctx.arc(ex, -512, 15, 0, 6.283); ctx.fill(); ctx.set_source_rgb(1, 1, 1); ctx.arc(ex + 4, -517, 5, 0, 6.283); ctx.fill()
        else: ctx.arc(ex, -512, 11, 0, 6.283); ctx.fill(); ctx.set_source_rgb(1, 1, 1); ctx.arc(ex + 3, -516, 4, 0, 6.283); ctx.fill()
        if face == "worried":
            ctx.set_source_rgb(0.2, 0.12, 0.08); ctx.set_line_width(6); ctx.move_to(ex - 16, -540 - (6 if ex < 0 else -6) * -1); ctx.line_to(ex + 16, -540 + (6 if ex < 0 else -6) * -1); ctx.stroke()
    if glasses:
        ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.set_line_width(6)
        for ex in (-36, 36): ctx.arc(ex, -512, 24, 0, 6.283); ctx.stroke()
        ctx.move_to(-12, -512); ctx.line_to(12, -512); ctx.stroke()
    ctx.set_source_rgb(0.45, 0.18, 0.14)
    if face in ("o", "shock"): ctx.arc(0, -468, 12 if face == "o" else 17, 0, 6.283); ctx.fill()
    elif face == "worried": ctx.set_line_width(6); ctx.arc(0, -455, 22, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
    else: ctx.set_line_width(6); ctx.arc(0, -485, 26, math.pi * 0.2, math.pi * 0.8); ctx.stroke()
    ctx.set_source_rgba(1, 0.45, 0.45, 0.35); ctx.arc(-62, -482, 14, 0, 6.283); ctx.fill(); ctx.arc(62, -482, 14, 0, 6.283); ctx.fill()
    if hat == "ranger":
        fill((150, 110, 66)); ctx.save(); ctx.scale(1, 0.28); ctx.arc(0, -600 / 0.28, 160, 0, 6.283); ctx.restore(); ctx.fill()
        rrect(ctx, -86, -680, 172, 90, 30); ctx.fill(); fill((90, 60, 36)); ctx.rectangle(-86, -612, 172, 18); ctx.fill()
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def crowd(ctx, t, t0, cols, rows, x0, y0, dx, dy, s, T, cross=0, cross_t=None, grey_t=None, seed=3):
    """Grid of toy people that pop in row by row; optional red X over the first `cross` figures."""
    import random
    r = random.Random(seed)
    shirts = [(220, 60, 60), (40, 110, 220), (240, 170, 40), (60, 170, 90), (150, 70, 190), (240, 120, 160), (40, 40, 60)]
    for j in range(rows):
        for i in range(cols):
            k = j * cols + i; tk = t0 + 0.02 * k
            if t < tk: continue
            sk = SKINS[r.randrange(4)]; sh = shirts[r.randrange(len(shirts))]; hr = r.choice([(40, 26, 20), (110, 70, 30), (200, 160, 80), (20, 20, 20)])
            grey = grey_t is not None and t > grey_t and k < cross
            toy_person(ctx, x0 + i * dx, y0 + j * dy, s * pop(t, tk, 0.3), T, shirt=(150, 150, 160) if grey else sh,
                       pants=(120, 120, 130) if grey else (50, 50, 80), skin=(170, 170, 175) if grey else sk, hair=(130, 130, 135) if grey else hr, phase=k)
            if cross_t is not None and t > cross_t + 0.03 * k and k < cross:
                q = ap(t, cross_t + 0.03 * k, 0.12); ctx.set_source_rgba(0.9, 0.12, 0.1, q); ctx.set_line_width(14 * s / 0.2)
                cx, cy, rr = x0 + i * dx, y0 + j * dy - 300 * s, 120 * s
                ctx.move_to(cx - rr, cy - rr); ctx.line_to(cx + rr, cy + rr); ctx.move_to(cx + rr, cy - rr); ctx.line_to(cx - rr, cy + rr); ctx.stroke()

# ------------------------------------------------------------------ text
def chip2(ctx, t, t0, text, y=1560, x=W / 2, size=54, fg=LIME, bg=INK, t1=None):
    """Lime digital label in a dark box (the reference's signature label). Pops in with a 2-frame flicker."""
    if t < t0 or (t1 is not None and t >= t1): return
    a = 1.0
    if t - t0 < 0.12: a = 0.35 if int((t - t0) * 30) % 2 else 1.0
    s = pop(t, t0, 0.3)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    f_(ctx, CHIP_FONT, size); w = tw(ctx, text) + size * 0.9; h = size * 1.32
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); rrect(ctx, -w / 2 + 6, -h / 2 + 8, w, h, 10); ctx.fill()
    ctx.set_source_rgba(*rgb(bg, 0.92 * a)); rrect(ctx, -w / 2, -h / 2, w, h, 10); ctx.fill()
    ctx.set_source_rgba(*rgb(fg, a)); ctx.set_line_width(4); rrect(ctx, -w / 2, -h / 2, w, h, 10); ctx.stroke()
    ctx.move_to(-tw(ctx, text) / 2, size * 0.36); ctx.show_text(text)
    ctx.restore()

def counter2(ctx, t, t0, a, b, y, dur=1.0, suffix="", prefix="", size=110, x=W / 2, sep="."):
    if t < t0: return
    v = lerp(a, b, eout((t - t0) / dur))
    chip2(ctx, t, t0, prefix + f"{int(round(v)):,}".replace(",", sep) + suffix, y=y, x=x, size=size)

def caption2(ctx, t, chunks, hl=HL, y=300, size=60, maxw=860, dark=False):
    """Top caption like the reference: UPPERCASE heavy type; each word appears on its beat, the next word is
    already shown ghosted (30% white) just before. '*word' / '!word' are drawn in red."""
    for (t0, t1, words) in chunks:
        if not (t0 - 0.01 <= t < t1): continue
        f_(ctx, CAP_FONT, size)
        texts = [w[0].upper() for w in words]; sizes = [tw(ctx, s_) for s_ in texts]; space = tw(ctx, " ")
        lines, cur, cw = [], [], 0
        for i, s_ in enumerate(sizes):
            if cur and cw + space + s_ > maxw: lines.append(cur); cur, cw = [], 0
            cur.append(i); cw += (space if cw else 0) + s_
        lines.append(cur)
        n = len(texts); step = (t1 - t0) * 0.85 / max(n, 1)
        for li, line in enumerate(lines):
            total = sum(sizes[i] for i in line) + space * (len(line) - 1); xx = (W - total) / 2; yy = y + li * size * 1.12
            for i in line:
                ta = t0 + i * step
                if t >= ta - step * 0.9:
                    on = t >= ta
                    fg = (28, 26, 34) if dark else (255, 255, 255)          # light backdrops get dark text (as in the reference)
                    col = hl if words[i][1] else fg
                    al = 1.0 if on else 0.32
                    if not dark: ctx.set_source_rgba(0, 0, 0, 0.5 * al); ctx.move_to(xx + 3, yy + 5); ctx.show_text(texts[i])
                    ctx.set_source_rgba(*rgb(col if on else fg, al)); ctx.move_to(xx, yy); ctx.show_text(texts[i])
                xx += sizes[i] + space

# ------------------------------------------------------------------ small devices
def magnifier(ctx, x, y, r, a=1.0, ang=0.8):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y)
    ctx.set_source_rgba(1, 1, 1, 0.12 * a); ctx.arc(0, 0, r, 0, 6.283); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.12, a); ctx.set_line_width(r * 0.16); ctx.arc(0, 0, r, 0, 6.283); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.set_line_width(r * 0.06); ctx.arc(0, 0, r * 0.78, math.pi * 1.1, math.pi * 1.45); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(0.3, 0.2, 0.15, a); ctx.set_line_width(r * 0.28)
    ctx.move_to(r * 1.08 * math.cos(ang), r * 1.08 * math.sin(ang)); ctx.line_to(r * 1.9 * math.cos(ang), r * 1.9 * math.sin(ang)); ctx.stroke()
    ctx.restore()

def glow_eyes(ctx, x, y, s, T, col=(255, 200, 60), a=1.0, phase=0.0):
    blink = 1.0 if (T + phase) % 3.1 > 0.12 else 0.15
    for dx in (-26, 26):
        g = cairo.RadialGradient(x + dx * s, y, 1, x + dx * s, y, 40 * s); g.add_color_stop_rgba(0, *rgb(col, 0.5 * a)); g.add_color_stop_rgba(1, *rgb(col, 0))
        ctx.set_source(g); ctx.arc(x + dx * s, y, 40 * s, 0, 6.283); ctx.fill()
        ctx.save(); ctx.translate(x + dx * s, y); ctx.scale(1, blink); ctx.set_source_rgba(*rgb(col, a)); ctx.arc(0, 0, 13 * s, 0, 6.283); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, a); ctx.scale(0.35, 1); ctx.arc(0, 0, 11 * s, 0, 6.283); ctx.fill(); ctx.restore()

def big_q(ctx, x, y, size, T, a=1.0, col=LIME):
    f_(ctx, CAP_FONT, size); ctx.set_source_rgba(0, 0, 0, 0.4 * a)
    yy = y + 8 * math.sin(T * 4); ctx.move_to(x - tw(ctx, "?") / 2 + 6, yy + 8); ctx.show_text("?")
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(x - tw(ctx, "?") / 2, yy); ctx.show_text("?")

def red_x(ctx, x, y, r, k, w=22):
    if k <= 0: return
    ctx.set_source_rgba(0.92, 0.12, 0.1, 1); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r, y - r); ctx.line_to(x - r + 2 * r * min(1, k * 2), y - r + 2 * r * min(1, k * 2))
    if k > 0.5: ctx.move_to(x + r, y - r); ctx.line_to(x + r - 2 * r * (k - 0.5) * 2, y - r + 2 * r * (k - 0.5) * 2)
    ctx.stroke()

# ================================================================== v2.1: measured from the reference frame by frame
# VECTOR VOLUME SHADING (the reference's signature): no outline. Flat base colour; a darker crescent on the side away
# from the light; halftone dots (darker tone) that grow toward the shadow; pale, semi-transparent elongated highlight
# ellipses on top; thin darker lines for details (jaw line, scales).
def vshade(ctx, path, base, dark, dots=None, hi=None, light=(-0.55, -0.83), off=14, cell=11, dot_from=0.38, dot_max=0.46,
           highlights=(), hi_a=0.55):
    """path(c) builds the shape's path (any number of sub-paths, same winding -> union).
    highlights: list of (x, y, rx, ry, rot) ellipses in the same coordinates as the path."""
    dots = dots or mul(dark, 0.92); hi = hi or mul(base, 1.35)
    ctx.save(); ctx.new_path(); path(ctx); x0, y0, x1, y1 = ctx.fill_extents(); ctx.clip()
    ctx.set_source_rgb(*rgb(dark)[:3]); ctx.paint()
    ctx.save(); ctx.translate(light[0] * off, light[1] * off); ctx.new_path(); path(ctx); ctx.set_source_rgb(*rgb(base)[:3]); ctx.fill(); ctx.restore()
    # halftone toward the shadow side
    lx, ly = light; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; half = max(abs((x1 - x0) * lx), abs((y1 - y0) * ly)) / 2 + 1e-3
    ctx.set_source_rgb(*rgb(dots)[:3])
    yy = y0; row = 0
    while yy <= y1:
        xx = x0 + (cell / 2 if row % 2 else 0)
        while xx <= x1:
            k = (-(xx - cx) * lx - (yy - cy) * ly) / half * 0.5 + 0.5        # 0 = lit side, 1 = shadow side
            if k > dot_from:
                r = cell * dot_max * min(1, (k - dot_from) / (1 - dot_from))
                if r > 0.6: ctx.move_to(xx + r, yy); ctx.arc(xx, yy, r, 0, 6.283)
            xx += cell
        yy += cell * 0.87; row += 1
    ctx.fill()
    for (hx, hy, rx, ry, rot) in highlights:
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(rot); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 6.283); ctx.restore()
        ctx.set_source_rgba(*rgb(hi, hi_a)); ctx.fill()
    ctx.restore()

def detail_line(ctx, pts, col, w=4, a=1.0):
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*pts[0])
    if len(pts) == 4: ctx.curve_to(*pts[1], *pts[2], *pts[3])
    else: [ctx.line_to(*p) for p in pts[1:]]
    ctx.stroke()

def ell(c, x, y, rx, ry, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 6.283); c.restore()

def tube(c, pts, w):
    """Round-capped tube along a polyline as a closed path (so vshade can shade it). Always wound like ell()/arc
    (positive shoelace area) so tubes and ellipses overlapping in one vshade path merge instead of punching holes."""
    import numpy as np
    P = np.array(pts, float); n = len(P); L = []; R = []
    for i in range(n):
        a = P[max(i - 1, 0)]; b = P[min(i + 1, n - 1)]; d = b - a; d /= (np.hypot(*d) + 1e-9); nx, ny = -d[1], d[0]
        ww = w[i] if hasattr(w, "__len__") else w
        L.append(P[i] + np.array([nx, ny]) * ww / 2); R.append(P[i] - np.array([nx, ny]) * ww / 2)
    poly = list(L)
    w1 = w[-1] if hasattr(w, "__len__") else w; d = P[-1] - P[-2]; ang = math.atan2(d[1], d[0])
    poly += [(P[-1][0] + w1 / 2 * math.cos(ang - math.pi / 2 + math.pi * k / 10), P[-1][1] + w1 / 2 * math.sin(ang - math.pi / 2 + math.pi * k / 10)) for k in range(11)]
    poly += R[::-1]
    w0 = w[0] if hasattr(w, "__len__") else w; d = P[1] - P[0]; ang = math.atan2(d[1], d[0])
    poly += [(P[0][0] + w0 / 2 * math.cos(ang + math.pi / 2 + math.pi * k / 10), P[0][1] + w0 / 2 * math.sin(ang + math.pi / 2 + math.pi * k / 10)) for k in range(11)]
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    if area < 0: poly = poly[::-1]
    c.new_sub_path(); c.move_to(*poly[0])
    for q in poly[1:]: c.line_to(*q)
    c.close_path()

# ------------------------------------------------------------------ camera moves measured in the reference
def cam_moves(ctx, t, keys, cx=W / 2, cy=960):
    """keys: list of (t0, dur, zoom, fx, fy): at t0 the camera eases (smootherstep) over `dur` to `zoom` centred on
    (fx, fy). Reference values: creep 1-2.5 %/s inside every shot; 'push' = x1.6-2.2 in 0.25-0.3 s (8 frames) onto
    the subject's face on a key word; 'dive' = x1.8 over ~3 s (globe/map); end 'pull-back' = x0.63 over ~6 s."""
    z, fx, fy = 1.0, cx, cy
    for (t0, dur, z1, x1, y1) in keys:
        if t < t0: break
        k = clamp((t - t0) / max(dur, 1e-3)); k = k * k * k * (k * (6 * k - 15) + 10)
        z, fx, fy = lerp(z, z1, k), lerp(fx, x1, k), lerp(fy, y1, k)
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-fx, -fy)

# ------------------------------------------------------------------ axolotl drawn with vshade
AXO = dict(base=(246, 162, 186), dark=(222, 110, 146), dots=(206, 92, 130), hi=(255, 226, 236), gill=(230, 70, 110),
           gill_d=(190, 40, 84), eye=(30, 18, 24), mouth=(150, 50, 80))
def axolotl2(ctx, x, y, s, T, flip=False, pal=AXO, swim=0.0, leg_k=(1, 1, 1, 1), blink=True, smile=1.0, xray=0.0,
             glow_heart=0.0, glow_spine=0.0, glow_brain=0.0, a=1.0):
    """Side view facing right; (x, y) = belly centre, ~640*s long. leg_k: scale of legs (front-near, front-far,
    back-near, back-far) for the 'lose a leg / it grows back' beat. xray: 0..1 turns the body see-through blue."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    if a < 1: ctx.push_group()
    wave = lambda u: 18 * swim * math.sin(T * 6 - u * 0.012)
    base, dark, dots = pal["base"], pal["dark"], pal["dots"]
    if xray > 0:
        base = tuple(int(lerp(c, d, xray)) for c, d in zip(base, (60, 150, 210)))
        dark = tuple(int(lerp(c, d, xray)) for c, d in zip(dark, (30, 100, 170)))
        dots = tuple(int(lerp(c, d, xray)) for c, d in zip(dots, (24, 84, 150)))
    # far legs + far gills (darker, behind)
    def leg(c, hx, hy, k, far, front):
        if k <= 0.02: return
        ang = (0.35 if front else -0.25) + 0.25 * math.sin(T * 4 + hx) * (1 if swim else 0.2)
        L = 95 * k
        kx, ky = hx + L * 0.55 * math.sin(ang), hy + L * 0.55
        fx, fy = hx + L * math.sin(ang) + 14 * k, hy + L
        tube(c, [(hx, hy), (kx, ky), (fx, fy)], [40 * k, 32 * k, 26 * k])
        for i in range(4):
            aa = -0.9 + i * 0.5
            c.new_sub_path(); c.arc(fx + 24 * k * math.cos(aa), fy + 6 * k + 16 * k * math.sin(aa) * 0.4, 10 * k, 0, 6.283)
    def gills(c, side):
        for i in range(3):
            bx, by = 108 - i * 6, -62 + i * 30
            ang = -2.05 - i * 0.5 + 0.12 * math.sin(T * 3 + i)
            L = 118 - i * 10
            pts = [(bx + L * j / 6 * math.cos(ang) , by + L * j / 6 * math.sin(ang) - 10 * math.sin(j / 6 * math.pi)) for j in range(7)]
            tube(c, pts, [24, 22, 20, 18, 16, 14, 12])
            for j in range(1, 7):
                px, py = pts[j]
                for sd in (-1, 1):
                    c.new_sub_path(); ell(c, px + sd * 17 * math.sin(ang), py - sd * 17 * math.cos(ang), 17, 8, ang + sd * 1.1)
    gd = mul(pal["gill_d"], 0.85)
    vshade(ctx, lambda c: gills(c, -1), mul(pal["gill"], 0.8), gd, light=(-0.5, -0.86), off=6, cell=8)
    vshade(ctx, lambda c: (leg(c, 150, 40, leg_k[1], True, True), leg(c, -120, 40, leg_k[3], True, False)), mul(base, 0.82), mul(dark, 0.8), off=8, cell=9)
    # body (tail + trunk + head as one union)
    def body(c):
        c.new_sub_path(); c.move_to(-60, 55)
        c.curve_to(-150, 60 + wave(-150), -250, 30 + wave(-250), -350, -8 + wave(-350))
        c.curve_to(-260, -40 + wave(-260), -160, -60 + wave(-160), -60, -55); c.close_path()
        ell(c, -10, 5, 200, 72)
        ell(c, 175, -8, 132, 100)
    hls = [(120, -80, 70, 14, -0.15), (-40, -48, 90, 10, -0.05), (-230, -18 + wave(-230), 50, 6, -0.1)]
    vshade(ctx, body, base, dark, dots, pal["hi"], highlights=hls, light=(-0.25, -0.97), off=16, cell=9, dot_from=0.52, dot_max=0.46)
    # dorsal fin (translucent) along the back
    ctx.set_source_rgba(*rgb(mul(base, 1.08), 0.55)); ctx.move_to(60, -80); ctx.curve_to(-60, -110, -200, -80 + wave(-200), -350, -8 + wave(-350))
    ctx.curve_to(-200, -60 + wave(-200), -80, -70, 60, -80); ctx.fill()
    vshade(ctx, lambda c: (leg(c, 135, 48, leg_k[0], False, True), leg(c, -100, 50, leg_k[2], False, False)), base, dark, dots, off=10, cell=10)
    vshade(ctx, lambda c: gills(c, 1), pal["gill"], pal["gill_d"], light=(-0.5, -0.86), off=6, cell=8)
    # face
    bl = 0.1 if (blink and (T % 3.3) < 0.12) else 1.0
    ctx.save(); ctx.translate(228, -38); ctx.scale(1, bl)
    ctx.set_source_rgb(*rgb(pal["eye"])[:3]); ctx.arc(0, 0, 13, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.arc(4, -5, 4.5, 0, 6.283); ctx.fill(); ctx.restore()
    detail_line(ctx, [(200, 30), (240, 30 + 22 * smile), (282, 22 + 10 * smile), (300, 0)], pal["mouth"], w=6)
    detail_line(ctx, [(60, -30), (70, 0), (70, 30), (55, 60)], mul(dark, 0.9), w=4, a=0.6)      # head/neck crease
    # x-ray organs
    if xray > 0:
        def glow_dot(px, py, r, col, k):
            if k <= 0: return
            g = cairo.RadialGradient(px, py, 0, px, py, r * 2.4); g.add_color_stop_rgba(0, *rgb(col, 0.8 * k)); g.add_color_stop_rgba(1, *rgb(col, 0))
            ctx.set_source(g); ctx.arc(px, py, r * 2.4, 0, 6.283); ctx.fill()
        # spine
        ctx.set_source_rgba(1, 1, 1, 0.85 * xray)
        for i in range(16):
            vx = 110 - i * 26; vy = -25 + 0.0004 * (vx + 60) ** 2 * 0 + (wave(vx) if vx < -60 else 0) * 0.6
            rrect(ctx, vx - 9, vy - 8, 18, 16, 4); ctx.fill()
        if glow_spine > 0:
            ctx.set_source_rgba(1.0, 0.85, 0.2, glow_spine); ctx.set_line_width(10)
            ctx.move_to(110, -25); ctx.line_to(-290, -25 + wave(-290) * 0.6); ctx.stroke()
        # heart
        beat = 1 + 0.12 * max(0, math.sin(T * 8)) * (1 if glow_heart > 0 else 0)
        ctx.save(); ctx.translate(95, 30); ctx.scale(beat, beat)
        ctx.set_source_rgba(0.9, 0.2, 0.3, 0.9 * xray); ctx.move_to(0, 18); ctx.curve_to(-30, -4, -20, -28, 0, -14); ctx.curve_to(20, -28, 30, -4, 0, 18); ctx.fill()
        ctx.restore(); glow_dot(95, 28, 22, (255, 80, 90), glow_heart)
        # brain
        ctx.set_source_rgba(1, 0.75, 0.82, 0.9 * xray); ell(ctx, 190, -50, 34, 22); ctx.fill()
        glow_dot(190, -50, 30, (255, 200, 90), glow_brain)
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

# ------------------------------------------------------------------ globe like the reference (ocean halftone, beige land, clouds, rim glow)
def globe2(ctx, x, y, R, T, lon0=0.0, lat0=20.0, a=1.0, land=(236, 214, 160), land_d=(206, 180, 120), pin=None, pin_t=0.0, label=None):
    from render_lib import WORLD, glow
    glow(ctx, x, y, R * 1.25, (90, 150, 255), 0.45 * a)
    g = cairo.RadialGradient(x - R * 0.35, y - R * 0.35, R * 0.1, x, y, R)
    g.add_color_stop_rgb(0, 0.22, 0.42, 0.95); g.add_color_stop_rgb(1, 0.06, 0.14, 0.55)
    ctx.set_source(g); ctx.arc(x, y, R, 0, 6.283); ctx.fill()
    ctx.save(); ctx.arc(x, y, R, 0, 6.283); ctx.clip()
    halftone(ctx, a=0.10, cell=10)
    la0 = math.radians(lat0)
    def proj(lo, la):
        l = math.radians(lo - lon0); p = math.radians(la)
        xx = math.cos(p) * math.sin(l); yy = math.sin(p) * math.cos(la0) - math.cos(p) * math.cos(l) * math.sin(la0)
        zz = math.sin(p) * math.sin(la0) + math.cos(p) * math.cos(l) * math.cos(la0)
        return x + R * xx, y - R * yy, zz
    for poly in WORLD:
        pts = [proj(lo, la) for lo, la in poly]
        if max(p[2] for p in pts) <= 0: continue
        for col, dy in ((land_d, 5), (land, 0)):
            ctx.set_source_rgb(*rgb(col)[:3]); first = True
            for px, py, pz in pts:
                if pz < 0:   # push hidden points to the rim
                    d = math.hypot(px - x, py - y) + 1e-6; px, py = x + (px - x) / d * R, y + (py - y) / d * R
                (ctx.move_to if first else ctx.line_to)(px, py + dy); first = False
            ctx.close_path(); ctx.fill()
    # clouds
    for i in range(9):
        cxx = x + R * 0.9 * math.cos(i * 2.1 + T * 0.05); cyy = y + R * 0.85 * math.sin(i * 1.3)
        ctx.set_source_rgba(1, 1, 1, 0.55)
        for j in range(4): ctx.arc(cxx + j * 18, cyy + (j % 2) * 6, 16 + 4 * (j % 3), 0, 6.283); ctx.fill()
    sh = cairo.RadialGradient(x - R * 0.3, y - R * 0.3, R * 0.5, x, y, R * 1.02); sh.add_color_stop_rgba(0, 0, 0, 0, 0); sh.add_color_stop_rgba(1, 0, 0, 0.1, 0.55)
    ctx.set_source(sh); ctx.paint(); ctx.restore()
    ctx.set_source_rgba(0.6, 0.8, 1, 0.6 * a); ctx.set_line_width(4); ctx.arc(x, y, R, 0, 6.283); ctx.stroke()
    if pin:
        px, py, pz = proj(*pin)
        if pz > 0:
            for k in range(3):
                ph = ((T - pin_t) * 0.9 + k / 3) % 1
                ctx.set_source_rgba(1, 0.25, 0.2, 0.6 * (1 - ph)); ctx.set_line_width(5); ctx.arc(px, py, 8 + 46 * ph, 0, 6.283); ctx.stroke()
            ctx.set_source_rgb(1, 0.3, 0.2); ctx.arc(px, py, 12, 0, 6.283); ctx.fill()
            ctx.set_source_rgb(1, 0.85, 0.8); ctx.arc(px - 3, py - 3, 4, 0, 6.283); ctx.fill()
            return px, py
    return None

# ------------------------------------------------------------------ donkey drawn with vshade (ep31)
GND = 190   # donkey drawing y of the hooves (everything is shifted up by this)
DONKEY = dict(base=(150, 146, 156), dark=(102, 98, 112), dots=(86, 82, 98), hi=(214, 212, 222), pale=(236, 232, 226),
              pale_d=(196, 190, 186), mane=(58, 52, 60), hoof=(48, 42, 44), ear_in=(226, 196, 196), eye=(26, 20, 22), nose=(70, 60, 64))
def donkey(ctx, x, y, s, T, flip=False, pal=DONKEY, walk=0.0, head=0.0, ear_l=0.0, ear_r=0.0, bray=0.0, rear=0.0,
           blink=True, wet=0.0, pack=0.0, xray=0.0, tail=1.0, a=1.0, breathe=1.0, look=0.0):
    """Side view facing right, (x, y) = point on the ground under the belly; ~700*s long, ~660*s tall (ears up).
    head: 0 level .. 1 lowered to drink. ear_l / ear_r: -1 back .. 1 forward swivel (far / near ear).
    bray: 0..1 mouth open + head up. rear: 0..1 stands on the hind legs, front hooves striking. wet: 0..1 soaked coat.
    pack: 0..1 saddle bags. xray: 0..1 bones see-through."""
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    if a < 1: ctx.push_group()
    base, dark, dots = pal["base"], pal["dark"], pal["dots"]
    if wet > 0:
        base = tuple(int(lerp(c, d, wet)) for c, d in zip(base, (104, 104, 118)))
        dark = tuple(int(lerp(c, d, wet)) for c, d in zip(dark, (66, 66, 82)))
        dots = tuple(int(lerp(c, d, wet)) for c, d in zip(dots, (56, 56, 74)))
    if xray > 0:
        base = tuple(int(lerp(c, d, xray)) for c, d in zip(base, (60, 150, 210)))
        dark = tuple(int(lerp(c, d, xray)) for c, d in zip(dark, (30, 100, 170)))
        dots = tuple(int(lerp(c, d, xray)) for c, d in zip(dots, (24, 84, 150)))
    # rearing: rotate everything around the hind hooves
    ctx.translate(0, -GND)
    ra = -0.62 * ease(rear)
    ctx.translate(-160, GND); ctx.rotate(ra); ctx.translate(160, -GND)
    br = 1 + 0.012 * breathe * math.sin(T * 2.2)
    def leg(c, hx, hy, ph, front, lift=0.0):
        sw = walk * 0.38 * math.sin(T * 7 + ph)
        if front and rear > 0:
            sw = sw * (1 - rear) + rear * (0.9 + 0.5 * math.sin(T * 9 + ph))
            lift = rear
        L1, L2 = 125, 125
        kx, ky = hx + L1 * math.sin(sw), hy + L1 * math.cos(sw)
        b2 = sw - (1.3 * lift if front else 0) - (max(0, -math.sin(T * 7 + ph)) * 0.5 * walk if not front else max(0, math.sin(T * 7 + ph)) * 0.6 * walk)
        fx, fy = kx + L2 * math.sin(b2), ky + L2 * math.cos(b2)
        tube(c, [(hx, hy), (kx, ky), (fx, fy)], [62, 40, 34])
        return fx, fy, b2
    hooves = []
    def legs(c, far):
        hooves.clear()
        if far:
            hooves.append(leg(c, 130, GND - 255, 1.6, True)); hooves.append(leg(c, -175, GND - 255, 4.7, False))
        else:
            hooves.append(leg(c, 165, GND - 245, 0.0, True)); hooves.append(leg(c, -140, GND - 245, 3.1, False))
    def hoof_draw(col):
        for (fx, fy, b2) in hooves:
            ctx.save(); ctx.translate(fx, fy); ctx.rotate(-b2); ctx.set_source_rgb(*rgb(col)[:3]); rrect(ctx, -22, -6, 44, 30, 8); ctx.fill(); ctx.restore()
    # far legs
    vshade(ctx, lambda c: legs(c, True), mul(base, 0.8), mul(dark, 0.78), off=8, cell=9); hoof_draw(mul(pal["hoof"], 0.8))
    # far ear (behind the head) drawn with the head group below
    # tail
    tw_ = 0.25 * math.sin(T * 2.5) * tail
    tp = [(-300, -160), (-325 + 10 * tw_, -100), (-335 + 30 * tw_, -30), (-330 + 50 * tw_, 20)]
    vshade(ctx, lambda c: tube(c, tp, [22, 18, 14, 12]), base, dark, off=6, cell=8)
    ctx.set_source_rgb(*rgb(pal["mane"])[:3]); ell(ctx, tp[-1][0] + 4, tp[-1][1] + 34, 22, 48, 0.2 * tw_); ctx.fill()
    # body
    def body(c):
        ell(c, -10, -150, 240 * br, 118 * br)
        ell(c, -200, -160, 110, 110)
        ell(c, 150, -150, 118, 116)
    hls = [(-60, -245, 150, 14, -0.02), (140, -238, 60, 10, 0.1)]
    if pack > 0:
        pass
    vshade(ctx, body, base, dark, dots, pal["hi"], highlights=hls, light=(-0.3, -0.95), off=16, cell=10, dot_from=0.5, dot_max=0.46)
    # pale belly
    ctx.save(); ell(ctx, -10, -150, 240 * br, 118 * br); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["pale"], 0.9 * (1 - wet * 0.5) * (1 - xray))); ell(ctx, 0, -40, 200, 50); ctx.fill(); ctx.restore()
    # dorsal stripe + shoulder cross
    detail_line(ctx, [(-290, -225), (-150, -268), (20, -272), (170, -255)], mul(dark, 0.7), w=10, a=0.8 * (1 - xray))
    detail_line(ctx, [(110, -262), (115, -200), (112, -160)], mul(dark, 0.7), w=9, a=0.7 * (1 - xray))
    # near legs
    vshade(ctx, lambda c: legs(c, False), base, dark, dots, off=10, cell=10)
    ctx.save()
    for (fx, fy, b2) in hooves:   # pale socks
        pass
    ctx.restore()
    hoof_draw(pal["hoof"])
    # saddle bags
    if pack > 0:
        k = pop(pack, 0.0, 0.35) if pack < 1 else 1.0
        ctx.save(); ctx.translate(-20, -250); ctx.scale(k, k)
        ctx.set_source_rgb(0.55, 0.36, 0.2); rrect(ctx, -150, -20, 300, 40, 14); ctx.fill()
        for bx in (-120, 40):
            vshade(ctx, lambda c, bx=bx: (c.new_sub_path(), rrect(c, bx, 0, 100, 150, 22)), (190, 130, 70), (140, 90, 46), off=8, cell=9)
            ctx.set_source_rgb(0.42, 0.26, 0.14); ctx.set_line_width(6); ctx.move_to(bx + 10, 45); ctx.line_to(bx + 90, 45); ctx.stroke()
        ctx.restore()
    # neck + head group (rotates around the neck base)
    hang = 1.05 * ease(head) - 0.35 * ease(bray) + 0.05 * math.sin(T * 1.3) * breathe
    ctx.save(); ctx.translate(170, -220); ctx.rotate(hang); ctx.translate(-170, 220)
    def ear(c, side):
        e = ear_r if side else ear_l
        base_x, base_y = (255, -395) if side else (230, -400)
        ang = -0.35 + 0.55 * e + 0.06 * math.sin(T * 1.7 + side * 2) + (0.5 if bray > 0.3 else 0) * bray
        L = 170
        pts = [(base_x + L * j / 4 * math.sin(ang), base_y - L * j / 4 * math.cos(ang)) for j in range(5)]
        tube(c, pts, [44, 56, 52, 34, 8])
        return pts, ang
    def ear_inner(pts, ang, col, al):
        ctx.save(); ctx.translate(pts[2][0] + 6 * math.cos(ang), pts[2][1] + 6 * math.sin(ang)); ctx.rotate(ang)
        ctx.set_source_rgba(*rgb(col, al)); ell(ctx, 0, 0, 14, 62); ctx.fill(); ctx.restore()
    # far ear
    pe = []
    vshade(ctx, lambda c: pe.append(ear(c, 0)), mul(base, 0.82), mul(dark, 0.8), off=7, cell=8)
    ear_inner(*pe[0], mul(pal["ear_in"], 0.8), 0.6 * (1 - xray))
    ctx.set_source_rgba(*rgb(pal["mane"], 1)); ell(ctx, pe[0][0][4][0], pe[0][0][4][1] + 14, 14, 24, pe[0][1]); ctx.fill()
    def neckhead(c):
        tube(c, [(120, -230), (190, -300), (235, -360)], [190, 150, 118])
        ell(c, 295, -345, 128, 70, 0.62)
    hls2 = [(255, -398, 50, 10, 0.6), (160, -300, 40, 8, -0.8)]
    vshade(ctx, neckhead, base, dark, dots, pal["hi"], highlights=hls2, light=(-0.3, -0.95), off=14, cell=10, dot_from=0.55)
    # pale muzzle + eye ring
    gape = ease(bray) * (0.7 + 0.3 * math.sin(T * 14)) if bray > 0 else 0.0
    ctx.save(); ctx.translate(345, -270); ctx.rotate(0.62)
    vshade(ctx, lambda c: ell(c, 0, 0, 62, 56), pal["pale"], pal["pale_d"], off=8, cell=8, dot_from=0.6)
    if gape > 0.02:   # open mouth: lower jaw drops
        ctx.set_source_rgb(0.32, 0.1, 0.14); ell(ctx, 20, 38, 50, 26 * gape + 4); ctx.fill()
        ctx.set_source_rgb(0.96, 0.94, 0.86); rrect(ctx, -10, 20, 46, 12, 4); ctx.fill()
        ctx.set_source_rgb(0.86, 0.4, 0.46); ell(ctx, 18, 44 + 16 * gape, 26, 10 * gape + 2); ctx.fill()
    ctx.set_source_rgb(*rgb(pal["nose"])[:3]); ell(ctx, 28, -20, 11, 17, 0.5); ctx.fill()
    if gape <= 0.02: detail_line(ctx, [(-20, 34), (10, 40), (40, 34)], pal["nose"], w=5, a=0.8)
    ctx.restore()
    ctx.set_source_rgba(*rgb(pal["pale"], 0.55)); ell(ctx, 268, -372, 34, 30); ctx.fill()
    # mane (short, upright, dark)
    ctx.set_source_rgb(*rgb(pal["mane"])[:3]); ctx.new_path(); tube(ctx, [(228, -408), (170, -340), (100, -262)], [26, 30, 22]); ctx.fill()
    ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(12):
        u = i / 11; mx, my = lerp(218, 100, u), lerp(-410, -255, u)
        ctx.move_to(mx, my); ctx.line_to(mx - 12 - 4 * math.sin(i * 1.7), my - 16 + 3 * math.sin(i * 2.3)); ctx.stroke()
    # eye (big, friendly)
    bl = 0.1 if (blink and (T + 0.7) % 3.2 < 0.12) else 1.0
    ctx.save(); ctx.translate(268 + 4 * look, -372); ctx.scale(1, bl)
    ctx.set_source_rgb(*rgb(pal["eye"])[:3]); ell(ctx, 0, 0, 17, 19); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.arc(6, -7, 6, 0, 6.283); ctx.fill(); ctx.arc(-5, 7, 2.5, 0, 6.283); ctx.fill(); ctx.restore()
    detail_line(ctx, [(246, -398), (266, -408), (290, -400)], mul(dark, 0.75), w=5, a=0.8)      # brow
    # near ear
    pn = []
    vshade(ctx, lambda c: pn.append(ear(c, 1)), base, dark, dots, pal["hi"], off=8, cell=8, highlights=[])
    ear_inner(*pn[0], pal["ear_in"], 0.8 * (1 - xray))
    ctx.set_source_rgb(*rgb(pal["mane"])[:3]); ell(ctx, pn[0][0][4][0], pn[0][0][4][1] + 14, 15, 26, pn[0][1]); ctx.fill()
    ctx.restore()
    # x-ray skeleton hints
    if xray > 0:
        ctx.set_source_rgba(1, 1, 1, 0.85 * xray)
        for i in range(14):
            vx = 150 - i * 30; rrect(ctx, vx - 11, -238, 22, 16, 5); ctx.fill()
        ctx.set_line_width(8)
        for i in range(7):
            rx = 110 - i * 30; ctx.move_to(rx, -230); ctx.curve_to(rx + 20, -180, rx + 14, -120, rx - 4, -90); ctx.stroke()
    # wet drips
    if wet > 0:
        for i in range(9):
            ph = (T * 1.4 + i * 0.37) % 1; dx = -260 + i * 60
            from render_lib import drop
            drop(ctx, dx, -60 + ph * 120, 0.5, (140, 190, 240), a=wet * (1 - ph))
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

# small supporting animals for the donkey episode
def sheep2(ctx, x, y, s, T, flip=False, a=1.0, phase=0.0, scared=0.0):
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y + 3 * s * math.sin(T * 3 + phase)); ctx.scale(-s if flip else s, s)
    for lx in (-60, -30, 40, 70):
        ctx.set_source_rgb(0.2, 0.18, 0.2); rrect(ctx, lx - 10, -70, 20, 72, 8); ctx.fill()
    def wool(c):
        for i in range(9):
            ang = i / 9 * 6.283; c.new_sub_path(); c.arc(95 * math.cos(ang) * 1.05, -120 + 60 * math.sin(ang), 46, 0, 6.283)
        ell(c, 0, -120, 110, 66)
    vshade(ctx, wool, (246, 244, 236), (206, 202, 196), off=10, cell=9, highlights=[(-20, -175, 60, 10, 0)])
    ctx.save(); ctx.translate(110, -140 - 20 * scared)
    vshade(ctx, lambda c: ell(c, 0, 0, 40, 30, 0.4), (70, 62, 66), (40, 34, 38), off=6, cell=7)
    ctx.set_source_rgb(1, 1, 1); ctx.arc(8, -8, 7, 0, 6.283); ctx.fill(); ctx.set_source_rgb(0, 0, 0); ctx.arc(10, -8, 4, 0, 6.283); ctx.fill()
    ctx.restore(); ctx.restore()

def coyote2(ctx, x, y, s, T, flip=False, a=1.0, run=0.0, flee=0.0):
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    base, dark = (196, 150, 104), (140, 100, 66)
    def legs(c):
        for i, hx in enumerate((-110, -80, 90, 120)):
            sw = run * 0.6 * math.sin(T * 12 + i * 1.6)
            tube(c, [(hx, -120), (hx + 60 * math.sin(sw), -60), (hx + 110 * math.sin(sw), 0)], [30, 22, 18])
    vshade(ctx, legs, base, dark, off=6, cell=8)
    tail = [(-150, -150), (-230, -140 + 20 * math.sin(T * 5)), (-290, -110 - 30 * flee)]
    vshade(ctx, lambda c: tube(c, tail, [40, 44, 30]), base, dark, off=6, cell=8)
    def bod(c):
        ell(c, 0, -150, 160, 60)
        ell(c, 180, -200, 62, 50); c.new_sub_path(); c.move_to(210, -220); c.line_to(300, -190); c.line_to(210, -170); c.close_path()
        c.new_sub_path(); c.move_to(150, -235); c.line_to(160, -310); c.line_to(195, -240); c.close_path()
        c.new_sub_path(); c.move_to(185, -240); c.line_to(210, -305); c.line_to(225, -235); c.close_path()
    vshade(ctx, bod, base, dark, highlights=[(0, -195, 100, 10, 0)], off=10, cell=9)
    ctx.set_source_rgb(0.95, 0.92, 0.86); ell(ctx, 30, -115, 110, 22); ctx.fill()
    ctx.set_source_rgb(0.1, 0.08, 0.08); ctx.arc(205, -212, 8, 0, 6.283); ctx.fill(); ell(ctx, 298, -192, 10, 8); ctx.fill()
    ctx.restore()

def horse2(ctx, x, y, s, T, flip=False, a=1.0, run=0.0, col=(160, 100, 60)):
    """Simple horse silhouette in the same shading (for comparisons)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    base, dark = col, mul(col, 0.66)
    def legs(c):
        for i, hx in enumerate((-170, -130, 140, 180)):
            sw = run * 0.55 * math.sin(T * 10 + i * 1.7)
            tube(c, [(hx, -200), (hx + 100 * math.sin(sw), -100), (hx + 190 * math.sin(sw) * 0.9, 0)], [46, 30, 26])
    vshade(ctx, legs, base, dark, off=8, cell=9)
    def bod(c):
        ell(c, 0, -260, 230, 100); tube(c, [(150, -290), (280, -470)], [150, 90])
        ell(c, 330, -440, 100, 44, 0.75)
        c.new_sub_path(); c.move_to(255, -500); c.line_to(262, -560); c.line_to(285, -500); c.close_path()
    vshade(ctx, bod, base, dark, highlights=[(-40, -340, 150, 12, 0)], off=14, cell=10)
    ctx.set_source_rgb(0.15, 0.1, 0.08); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); tube(ctx, [(262, -492), (205, -410), (130, -320)], [24, 30, 24]); ctx.fill()
    ctx.move_to(-225, -290); ctx.curve_to(-280, -220 + 20 * math.sin(T * 4), -270, -150, -250 + 30 * run * math.sin(T * 8), -120); ctx.stroke()
    ctx.set_source_rgb(0.05, 0.04, 0.04); ctx.arc(300, -470, 9, 0, 6.283); ctx.fill()
    ctx.restore()

# ================================================================== ep33 (los 5 animales más inteligentes): bumblebee, dolphin,
# New Caledonian crow, African grey parrot, chimpanzee. All vshade, facing right unless flip.
def _blink(T, ph=0.0, per=3.1): return 0.1 if (T + ph) % per < 0.12 else 1.0

def _eye(ctx, x, y, r, T, iris=None, ph=0.0, look=(0, 0)):
    bl = _blink(T, ph)
    ctx.save(); ctx.translate(x, y); ctx.scale(1, bl)
    if iris:
        ctx.set_source_rgb(*rgb(mul(iris, 0.6))[:3]); ctx.arc(0, 0, r * 1.18, 0, 6.283); ctx.fill()
        ctx.set_source_rgb(*rgb(iris)[:3]); ctx.arc(0, 0, r, 0, 6.283); ctx.fill()
        ctx.set_source_rgb(0.05, 0.04, 0.05); ctx.arc(look[0] * r * 0.3, look[1] * r * 0.3, r * 0.55, 0, 6.283); ctx.fill()
    else:
        ctx.set_source_rgb(0.05, 0.04, 0.05); ctx.arc(0, 0, r, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.arc(r * 0.35, -r * 0.4, r * 0.3, 0, 6.283); ctx.fill()
    ctx.restore()

BEE2 = dict(yel=(250, 200, 40), yel_d=(214, 150, 20), blk=(40, 34, 40), blk_d=(22, 18, 24), buff=(246, 236, 210), buff_d=(210, 196, 166))
def bumblebee(ctx, x, y, s, T, flip=False, a=1.0, fly=1.0, push=0.0, pal=BEE2):
    """Side view, centre of the body at (x, y); ~420*s long. fly: wing beat 0..1. push: 0..1 front legs forward (ball)."""
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y + 8 * s * math.sin(T * 5) * fly); ctx.scale(-s if flip else s, s)
    if a < 1: ctx.push_group()
    # far wings
    wb = math.sin(T * 40) * fly
    def wing(c, far):
        ang = -0.9 + 0.5 * wb + (0.15 if far else 0)
        c.save(); c.translate(20, -95); c.rotate(ang); ell(c, -90, 0, 110, 38); c.restore()
    ctx.set_source_rgba(0.85, 0.9, 1, 0.45); wing(ctx, True); ctx.fill()
    # legs
    ctx.set_source_rgb(*rgb(pal["blk"])[:3]); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, lx in enumerate((-40, 20, 70)):
        sw = 0.3 * math.sin(T * 8 + i * 2)
        fw = (0.9 * push if i == 2 else 0)
        ctx.move_to(lx, 50); ctx.line_to(lx + 20 + 30 * sw + 80 * fw, 105 - 30 * fw); ctx.line_to(lx + 40 + 40 * sw + 120 * fw, 140 - 50 * fw); ctx.stroke()
    # abdomen (stripes) + thorax + head
    def abd(c): ell(c, -90, 10, 150, 112)
    vshade(ctx, abd, pal["yel"], pal["yel_d"], off=12, cell=10, highlights=[(-110, -70, 80, 14, -0.1)])
    ctx.save(); ell(ctx, -90, 10, 150, 112); ctx.clip()
    for (sx, col) in ((-20, pal["blk"]), (-110, pal["blk"]), (-225, pal["buff"])):
        ctx.set_source_rgb(*rgb(col)[:3]); ctx.rectangle(sx - 34 if col != pal["buff"] else sx - 44, -140, 52 if col != pal["buff"] else 90, 300); ctx.fill()
    halftone(ctx, a=0.12, cell=9)
    ctx.restore()
    # fuzz on the rim
    ctx.set_source_rgba(*rgb(pal["yel"], 0.9)); ctx.set_line_width(5)
    for i in range(26):
        aa = i / 26 * 6.283; px, py = -90 + 150 * math.cos(aa), 10 + 112 * math.sin(aa)
        ctx.move_to(px, py); ctx.line_to(px + 10 * math.cos(aa + 0.4), py + 10 * math.sin(aa + 0.4)); ctx.stroke()
    vshade(ctx, lambda c: ell(c, 70, -10, 82, 80), pal["yel"], pal["yel_d"], off=10, cell=9, highlights=[(55, -70, 40, 10, -0.2)])
    ctx.save(); ell(ctx, 70, -10, 82, 80); ctx.clip(); ctx.set_source_rgb(*rgb(pal["blk"])[:3]); ell(ctx, 70, -60, 40, 30); ctx.fill(); ctx.restore()
    vshade(ctx, lambda c: ell(c, 165, 10, 58, 62), pal["blk"], pal["blk_d"], hi=(110, 110, 130), off=8, cell=8, highlights=[(150, -25, 26, 8, -0.3)])
    _eye(ctx, 185, -5, 15, T, ph=0.4)
    # antennae
    ctx.set_source_rgb(*rgb(pal["blk"])[:3]); ctx.set_line_width(8)
    for k in (0, 1):
        aw = 0.15 * math.sin(T * 3 + k)
        ctx.move_to(180 + k * 10, -40); ctx.line_to(200 + k * 14, -100 + aw * 40); ctx.line_to(250 + k * 12, -120 + aw * 60); ctx.stroke()
    # near wing
    ctx.set_source_rgba(0.9, 0.95, 1, 0.55); wing(ctx, False); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.7); ctx.set_line_width(3); wing(ctx, False); ctx.stroke()
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def soccer_ball(ctx, x, y, r, T=0.0, spin=0.0, col=(250, 210, 40)):
    vshade(ctx, lambda c: ell(c, x, y, r, r), col, mul(col, 0.75), off=r * 0.12, cell=max(5, r * 0.18), highlights=[(x - r * 0.35, y - r * 0.45, r * 0.35, r * 0.15, -0.5)])
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.set_line_width(max(2, r * 0.06))
    for k in range(3):
        aa = spin + k * 2.09; ctx.move_to(x + r * 0.2 * math.cos(aa), y + r * 0.2 * math.sin(aa)); ctx.line_to(x + r * 0.95 * math.cos(aa), y + r * 0.95 * math.sin(aa)); ctx.stroke()

def goal(ctx, x, y, w, h, a=1.0):
    """Small football goal standing on y (bottom), centred on x."""
    ctx.save(); ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.set_line_width(3)
    for i in range(9): ctx.move_to(x - w / 2 + i * w / 8, y - h); ctx.line_to(x - w / 2 + 20 + i * w / 8 * 0.9, y); ctx.stroke()
    for j in range(5): ctx.move_to(x - w / 2, y - h + j * h / 4); ctx.line_to(x + w / 2, y - h + j * h / 4); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - w / 2, y); ctx.line_to(x - w / 2, y - h); ctx.line_to(x + w / 2, y - h); ctx.line_to(x + w / 2, y); ctx.stroke()
    ctx.restore()

DOLPH = dict(base=(120, 150, 176), dark=(80, 106, 136), dots=(64, 90, 120), hi=(200, 222, 240), belly=(226, 234, 240))
def dolphin(ctx, x, y, s, T, flip=False, a=1.0, swim=1.0, mouth=0.0, pal=DOLPH, tilt=0.0):
    """Side view, centre (x, y); ~760*s long. mouth 0..1 open (whistle/smile)."""
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.rotate(tilt)
    if a < 1: ctx.push_group()
    ph = T * 4
    bend = lambda u: 26 * swim * math.sin(ph - u * 3.2) * u ** 1.5
    spine = [(300 - 620 * u, bend(u)) for u in (0, 0.15, 0.32, 0.5, 0.68, 0.84, 1.0)]
    wid = [90, 160, 180, 150, 100, 56, 30]
    tx, ty = spine[-1]
    # far flipper
    vshade(ctx, lambda c: tube(c, [(120, 50), (60, 120), (10, 150)], [46, 36, 14]), mul(pal["base"], 0.8), mul(pal["dark"], 0.8), off=6, cell=8)
    # flukes
    def flukes(c):
        fa = 0.5 * swim * math.sin(ph - 3.2)
        c.save(); c.translate(tx, ty); c.rotate(fa)
        c.new_sub_path(); c.move_to(20, 0); c.curve_to(-20, -40, -70, -100, -110, -95); c.curve_to(-80, -50, -60, -10, -40, 0)
        c.curve_to(-60, 10, -80, 50, -110, 95); c.curve_to(-70, 100, -20, 40, 20, 0); c.close_path(); c.restore()
    vshade(ctx, flukes, pal["base"], pal["dark"], off=8, cell=9)
    def body(c):
        tube(c, spine, wid)
        ell(c, 360, 10 + bend(0), 100, 34, 0.08)          # rostrum (beak)
        c.new_sub_path(); c.move_to(30, -70); c.curve_to(10, -170, -30, -210, -90, -220); c.curve_to(-70, -160, -80, -110, -130, -60); c.close_path()   # dorsal fin
    vshade(ctx, body, pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(60, -60, 200, 14, 0.0), (330, -10, 50, 8, 0.1)], light=(-0.3, -0.95), off=18, cell=11, dot_from=0.52)
    # pale belly
    ctx.save(); ctx.new_path(); tube(ctx, spine, wid); ell(ctx, 360, 10 + bend(0), 100, 34, 0.08); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["belly"], 0.95)); ctx.move_to(440, 22); ctx.curve_to(300, 30, 100, 50, -250, 20); ctx.line_to(-250, 200); ctx.line_to(440, 200); ctx.close_path(); ctx.fill()
    ctx.restore()
    # mouth line / open
    if mouth > 0.02:
        ctx.set_source_rgb(0.5, 0.2, 0.3); ctx.move_to(285, 30); ctx.curve_to(340, 40 + 18 * mouth, 400, 40 + 10 * mouth, 455, 28); ctx.curve_to(400, 36, 340, 34, 285, 30); ctx.fill()
    detail_line(ctx, [(275, 26), (330, 40), (400, 38), (455, 24)], mul(pal["dark"], 0.7), w=5, a=0.9)
    _eye(ctx, 250, -12, 14, T, ph=1.1)
    ctx.set_source_rgba(*rgb(mul(pal["dark"], 0.7), 0.8)); ell(ctx, 150, -84, 14, 6); ctx.fill()       # blowhole
    # near flipper
    vshade(ctx, lambda c: tube(c, [(150, 60), (90, 140), (40, 180)], [52, 40, 14]), pal["base"], pal["dark"], off=7, cell=8)
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

CROW = dict(base=(52, 56, 74), dark=(26, 28, 40), dots=(18, 20, 30), hi=(120, 140, 200), beak=(40, 40, 46), leg=(34, 34, 40))
def crow(ctx, x, y, s, T, flip=False, a=1.0, peck=0.0, stick=0.0, hop=0.0, pal=CROW, look=0.0):
    """Standing crow, feet at (x, y); ~520*s tall, facing right. peck 0..1 head down; stick 0..1 holds a twig in the beak."""
    if a <= 0 or s <= 1e-3: return
    hy = -40 * abs(math.sin(T * 6)) * hop
    ctx.save(); ctx.translate(x, y + hy * s); ctx.scale(-s if flip else s, s)
    if a < 1: ctx.push_group()
    # legs
    ctx.set_source_rgb(*rgb(pal["leg"])[:3]); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx in (-20, 30):
        ctx.move_to(lx, -130); ctx.line_to(lx + 6, -10); ctx.stroke()
        for d in (-30, 0, 34): ctx.move_to(lx + 6, -6); ctx.line_to(lx + 6 + d, 0); ctx.stroke()
    # tail
    vshade(ctx, lambda c: (c.new_sub_path(), c.move_to(-90, -200), c.line_to(-250, -110), c.line_to(-240, -80), c.line_to(-60, -150), c.close_path()), pal["base"], pal["dark"], off=8, cell=9)
    def body(c): ell(c, 0, -230, 150, 110, -0.35)
    vshade(ctx, body, pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(20, -320, 90, 12, -0.35)], off=14, cell=10)
    # wing
    vshade(ctx, lambda c: (c.new_sub_path(), c.move_to(80, -290), c.curve_to(0, -300, -120, -230, -200, -140), c.curve_to(-80, -150, 20, -170, 70, -200), c.close_path()),
           mul(pal["base"], 0.85), pal["dark"], off=8, cell=9, highlights=[(-10, -255, 70, 7, -0.5)])
    for i in range(3):
        detail_line(ctx, [(-40 - i * 50, -205 + i * 20), (-110 - i * 40, -165 + i * 15)], pal["dark"], w=4, a=0.8)
    # head group
    ang = 0.9 * ease(peck)
    ctx.save(); ctx.translate(90, -300); ctx.rotate(ang); ctx.translate(-90, 300)
    vshade(ctx, lambda c: ell(c, 110, -360, 78, 72), pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(90, -410, 40, 9, -0.3)], off=10, cell=9)
    def beak(c):
        c.new_sub_path(); c.move_to(160, -395); c.curve_to(230, -390, 280, -370, 300, -352); c.curve_to(260, -340, 210, -330, 160, -330); c.close_path()
    vshade(ctx, beak, pal["beak"], mul(pal["beak"], 0.6), off=6, cell=7, highlights=[(210, -382, 40, 5, 0.1)])
    detail_line(ctx, [(165, -356), (230, -354), (292, -352)], (10, 10, 14), w=4)
    _eye(ctx, 128, -372, 13, T, iris=(60, 44, 36), ph=0.3, look=(1, 0))
    if stick > 0:
        ctx.save(); ctx.translate(260, -352); ctx.rotate(0.15); ctx.scale(stick, stick)
        ctx.set_source_rgb(0.56, 0.38, 0.2); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-40, 0); ctx.line_to(200, 10); ctx.line_to(220, -20); ctx.stroke()
        ctx.restore()
    ctx.restore()
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

PARROT = dict(base=(160, 164, 172), dark=(112, 116, 126), dots=(96, 100, 112), hi=(226, 228, 234), face=(236, 236, 238), tail=(214, 38, 46), beak=(30, 28, 32), iris=(244, 230, 170))
def grey_parrot(ctx, x, y, s, T, flip=False, a=1.0, talk=0.0, tilt=0.0, pal=PARROT, bob=1.0):
    """African grey on a perch, feet at (x, y); ~560*s tall, facing right. talk 0..1 beak opens in rhythm."""
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    if a < 1: ctx.push_group()
    # red tail
    vshade(ctx, lambda c: (c.new_sub_path(), c.move_to(-60, -150), c.line_to(-150, 60), c.line_to(-90, 80), c.line_to(-10, -120), c.close_path()), pal["tail"], mul(pal["tail"], 0.7), off=8, cell=9)
    # feet
    ctx.set_source_rgb(0.3, 0.3, 0.34); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx in (-10, 40): ctx.move_to(lx, -40); ctx.line_to(lx, 4); ctx.stroke(); ctx.move_to(lx - 14, 6); ctx.line_to(lx + 20, 6); ctx.stroke()
    bb = 6 * math.sin(T * 2.4) * bob
    vshade(ctx, lambda c: ell(c, 10, -190 + bb, 125, 165, -0.15), pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(0, -320, 70, 12, -0.2)], off=14, cell=10)
    # scalloped feathers on the chest
    ctx.set_source_rgba(*rgb(pal["dark"], 0.55)); ctx.set_line_width(4)
    for r_ in range(5):
        for k in range(4):
            fx, fy = 20 + k * 32 - r_ * 6, -260 + r_ * 38 + bb
            ctx.arc(fx, fy, 16, 0.2, 2.9); ctx.stroke()
    # wing
    vshade(ctx, lambda c: ell(c, -40, -180 + bb, 80, 140, 0.15), mul(pal["base"], 0.9), pal["dark"], off=8, cell=9, highlights=[(-60, -270 + bb, 40, 8, 0.3)])
    # head (tilt)
    ctx.save(); ctx.translate(40, -340 + bb); ctx.rotate(tilt + 0.05 * math.sin(T * 1.5) * bob); ctx.translate(-40, 340)
    vshade(ctx, lambda c: ell(c, 60, -390, 95, 88), pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(30, -450, 45, 10, -0.3)], off=10, cell=9)
    ctx.set_source_rgb(*rgb(pal["face"])[:3]); ell(ctx, 100, -395, 48, 40, 0.2); ctx.fill()
    _eye(ctx, 104, -400, 15, T, iris=pal["iris"], ph=0.8)
    op = talk * (0.5 + 0.5 * math.sin(T * 16)) if talk > 0 else 0.0
    ctx.save(); ctx.translate(142, -382)
    ctx.set_source_rgb(*rgb(pal["beak"])[:3])
    ctx.save(); ctx.rotate(0.35 * op); ctx.move_to(0, 10); ctx.curve_to(20, 30, 44, 34, 56, 22); ctx.line_to(0, 0); ctx.close_path(); ctx.fill(); ctx.restore()   # lower
    ctx.move_to(-8, -30); ctx.curve_to(40, -40, 80, -10, 64, 34); ctx.curve_to(56, 20, 40, 8, -4, 12); ctx.close_path(); ctx.fill()   # upper hooked
    ctx.set_source_rgba(1, 1, 1, 0.35); ell(ctx, 24, -20, 14, 4, -0.2); ctx.fill()
    ctx.restore()
    ctx.restore()
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def perch(ctx, x, y, w, col=(130, 86, 50)):
    vshade(ctx, lambda c: (c.new_sub_path(), rrect(c, x - w / 2, y, w, 30, 15)), col, mul(col, 0.7), off=5, cell=7)

CHIMP = dict(base=(58, 46, 42), dark=(34, 26, 24), dots=(26, 20, 18), hi=(120, 100, 92), skin=(212, 170, 140), skin_d=(176, 130, 104), ear=(200, 150, 124))
def chimp(ctx, x, y, s, T, a=1.0, reach=0.0, face="calm", pal=CHIMP, look=(0, 0), lean=0.0):
    """Seated chimpanzee seen from the front (3/4), bottom at (x, y); ~700*s tall.
    reach 0..1: right arm (viewer's right) reaches forward/right to touch. face: calm|o|grin."""
    if a <= 0 or s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(lean)
    if a < 1: ctx.push_group()
    br = 1 + 0.015 * math.sin(T * 2)
    # legs (folded)
    vshade(ctx, lambda c: (tube(c, [(-150, -40), (-60, -10), (40, -20)], [90, 80, 70]), tube(c, [(150, -40), (70, -10), (-20, -20)], [90, 80, 70])), pal["base"], pal["dark"], off=8, cell=9)
    ctx.set_source_rgb(*rgb(pal["skin_d"])[:3]); ell(ctx, 40, -14, 46, 24); ctx.fill(); ell(ctx, -30, -14, 46, 24); ctx.fill()
    # body
    vshade(ctx, lambda c: ell(c, 0, -230, 170 * br, 200 * br), pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(-60, -380, 70, 14, -0.4)], off=16, cell=10)
    # left arm resting
    vshade(ctx, lambda c: tube(c, [(-150, -330), (-200, -200), (-140, -70)], [80, 66, 58]), pal["base"], pal["dark"], off=8, cell=9)
    ctx.set_source_rgb(*rgb(pal["skin_d"])[:3]); ell(ctx, -130, -60, 36, 26); ctx.fill()
    # right arm reaching
    k = ease(reach); shx, shy = 150, -330
    ex, ey = lerp(200, 300, k), lerp(-200, -360, k)
    hx, hy = lerp(140, 430, k), lerp(-70, -470, k)
    vshade(ctx, lambda c: tube(c, [(shx, shy), (ex, ey), (hx, hy)], [80, 66, 58]), pal["base"], pal["dark"], off=8, cell=9)
    ctx.set_source_rgb(*rgb(pal["skin_d"])[:3]); ell(ctx, hx + 4, hy, 34, 28, -0.6 * k); ctx.fill()
    if k > 0.5:   # pointing finger
        ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(hx + 20, hy - 14); ctx.line_to(hx + 60, hy - 46); ctx.stroke()
    # head
    hy0 = -470
    ctx.save(); ctx.translate(0, hy0); ctx.rotate(0.06 * math.sin(T * 1.3))
    for sx in (-1, 1):   # ears
        ctx.set_source_rgb(*rgb(pal["ear"])[:3]); ell(ctx, sx * 128, -10, 44, 54); ctx.fill()
        ctx.set_source_rgb(*rgb(pal["skin_d"])[:3]); ell(ctx, sx * 128, -10, 24, 32); ctx.fill()
    vshade(ctx, lambda c: ell(c, 0, -30, 125, 118), pal["base"], pal["dark"], pal["dots"], pal["hi"], highlights=[(-40, -120, 50, 10, -0.3)], off=10, cell=9)
    # face mask
    vshade(ctx, lambda c: (ell(c, 0, -20, 92, 74), ell(c, 0, 50, 78, 62)), pal["skin"], pal["skin_d"], off=8, cell=8, dot_from=0.6,
           highlights=[(-20, -60, 40, 8, 0)])
    detail_line(ctx, [(-80, -58), (-40, -76), (0, -66), (40, -76), (80, -58)], pal["skin_d"], w=10, a=0.9)   # brow ridge
    for sx in (-1, 1): _eye(ctx, sx * 38 + look[0] * 4, -34 + look[1] * 4, 13, T, iris=(110, 70, 40), ph=0.5, look=look)
    ctx.set_source_rgb(*rgb(pal["skin_d"])[:3]); ell(ctx, -12, 14, 7, 5); ctx.fill(); ell(ctx, 12, 14, 7, 5); ctx.fill()
    ctx.set_source_rgb(0.35, 0.18, 0.16)
    if face == "o": ell(ctx, 0, 68, 22, 26); ctx.fill()
    elif face == "grin":
        ctx.move_to(-50, 56); ctx.curve_to(-20, 96, 20, 96, 50, 56); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(0.96, 0.94, 0.88); ctx.rectangle(-40, 56, 80, 12); ctx.fill()
    else: ctx.set_line_width(6); ctx.move_to(-38, 64); ctx.curve_to(-10, 76, 10, 76, 38, 64); ctx.stroke()
    ctx.restore()
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()
