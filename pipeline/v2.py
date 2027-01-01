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
    """Round-capped tube along a polyline as a closed path (so vshade can shade it)."""
    import numpy as np
    P = np.array(pts, float); n = len(P); L = []; R = []
    for i in range(n):
        a = P[max(i - 1, 0)]; b = P[min(i + 1, n - 1)]; d = b - a; d /= (np.hypot(*d) + 1e-9); nx, ny = -d[1], d[0]
        ww = w[i] if hasattr(w, "__len__") else w
        L.append(P[i] + np.array([nx, ny]) * ww / 2); R.append(P[i] - np.array([nx, ny]) * ww / 2)
    c.new_sub_path(); c.move_to(*L[0])
    for p in L[1:]: c.line_to(*p)
    w1 = w[-1] if hasattr(w, "__len__") else w; d = P[-1] - P[-2]; ang = math.atan2(d[1], d[0])
    c.arc(P[-1][0], P[-1][1], w1 / 2, ang - math.pi / 2, ang + math.pi / 2)
    for p in R[::-1]: c.line_to(*p)
    w0 = w[0] if hasattr(w, "__len__") else w; d = P[1] - P[0]; ang = math.atan2(d[1], d[0])
    c.arc(P[0][0], P[0][1], w0 / 2, ang + math.pi / 2, ang + 3 * math.pi / 2); c.close_path()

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
