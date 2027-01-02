"""ep33 · Los 5 animales más inteligentes (Top 5) · style vector.
#5 abejorro futbolista, #4 delfín (silbido = nombre, 20 años), #3 cuervo 007 (8 pasos), #2 loro Alex, #1 chimpancé Ayumu.
Each timeline scene is cut into shots every ~2-3 s (hard cuts), keyed to caption-chunk indices."""
import math
import render_lib as L
from render_lib import *
from v2 import *
import v2 as _v2

_bq = _v2.big_q
def big_q(ctx, x, y, size, T, a=1.0, col=None):
    if size <= 1 or a <= 0: return
    _bq(ctx, x, y, size, T, a=a, **({"col": col} if col else {}))

CY = 1340
def ch(ctx, t, t0, text, t1=None, y=CY, size=54, fg=LIME): chip2(ctx, t, t0, text, y=y, size=size, t1=t1, fg=fg)
def push(t0, zoom, fx, fy): return (t0 - 0.05, 0.28, zoom, fx, fy)

def progress(ctx, t, idx, n=5):
    gap, wseg, x0 = 12, (720 - 12 * (n - 1)) / n, (W - 720) / 2
    for i in range(n):
        x = x0 + i * (wseg + gap)
        ctx.set_source_rgba(0, 0, 0, 0.35); rrect(ctx, x, 196, wseg, 12, 6); ctx.fill()
        f = 1.0 if i < idx else (clamp(t / 2.0) if i == idx else 0.0)
        if f > 0: ctx.set_source_rgba(*rgb(LIME, 0.95)); rrect(ctx, x, 196, max(12, wseg * f), 12, 6); ctx.fill()

def big_text(ctx, x, y, text, size, col=LIME, a=1.0, k=1.0):
    if a <= 0 or k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); f_(ctx, CAP_FONT, size)
    w = tw(ctx, text); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.move_to(-w / 2 + 6, 8); ctx.show_text(text)
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(-w / 2, 0); ctx.show_text(text); ctx.restore()

def starfield(ctx, T):
    dark_room(ctx, (10, 12, 30), spot=(80, 120, 255), sy=960, a=0.15)
    for i in range(60):
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(T * 2 + i)); ctx.arc((i * 137) % 1080, (i * 263) % 1920, 1.6, 0, 6.283); ctx.fill()

def dive(ctx, t, T, d, lon, lat, pin_t, lon_from=None, lat_from=None):
    starfield(ctx, T)
    k = eout(min(1, t / max(d, 0.1)))
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.0, 540, 900), (0.2, d - 0.2, 1.8, 540, 900)])
    globe2(ctx, 540, 900, 400, T, lon0=lerp(lon_from if lon_from is not None else lon - 60, lon, k), lat0=lerp(lat_from if lat_from is not None else 0, lat, k),
           pin=(lon, lat) if t > pin_t else None, pin_t=pin_t)
    ctx.restore()

def sea(ctx, T, deep=0.0):
    vgrad(ctx, (40, 150, 200) if not deep else (20, 70, 120), (8, 40, 80) if not deep else (4, 16, 40))
    for i in range(6):
        x = 120 + i * 190 + 30 * math.sin(T * 0.4 + i)
        ctx.set_source_rgba(1, 1, 0.9, 0.06); ctx.move_to(x - 40, 0); ctx.line_to(x + 40, 0); ctx.line_to(x + 160, 1920); ctx.line_to(x + 20, 1920); ctx.fill()
    halftone(ctx, a=0.10, cell=12); vignette(ctx, 0.5)
    for i in range(10):
        by = 1900 - ((T * 120 + i * 190) % 1900); bx = 100 + i * 97 + 20 * math.sin(T * 2 + i)
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(3); ctx.arc(bx, by, 8 + i % 3 * 4, 0, 6.283); ctx.stroke()

def meadow(ctx, T):
    vgrad(ctx, (140, 200, 240), (210, 236, 250), 0, 1050)
    ctx.set_source_rgb(0.42, 0.68, 0.32); ctx.move_to(0, 1050)
    for x in range(0, W + 60, 60): ctx.line_to(x, 1040 - 30 * math.sin(x * 0.005))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    for i in range(9):
        fx, fy = 60 + i * 125, 1180 + 60 * math.sin(i * 2.1)
        ctx.set_source_rgb(*rgb(((240, 90, 140), (250, 220, 60), (255, 255, 255))[i % 3])[:3])
        for k in range(5): ctx.arc(fx + 14 * math.cos(k * 1.256 + T), fy + 14 * math.sin(k * 1.256 + T), 10, 0, 6.283); ctx.fill()
        ctx.set_source_rgb(0.95, 0.75, 0.2); ctx.arc(fx, fy, 8, 0, 6.283); ctx.fill()
    halftone(ctx, a=0.08, cell=12); vignette(ctx, 0.35)

def arena(ctx):
    """Bee football pitch seen from above: green board, white lines."""
    paper(ctx, (64, 150, 80))
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(8)
    ctx.arc(540, 1000, 330, 0, 6.283); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, 0.18); ctx.arc(540, 1000, 90, 0, 6.283); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(6); ctx.arc(540, 1000, 90, 0, 6.283); ctx.stroke()

def brain2(ctx, x, y, r, col=(240, 160, 180), a=1.0):
    if r <= 1 or a <= 0: return
    def p(c):
        for (bx, by, rr) in ((-0.45, -0.05, 0.55), (0.05, -0.3, 0.55), (0.5, -0.05, 0.5), (-0.2, 0.3, 0.5), (0.3, 0.3, 0.45)):
            ell(c, x + bx * r, y + by * r, rr * r, rr * r)
    vshade(ctx, p, col, mul(col, 0.78), off=r * 0.08, cell=max(6, r * 0.09), highlights=[(x - r * 0.3, y - r * 0.55, r * 0.3, r * 0.08, -0.3)])
    ctx.set_source_rgba(*rgb(mul(col, 0.6), 0.8)); ctx.set_line_width(max(2, r * 0.05))
    for i in range(5):
        xx = x - r * 0.7 + i * r * 0.35; ctx.move_to(xx, y - r * 0.5)
        ctx.curve_to(xx + r * 0.2, y - r * 0.2, xx - r * 0.2, y + r * 0.1, xx + r * 0.1, y + r * 0.45); ctx.stroke()

