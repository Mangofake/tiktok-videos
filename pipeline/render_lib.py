import cairocffi as cairo, math, random, subprocess, sys, os
import numpy as np

W, H, FPS = 1080, 1920, 30
FONT = "Poppins"
CHANNEL = "Animalario"

def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t):
    t = clamp(t); return t * t * (3 - 2 * t)
def eout(t):
    t = clamp(t); return 1 - (1 - t) ** 3
def eback(t):
    t = clamp(t); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def rgb(c, a=1.0): return (c[0] / 255, c[1] / 255, c[2] / 255, a)
def mul(c, k): return tuple(min(255, int(v * k)) for v in c)

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def font(ctx, size, bold=False):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def tw(ctx, s): return ctx.text_extents(s)[4]

def spaced(ctx, s, x, y, sp):
    for ch in s:
        ctx.move_to(x, y); ctx.show_text(ch); x += tw(ctx, ch) + sp

def spaced_w(ctx, s, sp): return sum(tw(ctx, ch) + sp for ch in s) - sp

def glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *rgb(col, a)); g.add_color_stop_rgba(1, *rgb(col, 0))
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

# ---------------------------------------------------------------- background
class BG:
    def __init__(self, top, bot, accent, seed):
        self.top, self.bot, self.accent = top, bot, accent
        r = random.Random(seed)
        self.parts = [(r.random() * W, r.random() * H, r.uniform(2, 7), r.uniform(8, 30), r.random() * 6.28)
                      for _ in range(38)]
    def draw(self, ctx, t, glow_y=1050, glow_a=0.28):
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgba(0, *rgb(self.top)); g.add_color_stop_rgba(0.62, *rgb(self.bot))
        g.add_color_stop_rgba(1, *rgb(mul(self.bot, 0.55)))
        ctx.set_source(g); ctx.paint()
        glow(ctx, W / 2, glow_y, 620, self.accent, glow_a)
        for (x, y, s, sp, ph) in self.parts:
            yy = (y - t * sp) % H
            a = 0.10 + 0.10 * math.sin(t * 1.3 + ph)
            glow(ctx, x, yy, s * 4, self.accent, a)
        # vignette
        v = cairo.RadialGradient(W / 2, H * 0.45, 300, W / 2, H * 0.45, 1250)
        v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.6)
        ctx.set_source(v); ctx.paint()

def ground(ctx, y, t, speed, col):
    g = cairo.LinearGradient(0, y, 0, y + 260)
    g.add_color_stop_rgba(0, *rgb(col, 0.22)); g.add_color_stop_rgba(1, *rgb(col, 0))
    ctx.set_source(g); ctx.rectangle(0, y, W, 260); ctx.fill()
    lg = cairo.LinearGradient(0, 0, W, 0)
    lg.add_color_stop_rgba(0, *rgb(col, 0)); lg.add_color_stop_rgba(0.5, *rgb(col, 0.7)); lg.add_color_stop_rgba(1, *rgb(col, 0))
    ctx.set_source(lg); ctx.set_line_width(3); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(14):
        x = (i * 97 - t * speed) % (W + 200) - 100
        d = 1 - abs(x - W / 2) / (W / 2 + 100)
        ctx.set_source_rgba(*rgb(col, 0.35 * d)); ctx.set_line_width(3)
        yy = y + 18 + (i * 37 % 5) * 14
        ctx.move_to(x, yy); ctx.line_to(x + 40 + (i % 3) * 25, yy); ctx.stroke()

def speed_lines(ctx, t, col, n=16, speed=1600, ymin=700, ymax=1250, a=0.35, seed=3):
    r = random.Random(seed)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        y = r.uniform(ymin, ymax); L = r.uniform(80, 260); off = r.random() * 3000; sp = speed * r.uniform(0.7, 1.3)
        x = W + 300 - ((t * sp + off) % (W + 600))
        lg = cairo.LinearGradient(x, 0, x + L, 0)
        lg.add_color_stop_rgba(0, *rgb(col, a)); lg.add_color_stop_rgba(1, *rgb(col, 0))
        ctx.set_source(lg); ctx.set_line_width(r.uniform(2, 4)); ctx.move_to(x, y); ctx.line_to(x + L, y); ctx.stroke()

# ---------------------------------------------------------------- quadrupeds
PRONG = dict(top=(176, 102, 46), body=(214, 146, 78), belly=(246, 236, 218), leg=(196, 128, 64),
             spots=False, horns=True, tail_long=False, neck_up=1.0)
CHEETAH = dict(top=(196, 138, 52), body=(232, 184, 96), belly=(248, 232, 196), leg=(222, 170, 86),
               spots=True, horns=False, tail_long=True, neck_up=0.25)

SPOTS = [(random.Random(7).uniform(-150, 150), random.Random(i * 13 + 1).uniform(-40, 30)) for i in range(0)]
_r = random.Random(11)
SPOTS = [(_r.uniform(-160, 150), _r.uniform(-45, 28), _r.uniform(4.5, 7.5)) for _ in range(85)]

def leg(ctx, hip, th1, th2, L1, L2, w1, w2, col, hoof):
    x0, y0 = hip
    x1, y1 = x0 + L1 * math.sin(th1), y0 + L1 * math.cos(th1)
    x2, y2 = x1 + L2 * math.sin(th2), y1 + L2 * math.cos(th2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(col))
    ctx.set_line_width(w1); ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
    ctx.set_line_width(w2); ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    ctx.set_source_rgba(*rgb(hoof)); ctx.arc(x2 + 3, y2, w2 * 0.62, 0, 2 * math.pi); ctx.fill()

def gait(p, off, front, run):
    ph = 2 * math.pi * (p + off)
    A = 0.62 * run + 0.02
    th1 = A * math.sin(ph) + (0.05 if front else 0.18)
    fold = max(0.0, math.cos(ph)) * run
    if front:
        th2 = th1 - 1.25 * fold - 0.05
    else:
        th2 = th1 - 0.55 - 0.5 * fold + 0.25 * run * math.sin(ph)
    return th1, th2

def body_path(ctx, stretch):
    s = stretch
    ctx.move_to(-150 * s, -30)
    ctx.curve_to(-110 * s, -62, 40 * s, -52, 112 * s, -58)
    ctx.curve_to(160 * s, -60, 178 * s, 5, 150 * s, 32)
    ctx.curve_to(90 * s, 50, 0, 26, -70 * s, 30)
    ctx.curve_to(-130 * s, 34, -175 * s, 20, -170 * s, -6)
    ctx.curve_to(-168 * s, -20, -160 * s, -26, -150 * s, -30)
    ctx.close_path()

def quad(ctx, sp, x, y, scale, p, run, t=0.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    bob = -10 * run * abs(math.sin(2 * math.pi * p)) if run > 0 else -2 * math.sin(t * 2)
    stretch = 1 + 0.07 * run * math.sin(2 * math.pi * p) * (1 if sp["spots"] else 0.4)
    ctx.translate(0, -150 + bob)
    ctx.rotate(0.04 * run * math.sin(2 * math.pi * p + 1))
    dark = 0.62
    fh, hh = (112 * stretch, 18), (-118 * stretch, 4)
    offs = dict(FL=0.0, FR=0.12, HL=0.5, HR=0.62)
    hoof = (40, 30, 26) if sp["horns"] else mul(sp["leg"], 0.85)
    # far legs
    for k, front in (("FR", True), ("HR", False)):
        a, b = gait(p, offs[k], front, run)
        leg(ctx, (fh if front else hh)[0] - 8, (fh if front else hh)[1], a, b, 72, 80, 26, 15,
            mul(sp["leg"], dark), mul(hoof, dark)) if False else \
        leg(ctx, ((fh if front else hh)[0] - 8, (fh if front else hh)[1]), a, b, 72, 80, 26, 15,
            mul(sp["leg"], dark), mul(hoof, dark))
    # tail
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if sp["tail_long"]:
        wave = math.sin(2 * math.pi * p * 0.5 + t) * 25
        ctx.set_source_rgba(*rgb(sp["body"])); ctx.set_line_width(14)
        ctx.move_to(-160 * stretch, -20)
        ctx.curve_to(-230 * stretch, -10, -270 * stretch, 30 + wave, -320 * stretch, 10 + wave); ctx.stroke()
        ctx.set_source_rgba(0.12, 0.09, 0.07, 1); ctx.set_line_width(15)
        ctx.move_to(-300 * stretch, 14 + wave); ctx.line_to(-322 * stretch, 9 + wave); ctx.stroke()
    else:
        ctx.set_source_rgba(*rgb(sp["belly"])); ctx.arc(-168 * stretch, -10, 30, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.15, 0.1, 0.08, 1); ctx.set_line_width(10)
        ctx.move_to(-185 * stretch, -26); ctx.line_to(-200 * stretch, -16); ctx.stroke()
    # body
    body_path(ctx, stretch)
    g = cairo.LinearGradient(0, -60, 0, 40)
    g.add_color_stop_rgba(0, *rgb(sp["top"])); g.add_color_stop_rgba(0.55, *rgb(sp["body"]))
    g.add_color_stop_rgba(1, *rgb(sp["body"]))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.set_source_rgba(*rgb(sp["belly"])); ctx.new_path()
    ctx.move_to(-200, 70); ctx.curve_to(-80, 6, 60, 0, 200, 14); ctx.line_to(200, 80); ctx.close_path(); ctx.fill()
    if sp["spots"]:
        ctx.set_source_rgba(0.14, 0.09, 0.05, 0.92)
        for (sx, sy, r) in SPOTS:
            ctx.arc(sx * stretch, sy, r, 0, 2 * math.pi); ctx.fill()
    if not sp["spots"]:
        ctx.set_source_rgba(*rgb(sp["belly"])); ctx.arc(-160 * stretch, -12, 34, 0, 2 * math.pi); ctx.fill()
    hl = cairo.LinearGradient(0, -60, 0, -20)
    hl.add_color_stop_rgba(0, 1, 1, 1, 0.18); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(hl); ctx.paint()
    ctx.restore()
    # neck + head
    nu = sp["neck_up"]
    hx, hy = lerp(212, 196, nu) * stretch, lerp(-46, -150, nu)
    ctx.set_source_rgba(*rgb(sp["body"]))
    ctx.move_to(100 * stretch, -55); ctx.line_to(hx + 4, hy - 26); ctx.line_to(hx + 10, hy + 22); ctx.line_to(158 * stretch, 18); ctx.close_path(); ctx.fill()
    if sp["horns"] and not sp.get("lyre"):
        ctx.set_source_rgba(*rgb(sp["belly"]))
        for f in (0.35, 0.65):
            ax, ay = lerp(130 * stretch, hx, f), lerp(-20, hy, f)
            ctx.save(); ctx.translate(ax, ay); ctx.rotate(-0.9); ctx.rectangle(-22, -6, 44, 13); ctx.fill(); ctx.restore()
    # head
    ctx.save(); ctx.translate(hx, hy)
    ctx.rotate(0.15 if sp["horns"] else 0.05)
    if sp["horns"] and sp.get("lyre"):  # impala: long lyre-shaped ridged horns sweeping back and up
        ctx.set_source_rgba(0.12, 0.09, 0.07, 1); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx, lw in ((8, 8), (-4, 10)):
            ctx.set_line_width(lw); ctx.move_to(dx - 4, -26); ctx.curve_to(dx - 30, -70, dx - 10, -100, dx - 40, -130)
            ctx.curve_to(dx - 50, -146, dx - 40, -160, dx - 28, -166); ctx.stroke()
        ctx.set_source_rgba(*rgb(sp["top"]))
        ctx.move_to(-22, -22); ctx.line_to(-44, -50); ctx.line_to(-8, -30); ctx.close_path(); ctx.fill()
    elif sp["horns"]:
        ctx.set_source_rgba(0.1, 0.08, 0.07, 1); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-4, -26); ctx.curve_to(-6, -60, 4, -78, -14, -92); ctx.stroke()
        ctx.move_to(-2, -52); ctx.line_to(10, -60); ctx.stroke()
        ctx.set_source_rgba(*rgb(sp["top"]))
        ctx.move_to(-22, -22); ctx.line_to(-34, -58); ctx.line_to(-8, -30); ctx.close_path(); ctx.fill()
    else:
        ctx.set_source_rgba(*rgb(sp["top"]))
        ctx.arc(-14, -30, 12, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.12, 0.08, 0.05, 1); ctx.arc(-14, -30, 6, 0, 2 * math.pi); ctx.fill()
    hg = cairo.LinearGradient(0, -34, 0, 30)
    hg.add_color_stop_rgba(0, *rgb(sp["top"])); hg.add_color_stop_rgba(1, *rgb(sp["body"]))
    ctx.set_source(hg)
    ctx.save(); ctx.scale(1.0, 0.82); ctx.arc(0, 0, 36, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.move_to(10, -22); ctx.curve_to(50, -20, 70, -4, 72, 8); ctx.curve_to(66, 24, 30, 26, 6, 24); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(sp["belly"]))
    ctx.move_to(14, 10); ctx.curve_to(40, 12, 60, 14, 68, 14); ctx.curve_to(52, 26, 26, 28, 4, 24); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.1, 0.07, 0.05, 1); ctx.arc(70, 6, 7, 0, 2 * math.pi); ctx.fill()
    ctx.arc(22, -8, 5.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(24, -10, 1.8, 0, 2 * math.pi); ctx.fill()
    if sp["spots"]:
        ctx.set_source_rgba(0.1, 0.07, 0.05, 1); ctx.set_line_width(4.5)
        ctx.move_to(26, -3); ctx.curve_to(30, 8, 38, 16, 50, 20); ctx.stroke()
    ctx.restore()
    # near legs
    for k, front in (("FL", True), ("HL", False)):
        a, b = gait(p, offs[k], front, run)
        base = fh if front else hh
        leg(ctx, base, a, b, 72, 80, 30, 17, sp["leg"], hoof)
    ctx.restore()

# ---------------------------------------------------------------- falcon
SLATE, SLATE_D, CREAM, YEL = (70, 86, 112), (38, 46, 62), (238, 228, 206), (246, 196, 60)

def falcon(ctx, x, y, scale, ang, spread, flap):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(scale, scale)
    def wing(dark, dy, k):
        tx = lerp(-175, -60, spread) ; ty = lerp(-6, -205 + 70 * flap, spread) * k
        mx = lerp(-60, -10, spread); my = lerp(-26, -95 + 30 * flap, spread) * k
        col = mul(SLATE, dark)
        ctx.set_source_rgba(*rgb(col))
        ctx.move_to(50, -14 + dy); ctx.curve_to(mx + 40, my, tx + 30, ty - 10 * k, tx, ty)
        ctx.curve_to(tx + 50, ty + 40 * k * spread + 6, -40, -2 + dy, -60, 4 + dy); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(SLATE_D, dark)))
        ctx.move_to(tx, ty); ctx.line_to(tx + 50, ty + lerp(4, 30, spread) * k); ctx.line_to(tx + 26, ty + lerp(10, 50, spread) * k); ctx.close_path(); ctx.fill()
    wing(0.62, -4, 0.75)
    # tail
    ctx.set_source_rgba(*rgb(SLATE_D))
    ctx.move_to(-90, -8); ctx.line_to(-178, -16 - 8 * spread); ctx.line_to(-182, 14 + 8 * spread); ctx.line_to(-90, 10); ctx.close_path(); ctx.fill()
    # body
    g = cairo.LinearGradient(0, -30, 0, 30)
    g.add_color_stop_rgba(0, *rgb(SLATE)); g.add_color_stop_rgba(0.5, *rgb(mul(SLATE, 1.1))); g.add_color_stop_rgba(0.52, *rgb(CREAM)); g.add_color_stop_rgba(1, *rgb(CREAM))
    ctx.set_source(g)
    ctx.move_to(96, 0); ctx.curve_to(80, -34, 0, -36, -100, -8); ctx.curve_to(-60, 20, 40, 40, 96, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(SLATE_D, 0.55)); ctx.set_line_width(3)
    for i in range(7):
        bx = -40 + i * 16
        ctx.move_to(bx, 10 + abs(i - 3)); ctx.line_to(bx + 8, 12 + abs(i - 3)); ctx.stroke()
    # head
    ctx.set_source_rgba(*rgb(SLATE_D)); ctx.arc(86, -6, 30, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(CREAM)); ctx.move_to(70, 8); ctx.curve_to(90, 26, 110, 20, 114, 4); ctx.line_to(96, 2); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(SLATE_D)); ctx.move_to(90, -2); ctx.curve_to(86, 14, 84, 22, 80, 26); ctx.line_to(76, 10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(YEL)); ctx.arc(98, -12, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.06, 1); ctx.arc(99, -12, 5.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(101, -14, 1.8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(YEL)); ctx.move_to(110, -8); ctx.line_to(126, -2); ctx.line_to(112, 2); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.15, 0.15, 0.18, 1); ctx.move_to(122, -4); ctx.curve_to(132, 0, 128, 8, 122, 8); ctx.line_to(118, 0); ctx.close_path(); ctx.fill()
    wing(1.0, 4, 1.0)
    ctx.restore()

# ---------------------------------------------------------------- UI
def caption(ctx, t, chunks):
    for (t0, t1, words) in chunks:
        if not (t0 - 0.01 <= t < t1): continue
        out = clamp((t1 - t) / 0.14)
        sizes = []
        for w in words:
            font(ctx, 64, w[1]); sizes.append(tw(ctx, w[0]))
        font(ctx, 64, False); space = tw(ctx, " ") + 4
        total = sum(sizes) + space * (len(words) - 1)
        x = (W - total) / 2; y = 360
        for i, w in enumerate(words):
            ta = t0 + i * 0.13
            a = ease((t - ta) / 0.16) * out
            dy = (1 - eout((t - ta) / 0.22)) * 16
            if a > 0:
                bold = w[1]; box = len(w) > 2 and w[2]
                if box:
                    bp = eout((t - ta) / 0.3)
                    font(ctx, 64, True)
                    bw = sizes[i] + 34; bx = x - 17; by = y - 58
                    ctx.set_source_rgba(*rgb((240, 190, 90), 0.95 * a)); ctx.set_line_width(4)
                    rrect(ctx, bx, by, bw * bp, 80, 8); ctx.stroke()
                    for (cx, cy) in ((bx, by), (bx + bw * bp, by + 80)):
                        ctx.arc(cx, cy, 6, 0, 2 * math.pi); ctx.fill()
                font(ctx, 64, bold)
                ctx.set_source_rgba(1, 1, 1, a if bold else a * 0.68)
                ctx.move_to(x, y + dy); ctx.show_text(w[0])
            x += sizes[i] + space

def label(ctx, t, t0, text, y=1340, col=(240, 200, 120), t1=None):
    if t < t0: return
    a = ease((t - t0) / 0.3)
    if t1 is not None: a *= clamp((t1 - t) / 0.25)
    if a <= 0: return
    font(ctx, 30, True)
    tw_ = spaced_w(ctx, text, 3)
    p = eout((t - t0) / 0.45)
    w = tw_ + 56; h = 62
    x = W / 2 - w / 2
    ctx.set_source_rgba(0.04, 0.05, 0.07, 0.65 * a); rrect(ctx, x, y - h / 2, w, h, h / 2); ctx.fill()
    ctx.set_source_rgba(*rgb(col, 0.75 * a)); ctx.set_line_width(2.5); rrect(ctx, x, y - h / 2, w, h, h / 2); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); spaced(ctx, text, W / 2 - tw_ / 2, y + 11, 3)
    lw = (w + 60) * p
    ctx.set_source_rgba(*rgb(col, 0.6 * a)); ctx.set_line_width(2.5)
    ctx.move_to(W / 2 - lw / 2, y + 62); ctx.line_to(W / 2 + lw / 2, y + 62); ctx.stroke()
    for sx in (W / 2 - lw / 2, W / 2 + lw / 2):
        ctx.move_to(sx, y + 50); ctx.line_to(sx, y + 74); ctx.stroke()

def footer(ctx, a=1.0):
    font(ctx, 34, True); s = CHANNEL
    if STYLE == "ilustrado":
        ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.move_to(W / 2 - tw(ctx, s) / 2 + 3, 1473); ctx.show_text(s)
        ctx.set_source_rgba(1, 1, 1, 0.8 * a)
    else:
        ctx.set_source_rgba(1, 1, 1, 0.38 * a)
    ctx.move_to(W / 2 - tw(ctx, s) / 2, 1470); ctx.show_text(s)

def gauge(ctx, cx, cy, R, val, vmax, col, a, unit="km/h", over=0.0):
    if a <= 0: return
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(1, 1, 1, 0.10 * a); ctx.set_line_width(22)
    ctx.arc(cx, cy, R, math.pi, 2 * math.pi); ctx.stroke()
    frac = clamp(val / vmax)
    ang = math.pi + frac * math.pi
    if frac > 0.005:
        glow(ctx, cx + R * math.cos(ang), cy + R * math.sin(ang), 90 + 120 * over, col, (0.45 + 0.4 * over) * a)
        ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(22)
        ctx.arc(cx, cy, R, math.pi, ang); ctx.stroke()
    font(ctx, 22, True)
    for v in range(0, vmax + 1, 50):
        aa = math.pi + v / vmax * math.pi
        r0, r1 = R - 34, R - (52 if v % 100 == 0 else 44)
        ctx.set_source_rgba(1, 1, 1, (0.55 if v % 100 == 0 else 0.3) * a); ctx.set_line_width(3)
        ctx.move_to(cx + r0 * math.cos(aa), cy + r0 * math.sin(aa)); ctx.line_to(cx + r1 * math.cos(aa), cy + r1 * math.sin(aa)); ctx.stroke()
        if v % 100 == 0:
            s = str(v); rr = R - 78
            ctx.move_to(cx + rr * math.cos(aa) - tw(ctx, s) / 2, cy + rr * math.sin(aa) + 8); ctx.show_text(s)
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.set_line_width(6)
    ctx.move_to(cx, cy); ctx.line_to(cx + (R - 60) * math.cos(ang), cy + (R - 60) * math.sin(ang)); ctx.stroke()
    ctx.arc(cx, cy, 12, 0, 2 * math.pi); ctx.fill()
    font(ctx, 96, True); s = str(int(round(val)))
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(cx - tw(ctx, s) / 2, cy + 100); ctx.show_text(s)
    font(ctx, 28, False); ctx.set_source_rgba(1, 1, 1, 0.6 * a)
    ctx.move_to(cx - tw(ctx, unit) / 2, cy + 142); ctx.show_text(unit)
    ctx.restore()

def num_badge(ctx, t, t0, n, col):
    """big '#n' that pops in at the start of a ranking scene"""
    k = t - t0
    if k < 0 or k > 1.4: return
    a = ease(k / 0.15) * clamp((1.4 - k) / 0.3)
    s = 0.6 + 0.4 * eback(k / 0.4)
    ctx.save(); ctx.translate(W / 2, 760); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    glow(ctx, 0, -40, 260, col, 0.5 * a)
    font(ctx, 260, True); txt = "#%d" % n
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 50); ctx.show_text(txt)
    ctx.restore()

def fade(ctx, t, dur, fin=0.25, fout=0.25):
    a = max(clamp(1 - t / fin) if fin else 0, clamp(1 - (dur - t) / fout) if fout else 0)
    if a > 0: ctx.set_source_rgba(0.02, 0.02, 0.03, a); ctx.paint()

# ---------------------------------------------------------------- scenes (local time t, global offset T)
def c(*ws):  # word helper: "word" regular, "*word" bold, "!word" bold + box
    out = []
    for w in ws:
        if w.startswith("!"): out.append((w[1:], True, True))
        elif w.startswith("*"): out.append((w[1:], True))
        else: out.append((w, False))
    return out

def timer_ring(ctx, t, t0, accent):
    a = ease((t - t0) / 0.3)
    if a <= 0: return
    k = clamp((t - t0 - 0.2) / 1.6)
    cx, cy, R = W / 2, 720, 150
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(1, 1, 1, 0.1 * a); ctx.set_line_width(18); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.stroke()
    col = (255, 110, 90)
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - k)); ctx.stroke()
    glow(ctx, cx, cy, 240, col, 0.25 * a)
    font(ctx, 110, True); s = str(int(math.ceil(30 * (1 - k))))
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(cx - tw(ctx, s) / 2, cy + 38); ctx.show_text(s)
    font(ctx, 26, True); s = "SEGUNDOS"
    ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.move_to(cx - spaced_w(ctx, s, 3) / 2, cy + 82); spaced(ctx, s, cx - spaced_w(ctx, s, 3) / 2, cy + 82, 3)


def bars(ctx, k, rows, accent, unit_max=None, y0=660, x0=130, maxw=820):
    """rows: [(name, value, color)]; last row glows. Values scaled to unit_max (default: max value * 1.03)."""
    vmax = unit_max or max(v for _, v, _ in rows) * 1.03
    for i, (name, v, col) in enumerate(rows):
        y = y0 + i * 200
        a = ease((k - i * 0.25) / 0.3)
        if a <= 0: continue
        last = i == len(rows) - 1
        p = eout((k - i * 0.25 - 0.1) / (1.1 if last else 0.6))
        font(ctx, 40, True); ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.move_to(x0, y - 22); ctx.show_text(name)
        ctx.set_source_rgba(1, 1, 1, 0.08 * a); rrect(ctx, x0, y, maxw, 54, 27); ctx.fill()
        w = max(54, maxw * v / vmax * p)
        if last: glow(ctx, x0 + w, y + 27, 200, col, 0.5 * a * p)
        g = cairo.LinearGradient(x0, 0, x0 + w, 0)
        g.add_color_stop_rgba(0, *rgb(mul(col, 0.7), a)); g.add_color_stop_rgba(1, *rgb(col, a))
        ctx.set_source(g); rrect(ctx, x0, y, w, 54, 27); ctx.fill()
        font(ctx, 40, True); s = str(int(round(v * p)))
        ctx.set_source_rgba(1, 1, 1, a)
        ctx.move_to(x0 + w - tw(ctx, s) - 24 if w > 200 else x0 + w + 18, y + 41); ctx.show_text(s)

def paw_icon(ctx, cx, cy, s, col=(240, 190, 90), a=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col, a))
    ctx.save(); ctx.translate(0, 60); ctx.scale(1.2, 1.0); ctx.arc(0, 0, 145, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    for (x, y, r, an) in ((-205, -150, 70, -0.35), (-75, -235, 78, -0.1), (75, -235, 78, 0.1), (205, -150, 70, 0.35)):
        ctx.save(); ctx.translate(x, y); ctx.rotate(an); ctx.scale(0.82, 1.0); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore()

def scene_outro(ctx, t, T, bg, follow_t=1.2):
    """Brand outro: Animalario badge. follow_t = local time the 'Sígueme' line is spoken."""
    bg.draw(ctx, T, glow_y=900, glow_a=0.3)
    a = ease((t - 0.2) / 0.4); s = 0.7 + 0.3 * eback((t - 0.2) / 0.6)
    ctx.save(); ctx.translate(W / 2, 860); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    glow(ctx, 0, 0, 420, (240, 190, 90), 0.45 * a)
    ctx.set_source_rgba(0.08, 0.07, 0.1, a); ctx.arc(0, 0, 250, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(10); ctx.set_source_rgba(*rgb((240, 190, 90), a)); ctx.arc(0, 0, 250, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_width(3); ctx.set_source_rgba(*rgb((240, 190, 90), 0.5 * a)); ctx.arc(0, 0, 222, 0, 2 * math.pi); ctx.stroke()
    ctx.rotate(T * 0.4)
    for i in range(36):
        aa = i / 36 * 2 * math.pi
        ctx.set_source_rgba(*rgb((240, 190, 90), 0.35 * a)); ctx.arc(268 * math.cos(aa), 268 * math.sin(aa), 3, 0, 2 * math.pi); ctx.fill()
    ctx.rotate(-T * 0.4)
    paw_icon(ctx, 0, -70, 0.27 + 0.01 * math.sin(T * 3), a=a)
    font(ctx, 66, True); ctx.set_source_rgba(1, 1, 1, a)
    word = CHANNEL.upper(); ctx.move_to(-tw(ctx, word) / 2, 100); ctx.show_text(word)
    font(ctx, 20, True); sub = "DATOS DEL REINO ANIMAL"; ctx.set_source_rgba(*rgb((240, 190, 90), 0.9 * a))
    spaced(ctx, sub, -spaced_w(ctx, sub, 3) / 2, 145, 3)
    ctx.restore()

# ---------------------------------------------------------------- octopus, heart, drop (added for ep02)
OCTO = dict(top=(176, 64, 58), body=(232, 112, 84), belly=(250, 186, 150), sucker=(255, 214, 190))

def _arm(ctx, bx, by, th0, side, T, i, length, w0, col, sucker, glow_a=0.0):
    n = 26; step = length / n; x, y, th = bx, by, th0; pts = []
    for k in range(n + 1):
        u = k / n
        pts.append((x, y, u))
        th = th0 + side * 1.6 * u ** 2.2 + 0.35 * math.sin(2 * math.pi * u * 1.1 - T * 2.2 + i * 0.9)
        x += step * math.sin(th); y += step * math.cos(th)
    L, R = [], []
    for k, (px, py, u) in enumerate(pts):
        qx, qy, _ = pts[min(k + 1, n)] if k < n else pts[k]
        if k == n: qx, qy = px + (px - pts[k - 1][0]), py + (py - pts[k - 1][1])
        dx, dy = qx - px, qy - py; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d
        w = w0 * (1 - u) ** 0.9 + 3
        L.append((px + nx * w, py + ny * w)); R.append((px - nx * w, py - ny * w))
    ctx.move_to(*L[0])
    for p in L[1:]: ctx.line_to(*p)
    for p in reversed(R): ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgba(*rgb(col)); ctx.fill()
    ctx.set_source_rgba(*rgb(sucker, 0.85))
    for k in range(2, n - 2, 2):
        px, py, u = pts[k]; ox, oy = R[k]
        ctx.arc((px + ox) / 2, (py + oy) / 2, max(1.5, 5.5 * (1 - u)), 0, 2 * math.pi); ctx.fill()
    if glow_a > 0:
        for k in range(0, n, 3):
            px, py, u = pts[k]; glow(ctx, px, py, 26 * (1 - u) + 10, (255, 214, 120), 0.55 * glow_a)
        ctx.set_source_rgba(1, 0.92, 0.6, 0.9 * glow_a)
        for k in range(1, n, 4):
            px, py, u = pts[k]; ctx.arc(px, py, 2.5, 0, 2 * math.pi); ctx.fill()

def octopus(ctx, x, y, s, T, arm_glow=None, palette=OCTO, alpha=1.0):
    """Front-view octopus. (x, y) = bottom of the head; arms hang below. arm_glow: list of 8 values 0..1."""
    arm_glow = arm_glow or [0] * 8
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 1.6)); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.push_group()
    for j, i in enumerate((0, 7, 1, 6, 2, 5, 3, 4)):   # outer arms first
        side = -1 if i < 4 else 1; off = (i - 3.5)
        _arm(ctx, off * 22, 10, off * 0.28 + side * 0.25, side, T, i, 300 - abs(off) * 12, 30,
             mul(palette["body"], 0.78 if j < 4 else 0.92), palette["sucker"], arm_glow[i])
    g = cairo.LinearGradient(0, -330, 0, 40)
    g.add_color_stop_rgba(0, *rgb(palette["top"])); g.add_color_stop_rgba(1, *rgb(palette["body"]))
    ctx.set_source(g)
    ctx.save(); ctx.translate(0, -170); ctx.scale(1.0, 1.18); ctx.arc(0, 0, 135, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.save(); ctx.translate(0, 0); ctx.scale(1.0, 0.5); ctx.arc(0, 0, 120, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    hl = cairo.RadialGradient(-45, -250, 0, -45, -250, 120); hl.add_color_stop_rgba(0, 1, 1, 1, 0.22); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(hl); ctx.save(); ctx.translate(0, -170); ctx.scale(1.0, 1.18); ctx.arc(0, 0, 135, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(*rgb(palette["top"], 0.35))
    for (sx, sy, r) in ((-60, -230, 10), (40, -260, 8), (70, -180, 12), (-80, -150, 7), (10, -300, 6)):
        ctx.arc(sx, sy, r, 0, 2 * math.pi); ctx.fill()
    blink = 1.0 if (T % 4.0) > 0.12 else 0.15
    for ex in (-58, 58):
        ctx.set_source_rgba(*rgb((255, 236, 190))); ctx.save(); ctx.translate(ex, -40); ctx.scale(1.0, blink); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(0.08, 0.06, 0.06, 1); rrect(ctx, ex - 15, -40 - 6 * blink, 30, 12 * blink + 0.1, 5 * blink + 0.05); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(ex + 8, -48, 4, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()

def heart(ctx, x, y, s, col, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(0, 30)
    ctx.curve_to(-55, -5, -48, -52, -22, -52); ctx.curve_to(-8, -52, 0, -40, 0, -32)
    ctx.curve_to(0, -40, 8, -52, 22, -52); ctx.curve_to(48, -52, 55, -5, 0, 30)
    ctx.close_path(); ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.arc(-24, -32, 9, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def drop(ctx, x, y, s, col, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(0, -95); ctx.curve_to(25, -50, 62, -10, 62, 25); ctx.curve_to(62, 62, 34, 90, 0, 90)
    ctx.curve_to(-34, 90, -62, 62, -62, 25); ctx.curve_to(-62, -10, -25, -50, 0, -95); ctx.close_path()
    g = cairo.LinearGradient(-60, -90, 60, 90); g.add_color_stop_rgba(0, *rgb(tuple(min(255, int(c * 1.3)) for c in col), a)); g.add_color_stop_rgba(1, *rgb(col, a))
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.45 * a); ctx.save(); ctx.translate(-24, 20); ctx.rotate(-0.4); ctx.scale(0.5, 1.0); ctx.arc(0, 0, 16, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore()

def tag(ctx, x, y, text, col, a):
    """Small text tag with a dot, for pointing at parts of an animal."""
    if a <= 0: return
    font(ctx, 34, True); w = spaced_w(ctx, text, 2) + 48
    ctx.set_source_rgba(0.04, 0.05, 0.07, 0.72 * a); rrect(ctx, x - w / 2, y - 29, w, 58, 29); ctx.fill()
    ctx.set_source_rgba(*rgb(col, 0.9 * a)); ctx.set_line_width(2.5); rrect(ctx, x - w / 2, y - 29, w, 58, 29); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); spaced(ctx, text, x - w / 2 + 24, y + 12, 2)

def chapter_bar(ctx, t, idx, total, col=(240, 190, 90), a=1.0, y=255):
    """Progress strip for countdowns: `total` segments, segment `idx` (0-based) filling as the item plays.
    Shows viewers how much is left (keeps them watching). Draw it in every item scene; skip it in hook/outro."""
    if a <= 0: return
    gap, wseg, x0 = 12, (720 - 12 * (total - 1)) / total, (W - 720) / 2
    for i in range(total):
        x = x0 + i * (wseg + gap)
        ctx.set_source_rgba(1, 1, 1, 0.18 * a); rrect(ctx, x, y, wseg, 10, 5); ctx.fill()
        f = 1.0 if i < idx else (clamp(t / 2.0) if i == idx else 0.0)
        if f > 0: ctx.set_source_rgba(*rgb(col, 0.95 * a)); rrect(ctx, x, y, max(10, wseg * f), 10, 5); ctx.fill()

def big_number(ctx, t, t0, txt, col, y=760, size=230):
    """Big '#3' / '2/3' style reveal with a pop. Use for countdown numbers and key stats."""
    k = t - t0
    if k < 0: return
    a = ease(k / 0.15); s = 0.6 + 0.4 * eback(k / 0.4)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    glow(ctx, 0, -size * 0.2, size * 1.1, col, 0.45 * a)
    font(ctx, size, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, size * 0.35); ctx.show_text(txt)
    ctx.restore()

# ---------------------------------------------------------------- ep03 animals: axolotl, mantis shrimp, tardigrade, jellyfish (+ icons)
def _ellipse(ctx, x, y, rx, ry, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

def axolotl(ctx, x, y, s, T, leg_grow=1.0, col=(246, 170, 190), gill=(226, 70, 120)):
    """Side view, facing right. (x, y) = belly centre. leg_grow 0..1 scales the near front leg (regrowth)."""
    ctx.save(); ctx.translate(x, y + 5 * math.sin(T * 1.8)); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    sw = math.sin(T * 2.4)
    dark = mul(col, 0.85)
    # tail fin
    ctx.set_source_rgba(*rgb(mul(col, 0.95), 0.9))
    ctx.move_to(-120, -20); ctx.curve_to(-200, -60 + 20 * sw, -300, -40 + 30 * sw, -330, 0 + 25 * sw)
    ctx.curve_to(-300, 30 + 25 * sw, -200, 40 + 15 * sw, -120, 25); ctx.close_path(); ctx.fill()
    # far legs
    for lx in (-80, 70):
        ctx.set_source_rgba(*rgb(dark)); _ellipse(ctx, lx + 6, 40, 16, 34, 0.35 * math.sin(T * 3 + lx)); ctx.fill()
    # body
    g = cairo.LinearGradient(0, -60, 0, 50); g.add_color_stop_rgba(0, *rgb(mul(col, 1.05))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.9)))
    ctx.set_source(g); _ellipse(ctx, -10, 0, 150, 48); ctx.fill()
    # head
    _ellipse(ctx, 150, -18, 78, 62); ctx.fill()
    # gills (3 frilly stalks), behind the eye
    for k, (gx, gy, ang) in enumerate(((95, -70, -2.3), (90, -50, -2.75), (100, -20, 2.9))):
        a = ang + 0.12 * math.sin(T * 3 + k)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(gill)); ctx.set_line_width(12)
        ex, ey = gx + 75 * math.cos(a), gy + 75 * math.sin(a)
        ctx.move_to(gx, gy); ctx.line_to(ex, ey); ctx.stroke()
        for f in range(4):
            u = 0.35 + f * 0.2; fx, fy = gx + (ex - gx) * u, gy + (ey - gy) * u
            ctx.set_line_width(6)
            for sgn in (-1, 1):
                ctx.move_to(fx, fy); ctx.line_to(fx + 16 * math.cos(a + sgn * 1.2), fy + 16 * math.sin(a + sgn * 1.2)); ctx.stroke()
    # face
    ctx.set_source_rgba(0.12, 0.08, 0.1, 1); ctx.arc(185, -35, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(188, -38, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.55))); ctx.set_line_width(4)
    ctx.move_to(170, 10); ctx.curve_to(195, 22, 215, 15, 224, 2); ctx.stroke()
    ctx.set_source_rgba(1, 0.6, 0.7, 0.45); ctx.arc(165, 4, 10, 0, 2 * math.pi); ctx.fill()
    # near legs (front one regrows)
    for lx, grow in ((-75, 1.0), (75, leg_grow)):
        if grow <= 0.02: continue
        ctx.save(); ctx.translate(lx, 30); ctx.rotate(0.35 * math.sin(T * 3 + lx)); ctx.scale(grow, grow)
        ctx.set_source_rgba(*rgb(col)); _ellipse(ctx, 0, 22, 17, 36); ctx.fill()
        for f in (-12, -4, 4, 12): ctx.arc(f, 58, 5, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        if grow < 1: glow(ctx, x + 0, y, 0, col, 0)
    ctx.restore()

MANTIS = [(60, 170, 90), (40, 150, 160), (60, 110, 210), (130, 80, 190), (230, 120, 60), (240, 180, 60)]

def mantis_shrimp(ctx, x, y, s, T, punch=0.0):
    """Side view, facing right. punch 0..1 extends the club arm. (x, y) = body centre."""
    ctx.save(); ctx.translate(x, y + 4 * math.sin(T * 2)); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    # legs/swimmerets
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(7)
    for k in range(6):
        lx = -150 + k * 32; ctx.set_source_rgba(*rgb(MANTIS[4], 0.9))
        ctx.move_to(lx, 25); ctx.line_to(lx + 8 * math.sin(T * 6 + k), 58); ctx.stroke()
    # tail fan
    for k, ang in enumerate((-0.5, -0.15, 0.2, 0.55)):
        ctx.save(); ctx.translate(-215, 0); ctx.rotate(math.pi + ang); ctx.set_source_rgba(*rgb(MANTIS[(k + 2) % 6]))
        _ellipse(ctx, 40, 0, 45, 15); ctx.fill(); ctx.restore()
    # segmented body (rainbow)
    for k in range(7):
        sx = -190 + k * 50; c = MANTIS[k % 6]
        g = cairo.LinearGradient(0, -45, 0, 35); g.add_color_stop_rgba(0, *rgb(mul(c, 1.15))); g.add_color_stop_rgba(1, *rgb(mul(c, 0.75)))
        ctx.set_source(g); _ellipse(ctx, sx, 0, 34, 40 - abs(k - 4) * 3); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 0.18); ctx.set_line_width(3); ctx.move_to(sx + 28, -30); ctx.line_to(sx + 28, 30); ctx.stroke()
    # head + eye stalks
    ctx.set_source_rgba(*rgb(MANTIS[0])); _ellipse(ctx, 160, -10, 45, 34); ctx.fill()
    for ex, ph in ((185, 0), (170, 1.7)):
        ctx.set_source_rgba(*rgb(MANTIS[1])); ctx.set_line_width(9); ctx.move_to(ex - 10, -35); ctx.line_to(ex, -70 + 4 * math.sin(T * 2 + ph)); ctx.stroke()
        ctx.set_source_rgba(*rgb((90, 200, 120))); _ellipse(ctx, ex, -80 + 4 * math.sin(T * 2 + ph), 15, 10, 0.4); ctx.fill()
        ctx.set_source_rgba(0.1, 0.1, 0.12, 1); ctx.set_line_width(2.5); ctx.move_to(ex - 13, -80 + 4 * math.sin(T * 2 + ph)); ctx.line_to(ex + 13, -80 + 4 * math.sin(T * 2 + ph)); ctx.stroke()
    # antennae
    ctx.set_source_rgba(*rgb(MANTIS[5], 0.9)); ctx.set_line_width(3)
    for k in range(2):
        ctx.move_to(195, -20); ctx.curve_to(240, -60 - 20 * k, 270, -90 + 10 * math.sin(T * 3 + k), 300, -110 + 15 * k); ctx.stroke()
    # club arm: folded (punch 0) -> extended (punch 1)
    p = clamp(punch)
    sx, sy = 170, 20
    a1 = lerp(2.2, 0.15, p); a2 = lerp(-2.5, 0.0, p)
    ex, ey = sx + 70 * math.cos(a1), sy + 70 * math.sin(a1)
    cx, cy = ex + 60 * math.cos(a1 + a2), ey + 60 * math.sin(a1 + a2)
    ctx.set_source_rgba(*rgb(MANTIS[4])); ctx.set_line_width(20); ctx.move_to(sx, sy); ctx.line_to(ex, ey); ctx.stroke()
    ctx.set_line_width(16); ctx.move_to(ex, ey); ctx.line_to(cx, cy); ctx.stroke()
    ctx.set_source_rgba(*rgb(MANTIS[5])); ctx.arc(cx, cy, 20, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    return (x + cx * s, y + cy * s)

def tardigrade(ctx, x, y, s, T, rot=0.0, col=(196, 178, 150)):
    """Chubby 'water bear', side view facing right, 4 visible stubby legs with claws."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    for k, lx in enumerate((-110, -40, 30, 95)):
        sw = 10 * math.sin(T * 4 + k * 1.3)
        ctx.set_source_rgba(*rgb(mul(col, 0.8))); _ellipse(ctx, lx + sw * 0.4, 55, 22, 30); ctx.fill()
        ctx.set_source_rgba(0.25, 0.2, 0.18, 1); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for c in (-8, 0, 8): ctx.move_to(lx + sw * 0.4 + c, 80); ctx.line_to(lx + sw * 0.4 + c + 5, 92); ctx.stroke()
    g = cairo.LinearGradient(0, -80, 0, 60); g.add_color_stop_rgba(0, *rgb(mul(col, 1.12))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.85)))
    ctx.set_source(g)
    for k, (bx, r) in enumerate(((-130, 52), (-70, 62), (-5, 66), (60, 62), (115, 50))):
        _ellipse(ctx, bx, -5, r, r * 1.05); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.12); ctx.set_line_width(3)
    for bx in (-100, -38, 28, 88): ctx.move_to(bx, -60); ctx.curve_to(bx - 6, -20, bx - 6, 20, bx, 45); ctx.stroke()
    ctx.set_source(g); _ellipse(ctx, 160, -10, 30, 26); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.7))); ctx.arc(188, -8, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.08, 1); ctx.arc(150, -22, 5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def jellyfish(ctx, x, y, s, T, a=1.0, shrink=0.0):
    """Translucent 'immortal jellyfish' (red stomach). shrink 0..1 curls it into a ball."""
    k = 1 - 0.65 * clamp(shrink)
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * 1.5)); ctx.scale(s * k, s * k)
    pulse = 1 + 0.06 * math.sin(T * 3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(18):
        tx = -95 + i * 11; L = (230 + 40 * math.sin(i)) * (1 - 0.8 * clamp(shrink))
        ctx.set_source_rgba(1, 0.95, 0.95, 0.55 * a); ctx.set_line_width(3)
        ctx.move_to(tx * pulse, 20)
        ctx.curve_to(tx + 25 * math.sin(T * 2 + i), 20 + L * 0.35, tx - 25 * math.sin(T * 2 + i + 1), 20 + L * 0.7, tx + 15 * math.sin(T * 2.4 + i), 20 + L)
        ctx.stroke()
    g = cairo.RadialGradient(0, -40, 10, 0, -20, 140)
    g.add_color_stop_rgba(0, 1, 0.85, 0.9, 0.55 * a); g.add_color_stop_rgba(1, 0.75, 0.85, 1, 0.18 * a)
    ctx.set_source(g)
    ctx.move_to(-115 * pulse, 20); ctx.curve_to(-120 * pulse, -150, 120 * pulse, -150, 115 * pulse, 20)
    ctx.curve_to(60, 35, -60, 35, -115 * pulse, 20); ctx.close_path(); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    glow(ctx, 0, -35, 70, (230, 40, 60), 0.5 * a)
    ctx.set_source_rgba(0.9, 0.15, 0.2, 0.95 * a); _ellipse(ctx, 0, -35, 32, 40); ctx.fill()
    ctx.restore()

def polyp(ctx, x, y, s, T, a=1.0):
    """Tiny polyp: a stalk on the seafloor with a crown of tentacles."""
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.95, 0.75, 0.8, a); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0); ctx.curve_to(10 * math.sin(T), -60, -10 * math.sin(T + 1), -110, 0, -150); ctx.stroke()
    ctx.set_source_rgba(0.9, 0.2, 0.3, a); _ellipse(ctx, 0, -160, 18, 22); ctx.fill()
    ctx.set_source_rgba(1, 0.92, 0.95, 0.9 * a); ctx.set_line_width(4)
    for i in range(10):
        ang = -math.pi / 2 + (i - 4.5) * 0.3 + 0.08 * math.sin(T * 2 + i)
        ctx.move_to(0, -175); ctx.line_to(55 * math.cos(ang), -175 + 55 * math.sin(ang)); ctx.stroke()
    ctx.restore()

def infinity(ctx, x, y, s, col, a=1.0, prog=1.0, width=16):
    """Animated lemniscate (draws itself as prog goes 0..1)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    n = max(2, int(120 * clamp(prog)))
    for i in range(n):
        th = 2 * math.pi * i / 120; d = 1 + math.sin(th) ** 2
        px, py = 100 * math.cos(th) / d, 100 * math.sin(th) * math.cos(th) / d
        (ctx.move_to if i == 0 else ctx.line_to)(px, py)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(width); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()

def stars(ctx, T, n=90, seed=21):
    r = random.Random(seed)
    for i in range(n):
        x, y, rad = r.uniform(0, W), r.uniform(0, H * 0.8), r.uniform(1, 3)
        ctx.set_source_rgba(1, 1, 1, 0.35 + 0.35 * math.sin(T * 2 + i)); ctx.arc(x, y, rad, 0, 2 * math.pi); ctx.fill()

def brain_icon(ctx, x, y, s, col, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.set_source_rgba(*rgb(col, a))
    for (bx, by, r) in ((-30, -10, 34), (5, -25, 34), (35, -5, 32), (-15, 18, 30), (25, 20, 28)): ctx.arc(bx, by, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.25 * a); ctx.set_line_width(4)
    ctx.move_to(0, -50); ctx.curve_to(-8, -20, 8, 10, 0, 45); ctx.stroke()
    ctx.restore()

def spine_icon(ctx, x, y, s, col, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.set_source_rgba(*rgb(col, a))
    for k in range(6): rrect(ctx, -22 + 3 * math.sin(k), -75 + k * 26, 44, 20, 7); ctx.fill()
    ctx.restore()

def eye_icon(ctx, x, y, s, openness, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(-70, 0); ctx.curve_to(-35, -45 * openness, 35, -45 * openness, 70, 0)
    ctx.curve_to(35, 45 * openness, -35, 45 * openness, -70, 0); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, a); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(4); ctx.stroke()
    if openness > 0.2:
        ctx.set_source_rgba(0.2, 0.45, 0.7, a); ctx.arc(0, 0, 24 * openness, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, a); ctx.arc(0, 0, 11 * openness, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def crack(ctx, x, y, s, prog, a=1.0, seed=4):
    """Glass pane with cracks spreading from the centre (prog 0..1)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.75, 0.9, 1, 0.12 * a); rrect(ctx, -170, -120, 340, 240, 10); ctx.fill()
    ctx.set_source_rgba(0.85, 0.95, 1, 0.6 * a); ctx.set_line_width(3); rrect(ctx, -170, -120, 340, 240, 10); ctx.stroke()
    r = random.Random(seed); ctx.set_line_width(2.5)
    for i in range(11):
        ang = i / 11 * 2 * math.pi + r.uniform(-0.2, 0.2); px, py = 0, 0; L = r.uniform(90, 190) * clamp(prog)
        ctx.move_to(0, 0)
        for k in range(4):
            ang += r.uniform(-0.4, 0.4); px += L / 4 * math.cos(ang); py += L / 4 * math.sin(ang) * 0.75; ctx.line_to(px, py)
        ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- ep04 animals: polar bear, seal (+ icons)
def mix(c1, c2, k): return tuple(int(a + (b - a) * clamp(k)) for a, b in zip(c1, c2))

BEAR = dict(top=(252, 252, 248), body=(238, 240, 236), shade=(204, 212, 224), far=(190, 198, 212), skin=(34, 34, 44))

def _bear_body(ctx):
    ctx.move_to(-205, -120)
    ctx.curve_to(-218, -228, -140, -270, -40, -262)
    ctx.curve_to(40, -258, 70, -284, 120, -270)
    ctx.curve_to(150, -260, 162, -240, 158, -222)
    ctx.curve_to(186, -190, 178, -116, 146, -88)
    ctx.curve_to(60, -66, -60, -68, -150, -80)
    ctx.curve_to(-192, -86, -204, -100, -205, -120)
    ctx.close_path()

def polar_bear(ctx, x, y, s, T, p=0.0, walk=1.0, fur=1.0, swim=0.0, sniff=0.0, gps=0.0, alpha=1.0, flip=False, pal=BEAR):
    """Side view, facing right (flip=True faces left). (x, y) = ground point under the body; ~560*s wide, ~290*s tall.
    p = walk-cycle phase (advance it with time), walk 0..1 = stride, fur 1 = white coat, 0 = black skin with see-through hairs,
    swim 0..1 = paddling pose (put the water line ~170*s above y), sniff 0..1 = nose up, gps 0..1 = tracking collar."""
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    if alpha < 1: ctx.push_group()
    k = 1 - fur
    top, body, sh = mix(pal["top"], pal["skin"], k), mix(pal["body"], pal["skin"], k), mix(pal["shade"], mul(pal["skin"], 0.8), k)
    far = mix(pal["far"], mul(pal["skin"], 0.7), k)
    ph = 2 * math.pi * p
    bob = 5 * walk * math.sin(2 * ph) * (1 - swim) + (1 - walk) * 2 * math.sin(T * 2) + swim * 6 * math.sin(T * 2.2)
    ctx.translate(0, bob)
    hips = dict(FL=(118, -125, 0.0, True), FR=(92, -128, 0.5, True), HL=(-138, -122, 0.5, False), HR=(-164, -126, 0.0, False))

    def leg_(key, col):
        hx, hy, off, front = hips[key]
        a = ph + off * 2 * math.pi
        fx = hx + 8 + 46 * walk * math.sin(a); fy = -max(0.0, math.cos(a)) * 24 * walk
        if swim > 0:
            sa = T * 5.0 + off * 2 * math.pi
            sfx = hx + 80 + 55 * math.cos(sa) if front else hx - 120 + 8 * math.sin(sa)
            sfy = hy + 80 + 40 * math.sin(sa) if front else hy + 30
            fx, fy = lerp(fx, sfx, swim), lerp(fy, sfy, swim)
        kx, ky = (hx + fx) / 2 + (10 if front else -14), (hy + fy) / 2
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(62)
        ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.line_to(fx, fy - 24); ctx.stroke()
        _ellipse(ctx, fx + 14, fy - 16, 42, 18); ctx.fill()
        ctx.set_source_rgba(0.12, 0.12, 0.15, 0.9); ctx.set_line_width(4)
        for c_ in (-8, 4, 16):
            ctx.move_to(fx + 46 + c_ * 0.2, fy - 22 + c_ * 0.5); ctx.line_to(fx + 58 + c_ * 0.2, fy - 14 + c_ * 0.5); ctx.stroke()

    for kk in ("FR", "HR"): leg_(kk, far)
    # tail
    ctx.set_source_rgba(*rgb(sh)); ctx.arc(-206, -176, 22, 0, 2 * math.pi); ctx.fill()
    # body
    _bear_body(ctx)
    g = cairo.LinearGradient(0, -270, 0, -70)
    g.add_color_stop_rgba(0, *rgb(top)); g.add_color_stop_rgba(0.6, *rgb(body)); g.add_color_stop_rgba(1, *rgb(sh))
    ctx.set_source(g); ctx.fill_preserve()
    if k > 0:
        ctx.set_source_rgba(1, 1, 1, 0.55 * k); ctx.set_line_width(12); ctx.stroke_preserve()
    ctx.new_path()
    # neck + head
    hx, hy = 262, -196 - 42 * sniff
    ctx.set_source(g)
    ctx.move_to(90, -262); ctx.curve_to(170, -262, 220, hy - 30, hx - 10, hy - 26)
    ctx.line_to(hx + 6, hy + 30); ctx.curve_to(210, hy + 50, 175, -120, 140, -96); ctx.close_path(); ctx.fill()
    if gps > 0:
        ctx.save(); ctx.translate(208, hy + 2 + 0.3 * (-196 - hy)); ctx.rotate(-0.35)
        ctx.set_source_rgba(0.95, 0.45, 0.2, gps); rrect(ctx, -11, -44, 22, 92, 9); ctx.fill()
        ctx.set_source_rgba(0.2, 0.22, 0.26, gps); rrect(ctx, -14, 30, 30, 30, 6); ctx.fill()
        ctx.restore()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.28 * sniff)
    ctx.set_source_rgba(*rgb(sh)); ctx.arc(-22, -34, 16, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(sh, 0.8))); ctx.arc(-22, -34, 8, 0, 2 * math.pi); ctx.fill()
    hg = cairo.LinearGradient(0, -40, 0, 40); hg.add_color_stop_rgba(0, *rgb(top)); hg.add_color_stop_rgba(1, *rgb(body))
    ctx.set_source(hg); _ellipse(ctx, 0, 0, 52, 40); ctx.fill()
    _ellipse(ctx, 50, 12, 46, 25); ctx.fill()
    ctx.set_source_rgba(0.07, 0.07, 0.09, 1); ctx.arc(92, 8, 13, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.arc(88, 3, 4, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.07, 0.07, 0.09, 1); ctx.arc(16, -10, 6.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(18, -12, 2.2, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.12, 0.7); ctx.set_line_width(3.5)
    ctx.move_to(60, 30); ctx.curve_to(72, 34, 84, 30, 90, 22); ctx.stroke()
    ctx.restore()
    for kk in ("FL", "HL"): leg_(kk, body)
    if alpha < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()

def bear_paw(ctx, x, y, s, a=1.0, papillae=0.0, T=0.0, pad=(40, 40, 50), furc=(240, 242, 240)):
    """Sole of a polar bear paw seen from below: furry rim, big pad, 5 toe pads, claws. papillae 0..1 shows the grip bumps."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.push_group()
    ctx.set_source_rgba(*rgb(furc)); _ellipse(ctx, 0, 20, 190, 200); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(furc, 0.86))); _ellipse(ctx, 0, 40, 170, 170); ctx.fill()
    ctx.set_source_rgba(0.12, 0.12, 0.14, 1); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    toes = [(-138, -60), (-80, -125), (0, -150), (80, -125), (138, -60)]
    for (tx, ty) in toes:
        d = math.atan2(ty + 20, tx); ctx.move_to(tx + 34 * math.cos(d), ty + 34 * math.sin(d)); ctx.line_to(tx + 54 * math.cos(d), ty + 54 * math.sin(d)); ctx.stroke()
    ctx.set_source_rgba(*rgb(pad))
    for (tx, ty) in toes: _ellipse(ctx, tx, ty, 36, 32); ctx.fill()
    ctx.move_to(-110, 40); ctx.curve_to(-120, -40, 120, -40, 110, 40); ctx.curve_to(100, 120, -100, 120, -110, 40); ctx.close_path(); ctx.fill()
    if papillae > 0:
        r = random.Random(9)
        for i in range(int(90 * papillae)):
            px, py = r.uniform(-100, 100), r.uniform(-15, 100)
            if (px / 108) ** 2 + ((py - 40) / 75) ** 2 > 1: continue
            ctx.set_source_rgba(0.42, 0.42, 0.5, 1); ctx.arc(px, py, 5.5, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.25); ctx.arc(px - 1.5, py - 1.5, 2, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def seal(ctx, x, y, s, T, a=1.0, col=(150, 160, 172), flip=False):
    """Ringed-seal style seal lying on its belly, facing right. (x, y) = belly bottom centre, ~300*s wide."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    br = 0.03 * math.sin(T * 2)
    g = cairo.LinearGradient(0, -90, 0, 0); g.add_color_stop_rgba(0, *rgb(mul(col, 0.8))); g.add_color_stop_rgba(1, *rgb(mix(col, (230, 230, 236), 0.5)))
    ctx.set_source(g)
    ctx.move_to(-150, -10); ctx.curve_to(-120, -60, -20, -90 * (1 + br), 70, -80); ctx.curve_to(130, -74, 150, -40, 140, -10)
    ctx.curve_to(60, 4, -60, 4, -150, -10); ctx.close_path(); ctx.fill()
    ctx.move_to(-150, -10); ctx.line_to(-200, -40); ctx.line_to(-196, 4); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.62)))
    r = random.Random(4)
    for i in range(14): _ellipse(ctx, r.uniform(-110, 80), r.uniform(-60, -25), 7, 4); ctx.fill()
    _ellipse(ctx, 40, -6, 28, 10, 0.4); ctx.fill()
    ctx.set_source_rgba(0.08, 0.08, 0.1, 1); ctx.arc(110, -56, 8, 0, 2 * math.pi); ctx.fill(); ctx.arc(142, -40, 5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(112, -58, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def person_icon(ctx, x, y, s, col, a=1.0):
    """Simple standing person pictogram, feet at (x, y), ~170*s tall."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.set_source_rgba(*rgb(col, a))
    ctx.arc(0, -150, 22, 0, 2 * math.pi); ctx.fill()
    rrect(ctx, -30, -122, 60, 74, 22); ctx.fill()
    rrect(ctx, -26, -60, 22, 60, 10); ctx.fill(); rrect(ctx, 4, -60, 22, 60, 10); ctx.fill()
    ctx.restore()

def snow_ground(ctx, y, T, a=1.0):
    """Ice/snow floor from y down, with a soft highlight line."""
    g = cairo.LinearGradient(0, y, 0, y + 420); g.add_color_stop_rgba(0, 0.86, 0.92, 1, 0.9 * a); g.add_color_stop_rgba(1, 0.55, 0.68, 0.85, 0.0)
    ctx.set_source(g); ctx.rectangle(0, y, W, 420); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8 * a); ctx.set_line_width(4); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()

def water(ctx, y, T, a=1.0, col=(40, 120, 190)):
    """Sea water from y down with a moving wave line; draw it OVER a swimming animal."""
    ctx.move_to(0, y)
    for i in range(0, W + 21, 20): ctx.line_to(i, y + 10 * math.sin(i * 0.018 + T * 2.6) + 5 * math.sin(i * 0.05 - T * 3.1))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    g = cairo.LinearGradient(0, y, 0, y + 500); g.add_color_stop_rgba(0, *rgb(col, 0.72 * a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.4), 0.95 * a))
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.55 * a); ctx.set_line_width(4)
    ctx.move_to(0, y)
    for i in range(0, W + 21, 20): ctx.line_to(i, y + 10 * math.sin(i * 0.018 + T * 2.6) + 5 * math.sin(i * 0.05 - T * 3.1))
    ctx.stroke()

def snowflake(ctx, x, y, r, a=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(max(1.5, r / 6)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        ctx.move_to(0, 0); ctx.line_to(0, -r); ctx.move_to(0, -r * 0.6); ctx.line_to(r * 0.25, -r * 0.8); ctx.move_to(0, -r * 0.6); ctx.line_to(-r * 0.25, -r * 0.8); ctx.stroke()
        ctx.rotate(math.pi / 3)
    ctx.restore()

# ---------------------------------------------------------------- ep05 animals: tortoise, bowhead whale, Greenland shark, clam, glass sponge (+ icons)
def tortoise(ctx, x, y, s, T, p=0.0, walk=1.0, alpha=1.0, flip=False, shell=(150, 120, 70), skin=(150, 140, 110)):
    """Giant tortoise, side view facing right. (x, y) = ground point under the shell; ~520*s wide, ~300*s tall.
    p = walk phase (advance slowly with time), walk 0..1 = leg motion."""
    if alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    sw = math.sin(p * 2 * math.pi) * walk
    # legs (back pair darker)
    for k, (lx, ph, dark) in enumerate(((-120, 0.0, 0.8), (110, 0.5, 0.8), (-90, 0.5, 1.0), (140, 0.0, 1.0))):
        o = math.sin((p + ph) * 2 * math.pi) * walk
        lift = max(0, math.cos((p + ph) * 2 * math.pi)) * 14 * walk
        ctx.set_source_rgba(*rgb(mul(skin, 0.85 * dark)))
        rrect(ctx, lx - 34 + o * 16, -95 - lift, 68, 95, 26); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(skin, 0.6 * dark)))
        for c in (-20, 0, 20): ctx.arc(lx + c + o * 16, -6 - lift, 7, 0, 2 * math.pi); ctx.fill()
    # neck + head
    hy = -150 + 6 * math.sin(T * 1.3); hx = 255 + 8 * sw
    g = cairo.LinearGradient(0, hy - 50, 0, hy + 40); g.add_color_stop_rgba(0, *rgb(mul(skin, 1.08))); g.add_color_stop_rgba(1, *rgb(mul(skin, 0.8)))
    ctx.set_source(g)
    ctx.move_to(150, -170); ctx.curve_to(190, -200, hx - 30, hy - 40, hx, hy - 30)
    ctx.curve_to(hx + 40, hy - 26, hx + 62, hy, hx + 56, hy + 16)
    ctx.curve_to(hx + 40, hy + 34, hx - 10, hy + 30, hx - 40, hy + 26)
    ctx.curve_to(190, -100, 170, -100, 150, -110); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.18); ctx.set_line_width(3)
    for c in (0, 18, 36): ctx.move_to(185 + c, -165 + c * 0.3); ctx.curve_to(178 + c, -140, 182 + c, -125, 190 + c, -112); ctx.stroke()
    ctx.set_source_rgba(0.05, 0.05, 0.06, 1); ctx.arc(hx + 18, hy - 8, 7, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(hx + 20, hy - 10, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.set_line_width(3); ctx.move_to(hx + 54, hy + 12); ctx.curve_to(hx + 40, hy + 16, hx + 25, hy + 14, hx + 12, hy + 10); ctx.stroke()
    # tail
    ctx.set_source_rgba(*rgb(mul(skin, 0.8))); ctx.move_to(-205, -90); ctx.line_to(-250, -70); ctx.line_to(-200, -70); ctx.close_path(); ctx.fill()
    # shell dome
    def dome():
        ctx.move_to(-225, -80); ctx.curve_to(-225, -250, -120, -315, 0, -315); ctx.curve_to(120, -315, 210, -250, 215, -80); ctx.close_path()
    g = cairo.LinearGradient(0, -315, 0, -80); g.add_color_stop_rgba(0, *rgb(mul(shell, 1.25))); g.add_color_stop_rgba(1, *rgb(mul(shell, 0.75)))
    dome(); ctx.set_source(g); ctx.fill()
    ctx.save(); dome(); ctx.clip()
    ctx.set_source_rgba(*rgb(mul(shell, 0.55))); ctx.set_line_width(6)
    for (cx, cy, rx, ry) in ((-130, -170, 70, 62), (0, -215, 80, 72), (128, -170, 70, 62), (-60, -280, 60, 40), (62, -280, 60, 40)):
        _ellipse(ctx, cx, cy, rx, ry); ctx.stroke()
        _ellipse(ctx, cx, cy, rx * 0.55, ry * 0.55); ctx.set_source_rgba(*rgb(mul(shell, 0.7), 0.5)); ctx.stroke(); ctx.set_source_rgba(*rgb(mul(shell, 0.55)))
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.16); _ellipse(ctx, -40, -265, 110, 30, -0.15); ctx.fill()
    rrect(ctx, -235, -98, 460, 30, 15); ctx.set_source_rgba(*rgb(mul(shell, 0.62))); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def bowhead(ctx, x, y, s, T, a=1.0, flip=False, col=(46, 54, 70), harpoon=0.0):
    """Bowhead whale swimming, facing right. (x, y) = body centre; ~900*s long. Huge bowed head, white chin.
    harpoon 0..1 shows a small old harpoon point stuck near the shoulder (with a glow)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * 0.9)); ctx.scale(-s if flip else s, s); ctx.rotate(0.03 * math.sin(T * 0.9)); ctx.push_group()
    f = math.sin(T * 1.8)
    # tail stock + flukes
    ctx.set_source_rgba(*rgb(mul(col, 0.85)))
    ctx.move_to(-200, -40); ctx.curve_to(-320, -30, -380, -10 + 20 * f, -420, 0 + 30 * f); ctx.line_to(-420, 20 + 30 * f)
    ctx.curve_to(-380, 40 + 15 * f, -300, 60, -200, 60); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(-430, 10 + 30 * f); ctx.rotate(0.25 * f)
    ctx.move_to(0, 0); ctx.curve_to(-20, -60, -60, -110, -40, -130); ctx.curve_to(-20, -90, 10, -40, 20, 0)
    ctx.curve_to(10, 40, -20, 90, -40, 130); ctx.curve_to(-60, 110, -20, 60, 0, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    # body
    g = cairo.LinearGradient(0, -170, 0, 150); g.add_color_stop_rgba(0, *rgb(mul(col, 1.25))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.75)))
    ctx.set_source(g)
    ctx.move_to(-220, -50); ctx.curve_to(-120, -150, 120, -175, 260, -150)
    ctx.curve_to(380, -130, 470, -70, 480, 0)           # bowed rostrum
    ctx.curve_to(470, 60, 380, 130, 220, 140)
    ctx.curve_to(60, 150, -120, 120, -220, 60); ctx.close_path(); ctx.fill()
    # bow-shaped mouth line
    ctx.set_source_rgba(0.05, 0.06, 0.09, 0.9); ctx.set_line_width(7)
    ctx.move_to(475, 10); ctx.curve_to(420, 0, 320, -70, 190, 40); ctx.stroke()
    # white chin patch with dots
    ctx.set_source_rgba(0.95, 0.96, 0.98, 1)
    ctx.move_to(440, 50); ctx.curve_to(400, 110, 300, 135, 240, 132); ctx.curve_to(250, 100, 330, 50, 440, 50); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(col)); r = random.Random(3)
    for _ in range(14): ctx.arc(r.uniform(290, 420), r.uniform(80, 120), r.uniform(3, 6), 0, 2 * math.pi); ctx.fill()
    # eye + flipper
    ctx.set_source_rgba(0.02, 0.02, 0.04, 1); ctx.arc(205, 55, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(207, 53, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.8)))
    ctx.save(); ctx.translate(120, 110); ctx.rotate(0.5 + 0.15 * math.sin(T * 1.5)); _ellipse(ctx, 0, 40, 30, 70); ctx.fill(); ctx.restore()
    # blowholes bump + highlight
    ctx.set_source_rgba(1, 1, 1, 0.12); _ellipse(ctx, 60, -120, 220, 22, -0.05); ctx.fill()
    if harpoon > 0:
        glow(ctx, 20, -110, 120, (255, 200, 120), 0.6 * harpoon)
        ctx.set_source_rgba(0.75, 0.75, 0.8, harpoon); ctx.move_to(20, -110); ctx.line_to(70, -170); ctx.line_to(56, -112); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(0.5, 0.35, 0.2, harpoon); ctx.set_line_width(8); ctx.move_to(62, -150); ctx.line_to(90, -200); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def gl_shark(ctx, x, y, s, T, a=1.0, flip=False, col=(96, 100, 104)):
    """Greenland shark: stubby grey-brown body, small fins, tiny dark eye. Facing right; (x, y) = body centre; ~760*s long."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 8 * math.sin(T * 0.7)); ctx.scale(-s if flip else s, s); ctx.push_group()
    f = math.sin(T * 1.6)
    ctx.set_source_rgba(*rgb(mul(col, 0.78)))
    # tail (heterocercal)
    ctx.save(); ctx.translate(-330, -10); ctx.rotate(0.12 * f)
    ctx.move_to(20, -20); ctx.curve_to(-40, -50, -80, -100, -95, -120); ctx.curve_to(-85, -60, -70, -10, -60, 10)
    ctx.curve_to(-75, 40, -85, 60, -90, 70); ctx.curve_to(-50, 50, -10, 30, 20, 25); ctx.close_path(); ctx.fill(); ctx.restore()
    # body
    g = cairo.LinearGradient(0, -110, 0, 100); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15))); g.add_color_stop_rgba(0.6, *rgb(col)); g.add_color_stop_rgba(1, *rgb(mul(col, 1.35)))
    ctx.set_source(g)
    ctx.move_to(-330, -15); ctx.curve_to(-200, -90, 100, -120, 280, -70)
    ctx.curve_to(360, -50, 400, -10, 395, 15); ctx.curve_to(385, 50, 320, 80, 240, 85)
    ctx.curve_to(60, 100, -200, 60, -330, 20); ctx.close_path(); ctx.fill()
    # fins
    ctx.set_source_rgba(*rgb(mul(col, 0.8)))
    for (fx, fy, d) in ((0, -100, -1), (-170, -60, -1)):
        ctx.move_to(fx - 50, fy + 12); ctx.curve_to(fx - 20, fy - 30 * 1.0, fx + 10, fy - 50, fx + 30, fy - 45); ctx.curve_to(fx + 20, fy - 10, fx + 30, fy + 5, fx + 40, fy + 14); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(170, 70); ctx.rotate(0.6 + 0.12 * f); ctx.move_to(0, 0); ctx.curve_to(-20, 40, -50, 80, -80, 90); ctx.curve_to(-40, 50, -20, 20, -30, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    # gills, mouth, eye
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.set_line_width(4)
    for gx in (200, 222, 244, 266): ctx.move_to(gx, -20); ctx.curve_to(gx - 6, 0, gx - 6, 20, gx, 40); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, 0.5); ctx.set_line_width(5); ctx.move_to(385, 35); ctx.curve_to(360, 50, 330, 52, 310, 48); ctx.stroke()
    ctx.set_source_rgba(0.04, 0.05, 0.08, 1); ctx.arc(335, -20, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.75, 0.85, 1, 0.8); ctx.arc(337, -22, 3, 0, 2 * math.pi); ctx.fill()
    # speckles
    r = random.Random(9); ctx.set_source_rgba(0, 0, 0, 0.1)
    for _ in range(40): ctx.arc(r.uniform(-280, 300), r.uniform(-60, 20), r.uniform(3, 7), 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def clam(ctx, x, y, s, T, a=1.0, rings=1.0, glow_rings=0.0, col=(120, 92, 70)):
    """Ocean quahog shell seen from the side (rounded, umbo top-left). (x, y) = centre; ~300*s wide.
    rings 0..1 draws growth rings from the hinge outward; glow_rings 0..1 makes them gold."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.push_group()
    def outline(k=1.0):
        ctx.save(); ctx.translate(-60 * (1 - k), -110 * (1 - k)); ctx.scale(k, k)
        ctx.move_to(-60, -110); ctx.curve_to(-120, -110, -160, -50, -155, 10); ctx.curve_to(-150, 80, -60, 115, 20, 112)
        ctx.curve_to(110, 108, 160, 60, 155, 0); ctx.curve_to(150, -60, 60, -100, -10, -100); ctx.curve_to(-30, -120, -50, -125, -60, -110)
        ctx.close_path(); ctx.restore()
    g = cairo.RadialGradient(-60, -100, 10, -20, 0, 200); g.add_color_stop_rgba(0, *rgb(mul(col, 1.5))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.7)))
    outline(); ctx.set_source(g); ctx.fill()
    n = 26; shown = int(n * clamp(rings))
    ctx.set_line_width(2.4)
    for i in range(1, shown + 1):
        k = i / n
        gc = mix((40, 26, 18), (255, 200, 90), glow_rings)
        ctx.set_source_rgba(*rgb(gc, 0.35 + 0.45 * glow_rings)); outline(k); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(col, 0.45))); ctx.set_line_width(5); outline(); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.18); _ellipse(ctx, -50, -40, 50, 22, -0.6); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def glass_sponge(ctx, x, y, s, T, a=1.0, grow=1.0, layers=0.0):
    """Deep-sea glass sponge (Monorhaphis-like): a tall glowing glass stalk anchored in the floor with a sponge body around it.
    (x, y) = point where the stalk meets the seafloor; ~ 720*s tall at grow=1. layers 0..1 shows growth layers in a cut-away."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.push_group()
    Hh = 720 * clamp(grow); sway = 8 * math.sin(T * 0.8)
    glow(ctx, sway * 0.5, -Hh * 0.5, 260, (160, 230, 255), 0.35)
    # stalk (the giant spicule)
    g = cairo.LinearGradient(-14, 0, 14, 0); g.add_color_stop_rgba(0, 0.7, 0.9, 1, 0.5); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.95); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0.5)
    ctx.set_source(g); ctx.move_to(-12, 30); ctx.curve_to(-12, -Hh * 0.5, -6 + sway, -Hh * 0.8, -4 + sway, -Hh); ctx.line_to(4 + sway, -Hh)
    ctx.curve_to(6 + sway, -Hh * 0.8, 12, -Hh * 0.5, 12, 30); ctx.close_path(); ctx.fill()
    # sponge body wrapped around the lower stalk
    bh = min(Hh, 300)
    if bh > 20:
        ctx.move_to(-20, -40); ctx.curve_to(-95, -bh * 0.4, -80, -bh * 0.9, -25, -bh); ctx.line_to(25, -bh)
        ctx.curve_to(80, -bh * 0.9, 95, -bh * 0.4, 20, -40); ctx.close_path()
        gb = cairo.LinearGradient(-90, 0, 90, 0); gb.add_color_stop_rgba(0, 0.75, 0.9, 1, 0.25); gb.add_color_stop_rgba(0.5, 0.9, 0.97, 1, 0.45); gb.add_color_stop_rgba(1, 0.75, 0.9, 1, 0.25)
        ctx.set_source(gb); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(2.5); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.3); ctx.set_line_width(1.5)
        for i in range(1, 9):
            yy = -40 - (bh - 40) * i / 9; ww = 20 + 60 * math.sin(math.pi * i / 9.5)
            ctx.move_to(-ww, yy); ctx.line_to(ww, yy - 15); ctx.move_to(-ww, yy - 15); ctx.line_to(ww, yy); ctx.stroke()
    # growth layers (cut-away rings)
    if layers > 0:
        cy = -Hh * 0.55
        for i in range(int(12 * layers)):
            ctx.set_source_rgba(1, 0.85, 0.45, 0.8 - i * 0.05); ctx.set_line_width(2.5); ctx.arc(140, cy, 14 + i * 8, 0, 2 * math.pi); ctx.stroke()
        ctx.set_source_rgba(1, 0.85, 0.45, 0.7); ctx.set_line_width(2); ctx.move_to(14 + sway, cy); ctx.line_to(140 - 14 - 12 * 8 * layers + 8, cy); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def pyramid_icon(ctx, x, y, s, a=1.0, col=(232, 190, 110)):
    """Pyramid of Giza pictogram, base centre at (x, y), ~300*s wide."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(-150, 0); ctx.line_to(0, -170); ctx.line_to(30, 0); ctx.close_path(); ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.move_to(30, 0); ctx.line_to(0, -170); ctx.line_to(150, 0); ctx.close_path(); ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.12 * a); ctx.set_line_width(2)
    for k in range(1, 6):
        yy = -170 * k / 6; ctx.move_to(-150 * (1 - k / 6), yy); ctx.line_to(150 * (1 - k / 6), yy); ctx.stroke()
    ctx.restore()

def harpoon_icon(ctx, x, y, s, a=1.0, ang=0.0):
    """Old harpoon / bomb-lance point pictogram, tip at (x, y) pointing right (rotate with ang)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.55, 0.38, 0.22, a); rrect(ctx, -320, -9, 230, 18, 9); ctx.fill()
    g = cairo.LinearGradient(0, -40, 0, 40); g.add_color_stop_rgba(0, 0.9, 0.9, 0.95, a); g.add_color_stop_rgba(1, 0.55, 0.55, 0.62, a)
    ctx.set_source(g); ctx.move_to(0, 0); ctx.line_to(-80, -34); ctx.line_to(-62, 0); ctx.line_to(-80, 34); ctx.close_path(); ctx.fill()
    rrect(ctx, -110, -14, 56, 28, 8); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- ep06 pangolin (+ ant, stone, termite mound)
PANGO = dict(scale=(176, 126, 78), edge=(104, 70, 40), hi=(222, 178, 120), skin=(222, 186, 156), skin_d=(186, 146, 116),
             far=(132, 92, 56), claw=(60, 44, 32), tongue=(236, 112, 132))

def _pg_scale(ctx, x, y, r, rot, pal, a, shade=1.0):
    """One overlapping scale, rounded free edge pointing toward -x (the tail) after rotation."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.move_to(r * 0.55, -r); ctx.curve_to(-r * 0.4, -r * 1.05, -r * 1.15, -r * 0.45, -r * 1.1, 0)
    ctx.curve_to(-r * 1.15, r * 0.45, -r * 0.4, r * 1.05, r * 0.55, r); ctx.close_path()
    g = cairo.LinearGradient(-r, 0, r * 0.5, 0)
    g.add_color_stop_rgba(0, *rgb(mul(pal["hi"], shade), a)); g.add_color_stop_rgba(1, *rgb(mul(pal["scale"], shade * 0.92), a))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(*rgb(pal["edge"], 0.9 * a)); ctx.set_line_width(max(1.5, r * 0.09)); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["edge"], 0.35 * a)); ctx.set_line_width(max(1.0, r * 0.05))
    ctx.move_to(-r * 0.7, 0); ctx.line_to(r * 0.3, 0); ctx.stroke()
    ctx.restore()

def _pg_body_path(ctx, br):
    ctx.move_to(-175, -22)
    ctx.curve_to(-200, -120, -110, -200 - 8 * br, -10, -198 - 8 * br)
    ctx.curve_to(90, -196 - 6 * br, 150, -150, 168, -112)
    ctx.line_to(160, -48)
    ctx.curve_to(90, -20, -60, -10, -175, -22); ctx.close_path()

def _pg_tail_path(ctx, sw):
    ctx.move_to(-150, -150)
    ctx.curve_to(-260, -150, -360, -90 + sw * 10, -430, -14 + sw * 6)
    ctx.curve_to(-440, 0, -425, 6, -405, 2)
    ctx.curve_to(-330, -10, -250, -16, -160, -24); ctx.close_path()

def _pg_leg(ctx, hx, hy, ang, s_len, pal, a, front, far=False):
    col = pal["far"] if far else pal["scale"]
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -24, -10, 48, s_len, 22); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["edge"], 0.5 * a)); ctx.set_line_width(2.5); rrect(ctx, -24, -10, 48, s_len, 22); ctx.stroke()
    # foot + claws (front claws are long, for digging)
    ctx.set_source_rgba(*rgb(pal["skin_d"] if far else pal["skin"], a)); _ellipse(ctx, 6, s_len - 6, 30, 16); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["claw"], a)); ctx.set_line_width(7 if front else 5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    L = 46 if front else 22
    for k in range(3):
        ox = 2 + k * 12
        ctx.move_to(ox, s_len - 2); ctx.curve_to(ox + L * 0.5, s_len, ox + L * 0.85, s_len + 4, ox + L, s_len + 10); ctx.stroke()
    ctx.restore()

def pangolin(ctx, x, y, s, T, p=0.0, walk=1.0, tongue=0.0, alpha=1.0, flip=False, pal=PANGO, sniff=0.0, xray=0.0, tongue_in=0.0):
    """Ground pangolin, side view facing right. (x, y) = ground under the body. p = walk phase (cycles), walk 0..1.
    tongue 0..1 = tongue sticking out (up to ~1.7x body length). xray 0..1 = see-through body showing ribs, hip and the
    tongue's root near the pelvis (tongue_in 0..1 draws that inner tongue)."""
    if alpha <= 0: return
    ctx.push_group()
    ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    br = math.sin(T * 2.2)
    ph = 2 * math.pi * p
    bob = -4 * abs(math.sin(ph)) * walk
    sw = math.sin(T * 1.6) * 0.6 + math.sin(ph) * 0.4 * walk
    ctx.translate(0, bob)
    # far legs
    _pg_leg(ctx, 110, -70, -0.45 * math.sin(ph + math.pi) * walk, 74, pal, 1, True, far=True)
    _pg_leg(ctx, -120, -70, -0.45 * math.sin(ph) * walk, 74, pal, 1, False, far=True)
    # tail
    ctx.save(); _pg_tail_path(ctx, sw); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["scale"])); ctx.paint()
    for i in range(12):
        u = i / 11
        tx = lerp(-410, -170, u); r = lerp(14, 30, u)
        ty_top = lerp(-12, -146, u ** 1.2) + sw * 8 * (1 - u)
        ty_bot = lerp(0, -26, u)
        rows = max(1, int((ty_bot - ty_top) / (r * 1.4)) + 1)
        for j in range(rows):
            ty = lerp(ty_top + r * 0.6, ty_bot - r * 0.2, j / max(1, rows - 1)) if rows > 1 else (ty_top + ty_bot) / 2
            _pg_scale(ctx, tx + (j % 2) * r * 0.5, ty, r, 0.25 * (1 - u), pal, 1, shade=1.0 - 0.15 * j / max(1, rows))
    ctx.restore()
    # head (behind the body's front scales)
    hx, hy = 150, -80 - 20 * sniff
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(0.12 - 0.12 * sniff + 0.03 * math.sin(T * 3))
    g = cairo.LinearGradient(0, -50, 0, 40); g.add_color_stop_rgba(0, *rgb(pal["skin"])); g.add_color_stop_rgba(1, *rgb(pal["skin_d"]))
    ctx.move_to(-10, -52); ctx.curve_to(60, -56, 120, -26, 150, 2); ctx.curve_to(156, 8, 152, 14, 144, 14)
    ctx.curve_to(100, 22, 40, 44, -10, 40); ctx.close_path(); ctx.set_source(g); ctx.fill()
    # little head scales
    for k in range(3):
        _pg_scale(ctx, 8 + k * 28, -40 + k * 6, 18 - k * 3, 0.15, pal, 1)
    # ear + eye
    ctx.set_source_rgba(*rgb(pal["skin_d"])); _ellipse(ctx, 10, -18, 9, 12); ctx.fill()
    ctx.set_source_rgba(0.08, 0.06, 0.05, 1); ctx.arc(62, -16, 8.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(65, -19, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.25, 0.16, 0.14, 1); ctx.arc(146, 6, 4, 0, 2 * math.pi); ctx.fill()
    if tongue > 0:
        L = 560 * tongue
        ctx.set_source_rgba(*rgb(pal["tongue"])); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(9)
        ctx.move_to(146, 10)
        n = 24
        for i in range(1, n + 1):
            u = i / n
            ctx.line_to(146 + L * u, 10 + 30 * u * u * tongue + 10 * math.sin(u * 7 - T * 9) * u)
        ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(3); ctx.move_to(150, 8); ctx.line_to(146 + L * 0.5, 6 + 8 * tongue); ctx.stroke()
    ctx.restore()
    # body scales
    ctx.save(); _pg_body_path(ctx, br); ctx.clip()
    g = cairo.LinearGradient(0, -200, 0, -10); g.add_color_stop_rgba(0, *rgb(pal["scale"])); g.add_color_stop_rgba(1, *rgb(mul(pal["scale"], 0.7)))
    ctx.set_source(g); ctx.paint()
    cols = list(range(-205, 190, 36))
    for ci, cx_ in enumerate(cols):
        for rj in range(8):
            cy_ = -214 + rj * 30 + (ci % 2) * 15
            sh = 1.0 - 0.28 * (rj / 7)
            _pg_scale(ctx, cx_, cy_, 25, 0.10 - 0.05 * rj + 0.0, pal, 1, shade=sh)
    # belly skin strip
    ctx.set_source_rgba(*rgb(pal["skin_d"], 0.9)); ctx.move_to(-175, -22); ctx.curve_to(-60, -6, 90, -18, 162, -46); ctx.line_to(162, -30); ctx.curve_to(90, 0, -60, 6, -175, -10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 0.92, 0.75, 0.3); ctx.set_line_width(6)
    ctx.move_to(-170, -150); ctx.curve_to(-120, -196, -60, -202, -10, -196); ctx.stroke()
    ctx.restore()
    # near legs
    _pg_leg(ctx, -110, -60, -0.45 * math.sin(ph + math.pi) * walk, 70, pal, 1, False)
    _pg_leg(ctx, 120, -60, -0.45 * math.sin(ph) * walk, 70, pal, 1, True)
    if xray > 0:
        ctx.set_source_rgba(0.05, 0.1, 0.2, 0.72 * xray); _pg_body_path(ctx, br); ctx.fill()
        ctx.set_source_rgba(0.7, 0.9, 1, 0.8 * xray); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-150, -150); ctx.curve_to(-60, -170, 60, -165, 150, -110); ctx.stroke()   # spine
        for k in range(8):   # ribs
            rx = -30 + k * 22
            ctx.move_to(rx, -164 + abs(k - 4) * 2); ctx.curve_to(rx - 26, -120, rx - 18, -70, rx - 4, -50); ctx.stroke()
        ctx.set_line_width(7); _ellipse(ctx, -125, -110, 34, 26, 0.4); ctx.stroke()   # pelvis
        if tongue_in > 0:
            ctx.set_source_rgba(*rgb(pal["tongue"], xray)); ctx.set_line_width(12)
            pts = [(-118, -96), (-60, -70), (20, -62), (90, -70), (150, -58), (290, -64)]
            n = len(pts) - 1; m = tongue_in * n
            ctx.move_to(*pts[0])
            for i in range(1, n + 1):
                if i <= m: ctx.line_to(*pts[i])
                else:
                    f = m - (i - 1)
                    if f > 0: ctx.line_to(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f))
                    break
            ctx.stroke()
            glow(ctx, -118, -96, 60, pal["tongue"], 0.6 * xray * (0.7 + 0.3 * math.sin(T * 5)))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(alpha))

def pangolin_ball(ctx, x, y, s, T, roll=0.0, alpha=1.0, pal=PANGO, squash=0.0):
    """Pangolin rolled into a tight ball. (x, y) = ground under it; radius 150*s. roll = rotation (rad)."""
    if alpha <= 0: return
    ctx.push_group()
    R = 150
    ctx.translate(x, y); ctx.scale(s * (1 + 0.08 * squash), s * (1 - 0.08 * squash)); ctx.translate(0, -R)
    ctx.rotate(roll)
    ctx.save(); ctx.arc(0, 0, R, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgba(*rgb(mul(pal["scale"], 0.75))); ctx.paint()
    for ri, (rr, sz, n) in enumerate(((132, 30, 16), (100, 27, 13), (70, 24, 10), (42, 20, 6))):
        for k in range(n):
            an = k / n * 2 * math.pi + ri * 0.3
            _pg_scale(ctx, rr * math.cos(an), rr * math.sin(an), sz, an + math.pi / 2, pal, 1, shade=1.0 - 0.06 * ri)
    # tail wrapped over the front
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(10):
        an = -2.4 + k * 0.32
        rr = 120 - k * 6
        _pg_scale(ctx, rr * math.cos(an), rr * math.sin(an), 26 - k * 1.2, an + math.pi / 2, pal, 1, shade=1.12)
    ctx.restore()
    ctx.rotate(-roll)
    g = cairo.RadialGradient(-50, -60, 20, 0, 0, R)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.18); g.add_color_stop_rgba(0.6, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.set_source(g); ctx.arc(0, 0, R, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(alpha))

def ant(ctx, x, y, s, T, a=1.0, col=(40, 26, 20), rot=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(2.2); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in (-1, 0, 1):
        sw_ = 0.4 * math.sin(T * 14 + k * 2)
        ctx.move_to(k * 7, 0); ctx.line_to(k * 7 + 8 * math.sin(sw_), -12); ctx.stroke()
        ctx.move_to(k * 7, 0); ctx.line_to(k * 7 - 8 * math.sin(sw_), 12); ctx.stroke()
    _ellipse(ctx, -14, 0, 10, 7); ctx.fill(); _ellipse(ctx, 0, 0, 6, 5); ctx.fill(); _ellipse(ctx, 12, 0, 7, 6); ctx.fill()
    ctx.move_to(17, -3); ctx.line_to(24, -10); ctx.move_to(17, 3); ctx.line_to(24, 10); ctx.stroke()
    ctx.restore()

def stone(ctx, x, y, r, a=1.0, seed=1, col=(140, 136, 130)):
    if a <= 0: return
    rr = random.Random(seed)
    pts = [(r * rr.uniform(0.75, 1.1) * math.cos(k / 8 * 2 * math.pi), r * rr.uniform(0.7, 1.0) * math.sin(k / 8 * 2 * math.pi)) for k in range(8)]
    ctx.move_to(x + pts[0][0], y + pts[0][1])
    for px, py in pts[1:]: ctx.line_to(x + px, y + py)
    ctx.close_path()
    g = cairo.LinearGradient(x - r, y - r, x + r, y + r); g.add_color_stop_rgba(0, *rgb(mul(col, 1.25), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.7), a))
    ctx.set_source(g); ctx.fill()

def termite_mound(ctx, x, y, s, a=1.0, col=(176, 112, 70), broken=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    g = cairo.LinearGradient(0, -420, 0, 0); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.75), a))
    ctx.set_source(g)
    ctx.move_to(-170, 0); ctx.curve_to(-150, -140, -120, -200, -90, -260); ctx.curve_to(-70, -330, -40, -420, 0, -430)
    ctx.curve_to(40, -400, 60, -320, 80, -250); ctx.curve_to(110, -180, 150, -100, 170, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.6), 0.6 * a)); ctx.set_line_width(4)
    for k in range(5):
        ctx.move_to(-120 + k * 50, -30 - k * 20); ctx.curve_to(-110 + k * 50, -90, -100 + k * 45, -160, -90 + k * 40, -200 - k * 10); ctx.stroke()
    if broken > 0:
        ctx.set_source_rgba(0.12, 0.07, 0.05, a * broken); _ellipse(ctx, 40, -120, 60 * broken, 80 * broken, 0.2); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- ep07 animals: fruit bat, bull, goldfish, ostrich, camel
BAT = dict(wing=(104, 74, 92), wing_d=(64, 44, 60), body=(150, 102, 70), belly=(196, 146, 100), ear=(96, 66, 60))

def bat(ctx, x, y, s, T, flap=1.0, a=1.0, blindfold=0.0, eye_glow=0.0, pal=BAT):
    """Fruit bat (flying fox), front view, wings flapping. Origin = body center. blindfold 0..1, eye_glow 0..1."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ph = math.sin(T * 7) * flap
    for side in (-1, 1):
        ctx.save(); ctx.scale(side, 1)
        lift = -70 * ph
        wrist = (150, -80 + lift)
        tips = [(310, -40 + lift * 1.3), (300, 60 + lift * 0.9), (230, 135 + lift * 0.5), (120, 150 + lift * 0.2)]
        ctx.move_to(20, -40); ctx.line_to(*wrist); ctx.line_to(*tips[0])
        prev = tips[0]
        for tp in tips[1:]:
            mx, my = (prev[0] + tp[0]) / 2 - 30, (prev[1] + tp[1]) / 2 - 20
            ctx.curve_to(mx, my, mx, my, tp[0], tp[1]); prev = tp
        ctx.curve_to(80, 100, 40, 80, 20, 70); ctx.close_path()
        g = cairo.LinearGradient(0, -100, 0, 160)
        g.add_color_stop_rgba(0, *rgb(pal["wing"])); g.add_color_stop_rgba(1, *rgb(pal["wing_d"]))
        ctx.set_source(g); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(pal["wing_d"], 0.7))); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(20, -40); ctx.line_to(*wrist); ctx.stroke()
        for tp in tips[:3]:
            ctx.move_to(*wrist); ctx.line_to(*tp); ctx.stroke()
        ctx.set_source_rgba(*rgb(pal["ear"])); ctx.arc(wrist[0], wrist[1] - 6, 9, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    g = cairo.LinearGradient(0, -40, 0, 110)
    g.add_color_stop_rgba(0, *rgb(pal["body"])); g.add_color_stop_rgba(1, *rgb(mul(pal["body"], 0.75)))
    ctx.set_source(g); _ellipse(ctx, 0, 25, 50, 85); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"], 0.7)); _ellipse(ctx, 0, 10, 30, 50); ctx.fill()
    for side in (-1, 1):  # ears
        ctx.set_source_rgba(*rgb(pal["ear"]))
        ctx.move_to(side * 18, -96); ctx.line_to(side * 44, -150); ctx.line_to(side * 46, -88); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 0, -72, 48, 42); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"])); _ellipse(ctx, 0, -48, 24, 18); ctx.fill()
    ctx.set_source_rgba(0.12, 0.08, 0.08, 1); _ellipse(ctx, 0, -56, 9, 6); ctx.fill()
    if eye_glow > 0:
        for ex in (-19, 19): glow(ctx, ex, -80, 60, (255, 220, 120), 0.7 * eye_glow)
    for ex in (-19, 19):
        ctx.set_source_rgba(0.06, 0.04, 0.05, 1); ctx.arc(ex, -80, 11, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(ex + 3, -84, 3.5, 0, 2 * math.pi); ctx.fill()
    if blindfold > 0:
        ctx.set_source_rgba(0.75, 0.16, 0.2, blindfold)
        rrect(ctx, -56, -96 - (1 - blindfold) * 60, 112, 30, 10); ctx.fill()
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

BULL = dict(top=(44, 34, 32), body=(78, 58, 50), belly=(112, 88, 76), leg=(60, 46, 40), horn=(238, 226, 196), muzzle=(140, 112, 102))

def bull(ctx, x, y, s, T, p=0.0, run=0.0, a=1.0, flip=False, pal=BULL, head_low=0.0):
    """Bull, side view facing right. Origin = ground under the body. p = gait phase, run 0..1, head_low 0..1 (charge)."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    bob = -8 * run * abs(math.sin(2 * math.pi * p)) - 2 * math.sin(T * 2)
    ctx.translate(0, -175 + bob)
    offs = dict(FL=0.0, FR=0.5, HL=0.5, HR=0.0)
    fh, hh = (115, 40), (-125, 35)
    hoof = (30, 24, 22)
    for k, front in (("FR", True), ("HR", False)):
        a1, b1 = gait(p, offs[k], front, run)
        base = fh if front else hh
        leg(ctx, (base[0] - 12, base[1]), a1, b1, 70, 72, 40, 26, mul(pal["leg"], 0.65), hoof)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(pal["top"])); ctx.set_line_width(9)
    sw = 12 * math.sin(T * 2.5)
    ctx.move_to(-190, -40); ctx.curve_to(-215, -10, -212 + sw, 40, -205 + sw, 85); ctx.stroke()
    ctx.arc(-205 + sw, 92, 13, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(-195, -45)
    ctx.curve_to(-130, -95, 20, -88, 80, -118)
    ctx.curve_to(150, -132, 200, -70, 190, -10)
    ctx.curve_to(185, 55, 110, 70, 20, 62)
    ctx.curve_to(-80, 72, -185, 66, -200, 10)
    ctx.curve_to(-205, -15, -202, -35, -195, -45); ctx.close_path()
    g = cairo.LinearGradient(0, -120, 0, 70)
    g.add_color_stop_rgba(0, *rgb(pal["top"])); g.add_color_stop_rgba(0.6, *rgb(pal["body"])); g.add_color_stop_rgba(1, *rgb(pal["belly"]))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    hl = cairo.LinearGradient(0, -120, 0, -60); hl.add_color_stop_rgba(0, 1, 1, 1, 0.14); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(hl); ctx.paint(); ctx.restore(); ctx.new_path()
    hx, hy = 225, lerp(-30, 40, head_low)
    ctx.set_source_rgba(*rgb(pal["body"]))
    ctx.move_to(120, -110); ctx.line_to(hx - 20, hy - 45); ctx.line_to(hx + 10, hy + 40); ctx.line_to(170, 50); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(lerp(0.15, 0.55, head_low))
    ctx.set_source_rgba(*rgb(mul(pal["horn"], 0.8))); ctx.set_line_width(16)
    ctx.move_to(-20, -40); ctx.curve_to(-50, -70, -10, -120, 25, -112); ctx.stroke()
    hg = cairo.LinearGradient(0, -50, 0, 60); hg.add_color_stop_rgba(0, *rgb(pal["top"])); hg.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(hg); _ellipse(ctx, 0, 0, 58, 50); ctx.fill()
    ctx.move_to(10, -35); ctx.curve_to(60, -30, 85, 0, 85, 30); ctx.curve_to(70, 60, 20, 55, 0, 40); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["muzzle"])); _ellipse(ctx, 62, 32, 32, 26); ctx.fill()
    ctx.set_source_rgba(0.1, 0.07, 0.07, 1); _ellipse(ctx, 76, 28, 6, 4); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["horn"])); ctx.set_line_width(20)
    ctx.move_to(-8, -38); ctx.curve_to(-30, -80, 20, -130, 55, -118); ctx.stroke()
    ctx.set_line_width(10); ctx.move_to(40, -122); ctx.line_to(62, -116); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["top"])); _ellipse(ctx, -40, -18, 26, 12, -0.4); ctx.fill()
    ctx.set_source_rgba(0.06, 0.04, 0.04, 1); ctx.arc(22, -10, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(25, -13, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    for k, front in (("FL", True), ("HL", False)):
        a1, b1 = gait(p, offs[k], front, run)
        leg(ctx, fh if front else hh, a1, b1, 70, 72, 44, 28, pal["leg"], hoof)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def goldfish(ctx, x, y, s, T, a=1.0, flip=False, top=(255, 176, 64), bot=(236, 104, 28)):
    """Goldfish, side view facing right. Origin = body center."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    sw = math.sin(T * 6)
    ctx.set_source_rgba(*rgb(mul(top, 1.05), 0.85))
    ctx.move_to(-75, 0); ctx.curve_to(-120, -40, -160, -95 + 15 * sw, -195, -85 + 25 * sw)
    ctx.curve_to(-160, -30 + 10 * sw, -160, 30 + 10 * sw, -195, 85 + 25 * sw)
    ctx.curve_to(-160, 95 + 15 * sw, -120, 40, -75, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(bot, 0.5)); ctx.set_line_width(3)
    for k in (-50, -20, 20, 50):
        ctx.move_to(-85, 0); ctx.line_to(-175, k * 1.4 + 18 * sw); ctx.stroke()
    ctx.set_source_rgba(*rgb(top, 0.9))
    ctx.move_to(-40, -52); ctx.curve_to(-20, -115, 30, -105, 45, -55); ctx.close_path(); ctx.fill()
    ctx.move_to(-10, 50); ctx.curve_to(0, 85, 25, 85, 30, 52); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, -65, 0, 65); g.add_color_stop_rgba(0, *rgb(top)); g.add_color_stop_rgba(1, *rgb(bot))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 100, 64); ctx.fill()
    ctx.set_source_rgba(1, 0.92, 0.7, 0.45); _ellipse(ctx, 10, 28, 70, 24); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.22); ctx.set_line_width(3)
    for i in range(4):
        for j in range(3):
            ctx.new_path(); ctx.arc(-40 + i * 22, -24 + j * 22, 11, -1.2, 1.2); ctx.stroke()
    ctx.set_source_rgba(*rgb(bot, 0.8)); ctx.set_line_width(4); ctx.new_path(); ctx.arc(40, 0, 30, -1.1, 1.1); ctx.stroke()
    ctx.set_source_rgba(*rgb(top, 0.9)); _ellipse(ctx, 25, 25, 26, 12, 0.6 + 0.3 * sw); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(62, -14, 15, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.08, 1); ctx.arc(66, -14, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(69, -17, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(bot, 0.7))); ctx.set_line_width(4); ctx.new_path(); ctx.arc(92, 10, 7, 0.3, 2.4); ctx.stroke()
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

OSTRICH = dict(body=(46, 40, 44), body_l=(80, 72, 78), plume=(244, 240, 232), skin=(228, 168, 156), leg=(222, 156, 144))

def ostrich(ctx, x, y, s, T, p=0.0, walk=0.0, a=1.0, head_down=0.0, flat=0.0, flip=False, pal=OSTRICH):
    """Ostrich, side view facing right. Origin = ground. head_down 0..1 lowers the head to the ground (x≈+215 s),
    flat 0..1 lies flat on the ground with the neck stretched forward."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    by = lerp(-330, -70, flat) - 3 * math.sin(T * 2) * (1 - flat) - 8 * walk * abs(math.sin(2 * math.pi * p))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, off in ((0, 0.5), (1, 0.0)):
        ph = 2 * math.pi * (p + off)
        th1 = 0.45 * walk * math.sin(ph) - 0.15
        th2 = th1 + 0.3 + 0.5 * walk * max(0, math.cos(ph))
        th1 = lerp(th1, 1.45, flat); th2 = lerp(th2, -1.3, flat)
        col = pal["leg"] if k else mul(pal["leg"], 0.7)
        hx, hy = 10 - 14 * (1 - k), by + 40
        x1, y1 = hx + 140 * math.sin(th1), hy + 140 * math.cos(th1)
        x2, y2 = x1 + 160 * math.sin(th2), y1 + 160 * math.cos(th2)
        ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(30); ctx.move_to(hx, hy); ctx.line_to(x1, y1); ctx.stroke()
        ctx.set_line_width(16); ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
        ctx.set_line_width(12); ctx.move_to(x2, y2); ctx.line_to(x2 + 30, y2 + 2); ctx.stroke()
    # neck + head
    sx, sy = 95, by - 40
    hd = clamp(head_down)
    stand = (175, by - 330); down = (215, -10); lie = (330, -40)
    hx = lerp(lerp(stand[0], down[0], hd), lie[0], flat); hy = lerp(lerp(stand[1], down[1], hd), lie[1], flat)
    c1 = (lerp(lerp(150, 200, hd), 200, flat), lerp(lerp(by - 120, by - 40, hd), -55, flat))
    c2 = (lerp(lerp(165, 230, hd), 280, flat), lerp(lerp(by - 250, by + 120, hd), -45, flat))
    ctx.set_source_rgba(*rgb(pal["skin"])); ctx.set_line_width(26)
    ctx.move_to(sx, sy); ctx.curve_to(c1[0], c1[1], c2[0], c2[1], hx, hy); ctx.stroke()
    ang = lerp(lerp(0.1, 1.4, hd), 0.05, flat)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    ctx.set_source_rgba(*rgb(pal["skin"])); _ellipse(ctx, 0, 0, 30, 23); ctx.fill()
    ctx.set_source_rgba(*rgb((236, 200, 150))); ctx.move_to(18, -8); ctx.line_to(58, 2); ctx.line_to(18, 12); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.05, 0.04, 0.05, 1); ctx.arc(6, -6, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(8, -9, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.04, 0.05, 1); ctx.set_line_width(2.5)
    for k in range(3): ctx.move_to(0 + k * 5, -14); ctx.line_to(-2 + k * 6, -21); ctx.stroke()
    ctx.restore()
    # body
    ctx.save(); ctx.translate(0, by); ctx.rotate(-0.08 * (1 - flat))
    ctx.set_source_rgba(*rgb(pal["plume"]))
    for k in range(5): _ellipse(ctx, -150 - k * 6, -20 + k * 14, 50, 22, 0.5 - k * 0.15); ctx.fill()
    g = cairo.LinearGradient(0, -90, 0, 90); g.add_color_stop_rgba(0, *rgb(pal["body_l"])); g.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 140, 88); ctx.fill()
    for k in range(9):
        ctx.arc(-110 + k * 27, 70 + 8 * math.sin(k * 1.7), 22, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["plume"], 0.92))
    ctx.move_to(-110, -20); ctx.curve_to(-60, -60, 40, -50, 70, -10); ctx.curve_to(20, 20, -60, 25, -110, -20); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

CAMEL = dict(top=(190, 140, 84), body=(214, 170, 108), belly=(238, 208, 160), leg=(204, 160, 100), hoof=(120, 88, 58))

def _camel_body(ctx, hump):
    hh = 60 + 150 * hump
    ctx.move_to(-170, 0)
    ctx.curve_to(-175, -50, -120, -62, -90, -62)
    ctx.curve_to(-70, -62 - hh, 70, -62 - hh, 95, -58)
    ctx.curve_to(150, -52, 175, -30, 170, 10)
    ctx.curve_to(165, 62, 60, 70, 0, 66)
    ctx.curve_to(-80, 70, -165, 56, -170, 0); ctx.close_path()

def camel(ctx, x, y, s, T, p=0.0, walk=0.0, a=1.0, hump=1.0, xray=0.0, kind="fat", drink=0.0, flip=False, pal=CAMEL):
    """Dromedary, side view facing right. Origin = ground. hump 0..1 size; xray 0..1 shows inside the hump
    (kind 'fat' = yellow fat, 'water' = blue drops); drink 0..1 lowers the head to the ground (x≈+300 s)."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    by = -330 - 3 * math.sin(T * 2) - 6 * walk * abs(math.sin(2 * math.pi * p))
    ctx.translate(0, by)
    offs = dict(FL=0.0, FR=0.5, HL=0.5, HR=0.0)
    fh, hh = (115, 40), (-115, 40)
    for k, front in (("FR", True), ("HR", False)):
        a1, b1 = gait(p, offs[k], front, walk * 0.3)
        base = fh if front else hh
        leg(ctx, (base[0] - 12, base[1]), a1, b1, 140, 150, 30, 18, mul(pal["leg"], 0.7), mul(pal["hoof"], 0.7))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(pal["top"])); ctx.set_line_width(8)
    sw = 8 * math.sin(T * 2.2)
    ctx.move_to(-165, -20); ctx.curve_to(-185, 10, -180 + sw, 60, -178 + sw, 100); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(pal["top"], 0.6))); _ellipse(ctx, -178 + sw, 108, 9, 16); ctx.fill()
    # neck + head
    hd = clamp(drink)
    hx, hy = lerp(330, 320, hd), lerp(-180, 300, hd)
    ctx.set_source_rgba(*rgb(pal["body"])); ctx.set_line_width(56)
    ctx.move_to(130, -10); ctx.curve_to(lerp(230, 250, hd), lerp(40, 60, hd), lerp(300, 300, hd), lerp(-20, 150, hd), hx - 10, hy + 20); ctx.stroke()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(lerp(0.15, 1.2, hd))
    hg = cairo.LinearGradient(0, -40, 0, 40); hg.add_color_stop_rgba(0, *rgb(pal["top"])); hg.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(hg)
    ctx.move_to(-30, -32); ctx.curve_to(20, -42, 70, -30, 82, 0); ctx.curve_to(88, 22, 70, 34, 50, 30)
    ctx.curve_to(20, 34, -20, 36, -35, 20); ctx.curve_to(-45, 0, -42, -26, -30, -32); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"])); _ellipse(ctx, 60, 24, 22, 10); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["top"])); _ellipse(ctx, -24, -36, 9, 14, -0.4); ctx.fill()
    ctx.set_source_rgba(0.08, 0.05, 0.04, 1); ctx.arc(14, -12, 7, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(16, -14, 2.2, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["top"], 0.8))); ctx.set_line_width(5); ctx.move_to(4, -20); ctx.line_to(26, -22); ctx.stroke()
    ctx.set_source_rgba(0.1, 0.07, 0.05, 1); ctx.set_line_width(3.5); ctx.move_to(72, -4); ctx.line_to(80, 4); ctx.stroke()
    ctx.restore()
    # body
    _camel_body(ctx, hump)
    g = cairo.LinearGradient(0, -62 - 60 - 150 * hump, 0, 70)
    g.add_color_stop_rgba(0, *rgb(pal["top"])); g.add_color_stop_rgba(0.55, *rgb(pal["body"])); g.add_color_stop_rgba(1, *rgb(pal["belly"]))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    hl = cairo.LinearGradient(0, -220, 0, -60); hl.add_color_stop_rgba(0, 1, 1, 1, 0.16); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(hl); ctx.paint()
    if xray > 0:
        top_y = -62 - (60 + 150 * hump) * 0.72
        ctx.set_source_rgba(0.05, 0.06, 0.1, 0.55 * xray); _ellipse(ctx, 5, (top_y - 62) / 2 + 6, 105, (-62 - top_y) / 2 + 40); ctx.fill()
        r = random.Random(5)
        for i in range(16):
            px = r.uniform(-75, 80); py = lerp(top_y + 30, -40, r.random())
            if kind == "fat":
                rr = r.uniform(14, 24) * (0.6 + 0.4 * hump)
                ctx.set_source_rgba(1.0, 0.86, 0.36, 0.95 * xray); ctx.arc(px, py, rr, 0, 2 * math.pi); ctx.fill()
                ctx.set_source_rgba(1, 1, 1, 0.5 * xray); ctx.arc(px - rr * 0.3, py - rr * 0.3, rr * 0.3, 0, 2 * math.pi); ctx.fill()
            elif i < 9:
                drop(ctx, px, py + 6 * math.sin(T * 3 + i), 0.22, (90, 170, 255), 0.95 * xray)
    ctx.restore(); ctx.new_path()
    for k, front in (("FL", True), ("HL", False)):
        a1, b1 = gait(p, offs[k], front, walk * 0.3)
        leg(ctx, fh if front else hh, a1, b1, 140, 150, 34, 20, pal["leg"], pal["hoof"])
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---------------------------------------------------------------- ep08 animals: hummingbird (+ flower, branch, jet icons)
HUMMER = dict(back=(64, 178, 120), back_d=(30, 110, 84), belly=(232, 236, 226), belly_d=(184, 196, 186),
              gorget=(64, 200, 140), wing=(70, 84, 92), tail=(40, 64, 60), bill=(28, 28, 32))
ANNA = dict(HUMMER, gorget=(232, 48, 128), back=(96, 170, 110), back_d=(50, 110, 80))
BEE_H = dict(HUMMER, gorget=(240, 70, 70), back=(96, 150, 190), back_d=(56, 96, 140), belly=(220, 220, 214))

def _hb_wing(ctx, ang, pal, a, length=1.0):
    ctx.save(); ctx.rotate(ang); ctx.scale(length, 1.0)
    ctx.move_to(0, 0); ctx.curve_to(-30, -40, -60, -140, -40, -190); ctx.curve_to(-20, -200, 10, -170, 18, -120)
    ctx.curve_to(22, -70, 14, -20, 0, 0); ctx.close_path()
    g = cairo.LinearGradient(0, 0, -30, -190)
    g.add_color_stop_rgba(0, *rgb(pal["wing"], a)); g.add_color_stop_rgba(1, *rgb(mul(pal["wing"], 1.5), a * 0.85))
    ctx.set_source(g); ctx.fill()
    ctx.restore()

def hummingbird(ctx, x, y, s, T, ang=0.0, a=1.0, flip=False, pal=HUMMER, blur=1.0, perch=0.0, eyes=1.0, tongue=0.0, wing_rate=9.0):
    """Side view, facing right, body centre at (x, y), ~260*s long incl. bill.
    blur 1 = hovering wing fan (motion blur), 0 = single wing. perch 1 = wings folded, fluffed (torpor).
    eyes 0 = closed. tongue 0..1 = tongue out past the bill tip."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.rotate(ang)
    ctx.push_group()
    fl = 1 + 0.12 * perch  # fluffed
    # tail (forked)
    ctx.set_source_rgba(*rgb(pal["tail"]))
    tw_ = 0.25 * math.sin(T * 3) * (1 - perch)
    ctx.move_to(-40, -4); ctx.line_to(-128, -26 + 20 * perch + 8 * tw_); ctx.line_to(-108, 2); ctx.line_to(-132, 22 + 6 * perch - 8 * tw_); ctx.line_to(-40, 14); ctx.close_path(); ctx.fill()
    # far wing (behind body)
    fold = perch
    if fold < 1:
        ph = T * wing_rate * 2 * math.pi
        if blur > 0:
            for k in range(7):
                aa = lerp(-0.9, 1.0, k / 6)
                _hb_wing_at(ctx, aa + 0.1, pal, 0.10 * blur * (1 - fold), far=True)
        _hb_wing_at(ctx, 0.05 + 0.95 * math.sin(ph + 0.4), pal, (0.55 * (1 - blur) + 0.15 * blur) * (1 - fold), far=True)
    # body
    ctx.save(); ctx.scale(1, fl)
    ctx.move_to(64, -18); ctx.curve_to(40, -46, -20, -40, -58, -8); ctx.curve_to(-40, 26, 20, 40, 56, 18); ctx.close_path()
    g = cairo.LinearGradient(0, -40, 0, 36)
    g.add_color_stop_rgba(0, *rgb(pal["back_d"])); g.add_color_stop_rgba(0.35, *rgb(pal["back"]))
    g.add_color_stop_rgba(0.55, *rgb(pal["belly"])); g.add_color_stop_rgba(1, *rgb(pal["belly_d"]))
    ctx.set_source(g); ctx.fill()
    ctx.restore()
    # head
    hx, hy = 62, -26
    g = cairo.LinearGradient(hx, hy - 30, hx, hy + 28)
    g.add_color_stop_rgba(0, *rgb(pal["back_d"])); g.add_color_stop_rgba(1, *rgb(pal["back"]))
    ctx.set_source(g); ctx.arc(hx, hy, 30, 0, 2 * math.pi); ctx.fill()
    # gorget (throat patch, iridescent shimmer)
    sh = 0.85 + 0.15 * math.sin(T * 2.2)
    ctx.set_source_rgba(*rgb(mul(pal["gorget"], sh)))
    ctx.move_to(hx + 26, hy + 6); ctx.curve_to(hx + 20, hy + 34, hx - 6, hy + 44, hx - 26, hy + 30)
    ctx.curve_to(hx - 10, hy + 22, hx + 6, hy + 12, hx + 10, hy + 2); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.25); ctx.arc(hx + 4, hy + 22, 6, 0, 2 * math.pi); ctx.fill()
    # bill + tongue
    if tongue > 0:
        ctx.set_source_rgba(0.95, 0.45, 0.55, 1); ctx.set_line_width(3)
        ctx.move_to(hx + 140, hy + 4); ctx.line_to(hx + 140 + 34 * tongue, hy + 5); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["bill"]))
    ctx.move_to(hx + 24, hy - 6); ctx.curve_to(hx + 70, hy - 2, hx + 110, hy + 2, hx + 146, hy + 4)
    ctx.line_to(hx + 146, hy + 7); ctx.curve_to(hx + 110, hy + 8, hx + 70, hy + 9, hx + 24, hy + 8); ctx.close_path(); ctx.fill()
    # eye
    ex, ey = hx + 10, hy - 8
    if eyes > 0.15:
        ctx.set_source_rgba(0.04, 0.04, 0.06, 1); ctx.save(); ctx.translate(ex, ey); ctx.scale(1, eyes); ctx.arc(0, 0, 7.5, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9 * eyes); ctx.arc(ex + 2.5, ey - 2.5, 2.4, 0, 2 * math.pi); ctx.fill()
    else:
        ctx.set_source_rgba(0.04, 0.04, 0.06, 1); ctx.set_line_width(3); ctx.arc(ex, ey - 2, 7, 0.3, math.pi - 0.3); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(ex - 2, ey + 14, 3, 0, 2 * math.pi); ctx.fill()  # post-ocular spot
    # near wing
    if fold > 0:
        ctx.save(); ctx.translate(30, -16); ctx.rotate(-1.66)
        ctx.scale(0.6, 0.62); _hb_wing(ctx, 0, pal, fold, 1.0); ctx.restore()
        ctx.set_source_rgba(0.12, 0.1, 0.1, fold); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for fx in (-4, 12):
            ctx.move_to(fx, 30 * fl); ctx.line_to(fx + 4, 44 * fl); ctx.line_to(fx + 14, 44 * fl); ctx.stroke()
    if fold < 1:
        ph = T * wing_rate * 2 * math.pi
        if blur > 0:
            for k in range(9):
                aa = lerp(-1.0, 1.1, k / 8)
                _hb_wing_at(ctx, aa, pal, 0.13 * blur * (1 - fold))
            # blur fan outline
            ctx.save(); ctx.translate(14, -18)
            ctx.set_source_rgba(*rgb(mul(pal["wing"], 1.8), 0.18 * blur * (1 - fold))); ctx.set_line_width(3)
            ctx.arc(0, 0, 185, -math.pi / 2 - 1.15, -math.pi / 2 + 1.15); ctx.stroke(); ctx.restore()
        _hb_wing_at(ctx, 0.95 * math.sin(ph), pal, (1 - blur * 0.75) * (1 - fold))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def _hb_wing_at(ctx, ang, pal, a, far=False):
    if a <= 0: return
    ctx.save(); ctx.translate(14 if not far else 4, -18 if not far else -22)
    _hb_wing(ctx, ang, pal if not far else dict(pal, wing=mul(pal["wing"], 0.7)), a, 0.92 if far else 1.0)
    ctx.restore()

def flower(ctx, x, y, s, T, col=(232, 60, 110), a=1.0, ang=0.0, stem=True):
    """Trumpet flower (fuchsia-like), mouth pointing left, at (x, y)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang + 0.05 * math.sin(T * 1.3)); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.push_group()
    if stem:
        ctx.set_source_rgba(0.24, 0.55, 0.3, 1); ctx.set_line_width(8); ctx.move_to(70, -10); ctx.curve_to(120, -60, 130, 200, 150, 420); ctx.stroke()
        ctx.set_source_rgba(0.3, 0.65, 0.36, 1); ctx.save(); ctx.translate(130, 160); ctx.rotate(-0.6); ctx.scale(60, 22); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    g = cairo.LinearGradient(70, 0, -40, 0)
    g.add_color_stop_rgba(0, *rgb(mul(col, 0.7))); g.add_color_stop_rgba(1, *rgb(mul(col, 1.15)))
    ctx.set_source(g)
    ctx.move_to(70, -12); ctx.curve_to(30, -16, 0, -30, -30, -52); ctx.curve_to(-40, -20, -40, 20, -30, 52)
    ctx.curve_to(0, 30, 30, 16, 70, 12); ctx.close_path(); ctx.fill()
    for k in (-1, 1):
        ctx.set_source_rgba(*rgb(mul(col, 1.25))); ctx.move_to(-30, 52 * k); ctx.curve_to(-60, 70 * k, -70, 40 * k, -44, 20 * k); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 0.9, 0.5, 1); ctx.set_line_width(3)
    for k in (-8, 0, 8):
        ctx.move_to(-30, k); ctx.line_to(-56, k * 1.6); ctx.stroke(); ctx.arc(-58, k * 1.6, 4, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def branch(ctx, x0, y0, x1, y1, a=1.0, col=(110, 76, 52)):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(22)
    ctx.move_to(x0, y0); ctx.curve_to(lerp(x0, x1, 0.4), y0 + 20, lerp(x0, x1, 0.7), y1 - 14, x1, y1); ctx.stroke()
    ctx.set_line_width(10); mx, my = lerp(x0, x1, 0.55), lerp(y0, y1, 0.55) + 8
    ctx.move_to(mx, my); ctx.line_to(mx + 60, my - 70); ctx.stroke()
    ctx.set_source_rgba(0.3, 0.6, 0.35, a); ctx.save(); ctx.translate(mx + 66, my - 80); ctx.rotate(-0.9); ctx.scale(40, 16); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def jet_icon(ctx, x, y, s, col=(200, 210, 225), a=1.0, ang=0.0):
    """Fighter-jet silhouette (top view), nose pointing right."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.set_source_rgba(*rgb(col, a))
    ctx.move_to(120, 0); ctx.line_to(60, -12); ctx.line_to(10, -14); ctx.line_to(-30, -80); ctx.line_to(-55, -80); ctx.line_to(-40, -16)
    ctx.line_to(-90, -14); ctx.line_to(-110, -46); ctx.line_to(-125, -46); ctx.line_to(-118, 0)
    ctx.line_to(-125, 46); ctx.line_to(-110, 46); ctx.line_to(-90, 14); ctx.line_to(-40, 16); ctx.line_to(-55, 80); ctx.line_to(-30, 80); ctx.line_to(10, 14); ctx.line_to(60, 12); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.3, 0.6, 0.9, a); ctx.save(); ctx.translate(62, 0); ctx.scale(22, 7); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- ep09 jumpers: kangaroo, impala (quad), frog, flea, froghopper (+ icons)
KANGA = dict(top=(176, 84, 52), body=(210, 116, 74), belly=(240, 206, 178), dark=(120, 58, 38), nose=(50, 34, 30))

def kangaroo(ctx, x, y, s, T, air=0.0, a=1.0, flip=False, pal=KANGA, breathe=1.0):
    """Red kangaroo, side view facing right; (x, y) = feet on the ground. air 0 = standing, 1 = stretched mid-hop."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    ctx.push_group()
    br = 1 + 0.015 * math.sin(T * 2.4) * breathe
    lean = lerp(-0.35, -0.95, air)
    # tail
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(pal["body"]))
    tx, ty = lerp(-230, -280, air), lerp(-6, -120, air)
    ctx.move_to(-50, -110); ctx.curve_to(-120, -90, -170, lerp(-30, -110, air), tx, ty)
    ctx.line_to(tx + 4, ty + 14); ctx.curve_to(-170, lerp(-10, -90, air), -110, -60, -40, -70); ctx.close_path(); ctx.fill()
    # far leg (darker) + foot
    def hind(dark, dx):
        col = mul(pal["body"], 0.7) if dark else pal["body"]
        ctx.set_source_rgba(*rgb(col))
        hipx, hipy = -20 + dx, -100
        kx, ky = lerp(50, -10, air) + dx, lerp(-60, -40, air)
        ax, ay = lerp(-20, -110, air) + dx, lerp(-22, 0, air)
        fx, fy = lerp(90, -190, air) + dx, lerp(0, 40, air)
        ctx.set_line_width(56); ctx.move_to(hipx, hipy); ctx.line_to(kx, ky); ctx.stroke()
        ctx.set_line_width(26); ctx.move_to(kx, ky); ctx.line_to(ax, ay); ctx.stroke()
        ctx.set_source_rgba(*rgb(mul(col, 0.8))); ctx.set_line_width(20); ctx.move_to(ax, ay); ctx.line_to(fx, fy); ctx.stroke()
    hind(True, 18)
    # body
    ctx.save(); ctx.translate(10, -190); ctx.rotate(lean + 0.5)
    g = cairo.LinearGradient(-80, 0, 80, 0)
    g.add_color_stop_rgba(0, *rgb(pal["top"])); g.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 80 * br, 125); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"])); _ellipse(ctx, 32, 14, 42, 95); ctx.fill()
    ctx.restore()
    # thigh
    g = cairo.RadialGradient(-30, -120, 10, -20, -100, 90)
    g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.08))); g.add_color_stop_rgba(1, *rgb(pal["top"]))
    ctx.set_source(g); _ellipse(ctx, -18, -100, 78, 62, lerp(-0.3, -0.7, air)); ctx.fill()
    hind(False, 0)
    # neck + head
    hx, hy = lerp(70, 150, air), lerp(-330, -290, air)
    ctx.set_source_rgba(*rgb(pal["body"])); ctx.set_line_width(56)
    ctx.move_to(40, -250); ctx.line_to(hx - 20, hy + 20); ctx.stroke()
    # arms
    ctx.set_source_rgba(*rgb(mul(pal["body"], 0.9))); ctx.set_line_width(16)
    ax0, ay0 = lerp(70, 120, air), lerp(-230, -210, air)
    ctx.move_to(ax0, ay0); ctx.line_to(ax0 + 34, ay0 + 40); ctx.line_to(ax0 + 50, ay0 + 36); ctx.stroke()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(lerp(0.05, 0.25, air))
    for ex, ang in ((-26, -0.35), (-6, -0.1)):
        ctx.save(); ctx.translate(ex, -38); ctx.rotate(ang)
        ctx.set_source_rgba(*rgb(pal["top"])); _ellipse(ctx, 0, -22, 14, 34); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["belly"])); _ellipse(ctx, 2, -20, 7, 24); ctx.fill(); ctx.restore()
    hg = cairo.LinearGradient(0, -40, 0, 30)
    hg.add_color_stop_rgba(0, *rgb(pal["top"])); hg.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(hg); _ellipse(ctx, 0, 0, 40, 32); ctx.fill()
    ctx.move_to(10, -22); ctx.curve_to(50, -20, 78, -6, 80, 6); ctx.curve_to(74, 22, 30, 26, 4, 22); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"])); ctx.move_to(20, 10); ctx.curve_to(50, 14, 70, 14, 76, 12); ctx.curve_to(60, 24, 30, 26, 10, 22); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["nose"])); _ellipse(ctx, 76, 2, 9, 7); ctx.fill()
    blink = 0.15 if (T % 3.7) < 0.12 else 1.0
    _ellipse(ctx, 22, -8, 6, 6.5 * blink); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(24, -10, 2, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

IMPALA = dict(top=(170, 96, 52), body=(206, 140, 84), belly=(248, 240, 228), leg=(190, 124, 70),
              spots=False, horns=True, tail_long=False, neck_up=0.85, lyre=True)

FROG = dict(top=(70, 140, 70), body=(120, 176, 84), belly=(232, 226, 170), stripe=(214, 200, 120), spot=(52, 92, 50))

def frog(ctx, x, y, s, T, ext=0.0, a=1.0, flip=False, pal=FROG):
    """Sharp-nosed grass frog, side view facing right; (x, y) = ground under the body. ext 0 crouched, 1 legs stretched (mid-leap)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ctx.rotate(-0.35 * ext)
    by = -70 + 10 * ext
    def hleg(dark):
        col = mul(pal["body"], 0.72) if dark else pal["body"]
        ctx.set_source_rgba(*rgb(col)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        hx, hy = -70, by + 10
        kx, ky = lerp(-10, -150, ext), lerp(-10, by + 30, ext)
        ax, ay = lerp(-110, -250, ext), lerp(-6, by + 40, ext)
        fx, fy = lerp(-40, -330, ext), lerp(0, by + 46, ext)
        ctx.set_line_width(40); ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.stroke()
        ctx.set_line_width(26); ctx.move_to(kx, ky); ctx.line_to(ax, ay); ctx.stroke()
        ctx.set_line_width(16); ctx.move_to(ax, ay); ctx.line_to(fx, fy); ctx.stroke()
        if not dark:
            ctx.set_source_rgba(*rgb(pal["spot"])); ctx.set_line_width(7)
            for f in (0.3, 0.6):
                px, py = lerp(hx, kx, f), lerp(hy, ky, f)
                ctx.move_to(px - 8, py - 14); ctx.line_to(px + 8, py + 14); ctx.stroke()
    hleg(True)
    # body: pointed snout
    g = cairo.LinearGradient(0, by - 50, 0, by + 40)
    g.add_color_stop_rgba(0, *rgb(pal["top"])); g.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g)
    ctx.move_to(-100, by + 10); ctx.curve_to(-100, by - 50, 20, by - 60, 90, by - 26)
    ctx.curve_to(130, by - 12, 150, by - 2, 156, by + 6)
    ctx.curve_to(120, by + 30, 40, by + 46, -40, by + 40); ctx.curve_to(-80, by + 36, -100, by + 26, -100, by + 10); ctx.close_path()
    ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["belly"])); ctx.move_to(-120, by + 60); ctx.curve_to(-40, by + 14, 80, by + 4, 170, by + 10); ctx.line_to(170, by + 80); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["stripe"], 0.9)); ctx.set_line_width(8)
    ctx.move_to(-90, by - 22); ctx.curve_to(-20, by - 40, 50, by - 38, 110, by - 18); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["spot"]))
    for (sx, sy, r) in ((-40, -18, 9), (0, -28, 7), (40, -28, 8), (-70, 0, 7), (10, -6, 6)):
        _ellipse(ctx, sx, by + sy, r * 1.3, r); ctx.fill()
    ctx.restore()
    # front leg
    ctx.set_source_rgba(*rgb(mul(pal["body"], 0.9))); ctx.set_line_width(16)
    fa = ext
    ctx.move_to(70, by + 20); ctx.line_to(lerp(84, 140, fa), lerp(-4, by + 50, fa)); ctx.line_to(lerp(100, 160, fa), lerp(0, by + 50, fa)); ctx.stroke()
    # eye
    ctx.set_source_rgba(*rgb(pal["top"])); ctx.arc(76, by - 34, 20, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.85, 0.66, 0.2, 1); ctx.arc(78, by - 36, 14, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.06, 0.05, 0.04, 1); _ellipse(ctx, 78, by - 36, 9, 5); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(82, by - 40, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["top"], 0.6))); ctx.set_line_width(3)
    ctx.move_to(100, by + 8); ctx.curve_to(120, by + 10, 140, by + 6, 152, by + 4); ctx.stroke()
    hleg(False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

FLEA = dict(body=(132, 74, 40), dark=(78, 40, 22), hi=(196, 130, 80), leg=(112, 62, 34))

def flea(ctx, x, y, s, T, ext=0.0, a=1.0, flip=False, pal=FLEA, spring=0.0):
    """Flea, side view facing right (magnified); (x, y) = ground. ext 0 crouched, 1 legs extended (take-off/flight).
    spring >0 draws a glowing coil at the hind-leg base (resilin pad), 0..1 compression shown by squeeze."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ctx.rotate(-0.3 * ext)
    by = -110
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def legs(dark):
        col = mul(pal["leg"], 0.7) if dark else pal["leg"]
        ctx.set_source_rgba(*rgb(col))
        dx = 16 if dark else 0
        # front & middle legs
        for (hx, kx, fx) in ((60, 96, 110), (10, 30, 20)):
            ctx.set_line_width(12); ctx.move_to(hx + dx, by + 30); ctx.line_to(kx + dx, by + 70); ctx.line_to(fx + dx, lerp(0, by + 120, ext * 0.6)); ctx.stroke()
        # big hind leg
        hx, hy = -50 + dx, by + 30
        kx, ky = lerp(-130, -120, ext) + dx, lerp(-60, by + 90, ext)
        ax, ay = lerp(-30, -210, ext) + dx, lerp(-20, by + 150, ext)
        fx, fy = lerp(-90, -260, ext) + dx, lerp(0, by + 170, ext)
        ctx.set_line_width(30); ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.stroke()
        ctx.set_line_width(18); ctx.move_to(kx, ky); ctx.line_to(ax, ay); ctx.stroke()
        ctx.set_line_width(10); ctx.move_to(ax, ay); ctx.line_to(fx, fy); ctx.stroke()
        if not dark:  # spines
            ctx.set_line_width(3)
            for f in (0.3, 0.55, 0.8):
                px, py = lerp(kx, ax, f), lerp(ky, ay, f)
                ctx.move_to(px, py); ctx.line_to(px - 10, py - 8); ctx.stroke()
    legs(True)
    sq = 1 - 0.12 * spring
    g = cairo.LinearGradient(0, by - 80, 0, by + 60)
    g.add_color_stop_rgba(0, *rgb(pal["hi"])); g.add_color_stop_rgba(0.4, *rgb(pal["body"])); g.add_color_stop_rgba(1, *rgb(pal["dark"]))
    ctx.set_source(g); _ellipse(ctx, -10, by, 115 * sq, 78); ctx.fill()
    # segments
    ctx.set_source_rgba(*rgb(pal["dark"], 0.7)); ctx.set_line_width(4)
    for k in range(5):
        xx = -80 + k * 30
        ctx.move_to(xx, by - 70 + abs(k - 2) * 6); ctx.curve_to(xx + 12, by - 20, xx + 12, by + 30, xx, by + 70 - abs(k - 2) * 6); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.25); _ellipse(ctx, -20, by - 46, 60, 14, -0.1); ctx.fill()
    # head
    ctx.set_source(g); _ellipse(ctx, 104, by + 10, 34, 40, 0.3); ctx.fill()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 1); ctx.arc(112, by + 2, 7, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(114, by, 2, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["dark"])); ctx.set_line_width(5); ctx.move_to(126, by + 30); ctx.line_to(136, by + 62); ctx.stroke()
    # hairs
    ctx.set_line_width(3)
    for k in range(9):
        xx = -100 + k * 24
        ctx.move_to(xx, by - 72 + abs(k - 4) * 4); ctx.line_to(xx - 12, by - 90 + abs(k - 4) * 4); ctx.stroke()
    legs(False)
    if spring > 0:
        cx, cy = -50, by + 34
        glow(ctx, cx, cy, 70, (120, 220, 255), 0.6 * min(1, spring + 0.3))
        ctx.set_source_rgba(0.6, 0.9, 1, 1); ctx.set_line_width(5)
        n = 5; h = lerp(80, 50, clamp(spring))
        ctx.move_to(cx, cy - h / 2)
        for i in range(n * 2 + 1):
            ctx.line_to(cx + (16 if i % 2 else -16), cy - h / 2 + h * i / (n * 2))
        ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

HOPPER = dict(body=(150, 112, 70), dark=(92, 64, 38), band=(236, 220, 180), eye=(170, 60, 50), leg=(160, 128, 90))

def froghopper(ctx, x, y, s, T, ext=0.0, a=1.0, flip=False, pal=HOPPER):
    """Froghopper (Philaenus spumarius), wedge-shaped, side view facing right; (x, y) = ground. ext 0 crouched, 1 leg extended."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ctx.rotate(-0.45 * ext)
    by = -90
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def legs(dark):
        col = mul(pal["leg"], 0.7) if dark else pal["leg"]
        ctx.set_source_rgba(*rgb(col)); dx = 14 if dark else 0
        for (hx, fx) in ((60, 90), (20, 30)):
            ctx.set_line_width(10); ctx.move_to(hx + dx, by + 30); ctx.line_to(fx + dx + 10, by + 60); ctx.line_to(fx + dx, lerp(0, by + 90, ext * 0.6)); ctx.stroke()
        hx, hy = -10 + dx, by + 34
        kx, ky = lerp(-60, -70, ext) + dx, lerp(-10, by + 80, ext)
        fx, fy = lerp(-10, -200, ext) + dx, lerp(0, by + 120, ext)
        ctx.set_line_width(20); ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.stroke()
        ctx.set_line_width(12); ctx.move_to(kx, ky); ctx.line_to(fx, fy); ctx.stroke()
        if not dark:
            ctx.set_line_width(3)
            for f in (0.4, 0.7, 0.95):
                px, py = lerp(kx, fx, f), lerp(ky, fy, f)
                ctx.move_to(px, py); ctx.line_to(px + 8, py - 10); ctx.stroke()
    legs(True)
    # wedge body (wings folded like a roof)
    g = cairo.LinearGradient(0, by - 60, 0, by + 50)
    g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.15))); g.add_color_stop_rgba(1, *rgb(pal["dark"]))
    ctx.set_source(g)
    ctx.move_to(-190, by + 20); ctx.curve_to(-150, by - 30, -20, by - 62, 80, by - 50)
    ctx.curve_to(120, by - 44, 140, by - 20, 140, by + 4)
    ctx.curve_to(120, by + 40, -60, by + 50, -170, by + 34); ctx.close_path()
    ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["band"], 0.85))
    for (x0, w) in ((-110, 22), (0, 26)):
        ctx.move_to(x0, by - 70); ctx.line_to(x0 + w, by - 70); ctx.line_to(x0 + w - 30, by + 60); ctx.line_to(x0 - 30, by + 60); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["dark"], 0.6)); ctx.set_line_width(3)
    ctx.move_to(-180, by + 22); ctx.curve_to(-80, by - 6, 20, by - 10, 90, by - 6); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.22); _ellipse(ctx, -30, by - 38, 90, 10, -0.12); ctx.fill()
    ctx.restore()
    # head + big eye
    ctx.set_source_rgba(*rgb(mul(pal["body"], 1.05))); _ellipse(ctx, 132, by + 4, 34, 30); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"])); ctx.arc(130, by - 6, 16, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(134, by - 10, 4, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["dark"])); ctx.set_line_width(3); ctx.move_to(150, by - 14); ctx.line_to(176, by - 30); ctx.stroke()
    legs(False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def foam(ctx, x, y, r, T, a=1.0, grow=1.0, seed=5):
    """Spittle-bug foam blob made of bubbles."""
    if a <= 0 or grow <= 0: return
    rr = random.Random(seed)
    for i in range(int(60 * grow) + 1):
        ang = rr.uniform(0, 2 * math.pi); d = r * math.sqrt(rr.random()) * grow
        bx, by = x + d * math.cos(ang) * 1.15, y + d * math.sin(ang) * 0.8
        br = rr.uniform(0.08, 0.2) * r * (0.9 + 0.1 * math.sin(T * 2 + i))
        ctx.set_source_rgba(1, 1, 1, 0.55 * a); ctx.arc(bx, by, br, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.85, 0.92, 1, 0.9 * a); ctx.set_line_width(2); ctx.arc(bx, by, br, 0, 2 * math.pi); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.arc(bx - br * 0.35, by - br * 0.35, br * 0.22, 0, 2 * math.pi); ctx.fill()

def bus_icon(ctx, x, y, w, a=1.0, col=(240, 190, 70)):
    """Side view city bus, bottom-left at (x, y), width w."""
    if a <= 0: return
    h = w * 0.27
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, x, y - h, w, h * 0.86, h * 0.14); ctx.fill()
    ctx.set_source_rgba(0.15, 0.22, 0.32, a)
    n = 7; ww = (w - 40) / n
    for i in range(n): rrect(ctx, x + 20 + i * ww + 4, y - h + h * 0.12, ww - 8, h * 0.36, 6); ctx.fill()
    for wx in (x + w * 0.18, x + w * 0.82):
        ctx.set_source_rgba(0.1, 0.1, 0.12, a); ctx.arc(wx, y - h * 0.14, h * 0.17, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.6, 0.6, 0.65, a); ctx.arc(wx, y - h * 0.14, h * 0.07, 0, 2 * math.pi); ctx.fill()

def hoop_icon(ctx, x, y, h, a=1.0):
    """Basketball hoop: pole base at (x, y) (ground), rim height h px; rim reaches to the left."""
    if a <= 0: return
    ctx.set_source_rgba(0.75, 0.78, 0.84, a); ctx.set_line_width(14); ctx.move_to(x, y); ctx.line_to(x, y - h - 60); ctx.stroke()
    ctx.set_line_width(10); ctx.move_to(x, y - h - 40); ctx.line_to(x - 50, y - h - 40); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); rrect(ctx, x - 64, y - h - 110, 16, 140, 4); ctx.fill()
    ctx.set_source_rgba(1, 0.45, 0.2, a); ctx.set_line_width(7); ctx.move_to(x - 56, y - h); ctx.line_to(x - 150, y - h); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.set_line_width(2.5)
    for i in range(5):
        xx = x - 60 - i * 22
        ctx.move_to(xx, y - h); ctx.line_to(xx - 8, y - h + 50); ctx.stroke()

def building_icon(ctx, x, y, w, h, a=1.0, col=(70, 84, 120), win=(255, 220, 140), floors=60):
    """Tall building, bottom-centre (x, y)."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.rectangle(x - w / 2, y - h, w, h); ctx.fill()
    fh = h / floors
    for f in range(floors):
        for k in range(4):
            on = (f * 7 + k * 3) % 5 != 0
            ctx.set_source_rgba(*rgb(win, (0.75 if on else 0.18) * a))
            ctx.rectangle(x - w / 2 + 8 + k * (w - 16) / 4 + 3, y - (f + 1) * fh + fh * 0.25, (w - 16) / 4 - 6, fh * 0.5); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.rectangle(x - w / 2 - 6, y - h - 10, w + 12, 12); ctx.fill()

def rocket_icon(ctx, x, y, s, T, a=1.0, flame=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    if flame > 0:
        fl = 1 + 0.15 * math.sin(T * 30)
        glow(ctx, 0, 140, 120, (255, 150, 60), 0.6 * a * flame)
        ctx.set_source_rgba(1, 0.7, 0.2, 0.9 * a * flame); ctx.move_to(-30, 90); ctx.line_to(0, 90 + 110 * fl); ctx.line_to(30, 90); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.92, 0.93, 0.96, a)
    ctx.move_to(0, -150); ctx.curve_to(50, -100, 46, 40, 40, 90); ctx.line_to(-40, 90); ctx.curve_to(-46, 40, -50, -100, 0, -150); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.9, 0.3, 0.3, a)
    for sx in (-1, 1):
        ctx.move_to(sx * 38, 20); ctx.line_to(sx * 80, 100); ctx.line_to(sx * 38, 86); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.3, 0.6, 0.9, a); ctx.arc(0, -50, 20, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def field_icon(ctx, x, y, w, a=1.0):
    """Soccer field seen at an angle-free top view, centre (x, y), width w."""
    if a <= 0: return
    h = w * 0.36
    ctx.set_source_rgba(0.2, 0.55, 0.28, a); rrect(ctx, x - w / 2, y - h / 2, w, h, 8); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.set_line_width(3)
    ctx.rectangle(x - w / 2 + 8, y - h / 2 + 8, w - 16, h - 16); ctx.stroke()
    ctx.move_to(x, y - h / 2 + 8); ctx.line_to(x, y + h / 2 - 8); ctx.stroke()
    ctx.arc(x, y, h * 0.18, 0, 2 * math.pi); ctx.stroke()
    for sx in (-1, 1):
        ctx.rectangle(x + sx * (w / 2 - 8) - (sx > 0) * w * 0.14, y - h * 0.28, w * 0.14, h * 0.56); ctx.stroke()

def acacia(ctx, x, y, s, a=1.0, col=(40, 34, 30)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0); ctx.line_to(0, -120); ctx.line_to(-40, -170); ctx.stroke()
    ctx.move_to(0, -120); ctx.line_to(46, -176); ctx.stroke()
    _ellipse(ctx, 0, -190, 150, 34); ctx.fill()
    ctx.restore()

def trophy_icon(ctx, x, y, s, a=1.0, col=(246, 200, 80)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col, a))
    ctx.move_to(-70, -100); ctx.line_to(70, -100); ctx.curve_to(70, -10, 40, 20, 0, 24); ctx.curve_to(-40, 20, -70, -10, -70, -100); ctx.close_path(); ctx.fill()
    ctx.set_line_width(12)
    for sx in (-1, 1):
        ctx.arc(sx * 72, -60, 30, (math.pi / 2 if sx < 0 else -math.pi / 2), (3 * math.pi / 2 if sx < 0 else math.pi / 2)); ctx.stroke()
    ctx.rectangle(-12, 20, 24, 40); ctx.fill(); rrect(ctx, -50, 58, 100, 24, 6); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35 * a); _ellipse(ctx, -30, -60, 10, 30); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- ep10: okapi (+ giraffe variant), leaf, sound waves
OKAPI = dict(top=(58, 26, 24), body=(98, 44, 36), belly=(70, 32, 28), leg=(244, 238, 228), stripe=(70, 34, 30),
             face=(236, 226, 206), muzzle=(44, 30, 30), ear=(176, 104, 96), hoof=(40, 30, 28), tongue=(96, 60, 120),
             spots=None, rump=True)
GIRAFFE = dict(top=(206, 150, 74), body=(230, 182, 104), belly=(244, 222, 176), leg=(236, 196, 128), stripe=None,
               face=(236, 200, 140), muzzle=(150, 104, 62), ear=(210, 160, 100), hoof=(70, 50, 40), tongue=(70, 60, 110),
               spots=(150, 84, 42), rump=False, legk=1.7)
_okr = random.Random(31)
GIR_SPOTS = [(_okr.uniform(-170, 150), _okr.uniform(-60, 50)) for _ in range(30)]

def _ok_leg(ctx, hx, hy, th1, th2, L1, L2, w, pal, a, stripes=True):
    x1, y1 = hx + L1 * math.sin(th1), hy + L1 * math.cos(th1)
    x2, y2 = x1 + L2 * math.sin(th2), y1 + L2 * math.cos(th2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if pal["stripe"]:  # okapi: dark thigh with white bands, white lower leg, dark fetlock ring
        ctx.set_source_rgba(*rgb(pal["body"], a)); ctx.set_line_width(w * 1.25)
        ctx.move_to(hx, hy - 20); ctx.line_to(x1, y1); ctx.stroke()
        ctx.set_source_rgba(*rgb(pal["leg"], a)); ctx.set_line_width(w * 0.8)
        ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
        if stripes:
            ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.set_line_width(7)
            nx, ny = math.cos(th1), -math.sin(th1)
            for f in (0.25, 0.45, 0.65, 0.85):
                px, py = lerp(hx, x1, f), lerp(hy - 10, y1, f)
                hw = w * 0.62
                ctx.set_source_rgba(*rgb(pal["leg"], a)); ctx.move_to(px - nx * hw, py - ny * hw - 4); ctx.line_to(px + nx * hw, py + ny * hw + 4); ctx.stroke()
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*rgb(pal["stripe"], a)); ctx.set_line_width(w * 0.85)
        fx, fy = lerp(x1, x2, 0.82), lerp(y1, y2, 0.82)
        ctx.move_to(fx, fy); ctx.line_to(lerp(x1, x2, 0.9), lerp(y1, y2, 0.9)); ctx.stroke()
    else:
        ctx.set_source_rgba(*rgb(pal["leg"], a)); ctx.set_line_width(w)
        ctx.move_to(hx, hy - 20); ctx.line_to(x1, y1); ctx.stroke()
        ctx.set_line_width(w * 0.7); ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["hoof"], a)); rrect(ctx, x2 - w * 0.45, y2 - 6, w * 1.0, 14, 5); ctx.fill()

def okapi(ctx, x, y, s, T, p=0.0, walk=0.0, a=1.0, flip=False, horns=True, tongue=0.0, lick=0.0, pal=OKAPI,
          neck=1.0, head_dip=0.0, ear_twitch=1.0, calf=False, lick_to=(14, -10)):
    """Okapi (or giraffe with pal=GIRAFFE, neck~2.3), side view facing right, hooves at (x, y). ~470*s tall (okapi).
    p = walk phase (advance with T), walk 0..1. tongue 0..1 sticks the long dark tongue out; lick 0..1 curls it up to the eye.
    head_dip 0..1 lowers the head (browsing / sniffing a calf). calf=True: rounder proportions, no ossicones.
    lick_to = head-local point the curled tongue reaches (eye (14,-10) by default; ear ~ (-20,-34)). GIRAFFE has long legs (legk)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    bob = -6 * walk * abs(math.sin(2 * math.pi * p)) - 2 * math.sin(T * 1.8)
    ctx.translate(0, bob)
    L1, L2, lw = (95, 105, 30) if not calf else (95, 110, 26)
    lk = pal.get("legk", 1.0); L1, L2 = L1 * lk, L2 * lk; ctx.translate(0, -(lk - 1) * 205)
    hipY, shY = -215, -222
    def g(off, front):
        ph = 2 * math.pi * (p + off); A = 0.38 * walk
        th1 = A * math.sin(ph) + (0.02 if front else 0.08)
        th2 = th1 - (0.55 * max(0.0, math.cos(ph)) * walk if front else -0.05 + 0.35 * max(0.0, math.cos(ph)) * walk)
        return th1, th2
    # far legs (darker)
    dp = {k: tuple(int(c * 0.72) for c in v) if isinstance(v, tuple) else v for k, v in pal.items()}
    for off, front, hx in ((0.5, True, 92), (0.0, False, -118)):
        t1, t2 = g(off, front); _ok_leg(ctx, hx - 10, shY if front else hipY, t1, t2, L1, L2, lw, dp, a)
    # tail
    sw = 8 * math.sin(T * 2.3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(pal["top"], a)); ctx.set_line_width(8)
    ctx.move_to(-165, -290); ctx.curve_to(-190, -270, -192 + sw, -230, -186 + sw, -200); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["muzzle"], a)); ctx.set_line_width(14); ctx.move_to(-186 + sw, -210); ctx.line_to(-185 + sw, -190); ctx.stroke()
    # body (shoulders higher than rump)
    def body():
        ctx.move_to(-170, -268)
        ctx.curve_to(-160, -312, -60, -322, 40, -330)
        ctx.curve_to(110, -340, 160, -330, 168, -290)
        ctx.curve_to(176, -240, 140, -200, 90, -198)
        ctx.curve_to(20, -194, -60, -190, -120, -196)
        ctx.curve_to(-165, -200, -182, -230, -170, -268); ctx.close_path()
    body()
    gr = cairo.LinearGradient(0, -340, 0, -190)
    gr.add_color_stop_rgba(0, *rgb(pal["top"], a)); gr.add_color_stop_rgba(0.5, *rgb(pal["body"], a)); gr.add_color_stop_rgba(1, *rgb(pal["belly"], a))
    ctx.set_source(gr); ctx.fill_preserve()
    ctx.save(); ctx.clip(); ctx.new_path()
    if pal["rump"]:  # white horizontal stripes on the hindquarters
        ctx.set_source_rgba(*rgb(pal["leg"], 0.95 * a)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i, yy in enumerate((-292, -270, -248, -226, -206)):
            ctx.set_line_width(9 - i * 0.6); ctx.move_to(-200, yy); ctx.curve_to(-150, yy - 6, -110, yy + 4, -78 + 10 * (i % 2), yy + 10); ctx.stroke()
    if pal["spots"]:
        ctx.set_source_rgba(*rgb(pal["spots"], a))
        for sx, sy in GIR_SPOTS:
            rrect(ctx, sx - 16, -262 + sy - 13, 32, 26, 9); ctx.fill()
    hl = cairo.LinearGradient(0, -340, 0, -290); hl.add_color_stop_rgba(0, 1, 1, 1, 0.16 * a); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(hl); ctx.paint()
    ctx.restore()
    # neck + head
    dip = head_dip
    nb = (120, -300)                                   # neck base
    hx = 190 + 40 * neck * (1 - 0.3 * dip) + 50 * dip
    hy = -330 - 150 * neck * (1 - dip) + 120 * dip * (0.5 + 0.5 * neck) + 4 * math.sin(T * 1.6)
    if calf: hx, hy = hx - 10, hy + 30
    nw = 46 if not pal["spots"] else 40
    ctx.set_source_rgba(*rgb(pal["body"], a))
    ctx.move_to(nb[0] - 40, nb[1] - 30); ctx.curve_to(nb[0], nb[1] - 60, hx - nw * 0.9, hy + 20, hx - nw * 0.6, hy - 10)
    ctx.line_to(hx + nw * 0.35, hy + 26)
    ctx.curve_to(hx - 10, hy + 90, 175, -250, 162, -228); ctx.close_path()
    gn = cairo.LinearGradient(nb[0] - 40, 0, hx + 30, 0)
    gn.add_color_stop_rgba(0, *rgb(pal["top"], a)); gn.add_color_stop_rgba(1, *rgb(pal["body"], a))
    ctx.set_source(gn); ctx.fill_preserve()
    if pal["spots"]:
        ctx.save(); ctx.clip(); ctx.new_path(); ctx.set_source_rgba(*rgb(pal["spots"], a))
        for i in range(10):
            f = i / 9; sx, sy = lerp(nb[0] - 10, hx - 10, f), lerp(nb[1] - 20, hy + 20, f)
            rrect(ctx, sx - 14 + (i % 2) * 14, sy - 12, 26, 24, 8); ctx.fill()
        ctx.restore()
        # mane
        ctx.set_source_rgba(*rgb(pal["muzzle"], a)); ctx.set_line_width(8)
        ctx.move_to(nb[0] - 36, nb[1] - 34); ctx.curve_to(nb[0], nb[1] - 64, hx - nw * 0.9, hy + 16, hx - nw * 0.6, hy - 14); ctx.stroke()
    else:
        ctx.new_path()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(0.35 + 0.55 * dip)
    hs = 1.15 if calf else 1.0; ctx.scale(hs, hs)
    # ears (big, okapi-like)
    tw_ = 0.15 * math.sin(T * 1.1) * ear_twitch * (1 if math.sin(T * 0.7) > 0.6 else 0.2)
    for k, (ex, sc_) in enumerate(((-18, 0.8), (-6, 1.0))):
        ctx.save(); ctx.translate(ex, -22); ctx.rotate(-2.2 + tw_ + 0.15 * k)
        col = pal["body"] if k == 1 else pal["top"]
        ctx.set_source_rgba(*rgb(col, a)); ctx.save(); ctx.scale(1.0, 0.42); ctx.arc(30 * sc_, 0, 34 * sc_, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        if k == 1:
            ctx.set_source_rgba(*rgb(pal["ear"], a)); ctx.save(); ctx.scale(1.0, 0.25); ctx.arc(32, 0, 24, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.restore()
    if horns and not calf:  # ossicones: skin-covered, dark tips
        for ox, lean in ((2, -0.25), (14, -0.15)):
            ctx.save(); ctx.translate(ox, -26); ctx.rotate(lean)
            ctx.set_source_rgba(*rgb(pal["body"] if pal["stripe"] else pal["top"], a)); rrect(ctx, -6, -40, 12, 44, 6); ctx.fill()
            ctx.set_source_rgba(*rgb(pal["muzzle"], a)); ctx.arc(0, -40, 7.5, 0, 2 * math.pi); ctx.fill()
            ctx.restore()
    # skull + long muzzle
    hg = cairo.LinearGradient(0, -30, 0, 40)
    hg.add_color_stop_rgba(0, *rgb(pal["body"], a)); hg.add_color_stop_rgba(1, *rgb(pal["face"], a))
    ctx.set_source(hg)
    ctx.move_to(-30, -10); ctx.curve_to(-30, -40, 20, -40, 40, -22)
    ctx.curve_to(70, -6, 96, 10, 100, 26); ctx.curve_to(102, 44, 80, 48, 60, 44)
    ctx.curve_to(30, 40, -20, 40, -30, 18); ctx.close_path(); ctx.fill()
    if pal["stripe"]:  # white cheek patch, dark nose band
        ctx.set_source_rgba(*rgb(pal["face"], a)); ctx.save(); ctx.translate(10, 18); ctx.scale(1.3, 0.8); ctx.arc(0, 0, 24, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["muzzle"], a))
    ctx.move_to(78, 2); ctx.curve_to(94, 10, 104, 22, 101, 34); ctx.curve_to(96, 44, 82, 46, 72, 44); ctx.curve_to(70, 28, 72, 12, 78, 2); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.6 * a); ctx.arc(92, 20, 3.5, 0, 2 * math.pi); ctx.fill()
    # eye
    ctx.set_source_rgba(0.07, 0.05, 0.05, a); ctx.save(); ctx.translate(14, -10); ctx.scale(1.2, 1.0); ctx.arc(0, 0, 7.5, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.arc(17, -12, 2.4, 0, 2 * math.pi); ctx.fill()
    # tongue
    if tongue > 0:
        mx, my = 92, 42
        L = 150 * tongue
        ex, ey = lick_to
        tx = lerp(mx + L, ex, lick); ty = lerp(my + 30, ey, lick)
        c1x, c1y = mx + 40 + 60 * lick, my + 40 + 30 * lick; c2x, c2y = lerp(tx + 20, 150, lick), lerp(ty, -50, lick)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*rgb(pal["tongue"], a)); ctx.set_line_width(15)
        ctx.move_to(mx, my); ctx.curve_to(c1x, c1y, c2x, c2y, tx, ty); ctx.stroke()
        ctx.set_source_rgba(*rgb(mix(pal["tongue"], (200, 170, 220), 0.35), a * 0.6)); ctx.set_line_width(4)
        ctx.move_to(mx + 4, my - 2); ctx.curve_to(c1x, c1y - 5, c2x, c2y - 5, tx, ty - 3); ctx.stroke()
    ctx.restore()
    # near legs
    for off, front, hx2 in ((0.0, True, 108), (0.5, False, -100)):
        t1, t2 = g(off, front); _ok_leg(ctx, hx2, shY if front else hipY, t1, t2, L1, L2, lw, pal, a)
    ctx.restore()

def leaf(ctx, x, y, s, rot=0.0, a=1.0, col=(96, 180, 90)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(0, 0); ctx.curve_to(20, -26, 60, -26, 80, 0); ctx.curve_to(60, 26, 20, 26, 0, 0); ctx.close_path()
    ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.set_line_width(2.5); ctx.move_to(4, 0); ctx.line_to(74, 0); ctx.stroke()
    ctx.restore()

def jungle(ctx, T, a=1.0, y=1250, col=(40, 90, 60), seed=12):
    """Rainforest backdrop: tree trunks, hanging leaves and light shafts. Draw before the animal."""
    if a <= 0: return
    r = random.Random(seed)
    for i in range(6):  # light shafts
        x = r.uniform(80, W - 80); w = r.uniform(40, 110)
        g = cairo.LinearGradient(0, 300, 0, y)
        sa = 0.10 * a * (0.7 + 0.3 * math.sin(T * 0.8 + i))
        g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0); g.add_color_stop_rgba(0.2, 1, 0.95, 0.7, sa); g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
        ctx.set_source(g); ctx.move_to(x, 300); ctx.line_to(x + w, 300); ctx.line_to(x + w - 160, y); ctx.line_to(x - 160, y); ctx.close_path(); ctx.fill()
    for i in range(5):  # trunks
        x = r.uniform(0, W); w = r.uniform(26, 60)
        tg = cairo.LinearGradient(0, 280, 0, 520); tg.add_color_stop_rgba(0, *rgb(mul(col, 0.55), 0)); tg.add_color_stop_rgba(1, *rgb(mul(col, 0.55), 0.75 * a))
        ctx.set_source(tg); ctx.rectangle(x, 280, w, y - 280); ctx.fill()
    for i in range(26):  # leaves
        lx = r.uniform(-40, W); ly = r.choice([r.uniform(420, 560), r.uniform(1120, 1240)])
        leaf(ctx, lx, ly + 6 * math.sin(T * 1.2 + i), r.uniform(0.9, 1.6), r.uniform(-2.8, 0.3), 0.8 * a, mix(col, (120, 200, 110), r.random() * 0.6))
    ctx.set_source_rgba(*rgb(mul(col, 0.5), 0.9 * a)); ctx.rectangle(0, y, W, H - y); ctx.fill()
    ctx.set_source_rgba(*rgb(mix(col, (140, 210, 120), 0.4), 0.7 * a)); ctx.set_line_width(4); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()

def sound_waves(ctx, x, y, T, col, a=1.0, n=4, spread=0.6, ang=0.0, rmax=260):
    """Expanding arcs from (x, y) toward angle ang (radians): for calls / infrasound."""
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        k = ((T * 0.6) + i / n) % 1.0
        r = 30 + rmax * k
        ctx.set_source_rgba(*rgb(col, a * (1 - k) * 0.9)); ctx.set_line_width(8 * (1 - k) + 2)
        ctx.new_path(); ctx.arc(x, y, r, ang - spread, ang + spread); ctx.stroke()

# ---------------------------------------------------------------- ep11 animals: howler monkey, water boatman, pistol shrimp, blue whale, sperm whale (+ icons)
HOWLER = dict(fur=(58, 36, 28), fur_d=(34, 22, 18), mantle=(150, 96, 52), skin=(40, 30, 30), mouth=(120, 30, 40))

def howler_monkey(ctx, x, y, s, T, howl=0.0, a=1.0, flip=False, pal=HOWLER, hyoid=0.0, hang=0.0):
    """Howler monkey sitting on a branch, facing right. (x, y) = where it sits on the branch; ~420*s tall.
    howl 0..1 opens the mouth and tilts the head up; hyoid 0..1 glows the big throat bone; hang 0..1 shows the tail gripping."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    br = 1 + 0.02 * math.sin(T * 2.2)
    fur, dark = pal["fur"], pal["fur_d"]
    # tail: hangs down from the rump and curls (prehensile)
    ctx.set_source_rgba(*rgb(dark)); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    sw = 12 * math.sin(T * 1.3)
    ctx.move_to(-70, -10); ctx.curve_to(-120, 60, -90 + sw, 170, -40 + sw, 200)
    ctx.curve_to(0 + sw, 220, 10 + sw, 180, -20 + sw, 170); ctx.stroke()
    if hang > 0:
        glow(ctx, -20 + sw, 190, 70, (240, 190, 90), 0.6 * hang)
    # far leg
    ctx.set_source_rgba(*rgb(mul(dark, 0.9))); _ellipse(ctx, 40, -10, 55, 30, 0.2); ctx.fill()
    # body
    g = cairo.LinearGradient(-90, -260, 60, 0); g.add_color_stop_rgba(0, *rgb(mul(fur, 1.2))); g.add_color_stop_rgba(1, *rgb(dark))
    ctx.set_source(g); ctx.save(); ctx.scale(br, br); _ellipse(ctx, -20, -120, 95, 130, -0.15); ctx.restore(); ctx.fill()
    # golden mantle along the flank
    ctx.set_source_rgba(*rgb(pal["mantle"], 0.55)); _ellipse(ctx, -60, -100, 40, 95, -0.2); ctx.fill()
    # near leg + foot on branch
    ctx.set_source_rgba(*rgb(fur)); _ellipse(ctx, 10, -20, 70, 36, 0.15); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["skin"])); _ellipse(ctx, 70, -4, 26, 12); ctx.fill()
    # arm reaching down to the branch
    ctx.set_source_rgba(*rgb(fur)); ctx.set_line_width(34)
    ctx.move_to(30, -190); ctx.curve_to(80, -140, 100, -80, 100, -8); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["skin"])); _ellipse(ctx, 104, -4, 22, 12); ctx.fill()
    # head
    tilt = -0.35 * howl
    ctx.save(); ctx.translate(40, -250); ctx.rotate(tilt)
    # beard / swollen throat
    ctx.set_source_rgba(*rgb(dark)); _ellipse(ctx, 18, 40, 62, 58); ctx.fill()
    if hyoid > 0:
        glow(ctx, 18, 50, 110, (255, 210, 120), 0.7 * hyoid)
        ctx.set_source_rgba(1, 0.86, 0.55, 0.9 * hyoid); _ellipse(ctx, 18, 50, 34, 26); ctx.fill()
        ctx.set_source_rgba(0.5, 0.3, 0.1, 0.9 * hyoid); _ellipse(ctx, 18, 50, 18, 13); ctx.fill()
    g = cairo.LinearGradient(0, -70, 0, 40); g.add_color_stop_rgba(0, *rgb(mul(fur, 1.25))); g.add_color_stop_rgba(1, *rgb(fur))
    ctx.set_source(g); _ellipse(ctx, 0, -10, 62, 60); ctx.fill()
    # bare dark face + muzzle
    ctx.set_source_rgba(*rgb(pal["skin"])); _ellipse(ctx, 34, 0, 40, 34, 0.1); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["skin"], 1.5))); _ellipse(ctx, 58, 14, 22, 18); ctx.fill()
    # mouth (opens when howling)
    m = clamp(howl)
    if m > 0.02:
        ctx.set_source_rgba(*rgb(mul(pal["skin"], 1.5))); _ellipse(ctx, 66, 26, 26 + 6 * m, 14 + 20 * m, 0.25); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["mouth"])); _ellipse(ctx, 70, 28, 16 + 6 * m, 6 + 18 * m, 0.25); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.move_to(62, 14 - 6 * m); ctx.line_to(66, 24 - 6 * m); ctx.line_to(70, 14 - 6 * m); ctx.close_path(); ctx.fill()
    else:
        ctx.set_source_rgba(0, 0, 0, 0.6); ctx.set_line_width(3); ctx.move_to(56, 28); ctx.line_to(76, 24); ctx.stroke()
    # nostrils + eye
    ctx.set_source_rgba(0, 0, 0, 0.7); ctx.arc(74, 8, 3, 0, 2 * math.pi); ctx.fill()
    blink = 1.0 if (T % 3.7) > 0.12 else 0.15
    ctx.set_source_rgba(0.95, 0.75, 0.4, 1); _ellipse(ctx, 40, -14, 10, 9 * blink); ctx.fill()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 1); ctx.arc(42, -14, 5 * blink, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(44, -17, 2, 0, 2 * math.pi); ctx.fill()
    # brow + ear tuft
    ctx.set_source_rgba(*rgb(dark)); ctx.set_line_width(8); ctx.move_to(22, -30); ctx.line_to(56, -28); ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def tree_branch(ctx, x0, x1, y, T, a=1.0, col=(92, 64, 44)):
    """Horizontal jungle branch with leaves, from x0 to x1 at height y."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y + 10); ctx.curve_to((x0 + x1) / 2, y - 6, (x0 + x1) / 2, y + 14, x1, y); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.12 * a); ctx.set_line_width(6); ctx.move_to(x0, y + 2); ctx.line_to(x1, y - 6); ctx.stroke()
    r = random.Random(int(x0) + 7)
    for i in range(9):
        lx = lerp(x0, x1, r.random())
        leaf(ctx, lx, y + r.uniform(-10, 10), r.uniform(0.7, 1.1), r.uniform(-2.6, -0.4) if i % 2 else r.uniform(0.4, 2.6) + 0.05 * math.sin(T + i), a, (80, 160, 80))

BOATMAN = dict(body=(196, 170, 110), dark=(120, 98, 60), stripe=(92, 74, 44), eye=(170, 60, 50), leg=(180, 156, 104))

def water_boatman(ctx, x, y, s, T, a=1.0, flip=False, pal=BOATMAN, row=1.0, sing=0.0):
    """Lesser water boatman (Micronecta), side view facing right, swimming. (x, y) = body centre; ~300*s long.
    row 0..1 = oar-leg stroke; sing 0..1 glows the tiny sound organ at the tail end."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 4 * math.sin(T * 3)); ctx.scale(-s if flip else s, s); ctx.push_group()
    st = math.sin(T * 9) * row
    # hind oar legs (fringed)
    for k, (hx, ph, dk) in enumerate(((-10, 0.0, 0.8), (10, 0.6, 1.0))):
        ang = -0.55 + 0.45 * math.sin(T * 9 + ph) * row
        ctx.save(); ctx.translate(hx, 30); ctx.rotate(ang)
        ctx.set_source_rgba(*rgb(mul(pal["leg"], dk * 1.1))); ctx.set_line_width(11); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(0, 0); ctx.line_to(-80, 10); ctx.line_to(-170, 0); ctx.stroke()
        ctx.set_source_rgba(*rgb(mul(pal["leg"], dk * 1.2), 0.75)); ctx.set_line_width(3)
        for j in range(10): ctx.move_to(-80 - j * 9, 8); ctx.line_to(-88 - j * 9, 26); ctx.stroke()
        ctx.restore()
    # small front legs
    ctx.set_source_rgba(*rgb(pal["leg"])); ctx.set_line_width(6)
    for k in range(2):
        ctx.move_to(70 - k * 25, 25); ctx.line_to(95 - k * 25 + 6 * st, 55); ctx.stroke()
    # body
    g = cairo.LinearGradient(0, -60, 0, 50); g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.1))); g.add_color_stop_rgba(1, *rgb(pal["dark"]))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 130, 52); ctx.fill()
    ctx.save(); _ellipse(ctx, 0, 0, 130, 52); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["stripe"], 0.6)); ctx.set_line_width(5)
    for k in range(6): ctx.move_to(-90 + k * 28, -60); ctx.curve_to(-80 + k * 28, -20, -96 + k * 28, 20, -84 + k * 28, 60); ctx.stroke()
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.25); _ellipse(ctx, -10, -26, 90, 14); ctx.fill()
    # air bubble film on the belly (they carry air)
    ctx.set_source_rgba(0.85, 0.95, 1, 0.35); _ellipse(ctx, -10, 34, 90, 14); ctx.fill()
    # head + eye
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 125, 4, 34, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"])); _ellipse(ctx, 135, -8, 18, 22); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(140, -16, 5, 0, 2 * math.pi); ctx.fill()
    if sing > 0:
        glow(ctx, -125, 10, 70, (240, 190, 90), 0.8 * sing)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

PISTOL = dict(body=(236, 120, 80), dark=(190, 70, 50), claw=(248, 150, 100), tip=(255, 214, 180), eye=(30, 20, 20))

def pistol_shrimp(ctx, x, y, s, T, snap=0.0, a=1.0, flip=False, pal=PISTOL):
    """Pistol (snapping) shrimp, side view facing right, with one oversized claw. (x, y) = body centre; ~520*s long.
    snap 0..1: 0 = claw cocked open, 1 = snapped shut. Returns the claw tip position (for the bubble)."""
    if a <= 0: return (x, y)
    ctx.save(); ctx.translate(x, y + 4 * math.sin(T * 2)); ctx.scale(-s if flip else s, s); ctx.push_group()
    # walking legs
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(6)
    for k in range(5):
        lx = -60 + k * 28; ctx.set_source_rgba(*rgb(pal["dark"], 0.9))
        ctx.move_to(lx, 30); ctx.line_to(lx + 10 + 6 * math.sin(T * 6 + k), 74); ctx.stroke()
    # tail fan
    for k, ang in enumerate((-0.45, -0.15, 0.15, 0.45)):
        ctx.save(); ctx.translate(-200, 10); ctx.rotate(math.pi + ang); ctx.set_source_rgba(*rgb(mul(pal["body"], 0.9 + 0.05 * k)))
        _ellipse(ctx, 38, 0, 42, 14); ctx.fill(); ctx.restore()
    # segmented abdomen (curved) + carapace
    for k in range(5):
        sx = -175 + k * 38
        g = cairo.LinearGradient(0, -40, 0, 40); g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.15))); g.add_color_stop_rgba(1, *rgb(pal["dark"]))
        ctx.set_source(g); _ellipse(ctx, sx, 6 - k * 3, 28, 34 - abs(k - 3) * 2); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 0.15); ctx.set_line_width(3); ctx.move_to(sx + 22, -22); ctx.line_to(sx + 22, 30); ctx.stroke()
    g = cairo.LinearGradient(0, -50, 0, 45); g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.2))); g.add_color_stop_rgba(1, *rgb(pal["dark"]))
    ctx.set_source(g); _ellipse(ctx, 40, -6, 85, 44, -0.05); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.22); _ellipse(ctx, 30, -30, 60, 10); ctx.fill()
    # eye (hidden under the hood, a dark dot) + antennae
    ctx.set_source_rgba(*rgb(pal["eye"])); ctx.arc(110, -24, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(112, -26, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["dark"], 0.9)); ctx.set_line_width(3)
    for k in range(2):
        ctx.move_to(118, -28); ctx.curve_to(170, -80 - 20 * k, 220, -110 + 10 * math.sin(T * 3 + k), 280, -120 + 20 * k); ctx.stroke()
    # small claw
    ctx.set_source_rgba(*rgb(pal["claw"])); ctx.set_line_width(10); ctx.move_to(100, 20); ctx.line_to(150, 40); ctx.stroke()
    _ellipse(ctx, 160, 42, 16, 9, 0.3); ctx.fill()
    # BIG claw
    p = clamp(snap)
    ctx.set_line_width(22); ctx.move_to(90, 10); ctx.line_to(150, 0); ctx.stroke()
    cx, cy = 150, 0
    g = cairo.LinearGradient(cx, -60, cx, 50); g.add_color_stop_rgba(0, *rgb(mul(pal["claw"], 1.1))); g.add_color_stop_rgba(1, *rgb(pal["dark"]))
    ctx.set_source(g); _ellipse(ctx, cx + 70, cy - 5, 80, 46, -0.1); ctx.fill()   # palm
    ctx.set_source_rgba(1, 1, 1, 0.25); _ellipse(ctx, cx + 60, cy - 30, 50, 10, -0.1); ctx.fill()
    # fixed finger (bottom) + moving finger (top, the hammer)
    ctx.set_source_rgba(*rgb(pal["claw"])); ctx.move_to(cx + 130, cy + 10); ctx.curve_to(cx + 175, cy + 14, cx + 205, cy + 2, cx + 215, cy - 10)
    ctx.curve_to(cx + 190, cy + 26, cx + 160, cy + 32, cx + 130, cy + 30); ctx.close_path(); ctx.fill()
    ang = lerp(-0.85, 0.0, p)
    ctx.save(); ctx.translate(cx + 135, cy - 22); ctx.rotate(ang)
    ctx.set_source_rgba(*rgb(mul(pal["claw"], 1.05))); ctx.move_to(0, 0); ctx.curve_to(30, -14, 60, -12, 82, 6)
    ctx.curve_to(60, 16, 30, 18, 0, 16); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["tip"], 0.9)); ctx.arc(76, 6, 6, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    sx = -1 if flip else 1
    return (x + sx * (cx + 225) * s, y + (cy - 4) * s)

def blue_whale(ctx, x, y, s, T, a=1.0, flip=False, col=(84, 120, 160), sing=0.0):
    """Blue whale swimming, facing right. (x, y) = body centre; ~1000*s long. Long slim body, mottled blue-grey,
    flat U-shaped head, throat pleats, tiny dorsal fin far back. Returns the head-tip position."""
    if a <= 0: return (x, y)
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * 0.8)); ctx.scale(-s if flip else s, s); ctx.rotate(0.02 * math.sin(T * 0.8)); ctx.push_group()
    f = math.sin(T * 1.6)
    # tail stock + flukes
    ctx.set_source_rgba(*rgb(mul(col, 0.8)))
    ctx.move_to(-250, -40); ctx.curve_to(-360, -30, -420, -10 + 15 * f, -470, 0 + 25 * f); ctx.line_to(-470, 16 + 25 * f)
    ctx.curve_to(-420, 30 + 10 * f, -350, 40, -250, 45); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(-480, 8 + 25 * f); ctx.rotate(0.22 * f)
    ctx.move_to(0, 0); ctx.curve_to(-14, -50, -50, -95, -34, -110); ctx.curve_to(-14, -80, 10, -36, 16, 0)
    ctx.curve_to(10, 36, -14, 80, -34, 110); ctx.curve_to(-50, 95, -14, 50, 0, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    # body
    def body():
        ctx.move_to(-260, -45); ctx.curve_to(-120, -100, 160, -110, 360, -78)
        ctx.curve_to(460, -62, 520, -30, 530, 0)
        ctx.curve_to(520, 40, 440, 82, 300, 92)
        ctx.curve_to(100, 104, -120, 80, -260, 45); ctx.close_path()
    g = cairo.LinearGradient(0, -110, 0, 100); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.7)))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    r = random.Random(11)
    for _ in range(60):  # mottling
        ctx.set_source_rgba(1, 1, 1, r.uniform(0.05, 0.14)); _ellipse(ctx, r.uniform(-250, 480), r.uniform(-90, 60), r.uniform(6, 16), r.uniform(4, 9)); ctx.fill()
    # throat pleats
    ctx.set_source_rgba(0.9, 0.95, 1, 0.35); ctx.set_line_width(3)
    for k in range(6):
        yy = 40 + k * 10
        ctx.move_to(500 - k * 10, yy - 20); ctx.curve_to(420, yy + 2, 300, yy + 8, 140 + k * 10, yy + 6); ctx.stroke()
    ctx.restore()
    # mouth line + eye
    ctx.set_source_rgba(0.05, 0.08, 0.12, 0.8); ctx.set_line_width(5)
    ctx.move_to(528, 6); ctx.curve_to(480, 14, 400, 22, 340, 16); ctx.stroke()
    ctx.set_source_rgba(0.02, 0.03, 0.05, 1); ctx.arc(330, 4, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(332, 2, 2.5, 0, 2 * math.pi); ctx.fill()
    # small dorsal fin far back + flipper
    ctx.set_source_rgba(*rgb(mul(col, 0.85))); ctx.move_to(-150, -66); ctx.curve_to(-170, -96, -190, -104, -200, -100); ctx.curve_to(-196, -80, -190, -64, -176, -58); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(220, 70); ctx.rotate(0.6 + 0.15 * math.sin(T * 1.4)); _ellipse(ctx, 0, 45, 22, 70); ctx.fill(); ctx.restore()
    # blowhole highlight
    ctx.set_source_rgba(1, 1, 1, 0.15); _ellipse(ctx, 120, -86, 260, 14, -0.04); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    sx = -1 if flip else 1
    return (x + sx * 530 * s, y)

def sperm_whale(ctx, x, y, s, T, a=1.0, flip=False, col=(78, 82, 92), xray=0.0):
    """Sperm whale swimming, facing right. (x, y) = body centre; ~1000*s long. Huge box-shaped head (~1/3 of the body),
    narrow lower jaw, wrinkled skin, dorsal hump. xray 0..1 shows the spermaceti organ glowing in the head.
    Returns the front of the head (where the clicks come out)."""
    if a <= 0: return (x, y)
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * 0.8)); ctx.scale(-s if flip else s, s); ctx.rotate(0.02 * math.sin(T * 0.8)); ctx.push_group()
    f = math.sin(T * 1.5)
    ctx.set_source_rgba(*rgb(mul(col, 0.8)))
    ctx.move_to(-260, -50); ctx.curve_to(-360, -40, -420, -10 + 15 * f, -470, 0 + 25 * f); ctx.line_to(-470, 18 + 25 * f)
    ctx.curve_to(-420, 34 + 10 * f, -350, 48, -260, 55); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(-480, 8 + 25 * f); ctx.rotate(0.22 * f)
    ctx.move_to(0, 0); ctx.curve_to(-14, -55, -55, -100, -36, -120); ctx.curve_to(-14, -86, 10, -40, 16, 0)
    ctx.curve_to(10, 40, -14, 86, -36, 120); ctx.curve_to(-55, 100, -14, 55, 0, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    def body():
        ctx.move_to(-270, -55)
        ctx.curve_to(-180, -95, -60, -110, 40, -120)                  # back
        ctx.line_to(150, -135); ctx.curve_to(300, -145, 470, -140, 515, -110)   # top of the box head
        ctx.curve_to(540, -80, 540, 40, 510, 70)                      # blunt front
        ctx.curve_to(420, 95, 260, 110, 120, 112)
        ctx.curve_to(-60, 110, -180, 80, -270, 60); ctx.close_path()
    g = cairo.LinearGradient(0, -145, 0, 115); g.add_color_stop_rgba(0, *rgb(mul(col, 1.2))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.65)))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    ctx.set_source_rgba(0, 0, 0, 0.18); ctx.set_line_width(3)   # wrinkles on the back half
    for k in range(9):
        xx = -230 + k * 34
        ctx.move_to(xx, -90); ctx.curve_to(xx + 10, -40, xx - 8, 20, xx + 6, 90); ctx.stroke()
    if xray > 0:
        glow(ctx, 340, -60, 230, (255, 210, 120), 0.6 * xray)
        ctx.set_source_rgba(1, 0.86, 0.5, 0.75 * xray); _ellipse(ctx, 340, -70, 170, 50, 0.02); ctx.fill()
        ctx.set_source_rgba(1, 0.95, 0.8, 0.6 * xray); _ellipse(ctx, 330, 10, 150, 30); ctx.fill()
    ctx.restore()
    # head highlight
    ctx.set_source_rgba(1, 1, 1, 0.13); _ellipse(ctx, 330, -125, 170, 12); ctx.fill()
    # narrow lower jaw with teeth
    ctx.set_source_rgba(*rgb(mul(col, 1.35))); ctx.move_to(130, 108); ctx.curve_to(260, 120, 400, 112, 440, 96)
    ctx.curve_to(420, 108, 280, 130, 140, 122); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.95, 0.94, 0.88, 0.9)
    for k in range(7): ctx.move_to(200 + k * 32, 108); ctx.line_to(206 + k * 32, 98); ctx.line_to(212 + k * 32, 109); ctx.close_path(); ctx.fill()
    # eye near the jaw corner + dorsal hump + flipper
    ctx.set_source_rgba(0.02, 0.02, 0.04, 1); ctx.arc(120, 70, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(122, 68, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.9))); ctx.move_to(-110, -96); ctx.curve_to(-130, -126, -160, -122, -175, -86); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(60, 100); ctx.rotate(0.6 + 0.15 * math.sin(T * 1.4)); _ellipse(ctx, 0, 30, 18, 46); ctx.fill(); ctx.restore()
    # blowhole at the front-left of the head
    ctx.set_source_rgba(0, 0, 0, 0.4); _ellipse(ctx, 500, -122, 10, 4); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    sx = -1 if flip else 1
    return (x + sx * 540 * s, y - 30 * s)

def squid(ctx, x, y, s, T, a=1.0, flip=False, col=(220, 120, 110)):
    """Squid swimming left-to-right, mantle first. (x, y) = mantle centre; ~360*s long."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ctx.set_source_rgba(*rgb(mul(col, 0.85))); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(6):
        off = (k - 2.5) * 9
        ctx.move_to(-60, off); ctx.curve_to(-110, off * 1.4 + 10 * math.sin(T * 4 + k), -150, off * 2 + 12 * math.sin(T * 3 + k), -190, off * 2.4); ctx.stroke()
    g = cairo.LinearGradient(0, -40, 0, 40); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.75)))
    ctx.set_source(g); ctx.move_to(-70, -34); ctx.curve_to(40, -44, 130, -20, 170, 0); ctx.curve_to(130, 20, 40, 44, -70, 34); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(col)); ctx.move_to(120, -10); ctx.line_to(175, -50); ctx.line_to(160, 0); ctx.line_to(175, 50); ctx.line_to(120, 10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(-50, -8, 12, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.08, 1); ctx.arc(-50, -8, 7, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def small_fish(ctx, x, y, s, T, a=1.0, flip=False, col=(120, 200, 220), dazed=0.0):
    """Simple little fish facing right; dazed 0..1 tilts it and adds spinning stars."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.6 * dazed * math.sin(T * 3)); ctx.scale(-s if flip else s, s)
    ctx.set_source_rgba(*rgb(mul(col, 0.8), a)); ctx.move_to(-40, 0); ctx.line_to(-75, -26 + 6 * math.sin(T * 8)); ctx.line_to(-75, 26 + 6 * math.sin(T * 8)); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, -30, 0, 30); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.7), a))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 55, 30); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(28, -6, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.08, a)
    if dazed > 0.3:
        ctx.set_line_width(3); ctx.move_to(23, -11); ctx.line_to(33, -1); ctx.move_to(33, -11); ctx.line_to(23, -1); ctx.stroke()
    else:
        ctx.arc(30, -6, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    if dazed > 0:
        for k in range(3):
            ang = T * 4 + k * 2.1
            sx, sy = x + 50 * s * math.cos(ang), y - 60 * s + 14 * s * math.sin(ang)
            ctx.set_source_rgba(1, 0.9, 0.4, a * dazed); ctx.save(); ctx.translate(sx, sy); ctx.scale(max(s, 1e-3), max(s, 1e-3))
            for i in range(5):
                aa = i / 5 * 2 * math.pi - math.pi / 2; aa2 = aa + math.pi / 5
                (ctx.move_to if i == 0 else ctx.line_to)(12 * math.cos(aa), 12 * math.sin(aa)); ctx.line_to(5 * math.cos(aa2), 5 * math.sin(aa2))
            ctx.close_path(); ctx.fill(); ctx.restore()

def car_icon(ctx, x, y, w, a=1.0, col=(240, 120, 90)):
    """Small car side view, bottom centre at (x, y), width w."""
    if a <= 0: return
    h = w * 0.42
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, x - w / 2, y - h * 0.62, w, h * 0.42, h * 0.12); ctx.fill()
    ctx.move_to(x - w * 0.3, y - h * 0.6); ctx.curve_to(x - w * 0.2, y - h, x + w * 0.2, y - h, x + w * 0.3, y - h * 0.6); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.6, 0.8, 0.95, 0.8 * a); ctx.move_to(x - w * 0.22, y - h * 0.62); ctx.curve_to(x - w * 0.15, y - h * 0.92, x + w * 0.15, y - h * 0.92, x + w * 0.22, y - h * 0.62); ctx.close_path(); ctx.fill()
    for wx in (x - w * 0.28, x + w * 0.28):
        ctx.set_source_rgba(0.1, 0.1, 0.12, a); ctx.arc(wx, y - h * 0.2, h * 0.2, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.6, 0.6, 0.65, a); ctx.arc(wx, y - h * 0.2, h * 0.08, 0, 2 * math.pi); ctx.fill()

def sun_icon(ctx, x, y, r, T, a=1.0):
    if a <= 0: return
    glow(ctx, x, y, r * 2.4, (255, 190, 80), 0.6 * a)
    ctx.set_source_rgba(1, 0.8, 0.3, a); ctx.set_line_width(r * 0.14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(12):
        aa = i / 12 * 2 * math.pi + T * 0.3
        ctx.move_to(x + r * 1.2 * math.cos(aa), y + r * 1.2 * math.sin(aa)); ctx.line_to(x + r * 1.5 * math.cos(aa), y + r * 1.5 * math.sin(aa)); ctx.stroke()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r); g.add_color_stop_rgba(0, 1, 0.95, 0.7, a); g.add_color_stop_rgba(1, 1, 0.6, 0.15, a)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def thermometer(ctx, x, y, h, k, a=1.0, col=(255, 110, 70)):
    """Vertical thermometer, bulb centre at (x, y), height h; k 0..1 fill."""
    if a <= 0: return
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); rrect(ctx, x - 26, y - h, 52, h, 26); ctx.fill(); ctx.arc(x, y, 46, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(x, y, 34, 0, 2 * math.pi); ctx.fill()
    fh = (h - 30) * clamp(k); rrect(ctx, x - 14, y - fh - 10, 28, fh + 20, 14); ctx.fill()
    glow(ctx, x, y - fh, 90, col, 0.5 * a * clamp(k))

def bubble(ctx, x, y, r, a=1.0, flash=0.0):
    """Cavitation bubble; flash 0..1 = bright light at collapse."""
    if a <= 0: return
    ctx.set_source_rgba(0.8, 0.95, 1, 0.25 * a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8 * a); ctx.set_line_width(max(2, r * 0.06)); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.7 * a); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.18, 0, 2 * math.pi); ctx.fill()
    if flash > 0:
        glow(ctx, x, y, r * 4 + 60, (255, 240, 200), 0.9 * flash); glow(ctx, x, y, r * 1.5 + 20, (255, 255, 255), flash)

def ear_icon(ctx, x, y, s, a=1.0, col=(240, 200, 170)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(0, 90); ctx.curve_to(-60, 90, -70, 30, -60, -20); ctx.curve_to(-50, -90, 40, -110, 60, -40)
    ctx.curve_to(75, 10, 30, 30, 20, 60); ctx.curve_to(15, 80, 10, 90, 0, 90); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.set_line_width(10); ctx.new_path(); ctx.arc(0, -20, 34, math.pi, 2.2 * math.pi); ctx.stroke()
    ctx.restore()

def brain_big(ctx, x, y, s, a=1.0, col=(240, 170, 180)):
    """Side-view brain blob with folds; ~200*s wide."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 0, 0, 100, 70); ctx.fill(); _ellipse(ctx, 50, 50, 40, 24); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.75), a)); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x0, y0, x1, y1) in ((-70, -20, -20, -40), (-50, 20, 10, 0), (10, -50, 40, -10), (30, 20, 80, 10), (-80, 40, -30, 50), (50, -40, 90, -20)):
        ctx.move_to(x0, y0); ctx.curve_to((x0 + x1) / 2, y0 - 20, (x0 + x1) / 2, y1 + 20, x1, y1); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- ep12: giraffe (full drawing: walk, drink pose, tongue, x-ray), savanna, icons
GIR = dict(top=(204, 144, 70), body=(234, 186, 108), belly=(248, 230, 190), leg=(240, 206, 146), spot=(156, 88, 44),
           face=(242, 210, 156), muzzle=(150, 104, 62), mane=(128, 78, 42), hoof=(66, 48, 38), tongue=(58, 50, 98),
           oss=(84, 58, 40), ear_in=(214, 160, 120))
_gr = random.Random(77)
GIR_BODY_SPOTS = [(_gr.uniform(-190, 180), _gr.uniform(-515, -350), _gr.uniform(15, 21), _gr.uniform(-0.6, 0.6)) for _ in range(40)]

def _gir_patch(ctx, x, y, r, rot):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    for i in range(6):
        aa = i / 6 * 2 * math.pi; rr = r * (0.82 + 0.22 * ((i * 37) % 5) / 4)
        px, py = rr * math.cos(aa) * 1.15, rr * math.sin(aa) * 0.92
        ctx.line_to(px, py) if i else ctx.move_to(px, py)
    ctx.close_path(); ctx.restore()

def _gir_leg(ctx, hx, hy, th1, th2, L1, L2, w, pal, a):
    x1, y1 = hx + L1 * math.sin(th1), hy + L1 * math.cos(th1)
    x2, y2 = x1 + L2 * math.sin(th2), y1 + L2 * math.cos(th2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*rgb(pal["leg"], a)); ctx.set_line_width(w)
    ctx.move_to(hx, hy - 30); ctx.line_to(x1, y1); ctx.stroke()
    ctx.set_line_width(w * 0.62); ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(pal["leg"], 0.86), a)); ctx.arc(x1, y1, w * 0.42, 0, 2 * math.pi); ctx.fill()  # knee
    ctx.set_source_rgba(*rgb(pal["hoof"], a)); rrect(ctx, x2 - w * 0.42, y2 - 10, w * 0.95, 16, 6); ctx.fill()
    return x2, y2

def giraffe_points(s=1.0, drink=0.0, neck=1.0, calf=False):
    """Local (unscaled, facing right, hooves at 0) positions: neck base, head, heart, chest. Multiply by s and add (x, y)."""
    nb = (150, -500 + 45 * drink)
    ln = (300 if calf else 360) * neck * (1 + 0.12 * drink)
    ang = lerp(-1.15, 1.15, drink)
    hd = (nb[0] + ln * math.cos(ang), nb[1] + ln * math.sin(ang))
    return dict(nb=nb, head=hd, ang=ang, heart=(115, -420), len=ln)

def giraffe(ctx, x, y, s, T, p=0.0, walk=0.0, a=1.0, flip=False, pal=GIR, drink=0.0, splay=None, neck=1.0, tongue=0.0, curl=0.0,
            xray=0.0, beat=0.0, calf=False, vert_glow=-1, chew=0.0, eyes=1.0):
    """Giraffe, side view facing right, hooves at (x, y). ~880*s tall standing (head top), ~600*s wide.
    p = walk phase (advance with T), walk 0..1 (1 = trot). drink 0..1 swings the neck down to the ground (front legs splay apart).
    tongue 0..1 sticks the long dark tongue out; curl 0..1 curls its tip up (grabbing a branch).
    xray 0..1 draws the 7 neck vertebrae, the heart and the artery to the brain; beat = heart pulse 0..1; vert_glow = index of a highlighted vertebra.
    calf=True: bigger head, shorter neck (draw it at a smaller s). Use giraffe_points() to find the head / heart in screen space."""
    if a <= 0: return
    if splay is None: splay = drink
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    bob = -8 * walk * abs(math.sin(2 * math.pi * p)) - 2 * math.sin(T * 1.6)
    ctx.translate(0, bob)
    P = giraffe_points(1.0, drink, neck, calf)
    L1, L2, lw = (172, 186, 34) if not calf else (178, 190, 30)
    shY, hipY = -372 + 40 * drink, -360
    def g(off, front):
        ph = 2 * math.pi * (p + off); A = 0.36 * walk
        th1 = A * math.sin(ph) + (0.02 if front else 0.06)
        th2 = th1 - (0.6 * max(0.0, math.cos(ph)) * walk if front else -0.04 + 0.4 * max(0.0, math.cos(ph)) * walk)
        return th1, th2
    dp = dict(pal); dp["leg"] = mul(pal["leg"], 0.74); dp["hoof"] = mul(pal["hoof"], 0.8)
    # far legs
    t1, t2 = g(0.5, True); sp = -0.2 * splay
    k = (L1 + L2) / ((L1 + L2) * math.cos(sp) + 1e-6) if splay > 0 else 1.0
    _gir_leg(ctx, 100, shY, t1 + sp, t2 + sp, L1 * k * (1 - 0.11 * drink), L2 * k * (1 - 0.11 * drink), lw, dp, a)
    t1, t2 = g(0.0, False); _gir_leg(ctx, -132, hipY, t1, t2, L1, L2, lw, dp, a)
    # tail
    sw = 10 * math.sin(T * 2.1)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*rgb(pal["top"], a)); ctx.set_line_width(9)
    ctx.move_to(-188, -455); ctx.curve_to(-212, -420, -214 + sw, -360, -206 + sw, -300); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["mane"], a)); ctx.set_line_width(18); ctx.move_to(-206 + sw, -316); ctx.line_to(-205 + sw, -282); ctx.stroke()
    # neck (drawn before the body so its base hides inside the chest)
    nb, hd, ang = P["nb"], P["head"], P["ang"]
    dx, dy = math.cos(ang), math.sin(ang); nx, ny = -dy, dx
    b0 = (nb[0] - 30, nb[1] + 30)
    wb, wh = (46, 20) if not calf else (40, 22)
    def neck_path():
        ctx.move_to(b0[0] + nx * wb, b0[1] + ny * wb)
        ctx.curve_to(lerp(b0[0], hd[0], 0.5) + nx * (wb + wh) * 0.42, lerp(b0[1], hd[1], 0.5) + ny * (wb + wh) * 0.42,
                     hd[0] + nx * wh * 1.4, hd[1] + ny * wh * 1.4, hd[0] + nx * wh, hd[1] + ny * wh)
        ctx.line_to(hd[0] - nx * wh, hd[1] - ny * wh)
        ctx.curve_to(hd[0] - nx * wh * 1.2, hd[1] - ny * wh * 1.2, lerp(b0[0], hd[0], 0.5) - nx * (wb + wh) * 0.5, lerp(b0[1], hd[1], 0.5) - ny * (wb + wh) * 0.5,
                     b0[0] - nx * wb, b0[1] - ny * wb)
        ctx.close_path()
    neck_path()
    gn = cairo.LinearGradient(b0[0] - nx * wb, b0[1] - ny * wb, b0[0] + nx * wb, b0[1] + ny * wb)
    gn.add_color_stop_rgba(0, *rgb(pal["top"], a)); gn.add_color_stop_rgba(1, *rgb(pal["belly"], a))
    ctx.set_source(gn); ctx.fill_preserve()
    ctx.save(); ctx.clip(); ctx.new_path(); ctx.set_source_rgba(*rgb(pal["spot"], a))
    nseg = 9
    for i in range(nseg + 1):
        f = i / nseg; cx_, cy_ = lerp(b0[0], hd[0], f), lerp(b0[1], hd[1], f)
        ww = lerp(wb, wh, f)
        for side in (-0.45, 0.45):
            o = side * ww + (8 if i % 2 else -8)
            _gir_patch(ctx, cx_ + nx * o, cy_ + ny * o, lerp(17, 9, f), ang + i); ctx.fill()
    ctx.restore()
    # mane along the back of the neck
    ctx.set_source_rgba(*rgb(pal["mane"], a)); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    m0 = (b0[0] - nx * (wb + 2), b0[1] - ny * (wb + 2)); m1 = (hd[0] - nx * (wh + 3), hd[1] - ny * (wh + 3))
    ctx.move_to(lerp(m0[0], m1[0], 0.12), lerp(m0[1], m1[1], 0.12))
    ctx.curve_to(lerp(b0[0], hd[0], 0.5) - nx * (wb + wh) * 0.52, lerp(b0[1], hd[1], 0.5) - ny * (wb + wh) * 0.52, m1[0] - nx * 4, m1[1] - ny * 4, m1[0], m1[1])
    ctx.stroke()
    # body (shoulders higher than rump)
    ctx.save(); ctx.translate(0, 0)
    def body():
        ctx.move_to(-190, -432)
        ctx.curve_to(-176, -480, -80, -500, 20, -512 + 20 * drink)
        ctx.curve_to(100, -528 + 40 * drink, 176, -530 + 40 * drink, 190, -474 + 36 * drink)
        ctx.curve_to(204, -420 + 30 * drink, 172, -362 + 30 * drink, 120, -356 + 24 * drink)
        ctx.curve_to(40, -348, -60, -350, -134, -356)
        ctx.curve_to(-186, -364, -202, -398, -190, -432); ctx.close_path()
    body()
    gr = cairo.LinearGradient(0, -530, 0, -350)
    gr.add_color_stop_rgba(0, *rgb(pal["top"], a)); gr.add_color_stop_rgba(0.5, *rgb(pal["body"], a)); gr.add_color_stop_rgba(1, *rgb(pal["belly"], a))
    ctx.set_source(gr); ctx.fill_preserve()
    ctx.save(); ctx.clip(); ctx.new_path(); ctx.set_source_rgba(*rgb(pal["spot"], a))
    for sx, sy, r, rot in GIR_BODY_SPOTS:
        _gir_patch(ctx, sx, sy + (sx > 40) * 26 * drink, r, rot); ctx.fill()
    hl = cairo.LinearGradient(0, -530, 0, -470); hl.add_color_stop_rgba(0, 1, 1, 1, 0.16 * a); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(hl); ctx.paint()
    ctx.restore(); ctx.restore()
    # head
    hrot = ang + lerp(1.2, 0.3, drink) + (0.12 if calf else 0.0)
    ctx.save(); ctx.translate(*hd); ctx.rotate(hrot)
    hs = 1.3 if calf else 1.0; ctx.scale(hs, hs); ctx.translate(-10, 0)
    tw_ = 0.18 * math.sin(T * 1.3) * (1 if math.sin(T * 0.7) > 0.5 else 0.2)
    for kk, (ex, sc_) in enumerate(((-20, 0.75), (-8, 0.9))):
        ctx.save(); ctx.translate(ex, -20); ctx.rotate(-2.5 + tw_ + 0.2 * kk)
        ctx.set_source_rgba(*rgb(pal["body"] if kk else pal["top"], a)); ctx.save(); ctx.scale(1.0, 0.4); ctx.arc(26 * sc_, 0, 28 * sc_, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        if kk: ctx.set_source_rgba(*rgb(pal["ear_in"], a)); ctx.save(); ctx.scale(1.0, 0.22); ctx.arc(28, 0, 18, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.restore()
    if not calf or True:
        for ox, lean, hgt in ((-2, -0.32, 44), (12, -0.18, 46)):
            hh = hgt * (0.55 if calf else 1.0)
            ctx.save(); ctx.translate(ox, -26); ctx.rotate(lean)
            ctx.set_source_rgba(*rgb(pal["top"], a)); rrect(ctx, -6, -hh, 12, hh + 6, 6); ctx.fill()
            ctx.set_source_rgba(*rgb(pal["oss"], a)); ctx.arc(0, -hh, 8.5, 0, 2 * math.pi); ctx.fill()
            ctx.restore()
    hg = cairo.LinearGradient(0, -34, 0, 44)
    hg.add_color_stop_rgba(0, *rgb(pal["body"], a)); hg.add_color_stop_rgba(1, *rgb(pal["face"], a))
    ctx.set_source(hg)
    jaw = 4 * chew * math.sin(T * 12)
    ctx.move_to(-30, -8); ctx.curve_to(-30, -42, 22, -42, 44, -24)
    ctx.curve_to(72, -8, 98, 8, 104, 24); ctx.curve_to(106, 42 + jaw, 84, 48 + jaw, 64, 44 + jaw)
    ctx.curve_to(30, 42, -20, 40, -30, 18); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["spot"], 0.7 * a)); _gir_patch(ctx, 6, -18, 9, 0.3); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["muzzle"], a))
    ctx.move_to(80, 0); ctx.curve_to(96, 8, 108, 22, 105, 34); ctx.curve_to(100, 44 + jaw, 86, 47 + jaw, 74, 45 + jaw); ctx.curve_to(72, 28, 74, 12, 80, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.6 * a); ctx.arc(96, 18, 3.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.07, 0.05, 0.05, a); ctx.save(); ctx.translate(16, -10); ctx.scale(1.2, max(0.1, eyes)); ctx.arc(0, 0, 8, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    if eyes > 0.5: ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.arc(19, -12, 2.6, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["mane"], a)); ctx.set_line_width(2.5)
    ctx.move_to(8, -20); ctx.curve_to(14, -24, 22, -23, 26, -19); ctx.stroke()  # lash
    if tongue > 0:
        mx, my = 96, 40 + jaw
        L = 190 * tongue
        tx, ty = mx + L * 0.85, my + L * 0.45
        c1x, c1y = mx + L * 0.4, my + L * 0.38
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        def tpath():
            ctx.move_to(mx, my); ctx.curve_to(c1x, c1y, tx - 20, ty, tx, ty)
            if curl > 0: ctx.curve_to(tx + 40 * curl, ty - 10 * curl, tx + 36 * curl, ty - 60 * curl, tx + 6 * curl, ty - 56 * curl)
        tpath(); ctx.set_source_rgba(*rgb(pal["tongue"], a)); ctx.set_line_width(17); ctx.stroke()
        ctx.move_to(mx, my); ctx.curve_to(mx + 10, my + 6, mx + 24, my + 12, mx + 34, my + 16)
        ctx.set_source_rgba(*rgb((214, 120, 140), a)); ctx.set_line_width(15); ctx.stroke()  # pink base
        tpath(); ctx.set_source_rgba(*rgb(mix(pal["tongue"], (190, 170, 230), 0.4), 0.55 * a)); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    # near legs
    t1, t2 = g(0.0, True); sp = 0.42 * splay
    _gir_leg(ctx, 128, shY, t1 + sp, t2 + sp, L1 * k * (1 - 0.11 * drink), L2 * k * (1 - 0.11 * drink), lw, pal, a)
    t1, t2 = g(0.5, False); _gir_leg(ctx, -112, hipY, t1, t2, L1, L2, lw, pal, a)
    # x-ray overlay
    if xray > 0:
        xa = xray * a
        ctx.save()
        neck_path(); ctx.set_source_rgba(0.05, 0.08, 0.16, 0.55 * xa); ctx.fill()
        body(); ctx.set_source_rgba(0.05, 0.08, 0.16, 0.45 * xa); ctx.fill()
        # artery heart -> brain
        hx_, hy_ = P["heart"]
        ctx.set_source_rgba(1, 0.32, 0.3, 0.85 * xa); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(hx_, hy_ - 10); ctx.curve_to(hx_ + 20, hy_ - 60, b0[0] + nx * 22, b0[1] + ny * 22, nb[0] + nx * 20, nb[1] + ny * 20)
        ctx.line_to(hd[0] + nx * 10, hd[1] + ny * 10); ctx.stroke()
        # vertebrae
        for i in range(7):
            f0, f1 = 0.04 + i / 7 * 0.94, 0.04 + (i + 0.82) / 7 * 0.94
            p0 = (lerp(b0[0], hd[0], f0) - nx * 12, lerp(b0[1], hd[1], f0) - ny * 12); p1 = (lerp(b0[0], hd[0], f1) - nx * 12, lerp(b0[1], hd[1], f1) - ny * 12)
            col = (255, 230, 150) if i == vert_glow else (236, 232, 220)
            if i == vert_glow: glow(ctx, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 90, (255, 210, 110), 0.6 * xa)
            ctx.set_source_rgba(*rgb(col, 0.95 * xa)); ctx.set_line_width(lerp(24, 14, i / 6)); ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
            ctx.arc(p1[0], p1[1], lerp(13, 8, i / 6), 0, 2 * math.pi); ctx.fill()
        # brain
        ctx.save(); ctx.translate(*hd); ctx.rotate(hrot)
        ctx.set_source_rgba(1, 0.7, 0.75, 0.9 * xa); _ellipse(ctx, 0, -8, 22, 15); ctx.fill(); ctx.restore()
        pul = 1 + 0.14 * beat
        glow(ctx, hx_, hy_, 120, (255, 70, 70), 0.6 * xa * (0.6 + 0.4 * beat))
        heart(ctx, hx_, hy_ + 8, 0.95 * pul, (230, 50, 60), xa)
        ctx.restore()
    ctx.restore()

def savanna(ctx, T, a=1.0, y=1250, seed=3, trees=True, col=(150, 120, 60)):
    """Savanna backdrop: far hills, acacia silhouettes, grass line. Draw after the BG, before the animals."""
    if a <= 0: return
    r = random.Random(seed)
    ctx.set_source_rgba(*rgb(mul(col, 0.45), 0.55 * a))
    ctx.move_to(0, y - 120)
    for i in range(9): ctx.line_to(i * W / 8, y - 120 - r.uniform(10, 70))
    ctx.line_to(W, y); ctx.line_to(0, y); ctx.close_path(); ctx.fill()
    if trees:
        for i in range(3):
            acacia(ctx, r.uniform(60, W - 60), y - r.uniform(70, 110), r.uniform(0.6, 1.0), 0.75 * a, mul(col, 0.3))
    g = cairo.LinearGradient(0, y, 0, H)
    g.add_color_stop_rgba(0, *rgb(mul(col, 0.75), a)); g.add_color_stop_rgba(0.4, *rgb(mul(col, 0.4), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.2), a))
    ctx.set_source(g); ctx.rectangle(0, y, W, H - y); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(4)
    for i in range(70):
        gx = r.uniform(-10, W + 10); hh = r.uniform(14, 34); sw = 6 * math.sin(T * 1.5 + i)
        ctx.set_source_rgba(*rgb(mix(col, (220, 190, 110), r.random()), 0.8 * a))
        ctx.move_to(gx, y + 6); ctx.curve_to(gx, y - hh * 0.5, gx + sw, y - hh, gx + sw * 1.4, y - hh); ctx.stroke()

def door_icon(ctx, x, y, h, a=1.0, col=(150, 100, 64)):
    """Door, bottom-center at (x, y), height h px."""
    if a <= 0: return
    w = h * 0.45
    ctx.set_source_rgba(*rgb(mul(col, 0.6), a)); rrect(ctx, x - w / 2 - 12, y - h - 12, w + 24, h + 12, 6); ctx.fill()
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0); g.add_color_stop_rgba(0, *rgb(col, a)); g.add_color_stop_rgba(1, *rgb(mul(col, 1.2), a))
    ctx.set_source(g); rrect(ctx, x - w / 2, y - h, w, h, 4); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.18 * a)
    for (yy, hh) in ((0.08, 0.36), (0.52, 0.4)): rrect(ctx, x - w / 2 + w * 0.14, y - h + h * yy, w * 0.72, h * hh, 4); ctx.fill()
    ctx.set_source_rgba(1, 0.85, 0.4, a); ctx.arc(x + w * 0.36, y - h * 0.48, max(4, h * 0.022), 0, 2 * math.pi); ctx.fill()

def plate_icon(ctx, x, y, r, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(0.95, 0.95, 0.97, a); _ellipse(ctx, x, y, r, r * 0.32); ctx.fill()
    ctx.set_source_rgba(0.82, 0.84, 0.88, a); _ellipse(ctx, x, y, r * 0.68, r * 0.2); ctx.fill()

def forearm_icon(ctx, x, y, length, a=1.0, col=(232, 186, 150)):
    """Human forearm + hand lying horizontally, elbow at (x, y), length px to the wrist."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y); ctx.line_to(x + length, y); ctx.set_line_width(length * 0.2); ctx.stroke()
    ctx.save(); ctx.translate(x + length + length * 0.12, y); _ellipse(ctx, 0, 0, length * 0.15, length * 0.11); ctx.fill()
    ctx.set_line_width(length * 0.045)
    for i in range(4):
        yy = (i - 1.5) * length * 0.05; ctx.move_to(length * 0.08, yy); ctx.line_to(length * 0.24, yy); ctx.stroke()
    ctx.restore()

def sock_icon(ctx, x, y, s, a=1.0, col=(120, 170, 230), T=0.0):
    """Compression stocking (knee-high), heel at (x, y)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(-40, -320); ctx.line_to(40, -320); ctx.line_to(38, -60); ctx.curve_to(40, -30, 90, -30, 130, -20)
    ctx.curve_to(160, -12, 160, 20, 130, 22); ctx.line_to(-20, 22); ctx.curve_to(-46, 22, -44, -10, -40, -40); ctx.close_path()
    ctx.set_source_rgba(*rgb(col, a)); ctx.fill_preserve()
    ctx.save(); ctx.clip(); ctx.new_path()
    ctx.set_source_rgba(1, 1, 1, 0.25 * a)
    for i in range(9): ctx.rectangle(-60, -310 + i * 34, 240, 10); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.rectangle(-40, -320, 80, 26); ctx.fill()
    ctx.restore()

def lion_eyes(ctx, x, y, T, a, col=(255, 210, 90)):
    """A predator's glowing eyes in the dark grass."""
    if a <= 0: return
    blink = 1.0 if (T * 0.9) % 3.0 > 0.15 else 0.15
    for dx in (-30, 30):
        glow(ctx, x + dx, y, 44, col, 0.5 * a)
        ctx.save(); ctx.translate(x + dx, y); ctx.scale(1.0, 0.6 * blink); ctx.arc(0, 0, 15, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, a); ctx.save(); ctx.translate(x + dx, y); ctx.scale(0.28, 0.55 * blink); ctx.arc(0, 0, 15, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def heart_organ(ctx, x, y, s, T, a=1.0, beat=0.0, col=(214, 58, 66)):
    """Anatomical-style heart with aorta, centred at (x, y), ~300*s tall. beat 0..1 = pulse."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); k = s * (1 + 0.06 * beat); ctx.scale(k, k)
    glow(ctx, 0, 0, 220, (255, 80, 80), (0.35 + 0.3 * beat) * a)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*rgb(mul(col, 0.8), a)); ctx.set_line_width(40)
    ctx.move_to(-10, -70); ctx.curve_to(-10, -150, 70, -160, 80, -100); ctx.stroke()      # aorta arch
    ctx.set_source_rgba(*rgb((90, 110, 190), a)); ctx.set_line_width(32)
    ctx.move_to(-50, -60); ctx.line_to(-60, -150); ctx.stroke()                            # vein
    ctx.move_to(0, 130); ctx.curve_to(-110, 60, -120, -40, -70, -80); ctx.curve_to(-30, -110, 30, -110, 60, -70)
    ctx.curve_to(110, -20, 90, 70, 0, 130); ctx.close_path()
    g = cairo.LinearGradient(-100, -100, 100, 120); g.add_color_stop_rgba(0, *rgb(mul(col, 1.25), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.75), a))
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.6), a)); ctx.set_line_width(5)
    ctx.move_to(10, -80); ctx.curve_to(-10, -10, 20, 50, 0, 120); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.3 * a); _ellipse(ctx, -50, -40, 18, 30, -0.4); ctx.fill()
    ctx.restore()

def ruler(ctx, x, y, cm, px_cm, a, col=(246, 214, 120), step=10):
    """Horizontal ruler from (x, y), cm long, px_cm pixels per centimetre."""
    if a <= 0: return
    w = cm * px_cm
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, x, y, w, 70, 8); ctx.fill()
    ctx.set_source_rgba(0.2, 0.15, 0.05, a); ctx.set_line_width(2.5)
    for i in range(int(cm) + 1):
        L = 32 if i % 10 == 0 else (22 if i % 5 == 0 else 12)
        if px_cm < 4 and i % 5: continue
        ctx.move_to(x + i * px_cm, y); ctx.line_to(x + i * px_cm, y + L); ctx.stroke()
    font(ctx, 24, True)
    for i in range(step, int(cm) + 1, step):
        s_ = str(i); xx = x + i * px_cm - tw(ctx, s_) / 2
        ctx.move_to(min(xx, x + w - tw(ctx, s_) - 8), y + 60); ctx.show_text(s_)

# ---------------------------------------------------------------- ep13: sloth, elephant seal, Cuvier's beaked whale, painted turtle (+ icons)
SLOTH = dict(fur=(150, 128, 100), fur_d=(110, 92, 70), face=(232, 216, 186), mask=(70, 52, 38), claw=(60, 48, 38))

def _sloth_head(ctx, x, y, r, pal, a, T, eyes=1.0):
    """Round sloth face looking at the viewer, with the dark eye stripes and a gentle smile."""
    ctx.set_source_rgba(*rgb(pal["fur"], a)); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["face"], a)); _ellipse(ctx, x, y + r * 0.1, r * 0.82, r * 0.72); ctx.fill()
    for sx in (-1, 1):
        ctx.set_source_rgba(*rgb(pal["mask"], a))
        ctx.save(); ctx.translate(x + sx * r * 0.36, y - r * 0.02); ctx.rotate(sx * 0.35); _ellipse(ctx, 0, 0, r * 0.34, r * 0.17); ctx.fill(); ctx.restore()
        if eyes > 0.5:
            ctx.set_source_rgba(0.02, 0.02, 0.03, a); ctx.arc(x + sx * r * 0.3, y - r * 0.02, r * 0.09, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.arc(x + sx * r * 0.3 + r * 0.03, y - r * 0.05, r * 0.03, 0, 2 * math.pi); ctx.fill()
        else:
            ctx.set_source_rgba(0.02, 0.02, 0.03, a); ctx.set_line_width(r * 0.05)
            ctx.arc(x + sx * r * 0.3, y - r * 0.04, r * 0.08, 0.2, math.pi - 0.2); ctx.stroke()
    ctx.set_source_rgba(0.15, 0.1, 0.08, a); _ellipse(ctx, x, y + r * 0.2, r * 0.13, r * 0.09); ctx.fill()
    ctx.set_line_width(r * 0.05); ctx.arc(x, y + r * 0.22, r * 0.26, 0.5, math.pi - 0.5); ctx.stroke()

def _sloth_limb(ctx, x0, y0, x1, y1, w, pal, a, claws_dir=-1):
    ctx.set_source_rgba(*rgb(pal["fur_d"], a)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    mx, my = (x0 + x1) / 2 + 12, (y0 + y1) / 2
    ctx.move_to(x0, y0); ctx.curve_to(mx, my, mx, my, x1, y1); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["claw"], a)); ctx.set_line_width(w * 0.16)
    for k in (-1, 0, 1):
        ctx.move_to(x1 + k * w * 0.22, y1); ctx.curve_to(x1 + k * w * 0.22 + w * 0.5, y1 + claws_dir * w * 0.4, x1 + k * w * 0.22 + w * 0.5, y1 + claws_dir * w * 0.8, x1 + k * w * 0.22 + w * 0.1, y1 + claws_dir * w * 0.9); ctx.stroke()

def sloth(ctx, x, y, s, T, a=1.0, flip=False, swim=0.0, pal=SLOTH, eyes=1.0):
    """Three-toed sloth. swim=0: hanging under a branch, (x, y) = branch contact centre, body ~360*s wide below it.
    swim=1: swimming at the surface facing right, (x, y) = body centre; arms make slow long strokes."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    if swim < 0.5:
        sw = 0.05 * math.sin(T * 0.8); ctx.rotate(sw)
        by = 150
        for hx, bx in ((-90, -130), (90, 120)):   # far limbs
            _sloth_limb(ctx, hx * 0.7, by - 20, bx + 25, 0, 44, dict(pal, fur_d=mul(pal["fur_d"], 0.8)), 1, -1)
        g = cairo.LinearGradient(0, by - 90, 0, by + 90); g.add_color_stop_rgba(0, *rgb(mul(pal["fur"], 1.1))); g.add_color_stop_rgba(1, *rgb(mul(pal["fur"], 0.8)))
        ctx.set_source(g); _ellipse(ctx, 0, by, 150, 88); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.08); ctx.set_line_width(4)
        for k in range(9): xx = -120 + k * 30; ctx.move_to(xx, by - 60); ctx.curve_to(xx + 8, by - 20, xx - 6, by + 20, xx + 4, by + 60); ctx.stroke()
        for hx, bx in ((-90, -100), (90, 150)):   # near limbs
            _sloth_limb(ctx, hx, by - 10, bx, 0, 50, pal, 1, -1)
        _sloth_head(ctx, 170, by + 40 + 4 * math.sin(T * 0.9), 74, pal, 1, T, eyes)
    else:
        bob = 6 * math.sin(T * 1.4)
        ctx.translate(0, bob)
        ph = T * 1.6
        def arm(sx0, ang, w, p_):
            ex, ey = sx0 + 130 * math.cos(ang), 50 + 70 * math.sin(ang)
            _sloth_limb(ctx, sx0, 20, ex, ey, w, p_, 1, 1)
        arm(-60, ph + math.pi, 40, dict(pal, fur_d=mul(pal["fur_d"], 0.8)))
        g = cairo.LinearGradient(0, -80, 0, 80); g.add_color_stop_rgba(0, *rgb(mul(pal["fur"], 1.1))); g.add_color_stop_rgba(1, *rgb(mul(pal["fur"], 0.8)))
        ctx.set_source(g); _ellipse(ctx, -20, 10, 170, 70); ctx.fill()
        arm(80, ph, 46, pal)
        _sloth_head(ctx, 180, -30, 70, pal, 1, T, eyes)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

ESEAL = dict(top=(110, 96, 84), body=(140, 124, 108), belly=(176, 160, 140), nose=(100, 84, 74))

def elephant_seal(ctx, x, y, s, T, a=1.0, flip=False, pal=ESEAL, raise_=0.0, swim=0.0):
    """Male elephant seal (big inflatable nose), facing right. (x, y) = belly bottom centre, ~620*s long.
    raise_ 0..1 lifts the front of the body (roaring pose). swim 0..1 bends the tail for underwater swimming."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    br = 1 + 0.03 * math.sin(T * 1.6); r = raise_
    f = math.sin(T * 2.2) * swim
    # rear flippers
    ctx.set_source_rgba(*rgb(mul(pal["top"], 0.85)))
    ctx.save(); ctx.translate(-300, -30); ctx.rotate(0.3 * f)
    for dy, rot in ((-12, -0.35), (10, 0.25)):
        ctx.save(); ctx.translate(0, dy); ctx.rotate(rot); _ellipse(ctx, -45, 0, 50, 16); ctx.fill(); ctx.restore()
    ctx.restore()
    # body
    hx, hy = 250, -150 - 130 * r
    def body():
        ctx.move_to(-300, -50); ctx.curve_to(-260, -150 * br, -60, -200 * br, 80, -190 - 30 * r)
        ctx.curve_to(170, -190 - 60 * r, hx - 40, hy - 50, hx + 20, hy - 30)
        ctx.curve_to(hx + 70, hy - 10, hx + 70, hy + 60, hx + 20, hy + 80)
        ctx.curve_to(220, -40, 200, 0, 120, 0); ctx.curve_to(0, 6, -200, 4, -300, -50); ctx.close_path()
    g = cairo.LinearGradient(0, -230, 0, 0); g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.15))); g.add_color_stop_rgba(1, *rgb(pal["belly"]))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    ctx.set_source_rgba(0, 0, 0, 0.12); ctx.set_line_width(4)
    for k in range(6): xx = 120 + k * 22; ctx.move_to(xx, -200 - 40 * r); ctx.curve_to(xx + 14, -150, xx - 4, -100, xx + 10, -40); ctx.stroke()
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.12); _ellipse(ctx, -60, -170, 170, 18, -0.08); ctx.fill()
    # front flipper
    ctx.set_source_rgba(*rgb(mul(pal["top"], 0.9)))
    ctx.save(); ctx.translate(140, -30); ctx.rotate(0.3 + 0.3 * f); _ellipse(ctx, 0, 20, 26, 50); ctx.fill(); ctx.restore()
    # proboscis drooping over the mouth
    nb = 1 + 0.06 * math.sin(T * 2.4)
    ctx.set_source_rgba(*rgb(pal["nose"]))
    ctx.move_to(hx + 20, hy - 40); ctx.curve_to(hx + 90 * nb, hy - 50, hx + 110 * nb, hy + 10, hx + 90 * nb, hy + 60)
    ctx.curve_to(hx + 80, hy + 80, hx + 56, hy + 70, hx + 56, hy + 50); ctx.curve_to(hx + 60, hy + 20, hx + 40, hy, hx + 20, hy - 6); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.07, 0.8); ctx.arc(hx + 84 * nb, hy + 60, 6, 0, 2 * math.pi); ctx.fill()
    # mouth + eye
    ctx.set_source_rgba(0.25, 0.12, 0.12, 0.9); ctx.set_line_width(5); ctx.move_to(hx + 54, hy + 62); ctx.curve_to(hx + 40, hy + 70, hx + 20, hy + 70, hx + 6, hy + 62); ctx.stroke()
    ctx.set_source_rgba(0.03, 0.03, 0.04, 1); ctx.arc(hx + 6, hy - 14, 11, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(hx + 9, hy - 17, 3.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.07, 0.5)
    for k in range(4): ctx.arc(hx + 40 + (k % 2) * 12, hy + 34 + k * 5, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def beaked_whale(ctx, x, y, s, T, a=1.0, flip=False, col=(120, 104, 92), head=(226, 216, 200)):
    """Cuvier's beaked whale swimming, facing right. (x, y) = body centre; ~1000*s long. Spindle body,
    pale head with a short beak and 'smiling' mouth, white scars, small dorsal fin far back. Returns the beak tip."""
    if a <= 0: return (x, y)
    ctx.save(); ctx.translate(x, y + 8 * math.sin(T * 0.9)); ctx.scale(-s if flip else s, s); ctx.rotate(0.02 * math.sin(T * 0.9)); ctx.push_group()
    f = math.sin(T * 1.8)
    ctx.set_source_rgba(*rgb(mul(col, 0.8)))
    ctx.move_to(-240, -40); ctx.curve_to(-340, -26, -400, -6 + 14 * f, -450, 0 + 24 * f); ctx.line_to(-450, 14 + 24 * f)
    ctx.curve_to(-400, 28 + 10 * f, -330, 36, -240, 40); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(-458, 7 + 24 * f); ctx.rotate(0.22 * f)
    ctx.move_to(0, 0); ctx.curve_to(-14, -46, -46, -88, -30, -100); ctx.curve_to(-12, -74, 10, -34, 14, 0)
    ctx.curve_to(10, 34, -12, 74, -30, 100); ctx.curve_to(-46, 88, -14, 46, 0, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    def body():
        ctx.move_to(-250, -42); ctx.curve_to(-100, -112, 180, -124, 330, -88)
        ctx.curve_to(420, -66, 450, -40, 470, -14)       # melon
        ctx.curve_to(500, -10, 530, -4, 545, 4)          # short beak
        ctx.curve_to(530, 16, 500, 20, 470, 24)
        ctx.curve_to(430, 70, 330, 98, 220, 100)
        ctx.curve_to(60, 104, -120, 80, -250, 42); ctx.close_path()
    g = cairo.LinearGradient(-250, 0, 520, 0)
    g.add_color_stop_rgba(0, *rgb(mul(col, 0.9))); g.add_color_stop_rgba(0.55, *rgb(col)); g.add_color_stop_rgba(0.75, *rgb(mix(col, head, 0.7))); g.add_color_stop_rgba(1, *rgb(head))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    sh = cairo.LinearGradient(0, -120, 0, 100); sh.add_color_stop_rgba(0, 1, 1, 1, 0.12); sh.add_color_stop_rgba(0.6, 0, 0, 0, 0); sh.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    ctx.set_source(sh); ctx.paint()
    r = random.Random(17); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(16):
        sx, sy = r.uniform(-200, 300), r.uniform(-80, 60); L = r.uniform(40, 110); an = r.uniform(-0.4, 0.4)
        ctx.move_to(sx, sy); ctx.line_to(sx + L * math.cos(an), sy + L * math.sin(an)); ctx.stroke()
    ctx.restore()
    ctx.set_source_rgba(0.2, 0.15, 0.12, 0.8); ctx.set_line_width(4)
    ctx.move_to(540, 8); ctx.curve_to(510, 12, 480, 16, 455, 8); ctx.stroke()
    ctx.set_source_rgba(0.02, 0.02, 0.04, 1); ctx.arc(420, -6, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(422, -8, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.85))); ctx.move_to(-110, -84); ctx.curve_to(-130, -124, -150, -130, -170, -128); ctx.curve_to(-160, -100, -152, -84, -140, -76); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(270, 70); ctx.rotate(0.7 + 0.15 * math.sin(T * 1.4)); _ellipse(ctx, 0, 28, 14, 40); ctx.fill(); ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    sx = -1 if flip else 1
    return (x + sx * 545 * s, y)

PTURTLE = dict(shell=(58, 70, 46), seam=(170, 160, 90), edge=(214, 70, 46), skin=(50, 56, 44), stripe=(240, 210, 80), red=(220, 70, 50))

def painted_turtle(ctx, x, y, s, T, a=1.0, flip=False, paddle=1.0, sleep=0.0, pal=PTURTLE):
    """Painted turtle swimming, side view facing right. (x, y) = shell centre; ~520*s long.
    Dark smooth shell with pale seams and red marks on the rim, yellow-striped head and legs.
    paddle 0..1 = leg motion; sleep 0..1 pulls the head in a bit and closes the eyes (winter dormancy)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 3.0 * paddle
    def leg(lx, ly, k, far):
        o = math.sin(ph + k * math.pi) * paddle
        c = mul(pal["skin"], 0.75 if far else 1.0)
        ctx.save(); ctx.translate(lx, ly); ctx.rotate(0.5 + 0.6 * o)
        ctx.set_source_rgba(*rgb(c)); rrect(ctx, -18, 0, 36, 70, 16); ctx.fill()
        ctx.move_to(-28, 60); ctx.line_to(30, 60); ctx.line_to(18, 100); ctx.line_to(-18, 100); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["stripe"], 0.7 if not far else 0.4)); ctx.set_line_width(4); ctx.move_to(-6, 6); ctx.line_to(-6, 60); ctx.stroke()
        ctx.restore()
    leg(-130, 20, 1, True); leg(120, 20, 0, True)
    # tail
    ctx.set_source_rgba(*rgb(pal["skin"])); ctx.move_to(-200, 0); ctx.line_to(-270, 20 + 6 * math.sin(ph)); ctx.line_to(-200, 26); ctx.close_path(); ctx.fill()
    # neck + head
    ext = 1 - 0.55 * sleep
    hx, hy = 200 + 90 * ext, -10 + 4 * math.sin(T * 1.2)
    ctx.set_source_rgba(*rgb(pal["skin"]))
    ctx.move_to(170, -30); ctx.curve_to(200, -40, hx - 40, hy - 34, hx, hy - 30)
    ctx.curve_to(hx + 40, hy - 26, hx + 58, hy - 4, hx + 52, hy + 12); ctx.curve_to(hx + 36, hy + 30, hx - 20, hy + 30, hx - 40, hy + 28)
    ctx.curve_to(210, 30, 190, 30, 170, 30); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["stripe"])); ctx.set_line_width(5)
    for k, dy in enumerate((-16, -2, 12)):
        ctx.move_to(180, dy + 4); ctx.curve_to(hx - 60, hy + dy, hx - 20, hy + dy, hx + 30 - 8 * k, hy + dy * 0.6); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["red"])); ctx.set_line_width(4); ctx.move_to(hx - 40, hy + 22); ctx.line_to(hx - 4, hy + 20); ctx.stroke()
    if sleep < 0.5:
        ctx.set_source_rgba(0.95, 0.8, 0.2, 1); ctx.arc(hx + 16, hy - 10, 8, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.02, 0.02, 0.02, 1); ctx.arc(hx + 17, hy - 10, 4.5, 0, 2 * math.pi); ctx.fill()
    else:
        ctx.set_source_rgba(0.02, 0.02, 0.02, 1); ctx.set_line_width(3); ctx.arc(hx + 16, hy - 12, 7, 0.3, math.pi - 0.3); ctx.stroke()
    # shell
    def dome():
        ctx.move_to(-215, 20); ctx.curve_to(-210, -100, -100, -150, 0, -150); ctx.curve_to(110, -150, 210, -100, 215, 20); ctx.close_path()
    g = cairo.LinearGradient(0, -150, 0, 20); g.add_color_stop_rgba(0, *rgb(mul(pal["shell"], 1.35))); g.add_color_stop_rgba(1, *rgb(mul(pal["shell"], 0.8)))
    dome(); ctx.set_source(g); ctx.fill()
    ctx.save(); dome(); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["seam"], 0.85)); ctx.set_line_width(5)
    for xx in (-110, 0, 110):
        ctx.move_to(xx - 30, -150); ctx.curve_to(xx - 10, -100, xx - 14, -50, xx, 0); ctx.stroke()
    ctx.move_to(-215, -40); ctx.curve_to(-100, -70, 100, -70, 215, -40); ctx.stroke()
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.14); _ellipse(ctx, -30, -120, 110, 16, -0.1); ctx.fill()
    # rim with red marks + yellowish plastron
    ctx.set_source_rgba(*rgb(mul(pal["shell"], 0.7))); rrect(ctx, -222, 6, 444, 26, 13); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["edge"]))
    for k in range(9):
        xx = -195 + k * 48; ctx.move_to(xx, 10); ctx.curve_to(xx + 10, 18, xx + 10, 24, xx, 30); ctx.curve_to(xx + 24, 24, xx + 24, 16, xx + 14, 10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.85, 0.72, 0.32, 1); ctx.move_to(-190, 32); ctx.curve_to(-100, 52, 100, 52, 190, 32); ctx.close_path(); ctx.fill()
    leg(-110, 30, 0, False); leg(140, 30, 1, False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def film_icon(ctx, x, y, s, T, a=1.0, col=(240, 190, 90)):
    """Movie clapperboard, centre (x, y), ~300*s wide; the clapper snaps open/closed."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.12, 0.12, 0.16, a); rrect(ctx, -150, -60, 300, 180, 16); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85 * a); font(ctx, 40, True); ctx.move_to(-110, 40); ctx.show_text("1:30:00")
    op = 0.35 * max(0, math.sin(T * 3))
    ctx.save(); ctx.translate(-150, -66); ctx.rotate(-op)
    ctx.set_source_rgba(0.95, 0.95, 0.95, a); rrect(ctx, 0, -46, 300, 46, 8); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.12, a)
    for k in range(5): ctx.move_to(20 + k * 60, -46); ctx.line_to(50 + k * 60, -46); ctx.line_to(30 + k * 60, 0); ctx.line_to(0 + k * 60, 0); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.restore()

def battery_icon(ctx, x, y, w, level, a=1.0, col=(120, 220, 130)):
    """Horizontal battery, centre (x, y), width w; level 0..1 (turns red when low)."""
    if a <= 0: return
    h = w * 0.45
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.set_line_width(8); rrect(ctx, x - w / 2, y - h / 2, w, h, 16); ctx.stroke()
    rrect(ctx, x + w / 2 + 4, y - h * 0.2, 16, h * 0.4, 5); ctx.fill()
    c = mix((255, 80, 70), col, clamp(level * 3))
    ctx.set_source_rgba(*rgb(c, a)); rrect(ctx, x - w / 2 + 12, y - h / 2 + 12, max(6, (w - 24) * clamp(level)), h - 24, 8); ctx.fill()

def ice_sheet(ctx, y, T, a=1.0, h=70):
    """Frozen lake surface: a pale ice slab whose underside is at y, with cracks and frost sparkle."""
    if a <= 0: return
    g = cairo.LinearGradient(0, y - h, 0, y); g.add_color_stop_rgba(0, 0.92, 0.97, 1, 0.95 * a); g.add_color_stop_rgba(1, 0.7, 0.84, 0.95, 0.9 * a)
    ctx.set_source(g); ctx.rectangle(0, y - h, W, h); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.set_line_width(3); ctx.move_to(0, y - h); ctx.line_to(W, y - h); ctx.stroke()
    r = random.Random(8); ctx.set_source_rgba(0.55, 0.7, 0.85, 0.7 * a); ctx.set_line_width(2)
    for i in range(7):
        x0 = r.uniform(0, W); ctx.move_to(x0, y - h); ctx.line_to(x0 + r.uniform(-30, 30), y - h * 0.5); ctx.line_to(x0 + r.uniform(-40, 40), y); ctx.stroke()
    for i in range(10):
        sx = r.uniform(0, W); glow(ctx, sx, y - h + r.uniform(5, h - 5), 14, (255, 255, 255), a * (0.4 + 0.4 * math.sin(T * 3 + i)))

# ================================================================ STYLES
# Episodes cycle between visual styles (script.json "style"):
#   "neon"      - dark glowing backgrounds, floating particles, lowercase word-by-word captions (original look)
#   "ilustrado" - storybook illustration: layered scenery (jungle, sunset, hills, sky), halftone dot texture,
#                 UPPERCASE captions with one colored highlight word, chunky pill tags. Story-driven.
STYLE = "neon"

_HT = {}
def halftone(ctx, a=0.22, cell=12, col=(0, 0, 0), y0=0, y1=None, grow_down=True):
    """Comic halftone dots (dots grow toward one edge). Cached per settings; cheap to paint every frame."""
    y1 = y1 or H; key = (cell, col, y0, y1, grow_down)
    if key not in _HT:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        c.set_source_rgba(*rgb(col))
        for yy in range(y0, y1, cell):
            f = (yy - y0) / max(1, y1 - y0); f = f if grow_down else 1 - f
            r = cell * 0.5 * (0.15 + 0.85 * f)
            off = (cell / 2) if ((yy // cell) % 2) else 0
            for xx in range(0, W + cell, cell):
                c.arc(xx + off, yy, r, 0, 2 * math.pi); c.fill()
        _HT[key] = s
    ctx.save(); ctx.set_source_surface(_HT[key], 0, 0); ctx.paint_with_alpha(a); ctx.restore()

def sky(ctx, top, bottom, mid=None):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb(top))
    if mid: g.add_color_stop_rgba(0.55, *rgb(mid))
    g.add_color_stop_rgba(1, *rgb(bottom)); ctx.set_source(g); ctx.paint()

def sun(ctx, x, y, r, col=(250, 210, 90), a=1.0):
    glow(ctx, x, y, r * 2.4, col, 0.45 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgba(*rgb(mul(col, 0.85), 0.6 * a))
    for yy in range(int(y - r), int(y + r), 10):
        rr = 4.2 * (yy - (y - r)) / (2 * r)
        for xx in range(int(x - r), int(x + r), 10): ctx.arc(xx + (5 if (yy // 10) % 2 else 0), yy, rr, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def hills(ctx, y, col, amp=60, seed=1, a=1.0, T=0.0):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]
    ctx.move_to(0, H)
    for x in range(0, W + 20, 20):
        yy = y + amp * (0.6 * math.sin(x / 260 + ph[0]) + 0.3 * math.sin(x / 120 + ph[1]) + 0.1 * math.sin(x / 50 + ph[2]))
        ctx.line_to(x, yy)
    ctx.line_to(W, H); ctx.close_path(); ctx.set_source_rgba(*rgb(col, a)); ctx.fill()

def leaf(ctx, x, y, L, ang, col, w=0.32, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.move_to(0, 0); ctx.curve_to(L * 0.3, -L * w, L * 0.75, -L * w * 0.8, L, 0)
    ctx.curve_to(L * 0.75, L * w * 0.8, L * 0.3, L * w, 0, 0); ctx.close_path()
    ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.set_line_width(max(1.5, L * 0.02)); ctx.move_to(0, 0); ctx.line_to(L * 0.95, 0); ctx.stroke()
    ctx.restore()

def fern(ctx, x, y, L, ang, col, T=0.0, a=1.0, n=14):
    """Fern frond from (x, y), length L, pointing at angle ang; sways with T."""
    sway = 0.06 * math.sin(T * 1.3 + x * 0.01)
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang + sway)
    ctx.set_source_rgba(*rgb(mul(col, 0.75), a)); ctx.set_line_width(L * 0.025); ctx.move_to(0, 0)
    ctx.curve_to(L * 0.4, -L * 0.05, L * 0.7, -L * 0.12, L, -L * 0.25); ctx.stroke()
    for i in range(1, n):
        u = i / n; px = L * u; py = -L * 0.25 * u ** 2
        ll = L * 0.28 * (1 - u * 0.75)
        leaf(ctx, px, py, ll, -1.2 - 0.2 * u, col, w=0.22, a=a); leaf(ctx, px, py, ll, 1.0 + 0.2 * u, mul(col, 0.9), w=0.22, a=a)
    ctx.restore()

def palm_fan(ctx, x, y, L, col, T=0.0, a=1.0):
    for k in range(7): fern(ctx, x, y, L, -math.pi / 2 + (k - 3) * 0.42, col, T, a, n=10)

def tree_trunks(ctx, col, n=9, seed=3, a=1.0, y_top=0, y_bot=1500):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(-40, W + 40); w = r.uniform(18, 46)
        ctx.set_source_rgba(*rgb(col, a)); ctx.rectangle(x, y_top, w, y_bot - y_top); ctx.fill()

def canopy(ctx, col, y=0, seed=5, a=1.0, T=0.0, n=26):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(-60, W + 60); yy = y + r.uniform(-40, 160); L = r.uniform(140, 260)
        fern(ctx, x, yy, L, r.uniform(0.2, 1.4) if x < W / 2 else math.pi - r.uniform(0.2, 1.4), col, T, a, n=12)

def bush(ctx, x, y, r, col, seed=0, a=1.0):
    rr = random.Random(seed)
    for k in range(7):
        ang = math.pi + k / 6 * math.pi; d = r * 0.6
        ctx.set_source_rgba(*rgb(mul(col, rr.uniform(0.85, 1.1)), a)); ctx.arc(x + d * math.cos(ang), y + d * 0.6 * math.sin(ang), r * rr.uniform(0.45, 0.6), 0, 2 * math.pi); ctx.fill()

def trunks_layer(ctx, col, n, seed, a, wmin, wmax, y_top=-50, y_bot=1500):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(-40, W + 40); w = r.uniform(wmin, wmax); bend = r.uniform(-30, 30)
        g = cairo.LinearGradient(x, 0, x + w, 0)
        g.add_color_stop_rgba(0, *rgb(mul(col, 1.25), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.8), a))
        ctx.set_source(g)
        ctx.move_to(x, y_bot); ctx.curve_to(x + bend, (y_top + y_bot) / 2, x - bend, y_top + 100, x + w * 0.15, y_top)
        ctx.line_to(x + w * 0.85, y_top); ctx.curve_to(x + w - bend, y_top + 100, x + w + bend, (y_top + y_bot) / 2, x + w, y_bot)
        ctx.close_path(); ctx.fill()

THEMES = {
    "sunset": dict(sky=((16, 44, 46), (230, 150, 60), (28, 60, 34)), sun=(W / 2, 780, 200, (252, 212, 92)),
                   far=(40, 70, 50), near=(12, 32, 24), leaf=(30, 105, 50), leaf2=(18, 70, 36), ground=(26, 80, 38)),
    "night":  dict(sky=((6, 12, 30), (22, 52, 70), (10, 30, 26)), sun=(W * 0.72, 470, 90, (236, 236, 214)),
                   far=(20, 40, 50), near=(6, 16, 18), leaf=(20, 70, 50), leaf2=(10, 44, 34), ground=(14, 44, 32)),
    "day":    dict(sky=((70, 160, 215), (170, 220, 225), (60, 120, 60)), sun=(W * 0.78, 400, 115, (255, 238, 150)),
                   far=(90, 140, 110), near=(30, 70, 40), leaf=(56, 150, 60), leaf2=(34, 104, 44), ground=(60, 140, 60)),
    "dusk":   dict(sky=((40, 20, 60), (230, 110, 90), (40, 30, 50)), sun=(W / 2, 820, 180, (255, 190, 110)),
                   far=(70, 50, 80), near=(24, 14, 34), leaf=(60, 90, 60), leaf2=(36, 56, 40), ground=(40, 60, 44)),
}

def jungle(ctx, T, time_of_day="sunset", clear_center=True):
    """Storybook jungle: sky, dotted sun, 2 layers of trunks, hanging fronds, bushes, framing ferns, halftone.
    Leaves the middle (y 450-1250) open for the animal when clear_center."""
    th = THEMES.get(time_of_day, THEMES["sunset"])
    sky(ctx, th["sky"][0], th["sky"][2], mid=th["sky"][1])
    sx, sy, sr, sc = th["sun"]; sun(ctx, sx, sy, sr, col=sc)
    trunks_layer(ctx, th["far"], 7, 11, 0.55, 14, 30)
    halftone(ctx, a=0.10, cell=14)
    trunks_layer(ctx, th["near"], 5, 12, 0.95, 26, 60)
    for k in range(9):
        bush(ctx, -60 + k * 150, 1330 + 25 * math.sin(k * 1.7), 150, th["leaf2"], seed=k)
    hills(ctx, 1400, th["ground"], amp=30, seed=4)
    canopy(ctx, th["leaf2"], y=-60, seed=7, T=T, n=18)
    canopy(ctx, th["leaf"], y=-120, seed=8, T=T, n=10)
    for k, (x, ang) in enumerate(((-40, -0.55), (120, -1.1), (960, -2.05), (1120, -2.6), (300, -1.35), (760, -1.8))):
        fern(ctx, x, 1700, 520 if k < 4 else 380, ang, th["leaf"] if k % 2 else th["leaf2"], T, n=16)
    for k, x in enumerate((-80, 1160)):
        fern(ctx, x, 700 + 200 * k, 420, -0.25 if k == 0 else math.pi + 0.25, th["leaf2"], T, n=14)
    halftone(ctx, a=0.16, cell=12)
    v = cairo.RadialGradient(W / 2, H * 0.42, 420, W / 2, H * 0.42, 1250)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.55); ctx.set_source(v); ctx.paint()

def pill(ctx, x, y, text, bg=(20, 60, 30), border=(250, 210, 60), fg=(250, 220, 70), a=1.0, size=34):
    """Chunky storybook label (like 'HUEVO FALSO')."""
    if a <= 0: return
    font(ctx, size, True); w = tw(ctx, text) + size * 1.1; h = size * 1.5
    ctx.set_source_rgba(*rgb(bg, a)); rrect(ctx, x - w / 2, y - h / 2, w, h, 8); ctx.fill()
    ctx.set_source_rgba(*rgb(border, a)); ctx.set_line_width(4); rrect(ctx, x - w / 2, y - h / 2, w, h, 8); ctx.stroke()
    ctx.set_source_rgba(*rgb(fg, a)); ctx.move_to(x - tw(ctx, text) / 2, y + size * 0.36); ctx.show_text(text)

def scales(ctx, x0, y0, x1, y1, r, col, a=1.0):
    """Feather/scale pattern (rows of arcs) inside the current clip."""
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(max(2, r * 0.22))
    row = 0; y = y0
    while y < y1:
        off = r if row % 2 else 0
        for x in range(int(x0 - r), int(x1 + r), int(2 * r)):
            ctx.arc(x + off, y, r, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        y += r * 1.1; row += 1

def caption_ilustrado(ctx, t, chunks, hl=(255, 70, 70)):
    """UPPERCASE bold captions, 1-4 words, white with dark drop shadow; *bold/!box words in the highlight color.
    Words pop in one by one (scale 0.8 -> 1)."""
    for (t0, t1, words) in chunks:
        if not (t0 - 0.01 <= t < t1): continue
        out = clamp((t1 - t) / 0.1)
        font(ctx, 64, True)
        texts = [w[0].upper() for w in words]; sizes = [tw(ctx, s) for s in texts]; space = tw(ctx, " ") + 6
        lines, cur, cw = [], [], 0
        for i, s in enumerate(sizes):
            if cur and cw + space + s > 900: lines.append(cur); cur, cw = [], 0
            cur.append(i); cw += (space if cw else 0) + s
        lines.append(cur)
        for li, line in enumerate(lines):
            total = sum(sizes[i] for i in line) + space * (len(line) - 1); x = (W - total) / 2; y = 330 + li * 78
            for i in line:
                ta = t0 + i * 0.11; a = ease((t - ta) / 0.12) * out
                if a > 0:
                    sc = 0.8 + 0.2 * eback((t - ta) / 0.25)
                    ctx.save(); ctx.translate(x + sizes[i] / 2, y - 22); ctx.scale(sc, sc)
                    ctx.set_source_rgba(0, 0, 0, 0.55 * a); ctx.move_to(-sizes[i] / 2 + 4, 22 + 5); ctx.show_text(texts[i])
                    col = hl if words[i][1] else (255, 255, 255)
                    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(-sizes[i] / 2, 22); ctx.show_text(texts[i])
                    ctx.restore()
                x += sizes[i] + space

def studio(ctx, col=(30, 60, 200), floor=(236, 226, 190)):
    """Plain storybook backdrop (like a stage): radial color + halftone, curved floor. For explainer moments
    (comparisons, props, scales, diagrams)."""
    g = cairo.RadialGradient(W / 2, 700, 100, W / 2, 700, 1300)
    g.add_color_stop_rgba(0, *rgb(mul(col, 1.35))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.45))); ctx.set_source(g); ctx.paint()
    halftone(ctx, a=0.22, cell=10, col=(0, 0, 0), grow_down=False)
    fg = cairo.LinearGradient(0, 1250, 0, H); fg.add_color_stop_rgba(0, *rgb(floor)); fg.add_color_stop_rgba(1, *rgb(mul(floor, 0.7)))
    ctx.set_source(fg); ctx.move_to(0, 1290); ctx.curve_to(300, 1240, 780, 1240, W, 1290); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    halftone(ctx, a=0.12, cell=10, col=(80, 60, 30), y0=1240, y1=H)

def underwater(ctx, T, col=(20, 90, 140)):
    """Storybook sea: light rays, kelp, rocks, bubbles, halftone."""
    sky(ctx, mul(col, 1.4), mul(col, 0.35), mid=col)
    for i in range(6):
        x = 100 + i * 180 + 30 * math.sin(T * 0.4 + i)
        g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgba(0, 1, 1, 1, 0.14); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(g); ctx.move_to(x - 25, 0); ctx.line_to(x + 25, 0); ctx.line_to(x + 140, 1400); ctx.line_to(x - 50, 1400); ctx.close_path(); ctx.fill()
    for k, x in enumerate((40, 150, 930, 1040)):
        ctx.set_source_rgba(*rgb((40, 120, 70))); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, H)
        for j in range(1, 9): ctx.line_to(x + 40 * math.sin(T * 1.1 + j * 0.7 + k), H - j * 120)
        ctx.stroke()
        for j in range(2, 9): leaf(ctx, x + 40 * math.sin(T * 1.1 + j * 0.7 + k), H - j * 120, 90, -0.6 if j % 2 else -2.5, (50, 140, 80))
    for k in range(7): bush(ctx, -40 + k * 190, 1480, 130, (60, 70, 90), seed=20 + k)
    halftone(ctx, a=0.16, cell=12)

# ---------------------------------------------------------------- ep14: golden lion tamarin + story props (ilustrado)
def _fur(ctx, cx, cy, rx, ry, col, n=60, seed=1, L=14, a=0.55):
    r = random.Random(seed); ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        ang = r.uniform(0, 2 * math.pi); d = math.sqrt(r.random())
        x, y = cx + rx * d * math.cos(ang), cy + ry * d * math.sin(ang)
        ctx.move_to(x, y); ctx.line_to(x + L * math.cos(ang) * 0.6, y + L * math.sin(ang) * 0.6 + L * 0.4); ctx.stroke()

def tamarin(ctx, x, y, s, T, look=0.0, sick=0.0, mouth_open=0.0):
    """Golden lion tamarin sitting, front view. (x, y) = where it sits (bottom). sick 0..1 dulls the color and droops it."""
    gold = (250, 150, 40); gold2 = (232, 110, 20); face = (90, 50, 60)
    if sick > 0:
        gold = tuple(int(lerp(c, 150, 0.5 * sick)) for c in gold); gold2 = tuple(int(lerp(c, 120, 0.5 * sick)) for c in gold2)
    ctx.save(); ctx.translate(x, y + 4 * math.sin(T * 2)); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.rotate(0.25 * sick)
    # tail hanging down
    ctx.set_source_rgba(*rgb(gold2)); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(40, -20); ctx.curve_to(90, 40, 60 + 20 * math.sin(T), 160, 90 + 25 * math.sin(T * 1.3), 280); ctx.stroke()
    # body
    g = cairo.RadialGradient(-20, -140, 10, 0, -110, 140); g.add_color_stop_rgba(0, *rgb(mul(gold, 1.1))); g.add_color_stop_rgba(1, *rgb(gold2))
    ctx.set_source(g); _ellipse(ctx, 0, -100, 90, 110); ctx.fill()
    _fur(ctx, 0, -100, 80, 100, mul(gold2, 0.8), seed=2)
    # legs/feet
    for sx in (-1, 1):
        ctx.set_source_rgba(*rgb(gold2)); _ellipse(ctx, sx * 55, -20, 40, 26); ctx.fill()
        ctx.set_source_rgba(*rgb(face)); _ellipse(ctx, sx * 70, -2, 22, 10); ctx.fill()
    # arms
    for sx in (-1, 1):
        ctx.set_source_rgba(*rgb(gold)); ctx.set_line_width(28)
        ctx.move_to(sx * 60, -150); ctx.curve_to(sx * 95, -110, sx * 80, -60, sx * 40, -45); ctx.stroke()
        ctx.set_source_rgba(*rgb(face)); _ellipse(ctx, sx * 36, -44, 16, 12); ctx.fill()
    # head: mane
    hy = -250 + 10 * sick
    ctx.save(); ctx.translate(0, hy); ctx.rotate(0.15 * look)
    mane = cairo.RadialGradient(0, 0, 30, 0, 0, 150); mane.add_color_stop_rgba(0, *rgb(mul(gold, 1.15))); mane.add_color_stop_rgba(1, *rgb(gold2))
    ctx.set_source(mane)
    for k in range(22):
        ang = k / 22 * 2 * math.pi; rr = 118 + 14 * math.sin(k * 2.3 + T * 2)
        ctx.arc(rr * 0.55 * math.cos(ang), rr * 0.55 * math.sin(ang) - 6, 62, 0, 2 * math.pi); ctx.fill()
    _fur(ctx, 0, -6, 120, 110, mul(gold2, 0.85), n=90, seed=3, L=18)
    # face
    ctx.set_source_rgba(*rgb(face)); _ellipse(ctx, 0, 14, 62, 72); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(face, 1.35))); _ellipse(ctx, 0, 52, 32, 24); ctx.fill()
    for ex in (-26, 26):
        ctx.set_source_rgba(1, 1, 1, 1); _ellipse(ctx, ex + 3 * look, 2, 20, 22 * (1 - 0.5 * sick)); ctx.fill()
        ctx.set_source_rgba(0.12, 0.06, 0.04, 1); ctx.arc(ex + 3 * look + 3, 4, 13 * (1 - 0.4 * sick), 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.95); ctx.arc(ex + 3 * look + 8, -3, 4.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.05, 0.05, 1); ctx.arc(-8, 44, 3.5, 0, 2 * math.pi); ctx.fill(); ctx.arc(8, 44, 3.5, 0, 2 * math.pi); ctx.fill()
    if mouth_open > 0:
        ctx.set_source_rgba(0.35, 0.05, 0.08, 1); _ellipse(ctx, 0, 64, 12, 10 * mouth_open); ctx.fill()
    else:
        ctx.set_source_rgba(0.1, 0.05, 0.05, 1); ctx.set_line_width(3); ctx.move_to(-10, 62); ctx.curve_to(-4, 62 + 7 * (1 - sick) - 6 * sick, 4, 62 + 7 * (1 - sick) - 6 * sick, 10, 62); ctx.stroke()
    ctx.restore()
    ctx.restore()

def branch(ctx, x0, y0, x1, y1, col=(92, 60, 36), w=34):
    ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0); ctx.curve_to((x0 + x1) / 2, y0 - 20, (x0 + x1) / 2, y1 + 20, x1, y1); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(col, 0.7))); ctx.set_line_width(4)
    for k in range(6):
        u = (k + 0.5) / 6; px, py = lerp(x0, x1, u), lerp(y0, y1, u)
        ctx.move_to(px - 20, py - 6); ctx.line_to(px + 20, py - 2); ctx.stroke()

def person(ctx, x, y, s, T, shirt=(30, 110, 120), skin=(236, 190, 150), hair=(110, 64, 40), badge="BIÓLOGA", wave=0.0):
    """Friendly storybook scientist, waist-up. (x, y) = bottom centre."""
    ctx.save(); ctx.translate(x, y + 3 * math.sin(T * 1.5)); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    g = cairo.LinearGradient(-150, -300, 150, 0); g.add_color_stop_rgba(0, *rgb(mul(shirt, 1.2))); g.add_color_stop_rgba(1, *rgb(mul(shirt, 0.8)))
    ctx.set_source(g); ctx.move_to(-170, 0); ctx.curve_to(-170, -200, -110, -290, 0, -290); ctx.curve_to(110, -290, 170, -200, 170, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(shirt, 0.6))); ctx.set_line_width(4); ctx.move_to(0, -280); ctx.line_to(0, 0); ctx.stroke()
    if badge:
        ctx.set_source_rgba(1, 1, 1, 1); rrect(ctx, 30, -220, 120, 40, 6); ctx.fill()
        ctx.set_source_rgba(0.85, 0.15, 0.15, 1); ctx.rectangle(30, -220, 120, 10); ctx.fill()
        font(ctx, 20, True); ctx.set_source_rgba(0.1, 0.1, 0.1, 1); ctx.move_to(90 - tw(ctx, badge) / 2, -190); ctx.show_text(badge)
    if wave > 0:
        ang = -2.3 + 0.35 * math.sin(T * 8)
        ctx.set_source_rgba(*rgb(shirt)); ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-130, -220); ctx.line_to(-130 + 150 * math.cos(ang), -220 + 150 * math.sin(ang)); ctx.stroke()
        ctx.set_source_rgba(*rgb(skin)); ctx.arc(-130 + 170 * math.cos(ang), -220 + 170 * math.sin(ang), 26, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(skin)); ctx.rectangle(-26, -330, 52, 50); ctx.fill()
    ctx.set_source_rgba(*rgb(hair)); _ellipse(ctx, 0, -405, 98, 110); ctx.fill()
    ctx.set_source_rgba(*rgb(skin)); _ellipse(ctx, 0, -395, 78, 92); ctx.fill()
    ctx.set_source_rgba(*rgb(hair)); ctx.move_to(-82, -420); ctx.curve_to(-60, -500, 60, -510, 84, -420); ctx.curve_to(40, -470, -20, -470, -82, -420); ctx.fill()
    for ex in (-28, 28):
        ctx.set_source_rgba(1, 1, 1, 1); _ellipse(ctx, ex, -400, 15, 17); ctx.fill()
        ctx.set_source_rgba(0.2, 0.35, 0.2, 1); ctx.arc(ex + 2, -398, 9, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 1); ctx.arc(ex + 2, -398, 4.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.75, 0.35, 0.35, 1); ctx.set_line_width(4); ctx.move_to(-20, -350); ctx.curve_to(-8, -338, 8, -338, 20, -350); ctx.stroke()
    ctx.set_source_rgba(1, 0.55, 0.55, 0.4); ctx.arc(-48, -368, 14, 0, 2 * math.pi); ctx.fill(); ctx.arc(48, -368, 14, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def syringe(ctx, x, y, s, ang=0.0, fill=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.85, 0.92, 1, 0.9); rrect(ctx, -90, -24, 180, 48, 10); ctx.fill()
    ctx.set_source_rgba(0.95, 0.75, 0.2, 0.95); rrect(ctx, -86 + 172 * (1 - fill), -18, 172 * fill, 36, 8); ctx.fill()
    ctx.set_source_rgba(0.3, 0.35, 0.45, 1); ctx.rectangle(-130, -6, 40, 12); ctx.fill(); rrect(ctx, -150, -30, 20, 60, 4); ctx.fill()
    ctx.set_source_rgba(0.75, 0.78, 0.82, 1); ctx.rectangle(90, -6, 20, 12); ctx.fill()
    ctx.set_source_rgba(0.9, 0.9, 0.95, 1); ctx.set_line_width(4); ctx.move_to(110, 0); ctx.line_to(180, 0); ctx.stroke()
    ctx.set_source_rgba(0.3, 0.35, 0.45, 0.6); ctx.set_line_width(2)
    for k in range(6): ctx.move_to(-70 + k * 28, -24); ctx.line_to(-70 + k * 28, -10); ctx.stroke()
    ctx.restore()

def mosquito(ctx, x, y, s, T):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.8, 0.9, 1, 0.5)
    for sx in (-1, 1):
        ctx.save(); ctx.rotate(sx * (0.5 + 0.4 * math.sin(T * 60))); _ellipse(ctx, sx * 30, -30, 34, 14); ctx.fill(); ctx.restore()
    ctx.set_source_rgba(0.2, 0.18, 0.16, 1); _ellipse(ctx, 0, 0, 40, 12); ctx.fill(); ctx.arc(46, -4, 12, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(3)
    ctx.move_to(56, -2); ctx.line_to(96, 10); ctx.stroke()
    for k in range(3):
        ctx.move_to(-10 + k * 16, 6); ctx.line_to(-30 + k * 16, 46); ctx.stroke(); ctx.move_to(-10 + k * 16, 6); ctx.line_to(10 + k * 16, 44); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.8)
    for k in range(4): ctx.rectangle(-30 + k * 16, -6, 6, 12); ctx.fill()
    ctx.restore()

def stump(ctx, x, y, s, col=(120, 80, 50)):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(*rgb(col)); ctx.move_to(-60, 0); ctx.line_to(-50, -90); ctx.line_to(50, -90); ctx.line_to(60, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb((220, 180, 120))); _ellipse(ctx, 0, -90, 50, 16); ctx.fill()
    ctx.set_source_rgba(*rgb((170, 120, 70))); ctx.set_line_width(2.5)
    for r in (12, 24, 36): _ellipse(ctx, 0, -90, r, r * 0.32); ctx.stroke()
    ctx.restore()

def crate(ctx, x, y, s, label="ZOO", a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.72, 0.52, 0.3, a); rrect(ctx, -110, -150, 220, 150, 8); ctx.fill()
    ctx.set_source_rgba(0.5, 0.33, 0.18, a); ctx.set_line_width(6)
    for k in range(5): ctx.move_to(-110, -150 + k * 37); ctx.line_to(110, -150 + k * 37); ctx.stroke()
    ctx.set_source_rgba(0.1, 0.08, 0.06, 0.85 * a); rrect(ctx, -60, -120, 120, 70, 10); ctx.fill()
    ctx.set_source_rgba(0.6, 0.6, 0.62, a); ctx.set_line_width(5)
    for k in range(5): ctx.move_to(-48 + k * 24, -120); ctx.line_to(-48 + k * 24, -50); ctx.stroke()
    pill(ctx, 0, -20, label, size=26, a=a)
    ctx.restore()

def sound_waves(ctx, x, y, s, T, col=(255, 230, 120), a=1.0, n=3):
    for k in range(n):
        ph = ((T * 1.2 + k / n) % 1.0)
        ctx.set_source_rgba(*rgb(col, a * (1 - ph))); ctx.set_line_width(7 * s)
        ctx.arc(x, y, (40 + 160 * ph) * s, -0.6, 0.6); ctx.stroke()

# ---------------------------------------------------------------- ep16 animals: barn owl, mouse, wax moth, platypus, elephant, star-nosed mole (+ bucket, seeds)
from math import sin, cos, pi
OWL = dict(back=(214, 164, 92), back_d=(150, 104, 56), face=(250, 244, 236), rim=(196, 136, 74), chest=(252, 240, 222),
           speck=(110, 96, 90), eye=(22, 16, 14), beak=(230, 206, 190))

def barn_owl(ctx, x, y, s, T, a=1.0, fly=0.0, tilt=0.0, blink=True, ears=0.0, pal=OWL):
    """Barn owl, front view. Origin = body centre, about 480*s tall. fly 0..1 spreads and flaps the wings.
    tilt = head tilt (radians). ears 0..1 shows the two ear openings (one higher than the other) as glowing marks."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.push_group()
    br = 1 + 0.015 * sin(T * 2.2)
    # wings
    for sd in (-1, 1):
        ctx.save(); ctx.scale(sd, 1)
        if fly > 0:
            ph = sin(T * 6) * fly
            ctx.translate(70, -40); ctx.rotate(-0.5 * fly + 0.55 * ph)
            ctx.move_to(0, 0); ctx.curve_to(120, -90, 300, -80, 380 * fly + 60, -10)
            ctx.curve_to(300, 40, 260, 60, 220, 70); ctx.line_to(200, 50); ctx.line_to(170, 85); ctx.line_to(140, 62); ctx.line_to(105, 95)
            ctx.curve_to(60, 80, 20, 60, 0, 40); ctx.close_path()
        else:
            ctx.move_to(60, -110); ctx.curve_to(150, -80, 160, 80, 110, 200); ctx.curve_to(90, 230, 60, 230, 50, 190); ctx.close_path()
        g = cairo.LinearGradient(0, -120, 0, 200); g.add_color_stop_rgba(0, *rgb(pal["back"])); g.add_color_stop_rgba(1, *rgb(pal["back_d"]))
        ctx.set_source(g); ctx.fill()
        ctx.restore()
    # body
    ctx.save(); ctx.scale(br, br)
    g = cairo.LinearGradient(0, -150, 0, 220); g.add_color_stop_rgba(0, *rgb(pal["back"])); g.add_color_stop_rgba(1, *rgb(pal["back_d"]))
    ctx.set_source(g); _ellipse(ctx, 0, 40, 130, 190); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["chest"])); _ellipse(ctx, 0, 70, 92, 150); ctx.fill()
    r = random.Random(3)
    for _ in range(26):
        ctx.set_source_rgba(*rgb(pal["speck"], 0.8)); ctx.arc(r.uniform(-70, 70), r.uniform(-20, 190), r.uniform(2.5, 4.5), 0, 2 * pi); ctx.fill()
    ctx.restore()
    # feet
    ctx.set_source_rgba(*rgb((120, 110, 100))); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for fx in (-40, 40):
        for k in (-1, 0, 1): ctx.move_to(fx, 220); ctx.line_to(fx + k * 18, 244); ctx.stroke()
    # head
    ctx.save(); ctx.translate(0, -160); ctx.rotate(tilt)
    g = cairo.LinearGradient(0, -130, 0, 100); g.add_color_stop_rgba(0, *rgb(pal["back"])); g.add_color_stop_rgba(1, *rgb(pal["back_d"]))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 140, 125); ctx.fill()
    def disc(sc):
        ctx.move_to(0, -70 * sc); ctx.curve_to(40 * sc, -125 * sc, 128 * sc, -100 * sc, 122 * sc, -10 * sc)
        ctx.curve_to(116 * sc, 70 * sc, 40 * sc, 110 * sc, 0, 118 * sc)
        ctx.curve_to(-40 * sc, 110 * sc, -116 * sc, 70 * sc, -122 * sc, -10 * sc)
        ctx.curve_to(-128 * sc, -100 * sc, -40 * sc, -125 * sc, 0, -70 * sc); ctx.close_path()
    ctx.set_source_rgba(*rgb(pal["rim"])); disc(1.0); ctx.fill()
    g = cairo.RadialGradient(0, 10, 10, 0, 10, 120); g.add_color_stop_rgba(0, *rgb(pal["face"])); g.add_color_stop_rgba(1, *rgb(mul(pal["face"], 0.9)))
    ctx.set_source(g); disc(0.9); ctx.fill()
    blink_k = 1.0
    if blink:
        ph = (T % 3.7)
        if ph < 0.14: blink_k = 0.15
    for ex in (-46, 46):
        ctx.set_source_rgba(*rgb(pal["eye"])); _ellipse(ctx, ex, -2, 20, 22 * blink_k); ctx.fill()
        if blink_k > 0.5:
            ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(ex + 6, -9, 6, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["beak"])); ctx.move_to(-12, 26); ctx.line_to(12, 26); ctx.line_to(0, 62); ctx.close_path(); ctx.fill()
    if ears > 0:
        for ex, ey in ((-112, -40), (112, 20)):
            glow(ctx, ex, ey, 70, (120, 220, 255), 0.8 * ears)
            ctx.set_source_rgba(0.5, 0.9, 1, ears); ctx.arc(ex, ey, 13, 0, 2 * pi); ctx.fill()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def mouse(ctx, x, y, s, T, a=1.0, run=0.0, flip=False, col=(150, 140, 136)):
    """Small mouse, side view facing right, feet at y. ~200*s long. run 0..1 = scurry."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    bob = -6 * abs(sin(T * 14)) * run
    ctx.translate(0, bob)
    ctx.set_source_rgba(*rgb(mul(col, 0.85))); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-70, -30); ctx.curve_to(-130, -20, -150, -70 + 10 * sin(T * 3), -200, -50); ctx.stroke()
    for k, lx in enumerate((-40, 40)):
        sw = 14 * sin(T * 14 + k * pi) * run
        ctx.set_source_rgba(*rgb(mul(col, 0.7))); _ellipse(ctx, lx + sw, -6, 16, 8); ctx.fill()
    g = cairo.LinearGradient(0, -80, 0, 0); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.85)))
    ctx.set_source(g); _ellipse(ctx, 0, -36, 80, 40); ctx.fill()
    ctx.move_to(50, -60); ctx.curve_to(90, -60, 110, -40, 118, -24); ctx.curve_to(100, -14, 70, -12, 50, -16); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 1.1))); ctx.arc(52, -70, 24, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(0.95, 0.7, 0.72, 1); ctx.arc(52, -70, 14, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.04, 0.04, 1); ctx.arc(86, -44, 6, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(88, -46, 2, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(0.95, 0.6, 0.65, 1); ctx.arc(118, -26, 6, 0, 2 * pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

MOTH = dict(wing=(168, 150, 128), wing_d=(118, 102, 84), edge=(86, 72, 58), body=(140, 120, 96), mark=(92, 78, 62))

def wax_moth(ctx, x, y, s, T, a=1.0, fly=1.0, ang=0.0, pal=MOTH, ears=0.0):
    """Greater wax moth, top view, head up. Origin = thorax. ~320*s wingspan when flying. fly 0 = wings folded (resting)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.push_group()
    fl = abs(sin(T * 16)) * fly
    for sd in (-1, 1):
        ctx.save(); ctx.scale(sd * (1 - 0.55 * fl) if fly > 0 else sd, 1)
        spread = 0.25 + 0.9 * min(fly, 1)
        ctx.rotate(-0.2 + spread * 0.6)
        ctx.move_to(4, -10); ctx.curve_to(60, -40, 150, -30, 160, 10); ctx.curve_to(150, 60, 70, 90, 6, 40); ctx.close_path()
        g = cairo.LinearGradient(0, -20, 160, 40); g.add_color_stop_rgba(0, *rgb(pal["wing"])); g.add_color_stop_rgba(1, *rgb(pal["wing_d"]))
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*rgb(pal["edge"])); ctx.set_line_width(3); ctx.stroke()
        ctx.set_source_rgba(*rgb(pal["mark"], 0.7))
        for mx, my in ((60, 0), (95, 12), (125, 18), (80, 40)): _ellipse(ctx, mx, my, 9, 5); ctx.fill()
        ctx.restore()
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 0, 30, 16, 52); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["body"], 0.75)), ); ctx.set_line_width(2)
    for k in range(5): ctx.move_to(-13, 20 + k * 12); ctx.line_to(13, 20 + k * 12); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(pal["body"], 1.1))); ctx.arc(0, -16, 16, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.06, 1)
    for ex in (-9, 9): ctx.arc(ex, -24, 5, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["edge"])); ctx.set_line_width(3)
    for sd in (-1, 1):
        ctx.move_to(sd * 6, -30); ctx.curve_to(sd * 20, -70, sd * 40, -90, sd * 56, -96 + 4 * sin(T * 3)); ctx.stroke()
    if ears > 0:
        for ex in (-14, 14):
            glow(ctx, ex, 8, 40, (120, 220, 255), 0.9 * ears)
            ctx.set_source_rgba(0.6, 0.95, 1, ears); ctx.arc(ex, 8, 6, 0, 2 * pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

PLATY = dict(body=(132, 92, 60), body_d=(86, 58, 38), belly=(170, 132, 96), bill=(64, 64, 70), bill_hi=(110, 112, 120), foot=(70, 64, 66))

def platypus(ctx, x, y, s, T, a=1.0, swim=1.0, flip=False, eyes_closed=0.0, elec=0.0, pal=PLATY):
    """Platypus side view facing right. Origin = body centre, ~460*s long (bill tip at +230*s).
    swim paddles the front feet; eyes_closed 0..1; elec 0..1 lights the electroreceptor stripes on the bill."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 4 * swim
    ctx.translate(0, 5 * sin(ph * 0.5))
    # tail
    ctx.set_source_rgba(*rgb(pal["body_d"])); ctx.save(); ctx.translate(-150, 6); ctx.rotate(0.08 * sin(ph * 0.5))
    _ellipse(ctx, -50, 0, 80, 30); ctx.fill(); ctx.restore()
    # far feet
    for fx, k in ((70, 0), (-80, 1)):
        sw = 22 * sin(ph + k * pi + 0.8)
        ctx.set_source_rgba(*rgb(mul(pal["foot"], 0.8))); _ellipse(ctx, fx - 10 + sw, 46, 30, 12); ctx.fill()
    g = cairo.LinearGradient(0, -60, 0, 60); g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.1))); g.add_color_stop_rgba(1, *rgb(pal["body_d"]))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 150, 58); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"], 0.7)); _ellipse(ctx, 10, 30, 120, 22); ctx.fill()
    # head
    ctx.set_source(g); _ellipse(ctx, 135, -6, 55, 44); ctx.fill()
    # bill
    ctx.move_to(165, -30); ctx.curve_to(220, -40, 270, -30, 280, -8); ctx.curve_to(282, 10, 250, 20, 170, 16); ctx.close_path()
    gb = cairo.LinearGradient(0, -40, 0, 20); gb.add_color_stop_rgba(0, *rgb(pal["bill_hi"])); gb.add_color_stop_rgba(1, *rgb(pal["bill"]))
    ctx.set_source(gb); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.12, 1); _ellipse(ctx, 255, -20, 5, 3); ctx.fill()
    if elec > 0:
        for row in range(3):
            for k in range(9):
                px = 185 + k * 10 + row * 3; py = -22 + row * 11
                fl = 0.6 + 0.4 * sin(T * 9 + k + row * 2)
                ctx.set_source_rgba(0.55, 0.9, 1, elec * fl); ctx.arc(px, py, 3, 0, 2 * pi); ctx.fill()
        glow(ctx, 225, -10, 90, (120, 220, 255), 0.5 * elec)
    # eye
    if eyes_closed < 0.5:
        ctx.set_source_rgba(0.05, 0.04, 0.04, 1); ctx.arc(150, -18, 7, 0, 2 * pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(152, -20, 2.2, 0, 2 * pi); ctx.fill()
    else:
        ctx.set_source_rgba(0.05, 0.04, 0.04, 1); ctx.set_line_width(3); ctx.new_path(); ctx.arc(150, -20, 7, 0.3, pi - 0.3); ctx.stroke()
    # near feet (webbed)
    for fx, k in ((80, 0), (-70, 1)):
        sw = 26 * sin(ph + k * pi)
        ctx.save(); ctx.translate(fx + sw, 50); ctx.rotate(0.3 * sin(ph + k * pi))
        ctx.set_source_rgba(*rgb(pal["foot"])); ctx.move_to(-10, -10); ctx.line_to(36, 4); ctx.line_to(30, 16); ctx.line_to(18, 10); ctx.line_to(10, 20); ctx.line_to(-6, 12); ctx.close_path(); ctx.fill()
        ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

ELE = dict(body=(150, 150, 156), body_d=(104, 104, 112), ear=(136, 134, 142), ear_in=(176, 150, 156), tusk=(246, 238, 220))

def elephant(ctx, x, y, s, T, a=1.0, walk=0.0, trunk=0.0, sniff=0.0, flip=False, pal=ELE):
    """African elephant side view facing right, feet at y. ~640*s long, ~560*s tall.
    trunk 0 = hanging, 1 = raised up high; sniff 0..1 makes the trunk tip twitch and draws scent wisps."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 3.2 * walk
    bob = -6 * abs(sin(ph)) * walk
    def legd(lx, k, near):
        sw = 26 * sin(ph + k) * walk
        c = pal["body"] if near else mul(pal["body_d"], 0.9)
        ctx.set_source_rgba(*rgb(c)); rrect(ctx, lx - 38 + sw * 0.3, -230 + bob, 76, 230 - (8 * max(0, sin(ph + k)) * walk), 30); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(c, 0.8))); _ellipse(ctx, lx + sw * 0.3, -6, 40, 9); ctx.fill()
    legd(-170, pi, False); legd(150, 0, False)
    ctx.translate(0, bob)
    # tail
    ctx.set_source_rgba(*rgb(pal["body_d"])); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-250, -380); ctx.curve_to(-280, -320, -275 + 8 * sin(T * 2), -270, -272 + 10 * sin(T * 2), -240); ctx.stroke()
    g = cairo.LinearGradient(0, -520, 0, -180); g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.08))); g.add_color_stop_rgba(1, *rgb(pal["body_d"]))
    ctx.set_source(g)
    ctx.move_to(-260, -300); ctx.curve_to(-280, -470, -120, -530, 20, -510); ctx.curve_to(160, -500, 230, -460, 240, -330)
    ctx.curve_to(240, -230, 150, -190, 0, -190); ctx.curve_to(-150, -190, -250, -200, -260, -300); ctx.close_path(); ctx.fill()
    ctx.translate(0, -bob)
    legd(-130, 0, True); legd(190, pi, True)
    ctx.translate(0, bob)
    # head
    hx, hy = 250, -420
    ctx.set_source(g); _ellipse(ctx, hx, hy, 100, 110); ctx.fill()
    # trunk
    tl = trunk; tw_ = 0.25 * sin(T * 11) * sniff
    p0 = (hx + 70, hy + 40)
    p1 = (hx + 130, lerp(hy + 140, hy - 10, tl))
    p2 = (hx + lerp(120, 190, tl), lerp(hy + 260, hy - 160, tl))
    p3 = (hx + lerp(100, 160, tl) + 30 * tw_ * 4, lerp(hy + 380, hy - 260, tl))
    ctx.set_source_rgba(*rgb(pal["body"])); ctx.set_line_width(52); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*p0); ctx.curve_to(*p1, *p2, *p3); ctx.stroke()
    ctx.set_line_width(30); ctx.move_to(*p3); ctx.line_to(p3[0] + (10 if tl > 0.5 else 4), p3[1] + (-14 if tl > 0.5 else 12)); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(pal["body_d"], 0.9), 0.6)); ctx.set_line_width(3)
    for k in range(1, 9):
        q = k / 9; u = 1 - q
        bx = u**3*p0[0] + 3*u*u*q*p1[0] + 3*u*q*q*p2[0] + q**3*p3[0]; by = u**3*p0[1] + 3*u*u*q*p1[1] + 3*u*q*q*p2[1] + q**3*p3[1]
        ctx.new_path(); ctx.arc(bx, by, 18, 0.2, 1.4); ctx.stroke()
    if sniff > 0:
        for k in range(3):
            q = (T * 0.8 + k / 3) % 1.0
            ctx.set_source_rgba(0.75, 1, 0.8, 0.7 * sniff * (1 - q)); ctx.set_line_width(5)
            sx, sy = p3[0] + 60 + 120 * q, p3[1] - 10 + 10 * k
            ctx.move_to(sx, sy)
            for i in range(1, 8): ctx.line_to(sx + i * 12, sy + 8 * sin(i * 1.4 + T * 4))
            ctx.stroke()
    # tusk
    ctx.set_source_rgba(*rgb(pal["tusk"])); ctx.move_to(hx + 60, hy + 70); ctx.curve_to(hx + 100, hy + 150, hx + 150, hy + 160, hx + 180, hy + 130)
    ctx.curve_to(hx + 140, hy + 135, hx + 100, hy + 110, hx + 85, hy + 60); ctx.close_path(); ctx.fill()
    # ear
    ex, ey = hx - 70, hy - 10
    fl = 0.08 * sin(T * 1.6)
    ctx.save(); ctx.translate(ex, ey); ctx.rotate(fl)
    ctx.move_to(0, -110); ctx.curve_to(-170, -150, -200, 40, -120, 140); ctx.curve_to(-80, 190, -20, 140, 10, 90); ctx.close_path()
    ctx.set_source_rgba(*rgb(pal["ear"])); ctx.fill_preserve(); ctx.set_source_rgba(*rgb(pal["body_d"])); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["ear_in"], 0.35)); _ellipse(ctx, -70, 10, 60, 90); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(0.06, 0.05, 0.05, 1); ctx.arc(hx + 40, hy - 30, 9, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(hx + 43, hy - 33, 3, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body_d"])); ctx.set_line_width(4); ctx.new_path(); ctx.arc(hx + 40, hy - 30, 16, pi + 0.4, 2 * pi - 0.4); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

MOLE = dict(fur=(54, 46, 46), fur_d=(30, 26, 28), star=(246, 140, 156), star_d=(214, 96, 120), claw=(232, 214, 200), hand=(226, 170, 160))

def star_nose(ctx, x, y, r, T, a=1.0, pal=MOLE, sensors=0.0, wiggle=1.0):
    """The 22-ray star seen from the front: 11 rays per side around two nostrils. r = outer radius.
    sensors 0..1 sprinkles tiny glowing dots (Eimer's organs)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.push_group()
    for side in (-1, 1):
        for k in range(11):
            ang = (-pi / 2 + (k + 0.5) / 11 * pi) if side > 0 else (pi / 2 + (k + 0.5) / 11 * pi)
            ln = r * (0.88 if k not in (5,) else 0.78) * (1 + 0.04 * sin(T * 12 * wiggle + k * 1.7 + side))
            ctx.save(); ctx.rotate(ang)
            ctx.move_to(r * 0.22, -r * 0.07); ctx.curve_to(ln * 0.6, -r * 0.13, ln, -r * 0.09, ln, 0); ctx.curve_to(ln, r * 0.09, ln * 0.6, r * 0.13, r * 0.22, r * 0.07); ctx.close_path()
            g = cairo.LinearGradient(r * 0.2, 0, ln, 0); g.add_color_stop_rgba(0, *rgb(pal["star_d"])); g.add_color_stop_rgba(1, *rgb(pal["star"]))
            ctx.set_source(g); ctx.fill()
            if sensors > 0:
                for d in range(6):
                    q = 0.35 + d * 0.11
                    ctx.set_source_rgba(1, 0.97, 0.8, sensors * (0.6 + 0.4 * sin(T * 6 + d + k))); ctx.arc(ln * q, 0, r * 0.016, 0, 2 * pi); ctx.fill()
            ctx.restore()
    ctx.set_source_rgba(*rgb(pal["star_d"])); ctx.arc(0, 0, r * 0.26, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(0.3, 0.1, 0.14, 1)
    for nx in (-1, 1): _ellipse(ctx, nx * r * 0.09, 0, r * 0.05, r * 0.08); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def star_mole(ctx, x, y, s, T, a=1.0, dig=0.0, flip=False, pal=MOLE, sensors=0.0, eat=0.0):
    """Star-nosed mole side view facing right, belly at y. ~420*s long. The star sits at the snout tip (+205*s, -60*s).
    dig 0..1 = big shovel hands paddle; eat 0..1 = snout dips down to the ground."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 6 * dig
    # tail
    ctx.set_source_rgba(*rgb(pal["fur_d"])); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-150, -50); ctx.curve_to(-190, -50, -215, -40 + 6 * sin(T * 2), -240, -60); ctx.stroke()
    # back hand
    ctx.set_source_rgba(*rgb(mul(pal["hand"], 0.8))); _ellipse(ctx, 70 + 20 * sin(ph + pi), -6, 34, 16); ctx.fill()
    g = cairo.LinearGradient(0, -150, 0, 0); g.add_color_stop_rgba(0, *rgb(mul(pal["fur"], 1.2))); g.add_color_stop_rgba(1, *rgb(pal["fur_d"]))
    ctx.set_source(g); _ellipse(ctx, -20, -62, 150, 64); ctx.fill()
    # fur sheen
    ctx.set_source_rgba(1, 1, 1, 0.1); _ellipse(ctx, -30, -95, 110, 18); ctx.fill()
    # head / snout
    dip = 40 * eat
    ctx.save(); ctx.translate(110, -66); ctx.rotate(0.35 * eat)
    ctx.set_source(g); ctx.move_to(-20, -50); ctx.curve_to(40, -54, 80, -20, 92, 4); ctx.curve_to(70, 30, 20, 40, -20, 40); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.08, 0.06, 0.06, 1); ctx.arc(30, -18, 3.5, 0, 2 * pi); ctx.fill()
    ctx.restore()
    # star (side view: fan of pink rays)
    sx, sy = 205, -60 + dip * 0.9
    ctx.save(); ctx.translate(sx, sy); ctx.scale(0.42, 1)
    star_nose(ctx, 0, 0, 60, T, pal=pal, sensors=sensors)
    ctx.restore()
    # front hand (big shovel with claws)
    hx = 70 + 24 * sin(ph); hy = -14
    ctx.set_source_rgba(*rgb(pal["hand"])); _ellipse(ctx, hx, hy, 40, 20); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["claw"])); ctx.set_line_width(6)
    for k in range(5): ctx.move_to(hx + 26, hy - 14 + k * 7); ctx.line_to(hx + 50, hy - 12 + k * 8); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(pal["hand"], 0.85))); _ellipse(ctx, -110, -6, 30, 12); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def bucket(ctx, x, y, s, a=1.0, col=(120, 170, 220), holes=True, seeds=0, xray=0.0, seed=1):
    """Closed bucket with a perforated lid, bottom centre at (x, y), ~200*s tall. xray 0..1 shows the seeds inside."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.push_group()
    ctx.move_to(-90, -190); ctx.line_to(90, -190); ctx.line_to(70, 0); ctx.line_to(-70, 0); ctx.close_path()
    g = cairo.LinearGradient(-90, 0, 90, 0); g.add_color_stop_rgba(0, *rgb(mul(col, 0.7))); g.add_color_stop_rgba(0.4, *rgb(mul(col, 1.15))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.6)))
    ctx.set_source(g); ctx.fill()
    if xray > 0 and seeds:
        r = random.Random(seed)
        ctx.save(); ctx.move_to(-80, -170); ctx.line_to(80, -170); ctx.line_to(66, -6); ctx.line_to(-66, -6); ctx.close_path(); ctx.clip()
        ctx.set_source_rgba(0.05, 0.08, 0.12, 0.7 * xray); ctx.paint()
        for i in range(seeds):
            yy = -12 - (i // 9) * 11 - r.uniform(0, 4); xx = r.uniform(-60, 60)
            ctx.set_source_rgba(0.95, 0.88, 0.6, xray); ctx.save(); ctx.translate(xx, yy); ctx.rotate(r.uniform(0, 3)); _ellipse(ctx, 0, 0, 7, 4); ctx.fill(); ctx.restore()
        ctx.restore()
    ctx.set_source_rgba(*rgb(mul(col, 0.5))); rrect(ctx, -100, -206, 200, 22, 8); ctx.fill()
    if holes:
        ctx.set_source_rgba(0.05, 0.05, 0.07, 1)
        for k in range(7): ctx.arc(-72 + k * 24, -195, 4, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.5))); ctx.set_line_width(6); ctx.new_path(); ctx.arc(0, -150, 80, pi + 0.3, 2 * pi - 0.3); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def dog_head(ctx, x, y, s, a=1.0, col=(200, 150, 90)):
    """Simple dog head icon, side view facing right."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.set_source_rgba(*rgb(col, a))
    ctx.arc(0, 0, 60, 0, 2 * pi); ctx.fill()
    _ellipse(ctx, 60, 20, 55, 32); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.65), a)); ctx.move_to(-30, -40); ctx.curve_to(-70, -30, -70, 40, -40, 60); ctx.curve_to(-20, 30, -10, -10, -30, -40); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.08, a); ctx.arc(112, 10, 12, 0, 2 * pi); ctx.fill(); ctx.arc(20, -14, 7, 0, 2 * pi); ctx.fill()
    ctx.restore()

def dna_icon(ctx, x, y, h, T, a=1.0, col=(120, 220, 160)):
    """Vertical double helix, centre (x, y), height h, slowly turning."""
    if a <= 0: return
    n = 26
    for i in range(n):
        q = i / (n - 1); yy = y - h / 2 + h * q; ph = q * 4 * pi + T * 1.5
        x1 = x + 60 * sin(ph); x2 = x - 60 * sin(ph)
        ctx.set_source_rgba(*rgb(col, 0.5 * a)); ctx.set_line_width(4); ctx.move_to(x1, yy); ctx.line_to(x2, yy); ctx.stroke()
        for xx, d in ((x1, cos(ph)), (x2, -cos(ph))):
            ctx.set_source_rgba(*rgb(mul(col, 0.8 + 0.3 * d), a)); ctx.arc(xx, yy, 8 + 2 * d, 0, 2 * pi); ctx.fill()

# ---------------------------------------------------------------- ep17 (ilustrado): emperor penguin, chick, egg, Antarctica backdrop, space props
EMP = dict(back=(34, 38, 52), back_hi=(70, 78, 100), belly=(248, 246, 238), belly_d=(206, 208, 214), chest=(252, 224, 140),
           ear=(250, 176, 40), beak=(30, 30, 36), beak_stripe=(244, 140, 70), foot=(50, 46, 50), eye=(14, 12, 16))

def emperor_penguin(ctx, x, y, s, T, a=1.0, flip=False, waddle=0.0, look=0.0, egg=0.0, beak_open=0.0, ang=0.0,
                    flap=0.0, thin=0.0, blink=True, phase=0.0, pal=EMP):
    """Emperor penguin, 3/4 side view facing right (flip=True faces left). (x, y) = feet; ~420*s tall.
    waddle 0..1 walk rock; egg 0..1 shows the egg on the feet under the belly fold; ang rotates the whole bird
    (use ~1.45 for a swimming dive pose); flap 0..1 flippers out; thin 0..1 narrows the body (fasting)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    rock = waddle * 0.09 * math.sin(T * 7 + phase)
    ctx.rotate(rock + ang)
    if ang: ctx.translate(0, 0)
    bob = 3 * math.sin(T * 2 + phase) * (1 - waddle) + waddle * 6 * abs(math.sin(T * 7 + phase))
    ctx.translate(0, -bob)
    wf = 1 - 0.18 * thin
    # feet
    for k, fx in enumerate((-30, 32)):
        lift = waddle * max(0, math.sin(T * 7 + phase + k * math.pi)) * 10
        ctx.set_source_rgba(*rgb(pal["foot"], a)); _ellipse(ctx, fx + 22, -6 - lift, 42, 12); ctx.fill()
    # body silhouette (back colour)
    def body(scale=1.0):
        ctx.move_to(-20 * wf, 0)
        ctx.curve_to(-150 * wf, -10, -150 * wf, -230, -95 * wf, -320)
        ctx.curve_to(-70, -370, -40, -410, 10, -410)
        ctx.curve_to(70, -410, 90, -360, 80, -320)
        ctx.curve_to(120 * wf, -240, 125 * wf, -40, 40 * wf, 0); ctx.close_path()
    g = cairo.LinearGradient(-150, 0, 120, 0); g.add_color_stop_rgba(0, *rgb(pal["back"], a)); g.add_color_stop_rgba(1, *rgb(pal["back_hi"], a))
    body(); ctx.set_source(g); ctx.fill()
    # white belly (front side)
    ctx.save(); body(); ctx.clip()
    gb = cairo.LinearGradient(0, -330, 0, 0); gb.add_color_stop_rgba(0, *rgb(pal["chest"], a)); gb.add_color_stop_rgba(0.35, *rgb(pal["belly"], a)); gb.add_color_stop_rgba(1, *rgb(pal["belly_d"], a))
    ctx.set_source(gb); ctx.move_to(-60 * wf, 0); ctx.curve_to(-70 * wf, -120, -40, -260, 30, -300)
    ctx.curve_to(80, -300, 140, -200, 140, 0); ctx.close_path(); ctx.fill_preserve()
    ctx.clip()
    scales(ctx, -40, -260, 140, -20, 14, mul(pal["belly_d"], 0.95), a=0.35 * a)
    ctx.restore()
    # egg on feet + belly fold
    if egg > 0:
        ge = cairo.RadialGradient(40, -44, 4, 50, -30, 48); ge.add_color_stop_rgba(0, 1, 1, 0.98, a * egg); ge.add_color_stop_rgba(1, 0.78, 0.8, 0.86, a * egg)
        ctx.set_source(ge); _ellipse(ctx, 52, -30, 34, 28); ctx.fill()
        ctx.set_source_rgba(0.45, 0.48, 0.56, 0.8 * a * egg); ctx.set_line_width(3); _ellipse(ctx, 52, -30, 34, 28); ctx.stroke()
        # belly fold drooping over the top of the egg
        ctx.set_source_rgba(*rgb(pal["belly_d"], a * egg)); ctx.move_to(0, -66); ctx.curve_to(40, -50, 80, -52, 104, -66)
        ctx.curve_to(96, -44, 70, -36, 52, -40); ctx.curve_to(30, -38, 10, -48, 0, -66); ctx.close_path(); ctx.fill()
    # flipper
    fa = -0.15 - 0.9 * flap + 0.06 * math.sin(T * 3 + phase)
    ctx.save(); ctx.translate(-40, -250); ctx.rotate(fa)
    ctx.set_source_rgba(*rgb(mul(pal["back"], 0.8), a)); ctx.move_to(0, 0); ctx.curve_to(-40, 40, -40, 140, -20, 190)
    ctx.curve_to(0, 140, 25, 60, 20, 0); ctx.close_path(); ctx.fill()
    ctx.restore()
    # head
    ctx.save(); ctx.translate(20, -350); ctx.rotate(0.12 * look)
    ctx.set_source_rgba(*rgb(pal["back"], a)); _ellipse(ctx, 0, 0, 72, 64); ctx.fill()
    # ear patch
    # ear patch: comma shape from behind the eye down the side of the neck, fading into the chest
    ge = cairo.LinearGradient(0, 10, 0, 110); ge.add_color_stop_rgba(0, *rgb(pal["ear"], a)); ge.add_color_stop_rgba(1, *rgb(pal["chest"], 0.0))
    ctx.set_source(ge); ctx.move_to(-30, 10); ctx.curve_to(-50, 30, -40, 80, 0, 110); ctx.curve_to(20, 80, 10, 40, -4, 14); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["ear"], a)); ctx.move_to(-28, 12); ctx.curve_to(-40, 30, -30, 60, -8, 70); ctx.curve_to(0, 50, -4, 26, -10, 12); ctx.close_path(); ctx.fill()
    # beak: long, slightly down-curved, with orange stripe
    bo = 0.25 * beak_open
    ctx.set_source_rgba(*rgb(pal["beak"], a)); ctx.move_to(50, -18); ctx.curve_to(110, -22, 150, -4, 170, 18); ctx.curve_to(130, 6, 90, 6, 52, 10); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(52, 8); ctx.rotate(bo)
    ctx.set_source_rgba(*rgb(pal["beak"], a)); ctx.move_to(0, 0); ctx.curve_to(40, 0, 90, 8, 116, 12); ctx.curve_to(80, 18, 30, 20, 0, 14); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["beak_stripe"], a)); ctx.move_to(4, 4); ctx.curve_to(30, 4, 60, 8, 80, 12); ctx.curve_to(55, 14, 25, 14, 4, 12); ctx.close_path(); ctx.fill()
    ctx.restore()
    # eye
    bl = 1.0
    if blink:
        ph = (T * 0.37 + phase * 0.13) % 1.0
        if ph < 0.03: bl = 0.1
    ctx.set_source_rgba(1, 1, 1, a); _ellipse(ctx, 26, -12, 15, 16 * bl); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"], a)); _ellipse(ctx, 30, -11, 10, 11 * bl); ctx.fill()
    if bl > 0.5: ctx.set_source_rgba(1, 1, 1, 0.95 * a); ctx.arc(34, -16, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.restore()

def penguin_chick(ctx, x, y, s, T, a=1.0, flip=False, beg=0.0, phase=0.0):
    """Fluffy grey chick with black head and white face mask. (x, y) = feet; ~230*s tall. beg 0..1 lifts the head, beak open."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 2 * math.sin(T * 3 + phase)); ctx.scale(-s if flip else s, s)
    ctx.set_source_rgba(0.2, 0.19, 0.2, a); _ellipse(ctx, -20, -4, 26, 8); ctx.fill(); _ellipse(ctx, 26, -4, 26, 8); ctx.fill()
    g = cairo.RadialGradient(-20, -110, 10, 0, -90, 130); g.add_color_stop_rgba(0, 0.86, 0.86, 0.88, a); g.add_color_stop_rgba(1, 0.58, 0.6, 0.64, a)
    ctx.set_source(g); _ellipse(ctx, 0, -85, 82, 88); ctx.fill()
    _fur(ctx, 0, -85, 76, 80, (120, 122, 130), n=70, seed=9, L=14, a=0.5 * a)
    for sx in (-1, 1):
        ctx.set_source_rgba(0.62, 0.64, 0.68, a); _ellipse(ctx, sx * 70, -90, 18, 46, sx * 0.3); ctx.fill()
    ctx.save(); ctx.translate(6, -185 - 14 * beg); ctx.rotate(-0.35 * beg)
    ctx.set_source_rgba(0.12, 0.12, 0.15, a); _ellipse(ctx, 0, 0, 62, 56); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); _ellipse(ctx, 6, 12, 44, 36); ctx.fill()
    ctx.set_source_rgba(0.12, 0.12, 0.15, a); _ellipse(ctx, 12, 0, 10, 11); ctx.fill(); _ellipse(ctx, -16, 2, 10, 11); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(15, -4, 3.5, 0, 2 * math.pi); ctx.fill(); ctx.arc(-13, -2, 3.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.15, 0.15, 0.18, a); ctx.move_to(-4, 22); ctx.line_to(32, 26 - 8 * beg); ctx.line_to(-2, 32); ctx.close_path(); ctx.fill()
    if beg > 0: ctx.move_to(-2, 32); ctx.line_to(30, 36 + 10 * beg); ctx.line_to(-2, 38); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(1, 0.6, 0.6, 0.0); ctx.restore()

def penguin_egg(ctx, x, y, s, a=1.0, crack=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    g = cairo.RadialGradient(-20, -40, 5, 0, -10, 110); g.add_color_stop_rgba(0, 1, 1, 0.98, a); g.add_color_stop_rgba(1, 0.8, 0.82, 0.86, a)
    ctx.set_source(g); _ellipse(ctx, 0, 0, 70, 92); ctx.fill()
    if crack > 0:
        ctx.set_source_rgba(0.3, 0.3, 0.35, a); ctx.set_line_width(5)
        ctx.move_to(-60, -10); ctx.line_to(-30, -30); ctx.line_to(-5, 0); ctx.line_to(20, -28); ctx.line_to(60 * crack, -5); ctx.stroke()
    ctx.restore()

ANT = {
    "day":   dict(sky=((90, 170, 230), (200, 232, 248), (150, 205, 240)), mtn=(214, 230, 244), ice=(236, 244, 252), sea=(40, 110, 170)),
    "dusk":  dict(sky=((60, 50, 110), (250, 170, 140), (190, 110, 140)), mtn=(190, 170, 200), ice=(232, 214, 226), sea=(70, 70, 130)),
    "night": dict(sky=((8, 14, 40), (30, 60, 90), (14, 30, 60)), mtn=(70, 90, 130), ice=(140, 165, 200), sea=(20, 40, 70)),
    "storm": dict(sky=((90, 100, 120), (180, 190, 205), (140, 150, 168)), mtn=(170, 180, 196), ice=(214, 222, 234), sea=(70, 90, 110)),
}

def antarctica(ctx, T, mood="day", y=1150, sea=False, snow=0.0, wind=0.0, aurora=None):
    """Storybook Antarctica: sky, dotted sun/moon, far icy mountains, icebergs, snow plain (from y), halftone.
    snow 0..1 falling flakes; wind 0..1 sideways blizzard streaks; sea=True puts open water at the horizon."""
    th = ANT.get(mood, ANT["day"])
    sky(ctx, th["sky"][0], th["sky"][2], mid=th["sky"][1])
    if mood == "night":
        r = random.Random(31)
        for i in range(90):
            ctx.set_source_rgba(1, 1, 1, 0.4 + 0.4 * math.sin(T * 2 + i)); ctx.arc(r.uniform(0, W), r.uniform(0, 900), r.uniform(1, 3), 0, 2 * math.pi); ctx.fill()
        if aurora is None: aurora = 1.0
    if aurora:
        for k, col in enumerate(((90, 240, 170), (120, 200, 255))):
            ctx.move_to(-50, 380 + k * 80)
            for xx in range(-50, W + 60, 40):
                ctx.line_to(xx, 380 + k * 80 + 60 * math.sin(xx * 0.006 + T * 0.5 + k) + 30 * math.sin(xx * 0.017 - T * 0.7))
            ctx.set_source_rgba(*rgb(col, 0.25 * aurora)); ctx.set_line_width(90 - 30 * k); ctx.stroke()
    if mood in ("day", "dusk"):
        sun(ctx, W * 0.76 if mood == "day" else W / 2, 560 if mood == "day" else 860, 100 if mood == "day" else 170,
            col=(255, 244, 190) if mood == "day" else (255, 200, 130))
    elif mood == "night":
        sun(ctx, W * 0.22, 520, 70, col=(236, 236, 214))
    # far mountains
    ctx.move_to(0, y)
    r = random.Random(7); xx = 0
    pts = [(0, y - 120)]
    while xx < W + 100:
        xx += r.uniform(90, 170); pts.append((xx, y - r.uniform(110, 300)))
    for p in pts: ctx.line_to(*p)
    ctx.line_to(W + 100, y); ctx.close_path(); ctx.set_source_rgba(*rgb(th["mtn"])); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(th["mtn"], 0.85)))
    for i in range(1, len(pts) - 1):
        px, py = pts[i]; ctx.move_to(px, py); ctx.line_to(px + 40, py + 120); ctx.line_to(px + 10, y); ctx.line_to(px - 10, py + 60); ctx.close_path(); ctx.fill()
    halftone(ctx, a=0.10, cell=14)
    if sea:
        ctx.set_source_rgba(*rgb(th["sea"])); ctx.rectangle(0, y - 30, W, 40); ctx.fill()
        for bx, bw, bh in ((180, 140, 70), (820, 200, 110)):
            ctx.set_source_rgba(*rgb(th["ice"])); ctx.move_to(bx - bw / 2, y - 20); ctx.line_to(bx - bw / 3, y - 20 - bh); ctx.line_to(bx + bw / 4, y - 20 - bh * 1.1); ctx.line_to(bx + bw / 2, y - 20); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*rgb(mul(th["ice"], 0.82))); ctx.move_to(bx + bw / 4, y - 20 - bh * 1.1); ctx.line_to(bx + bw / 2, y - 20); ctx.line_to(bx + bw / 8, y - 20); ctx.close_path(); ctx.fill()
    # snow plain
    g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgba(0, *rgb(th["ice"])); g.add_color_stop_rgba(1, *rgb(mul(th["ice"], 0.78)))
    ctx.set_source(g); ctx.move_to(0, y)
    for xx in range(0, W + 41, 40): ctx.line_to(xx, y + 8 * math.sin(xx * 0.01))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(th["ice"], 0.88))); 
    for k in range(5): _ellipse(ctx, 120 + k * 230, y + 160 + 60 * (k % 2), 160, 18); ctx.fill()
    halftone(ctx, a=0.10, cell=10, col=(60, 80, 120), y0=y, y1=H)
    if snow > 0:
        r = random.Random(5)
        for i in range(int(70 * snow)):
            sx = (r.uniform(0, W) + T * (30 + 500 * wind) * r.uniform(0.6, 1.2)) % W
            sy = (r.uniform(0, H) + T * r.uniform(60, 140)) % H
            snowflake(ctx, sx, sy, r.uniform(5, 12), a=0.8, rot=T + i)
    if wind > 0:
        r = random.Random(6)
        for i in range(int(40 * wind)):
            L = r.uniform(80, 260); sx = (r.uniform(0, W + L) + T * r.uniform(900, 1500)) % (W + L) - L; sy = r.uniform(250, 1500)
            ctx.set_source_rgba(1, 1, 1, 0.45 * wind); ctx.set_line_width(r.uniform(2, 5)); ctx.move_to(sx, sy); ctx.line_to(sx + L, sy + L * 0.08); ctx.stroke()
    v = cairo.RadialGradient(W / 2, H * 0.42, 420, W / 2, H * 0.42, 1250)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.45); ctx.set_source(v); ctx.paint()

def space_bg(ctx, T):
    sky(ctx, (4, 6, 20), (10, 16, 44), mid=(6, 10, 30))
    r = random.Random(41)
    for i in range(140):
        ctx.set_source_rgba(1, 1, 1, 0.35 + 0.35 * math.sin(T * 1.7 + i)); ctx.arc(r.uniform(0, W), r.uniform(0, H), r.uniform(0.8, 2.6), 0, 2 * math.pi); ctx.fill()
    halftone(ctx, a=0.12, cell=12, col=(0, 0, 0))

def earth_south(ctx, x, y, R, T, a=1.0):
    """Globe seen from below: oceans, white Antarctica at the centre-bottom."""
    glow(ctx, x, y, R * 1.3, (120, 180, 255), 0.35 * a)
    g = cairo.RadialGradient(x - R * 0.3, y - R * 0.3, R * 0.1, x, y, R); g.add_color_stop_rgba(0, 0.25, 0.55, 0.9, a); g.add_color_stop_rgba(1, 0.05, 0.18, 0.45, a)
    ctx.set_source(g); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgba(0.97, 0.98, 1, a); ctx.move_to(x - R * 0.55, y + R * 0.1)
    pts = [(-0.4, -0.12), (-0.15, -0.22), (0.1, -0.18), (0.38, -0.05), (0.52, 0.12), (0.4, 0.38), (0.1, 0.48), (-0.25, 0.42), (-0.5, 0.3)]
    for px, py in pts: ctx.line_to(x + R * px, y + R * py)
    ctx.close_path(); ctx.fill()
    for (px, py) in ((-0.95, -0.7), (0.75, -0.85), (0.9, 0.6)):
        ctx.set_source_rgba(0.35, 0.6, 0.3, a); _ellipse(ctx, x + R * px, y + R * py, R * 0.35, R * 0.22); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35 * a)
    for k in range(3): _ellipse(ctx, x + R * (0.4 * math.sin(T * 0.2 + k * 2)), y - R * 0.5 + k * R * 0.35, R * 0.5, R * 0.05); ctx.fill()
    ctx.restore()

def satellite(ctx, x, y, s, T, a=1.0, ang=0.0, beam=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang + 0.05 * math.sin(T)); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    if beam > 0:
        g = cairo.LinearGradient(0, 0, 0, 600); g.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.45 * beam * a); g.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
        ctx.set_source(g); ctx.move_to(-10, 20); ctx.line_to(10, 20); ctx.line_to(160, 600); ctx.line_to(-160, 600); ctx.close_path(); ctx.fill()
    for sx in (-1, 1):
        ctx.set_source_rgba(0.15, 0.3, 0.65, a); ctx.rectangle(sx * 60 if sx > 0 else -200, -30, 140, 60); ctx.fill()
        ctx.set_source_rgba(0.6, 0.75, 1, 0.8 * a); ctx.set_line_width(2)
        for k in range(1, 4): xx = (sx * 60 if sx > 0 else -200) + k * 35; ctx.move_to(xx, -30); ctx.line_to(xx, 30); ctx.stroke()
        ctx.set_source_rgba(0.7, 0.7, 0.72, a); ctx.rectangle(sx * 45 - 8 if sx > 0 else -60, -4, 23, 8); ctx.fill()
    ctx.set_source_rgba(0.85, 0.75, 0.3, a); rrect(ctx, -40, -50, 80, 100, 10); ctx.fill()
    ctx.set_source_rgba(0.55, 0.45, 0.15, a); ctx.set_line_width(3); rrect(ctx, -40, -50, 80, 100, 10); ctx.stroke()
    ctx.set_source_rgba(0.15, 0.15, 0.2, a); ctx.arc(0, 50, 18, 0, math.pi); ctx.fill()
    ctx.set_source_rgba(1, 0.3, 0.3, a * (0.5 + 0.5 * math.sin(T * 6))); ctx.arc(0, -36, 6, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def guano_stain(ctx, x, y, rx, ry, a=1.0, seed=3):
    r = random.Random(seed)
    for k in range(9):
        ctx.set_source_rgba(0.55, 0.36, 0.2, 0.35 * a); _ellipse(ctx, x + r.uniform(-rx, rx) * 0.6, y + r.uniform(-ry, ry) * 0.5, rx * r.uniform(0.4, 0.8), ry * r.uniform(0.4, 0.8), r.uniform(-0.3, 0.3)); ctx.fill()

def empire_state(ctx, x, y, h, a=1.0, col=(70, 84, 120), win=(255, 220, 140)):
    """Empire State-like stepped tower (art-deco silhouette), bottom-centre (x, y), total height h incl. spire."""
    if a <= 0: return
    tiers = [(0.0, 0.42, 0.30), (0.42, 0.62, 0.22), (0.62, 0.78, 0.16), (0.78, 0.86, 0.10), (0.86, 0.90, 0.06)]
    for (b, t, w) in tiers:
        ww = w * h * 0.75
        ctx.set_source_rgba(*rgb(col, a)); ctx.rectangle(x - ww / 2, y - t * h, ww, (t - b) * h); ctx.fill()
        ctx.set_source_rgba(*rgb(win, 0.55 * a))
        n = max(1, int(ww / 16))
        for f in range(int((t - b) * h / 14)):
            for k in range(n):
                if (f + k) % 3: ctx.rectangle(x - ww / 2 + 5 + k * (ww - 10) / n, y - b * h - (f + 1) * 14 + 4, (ww - 10) / n - 4, 6); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(max(2, h * 0.012)); ctx.move_to(x, y - 0.90 * h); ctx.line_to(x, y - h); ctx.stroke()

def penguin_huddle(ctx, cx, y, T, n_rows=4, per_row=7, s=0.28, a=1.0, warm=0.0, spread=150):
    """A tight huddle seen from the front: rows from back (small, higher) to front. warm 0..1 adds an orange heat glow."""
    if warm > 0: glow(ctx, cx, y - 160, 420, (255, 140, 60), 0.55 * warm * a)
    for r in range(n_rows):
        k = r / max(1, n_rows - 1); sc = s * (0.7 + 0.3 * k); yy = y - (n_rows - 1 - r) * 55
        m = per_row + (1 if r % 2 else 0)
        for i in range(m):
            xx = cx + (i - (m - 1) / 2) * spread * sc / s * 0.55
            emperor_penguin(ctx, xx, yy, sc, T, a=a, flip=(i + r) % 3 == 0, phase=i * 1.3 + r, look=0.3 * math.sin(T + i))

# ================================================================ ep18: migraciones (monarch, humpback, leatherback, godwit, arctic tern, world map)
MONARCH = dict(orange=(240, 128, 30), vein=(24, 16, 14), spot=(255, 250, 240), body=(30, 22, 20))

def monarch(ctx, x, y, s, T, a=1.0, flap=1.0, ang=0.0, pal=MONARCH, rest=0.0):
    """Monarch butterfly seen from above-front. (x, y) = body centre; wingspan ~400*s.
    flap 0..1 = flapping speed; rest 0..1 folds the wings up (perched, seen side-on)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s); ctx.push_group()
    k = 0.35 + 0.65 * abs(math.cos(T * 9 * flap)) if flap > 0 else 1.0
    k = lerp(k, 0.18, rest)
    for side in (-1, 1):
        ctx.save(); ctx.scale(side * k, 1)
        def fore():
            ctx.move_to(4, -10); ctx.curve_to(60, -120, 170, -150, 200, -120); ctx.curve_to(200, -60, 150, -10, 6, 4); ctx.close_path()
        def hind():
            ctx.move_to(4, 4); ctx.curve_to(120, 0, 170, 50, 150, 110); ctx.curve_to(110, 150, 40, 120, 4, 30); ctx.close_path()
        for shape in (hind, fore):
            g = cairo.RadialGradient(60, -20, 10, 60, -20, 200); g.add_color_stop_rgba(0, *rgb(mul(pal["orange"], 1.1))); g.add_color_stop_rgba(1, *rgb(mul(pal["orange"], 0.8)))
            shape(); ctx.set_source(g); ctx.fill()
            shape(); ctx.set_source_rgba(*rgb(pal["vein"])); ctx.set_line_width(14); ctx.stroke()
        ctx.set_source_rgba(*rgb(pal["vein"])); ctx.set_line_width(6)
        for (ax, ay) in ((150, -120), (175, -95), (120, -40), (80, -20)): ctx.move_to(10, -4); ctx.curve_to(ax * 0.4, ay * 0.5, ax * 0.7, ay * 0.8, ax, ay); ctx.stroke()
        for (ax, ay) in ((130, 90), (95, 115), (60, 110), (140, 50)): ctx.move_to(8, 10); ctx.line_to(ax, ay); ctx.stroke()
        # black tip with white dots
        ctx.save(); fore(); ctx.clip(); ctx.set_source_rgba(*rgb(pal["vein"])); ctx.arc(200, -130, 70, 0, 2 * math.pi); ctx.fill(); ctx.restore()
        ctx.set_source_rgba(*rgb(pal["spot"]))
        for (dx, dy, r) in ((176, -120, 7), (160, -136, 5), (190, -104, 5), (150, -110, 4), (196, -84, 4)): ctx.arc(dx, dy, r, 0, 2 * math.pi); ctx.fill()
        for i in range(6):
            q = i / 5; ctx.arc(lerp(140, 40, q), lerp(112, 128, q) - 10 * math.sin(q * 3), 4, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    # body, head, antennae
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 0, 20, 12, 70); ctx.fill(); ctx.arc(0, -56, 14, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["spot"], 0.8))
    for i in range(4): ctx.arc(-5 + 10 * (i % 2), -40 + i * 10, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); ctx.set_line_width(4)
    for sd in (-1, 1):
        ctx.move_to(sd * 4, -66); ctx.curve_to(sd * 20, -110, sd * 30, -130, sd * 40, -140); ctx.stroke()
        ctx.arc(sd * 40, -140, 6, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def humpback(ctx, x, y, s, T, a=1.0, flip=False, col=(52, 60, 76), belly=(214, 220, 228)):
    """Humpback whale swimming, facing right. (x, y) = body centre; ~900*s long.
    Stocky dark body, pale throat grooves, very long white-edged pectoral fins, knobbly head."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 12 * math.sin(T * 0.9)); ctx.scale(-s if flip else s, s); ctx.rotate(0.03 * math.sin(T * 0.9)); ctx.push_group()
    f = math.sin(T * 1.5)
    ctx.set_source_rgba(*rgb(mul(col, 0.85)))
    ctx.move_to(-200, -50); ctx.curve_to(-300, -40, -360, -10 + 18 * f, -400, 0 + 30 * f); ctx.line_to(-400, 20 + 30 * f); ctx.curve_to(-350, 40, -290, 50, -200, 55); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(-410, 10 + 30 * f); ctx.rotate(0.25 * f)
    for sd in (-1, 1):
        ctx.move_to(0, 0); ctx.curve_to(-20, sd * 50, -70, sd * 110, -40, sd * 140); ctx.curve_to(-20, sd * 100, 10, sd * 40, 16, 0); ctx.close_path(); ctx.fill()
    ctx.restore()
    # far pectoral fin
    ctx.save(); ctx.translate(170, 60); ctx.rotate(0.9 + 0.15 * math.sin(T * 1.2 + 1))
    ctx.set_source_rgba(*rgb(mul(col, 0.7))); _ellipse(ctx, 0, 140, 26, 150); ctx.fill(); ctx.restore()
    def body():
        ctx.move_to(-210, -55); ctx.curve_to(-80, -130, 200, -140, 340, -90)
        ctx.curve_to(430, -60, 470, -20, 470, 10); ctx.curve_to(460, 60, 380, 110, 240, 120)
        ctx.curve_to(60, 130, -100, 100, -210, 55); ctx.close_path()
    g = cairo.LinearGradient(0, -140, 0, 120); g.add_color_stop_rgba(0, *rgb(mul(col, 1.25))); g.add_color_stop_rgba(1, *rgb(mul(col, 0.75)))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    ctx.set_source_rgba(*rgb(belly, 0.9)); ctx.move_to(470, 20); ctx.curve_to(400, 80, 250, 120, 60, 130); ctx.line_to(60, 200); ctx.line_to(480, 200); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.8), 0.6)); ctx.set_line_width(3)
    for k in range(5):
        yy = 60 + k * 14
        ctx.move_to(450 - k * 18, yy - 10); ctx.curve_to(380, yy + 10, 260, yy + 18, 120 + k * 20, yy + 20); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.25)
    for (bx, by) in ((440, -30), (420, -46), (395, -60), (430, -10), (370, -74)): ctx.arc(bx, by, 7, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(0.03, 0.04, 0.06, 0.8); ctx.set_line_width(5); ctx.move_to(468, 14); ctx.curve_to(420, 30, 340, 40, 290, 30); ctx.stroke()
    ctx.set_source_rgba(0.02, 0.02, 0.03, 1); ctx.arc(280, 14, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(283, 11, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.9))); ctx.move_to(-90, -96); ctx.curve_to(-110, -126, -130, -130, -146, -124); ctx.curve_to(-130, -104, -122, -92, -110, -86); ctx.close_path(); ctx.fill()
    # near pectoral fin: long, white-edged
    ctx.save(); ctx.translate(200, 70); ctx.rotate(0.5 + 0.2 * math.sin(T * 1.2))
    ctx.set_source_rgba(*rgb(belly)); _ellipse(ctx, 0, 150, 30, 165); ctx.fill()
    ctx.set_source_rgba(*rgb(col)); _ellipse(ctx, 8, 150, 22, 158); ctx.fill(); ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.14); _ellipse(ctx, 120, -110, 220, 14, -0.05); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def whale_fluke(ctx, x, y, s, a=1.0, col=(40, 44, 54), pattern=(235, 238, 242), seed=5):
    """Humpback tail seen from behind (the 'fingerprint' photo-ID view). (x, y) = stock base; ~600*s wide."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    def fl():
        ctx.move_to(0, 0); ctx.curve_to(-60, -40, -200, -60, -300, -40); ctx.curve_to(-280, -10, -240, 10, -200, 6)
        for i in range(6): ctx.line_to(-170 + i * 30, 14 + 8 * (i % 2))
        ctx.curve_to(-20, 20, -8, 30, 0, 50); ctx.curve_to(8, 30, 20, 20, 30, 20)
        for i in range(6): ctx.line_to(30 + i * 30, 14 + 8 * (i % 2))
        ctx.line_to(200, 6); ctx.curve_to(240, 10, 280, -10, 300, -40); ctx.curve_to(200, -60, 60, -40, 0, 0); ctx.close_path()
    fl(); ctx.set_source_rgba(*rgb(col)); ctx.fill()
    ctx.save(); fl(); ctx.clip(); r = random.Random(seed)
    ctx.set_source_rgba(*rgb(pattern))
    for sd in (-1, 1):
        _ellipse(ctx, sd * 140, -10, 100, 22, sd * 0.1); ctx.fill()
        for _ in range(7): ctx.arc(sd * r.uniform(40, 260), r.uniform(-40, 14), r.uniform(5, 16), 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(*rgb(col)); ctx.move_to(-30, 50); ctx.curve_to(-30, 160, -40, 260, -60, 330); ctx.line_to(60, 330); ctx.curve_to(40, 260, 30, 160, 30, 50); ctx.close_path(); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

LEATHER = dict(shell=(44, 48, 56), ridge=(150, 160, 176), skin=(56, 62, 72), dot=(205, 214, 228))

def leatherback(ctx, x, y, s, T, a=1.0, flip=False, pal=LEATHER):
    """Leatherback sea turtle swimming, side view facing right. (x, y) = shell centre; ~620*s long.
    Long teardrop leathery shell with ridges, white speckles, huge front flippers, pinkish head spot."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 8 * math.sin(T * 1.1)); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = math.sin(T * 1.8)
    def flipper(px, py, ang, L, w, far):
        ctx.save(); ctx.translate(px, py); ctx.rotate(ang)
        ctx.set_source_rgba(*rgb(mul(pal["skin"], 0.7 if far else 1.0)))
        ctx.move_to(0, -w / 2); ctx.curve_to(L * 0.4, -w, L * 0.9, -w * 0.3, L, 0); ctx.curve_to(L * 0.8, w * 0.3, L * 0.3, w * 0.7, 0, w / 2); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["dot"], 0.5 if far else 0.8))
        r = random.Random(int(L))
        for _ in range(10): ctx.arc(r.uniform(10, L * 0.85), r.uniform(-w * 0.3, w * 0.3), r.uniform(2, 4), 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    flipper(140, 10, 2.3 + 0.5 * ph, 300, 70, True)
    flipper(-180, 20, 2.6 - 0.3 * ph, 120, 50, True)
    # head
    ctx.set_source_rgba(*rgb(pal["skin"])); ctx.move_to(200, -30); ctx.curve_to(260, -60, 330, -50, 340, -10); ctx.curve_to(340, 20, 300, 34, 230, 30); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.85, 0.55, 0.6, 0.9); _ellipse(ctx, 280, -44, 14, 7); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["dot"])); r = random.Random(3)
    for _ in range(12): ctx.arc(r.uniform(220, 330), r.uniform(-36, 20), r.uniform(2, 4), 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.02, 0.02, 0.03, 1); ctx.arc(306, -20, 8, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(309, -23, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.02, 0.02, 0.03, 0.8); ctx.set_line_width(3); ctx.move_to(338, 4); ctx.curve_to(320, 14, 300, 14, 284, 10); ctx.stroke()
    # shell: teardrop pointing back
    def shell():
        ctx.move_to(230, 0); ctx.curve_to(220, -100, 80, -130, -60, -100); ctx.curve_to(-200, -70, -300, -20, -340, 10)
        ctx.curve_to(-280, 40, -100, 50, 40, 46); ctx.curve_to(160, 44, 230, 30, 230, 0); ctx.close_path()
    g = cairo.LinearGradient(0, -130, 0, 50); g.add_color_stop_rgba(0, *rgb(mul(pal["shell"], 1.5))); g.add_color_stop_rgba(1, *rgb(mul(pal["shell"], 0.8)))
    shell(); ctx.set_source(g); ctx.fill()
    ctx.save(); shell(); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["ridge"], 0.55)); ctx.set_line_width(5)
    for k, off in enumerate((-90, -55, -20, 15)):
        ctx.move_to(220, off * 0.3 - 6); ctx.curve_to(100, off - 10, -100, off * 0.8 + 10, -330, 10); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["dot"], 0.55)); r = random.Random(8)
    for _ in range(45): ctx.arc(r.uniform(-300, 220), r.uniform(-110, 40), r.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.12); _ellipse(ctx, -10, -96, 170, 12, 0.08); ctx.fill()
    flipper(-150, 30, 2.4 - 0.3 * ph, 130, 52, False)
    flipper(150, 20, 2.0 + 0.6 * ph, 330, 80, False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def jelly_small(ctx, x, y, s, T, a=1.0, col=(240, 170, 220)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 2 + x)); ctx.scale(s, s)
    p = 1 + 0.08 * math.sin(T * 3 + x)
    glow(ctx, 0, 0, 90, col, 0.3 * a)
    ctx.set_source_rgba(*rgb(col, 0.75 * a)); ctx.move_to(-50 * p, 0); ctx.curve_to(-50 * p, -60, 50 * p, -60, 50 * p, 0); ctx.close_path(); ctx.fill()
    ctx.set_line_width(4); ctx.set_source_rgba(*rgb(col, 0.6 * a))
    for i in range(5):
        xx = -36 + i * 18; ctx.move_to(xx, 0); ctx.curve_to(xx + 8 * math.sin(T * 3 + i), 40, xx - 8 * math.sin(T * 3 + i), 80, xx, 110); ctx.stroke()
    ctx.restore()

GODWIT = dict(back=(150, 118, 84), edge=(96, 72, 50), breast=(214, 176, 132), bill=(220, 140, 110), tip=(40, 30, 26), leg=(50, 46, 44))

def godwit(ctx, x, y, s, T, a=1.0, flap=1.0, ang=0.0, fly=1.0, pal=GODWIT, flip=False, fat=0.0):
    """Bar-tailed godwit, side view facing right. (x, y) = body centre; ~360*s long incl. bill.
    fly 1 = in flight (long pointed wings), 0 = standing on long legs. fat 0..1 plumps the body."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(-s if flip else s, s); ctx.push_group()
    fl = math.sin(T * 7 * flap) if fly > 0 else 0
    def wing(far):
        c = mul(pal["back"], 0.7 if far else 1.0)
        tipy = (-150 if far else -170) * fl * fly + (40 if fly > 0 else 0) * (1 - abs(fl)) * 0
        ctx.set_source_rgba(*rgb(c))
        if fly > 0:
            ctx.move_to(30, -12); ctx.curve_to(0, -20 + tipy * 0.4, -80, tipy * 0.8, -150, tipy + 10); ctx.curve_to(-90, tipy * 0.5 + 20, -40, 10, -20, 6); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*rgb(pal["edge"], 0.8)); ctx.move_to(-150, tipy + 10); ctx.line_to(-110, tipy * 0.75 + 14); ctx.line_to(-90, tipy * 0.6 + 20); ctx.close_path(); ctx.fill()
        else:
            ctx.move_to(40, -20); ctx.curve_to(0, -30, -80, -20, -120, 0); ctx.curve_to(-60, 10, 0, 10, 40, -2); ctx.close_path(); ctx.fill()
    if fly > 0: wing(True)
    if fly <= 0:
        ctx.set_source_rgba(*rgb(pal["leg"])); ctx.set_line_width(5)
        for dx in (-6, 10): ctx.move_to(dx, 30); ctx.line_to(dx + 4, 120); ctx.line_to(dx + 26, 124); ctx.stroke()
    else:
        ctx.set_source_rgba(*rgb(pal["leg"])); ctx.set_line_width(4); ctx.move_to(-60, 14); ctx.line_to(-130, 22); ctx.stroke()
    bw = 1 + 0.25 * fat
    ctx.set_source_rgba(*rgb(pal["edge"])); ctx.move_to(-70, -6); ctx.line_to(-120, -2); ctx.line_to(-116, 14); ctx.line_to(-70, 10); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, -40, 0, 40); g.add_color_stop_rgba(0, *rgb(pal["back"])); g.add_color_stop_rgba(0.5, *rgb(pal["breast"])); g.add_color_stop_rgba(1, *rgb(mul(pal["breast"], 1.1)))
    ctx.set_source(g); _ellipse(ctx, 0, 4, 85 * bw, 34 * bw); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["edge"], 0.6)); ctx.set_line_width(3)
    for i in range(6): ctx.move_to(-50 + i * 14, -20 * bw); ctx.line_to(-44 + i * 14, -12 * bw); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["breast"])); ctx.arc(76, -22, 24, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(50, -24); ctx.curve_to(60, -10, 70, 10, 60, 20); ctx.line_to(30, 10); ctx.close_path(); ctx.fill()
    # long, slightly upturned bill
    ctx.set_source_rgba(*rgb(pal["bill"])); ctx.move_to(94, -28); ctx.curve_to(150, -30, 200, -38, 236, -50); ctx.line_to(238, -46); ctx.curve_to(200, -30, 150, -18, 96, -16); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["tip"])); ctx.move_to(200, -40); ctx.curve_to(220, -44, 230, -48, 238, -50); ctx.line_to(238, -46); ctx.curve_to(226, -40, 214, -36, 200, -32); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.95, 0.92, 0.85, 1); ctx.set_line_width(3); ctx.move_to(64, -36); ctx.line_to(96, -32); ctx.stroke()
    ctx.set_source_rgba(0.03, 0.03, 0.03, 1); ctx.arc(82, -28, 5.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(84, -30, 1.8, 0, 2 * math.pi); ctx.fill()
    wing(False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

TERN = dict(grey=(200, 208, 220), white=(250, 250, 252), cap=(20, 20, 24), bill=(222, 40, 40), tip=(150, 156, 170))

def arctic_tern(ctx, x, y, s, T, a=1.0, flap=1.0, ang=0.0, pal=TERN, flip=False, fly=1.0):
    """Arctic tern, side view facing right. (x, y) = body centre; ~400*s wingspan-ish.
    White body, pale grey wings with dark tips, black cap, blood-red bill and legs, long forked tail streamers."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(-s if flip else s, s); ctx.push_group()
    fl = math.sin(T * 6 * flap) if fly > 0 else 0
    def wing(far):
        ty = (-180 if far else -200) * fl
        ctx.set_source_rgba(*rgb(mul(pal["grey"], 0.75 if far else 1.0)))
        if fly > 0:
            ctx.move_to(30, -10); ctx.curve_to(0, -10 + ty * 0.5, -40, ty * 0.9, -110, ty + 20 * abs(fl) + 8); ctx.curve_to(-60, ty * 0.5 + 20, -30, 8, -20, 6); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*rgb(pal["tip"], 1.0 if not far else 0.7)); ctx.set_line_width(5); ctx.move_to(-110, ty + 20 * abs(fl) + 8); ctx.line_to(-60, ty * 0.6 + 14); ctx.stroke()
        else:
            ctx.move_to(40, -14); ctx.curve_to(0, -24, -90, -16, -150, -6); ctx.curve_to(-80, 6, 0, 8, 40, 0); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*rgb(pal["tip"])); ctx.move_to(-150, -6); ctx.line_to(-100, -12); ctx.line_to(-100, 2); ctx.close_path(); ctx.fill()
    if fly > 0: wing(True)
    if fly <= 0:
        ctx.set_source_rgba(*rgb(pal["bill"])); ctx.set_line_width(5)
        for dx in (-4, 10): ctx.move_to(dx, 22); ctx.line_to(dx + 2, 46); ctx.line_to(dx + 16, 48); ctx.stroke()
    # tail streamers
    ctx.set_source_rgba(*rgb(pal["white"]))
    for k, dy in enumerate((-4, 10)):
        ctx.move_to(-50, -2); ctx.curve_to(-100, dy - 2, -150, dy + 4 * math.sin(T * 4 + k), -190, dy * 1.6 + 6 * math.sin(T * 4 + k)); ctx.line_to(-60, 10); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, -30, 0, 30); g.add_color_stop_rgba(0, *rgb(pal["grey"])); g.add_color_stop_rgba(0.5, *rgb(pal["white"])); g.add_color_stop_rgba(1, *rgb(pal["white"]))
    ctx.set_source(g); _ellipse(ctx, 0, 2, 72, 24); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["white"])); ctx.arc(64, -14, 20, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["cap"])); ctx.arc(64, -16, 21, math.pi * 1.0, math.pi * 2.05); ctx.close_path(); ctx.fill()
    ctx.move_to(44, -16); ctx.curve_to(44, -6, 56, -4, 86, -12); ctx.line_to(84, -18); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["bill"])); ctx.move_to(82, -18); ctx.line_to(130, -10); ctx.line_to(82, -6); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(72, -18, 1.8, 0, 2 * math.pi); ctx.fill()
    wing(False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

# --- crude equirectangular world map (lon, lat) polygons, good enough for migration routes
WORLD = [
    [(-168, 66), (-156, 71), (-128, 70), (-95, 72), (-80, 73), (-62, 66), (-56, 52), (-66, 45), (-75, 38), (-81, 31), (-80, 25), (-84, 30), (-97, 27),
     (-97, 21), (-87, 21), (-83, 15), (-78, 8), (-86, 12), (-92, 15), (-105, 20), (-112, 29), (-117, 33), (-124, 40), (-124, 48), (-133, 57), (-152, 59), (-166, 60)],
    [(-78, 8), (-72, 12), (-61, 10), (-50, 2), (-35, -6), (-39, -15), (-48, -26), (-58, -36), (-66, -46), (-69, -55), (-74, -50), (-73, -37), (-71, -18), (-81, -6), (-78, 2)],
    [(-52, 60), (-44, 60), (-20, 70), (-22, 82), (-60, 82), (-72, 78), (-56, 70)],
    [(-10, 36), (-9, 43), (-2, 44), (-5, 48), (5, 53), (8, 57), (5, 62), (14, 68), (25, 71), (40, 67), (60, 70), (80, 73), (105, 77), (140, 72), (170, 70), (180, 66),
     (170, 60), (160, 53), (142, 47), (130, 42), (122, 31), (120, 23), (108, 21), (105, 10), (100, 14), (98, 8), (93, 20), (88, 22), (80, 15), (77, 8), (72, 20),
     (62, 25), (57, 26), (52, 18), (44, 12), (35, 28), (32, 31), (36, 36), (27, 37), (22, 40), (12, 44), (16, 38), (8, 44), (0, 39)],
    [(-17, 15), (-17, 21), (-10, 30), (-6, 36), (10, 37), (20, 31), (32, 31), (35, 28), (43, 12), (51, 12), (40, -2), (40, -15), (35, -24), (32, -29), (20, -35), (17, -29),
     (12, -18), (13, -6), (9, 4), (-8, 5), (-14, 10)],
    [(44, -12), (50, -15), (49, -25), (44, -24)],
    [(114, -22), (122, -18), (130, -12), (137, -12), (142, -11), (146, -19), (153, -26), (150, -37), (140, -38), (131, -31), (116, -35), (114, -26)],
    [(145, -41), (148, -41), (148, -43), (146, -43.6)],
    [(95, 5), (105, -6), (115, -8), (120, -9), (131, -3), (141, -3), (150, -10), (141, -9), (132, -1), (119, 0), (110, 2), (104, 1)],
    [(130, 31), (135, 34), (141, 41), (141, 45), (139, 38)],
    [(-180, -78), (-140, -75), (-100, -72), (-60, -64), (-58, -70), (-20, -72), (20, -69), (60, -67), (100, -65), (140, -66), (170, -70), (180, -78), (180, -90), (-180, -90)],
    [(167, -44), (174, -41), (178, -38), (173, -35), (171, -45)],
    [(-6, 50), (-3, 58), (2, 52)],
]

def world_map(ctx, x0, y0, w, h, a=1.0, lon0=0.0, land=(70, 90, 120), sea=(14, 26, 44), border=None, grid=True):
    """Draw a rounded world-map card; returns proj(lon, lat) -> (x, y). lon0 shifts the centre longitude (e.g. 160 for a Pacific view)."""
    def proj(lon, lat):
        L = ((lon - lon0 + 180) % 360) - 180
        return x0 + (L + 180) / 360 * w, y0 + (90 - lat) / 180 * h
    if a <= 0: return proj
    ctx.save(); rrect(ctx, x0, y0, w, h, 26); ctx.clip()
    ctx.set_source_rgba(*rgb(sea, 0.95 * a)); ctx.paint()
    if grid:
        ctx.set_source_rgba(1, 1, 1, 0.06 * a); ctx.set_line_width(2)
        for lat in range(-60, 61, 30): yy = proj(0, lat)[1]; ctx.move_to(x0, yy); ctx.line_to(x0 + w, yy); ctx.stroke()
        for lon in range(-180, 181, 30): xx = x0 + (lon + 180) / 360 * w; ctx.move_to(xx, y0); ctx.line_to(xx, y0 + h); ctx.stroke()
    ctx.set_source_rgba(*rgb(land, a))
    for poly in WORLD:
        pts = [(x0 + (lo - lon0 + 180) / 360 * w, y0 + (90 - la) / 180 * h) for lo, la in poly]
        for shift in (-w, 0, w):
            ctx.move_to(pts[0][0] + shift, pts[0][1])
            for px, py in pts[1:]: ctx.line_to(px + shift, py)
            ctx.close_path(); ctx.fill()
    ctx.restore()
    if border:
        ctx.set_source_rgba(*rgb(border, a)); ctx.set_line_width(5); rrect(ctx, x0, y0, w, h, 26); ctx.stroke()
    return proj

def route(ctx, pts, k, col, a=1.0, width=8, dash=False):
    """Draw a smooth route through screen points up to fraction k (0..1); returns the head point and direction angle."""
    if a <= 0 or k <= 0: return pts[0], 0.0
    # sample a Catmull-Rom spline
    P = [pts[0]] + list(pts) + [pts[-1]]
    samp = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(20):
            t = j / 20; t2, t3 = t * t, t * t * t
            samp.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    samp.append(pts[-1])
    n = max(2, int(len(samp) * clamp(k)))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, al in ((width * 3, 0.18), (width, 1.0)):
        ctx.set_source_rgba(*rgb(col, a * al)); ctx.set_line_width(lw)
        if dash and lw == width: ctx.set_dash([18, 14])
        ctx.move_to(*samp[0]); [ctx.line_to(*p) for p in samp[1:n]]; ctx.stroke(); ctx.set_dash([])
    hx, hy = samp[n - 1]; px, py = samp[max(0, n - 2)]
    return (hx, hy), math.atan2(hy - py, hx - px)

def map_pin(ctx, x, y, col, a=1.0, label=None, below=False, T=0.0):
    if a <= 0: return
    glow(ctx, x, y, 50, col, 0.5 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(x, y, 12, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(x, y, 5, 0, 2 * math.pi); ctx.fill()
    if label:
        font(ctx, 30, True); w = tw(ctx, label) + 28
        yy = y + 26 if below else y - 66
        xx = clamp(x - w / 2, 70, W - 70 - w)
        ctx.set_source_rgba(0.05, 0.06, 0.1, 0.85 * a); rrect(ctx, xx, yy, w, 44, 22); ctx.fill()
        ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(3); rrect(ctx, xx, yy, w, 44, 22); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(xx + 14, yy + 32); ctx.show_text(label)

def moon_ball(ctx, x, y, r, a=1.0):
    if a <= 0: return
    glow(ctx, x, y, r * 2.4, (210, 220, 240), 0.35 * a)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgba(0, 0.95, 0.95, 0.97, a); g.add_color_stop_rgba(1, 0.6, 0.62, 0.68, a)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.5, 0.52, 0.58, 0.6 * a)
    for (dx, dy, rr) in ((-0.3, -0.2, 0.18), (0.25, 0.3, 0.14), (0.35, -0.3, 0.1), (-0.1, 0.45, 0.08)): ctx.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi); ctx.fill()

def globe(ctx, x, y, R, T, a=1.0, spin=0.0):
    """Small Earth with drifting continents (front view)."""
    if a <= 0: return
    glow(ctx, x, y, R * 1.4, (120, 180, 255), 0.35 * a)
    g = cairo.RadialGradient(x - R * 0.3, y - R * 0.3, R * 0.1, x, y, R); g.add_color_stop_rgba(0, 0.25, 0.55, 0.9, a); g.add_color_stop_rgba(1, 0.05, 0.18, 0.45, a)
    ctx.set_source(g); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.clip()
    ctx.set_source_rgba(0.35, 0.62, 0.32, a)
    for poly in WORLD:
        pts = []
        vis = False
        for lo, la in poly:
            l = math.radians(lo + spin); p = math.radians(la)
            z = math.cos(p) * math.cos(l)
            if z > 0: vis = True
            pts.append((x + R * math.cos(p) * math.sin(l), y - R * math.sin(p), z))
        if not vis: continue
        ctx.move_to(pts[0][0], pts[0][1]); [ctx.line_to(px, py) for px, py, _ in pts[1:]]; ctx.close_path(); ctx.fill()
    ctx.restore()
    s = cairo.RadialGradient(x + R * 0.4, y + R * 0.4, R * 0.2, x, y, R * 1.05); s.add_color_stop_rgba(0, 0, 0, 0, 0); s.add_color_stop_rgba(1, 0, 0, 0, 0.45 * a)
    ctx.set_source(s); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.fill()

# ---------------------------------------------------------------- ep21 builders (ilustrado): bowerbird, pufferfish, sociable weaver, beaver, termite + props
SATIN = dict(body=(34, 36, 78), body_hi=(80, 90, 170), wing=(24, 24, 58), bill=(214, 222, 236), iris=(120, 90, 230), leg=(200, 190, 170))
WEAVER = dict(body=(186, 160, 120), body_hi=(220, 200, 160), wing=(140, 112, 76), bill=(170, 170, 176), iris=(60, 40, 30), leg=(150, 130, 110),
              cap=(150, 120, 80), bib=(30, 26, 26), scale=(80, 62, 44))
GREENBIRD = dict(body=(120, 140, 80), body_hi=(196, 206, 150), wing=(90, 110, 60), bill=(60, 56, 50), iris=(110, 90, 200), leg=(180, 170, 150))

def songbird(ctx, x, y, s, T, a=1.0, flip=False, pal=SATIN, hop=0.0, flap=0.0, beak=0.0, look=0.0, twig=False, item=None, phase=0.0):
    """Perched storybook songbird, side view facing right; (x, y) = feet. hop 0..1 lifts it, flap 0..1 opens wings,
    beak 0..1 opens the bill, look tilts the head, twig draws a twig in the bill, item = (r, g, b) small object in the bill."""
    if a <= 0: return
    hy = -abs(math.sin(T * 7 + phase)) * 40 * hop
    ctx.save(); ctx.translate(x, y + hy); ctx.scale(-s if flip else s, s)
    # legs
    ctx.set_source_rgba(*rgb(pal["leg"], a)); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx in (-10, 14):
        ctx.move_to(lx, -40); ctx.line_to(lx - 4, 0); ctx.stroke(); ctx.move_to(lx - 18, 0); ctx.line_to(lx + 14, 0); ctx.stroke()
    br = 1 + 0.03 * math.sin(T * 3 + phase)
    # tail
    ctx.set_source_rgba(*rgb(pal["wing"], a)); ctx.move_to(-60, -70); ctx.line_to(-150, -40); ctx.line_to(-145, -20); ctx.line_to(-50, -50); ctx.close_path(); ctx.fill()
    # body
    g = cairo.LinearGradient(0, -130, 0, -30); g.add_color_stop_rgba(0, *rgb(pal["body_hi"], a)); g.add_color_stop_rgba(1, *rgb(pal["body"], a))
    ctx.set_source(g); ctx.save(); ctx.translate(0, -80); ctx.rotate(-0.3); ctx.scale(80 * br, 52 * br); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    if "scale" in pal:
        ctx.save(); ctx.translate(0, -80); ctx.rotate(-0.3); ctx.scale(80, 52); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.clip()
        scales(ctx, -90, -130, 40, -40, 11, pal["scale"], a=0.55 * a); ctx.reset_clip()
    # wing
    wa = -0.9 * flap * (0.5 + 0.5 * math.sin(T * 22))
    ctx.save(); ctx.translate(-5, -100); ctx.rotate(-0.25 + wa)
    ctx.set_source_rgba(*rgb(pal["wing"], a)); ctx.move_to(30, 0); ctx.curve_to(10, -30, -60, -30, -100, 15); ctx.curve_to(-50, 25, 0, 25, 30, 0); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["wing"], 1.5), 0.5 * a)); ctx.set_line_width(3)
    for k in range(3): ctx.move_to(-30 - k * 22, 5); ctx.line_to(-55 - k * 22, 16); ctx.stroke()
    ctx.restore()
    # head
    ctx.save(); ctx.translate(62, -130); ctx.rotate(look * 0.4)
    ctx.set_source_rgba(*rgb(pal["body"] if "cap" not in pal else pal["body_hi"], a)); ctx.arc(0, 0, 40, 0, 2 * math.pi); ctx.fill()
    if "cap" in pal:
        ctx.set_source_rgba(*rgb(pal["cap"], a)); ctx.arc(0, 0, 40, math.pi * 1.05, math.pi * 1.95); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["bib"], a)); ctx.move_to(20, 10); ctx.curve_to(30, 40, 0, 55, -15, 35); ctx.curve_to(0, 30, 10, 20, 20, 10); ctx.fill()
    else:
        ctx.set_source_rgba(*rgb(pal["body_hi"], 0.35 * a)); ctx.arc(-8, -14, 22, 0, 2 * math.pi); ctx.fill()
    # bill (opens)
    bo = 0.25 * beak
    ctx.set_source_rgba(*rgb(pal["bill"], a))
    ctx.save(); ctx.translate(34, 2); ctx.rotate(-bo); ctx.move_to(0, -12); ctx.line_to(40, 2); ctx.line_to(0, 2); ctx.close_path(); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(34, 2); ctx.rotate(bo); ctx.move_to(0, 2); ctx.line_to(34, 4); ctx.line_to(0, 12); ctx.close_path(); ctx.fill(); ctx.restore()
    if twig:
        ctx.set_source_rgba(0.45, 0.3, 0.18, a); ctx.set_line_width(6); ctx.move_to(10, 6); ctx.line_to(110, -10); ctx.stroke()
        ctx.move_to(70, -4); ctx.line_to(90, -24); ctx.stroke()
    if item:
        ctx.set_source_rgba(*rgb(item, a)); _ellipse(ctx, 62, 4, 16, 12); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.arc(57, 0, 4, 0, 2 * math.pi); ctx.fill()
    # big eye
    blink = 0.12 if (T * 0.7 + phase) % 3.0 < 0.12 else 1.0
    ctx.set_source_rgba(1, 1, 1, a); _ellipse(ctx, 12, -6, 15, 16 * blink); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["iris"], a)); _ellipse(ctx, 15, -6, 10, 11 * blink); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, a); _ellipse(ctx, 16, -6, 5, 6 * blink); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(19, -10, 3.5, 0, 2 * math.pi); ctx.fill()
    ctx.restore(); ctx.restore()

def bower(ctx, x, y, s, a=1.0, build=1.0, deco=1.0, paint=0.0, T=0.0):
    """Satin-bowerbird bower: avenue of two stick walls on the ground, blue treasures in front. (x, y) = ground centre."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.set_source_rgba(0.55, 0.44, 0.3, 0.6 * a); _ellipse(ctx, 0, 10, 330, 50); ctx.fill()
    r = random.Random(5)
    n = int(70 * clamp(build))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        side = -1 if i % 2 else 1
        bx = side * r.uniform(40, 70) + r.uniform(-120, 120) * 0.35; h = r.uniform(170, 240)
        lean = side * r.uniform(0.05, 0.25)
        col = mix((120, 84, 50), (190, 150, 96), r.random())
        if paint > 0 and r.random() < 0.7: col = mix(col, (70, 80, 60), 0.6 * paint)
        ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(r.uniform(5, 9))
        ctx.move_to(bx, 0); ctx.line_to(bx - math.sin(lean) * h, -h); ctx.stroke()
    if deco > 0:
        rr = random.Random(9)
        items = []
        for i in range(26):
            items.append((rr.uniform(-300, 300), rr.uniform(-10, 40), rr.choice(["cap", "peg", "feather", "flower"]), rr.uniform(0, 6.28)))
        items.sort(key=lambda q: abs(q[0]))
        m = int(len(items) * clamp(deco))
        for (ix, iy, kind, rot) in items[:m]:
            if abs(ix) < 90: continue
            blue = mix((40, 90, 230), (90, 170, 255), (ix + 300) / 600)
            ctx.save(); ctx.translate(ix, iy); ctx.rotate(rot * 0.3)
            ctx.set_source_rgba(*rgb(blue, a))
            if kind == "cap":
                _ellipse(ctx, 0, 0, 16, 9); ctx.fill(); ctx.set_source_rgba(1, 1, 1, 0.5 * a); _ellipse(ctx, -4, -3, 5, 2); ctx.fill()
            elif kind == "peg":
                rrect(ctx, -22, -5, 44, 10, 4); ctx.fill()
            elif kind == "feather":
                ctx.move_to(-28, 0); ctx.curve_to(-10, -14, 14, -14, 28, 0); ctx.curve_to(14, 10, -10, 10, -28, 0); ctx.fill()
            else:
                for k in range(5): _ellipse(ctx, 9 * math.cos(k * 1.256), 9 * math.sin(k * 1.256) * 0.6, 7, 5); ctx.fill()
                ctx.set_source_rgba(1, 0.9, 0.5, a); ctx.arc(0, 0, 4, 0, 2 * math.pi); ctx.fill()
            ctx.restore()
    ctx.restore()

PUFFER = dict(body=(120, 104, 84), belly=(236, 228, 210), spot=(250, 250, 240), fin=(170, 150, 120), eye=(30, 40, 30))

def pufferfish(ctx, x, y, s, T, a=1.0, flip=False, pal=PUFFER, swim=1.0, ang=0.0, puff=0.0):
    """Small white-spotted pufferfish, side view facing right."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 3)); ctx.rotate(ang); ctx.scale(-s if flip else s, s)
    k = 1 + 0.35 * puff
    tw_ = 0.35 * math.sin(T * 12) * swim
    ctx.save(); ctx.translate(-80 * k, 0); ctx.rotate(tw_)
    ctx.set_source_rgba(*rgb(pal["fin"], a)); ctx.move_to(0, 0); ctx.line_to(-60, -36); ctx.curve_to(-50, 0, -50, 0, -60, 36); ctx.close_path(); ctx.fill(); ctx.restore()
    g = cairo.LinearGradient(0, -60 * k, 0, 60 * k); g.add_color_stop_rgba(0, *rgb(pal["body"], a)); g.add_color_stop_rgba(0.55, *rgb(pal["body"], a)); g.add_color_stop_rgba(0.62, *rgb(pal["belly"], a)); g.add_color_stop_rgba(1, *rgb(pal["belly"], a))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 95 * k, 58 * k); ctx.fill()
    ctx.save(); _ellipse(ctx, 0, 0, 95 * k, 58 * k); ctx.clip()
    r = random.Random(3); ctx.set_source_rgba(*rgb(pal["spot"], 0.9 * a))
    for i in range(40):
        px, py = r.uniform(-95, 90) * k, r.uniform(-58, 10) * k
        ctx.arc(px, py, r.uniform(3, 6), 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    # dorsal fin + pectoral fin (fluttering)
    ctx.set_source_rgba(*rgb(pal["fin"], a)); ctx.move_to(-30 * k, -52 * k); ctx.line_to(-60 * k, -80 * k - 6 * math.sin(T * 10)); ctx.line_to(-55 * k, -44 * k); ctx.close_path(); ctx.fill()
    fa = 0.5 * math.sin(T * 18) * swim
    ctx.save(); ctx.translate(20 * k, 10 * k); ctx.rotate(fa); ctx.set_source_rgba(*rgb(mul(pal["fin"], 1.2), 0.9 * a))
    _ellipse(ctx, -14, 0, 22, 12); ctx.fill(); ctx.restore()
    # eye + mouth
    ctx.set_source_rgba(0.98, 0.95, 0.8, a); ctx.arc(52 * k, -16 * k, 17, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"], a)); ctx.arc(56 * k, -16 * k, 10, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(59 * k, -20 * k, 3.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.4, 0.25, 0.2, a); ctx.set_line_width(4); ctx.arc(90 * k, 8 * k, 8, 1.6, 4.6); ctx.stroke()
    ctx.restore()

def sand_circle(ctx, cx, cy, R, prog=1.0, maze=1.0, shells=0.0, a=1.0, tilt=0.42, T=0.0):
    """The pufferfish's sand 'crop circle' seen at an angle: radial ridges between two rings + a maze in the centre.
    prog 0..1 draws the ridges around, maze 0..1 the centre pattern, shells 0..1 shell decorations."""
    if a <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1, tilt)
    ctx.set_source_rgba(0.85, 0.78, 0.6, 0.35 * a); ctx.arc(0, 0, R * 1.08, 0, 2 * math.pi); ctx.fill()
    n = 52; m = int(n * clamp(prog))
    for i in range(m):
        th = -math.pi / 2 + i / n * 2 * math.pi
        for (off, col, lw) in ((0.035, (150, 130, 96), 16), (0, (246, 236, 206), 10)):
            ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(lw)
            ctx.move_to(math.cos(th + off) * R * 0.45, math.sin(th + off) * R * 0.45)
            ctx.line_to(math.cos(th + off) * R, math.sin(th + off) * R); ctx.stroke()
    if prog > 0.98:
        ctx.set_source_rgba(0.96, 0.92, 0.8, a); ctx.set_line_width(10); ctx.arc(0, 0, R, 0, 2 * math.pi); ctx.stroke()
    if maze > 0:
        r = random.Random(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(0.7, 0.62, 0.46, a * clamp(maze)); ctx.set_line_width(6)
        for i in range(int(40 * clamp(maze))):
            rr0 = r.uniform(0.05, 0.4) * R; th0 = r.uniform(0, 6.28); L = r.uniform(0.3, 0.9)
            ctx.arc(0, 0, rr0, th0, th0 + L); ctx.stroke()
    if shells > 0:
        r = random.Random(8)
        for i in range(int(16 * clamp(shells))):
            th = r.uniform(0, 6.28); rr0 = R * r.uniform(0.55, 0.95)
            ctx.set_source_rgba(1, 0.92, 0.86, a); ctx.arc(math.cos(th) * rr0, math.sin(th) * rr0, 9, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def weaver_nest(ctx, x, y, s, a=1.0, xray=0.0, warm=0.0, grow=1.0, T=0.0, birds=0.0):
    """Sociable-weaver colony nest hanging under a branch: huge haystack with entrance holes underneath.
    (x, y) = centre of the branch line. xray 0..1 reveals the chambers, warm 0..1 glows the inner ones."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s * grow, 1e-3), max(s * grow, 1e-3))
    ctx.set_source_rgba(0.35, 0.25, 0.16, a); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-440, 10); ctx.curve_to(-200, -30, 200, -20, 440, 20); ctx.stroke()
    path = lambda: (ctx.move_to(-380, 0), ctx.curve_to(-420, 140, -360, 260, -200, 280), ctx.curve_to(-60, 300, 80, 300, 220, 280),
                    ctx.curve_to(380, 260, 420, 140, 380, 0), ctx.close_path())
    path(); g = cairo.LinearGradient(0, 0, 0, 300); g.add_color_stop_rgba(0, 0.86, 0.74, 0.46, a); g.add_color_stop_rgba(1, 0.62, 0.5, 0.3, a)
    ctx.set_source(g); ctx.fill()
    ctx.save(); path(); ctx.clip()
    r = random.Random(2); ctx.set_line_width(3)
    for i in range(320):
        px, py = r.uniform(-420, 420), r.uniform(0, 300); L = r.uniform(20, 50); th = r.uniform(-0.6, 0.6) + (0.4 if px > 0 else -0.4)
        ctx.set_source_rgba(*rgb(mix((150, 120, 70), (240, 220, 160), r.random()), 0.8 * a))
        ctx.move_to(px, py); ctx.line_to(px + L * math.cos(th), py + L * math.sin(th)); ctx.stroke()
    halftone(ctx, a=0.10 * a, cell=10)
    if xray > 0:
        ctx.set_source_rgba(0.12, 0.08, 0.05, 0.55 * xray * a); ctx.paint()
        rc = random.Random(6)
        for row in range(3):
            for col in range(9):
                cx_ = -320 + col * 80 + (40 if row % 2 else 0); cy_ = 70 + row * 70
                if abs(cx_) > 340 - row * 20: continue
                inner = 1 - min(1, abs(cx_) / 300)
                c = mix((255, 200, 120), (255, 120, 60), inner * warm)
                ctx.set_source_rgba(*rgb(c, xray * a * (0.6 + 0.4 * inner * warm)))
                _ellipse(ctx, cx_, cy_, 30, 24); ctx.fill()
                if birds > 0 and rc.random() < 0.6:
                    ctx.set_source_rgba(0.5, 0.38, 0.25, xray * a * birds); _ellipse(ctx, cx_, cy_ + 4, 14, 10); ctx.fill()
                    ctx.set_source_rgba(0, 0, 0, xray * a * birds); ctx.arc(cx_ + 6, cy_, 2.5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(0.15, 0.1, 0.06, a)
    for hx in (-260, -170, -80, 10, 100, 190, 270):
        _ellipse(ctx, hx, 282 - 0.0008 * hx * hx * 4 + 4, 18, 8); ctx.fill()
    ctx.restore()

BEAVER = dict(fur=(122, 80, 48), fur_d=(86, 54, 32), belly=(160, 116, 76), tail=(60, 48, 46), tooth=(240, 140, 50), nose=(40, 28, 24))

def beaver(ctx, x, y, s, T, a=1.0, flip=False, pal=BEAVER, walk=0.0, swim=0.0, chew=0.0, stick=False, look=0.0):
    """Storybook beaver, side view facing right. (x, y) = feet (or the waterline when swim=1)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    bob = 4 * math.sin(T * 6) * walk
    # tail (flat paddle with cross-hatch)
    ctx.save(); ctx.translate(-120, -40 + bob); ctx.rotate(0.15 + 0.08 * math.sin(T * 4) * (walk + swim))
    ctx.set_source_rgba(*rgb(pal["tail"], a)); _ellipse(ctx, -70, 0, 80, 26); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["tail"], 1.5), 0.5 * a)); ctx.set_line_width(2)
    for k in range(-6, 7): ctx.move_to(-70 + k * 12 - 10, -24); ctx.line_to(-70 + k * 12 + 10, 24); ctx.stroke(); ctx.move_to(-70 + k * 12 + 10, -24); ctx.line_to(-70 + k * 12 - 10, 24); ctx.stroke()
    ctx.restore()
    # legs
    if swim < 0.5:
        for (lx, ph) in ((-60, 0), (60, math.pi)):
            ctx.set_source_rgba(*rgb(pal["fur_d"], a)); sw = 12 * math.sin(T * 8 + ph) * walk
            _ellipse(ctx, lx + sw, -18, 26, 22); ctx.fill()
            ctx.set_source_rgba(*rgb(pal["nose"], a)); _ellipse(ctx, lx + sw + 10, -2, 26, 9); ctx.fill()
    # body
    g = cairo.LinearGradient(0, -170, 0, -10); g.add_color_stop_rgba(0, *rgb(mul(pal["fur"], 1.15), a)); g.add_color_stop_rgba(1, *rgb(pal["fur_d"], a))
    ctx.set_source(g); _ellipse(ctx, 0, -80 + bob, 140, 82); ctx.fill()
    _fur(ctx, 0, -100 + bob, 120, 55, mul(pal["fur"], 1.35), n=70, seed=4, L=16, a=0.4 * a)
    # head
    hx, hy = 125, -120 + bob
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(look * 0.3)
    ctx.set_source_rgba(*rgb(pal["fur"], a)); _ellipse(ctx, 0, 0, 66, 56); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["fur_d"], a)); ctx.arc(-30, -48, 14, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"], a)); _ellipse(ctx, 44, 16, 34, 28); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["nose"], a)); _ellipse(ctx, 70, 2, 14, 10); ctx.fill()
    jaw = 6 * abs(math.sin(T * 14)) * chew
    ctx.set_source_rgba(*rgb(pal["tooth"], a)); rrect(ctx, 52, 34, 9, 22 + jaw * 0.3, 2); ctx.fill(); rrect(ctx, 62, 34, 9, 22 + jaw * 0.3, 2); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(18, -12, 14, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.08, 0.06, 0.05, a); ctx.arc(21, -12, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(24, -16, 3.5, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["fur_d"], a)); ctx.set_line_width(2)
    for k in (-1, 0, 1): ctx.move_to(60, 16 + k * 6); ctx.line_to(100, 10 + k * 14); ctx.stroke()
    if stick:
        ctx.set_source_rgba(0.5, 0.34, 0.2, a); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-20, 46); ctx.line_to(140, 40); ctx.stroke()
        ctx.set_source_rgba(0.3, 0.6, 0.3, a); leaf(ctx, 120, 40, 40, -0.8, (70, 140, 70), a=a)
    ctx.restore()
    if swim > 0:
        # water covers the lower body
        ctx.set_source_rgba(0.2, 0.42, 0.55, 0.92 * swim * a); ctx.rectangle(-320, -70, 640, 200); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.6 * swim * a); ctx.set_line_width(4)
        for k in range(4): ctx.move_to(-240 + k * 150 + 20 * math.sin(T * 2 + k), -70); ctx.curve_to(-220 + k * 150, -78, -190 + k * 150, -78, -170 + k * 150, -70); ctx.stroke()
    ctx.restore()

def beaver_dam(ctx, x0, x1, y, a=1.0, prog=1.0, h=70, seed=3, water=True):
    """Long beaver dam seen from the side: a mound of crossed sticks and mud from x0 to x0+(x1-x0)*prog."""
    if a <= 0 or prog <= 0: return
    xe = x0 + (x1 - x0) * clamp(prog)
    if water:
        ctx.set_source_rgba(0.18, 0.4, 0.55, 0.95 * a); ctx.rectangle(x0 - 400, y - h * 0.55, (xe - x0) + 800, h * 2); ctx.fill()
    ctx.set_source_rgba(0.36, 0.26, 0.18, a); ctx.move_to(x0, y + h * 0.4)
    ctx.curve_to(x0, y - h, xe, y - h, xe, y + h * 0.4); ctx.close_path(); ctx.fill()
    r = random.Random(seed); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    n = int(abs(xe - x0) / 6)
    for i in range(n):
        px = r.uniform(x0, xe); py = y + r.uniform(-h * 0.55, h * 0.3); L = r.uniform(30, 80); th = r.uniform(-0.7, 0.7)
        ctx.set_source_rgba(*rgb(mix((110, 78, 48), (196, 160, 110), r.random()), a)); ctx.set_line_width(r.uniform(4, 8))
        ctx.move_to(px - L / 2 * math.cos(th), py - L / 2 * math.sin(th)); ctx.line_to(px + L / 2 * math.cos(th), py + L / 2 * math.sin(th)); ctx.stroke()

def termite(ctx, x, y, s, T, a=1.0, flip=False, walk=1.0, soil=False, col=(244, 228, 196), head=(176, 100, 50)):
    """Worker termite, side view facing right; soil=True carries a crumb of earth."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s)
    ctx.set_source_rgba(*rgb(mul(head, 0.8), a)); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        sw = 0.5 * math.sin(T * 16 + k * 2) * walk; lx = -10 + k * 18
        ctx.move_to(lx, -12); ctx.line_to(lx - 10 + 10 * sw, 0); ctx.line_to(lx - 16 + 12 * sw, 8); ctx.stroke()
    g = cairo.LinearGradient(0, -40, 0, 0); g.add_color_stop_rgba(0, *rgb(col, a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.8), a))
    ctx.set_source(g); _ellipse(ctx, -34, -18, 34, 18); ctx.fill(); _ellipse(ctx, 6, -18, 14, 12); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.75), 0.8 * a)); ctx.set_line_width(2)
    for k in range(4): ctx.move_to(-56 + k * 12, -32); ctx.line_to(-56 + k * 12, -4); ctx.stroke()
    ctx.set_source_rgba(*rgb(head, a)); _ellipse(ctx, 30, -22, 18, 15); ctx.fill()
    ctx.set_line_width(3); ctx.move_to(40, -32); ctx.curve_to(52, -48, 62, -46, 70, -40); ctx.stroke()
    ctx.move_to(46, -16); ctx.line_to(54, -10); ctx.stroke()
    if soil: ctx.set_source_rgba(0.5, 0.33, 0.2, a); ctx.arc(56, -12, 10, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def caatinga(ctx, T, a=1.0, y=1250, mounds=12, seed=5, mood="day"):
    """Dry thorny scrub of NE Brazil with termite mounds (cones) between grey shrubs."""
    sky(ctx, (90, 170, 220) if mood == "day" else (240, 150, 80), (240, 220, 170), mid=(170, 210, 220) if mood == "day" else (250, 190, 120))
    sun(ctx, 840, 470, 90, col=(255, 236, 150))
    hills(ctx, y - 160, (160, 150, 110), amp=30, seed=seed)
    r = random.Random(seed)
    items = sorted([(r.uniform(0, W), r.uniform(y - 140, y + 120), r.random()) for _ in range(mounds)], key=lambda q: q[1])
    ctx.set_source_rgba(0.74, 0.62, 0.42, a); ctx.rectangle(0, y - 140, W, H); ctx.fill()
    for (mx, my, k) in items:
        sc = 0.25 + 0.4 * (my - (y - 140)) / 260
        if k < 0.35: bush(ctx, mx, my, 70 * sc * 2, (120, 120, 90), seed=int(k * 100))
        else: termite_mound(ctx, mx, my, sc * 0.7, a=a, col=(196, 150, 100))
    halftone(ctx, a=0.12, cell=12)

# ---------------------------------------------------------------- ep22: flamingo (+ lake, crop-milk drop, hammock icon)
FLAMINGO = dict(body=(246, 128, 150), body_hi=(255, 186, 196), wing=(236, 84, 112), black=(26, 20, 26), leg=(240, 120, 140),
                leg_d=(200, 88, 110), bill=(250, 226, 220), eye=(250, 210, 80), neck=(248, 140, 160))
FLAMINGO_PALE = dict(FLAMINGO, body=(240, 214, 214), body_hi=(252, 240, 238), wing=(230, 176, 182), neck=(242, 222, 222),
                     leg=(232, 168, 170), leg_d=(196, 138, 140))
FLAMINGO_CHICK = dict(FLAMINGO, body=(176, 176, 182), body_hi=(220, 220, 224), wing=(150, 150, 158), black=(120, 120, 128),
                      leg=(90, 90, 96), leg_d=(70, 70, 76), bill=(60, 60, 66), neck=(190, 190, 196), eye=(40, 40, 40))

def _two_bone(hx, hy, fx, fy, L1, L2, back=1):
    """Joint position for a two-segment limb from hip (hx,hy) to foot (fx,fy); back=1 puts the joint toward -x."""
    dx, dy = fx - hx, fy - hy; d = max(1e-3, min(math.hypot(dx, dy), L1 + L2 - 1e-3))
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(0.0, L1 * L1 - a * a))
    mx, my = hx + dx * a / d, hy + dy * a / d
    nx, ny = -dy / d, dx / d          # perpendicular
    j1 = (mx + nx * h, my + ny * h); j2 = (mx - nx * h, my - ny * h)
    return j1 if (j1[0] < j2[0]) == (back == 1) else j2

def flamingo(ctx, x, y, s, T, a=1.0, flip=False, pal=FLAMINGO, walk=0.0, one_leg=0.0, feed=0.0, sleep=0.0,
             bill_bend=1.0, look=0.0, pump=0.0, legs=1.0):
    """Flamingo, side view facing right. (x, y) = ground point under the standing leg; ~690*s tall standing.
    walk 0..1 gait; one_leg 0..1 folds the far leg up (heel pointing back); feed 0..1 head upside down in the water in front
    (bill toward the feet); sleep 0..1 head resting on the back; bill_bend 0 = straight chick bill; pump = tongue pumping (0..1).
    Returns dict of joints in screen coords: knee (hidden in the body), ankle (visible 'backward knee'), foot, head."""
    out = {}
    if a <= 0: return out
    sx = -s if flip else s
    def P(px, py): return (x + px * sx, y + py * s)
    ctx.save(); ctx.translate(x, y); ctx.scale(sx, s); ctx.push_group()
    bob = 4 * math.sin(T * 2.0) * (1 - sleep) + (6 * math.sin(T * 6) * walk)
    tilt = 0.18 * feed
    hip = (0.0, -320 + bob + 30 * feed)
    L1, L2 = 175 * legs, 165 * legs
    # ---- legs
    def leg(far, ph):
        if far and one_leg > 0:
            fx0, fy0 = (14 + 40 * math.sin(ph) * walk, -max(0.0, math.cos(ph)) * 40 * walk) if walk else (14, 0)
            fx, fy = lerp(fx0, 40, one_leg), lerp(fy0, -270, one_leg)
        else:
            fx, fy = (50 * math.sin(ph) * walk + (14 if far else 0), -max(0.0, math.cos(ph)) * 46 * walk)
        hx, hy = hip[0] + (14 if far else 0), hip[1]
        ax, ay = _two_bone(hx, hy, fx, fy, L1, L2, back=1)
        c = pal["leg_d"] if far else pal["leg"]
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*rgb(c)); ctx.set_line_width(15)
        ctx.move_to(hx, hy); ctx.line_to(ax, ay); ctx.stroke()
        ctx.set_line_width(12); ctx.move_to(ax, ay); ctx.line_to(fx, fy); ctx.stroke()
        ctx.arc(ax, ay, 11, 0, 2 * math.pi); ctx.fill()           # the 'backward knee' (ankle)
        # webbed foot pointing forward (folded when lifted)
        lift = clamp(-fy / 60)
        fl = lerp(46, 20, lift)
        ctx.move_to(fx - 6, fy); ctx.line_to(fx + fl, fy + 4 - 10 * lift); ctx.line_to(fx + fl * 0.8, fy + 12 - 8 * lift); ctx.close_path(); ctx.fill()
        return (ax, ay), (fx, fy), (hx, hy)
    far = leg(True, T * 6 + math.pi)
    # ---- tail + body
    bx, by = hip[0] + 10, hip[1] - 40
    ctx.save(); ctx.translate(bx, by); ctx.rotate(-0.08 + tilt)
    ctx.set_source_rgba(*rgb(pal["black"])); ctx.move_to(-60, -10); ctx.curve_to(-120, -12, -150, 0, -160, 16); ctx.curve_to(-120, 20, -80, 22, -50, 24); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, -70, 0, 70); g.add_color_stop_rgba(0, *rgb(pal["body_hi"])); g.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g); _ellipse(ctx, 0, 0, 118, 64); ctx.fill()
    ctx.move_to(-110, -6); ctx.curve_to(-140, 0, -150, 14, -142, 22); ctx.curve_to(-120, 24, -100, 30, -80, 40); ctx.close_path(); ctx.fill()
    # folded wing: coral coverts + black flight-feather edge
    ctx.set_source_rgba(*rgb(pal["wing"])); ctx.move_to(70, -30); ctx.curve_to(20, -52, -80, -44, -128, -6); ctx.curve_to(-90, 18, 0, 24, 60, 4); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["black"])); ctx.move_to(-60, -6); ctx.curve_to(-90, -18, -120, -14, -136, -2); ctx.curve_to(-110, 8, -80, 8, -60, 4); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["wing"], 1.15), 0.7)); ctx.set_line_width(3)
    for i in range(5): ctx.move_to(40 - i * 26, -26 + i * 3); ctx.curve_to(20 - i * 26, -14 + i * 3, 0 - i * 26, -4 + i * 2, -14 - i * 26, 4); ctx.stroke()
    ctx.restore()
    out["knee"] = P(hip[0] + 6, hip[1] + 6)
    # ---- neck + head
    chest = (bx + 96, by - 26)
    # head target: standing (look sways), feeding (upside-down in front, at the waterline), sleeping (on the back)
    hs = (bx + 80 + 18 * look, -680 + bob * 0.6 + 6 * math.sin(T * 1.3)); hf = (bx + 190, -14 + 6 * math.sin(T * 2.2)); hz = (bx - 40, by - 62)
    k_st = 1 - feed - sleep
    hx = hs[0] * k_st + hf[0] * feed + hz[0] * sleep; hy = hs[1] * k_st + hf[1] * feed + hz[1] * sleep
    # neck control points
    c1s, c2s = (chest[0] + 70, chest[1] - 80), (hx - 80, hy + 170)
    c1f, c2f = (chest[0] + 110, chest[1] - 60), (hx + 60, hy - 140)
    c1z, c2z = (chest[0] + 50, chest[1] - 90), (hx + 70, hy - 40)
    c1 = (c1s[0] * k_st + c1f[0] * feed + c1z[0] * sleep, c1s[1] * k_st + c1f[1] * feed + c1z[1] * sleep)
    c2 = (c2s[0] * k_st + c2f[0] * feed + c2z[0] * sleep, c2s[1] * k_st + c2f[1] * feed + c2z[1] * sleep)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for wdt, col in ((34, mul(pal["neck"], 0.86)), (26, pal["neck"])):
        ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(wdt)
        ctx.move_to(*chest); ctx.curve_to(c1[0], c1[1], c2[0], c2[1], hx, hy); ctx.stroke()
    ctx.set_source_rgba(*rgb(pal["neck"])); _ellipse(ctx, chest[0] - 10, chest[1] + 4, 34, 30); ctx.fill()
    ang = math.pi * feed + (math.pi * 0.92) * sleep
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    ctx.set_source_rgba(*rgb(pal["neck"])); ctx.arc(0, 0, 25, 0, 2 * math.pi); ctx.fill()
    # bill: thick base, bent down in the middle, black tip
    bb = bill_bend
    ctx.set_source_rgba(*rgb(pal["bill"]))
    ctx.move_to(14, -18); ctx.curve_to(40, -22, 60, -16, 70, -6); ctx.curve_to(80, 10 * bb, 86, 30 * bb, 84, 50 * bb + 2)
    ctx.line_to(74, 46 * bb + 6); ctx.curve_to(70, 26 * bb + 8, 58, 14, 40, 16); ctx.curve_to(30, 18, 18, 16, 12, 10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["black"])); ctx.move_to(72, -2); ctx.curve_to(80, 10 * bb, 86, 30 * bb, 84, 50 * bb + 2); ctx.line_to(74, 46 * bb + 6)
    ctx.curve_to(70, 30 * bb + 8, 64, 16, 56, 10); ctx.close_path(); ctx.fill()
    if pump > 0:   # water jets out of the bill sides
        ctx.set_source_rgba(0.75, 0.9, 1, 0.8 * pump)
        for k in range(3):
            ph = (T * 4 + k / 3) % 1
            ctx.arc(60 + 20 * ph, 30 + 40 * ph, 5 * (1 - ph) + 1, 0, 2 * math.pi); ctx.fill()
    # eye
    if sleep > 0.5:
        ctx.set_source_rgba(0.2, 0.1, 0.12, 1); ctx.set_line_width(3); ctx.arc(2, -4, 7, 0.2, math.pi - 0.2); ctx.stroke()
    else:
        ctx.set_source_rgba(*rgb(pal["eye"])); ctx.arc(2, -6, 8, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.05, 0.04, 0.05, 1); ctx.arc(3, -6, 4, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(4.5, -8, 1.6, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    near = leg(False, T * 6)
    out["ankle"] = P(*near[0]); out["foot"] = P(*near[1]); out["head"] = P(hx, hy); out["ankle_far"] = P(*far[0])
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    return out

def lake(ctx, y, T, a=1.0, col=(40, 110, 150), red=0.0, crust=0.0):
    """Shallow lake surface from y down. red 0..1 tints it Natron red; crust 0..1 adds white salt crust patches."""
    if a <= 0: return
    c = mix(col, (170, 60, 50), red)
    g = cairo.LinearGradient(0, y, 0, y + 400); g.add_color_stop_rgba(0, *rgb(mul(c, 1.15), 0.95 * a)); g.add_color_stop_rgba(1, *rgb(mul(c, 0.5), 0.9 * a))
    ctx.set_source(g); ctx.rectangle(0, y, W, H - y); ctx.fill()
    ctx.set_line_width(3)
    for i in range(14):
        yy = y + 14 + i * 22; ph = T * 1.4 + i
        ctx.set_source_rgba(1, 1, 1, 0.12 * a * (1 - i / 14))
        for k in range(5):
            xx = ((k * 260 + i * 90 + T * 30 * (1 + i % 3)) % (W + 200)) - 100
            ctx.move_to(xx, yy); ctx.line_to(xx + 70 + 20 * math.sin(ph + k), yy); ctx.stroke()
    if crust > 0:
        r = random.Random(4)
        for i in range(10):
            xx, yy = r.uniform(0, W), y + r.uniform(20, 300)
            ctx.set_source_rgba(0.96, 0.93, 0.88, 0.75 * crust * a); _ellipse(ctx, xx, yy, r.uniform(50, 120), r.uniform(8, 18)); ctx.fill()

def flamingo_crowd(ctx, y, T, a=1.0, n=9, s=0.32, seed=6, pal=FLAMINGO):
    """A row of small flamingos (some feeding, some on one leg) standing at ground line y."""
    r = random.Random(seed)
    for i in range(n):
        x = 60 + i * (W - 120) / max(1, n - 1) + r.uniform(-25, 25)
        flamingo(ctx, x, y + r.uniform(-8, 8), s * r.uniform(0.85, 1.1), T + r.uniform(0, 6), a=a, pal=pal, flip=r.random() < 0.4,
                 feed=1.0 if r.random() < 0.3 else 0.0, one_leg=1.0 if r.random() < 0.3 else 0.0)

# ---------------------------------------------------------------- ep24 (ilustrado): great hornbill, seahorse, Darwin's frog palette, tadpole, egg cluster, ROV
HORNBILL = dict(body=(30, 30, 36), body_hi=(70, 70, 82), white=(246, 242, 230), bill=(250, 200, 50), bill_d=(220, 140, 40),
                casque=(252, 214, 70), eye=(200, 40, 40), skin=(230, 120, 110))

def hornbill(ctx, x, y, s, T, a=1.0, flip=False, pal=HORNBILL, flap=0.0, beak=0.0, fruit=False, look=0.0, perch=True):
    """Great hornbill, side view facing right; (x, y) = feet on the perch. flap 0..1 wings up; beak 0..1 open; fruit = berry in the bill tip."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 3 * math.sin(T * 2)); ctx.scale(-s if flip else s, s); ctx.push_group()
    # tail (white with black band), hanging down-left
    ctx.save(); ctx.translate(-70, -90); ctx.rotate(0.55 + 0.03 * math.sin(T * 1.7))
    ctx.set_source_rgba(*rgb(pal["white"])); rrect(ctx, -26, 0, 52, 200, 18); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); ctx.rectangle(-26, 70, 52, 40); ctx.fill()
    ctx.restore()
    # feet
    ctx.set_source_rgba(*rgb((90, 90, 96))); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for fx in (-10, 18): ctx.move_to(fx, -40); ctx.line_to(fx + 6, 0); ctx.stroke(); ctx.move_to(fx - 14, 0); ctx.line_to(fx + 24, 0); ctx.stroke()
    # body
    g = cairo.LinearGradient(0, -230, 0, -30); g.add_color_stop_rgba(0, *rgb(pal["body_hi"])); g.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g); _ellipse(ctx, 0, -120, 120, 85, -0.35); ctx.fill()
    # white belly / thighs
    ctx.set_source_rgba(*rgb(pal["white"])); _ellipse(ctx, 30, -60, 60, 34, -0.2); ctx.fill()
    # wing
    ctx.save(); ctx.translate(-10, -150); ctx.rotate(-0.15 - 1.3 * flap * (0.5 + 0.5 * math.sin(T * 14)))
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, -60, 10, 120, 50, 0.25); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["white"])); _ellipse(ctx, -70, 30, 100, 16, 0.25); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, -150, 40, 50, 18, 0.25); ctx.fill()
    ctx.restore()
    # neck (yellowish white) + head
    hx, hy = 80, -250 + 10 * look
    ctx.set_source_rgba(*rgb((242, 226, 170))); ctx.move_to(20, -190); ctx.curve_to(40, -250, hx - 30, hy - 10, hx, hy); ctx.line_to(hx + 30, hy + 30); ctx.curve_to(90, -170, 80, -140, 50, -110); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, hx, hy, 46, 40); ctx.fill()
    ctx.set_source_rgba(*rgb((242, 226, 170))); _ellipse(ctx, hx - 6, hy + 22, 34, 18); ctx.fill()
    # bill: lower + upper (curved), casque on top
    op = 0.35 * beak
    ctx.save(); ctx.translate(hx + 30, hy + 8)
    ctx.save(); ctx.rotate(op)
    ctx.set_source_rgba(*rgb(pal["bill_d"])); ctx.move_to(0, 0); ctx.curve_to(60, 10, 140, 30, 190, 60); ctx.curve_to(130, 26, 60, 22, 0, 14); ctx.close_path(); ctx.fill()
    ctx.restore()
    gb = cairo.LinearGradient(0, -40, 0, 10); gb.add_color_stop_rgba(0, *rgb(pal["bill"])); gb.add_color_stop_rgba(1, *rgb(pal["bill_d"]))
    ctx.set_source(gb); ctx.move_to(-6, -30); ctx.curve_to(70, -40, 160, -10, 196, 58); ctx.curve_to(140, 10, 60, 4, -4, 6); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["casque"])); ctx.move_to(-10, -26); ctx.curve_to(10, -86, 110, -80, 130, -30); ctx.curve_to(90, -46, 40, -46, -10, -26); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.set_line_width(5); ctx.move_to(-6, -48); ctx.curve_to(30, -66, 80, -64, 110, -44); ctx.stroke()
    if fruit:
        ctx.set_source_rgba(0.85, 0.2, 0.3, 1); ctx.arc(196, 64, 18, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.6); ctx.arc(190, 58, 5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    # eye
    blink = 1.0 if (T % 3.7) > 0.12 else 0.15
    ctx.set_source_rgba(*rgb(pal["skin"])); _ellipse(ctx, hx + 4, hy - 6, 16, 14 * blink); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"])); _ellipse(ctx, hx + 6, hy - 6, 10, 10 * blink); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 1); _ellipse(ctx, hx + 7, hy - 6, 5, 5 * blink); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(hx + 10, hy - 10, 3, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

SEAHORSE = dict(body=(246, 170, 60), body_d=(206, 110, 40), belly=(255, 214, 140), ring=(170, 90, 30), fin=(255, 230, 170))

def seahorse(ctx, x, y, s, T, a=1.0, flip=False, pal=SEAHORSE, pouch=0.0, push=0.0, sway=1.0):
    """Seahorse, side view facing right; (x, y) = centre of the belly. pouch 0..1 swollen brood pouch; push 0..1 contraction pulse."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * 1.3) * sway); ctx.rotate(0.06 * math.sin(T * 0.9) * sway)
    ctx.scale(-s if flip else s, s); ctx.push_group()
    # spine curve: from head (top) down to tail tip (curl)
    pts = []
    for i in range(60):
        u = i / 59
        if u < 0.45:   # neck + belly: gentle S
            v = u / 0.45
            px = -10 + 55 * math.sin(v * math.pi * 0.9) - 25 * v
            py = -170 + 300 * v
        elif u < 0.72:  # tail going down
            v = (u - 0.45) / 0.27
            px = -20 + 10 * math.sin(v * math.pi)
            py = 130 + 170 * v
        else:          # tail curls forward and up
            v = (u - 0.72) / 0.28
            ang = math.pi + v * 4.2
            R = 55 * (1 - 0.6 * v)
            px = 35 + R * math.cos(ang)
            py = 300 - R * math.sin(ang)
        pts.append((px, py))
    # width profile
    def wid(u):
        if u < 0.1: return 30
        if u < 0.45: return 30 + 36 * math.sin((u - 0.1) / 0.35 * math.pi) * (1.0 + 0.5 * pouch)
        return max(5, 26 * (1 - (u - 0.45) / 0.55) + 5)
    body = pal["body"]
    for i in range(len(pts) - 1, -1, -1):
        u = i / 59; px, py = pts[i]; w = wid(u)
        g = cairo.RadialGradient(px - w * 0.3, py - w * 0.3, 1, px, py, w)
        g.add_color_stop_rgba(0, *rgb(mul(body, 1.15))); g.add_color_stop_rgba(1, *rgb(pal["body_d"]))
        ctx.set_source(g); ctx.arc(px, py, w, 0, 2 * math.pi); ctx.fill()
    # belly / pouch (front side)
    pk = pouch * (1 + 0.08 * push * math.sin(T * 10))
    ctx.set_source_rgba(*rgb(pal["belly"])); _ellipse(ctx, 36 + 22 * pk, 30 + 10 * pk, 26 + 30 * pk, 58 + 22 * pk, -0.1); ctx.fill()
    # rings
    ctx.set_source_rgba(*rgb(pal["ring"], 0.55)); ctx.set_line_width(4)
    for i in range(6, 58, 4):
        px, py = pts[i]; qx, qy = pts[i + 1]; ang = math.atan2(qy - py, qx - px) + math.pi / 2; w = wid(i / 59) * 0.95
        ctx.move_to(px - w * math.cos(ang), py - w * math.sin(ang)); ctx.line_to(px + w * math.cos(ang), py + w * math.sin(ang)); ctx.stroke()
    # dorsal fin (fluttering)
    fx, fy = pts[22]
    ctx.set_source_rgba(*rgb(pal["fin"], 0.85))
    ctx.move_to(fx - 40, fy - 30)
    for k in range(7):
        ctx.line_to(fx - 70 - 14 * math.sin(T * 18 + k), fy - 30 + k * 12)
    ctx.line_to(fx - 40, fy + 50); ctx.close_path(); ctx.fill()
    # head: block + long snout to the right
    hx, hy = pts[0]
    ctx.set_source_rgba(*rgb(body)); _ellipse(ctx, hx + 14, hy - 4, 44, 32, 0.45); ctx.fill()
    ctx.save(); ctx.translate(hx + 40, hy + 14); ctx.rotate(0.35)
    ctx.set_source_rgba(*rgb(pal["body_d"])); rrect(ctx, 0, -8, 78, 18, 8); ctx.fill()
    ctx.set_source_rgba(*rgb(body)); rrect(ctx, 0, -10, 74, 14, 7); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body_d"])); _ellipse(ctx, 76, -1, 8, 11); ctx.fill()
    ctx.restore()
    # coronet
    ctx.set_source_rgba(*rgb(pal["body_d"]))
    for k in range(4): ctx.move_to(hx - 18 + k * 14, hy - 36); ctx.line_to(hx - 12 + k * 14, hy - 62 - 6 * (k % 2)); ctx.line_to(hx - 4 + k * 14, hy - 38); ctx.close_path(); ctx.fill()
    # eye
    blink = 1.0 if (T % 3.3) > 0.12 else 0.15
    ctx.set_source_rgba(1, 1, 1, 1); _ellipse(ctx, hx + 18, hy - 8, 15, 15 * blink); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.05, 1); _ellipse(ctx, hx + 21, hy - 8, 9, 9 * blink); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(hx + 24, hy - 12, 3, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

DARWIN_FROG = dict(top=(88, 120, 50), body=(130, 160, 70), belly=(40, 36, 34), stripe=(180, 196, 110), spot=(60, 84, 40))

def tadpole(ctx, x, y, s, T, a=1.0, ang=0.0, col=(70, 60, 50), phase=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 0, 0, 22, 16); ctx.fill()
    ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(-18, 0)
    for k in range(1, 6): ctx.line_to(-18 - k * 10, 7 * math.sin(T * 12 + phase - k * 0.9) * k / 5)
    ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.arc(10, -5, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def egg_cluster(ctx, x, y, s, T, a=1.0, n=40, seed=3, col=(236, 228, 200), embryo=0.0):
    """Teardrop eggs hanging from a rock ceiling point (x, y), drooping downwards."""
    if a <= 0: return
    r = random.Random(seed)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(n):
        ex, ey = r.gauss(0, 46), abs(r.gauss(30, 26)); rot = r.uniform(-0.3, 0.3)
        ctx.save(); ctx.translate(ex, ey); ctx.rotate(rot + 0.03 * math.sin(T * 2 + i))
        ctx.set_source_rgba(*rgb(col, 0.9 * a)); _ellipse(ctx, 0, 14, 9, 17); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.arc(-3, 8, 3, 0, 2 * math.pi); ctx.fill()
        if embryo > 0: ctx.set_source_rgba(0.8, 0.4, 0.35, embryo * a); ctx.arc(0, 18, 5, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    ctx.restore()

def rov(ctx, x, y, s, T, a=1.0, light=1.0, arm=0.0):
    """Deep-sea robot submarine (ROV), facing left; light beam towards the left."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 1.2)); ctx.scale(s, s)
    if light > 0:
        g = cairo.LinearGradient(-120, 0, -700, 0); g.add_color_stop_rgba(0, 1, 1, 0.85, 0.45 * light * a); g.add_color_stop_rgba(1, 1, 1, 0.85, 0)
        ctx.set_source(g); ctx.move_to(-120, -30); ctx.line_to(-720, -220); ctx.line_to(-720, 260); ctx.line_to(-120, 30); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.95, 0.75, 0.15, a); rrect(ctx, -130, -90, 260, 120, 18); ctx.fill()
    ctx.set_source_rgba(0.25, 0.28, 0.32, a); rrect(ctx, -140, 30, 280, 60, 12); ctx.fill()
    ctx.set_source_rgba(0.12, 0.14, 0.16, a)
    for k in range(3): ctx.rectangle(-110 + k * 80, 40, 50, 40); ctx.fill()
    ctx.set_source_rgba(0.6, 0.85, 1, a); ctx.arc(-110, -30, 22, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 0.8, a); ctx.arc(-128, 10, 12, 0, 2 * math.pi); ctx.fill()
    if arm > 0:
        ctx.set_source_rgba(0.6, 0.62, 0.66, a); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-100, 80); ctx.line_to(-100 - 120 * arm, 120); ctx.line_to(-100 - 220 * arm, 110); ctx.stroke()
    ctx.set_source_rgba(0.9, 0.3, 0.2, a); font(ctx, 26, True); ctx.move_to(-40, -20); ctx.show_text("ROV")
    ctx.set_source_rgba(0.1, 0.1, 0.12, a); ctx.set_line_width(4); ctx.move_to(0, -90); ctx.curve_to(10, -300, 60, -500, 40, -900); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- ep25: narwhal (+ tusk)
NARWHAL = dict(back=(74, 84, 100), belly=(226, 230, 236), spot=(52, 60, 72), tusk=(244, 236, 214), tusk_d=(196, 182, 150))
_NW_SPOTS = [(random.Random(25 + i).uniform(-330, 360), random.Random(91 + i).uniform(-100, 20), random.Random(7 + i).uniform(6, 15)) for i in range(70)]

def narwhal_tusk(ctx, x0, y0, L, ang, a=1.0, pal=NARWHAL, nerves=0.0, T=0.0, w=22):
    """Spiral tusk from (x0, y0), length L px, pointing at angle ang (radians, 0 = right). nerves 0..1 = glowing nerve lines."""
    if a <= 0 or L <= 1: return (x0, y0)
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(ang)
    ctx.move_to(0, -w / 2); ctx.line_to(L, -1.5); ctx.line_to(L, 1.5); ctx.line_to(0, w / 2); ctx.close_path()
    g = cairo.LinearGradient(0, -w / 2, 0, w / 2)
    g.add_color_stop_rgba(0, *rgb(mul(pal["tusk"], 1.04), a)); g.add_color_stop_rgba(0.5, *rgb(pal["tusk"], a)); g.add_color_stop_rgba(1, *rgb(pal["tusk_d"], a))
    ctx.set_source(g); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_source_rgba(*rgb(mul(pal["tusk_d"], 0.75), 0.75 * a)); ctx.set_line_width(max(1.5, w * 0.12))
    step = max(10.0, w * 1.4); xx = 4.0
    while xx < L:                       # left-hand spiral grooves
        ww = w / 2 * (1 - xx / L) + 2
        ctx.move_to(xx, ww); ctx.curve_to(xx + step * 0.3, ww * 0.3, xx + step * 0.5, -ww * 0.3, xx + step * 0.8, -ww); ctx.stroke()
        xx += step
    if nerves > 0:
        r = random.Random(4)
        for i in range(14):
            yy = r.uniform(-w * 0.3, w * 0.3); ph = (T * 0.9 + r.random()) % 1
            ctx.set_source_rgba(0.5, 0.95, 1, 0.8 * nerves * a); ctx.set_line_width(2)
            ctx.move_to(0, yy)
            for k in range(1, 9): ctx.line_to(L * k / 8, yy * (1 - k / 8) + 3 * math.sin(k * 2.1 + i))
            ctx.stroke()
            glow(ctx, L * ph, yy * (1 - ph), 16, (120, 240, 255), 0.9 * nerves * a)
    ctx.restore(); ctx.new_path(); ctx.restore()
    return (x0 + L * math.cos(ang), y0 + L * math.sin(ang))

def narwhal(ctx, x, y, s, T, a=1.0, flip=False, pal=NARWHAL, tusk=1.0, tusk_ang=0.0, swim=1.0, nerves=0.0, mouth=0.0, ang=0.0, tusks=1):
    """Narwhal swimming, facing right. (x, y) = body centre, body ~900*s long; tusk ~ 620*s*tusk long from the upper lip.
    No dorsal fin (low ridge), round melon head, mottled back, pale belly, upturned flippers, wide flukes.
    mouth 0..1 opens a small suction 'O'. Returns dict head/tip/mouth (screen coords)."""
    res = {"head": (x, y), "tip": (x, y), "mouth": (x, y)}
    if a <= 0: return res
    bob = 10 * math.sin(T * 1.1) * swim
    ctx.save(); ctx.translate(x, y + bob); ctx.rotate(ang); ctx.scale(-s if flip else s, s); ctx.push_group()
    f = math.sin(T * 2.2) * swim
    # flukes
    ctx.set_source_rgba(*rgb(mul(pal["back"], 0.85)))
    ctx.save(); ctx.translate(-455, 11 + 26 * f); ctx.rotate(0.25 * f)
    ctx.move_to(0, 0); ctx.curve_to(-30, -40, -80, -86, -60, -104); ctx.curve_to(-30, -80, 6, -40, 16, 0)
    ctx.curve_to(6, 40, -30, 80, -60, 104); ctx.curve_to(-80, 86, -30, 40, 0, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    def body():
        ctx.move_to(-462, 2 + 26 * f); ctx.curve_to(-400, -10 + 14 * f, -340, -34, -260, -52)
        ctx.curve_to(-120, -120, 160, -136, 320, -102)
        ctx.curve_to(410, -84, 450, -46, 452, -6)          # round melon, no beak
        ctx.curve_to(452, 30, 420, 52, 360, 70)
        ctx.curve_to(250, 104, 80, 112, -60, 96)
        ctx.curve_to(-160, 84, -230, 66, -260, 48)
        ctx.curve_to(-340, 40, -400, 30 + 12 * f, -462, 20 + 26 * f); ctx.close_path()
    g = cairo.LinearGradient(0, -130, 0, 110)
    g.add_color_stop_rgba(0, *rgb(mul(pal["back"], 0.9))); g.add_color_stop_rgba(0.5, *rgb(mix(pal["back"], pal["belly"], 0.45))); g.add_color_stop_rgba(0.8, *rgb(pal["belly"])); g.add_color_stop_rgba(1, *rgb(pal["belly"]))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    for sx, sy, sr in _NW_SPOTS:          # mottling, denser on the back
        ctx.set_source_rgba(*rgb(pal["spot"], 0.55 * (1 - (sy + 100) / 140)))
        _ellipse(ctx, sx, sy, sr, sr * 0.7, 0.3); ctx.fill()
    sh = cairo.LinearGradient(0, -130, 0, 110); sh.add_color_stop_rgba(0, 1, 1, 1, 0.14); sh.add_color_stop_rgba(0.5, 0, 0, 0, 0); sh.add_color_stop_rgba(1, 0, 0, 0, 0.18)
    ctx.set_source(sh); ctx.paint(); ctx.restore()
    # dorsal ridge (no fin)
    ctx.set_source_rgba(*rgb(mul(pal["back"], 0.7), 0.8)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-150, -100); ctx.curve_to(-90, -118, -30, -124, 20, -126); ctx.stroke()
    # mouth + eye
    ctx.set_source_rgba(0.15, 0.17, 0.2, 0.85); ctx.set_line_width(4)
    ctx.move_to(445, 24); ctx.curve_to(420, 38, 395, 40, 372, 34); ctx.stroke()
    if mouth > 0:
        ctx.set_source_rgba(0.12, 0.05, 0.08, 1); _ellipse(ctx, 440, 26, 10 + 8 * mouth, 7 + 10 * mouth); ctx.fill()
    ctx.set_source_rgba(0.03, 0.03, 0.05, 1); ctx.arc(352, -4, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.arc(355, -7, 3, 0, 2 * math.pi); ctx.fill()
    # flipper (upturned tips)
    ctx.set_source_rgba(*rgb(mul(pal["back"], 0.8)))
    ctx.save(); ctx.translate(250, 70); ctx.rotate(0.55 + 0.18 * math.sin(T * 1.6) * swim)
    ctx.move_to(0, -10); ctx.curve_to(30, 20, 30, 60, 10, 76); ctx.curve_to(0, 60, -16, 20, -14, 0); ctx.close_path(); ctx.fill(); ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    # tusk drawn on top (unscaled group so the spiral stays crisp)
    tip = (440, -10)
    if tusk > 0:
        tip = narwhal_tusk(ctx, 438, -10, 620 * tusk, tusk_ang, a=a, pal=pal, nerves=nerves, T=T, w=30)
        if tusks > 1: narwhal_tusk(ctx, 432, 4, 560 * tusk, tusk_ang + 0.06, a=a * 0.9, pal=pal, T=T, w=22)
    ctx.restore()
    sx = -s if flip else s
    def P(px, py):
        ca, sa = math.cos(ang), math.sin(ang)
        qx, qy = px * sx, py * s
        return (x + qx * ca - qy * sa, y + bob + qx * sa + qy * ca)
    res["head"] = P(400, -10); res["tip"] = P(*tip); res["mouth"] = P(440, 26)
    return res

# ---------------------------------------------------------------- ep26: sleep records (roosting bat, chinstrap penguin, frigatebird, zzz, sleep clock)
LBAT = dict(fur=(140, 96, 60), fur_d=(96, 62, 38), wing=(70, 50, 44), wing_d=(44, 30, 28), ear=(80, 56, 46), face=(70, 48, 38))

def roosting_bat(ctx, x, y, s, T, a=1.0, sleep=1.0, wrap=1.0, pal=LBAT, phase=0.0):
    """Little brown bat hanging upside down from its feet at (x, y) (the roost line). ~260*s tall.
    sleep 0..1 closes the eyes (and slows the breathing sway); wrap 0..1 folds the wings around the body (0 = half open)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); ctx.push_group()
    sw = 0.05 * math.sin(T * (1.2 if sleep > 0.5 else 2.4) + phase)
    ctx.rotate(sw)
    br = 1 + 0.03 * math.sin(T * 2.2 + phase)
    # toes / claws gripping the roost
    ctx.set_source_rgba(*rgb(pal["wing_d"])); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for fx in (-14, 14):
        ctx.move_to(fx, 40); ctx.line_to(fx, 8); ctx.curve_to(fx, -4, fx + 10, -6, fx + 12, 2); ctx.stroke()
    # body (fur), head at the bottom
    g = cairo.LinearGradient(0, 30, 0, 230); g.add_color_stop_rgba(0, *rgb(pal["fur_d"])); g.add_color_stop_rgba(1, *rgb(pal["fur"]))
    ctx.set_source(g); _ellipse(ctx, 0, 120, 56 * br, 92); ctx.fill()
    # wings: folded cloak around the body, or half open
    op = 1 - wrap
    for sd in (-1, 1):
        ctx.save(); ctx.scale(sd, 1)
        gw = cairo.LinearGradient(0, 30, 120, 200); gw.add_color_stop_rgba(0, *rgb(pal["wing"])); gw.add_color_stop_rgba(1, *rgb(pal["wing_d"]))
        ctx.set_source(gw)
        ctx.move_to(10, 36); ctx.curve_to(70 + 90 * op, 30 - 20 * op, 80 + 120 * op, 120, 60 + 110 * op, 200 + 10 * op)
        ctx.curve_to(50 + 60 * op, 190, 30 + 40 * op, 214, 20, 200); ctx.curve_to(30, 140, 30, 80, 10, 36); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(pal["wing_d"], 0.7), 0.7)); ctx.set_line_width(4)
        ctx.move_to(14, 40); ctx.curve_to(60 + 80 * op, 60, 70 + 100 * op, 130, 60 + 110 * op, 198); ctx.stroke()
        ctx.restore()
    # head (upside down): ears point down
    hy = 222
    ctx.set_source_rgba(*rgb(pal["ear"]))
    for sd in (-1, 1):
        ctx.move_to(sd * 14, hy + 20); ctx.line_to(sd * 34, hy + 66); ctx.line_to(sd * 40, hy + 14); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["fur"])); _ellipse(ctx, 0, hy, 40, 36); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["face"])); _ellipse(ctx, 0, hy - 18, 20, 16); ctx.fill()
    ctx.set_source_rgba(0.1, 0.06, 0.05, 1); _ellipse(ctx, 0, hy - 26, 6, 4); ctx.fill()
    for ex in (-15, 15):
        if sleep > 0.5:
            ctx.set_source_rgba(0.08, 0.05, 0.04, 1); ctx.set_line_width(4)
            ctx.arc(ex, hy - 2, 7, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
        else:
            ctx.set_source_rgba(0.05, 0.03, 0.03, 1); ctx.arc(ex, hy - 2, 7, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(ex + 2, hy - 5, 2.4, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

CHIN = dict(back=(30, 32, 40), back_hi=(66, 70, 86), belly=(250, 250, 248), belly_d=(206, 210, 218), face=(252, 252, 250),
            strap=(24, 24, 30), beak=(26, 26, 30), foot=(236, 150, 160), eye=(150, 70, 40))

def chinstrap_penguin(ctx, x, y, s, T, a=1.0, flip=False, waddle=0.0, look=0.0, nod=0.0, sleep=0.0, flap=0.0, phase=0.0,
                      egg=0.0, pal=CHIN):
    """Chinstrap penguin, side view facing right (flip=True faces left). (x, y) = feet; ~300*s tall.
    White face with the thin black 'chin strap'. sleep 0..1 closes the eye; nod 0..1 drops the head forward (microsleep);
    egg 0..1 shows an egg between the feet (stone nest)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ctx.rotate(waddle * 0.08 * math.sin(T * 7 + phase))
    ctx.translate(0, -(2 * math.sin(T * 2 + phase) * (1 - waddle) + waddle * 5 * abs(math.sin(T * 7 + phase))))
    if egg > 0:
        ctx.set_source_rgba(1, 1, 0.97, egg); _ellipse(ctx, 70, -24, 26, 21); ctx.fill()
        ctx.set_source_rgba(0.6, 0.6, 0.66, egg); ctx.set_line_width(2); _ellipse(ctx, 70, -24, 26, 21); ctx.stroke()
    for k, fx in enumerate((-24, 24)):
        lift = waddle * max(0, math.sin(T * 7 + phase + k * math.pi)) * 8
        ctx.set_source_rgba(*rgb(pal["foot"])); _ellipse(ctx, fx + 18, -5 - lift, 32, 9); ctx.fill()
    def body():
        ctx.move_to(-14, 0); ctx.curve_to(-115, -8, -112, -170, -70, -235)
        ctx.curve_to(-40, -270, 50, -268, 62, -232); ctx.curve_to(96, -170, 98, -30, 30, 0); ctx.close_path()
    g = cairo.LinearGradient(-115, 0, 95, 0); g.add_color_stop_rgba(0, *rgb(pal["back"])); g.add_color_stop_rgba(1, *rgb(pal["back_hi"]))
    body(); ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()
    gb = cairo.LinearGradient(0, -240, 0, 0); gb.add_color_stop_rgba(0, *rgb(pal["belly"])); gb.add_color_stop_rgba(1, *rgb(pal["belly_d"]))
    ctx.set_source(gb); ctx.move_to(-46, 0); ctx.curve_to(-56, -90, -30, -200, 24, -228); ctx.curve_to(80, -220, 110, -150, 110, 0); ctx.close_path(); ctx.fill_preserve()
    ctx.clip(); scales(ctx, -30, -200, 110, -16, 11, pal["belly_d"], a=0.35); ctx.restore()
    fa = -0.2 - 0.9 * flap + 0.05 * math.sin(T * 3 + phase)
    ctx.save(); ctx.translate(-30, -190); ctx.rotate(fa)
    ctx.set_source_rgba(*rgb(mul(pal["back"], 0.85))); ctx.move_to(0, 0); ctx.curve_to(-32, 30, -30, 110, -14, 146); ctx.curve_to(2, 110, 20, 46, 16, 0); ctx.close_path(); ctx.fill()
    ctx.restore()
    # head (nods forward when dozing)
    ctx.save(); ctx.translate(14, -262); ctx.rotate(0.12 * look + 0.45 * nod)
    ctx.set_source_rgba(*rgb(pal["back"])); _ellipse(ctx, 0, 0, 54, 48); ctx.fill()
    ctx.save(); _ellipse(ctx, 0, 0, 54, 48); ctx.clip()
    ctx.set_source_rgba(*rgb(pal["face"])); ctx.move_to(-60, -2); ctx.curve_to(-20, -16, 30, -18, 70, -12); ctx.line_to(70, 60); ctx.line_to(-60, 60); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(*rgb(pal["face"])); ctx.move_to(-40, 20); ctx.curve_to(-30, 60, 30, 70, 58, 30); ctx.line_to(60, 70); ctx.line_to(-40, 70); ctx.close_path(); ctx.fill()
    # the chin strap: thin black line from behind the eye, under the chin
    ctx.set_source_rgba(*rgb(pal["strap"])); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-38, -4); ctx.curve_to(-30, 30, 10, 42, 44, 26); ctx.stroke()
    # short black beak
    ctx.set_source_rgba(*rgb(pal["beak"])); ctx.move_to(44, -10); ctx.curve_to(70, -12, 88, -4, 96, 4); ctx.curve_to(80, 6, 60, 8, 44, 6); ctx.close_path(); ctx.fill()
    # eye
    if sleep > 0.5:
        ctx.set_source_rgba(0.1, 0.1, 0.12, 1); ctx.set_line_width(4); ctx.arc(20, -10, 8, 0.1 * math.pi, 0.9 * math.pi); ctx.stroke()
    else:
        ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(20, -12, 10, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["eye"])); ctx.arc(22, -12, 7, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 1); ctx.arc(23, -12, 3.5, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.95); ctx.arc(25, -15, 2.2, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

FRIGATE = dict(body=(30, 30, 38), body_hi=(70, 72, 90), wing=(24, 24, 32), wing_hi=(60, 62, 80), chest=(245, 245, 240),
               bill=(150, 156, 168), pouch=(220, 40, 50), eye=(20, 20, 24), ring=(220, 110, 140))

def frigatebird(ctx, x, y, s, T, a=1.0, flip=False, flap=0.3, ang=0.0, sleep=0.0, half=0.0, pouch=0.0, female=True, pal=FRIGATE, phase=0.0):
    """Great frigatebird soaring, seen from below/side, flying right (flip=True flies left). (x, y) = body centre.
    Long narrow angled wings (~1000*s span), deeply forked tail, long hooked bill. flap 0..1 wing beat amount (soaring ~0.2);
    sleep 0..1 closes the eye; half 0..1 glows half of a small brain over the head (one hemisphere asleep);
    pouch 0..1 male red throat pouch inflated; female=True white chest + pink eye ring."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 8 * math.sin(T * 1.3 + phase)); ctx.scale(-s if flip else s, s); ctx.rotate(ang + 0.04 * math.sin(T * 0.9 + phase))
    ctx.push_group()
    beat = math.sin(T * 5 + phase) * flap
    def wing(sd):
        # sd=-1 far wing (up on screen), +1 near wing (down); folded 'M' shape: arm forward, hand swept back
        k = 1 - 0.35 * beat * sd
        wx, wy = 70, sd * 210 * k                   # wrist (forward)
        tx, ty = -150, sd * 520 * k                 # tip (swept back)
        ctx.move_to(40, sd * 18)
        ctx.curve_to(70, sd * 90 * k, 80, sd * 160 * k, wx, wy)
        ctx.curve_to(20, sd * 320 * k, -60, sd * 440 * k, tx, ty)
        ctx.curve_to(-110, sd * 420 * k, -60, sd * 300 * k, -40, sd * 230 * k)
        ctx.curve_to(-50, sd * 150 * k, -40, sd * 70 * k, -40, sd * 16); ctx.close_path()
        g = cairo.LinearGradient(0, 0, 0, sd * 520); g.add_color_stop_rgba(0, *rgb(pal["wing_hi"] if sd > 0 else pal["wing"])); g.add_color_stop_rgba(1, *rgb(pal["wing"]))
        ctx.set_source(g); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.08); ctx.set_line_width(3)
        for j in range(5):
            f = 0.3 + j * 0.13
            ctx.move_to(lerp(40, tx, f) + 30, lerp(sd * 18, ty, f)); ctx.line_to(lerp(40, tx, f) - 20, lerp(sd * 18, ty, f) * 0.92); ctx.stroke()
    wing(-1)
    # forked tail
    ctx.set_source_rgba(*rgb(pal["body"]))
    ctx.move_to(-110, -8); ctx.line_to(-330, -70 - 10 * math.sin(T * 2 + phase)); ctx.line_to(-300, -40); ctx.line_to(-130, 0)
    ctx.line_to(-300, 40); ctx.line_to(-330, 70 + 10 * math.sin(T * 2 + phase)); ctx.line_to(-110, 8); ctx.close_path(); ctx.fill()
    # body
    g = cairo.LinearGradient(0, -40, 0, 40); g.add_color_stop_rgba(0, *rgb(pal["body_hi"])); g.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g); _ellipse(ctx, -10, 0, 135, 40); ctx.fill()
    if female:
        ctx.set_source_rgba(*rgb(pal["chest"])); _ellipse(ctx, 40, 10, 60, 26, -0.1); ctx.fill()
    wing(1)
    # head + neck
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 140, -6, 46, 34); ctx.fill()
    if pouch > 0:
        ctx.set_source_rgba(*rgb(pal["pouch"], pouch)); _ellipse(ctx, 130, 34, 40 * pouch + 10, 34 * pouch + 6); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.3 * pouch); _ellipse(ctx, 118, 24, 12 * pouch, 8 * pouch); ctx.fill()
    # long hooked bill
    ctx.set_source_rgba(*rgb(pal["bill"])); ctx.move_to(170, -16); ctx.curve_to(230, -18, 290, -14, 318, -6)
    ctx.curve_to(332, -2, 330, 14, 318, 16); ctx.curve_to(318, 6, 312, 2, 300, 2); ctx.curve_to(260, 4, 210, 8, 172, 8); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.3); ctx.set_line_width(2); ctx.move_to(176, -2); ctx.line_to(300, -2); ctx.stroke()
    # eye
    if female: ctx.set_source_rgba(*rgb(pal["ring"])); ctx.arc(150, -14, 12, 0, 2 * math.pi); ctx.fill()
    if sleep > 0.5:
        ctx.set_source_rgba(0.9, 0.9, 0.95, 1); ctx.set_line_width(3.5); ctx.arc(150, -16, 7, 0.1 * math.pi, 0.9 * math.pi); ctx.stroke()
    else:
        ctx.set_source_rgba(*rgb(pal["eye"])); ctx.arc(150, -14, 7, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(152, -17, 2.4, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    if half > 0:   # small brain above the head: one hemisphere asleep (blue), the other awake (gold)
        ctx.save(); ctx.translate(140, -120)
        for sd, col in ((-1, (110, 150, 255)), (1, (255, 200, 80))):
            glow(ctx, sd * 26, 0, 70, col, 0.35 * half)
            ctx.set_source_rgba(*rgb(col, half)); ctx.move_to(0, -34); ctx.curve_to(sd * 60, -40, sd * 66, 30, 0, 30); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 0.4 * half); ctx.set_line_width(3); ctx.move_to(0, -34); ctx.line_to(0, 30); ctx.stroke()
        ctx.restore()
    ctx.restore()

def zzz(ctx, x, y, T, a=1.0, s=1.0, col=(255, 255, 255), phase=0.0):
    """Three floating 'Z' letters rising from (x, y) (sleep cue)."""
    if a <= 0: return
    for k in range(3):
        ph = (T * 0.45 + k / 3 + phase) % 1.0
        al = a * math.sin(math.pi * ph)
        if al <= 0: continue
        font(ctx, int((34 + 26 * ph) * s), True)
        ctx.set_source_rgba(*rgb(col, al)); ctx.move_to(x + 70 * ph * s + 10 * math.sin(T * 2 + k), y - 150 * ph * s); ctx.show_text("Z")

def sleep_clock(ctx, x, y, R, hours, a=1.0, col=(110, 150, 255), awake=(255, 210, 90), label=True):
    """24-hour clock face: the asleep part (hours, 0..24) filled in col, the rest in awake colour; moon/sun icons."""
    if a <= 0: return
    ctx.set_source_rgba(0.06, 0.07, 0.14, 0.9 * a); ctx.arc(x, y, R + 14, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(awake, 0.85 * a)); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.fill()
    if hours > 0:
        ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(x, y); ctx.arc(x, y, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(hours, 24) / 24); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8 * a); ctx.set_line_width(4)
    for i in range(24):
        aa = -math.pi / 2 + i * math.pi / 12; r0 = R - (22 if i % 6 == 0 else 10)
        ctx.move_to(x + r0 * math.cos(aa), y + r0 * math.sin(aa)); ctx.line_to(x + R * math.cos(aa), y + R * math.sin(aa)); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(8); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(x, y, 10, 0, 2 * math.pi); ctx.fill()

# ------------------------------------------------------------------ hippopotamus (ep27)
HIPPO = dict(body=(132, 116, 140), body_d=(88, 74, 98), belly=(206, 150, 156), muzzle=(196, 146, 150),
             mouth=(214, 92, 112), tooth=(250, 244, 228), ear_in=(220, 130, 140))

def hippo(ctx, x, y, s, T, a=1.0, walk=0.0, gape=0.0, sweat=0.0, sleep=0.0, flip=False, pal=HIPPO, breathe=1.0):
    """Common hippopotamus, side view facing right, feet at (x, y). ~640*s long, ~380*s tall.
    walk 0..1 leg cycle; gape 0..1 opens the huge mouth (shows the lower canines); sweat 0..1 red-orange
    'blood sweat' sheen + drops; sleep 0..1 closes the eyes. Returns abs points: head, mouth, eye, nostril, back."""
    if a <= 0: return {}
    sx = -s if flip else s
    def P(px, py): return (x + sx * px, y + s * py)
    ctx.save(); ctx.translate(x, y); ctx.scale(sx, s); ctx.push_group()
    ph = T * 3.0 * walk
    bob = -5 * abs(math.sin(ph)) * walk + 3 * math.sin(T * 1.6) * breathe * (1 - walk)
    def legd(lx, k, near):
        sw = 22 * math.sin(ph + k) * walk
        c = pal["body"] if near else mul(pal["body_d"], 0.92)
        ctx.set_source_rgba(*rgb(c)); rrect(ctx, lx - 42 + sw * 0.3, -170 + bob, 84, 170 - 6 * max(0, math.sin(ph + k)) * walk, 26); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(c, 0.75)))
        for t_ in (-24, 0, 24): _ellipse(ctx, lx + sw * 0.3 + t_, -8, 12, 9); ctx.fill()
    legd(-200, math.pi, False); legd(90, 0, False)
    ctx.translate(0, bob)
    # tail
    ctx.set_source_rgba(*rgb(pal["body_d"])); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-285, -240); ctx.curve_to(-305, -215, -300 + 6 * math.sin(T * 3), -190, -298 + 10 * math.sin(T * 3), -170); ctx.stroke()
    # body
    g = cairo.LinearGradient(0, -350, 0, -80)
    g.add_color_stop_rgba(0, *rgb(mul(pal["body"], 1.12))); g.add_color_stop_rgba(0.7, *rgb(pal["body"])); g.add_color_stop_rgba(1, *rgb(pal["body_d"]))
    ctx.set_source(g)
    ctx.move_to(-295, -215); ctx.curve_to(-300, -320, -170, -352, -30, -345); ctx.curve_to(90, -340, 170, -320, 210, -260)
    ctx.line_to(215, -150); ctx.curve_to(150, -90, 30, -85, -100, -88); ctx.curve_to(-230, -92, -290, -130, -295, -215); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["belly"], 0.45)); _ellipse(ctx, -40, -125, 190, 26); ctx.fill()
    # skin folds on the neck
    ctx.set_source_rgba(*rgb(pal["body_d"], 0.6)); ctx.set_line_width(5)
    for k in range(3): ctx.move_to(150 + k * 14, -300 + k * 8); ctx.curve_to(165 + k * 14, -250, 160 + k * 14, -200, 150 + k * 14, -165); ctx.stroke()
    ctx.translate(0, -bob)
    legd(-160, 0, True); legd(130, math.pi, True)
    ctx.translate(0, bob)
    # ---- head (hinge at the back of the jaw)
    ctx.save(); ctx.translate(200, -215)
    gp = clamp(gape); up = -0.9 * gp; dn = 0.25 * gp
    if gp > 0.02:   # mouth cavity between the jaws (behind both jaws)
        ctx.set_source_rgba(*rgb(mul(pal["mouth"], 0.5)))
        ux, uy = 235 * math.cos(up), 235 * math.sin(up); lx_, ly_ = 230 * math.cos(dn), 230 * math.sin(dn) + 8
        ctx.move_to(-10, 10); ctx.line_to(ux, uy); ctx.curve_to(ux + 30, (uy + ly_) / 2, lx_ + 30, (uy + ly_) / 2 + 40, lx_, ly_); ctx.close_path(); ctx.fill()
    # lower jaw
    ctx.save(); ctx.rotate(dn)
    ctx.set_source_rgba(*rgb(pal["muzzle"])); _ellipse(ctx, 130, 38, 112, 44); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 60, 30, 80, 42); ctx.fill()
    if gp > 0.02:
        ctx.set_source_rgba(*rgb(pal["mouth"])); _ellipse(ctx, 130, 8, 105, 18); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(pal["mouth"], 1.15))); _ellipse(ctx, 120, 6, 60, 10); ctx.fill()   # tongue
        ctx.set_source_rgba(*rgb(pal["tooth"]))
        for tx_, h_ in ((205, 95), (172, 80)):     # lower canines (tusks)
            ctx.move_to(tx_ - 14, 8); ctx.curve_to(tx_ - 16, -h_ * 0.5, tx_ - 4, -h_ * 0.9, tx_ + 6, -h_); ctx.curve_to(tx_ + 8, -h_ * 0.5, tx_ + 12, -10, tx_ + 12, 8); ctx.close_path(); ctx.fill()
        for tx_ in (228, 240): rrect(ctx, tx_ - 6, -22, 12, 30, 5); ctx.fill()   # incisors
    ctx.restore()
    # upper head
    ctx.save(); ctx.rotate(up)
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 40, -50, 95, 72); ctx.fill()
    gm = cairo.LinearGradient(0, -100, 0, 20); gm.add_color_stop_rgba(0, *rgb(mul(pal["muzzle"], 0.92))); gm.add_color_stop_rgba(1, *rgb(pal["muzzle"]))
    ctx.set_source(gm); _ellipse(ctx, 160, -32, 108, 60); ctx.fill()
    if gp > 0.02:
        ctx.set_source_rgba(*rgb(pal["mouth"])); _ellipse(ctx, 150, 12, 100, 14); ctx.fill()
        ctx.set_source_rgba(*rgb(pal["tooth"]))
        ctx.move_to(200, 18); ctx.line_to(212, 52); ctx.line_to(222, 18); ctx.close_path(); ctx.fill()
    # whisker dots, nostril, ear, eye
    ctx.set_source_rgba(*rgb(mul(pal["muzzle"], 0.7)))
    for k in range(6): ctx.arc(200 + (k % 3) * 18, -10 + (k // 3) * 14, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(pal["muzzle"], 0.55))); _ellipse(ctx, 240, -84, 14, 7, -0.3); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body"])); _ellipse(ctx, 70, -112, 34, 26); ctx.fill()      # eye bump
    ctx.set_source_rgba(*rgb(pal["body_d"])); _ellipse(ctx, -10, -124, 16, 24, -0.4); ctx.fill()   # ear
    ctx.set_source_rgba(*rgb(pal["ear_in"])); _ellipse(ctx, -8, -122, 7, 14, -0.4); ctx.fill()
    if sleep > 0.5:
        ctx.set_source_rgba(0.1, 0.07, 0.1, 1); ctx.set_line_width(5); ctx.new_path(); ctx.arc(76, -118, 12, 0.2, math.pi - 0.2); ctx.stroke()
    else:
        ctx.set_source_rgba(0.08, 0.06, 0.08, 1); ctx.arc(76, -118, 11, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(80, -122, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.restore()
    # blood sweat
    if sweat > 0:
        ctx.save(); ctx.translate(0, 0)
        gs = cairo.LinearGradient(0, -350, 0, -90)
        gs.add_color_stop_rgba(0, 0.95, 0.35, 0.15, 0.55 * sweat); gs.add_color_stop_rgba(1, 0.85, 0.15, 0.12, 0.25 * sweat)
        ctx.set_source(gs); ctx.set_operator(cairo.OPERATOR_ATOP)
        ctx.rectangle(-340, -640, 1000, 650); ctx.fill()
        ctx.restore()
        r = random.Random(27)
        for i in range(16):
            dx = r.uniform(-260, 190); dy = r.uniform(-330, -140)
            q = (T * 0.25 + r.random()) % 1
            ctx.set_source_rgba(0.95, 0.25 + 0.2 * r.random(), 0.12, 0.85 * sweat * (1 - q * 0.6))
            ctx.move_to(dx, dy + q * 40 - 12); ctx.curve_to(dx + 8, dy + q * 40, dx + 8, dy + q * 40 + 12, dx, dy + q * 40 + 12)
            ctx.curve_to(dx - 8, dy + q * 40 + 12, dx - 8, dy + q * 40, dx, dy + q * 40 - 12); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    hx, hy = 200, -215 + bob
    return dict(head=P(hx + 120, hy - 40), mouth=P(hx + 200, hy), eye=P(hx + 76, hy - 118), nostril=P(hx + 240, hy - 84),
                back=P(-30, -345 + bob), body=P(-40, -220 + bob))

# ---------------------------------------------------------------- ep30 (ilustrado): los 5 animales más fuertes
CROC = dict(top=(70, 96, 52), body=(104, 130, 70), belly=(214, 206, 150), dark=(44, 62, 36), scute=(56, 78, 42),
            mouth=(214, 110, 110), tooth=(250, 246, 230), eye=(232, 196, 60))

def crocodile(ctx, x, y, s, T, a=1.0, flip=False, pal=CROC, gape=0.0, walk=0.0, swim=0.0):
    """Saltwater crocodile, side view facing right, belly line at y (legs reach y+40*s). ~900*s long.
    gape 0..1 opens the jaws (pivot near the eye); swim 1 = legs tucked, tail sways more."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 4 * walk
    def legs(far):
        for lx, k in ((-170, 0), (150, pi)):
            c = pal["dark"] if far else pal["body"]
            sw = 22 * sin(ph + k + (pi / 2 if far else 0)) * walk
            ctx.save(); ctx.translate(lx + (18 if far else 0), -10)
            ctx.set_source_rgba(*rgb(c))
            if swim > 0.5:
                ctx.rotate(1.1); rrect(ctx, -14, -10, 70, 26, 12); ctx.fill()
            else:
                ctx.move_to(-22, 0); ctx.line_to(22, 0); ctx.line_to(16 + sw, 40); ctx.line_to(-18 + sw, 40); ctx.close_path(); ctx.fill()
                for t_ in (-14, 0, 14): ctx.arc(sw + t_, 42, 9, 0, 2 * pi); ctx.fill()
            ctx.restore()
    legs(True)
    # tail
    tsw = (0.06 + 0.12 * swim) * sin(T * 2.4)
    pts = [(-300 - 60 * i, -40 + 6 * i + 120 * tsw * i * i / 9) for i in range(7)]
    ctx.set_source_rgba(*rgb(pal["body"]))
    ctx.move_to(-280, -90)
    for i, (px, py) in enumerate(pts): ctx.line_to(px, py - 50 * (1 - i / 6))
    for i, (px, py) in reversed(list(enumerate(pts))): ctx.line_to(px, py + 30 * (1 - i / 6) + 2)
    ctx.line_to(-280, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["scute"]))
    for i, (px, py) in enumerate(pts[:-1]):
        h_ = 26 * (1 - i / 6)
        ctx.move_to(px - 22, py - 50 * (1 - i / 6) + 4); ctx.line_to(px - 8, py - 50 * (1 - i / 6) - h_); ctx.line_to(px + 8, py - 50 * (1 - i / 6) + 4); ctx.close_path(); ctx.fill()
    # body
    g = cairo.LinearGradient(0, -130, 0, 10); g.add_color_stop_rgba(0, *rgb(pal["top"])); g.add_color_stop_rgba(0.7, *rgb(pal["body"])); g.add_color_stop_rgba(1, *rgb(pal["belly"]))
    ctx.set_source(g)
    ctx.move_to(-300, -90); ctx.curve_to(-200, -140, 120, -140, 230, -100); ctx.line_to(250, -10)
    ctx.curve_to(100, 14, -200, 14, -300, 0); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.move_to(-300, -90); ctx.curve_to(-200, -140, 120, -140, 230, -100); ctx.line_to(250, -10); ctx.curve_to(100, 14, -200, 14, -300, 0); ctx.close_path(); ctx.clip()
    scales(ctx, -320, -130, 260, 0, 16, pal["dark"], a=0.35)
    ctx.restore()
    ctx.set_source_rgba(*rgb(pal["scute"]))
    for i in range(11):
        bx = -270 + i * 48
        ctx.move_to(bx - 16, -118 + abs(i - 5) * 2); ctx.line_to(bx, -146 + abs(i - 5) * 2); ctx.line_to(bx + 16, -118 + abs(i - 5) * 2); ctx.close_path(); ctx.fill()
    # head: skull top + upper jaw (rotates up), lower jaw (rotates down)
    hx, hy = 230, -70
    ang = 0.55 * clamp(gape)
    # lower jaw
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang * 0.45)
    ctx.set_source_rgba(*rgb(pal["mouth"])); ctx.move_to(0, -6); ctx.line_to(330, 0); ctx.line_to(330, 16); ctx.line_to(0, 30); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["tooth"]))
    for i in range(10): bx = 30 + i * 30; ctx.move_to(bx, 2); ctx.line_to(bx + 7, -16 - (6 if i in (2, 7) else 0)); ctx.line_to(bx + 14, 2); ctx.close_path(); ctx.fill()
    lg = cairo.LinearGradient(0, 0, 0, 50); lg.add_color_stop_rgba(0, *rgb(pal["body"])); lg.add_color_stop_rgba(1, *rgb(pal["belly"]))
    ctx.set_source(lg); ctx.move_to(-20, 6); ctx.line_to(340, 6); ctx.curve_to(352, 10, 352, 30, 330, 34); ctx.curve_to(200, 46, 60, 56, -20, 60); ctx.close_path(); ctx.fill()
    ctx.restore()
    # upper jaw + skull
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-ang * 0.55)
    ctx.set_source_rgba(*rgb(pal["mouth"])); ctx.move_to(0, -10); ctx.line_to(340, -4); ctx.line_to(340, 6); ctx.line_to(0, 10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["tooth"]))
    for i in range(11): bx = 20 + i * 29; ctx.move_to(bx, 2); ctx.line_to(bx + 7, 20 + (8 if i in (3, 8) else 0)); ctx.line_to(bx + 14, 2); ctx.close_path(); ctx.fill()
    ug = cairo.LinearGradient(0, -70, 0, 4); ug.add_color_stop_rgba(0, *rgb(pal["top"])); ug.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(ug)
    ctx.move_to(-30, -60); ctx.curve_to(40, -80, 120, -50, 200, -40); ctx.curve_to(290, -34, 350, -40, 362, -18)
    ctx.curve_to(368, -4, 356, 4, 340, 4); ctx.line_to(-30, 6); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["dark"], 0.6))
    for i in range(7): ctx.arc(110 + i * 34, -30 + 3 * sin(i), 5, 0, 2 * pi); ctx.fill()
    ctx.arc(350, -26, 8, 0, 2 * pi); ctx.fill()
    # eye bump
    ctx.set_source_rgba(*rgb(pal["top"])); _ellipse(ctx, 40, -72, 34, 24); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"])); _ellipse(ctx, 46, -74, 16, 13); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.03, 1); _ellipse(ctx, 47, -74, 4, 11); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(52, -79, 3.5, 0, 2 * pi); ctx.fill()
    ctx.restore()
    if swim < 0.5: legs(False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

WANT = dict(body=(214, 120, 40), body_d=(156, 76, 24), hi=(250, 180, 90), leg=(170, 92, 30), eye=(30, 20, 16), pad=(255, 230, 140))

def weaver_ant(ctx, x, y, s, T, a=1.0, flip=False, pal=WANT, walk=1.0, upside=False, hold=0.0, pads=0.0):
    """Big storybook weaver ant, side view facing right, feet at y. ~420*s long.
    upside=True draws it hanging under a ceiling at y (feet up). hold 0..1 = jaws clamp a block (drawn by caller at mandibles).
    pads 0..1 highlights the sticky foot pads (glow)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, -s if upside else s); ctx.push_group()
    ph = T * 9 * walk
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def leg(hx, k, far, reach):
        sw = 0.35 * sin(ph + k) * walk
        c = mul(pal["leg"], 0.7) if far else pal["leg"]
        kx, ky = hx + reach * 0.55 + 30 * sw, -150
        fx, fy = hx + reach + 50 * sw, 0
        ctx.set_source_rgba(*rgb(c)); ctx.set_line_width(14 if not far else 11)
        ctx.move_to(hx, -95); ctx.line_to(kx, ky); ctx.line_to(fx, fy - 4); ctx.stroke()
        if pads > 0:
            glow(ctx, fx, fy, 30, pal["pad"], 0.7 * pads)
        ctx.set_source_rgba(*rgb(pal["pad"] if pads > 0 else c)); _ellipse(ctx, fx + 6, fy - 4, 12, 7); ctx.fill()
    for i, (hx, k, r) in enumerate(((-20, 0, -110), (10, 2.1, 30), (40, 4.2, 140))): leg(hx, k + 1.0, True, r * 0.9)
    # gaster (abdomen)
    g = cairo.RadialGradient(-150, -150, 10, -140, -120, 110); g.add_color_stop_rgba(0, *rgb(pal["hi"])); g.add_color_stop_rgba(1, *rgb(pal["body_d"]))
    ctx.set_source(g); _ellipse(ctx, -150, -120, 100, 66, -0.25); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["body_d"], 0.6)); ctx.set_line_width(4)
    for k in range(3): ctx.new_path(); ctx.arc(-150, -120, 40 + k * 22, -0.9, 0.9); ctx.stroke()
    # petiole + thorax
    ctx.set_source_rgba(*rgb(pal["body_d"])); _ellipse(ctx, -55, -110, 18, 20); ctx.fill()
    g2 = cairo.LinearGradient(0, -160, 0, -80); g2.add_color_stop_rgba(0, *rgb(pal["hi"])); g2.add_color_stop_rgba(1, *rgb(pal["body"]))
    ctx.set_source(g2); _ellipse(ctx, 10, -112, 62, 30, -0.15); ctx.fill()
    # head
    ctx.set_source(g2); _ellipse(ctx, 110, -130, 50, 42); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["eye"])); _ellipse(ctx, 124, -144, 15, 13); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(129, -149, 5, 0, 2 * pi); ctx.fill()
    # antennae
    ctx.set_source_rgba(*rgb(pal["body_d"])); ctx.set_line_width(7)
    for k, (dx, dy) in enumerate(((60, -60), (40, -85))):
        wv = 8 * sin(T * 5 + k)
        ctx.move_to(130, -165); ctx.line_to(150 + dx * 0.4, -230 + wv); ctx.line_to(150 + dx, -215 + dy * 0.3 + wv); ctx.stroke()
    # mandibles
    op = 0.35 * (1 - hold)
    ctx.set_source_rgba(*rgb(pal["body_d"]))
    for sd in (-1, 1):
        ctx.save(); ctx.translate(150, -112); ctx.rotate(sd * op)
        ctx.move_to(0, -6 * sd); ctx.curve_to(30, -14 * sd, 50, -4 * sd, 58, 6 * sd); ctx.line_to(40, 2 * sd); ctx.curve_to(30, 0, 14, 4 * sd, 0, 8 * sd); ctx.close_path(); ctx.fill()
        ctx.restore()
    for i, (hx, k, r) in enumerate(((-20, 0, -120), (10, 2.1, 30), (40, 4.2, 150))): leg(hx, k, False, r)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

BEETLE = dict(shell=(44, 40, 52), shell_hi=(110, 104, 140), sheen=(150, 200, 255), leg=(30, 28, 36), horn=(36, 32, 42))

def dung_beetle(ctx, x, y, s, T, a=1.0, flip=False, pal=BEETLE, walk=1.0, horns=True, push=0.0, strain=0.0):
    """Horned dung beetle (Onthophagus taurus), side view facing right, feet at y. ~300*s long.
    push 0..1 lowers the head (head-down shove); strain adds a shake."""
    if a <= 0: return
    sh = 3 * sin(T * 40) * strain
    ctx.save(); ctx.translate(x + sh, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 10 * walk
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def leg(hx, k, far, reach):
        sw = 0.35 * sin(ph + k) * walk
        c = mul(pal["leg"], 0.6) if far else pal["leg"]
        ctx.set_source_rgba(*rgb(c)); ctx.set_line_width(12)
        ctx.move_to(hx, -50); ctx.line_to(hx + reach * 0.5 + 20 * sw, -30); ctx.line_to(hx + reach + 30 * sw, 0); ctx.stroke()
        ctx.set_line_width(5)
        for sp in (0.3, 0.6): ctx.move_to(hx + reach * sp + 20 * sw, -30 + 30 * sp); ctx.line_to(hx + reach * sp + 20 * sw + 8, -30 + 30 * sp - 10); ctx.stroke()
    for hx, k, r in ((-50, 1, -70), (0, 3, 20), (40, 5, 90)): leg(hx, k, True, r)
    # elytra (dome)
    g = cairo.RadialGradient(-30, -120, 10, -10, -70, 160); g.add_color_stop_rgba(0, *rgb(pal["shell_hi"])); g.add_color_stop_rgba(1, *rgb(pal["shell"]))
    ctx.set_source(g)
    ctx.move_to(-130, -40); ctx.curve_to(-130, -150, 60, -160, 80, -60); ctx.line_to(80, -36); ctx.curve_to(20, -26, -100, -26, -130, -40); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["sheen"], 0.35)); ctx.set_line_width(8); ctx.new_path(); ctx.arc(-30, -50, 80, pi + 0.5, pi + 1.6); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.set_line_width(3)
    for k in range(4): ctx.new_path(); ctx.arc(-25, -36, 40 + k * 20, pi + 0.25, 2 * pi - 0.5); ctx.stroke()
    # pronotum + head
    hd = 0.35 * push
    ctx.save(); ctx.translate(80, -60); ctx.rotate(hd)
    ctx.set_source(g); _ellipse(ctx, 20, 0, 46, 36); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["shell"])); _ellipse(ctx, 70, 12, 30, 20); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(70, 4, 5, 0, 2 * pi); ctx.fill(); ctx.set_source_rgba(0, 0, 0, 1); ctx.arc(71, 4, 2.5, 0, 2 * pi); ctx.fill()
    if horns:
        ctx.set_source_rgba(*rgb(pal["horn"]))
        for k, off in enumerate((0, 10)):
            ctx.move_to(56 + off, -2); ctx.curve_to(40 + off, -60, 0 + off, -90, -40 + off, -92); ctx.curve_to(-6 + off, -78, 30 + off, -50, 74 + off, 4); ctx.close_path(); ctx.fill()
    ctx.restore()
    for hx, k, r in ((-60, 0, -80), (-5, 2, 25), (45, 4, 100)): leg(hx, k, False, r)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def dung_ball(ctx, x, y, r, T, a=1.0, roll=0.0):
    if a <= 0: return
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgba(0, 0.6, 0.45, 0.3, a); g.add_color_stop_rgba(1, 0.3, 0.2, 0.12, a)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * pi); ctx.fill()
    rr = random.Random(9); ctx.set_source_rgba(0.22, 0.15, 0.08, 0.7 * a); ctx.set_line_width(max(2, r * 0.04))
    for i in range(10):
        an = rr.uniform(0, 2 * pi) + roll; d = rr.uniform(0.2, 0.8) * r
        ctx.move_to(x + d * cos(an), y + d * sin(an)); ctx.line_to(x + d * cos(an) + r * 0.2 * cos(an + 1.3), y + d * sin(an) + r * 0.2 * sin(an + 1.3)); ctx.stroke()

MITE = dict(body=(150, 70, 40), body_hi=(220, 130, 80), leg=(120, 60, 36), claw=(250, 220, 170), hair=(90, 40, 24))

def moss_mite(ctx, x, y, s, T, a=1.0, flip=False, pal=MITE, walk=1.0, grip=0.0):
    """Oribatid moss mite (Archegozetes), side view facing right, feet at y, round armoured body, 8 legs, long bristles.
    ~320*s long. grip 0..1 makes the claws glow and clench."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if flip else s, s); ctx.push_group()
    ph = T * 8 * walk
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def leg(hx, k, far, reach):
        sw = 0.3 * sin(ph + k) * walk
        c = mul(pal["leg"], 0.65) if far else pal["leg"]
        kx, ky = hx + reach * 0.45 + 18 * sw, -120
        fx, fy = hx + reach + 30 * sw, -4
        ctx.set_source_rgba(*rgb(c)); ctx.set_line_width(13)
        ctx.move_to(hx, -70); ctx.line_to(kx, ky); ctx.line_to(fx, fy); ctx.stroke()
        ctx.set_line_width(3)
        for q in (0.3, 0.7):
            px, py = lerp(kx, fx, q), lerp(ky, fy, q); ctx.move_to(px, py); ctx.line_to(px + 18, py - 14); ctx.stroke()
        if grip > 0 and not far: glow(ctx, fx, fy, 30, (255, 210, 120), 0.8 * grip)
        ctx.set_source_rgba(*rgb(pal["claw"])); ctx.set_line_width(5)
        ctx.new_path(); ctx.arc(fx + 6, fy, 9, pi * 0.9, pi * (1.9 + 0.3 * grip)); ctx.stroke()
    for hx, k, r in ((-70, 0, -110), (-30, 1.6, -40), (20, 3.2, 40), (60, 4.8, 120)): leg(hx, k + 0.8, True, r * 0.9)
    # body
    g = cairo.RadialGradient(-30, -150, 10, -10, -100, 150); g.add_color_stop_rgba(0, *rgb(pal["body_hi"])); g.add_color_stop_rgba(1, *rgb(mul(pal["body"], 0.7)))
    ctx.set_source(g); _ellipse(ctx, -20, -100, 120, 82); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35); _ellipse(ctx, -50, -150, 40, 16, -0.3); ctx.fill()
    # bristles
    ctx.set_source_rgba(*rgb(pal["hair"])); ctx.set_line_width(3)
    for i in range(9):
        an = pi + 0.3 + i * 0.3; bx, by = -20 + 118 * cos(an), -100 + 80 * sin(an)
        wv = 0.1 * sin(T * 3 + i)
        ctx.move_to(bx, by); ctx.line_to(bx + 60 * cos(an + wv), by + 60 * sin(an + wv)); ctx.stroke()
    # head (prodorsum)
    ctx.set_source(g); _ellipse(ctx, 105, -86, 42, 34); ctx.fill()
    ctx.set_source_rgba(*rgb(pal["hair"])); ctx.set_line_width(4)
    ctx.move_to(130, -110); ctx.curve_to(170, -150, 190, -150, 200, -130); ctx.stroke()
    ctx.set_source_rgba(0.1, 0.05, 0.03, 1); ctx.arc(122, -96, 7, 0, 2 * pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.arc(124, -99, 2.5, 0, 2 * pi); ctx.fill()
    for hx, k, r in ((-80, 0, -120), (-35, 1.6, -45), (15, 3.2, 45), (55, 4.8, 130)): leg(hx, k, False, r)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def log_prop(ctx, x, y, L, r, a=1.0, ang=0.0):
    """Wooden log centred at (x, y), length L, radius r, rotated ang."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    g = cairo.LinearGradient(0, -r, 0, r); g.add_color_stop_rgba(0, 0.62, 0.42, 0.24, a); g.add_color_stop_rgba(1, 0.36, 0.22, 0.12, a)
    ctx.set_source(g); rrect(ctx, -L / 2, -r, L, 2 * r, r * 0.4); ctx.fill()
    ctx.set_source_rgba(0.28, 0.16, 0.08, 0.6 * a); ctx.set_line_width(4)
    for k in range(4): yy = -r * 0.6 + k * r * 0.4; ctx.move_to(-L / 2 + 20, yy); ctx.line_to(L / 2 - 30, yy + 4); ctx.stroke()
    ctx.set_source_rgba(0.85, 0.68, 0.45, a); _ellipse(ctx, L / 2, 0, r * 0.45, r); ctx.fill()
    ctx.set_source_rgba(0.6, 0.42, 0.24, a); ctx.set_line_width(3)
    for k in (0.3, 0.6): ctx.new_path(); _ellipse(ctx, L / 2, 0, r * 0.45 * k, r * k); ctx.stroke()
    ctx.restore()

def weight_block(ctx, x, y, w, h, label="", a=1.0, col=(90, 96, 110)):
    """Gym-style weight block with a label, top-centre at (x, y)."""
    if a <= 0: return
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, *rgb(mul(col, 1.4), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.7), a))
    ctx.set_source(g); rrect(ctx, x - w / 2, y, w, h, 10); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.set_line_width(4); rrect(ctx, x - w / 2, y, w, h, 10); ctx.stroke()
    if label:
        font(ctx, max(18, h * 0.38), True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, label) / 2, y + h * 0.64); ctx.show_text(label)