def speaker(ctx, x, y, s, T, on=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    vshade(ctx, lambda c: (c.new_sub_path(), rrect(c, -70, -100, 140, 200, 20)), (60, 64, 80), (34, 36, 48), off=8, cell=8)
    ctx.set_source_rgb(0.15, 0.15, 0.2); ctx.arc(0, 20, 52, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(0.5, 0.52, 0.6); ctx.arc(0, 20, 20 + 4 * on * math.sin(T * 30), 0, 6.283); ctx.fill()
    ctx.set_source_rgb(0.3, 0.3, 0.38); ctx.arc(0, -60, 18, 0, 6.283); ctx.fill()
    ctx.restore()

def wave_rings(ctx, x, y, T, t0, t, col=(255, 240, 120), a=1.0, n=4, rmax=420, ang=0.0, spread=0.7):
    if t < t0: return
    for k in range(n):
        ph = ((t - t0) * 0.9 + k / n) % 1
        ctx.set_source_rgba(*rgb(col, a * (1 - ph))); ctx.set_line_width(10 * (1 - ph) + 3)
        ctx.arc(x, y, 40 + rmax * ph, ang - spread, ang + spread); ctx.stroke()

def note_wave(ctx, x0, y0, w, T, a=1.0, col=LIME):
    """A whistle drawn as a squiggly 'signature' line."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0)
    for i in range(1, 41):
        u = i / 40; ctx.line_to(x0 + w * u * min(1, a * 1.2), y0 - 90 * math.sin(u * 7 + T * 3) * math.sin(u * 3.14) - 60 * u)
    ctx.stroke()

def cage(ctx, x, y, w, h, a=1.0):
    ctx.set_source_rgba(0.85, 0.85, 0.9, a); ctx.set_line_width(7)
    ctx.rectangle(x - w / 2, y - h, w, h); ctx.stroke()
    for i in range(1, 6): ctx.move_to(x - w / 2 + i * w / 6, y - h); ctx.line_to(x - w / 2 + i * w / 6, y); ctx.stroke()

def stone(ctx, x, y, r):
    vshade(ctx, lambda c: ell(c, x, y, r * 1.2, r), (150, 146, 140), (100, 96, 92), off=r * 0.15, cell=max(5, r * 0.2))

def food(ctx, x, y, s=1.0):
    vshade(ctx, lambda c: (c.new_sub_path(), rrect(c, x - 40 * s, y - 30 * s, 80 * s, 60 * s, 14 * s)), (214, 90, 80), (160, 56, 50), off=6, cell=7,
           highlights=[(x - 12 * s, y - 16 * s, 20 * s, 5 * s, 0)])

def puzzle(ctx, T, t, e, x0=0, stage=0.0):
    """The 8-step puzzle (simplified): short stick on a string, 3 cages with stones, a clear box that releases a long stick,
    food in a tube. stage 0..4: 0 nothing done, 1 short stick freed, 2 stones out, 3 box fed (long stick out), 4 food reached."""
    # table
    ctx.set_source_rgb(0.55, 0.38, 0.24); ctx.rectangle(0, 1250, W, 40); ctx.fill()
    # hanging short stick
    sx = 150
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(3); ctx.move_to(sx, 520); ctx.line_to(sx, 760 if stage < 1 else 700); ctx.stroke()
    if stage < 1:
        ctx.set_source_rgb(0.56, 0.38, 0.2); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(sx - 60, 770 + 8 * math.sin(T * 2)); ctx.line_to(sx + 60, 760 - 8 * math.sin(T * 2)); ctx.stroke()
    # cages
    for i in range(3):
        cx = 330 + i * 150; cage(ctx, cx, 1250, 110, 120)
        if stage < 2: stone(ctx, cx, 1205, 26)
    # box with long stick
    bx = 820
    ctx.set_source_rgba(0.7, 0.9, 1, 0.25); rrect(ctx, bx - 90, 980, 180, 270, 10); ctx.fill()
    ctx.set_source_rgba(0.8, 0.95, 1, 0.9); ctx.set_line_width(5); rrect(ctx, bx - 90, 980, 180, 270, 10); ctx.stroke()
    if stage >= 3:
        for k in range(3): stone(ctx, bx - 40 + k * 40, 1110, 20)
    ctx.set_source_rgb(0.56, 0.38, 0.2); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if stage < 3: ctx.move_to(bx - 70, 1180); ctx.line_to(bx + 70, 1180); ctx.stroke()
    else: ctx.move_to(bx - 200, 1235); ctx.line_to(bx + 60, 1235); ctx.stroke()
    # food tube
    ctx.set_source_rgba(0.8, 0.95, 1, 0.9); ctx.set_line_width(5); rrect(ctx, 700, 700, 300, 90, 40); ctx.stroke()
    food(ctx, 930 if stage < 4 else 760, 745, 0.8)

def screen(ctx, x, y, w, h, T, t, t_show, t_mask, nums, a=1.0, flash=None):
    """Touchscreen with digits 1..9 at fixed spots; after t_mask they turn into white squares (except the first touched)."""
    vshade(ctx, lambda c: (c.new_sub_path(), rrect(c, x - w / 2 - 24, y - h / 2 - 24, w + 48, h + 48, 30)), (60, 62, 74), (34, 36, 44), off=8, cell=9)
    ctx.set_source_rgb(0.05, 0.06, 0.1); rrect(ctx, x - w / 2, y - h / 2, w, h, 12); ctx.fill()
    if t < t_show: return
    f_(ctx, CAP_FONT, h * 0.13)
    for i, (u, v) in enumerate(nums):
        px, py = x - w / 2 + u * w, y - h / 2 + v * h
        if t >= t_mask and i > 0:
            ctx.set_source_rgb(0.96, 0.96, 0.96); rrect(ctx, px - h * 0.07, py - h * 0.07, h * 0.14, h * 0.14, 6); ctx.fill()
        elif not (t >= t_mask and i == 0):
            ctx.set_source_rgba(1, 1, 1, ap(t, t_show + 0.03 * i, 0.15)); s_ = str(i + 1); ctx.move_to(px - tw(ctx, s_) / 2, py + h * 0.045); ctx.show_text(s_)
        else:
            ctx.set_source_rgba(*rgb(LIME, 0.9)); ctx.arc(px, py, h * 0.07, 0, 6.283); ctx.fill()

NUMS = [(0.2, 0.3), (0.75, 0.2), (0.5, 0.55), (0.15, 0.78), (0.85, 0.6), (0.4, 0.2), (0.65, 0.85), (0.3, 0.55), (0.9, 0.35)]

def mirror(ctx, x, y, rx, ry, a=1.0):
    ctx.set_source_rgba(0.9, 0.7, 0.3, a); ell(ctx, x, y, rx + 24, ry + 24); ctx.fill()
    g = cairo.LinearGradient(x - rx, y - ry, x + rx, y + ry); g.add_color_stop_rgba(0, 0.8, 0.9, 1, a); g.add_color_stop_rgba(1, 0.45, 0.6, 0.8, a)
    ctx.set_source(g); ell(ctx, x, y, rx, ry); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.set_line_width(14); ctx.move_to(x - rx * 0.5, y - ry * 0.3); ctx.line_to(x - rx * 0.1, y - ry * 0.7); ctx.stroke()

def color_swatches(ctx, t, t0, y=760):
    cols = [(230, 50, 50), (250, 150, 40), (250, 220, 50), (70, 180, 80), (50, 110, 230), (150, 70, 200), (160, 164, 172)]
    for i, c in enumerate(cols):
        k = pop(t, t0 + 0.06 * i)
        if k > 0: vshade(ctx, lambda cc, i=i, k=k: ell(cc, 150 + i * 130, y, 50 * k, 50 * k), c, mul(c, 0.75), off=6, cell=7)

def shapes(ctx, t, t0, y=1000):
    for i in range(5):
        k = pop(t, t0 + 0.07 * i)
        if k <= 0: continue
        x = 180 + i * 180; r = 60 * k; col = (226, 255, 58)
        def p(c, i=i, x=x, r=r):
            c.new_sub_path()
            if i == 0: c.arc(x, y, r, 0, 6.283)
            elif i == 1: rrect(c, x - r, y - r, 2 * r, 2 * r, 6)
            else:
                n = i + 1
                for j in range(n):
                    aa = -math.pi / 2 + j * 2 * math.pi / n; (c.move_to if j == 0 else c.line_to)(x + r * math.cos(aa), y + r * math.sin(aa))
                c.close_path()
        vshade(ctx, p, col, mul(col, 0.7), off=6, cell=7)

def word_bubble(ctx, x, y, text, size=50, a=1.0, k=1.0):
    if a <= 0 or k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); f_(ctx, CAP_FONT, size); w = tw(ctx, text) + size
    ctx.set_source_rgba(1, 1, 1, a); rrect(ctx, -w / 2, -size * 1.1, w, size * 1.7, size * 0.6); ctx.fill()
    ctx.move_to(-w * 0.25, size * 0.55); ctx.line_to(-w * 0.35, size * 1.2); ctx.line_to(-w * 0.1, size * 0.55); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.14, a); ctx.move_to(-tw(ctx, text) / 2, size * 0.18); ctx.show_text(text); ctx.restore()

# hero placements
BX, BY, BS = 520, 1000, 1.25      # bee
DX, DY, DS = 520, 1000, 1.05      # dolphin
CX_, CY_, CS = 470, 1300, 1.2     # crow (feet)
PX, PY, PS = 540, 1300, 1.2       # parrot (feet)
HX, HY, HS = 540, 1420, 1.15      # chimp (bottom)

# ================================================================== HOOK
def hook_1(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    dark_room(ctx, (14, 12, 30), spot=(120, 160, 255), sy=900, a=0.2)
    screen(ctx, 740, 760, 420, 300, T, t, 0.0, 99, NUMS)
    chimp(ctx, 380, 1420, 0.95, T, reach=ap(t, e[1], 0.6), look=(1, -0.5))
    ctx.restore()
    ch(ctx, t, e[1], "CHIMPANCÉ", t1=e[2]); ch(ctx, t, e[2], "VS. UNIVERSITARIOS", size=50)

def hook_2(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (226, 232, 240))
    toy_person(ctx, 300, 1400, 0.75, T, shirt=(40, 110, 220), face="worried")
    toy_person(ctx, 760, 1400, 0.75, T, shirt=(220, 60, 60), face="shock", glasses=True, skin=SKINS[2])
    ctx.restore()
    big_q(ctx, 540, 760, 240 * pop(t, 0.1), T, a=1.0)
    ch(ctx, t, e[3], "MEMORIA")

def hook_3(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1000)])
    sunburst(ctx, T)
    for i, fn in enumerate((lambda: bumblebee(ctx, 200, 700, 0.5 * pop(t, e[4] - 0.2), T),
                           lambda: dolphin(ctx, 760, 720, 0.45 * pop(t, e[4]), T),
                           lambda: crow(ctx, 200, 1270, 0.6 * pop(t, e[4] + 0.2), T),
                           lambda: grey_parrot(ctx, 540, 1270, 0.6 * pop(t, e[4] + 0.4), T),
                           lambda: chimp(ctx, 860, 1280, 0.5 * pop(t, e[4] + 0.6), T))):
        fn()
    ctx.restore()
    ch(ctx, t, e[4], "TOP 5", t1=e[5]); ch(ctx, t, e[5], "MÁS INTELIGENTES", size=50)

def hook_4(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.1, 540, 950)])
    dark_room(ctx, (14, 12, 24), spot=(226, 255, 58), sy=900, a=0.12)
    brain2(ctx, 540, 900, 260 * pop(t, 0.05))
    ctx.restore()
    big_text(ctx, 540, 1260, "#1", 200, k=pop(t, e[6] + 0.1))
    ch(ctx, t, e[8], "¿MÁS LISTO QUE TÚ?", size=50)

# ================================================================== #5 ABEJORRO
def b_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.04, 540, 1000), push(e[1], 1.7, BX + 200, BY)])
    meadow(ctx, T)
    bumblebee(ctx, lerp(-300, BX, eout(min(1, t / 1.0))), BY, BS, T)
    ctx.restore()
    big_text(ctx, 540, 720, "#5", 200, k=pop(t, 0.05)) if t < e[1] else None
    ch(ctx, t, e[1], "ABEJORRO")
    progress(ctx, t, 0)

def b_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 950)])
    xray_grid(ctx)
    bumblebee(ctx, 540, 1000, 1.6, T, fly=0.3, pal=dict(BEE2, yel=(70, 160, 200), yel_d=(40, 110, 150), buff=(90, 180, 210), buff_d=(50, 120, 150)))
    g = cairo.RadialGradient(800, 980, 0, 800, 980, 80); g.add_color_stop_rgba(0, 1, 0.5, 0.7, 0.9 * (0.6 + 0.4 * math.sin(T * 6))); g.add_color_stop_rgba(1, 1, 0.5, 0.7, 0)
    ctx.set_source(g); ctx.arc(800, 980, 80, 0, 6.283); ctx.fill()
    ctx.restore()
    counter2(ctx, t, e[3], 0, 1000000, CY, dur=0.9, prefix="< ", suffix=" NEURONAS", size=48)
    progress(ctx, t, 0)

def b_c(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (236, 228, 214))
    brain2(ctx, 200, 1000, 16, col=(250, 200, 40))
    brain2(ctx, 680, 940, 240 * pop(t, e[5] - 0.1))
    ctx.restore()
    chip2(ctx, t, 0.0, "ABEJORRO", x=200, y=1110, size=36)
    chip2(ctx, t, e[5], "TÚ", x=680, y=1230, size=44)
    ch(ctx, t, e[6], "86.000 MILLONES", size=54)
    progress(ctx, t, 0)

def b_d(ctx, t, T, d, e):
    dive(ctx, t, T, d, -0.1, 51.5, e[9], lon_from=-50, lat_from=20)
    ch(ctx, t, 0.1, "2017", y=650, t1=e[9]); ch(ctx, t, e[9], "LONDRES", y=650)
    progress(ctx, t, 0)

def b_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[11], 1.5, 540, 1000)])
    sunburst(ctx, T, c1=(40, 160, 90), c2=(26, 120, 66))
    bumblebee(ctx, 420, 1000, 1.0, T, fly=0.4, push=1.0)
    soccer_ball(ctx, 720, 1060, 80, T, spin=T * 3)
    ctx.restore()
    ch(ctx, t, e[11], "¡FÚTBOL!")
    progress(ctx, t, 0)

def b_f(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    arena(ctx)
    k = ease(clamp((t - 0.3) / 2.2))
    bx_, by_ = lerp(880, 600, k), lerp(680, 960, k)
    soccer_ball(ctx, bx_, by_, 46, T, spin=-T * 4)
    bumblebee(ctx, bx_ + 110, by_ - 80, 0.45, T, fly=0.2, push=1.0, flip=True)
    ctx.restore()
    ch(ctx, t, 0.2, "A LA PORTERÍA", t1=e[14]); ch(ctx, t, e[14], "PREMIO: AZÚCAR")
    if t > e[14]: drop(ctx, 540, 1000, 0.45 * pop(t, e[14]), (255, 220, 80))
    progress(ctx, t, 0)

def b_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    meadow(ctx, T)
    bumblebee(ctx, 300, 900, 0.75, T, fly=0.5)
    bumblebee(ctx, 760, 1040, 0.75, T + 0.5, fly=0.3, push=1.0)
    soccer_ball(ctx, 960, 1110, 48, T, spin=T * 2)
    magnifier(ctx, 300, 900, 170, a=ap(t, 0.2), ang=0.9)
    ctx.restore()
    ch(ctx, t, 0.3, "APRENDE MIRANDO")
    progress(ctx, t, 0)

def b_h(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    arena(ctx)
    soccer_ball(ctx, 900, 700, 46, T)
    ctx.set_source_rgba(0.9, 0.12, 0.1, ap(t, 0.5)); ctx.set_line_width(14); ctx.move_to(850, 650); ctx.line_to(950, 750); ctx.move_to(950, 650); ctx.line_to(850, 750); ctx.stroke()
    k = ease(clamp((t - e[20] + 0.2) / 1.2))
    soccer_ball(ctx, lerp(680, 580, k), lerp(880, 970, k), 46, T)
    bumblebee(ctx, lerp(680, 580, k) + 100, lerp(880, 970, k) - 70, 0.42, T, fly=0.2, push=1.0, flip=True)
    ctx.restore()
    ch(ctx, t, e[20], "LA MÁS CERCANA", t1=e[21]); ch(ctx, t, e[21], "MENOS TRABAJO")
    progress(ctx, t, 0)

def b_i(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    sunburst(ctx, T, c1=(200, 60, 60), c2=(150, 30, 40))
    bumblebee(ctx, 540, 1050, 1.1, T)
    ctx.restore()
    ts = e[23] - 0.15
    if ts <= t < ts + 2.6: chip2(ctx, t, ts, "+ SÍGUEME", y=560, size=82)
    ch(ctx, t, e[25], "MÁS LISTO…")
    progress(ctx, t, 0)

# ================================================================== #4 DELFÍN
def d_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    sea(ctx, T)
    dolphin(ctx, lerp(-400, DX, eout(min(1, t / 1.1))), DY, DS, T)
    ctx.restore()
    if t < e[1]: big_text(ctx, 540, 720, "#4", 200, k=pop(t, 0.05))
    ch(ctx, t, e[1], "DELFÍN NARIZ DE BOTELLA", size=44)
    progress(ctx, t, 1)

def d_b(ctx, t, T, d, e):
    fx, fy = DX + 360 * DS, DY
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[4], 1.6, fx - 100, fy)])
    sea(ctx, T)
    dolphin(ctx, DX - 40, DY, DS, T, mouth=ap(t, e[4], 0.2))
    ctx.restore()
    note_wave(ctx, 640, 760, 360, T, a=ap(t, e[4], 0.5))
    ch(ctx, t, e[4], "SILBIDO ÚNICO", t1=e[6]); ch(ctx, t, e[6], "= SU NOMBRE")
    progress(ctx, t, 1)

def d_c(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    sea(ctx, T)
    names = [("BAILEY", (120, 150, 176)), ("ALLIE", (150, 130, 190)), ("ZOE", (110, 170, 150))]
    for i, (nm, col) in enumerate(names):
        y = 640 + i * 300
        dolphin(ctx, 380 + (i % 2) * 180, y, 0.5, T + i, pal=dict(DOLPH, base=col, dark=mul(col, 0.7), dots=mul(col, 0.6)))
        note_wave(ctx, 640 + (i % 2) * 120, y - 40, 200, T + i, a=ap(t, 0.2 + 0.3 * i), col=(255, 240, 120))
    ctx.restore()
    ch(ctx, t, 0.3, "CADA UNO, EL SUYO", size=50)
    progress(ctx, t, 1)

def d_d(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (222, 232, 240))
    toy_person(ctx, 330, 1400, 0.8, T, shirt=(250, 250, 250), pants=(60, 70, 100), coat=True, glasses=True, face="o", skin=SKINS[1], hair=(40, 30, 26), arm_up=0.6)
    ctx.set_source_rgb(0.2, 0.2, 0.26); rrect(ctx, 600, 880, 180, 110, 16); ctx.fill()
    ctx.set_source_rgb(0.9, 0.2, 0.2); ctx.arc(640, 935, 14 * (0.7 + 0.3 * math.sin(T * 8)), 0, 6.283); ctx.fill()
    note_wave(ctx, 700, 840, 300, T, a=ap(t, e[9], 0.5), col=(40, 40, 60))
    ctx.restore()
    ch(ctx, t, e[7], "2013", t1=e[9]); ch(ctx, t, e[9], "GRABA SILBIDOS")
    progress(ctx, t, 1)

def d_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    sea(ctx, T, deep=0.5)
    speaker(ctx, 220, 1000, 1.3, T, on=1.0)
    wave_rings(ctx, 320, 1000, T, 0.0, t, ang=0.0, rmax=600)
    ctx.restore()
    ch(ctx, t, 0.2, "BAJO EL AGUA")
    progress(ctx, t, 1)

def d_f(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[13], 1.5, DX + 250, DY)])
    sea(ctx, T)
    dolphin(ctx, DX, DY, DS, T, swim=0.5)
    ctx.restore()
    ch(ctx, t, e[13], "BAILEY", t1=e[15])
    if t > e[14]: note_wave(ctx, 600, 720, 380, T, a=ap(t, e[14], 0.5), col=(255, 240, 120))
    ch(ctx, t, e[15], "SILBIDO DE ALLIE", size=50)
    progress(ctx, t, 1)

def d_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (232, 226, 240))
    k = clamp((t - e[17] + 0.5) / 1.4)
    for i in range(20):
        a_ = 1.0 if i / 20 < k else 0.15
        row, col = divmod(i, 5)
        ctx.set_source_rgba(0.2, 0.2, 0.3, a_); rrect(ctx, 150 + col * 165, 660 + row * 150, 120, 110, 14); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, a_); f_(ctx, CHIP_FONT, 34); s_ = str(1993 + i); ctx.move_to(210 + col * 165 - tw(ctx, s_) / 2, 725 + row * 150); ctx.show_text(s_)
    ctx.restore()
    counter2(ctx, t, e[18], 0, 20, CY, dur=0.9, prefix="+", suffix=" AÑOS", size=64)
    progress(ctx, t, 1)

def d_h(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    sea(ctx, T, deep=0.5)
    speaker(ctx, 880, 1000, 1.1, T, on=1.0)
    wave_rings(ctx, 800, 1000, T, 0.0, t, ang=math.pi, rmax=300)
    k = eout(clamp((t - e[20] + 0.3) / 1.4))
    dolphin(ctx, lerp(100, 450, k), 1000, 0.8, T, swim=1.2, mouth=0.4)
    ctx.restore()
    ch(ctx, t, e[19], "¡LA RECONOCE!")
    progress(ctx, t, 1)

def d_i(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 950)])
    dark_room(ctx, (14, 12, 30), spot=(120, 200, 255), sy=900, a=0.2)
    brain2(ctx, 540, 900, 230, col=(140, 200, 240))
    ctx.restore()
    ch(ctx, t, e[22], "RÉCORD", t1=e[24]); ch(ctx, t, e[24], "MEMORIA MÁS LARGA", size=50)
    progress(ctx, t, 1)

def d_j(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.1, 540, 1000)])
    dark_room(ctx, (20, 18, 30), spot=(255, 210, 120), sy=1050, a=0.22)
    crow(ctx, 540, 1350, 1.0, T, a=0.0 if t < e[27] else 1.0, look=1.0)
    ctx.restore()
    if t < e[27]: big_q(ctx, 540, 1000, 300 * pop(t, 0.1), T)
    ch(ctx, t, e[28], "RESUELVE")
    progress(ctx, t, 1)

# ================================================================== #3 CUERVO
def c_a(ctx, t, T, d, e):
    fx, fy = CX_ + 150 * CS, CY_ - 370 * CS
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.04, 540, 1000), push(e[1], 1.7, fx, fy)])
    sunburst(ctx, T, c1=(236, 150, 50), c2=(200, 110, 30))
    crow(ctx, CX_, CY_, CS, T, hop=1.0 if t < 0.8 else 0.0)
    ctx.restore()
    if t < e[1]: big_text(ctx, 540, 720, "#3", 200, k=pop(t, 0.05))
    ch(ctx, t, e[1], "CUERVO", t1=e[2]); ch(ctx, t, e[2], "NUEVA CALEDONIA", size=50)
    progress(ctx, t, 2)

def c_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    meadow(ctx, T)
    ctx.set_source_rgb(0.45, 0.3, 0.18); ctx.rectangle(0, 1280, W, 40); ctx.fill()
    crow(ctx, 420, 1290, 1.0, T, stick=ap(t, e[4] - 0.3, 0.4), peck=0.2)
    ctx.restore()
    ch(ctx, t, e[4], "HERRAMIENTAS")
    progress(ctx, t, 2)

def c_c(ctx, t, T, d, e):
    dive(ctx, t, T, d, 174.8, -36.8, e[6], lon_from=110, lat_from=-5)
    ch(ctx, t, 0.0, "2014", y=650, t1=e[6]); ch(ctx, t, e[6], "NUEVA ZELANDA", y=650)
    progress(ctx, t, 2)

def c_d(ctx, t, T, d, e):
    fx, fy = CX_ + 150 * CS, CY_ - 370 * CS
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[8], 1.6, fx, fy)])
    dark_room(ctx, (14, 14, 26), spot=(150, 170, 255), sy=1000, a=0.2)
    crow(ctx, CX_, CY_, CS, T, look=1.0)
    ctx.restore()
    ch(ctx, t, e[8], "AGENTE 007")
    progress(ctx, t, 2)

def c_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (236, 228, 214))
    puzzle(ctx, T, t, e, stage=0)
    ctx.restore()
    n = int(clamp((t - e[10] + 0.1) / 0.9) * 8) if t > e[10] - 0.1 else 0
    for i in range(8):
        ctx.set_source_rgba(*rgb(LIME if i < n else (60, 60, 70), 1)); ctx.arc(225 + i * 90, 470, 26, 0, 6.283); ctx.fill()
    ch(ctx, t, e[10], "8 PASOS")
    progress(ctx, t, 2)

def c_f(ctx, t, T, d, e):
    st = 0 if t < e[12] else 1
    if t > e[13] + 0.6: st = 2
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (236, 228, 214))
    puzzle(ctx, T, t, e, stage=st)
    crow(ctx, 160 if st == 0 else 480, 1250, 0.55, T, stick=1.0 if st >= 1 else 0.0, peck=0.5 if st == 2 else 0.0)
    ctx.restore()
    ch(ctx, t, 0.0, "1. SOLTAR EL PALITO", t1=e[13], size=46); ch(ctx, t, e[13], "2. SACAR 3 PIEDRAS", size=46)
    progress(ctx, t, 2)

def c_g(ctx, t, T, d, e):
    st = 2 if t < e[16] else 3
    if t > e[18]: st = 4
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000), push(e[18], 1.5, 820, 880)])
    paper(ctx, (236, 228, 214))
    puzzle(ctx, T, t, e, stage=st)
    crow(ctx, 640 if st < 4 else 600, 1250, 0.55, T, stick=1.0 if st >= 3 else 0.0, flip=False)
    ctx.restore()
    ch(ctx, t, 0.0, "3. PIEDRAS A LA CAJA", t1=e[17], size=46); ch(ctx, t, e[17], "4. PALO LARGO", t1=e[18], size=46); ch(ctx, t, e[18], "¡COMIDA!")
    progress(ctx, t, 2)

def c_h(ctx, t, T, d, e):
    fx, fy = CX_ + 150 * CS, CY_ - 370 * CS
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[21], 1.6, fx, fy)])
    sunburst(ctx, T)
    crow(ctx, CX_, CY_, CS, T, hop=1.0 if t > e[21] else 0.0)
    ctx.restore()
    if t < e[21]: big_q(ctx, 800, 700, 180 * pop(t, 0.2), T)
    ch(ctx, t, 0.1, "NUNCA LO HABÍA VISTO", t1=e[21], size=46); ch(ctx, t, e[21], "¡RESUELTO!")
    progress(ctx, t, 2)

def c_i(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.1, 540, 1000)])
    dark_room(ctx, (20, 18, 30), spot=(255, 210, 120), sy=1050, a=0.22)
    grey_parrot(ctx, 540, 1400, 1.0, T, a=1.0 if t > e[23] else 0.0, talk=1.0)
    ctx.restore()
    if t < e[23]: big_text(ctx, 540, 1000, "#2", 300, k=pop(t, 0.05))
    else: word_bubble(ctx, 780, 700, "¡HOLA!", 60, k=pop(t, e[23] + 0.1))
    progress(ctx, t, 2)

# ================================================================== #2 LORO
def p_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[4], 1.7, PX + 130 * PS, PY - 400 * PS)])
    sunburst(ctx, T, c1=(200, 60, 60), c2=(150, 30, 40))
    perch(ctx, PX + 20, PY + 2, 520); grey_parrot(ctx, PX, PY, PS, T)
    ctx.restore()
    ch(ctx, t, e[1], "LORO GRIS AFRICANO", t1=e[4], size=48); ch(ctx, t, e[4], "ALEX")
    progress(ctx, t, 3)

def p_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1050)])
    paper(ctx, (226, 232, 240))
    toy_person(ctx, 290, 1420, 0.78, T, shirt=(250, 250, 250), pants=(60, 70, 100), coat=True, glasses=False, face="smile", skin=SKINS[0], hair=(180, 120, 60))
    perch(ctx, 730, 1102, 260); grey_parrot(ctx, 720, 1100, 0.6, T)
    ctx.restore()
    ch(ctx, t, e[6], "IRENE PEPPERBERG", t1=e[8], size=50)
    counter2(ctx, t, e[8], 0, 30, CY, dur=0.7, suffix=" AÑOS", size=64)
    progress(ctx, t, 3)

def p_c(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    dark_room(ctx, (20, 24, 40), spot=(255, 220, 150), sy=1100, a=0.2)
    perch(ctx, 300, 1402, 300); grey_parrot(ctx, 290, 1400, 0.8, T, talk=1.0)
    words = ["AGUA", "LLAVE", "VERDE", "CORCHO", "NUEZ", "PAPEL"]
    for i, w in enumerate(words):
        k = pop(t, e[10] - 0.3 + 0.12 * i)
        if k > 0: word_bubble(ctx, 720 + (i % 2) * 90 - 40, 560 + i * 110, w, 40, k=k)
    ctx.restore()
    counter2(ctx, t, e[10], 0, 100, CY, dur=0.8, prefix="+", suffix=" PALABRAS", size=56)
    progress(ctx, t, 3)

def p_d(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 950)])
    paper(ctx, (238, 232, 220))
    color_swatches(ctx, t, e[11] - 0.1)
    shapes(ctx, t, e[12] - 0.1)
    ctx.restore()
    ch(ctx, t, e[11], "7 COLORES", t1=e[12]); ch(ctx, t, e[12], "5 FORMAS")
    progress(ctx, t, 3)

def p_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    paper(ctx, (222, 236, 228))
    for i in range(6):
        k = pop(t, e[14] - 0.2 + 0.1 * i)
        if k > 0: vshade(ctx, lambda c, i=i, k=k: (c.new_sub_path(), rrect(c, 150 + i * 135 - 50 * k, 800 - 50 * k, 100 * k, 100 * k, 18 * k)), (240, 120, 60), (190, 80, 40), off=6, cell=7)
    perch(ctx, 550, 1302, 300); grey_parrot(ctx, 540, 1300, 0.7, T, talk=ap(t, e[14], 0.2))
    ctx.restore()
    counter2(ctx, t, e[14] - 0.2, 0, 6, CY, dur=0.6, size=90)
    progress(ctx, t, 3)

def p_f(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[18], 1.45, 540, 860)])
    dark_room(ctx, (26, 22, 40), spot=(200, 220, 255), sy=900, a=0.2)
    mirror(ctx, 760, 900, 190, 280)
    ctx.save(); ctx.rectangle(570, 600, 400, 600); ctx.clip()
    perch(ctx, 830, 1302, 260); grey_parrot(ctx, 820, 1300, 0.62, T, flip=True, pal=dict(PARROT, base=(176, 190, 210), dark=(130, 146, 170)))
    ctx.restore()
    perch(ctx, 330, 1302, 260); grey_parrot(ctx, 320, 1300, 0.62, T, talk=ap(t, e[17], 0.2) * (1 - ap(t, e[19], 0.2)))
    ctx.restore()
    if t > e[18]: word_bubble(ctx, 380, 720, "¿DE QUÉ COLOR?", 44, k=pop(t, e[18]))
    ch(ctx, t, e[16], "ESPEJO", t1=e[18]); ch(ctx, t, e[18], "GRIS")
    progress(ctx, t, 3)

def p_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1050)])
    vgrad(ctx, (30, 36, 80), (12, 14, 36)); halftone(ctx, a=0.1, cell=12)
    for i in range(40):
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(T * 2 + i)); ctx.arc((i * 137) % 1080, (i * 263) % 900, 1.6, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(0.95, 0.92, 0.75); ctx.arc(860, 480, 70, 0, 6.283); ctx.fill()
    walk = clamp((t - e[20] + 0.3) / 2.5)
    toy_person(ctx, lerp(300, 120, walk), 1420, 0.7, T, shirt=(250, 250, 250), pants=(60, 70, 100), coat=True, skin=SKINS[0], hair=(180, 120, 60), arm_up=0.5 if t > e[22] else 0.0)
    perch(ctx, 730, 1202, 260); grey_parrot(ctx, 720, 1200, 0.65, T, flip=True, talk=ap(t, e[22], 0.2))
    ctx.restore()
    lines = [(e[22], "PÓRTATE BIEN"), (e[23], "TE QUIERO"), (e[24], "NOS VEMOS MAÑANA")]
    for i, (ti, w) in enumerate(lines):
        if t > ti: word_bubble(ctx, 640, 560 + i * 120, w, 40, k=pop(t, ti))
    if t > e[23]: heart(ctx, 900, 820, 0.8 * pop(t, e[23]), (240, 60, 80))
    progress(ctx, t, 3)

def p_h(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1000)])
    dark_room(ctx, (30, 24, 40), spot=(255, 220, 180), sy=1000, a=0.22)
    perch(ctx, 550, 1302, 300); grey_parrot(ctx, 540, 1300, 0.9, T, bob=0.3)
    ctx.restore()
    ch(ctx, t, 0.1, "ÚLTIMAS PALABRAS", t1=e[27], size=50)
    ch(ctx, t, e[27], "2007")
    progress(ctx, t, 3)

def p_i(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.15, 540, 900)])
    dark_room(ctx, (14, 12, 24), spot=(226, 255, 58), sy=900, a=0.12)
    ctx.restore()
    big_text(ctx, 540, 1040, "#1", 380, k=pop(t, e[29] - 0.1))
    progress(ctx, t, 3)

# ================================================================== #1 CHIMPANCÉ
def h_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.04, 540, 1000), push(e[1], 1.6, HX, HY - 530 * HS)])
    sunburst(ctx, T, c1=(236, 190, 70), c2=(196, 140, 40))
    chimp(ctx, HX, HY, HS, T, face="grin" if t > e[1] else "calm")
    ctx.restore()
    ch(ctx, t, e[1], "CHIMPANCÉ")
    progress(ctx, t, 4)

def h_b(ctx, t, T, d, e):
    dive(ctx, t, T, d, 135.8, 35.0, e[2] + 0.2, lon_from=80, lat_from=10)
    ch(ctx, t, e[2] + 0.2, "JAPÓN", y=650, t1=e[4]); ch(ctx, t, e[4], "AYUMU", y=650)
    progress(ctx, t, 4)

def h_c(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    dark_room(ctx, (14, 12, 30), spot=(120, 160, 255), sy=900, a=0.2)
    screen(ctx, 540, 820, 760, 560, T, t, e[7] - 0.1, 99, NUMS)
    ctx.restore()
    ch(ctx, t, e[9], "DEL 1 AL 9")
    progress(ctx, t, 4)

def h_d(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    dark_room(ctx, (14, 12, 30), spot=(120, 160, 255), sy=900, a=0.2)
    screen(ctx, 620, 760, 600, 440, T, t, 0.0, e[12] + 0.3, NUMS)
    chimp(ctx, 330, 1480, 0.95, T, reach=ap(t, e[11] - 0.4, 0.4) * (1 - ap(t, e[12] + 0.6, 0.4)), look=(1, -0.6))
    ctx.restore()
    ch(ctx, t, e[11], "TOCA EL 1", t1=e[13]); ch(ctx, t, e[13], "¡SE TAPAN!")
    progress(ctx, t, 4)

def h_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[16], 1.4, 540, 800)])
    dark_room(ctx, (14, 12, 30), spot=(120, 160, 255), sy=900, a=0.2)
    screen(ctx, 540, 820, 760, 560, T, t, -1, -0.5, NUMS)
    # order trail
    n = int(clamp((t - 0.2) / 2.0) * 9)
    ctx.set_source_rgba(*rgb(LIME, 0.9)); ctx.set_line_width(8)
    for i in range(1, n):
        (u0, v0), (u1, v1) = NUMS[i - 1], NUMS[i]
        ctx.move_to(160 + u0 * 760, 540 + v0 * 560); ctx.line_to(160 + u1 * 760, 540 + v1 * 560); ctx.stroke()
    for i in range(n): ctx.arc(160 + NUMS[i][0] * 760, 540 + NUMS[i][1] * 560, 16, 0, 6.283); ctx.fill()
    ctx.restore()
    ch(ctx, t, 0.0, "EN ORDEN", t1=e[16]); ch(ctx, t, e[16], "DE MEMORIA")
    progress(ctx, t, 4)

def timer_bar(ctx, t, t0, dur_show, label):
    x, y, w = 190, 1120, 700
    ctx.set_source_rgba(0, 0, 0, 0.5); rrect(ctx, x, y, w, 40, 20); ctx.fill()
    k = 1 - clamp((t - t0) / dur_show) if t > t0 else 1
    ctx.set_source_rgba(*rgb(LIME, 0.95)); rrect(ctx, x, y, max(20, w * k), 40, 20); ctx.fill()

def h_f(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    paper(ctx, (226, 232, 240))
    chimp(ctx, 300, 1450, 0.6, T, face="calm")
    toy_person(ctx, 760, 1450, 0.62, T, shirt=(40, 110, 220), face="smile")
    ctx.restore()
    ch(ctx, t, e[19], "2/3 DE SEGUNDO", t1=e[21], size=50); ch(ctx, t, e[21], "EMPATE")
    progress(ctx, t, 4)

def h_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[24], 1.5, 540, 820)])
    dark_room(ctx, (14, 12, 30), spot=(255, 90, 110), sy=900, a=0.2)
    flick = e[23]
    screen(ctx, 540, 820, 760, 560, T, t, flick, flick + 0.2, NUMS)
    ctx.restore()
    ch(ctx, t, e[23], "1/5 DE SEGUNDO", size=50)
    progress(ctx, t, 4)

def h_h(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    paper(ctx, (240, 222, 216))
    toy_person(ctx, 330, 1420, 0.75, T, shirt=(40, 110, 220), face="worried")
    toy_person(ctx, 740, 1420, 0.75, T, shirt=(220, 60, 60), face="shock", glasses=True, skin=SKINS[2])
    ctx.restore()
    counter2(ctx, t, e[27] - 0.1, 0, 40, CY, dur=0.6, suffix=" %", size=90)
    progress(ctx, t, 4)

def h_i(ctx, t, T, d, e):
    fx, fy = HX, HY - 530 * HS
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.04, 540, 1000), push(e[29], 1.6, fx, fy)])
    sunburst(ctx, T)
    chimp(ctx, HX, HY, HS, T, face="grin")
    ctx.restore()
    ch(ctx, t, e[28], "AYUMU", t1=e[29]); ch(ctx, t, e[29], "MISMO NIVEL", t1=e[30])
    progress(ctx, t, 4)

def h_j(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    sunburst(ctx, T, c1=(236, 190, 70), c2=(196, 140, 40))
    chimp(ctx, 540, 1350, 0.9, T, face="grin", reach=0.6 + 0.4 * math.sin(T * 3))
    ctx.restore()
    for i, px in enumerate((120, 250, 830, 960)): toy_person(ctx, px, 1500, 0.22, T, shirt=(150, 150, 160), face="worried", phase=i, a=ap(t, e[32], 0.3))
    ch(ctx, t, e[31], "CHIMPANCÉ 1", t1=e[33]); ch(ctx, t, e[33], "HUMANOS 0")
    progress(ctx, t, 4)

# ================================================================== OUTRO: pull-back to the opening picture, then brand badge
def o_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.6, 380, 880), (0.1, min(3.0, d), 1.06, 540, 1000)])
    dark_room(ctx, (14, 12, 30), spot=(120, 160, 255), sy=900, a=0.2)
    screen(ctx, 740, 760, 420, 300, T, t, 0.0, 99, NUMS)
    chimp(ctx, 380, 1420, 0.95, T, reach=0.3, look=(1, -0.5))
    ctx.restore()
    ch(ctx, t, e[3], "COMENTA")

_OUTRO_BG = BG((30, 40, 120), (12, 14, 40), (240, 190, 90), 7)
def o_b(ctx, t, T, d, e):
    scene_outro(ctx, t, T, _OUTRO_BG)
    chip2(ctx, t, 0.0, "+ SÍGUEME", y=CY, size=70)

PLAN = {
    "hook": [(0, hook_1), (3, hook_2), (4, hook_3), (6, hook_4)],
    "top5": [(0, b_a), (2, b_b), (5, b_c), (7, b_d), (10, b_e), (12, b_f), (16, b_g), (18, b_h), (22, b_i)],
    "top4": [(0, d_a), (3, d_b), (7, d_d), (10, d_e), (12, d_f), (16, d_g), (19, d_h), (22, d_i), (26, d_j)],
    "top3": [(0, c_a), (3, c_b), (5, c_c), (7, c_d), (9, c_e), (11, c_f), (15, c_g), (19, c_h), (22, c_i)],
    "top2": [(0, p_a), (5, p_b), (9, p_c), (11, p_d), (13, p_e), (15, p_f), (19, p_g), (25, p_h), (28, p_i)],
    "top1": [(0, h_a), (2, h_b), (6, h_c), (11, h_d), (14, h_e), (17, h_f), (22, h_g), (25, h_h), (28, h_i), (30, h_j)],
    "outro": [(0, o_a), (5, o_b)],
}
LIGHT_SHOTS = {hook_2, b_c, d_d, d_g, c_e, c_f, c_g, p_b, p_d, p_e, h_f, h_h}
_state = {"light": False}

def is_light(name, t):
    return _state["light"]

def build(EV):
    out = []
    for name, shots in PLAN.items():
        ev = EV[name]
        starts = [(0.0 if ci == 0 else max(0.0, ev[ci] - 0.08), fn) for ci, fn in shots]
        def draw(ctx, t, T, st, starts=starts, ev=ev):
            i = max(k for k, (s0, _) in enumerate(starts) if s0 <= t)
            s0, fn = starts[i]
            d = (starts[i + 1][0] - s0) if i + 1 < len(starts) else 6.0
            e = [x - s0 for x in ev]
            _state["light"] = fn in LIGHT_SHOTS
            ctx.save(); fn(ctx, t - s0, T, d, e); ctx.restore()
        out.append((name, _OUTRO_BG, draw))
    return out
