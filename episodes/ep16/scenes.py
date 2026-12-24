"""Episode 16: Top 5 súper sentidos del reino animal (lechuza común, polilla de la cera, ornitorrinco, elefante, topo de nariz estrellada)."""
import os, json
from render_lib import *
from render_lib import _ellipse

_S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")))
SENT = {}
for _sc in _S["scenes"]:
    _i, _l = 0, []
    for _se in _sc["sentences"]: _l.append(_i); _i += len(_se)
    SENT[_sc["name"]] = _l

GOLD = (240, 190, 90)
SAND = (236, 196, 120)
BLUE = (110, 180, 255)
CYAN = (120, 220, 255)
CORAL = (255, 130, 100)
PINK = (250, 140, 170)
GREEN = (120, 220, 150)
VIOLET = (180, 140, 255)
WHITE = (255, 255, 255)
N = 5

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)
def times(e, name): return [e[i] for i in SENT[name]] + [99.0]

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def zoom(ctx, cx, cy, z):
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def small_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True); w = spaced_w(ctx, txt, 4)
    ctx.set_source_rgba(*rgb(col, a)); spaced(ctx, txt, x - w / 2, y, 4)

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

def teaser(ctx, t, T, t0, txt, col=GOLD, y=800):
    """Locked mystery card for the next item."""
    a = ap(t, t0)
    if a <= 0: return
    s = pop(t, t0) * (1 + 0.04 * math.sin(T * 3.5))
    ctx.save(); ctx.translate(W / 2, y); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a * (0.8 + 0.2 * math.sin(T * 4)))
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 30); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.new_path(); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

def crown(ctx, x, y, s, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, 0, 220, GOLD, 0.4 * a)
    ctx.set_source_rgba(*rgb(GOLD, a))
    ctx.move_to(-110, 60); ctx.line_to(-130, -60); ctx.line_to(-60, 0); ctx.line_to(0, -90); ctx.line_to(60, 0); ctx.line_to(130, -60); ctx.line_to(110, 60); ctx.close_path(); ctx.fill()
    ctx.restore()

def card(ctx, x, y, r, col, a, draw, n=None, lock=False, hi=0.0):
    if a <= 0: return
    glow(ctx, x, y, r * 1.7 * (1 + hi), col, (0.3 + 0.4 * hi) * a)
    ctx.set_source_rgba(0.05, 0.06, 0.1, 0.88 * a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    if lock:
        font(ctx, r * 1.1, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, "?") / 2, y + r * 0.38); ctx.show_text("?")
    else:
        ctx.save(); ctx.arc(x, y, r - 6, 0, 2 * math.pi); ctx.clip(); faded(ctx, a, draw); ctx.restore()
    if n is not None:
        font(ctx, 34, True); s = "#%d" % n
        ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(x - tw(ctx, s) / 2, y + r + 46); ctx.show_text(s)

def number_in(ctx, t, txt, col, t0=0.1, t1=1.6):
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=700))

def crossed(ctx, x, y, r, a, col=CORAL):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(x - r * 0.7, y + r * 0.7); ctx.line_to(x + r * 0.7, y - r * 0.7); ctx.stroke()

def check(ctx, x, y, s, a, col=GREEN):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(16 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 40 * s, y); ctx.line_to(x - 10 * s, y + 30 * s); ctx.line_to(x + 45 * s, y - 35 * s); ctx.stroke()

def shock_rings(ctx, x, y, t, t0, col, a=1.0, n=3, rmax=420, period=None):
    if a <= 0 or t < t0: return
    tt = t - t0
    if period: tt = tt % period
    for i in range(n):
        k = (tt - i * 0.18) / 0.9
        if 0 < k < 1:
            ctx.set_source_rgba(*rgb(col, a * (1 - k))); ctx.set_line_width(10 * (1 - k) + 2)
            ctx.new_path(); ctx.arc(x, y, 20 + rmax * eout(k), 0, 2 * math.pi); ctx.stroke()

def waves(ctx, x, y, T, col, a=1.0, n=4, spread=0.6, ang=0.0, rmax=260, speed=0.8):
    """Expanding arcs from (x, y) toward angle ang."""
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        k = ((T * speed) + i / n) % 1.0
        r = 20 + rmax * k
        ctx.set_source_rgba(*rgb(col, a * (1 - k) * 0.9)); ctx.set_line_width(8 * (1 - k) + 2)
        ctx.new_path(); ctx.arc(x, y, r, ang - spread, ang + spread); ctx.stroke()

def mud(ctx, y, a=1.0, col=(0.32, 0.26, 0.18)):
    g = cairo.LinearGradient(0, y, 0, y + 300); g.add_color_stop_rgba(0, *col, 0.95 * a); g.add_color_stop_rgba(0.55, col[0] * 0.6, col[1] * 0.6, col[2] * 0.6, 0.9 * a); g.add_color_stop_rgba(1, col[0] * 0.5, col[1] * 0.5, col[2] * 0.5, 0)
    ctx.set_source(g); ctx.move_to(0, y)
    for i in range(0, W + 41, 40): ctx.line_to(i, y + 10 * math.sin(i * 0.02))
    ctx.line_to(W, y + 300); ctx.line_to(0, y + 300); ctx.close_path(); ctx.fill()

def reeds(ctx, T, y, a=1.0, seed=14, n=14):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(0, W); h = r.uniform(120, 260)
        ctx.set_source_rgba(0.2, 0.45, 0.28, 0.6 * a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, y); ctx.curve_to(x + 6, y - h * 0.5, x + 12 * math.sin(T + i), y - h * 0.8, x + 16 * math.sin(T * 0.8 + i), y - h); ctx.stroke()

def moon(ctx, x, y, r, a=1.0):
    glow(ctx, x, y, r * 3, (200, 220, 255), 0.35 * a)
    ctx.set_source_rgba(0.95, 0.96, 1, a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.8, 0.84, 0.92, a); ctx.arc(x - r * 0.3, y - r * 0.2, r * 0.18, 0, 2 * math.pi); ctx.fill(); ctx.arc(x + r * 0.25, y + r * 0.3, r * 0.12, 0, 2 * math.pi); ctx.fill()

def night_sky(ctx, T, a=1.0, seed=8):
    r = random.Random(seed)
    for i in range(60):
        x, y = r.uniform(0, W), r.uniform(420, 1150)
        ctx.set_source_rgba(1, 1, 1, a * (0.3 + 0.3 * math.sin(T * 2 + i))); ctx.arc(x, y, r.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()

def perch(ctx, y):
    ctx.set_source_rgba(0.36, 0.25, 0.17, 1); ctx.set_line_width(34); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-40, y + 10); ctx.curve_to(300, y - 6, 700, y + 4, 1120, y - 14); ctx.stroke()
    ctx.set_source_rgba(0.5, 0.36, 0.24, 1); ctx.set_line_width(8); ctx.move_to(-40, y); ctx.curve_to(300, y - 16, 700, y - 6, 1120, y - 24); ctx.stroke()

def darkness(ctx, k):
    if k > 0: ctx.set_source_rgba(0, 0, 0.02, 0.8 * clamp(k)); ctx.paint()

def bolt(ctx, x, y, s, a, col=CYAN):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, 0, 260, col, 0.5 * a)
    ctx.set_source_rgba(*rgb(col, a))
    ctx.move_to(30, -160); ctx.line_to(-70, 20); ctx.line_to(-5, 20); ctx.line_to(-40, 160); ctx.line_to(80, -30); ctx.line_to(10, -30); ctx.line_to(50, -160); ctx.close_path(); ctx.fill()
    ctx.restore()

def bulb(ctx, x, y, s, a, on=False):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if on: glow(ctx, 0, 0, 200, (255, 230, 140), 0.6 * a)
    ctx.set_source_rgba(1, 0.92, 0.6, a) if on else ctx.set_source_rgba(0.6, 0.62, 0.7, a)
    ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.5, 0.52, 0.58, a); rrect(ctx, -34, 56, 68, 50, 10); ctx.fill()
    ctx.restore()

def worm(ctx, x, y, s, T, a=1.0, col=(230, 130, 130)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-60, 0)
    for i in range(1, 13): ctx.line_to(-60 + i * 10, 10 * math.sin(i * 0.8 + T * 5))
    ctx.stroke(); ctx.restore()

def shrimp(ctx, x, y, s, T, a=1.0, col=(240, 150, 120)):
    """Small curled shrimp facing right, centre (x, y), ~120*s wide."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(6):   # body segments along an arc, thick at the head, thin at the tail
        ang = -0.3 - i * 0.42; r = 34
        sx, sy = r * math.cos(ang) - 10, -r * math.sin(ang) * 0.9
        ctx.set_source_rgba(*rgb(mul(col, 1.0 - 0.05 * i), a)); ctx.arc(sx, sy, 20 - i * 2.2, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.85), a))
    ctx.move_to(-52, 20); ctx.line_to(-76, 36); ctx.line_to(-50, 44); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 30, -2, 26, 18); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.8), a)); ctx.set_line_width(3)
    for k in range(2): ctx.move_to(50, -8); ctx.curve_to(80, -40 - k * 10, 110, -30, 120 + 5 * math.sin(T * 6 + k), -20 - k * 14); ctx.stroke()
    for k in range(4): ctx.move_to(5 - k * 12, 14); ctx.line_to(2 - k * 12, 34 + 4 * math.sin(T * 8 + k)); ctx.stroke()
    ctx.set_source_rgba(0.05, 0.05, 0.05, a); ctx.arc(40, -8, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def hamster(ctx, x, y, s, a=1.0, col=(232, 176, 110)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 0, -55, 80, 55); ctx.fill()
    ctx.arc(55, -80, 40, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 0.96, 0.9, a); _ellipse(ctx, 10, -30, 55, 28); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.8), a)); ctx.arc(40, -118, 16, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.05, 0.04, 0.04, a); ctx.arc(70, -86, 6, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.9, 0.5, 0.55, a); ctx.arc(94, -74, 5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def freq_wave(ctx, x0, x1, y, T, cycles, amp, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5)
    n = int(x1 - x0)
    for i in range(0, n + 1, 2):
        xx = x0 + i; yy = y + amp * math.sin(i / n * cycles * 2 * math.pi - T * 6)
        (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
    ctx.stroke()

def reticle(ctx, x, y, r, T, a, col=CORAL):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(T * 0.8)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.stroke()
    for k in range(4):
        ctx.rotate(math.pi / 2); ctx.move_to(r * 0.6, 0); ctx.line_to(r * 1.3, 0); ctx.stroke()
    ctx.restore()

def hbars(ctx, k, rows, y0, col, maxw=760, x0=160):
    """Horizontal bars [(label, value, colour)] growing with k (0..1)."""
    vmax = max(v for _, v, _ in rows)
    for i, (lab, v, c) in enumerate(rows):
        kk = eout(k * 1.4 - i * 0.2)
        if kk <= 0: continue
        y = y0 + i * 150
        font(ctx, 36, True); ctx.set_source_rgba(1, 1, 1, kk); ctx.move_to(x0, y - 18); ctx.show_text(lab)
        ctx.set_source_rgba(1, 1, 1, 0.12 * kk); rrect(ctx, x0, y, maxw, 54, 27); ctx.fill()
        ww = max(54, maxw * v / vmax * kk)
        glow(ctx, x0 + ww, y + 27, 80, c, 0.35 * kk)
        ctx.set_source_rgba(*rgb(c, 0.95 * kk)); rrect(ctx, x0, y, ww, 54, 27); ctx.fill()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    s = times(e, "hook")
    st["bg"].draw(ctx, T, glow_y=850)
    aA = win(t, 0, e[4])
    if aA > 0:
        def d():
            z = lerp(0.8, 1.15, clamp(t / 3.8))
            ctx.save(); zoom(ctx, 540, 820, z)
            star_nose(ctx, 540, 820, 300, T, sensors=ap(t, e[2]))
            ctx.restore()
            # tiny worm vanishing in a blink
            if t < e[3]: worm(ctx, 540, 1180, 1.2, T)
            else: shock_rings(ctx, 540, 1180, t, e[3], PINK, n=2, rmax=160)
        faded(ctx, aA, d)
    aB = win(t, e[4], s[2])
    if aB > 0:
        def d():
            mud(ctx, 1050, col=(0.24, 0.2, 0.16))
            reeds(ctx, T, 1060, a=0.8)
            star_mole(ctx, lerp(380, 560, clamp((t - e[4]) / 2.5)), 1050, 1.5, T, dig=1, sensors=0.6)
        faded(ctx, aB, d)
        tag(ctx, 540, 640, "COME CON LA NARIZ", PINK, ap(t, e[5]) * aB)
    row = win(t, s[2], 99)
    if row > 0:
        xs = [150, 345, 540, 735, 930]
        draws = [lambda x, y: barn_owl(ctx, x, y + 40, 0.3, T),
                 lambda x, y: wax_moth(ctx, x, y, 0.45, T),
                 lambda x, y: platypus(ctx, x - 20, y, 0.3, T),
                 lambda x, y: elephant(ctx, x - 20, y + 70, 0.2, T)]
        icons = ["OÍDO", "OÍDO", "ELECTRICIDAD", "OLFATO", "?"]
        for k in range(5):
            a = ap(t, s[2] - 0.2 + 0.22 * k)
            last = k == 4
            if last and t > s[3]:
                q = ap(t, s[3], 0.6); sc = 1 + 0.9 * q
                card(ctx, lerp(930, 540, q), lerp(800, 860, q), 82 * sc, GOLD, a, None, lock=True, hi=q * (0.8 + 0.2 * math.sin(T * 5)))
            else:
                fa = a * (1 - 0.8 * ap(t, s[3]))
                card(ctx, xs[k], 800, 82, GOLD if last else CYAN, fa, (lambda d=draws[k] if k < 4 else None, x=xs[k]: d(x, 800)) if k < 4 else None, n=5 - k, lock=last)
                if not last:
                    font(ctx, 22, True); w = spaced_w(ctx, icons[k], 2)
                    ctx.set_source_rgba(1, 1, 1, 0.8 * fa); spaced(ctx, icons[k], xs[k] - w / 2, 960, 2)
        small_text(ctx, "SÚPER SENTIDOS", 1080, 52, CYAN, ap(t, e[8]) * (1 - ap(t, s[3])))
        if t > s[3]:
            qmarks(ctx, T, ap(t, e[11]), [(170, 760), (850, 700), (240, 1150), (820, 1160)])
            big_text(ctx, "#1", 1230, 120, GOLD, ap(t, e[12]))
    label(ctx, t, 0.4, "TOP 5 · SÚPER SENTIDOS", col=CYAN, t1=s[2])

# ------------------------------------------------------------------ #5 lechuza
def scene_lechuza(ctx, t, T, st, e):
    s = times(e, "lechuza")
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 0, N, col=SAND)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            night_sky(ctx, T)
            moon(ctx, 830, 560, 70)
            z = lerp(1.0, 1.12, clamp(t / 3))
            ctx.save(); zoom(ctx, 540, 1000, z)
            perch(ctx, 1190)
            barn_owl(ctx, 540, 960, 0.95 * pop(t, 0.6), T)
            ctx.restore()
        faded(ctx, aA, d)
        number_in(ctx, t, "#5", SAND)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            mud(ctx, 1160, col=(0.16, 0.14, 0.12))
            mx = lerp(900, 640, clamp((t - s[2]) / 3.5))
            mouse(ctx, mx, 1160, 0.9, T, run=1, flip=True)
            barn_owl(ctx, 260, 760, 0.62, T, tilt=0.25)
            darkness(ctx, 0.75 * ap(t, e[4]))
            waves(ctx, mx - 60, 1120, T, CYAN, a=ap(t, e[5]), ang=math.pi * 1.2, spread=0.5, rmax=380, speed=1.2)
            ear_icon(ctx, 820, 640, 0.9 * pop(t, e[5]), a=ap(t, e[5]), col=CYAN)
        faded(ctx, aB, d)
        tag(ctx, 540, 1290, "OSCURIDAD TOTAL", CYAN, win(t, e[4], s[3]))
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            ctx.set_source_rgba(0.12, 0.13, 0.17, 1); rrect(ctx, 140, 470, 800, 760, 30); ctx.fill()
            ctx.set_source_rgba(0.3, 0.32, 0.4, 1); ctx.set_line_width(6); rrect(ctx, 140, 470, 800, 760, 30); ctx.stroke()
            bulb(ctx, 540, 640, 0.9, 1, on=t < e[8])
            crossed(ctx, 540, 660, 120, ap(t, e[8]))
            person_icon(ctx, 300, 1200, 1.1, (90, 100, 130))
            darkness(ctx, 0.55 * ap(t, e[8]))
            mouse(ctx, 700, 1200, 0.7, T, run=0.5, a=0.8)
        faded(ctx, aC, d)
        tag(ctx, 540, 1290, "0 % DE LUZ", CORAL, win(t, e[8], s[4]))
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            k = clamp((t - s[4]) / 1.8)
            mud(ctx, 1160, col=(0.16, 0.14, 0.12))
            mouse(ctx, 640, 1160, 0.9, T, run=0 if k > 0.9 else 1, flip=True)
            barn_owl(ctx, lerp(200, 640, eout(k)), lerp(560, 1040, eout(k)), 0.7, T, fly=1 - 0.4 * k)
            darkness(ctx, 0.45)
            if k > 0.95: shock_rings(ctx, 640, 1120, t, s[4] + 1.8, SAND, n=2, rmax=240)
        faded(ctx, aD, d)
        tag(ctx, 540, 1290, "¡ATRAPADO!", SAND, win(t, s[4] + 1.6, s[5]))
    aE = win(t, s[5], s[7])
    if aE > 0:
        def d():
            z = lerp(1.6, 1.75, clamp((t - s[5]) / 5))
            barn_owl(ctx, 540, 1150, z, T, ears=ap(t, e[13]), blink=False)
            hi = ap(t, e[17])
            if hi > 0:
                ex1, ey1 = 540 - 112 * z, 1150 - 160 * z - 40 * z
                ex2, ey2 = 540 + 112 * z, 1150 - 160 * z + 20 * z
                ctx.set_source_rgba(*rgb(GOLD, hi)); ctx.set_line_width(5); ctx.set_dash([16, 12])
                ctx.move_to(60, ey1); ctx.line_to(1020, ey1); ctx.stroke()
                ctx.move_to(60, ey2); ctx.line_to(1020, ey2); ctx.stroke(); ctx.set_dash([])
                tag(ctx, 250, ey1 - 60, "OREJA ALTA", GOLD, hi)
                tag(ctx, 830, ey2 + 60, "OREJA BAJA", GOLD, hi)
        faded(ctx, aE, d)
    aF = win(t, s[7], s[8])
    if aF > 0:
        def d():
            src_y = 620 if t < e[22] else 1180
            tl = math.atan2(src_y - 900, 300) * 0.25
            barn_owl(ctx, 380, 1000, 0.8, T, tilt=tl, ears=1)
            ctx.set_source_rgba(*rgb(CYAN, 1)); glow(ctx, 800, src_y, 80, CYAN, 0.6); ctx.arc(800, src_y, 18, 0, 2 * math.pi); ctx.fill()
            waves(ctx, 800, src_y, T, CYAN, ang=math.pi + (0.5 if src_y < 900 else -0.5), spread=0.5, rmax=300, speed=1.3)
            up = src_y < 900
            tag(ctx, 800, src_y + (-90 if up else 90), "ARRIBA" if up else "ABAJO", CYAN, 1)
        faded(ctx, aF, d)
    aG = win(t, s[8], s[9])
    if aG > 0:
        def d():
            mud(ctx, 1160, col=(0.16, 0.14, 0.12))
            mouse(ctx, 540, 1160, 1.1, T, run=0.2)
            reticle(ctx, 560, 1110, lerp(260, 110, eout((t - s[8]) / 1.5)), T, 1)
            big_text(ctx, "1,5°", 760, 220, CORAL, ap(t, e[25]))
            small_text(ctx, "MARGEN DE ERROR", 860, 40, CORAL, ap(t, e[25]))
        faded(ctx, aG, d)
    aH = win(t, s[9], 99)
    if aH > 0:
        def d():
            barn_owl(ctx, 330, 1020, 0.7, T, tilt=0.3 * math.sin(T * 1.5))
            qmarks(ctx, T, 1, [(150, 640), (460, 600)])
            wax_moth(ctx, 800, 820 + 30 * math.sin(T * 2), 1.0 * pop(t, e[27]), T, a=ap(t, e[27]) * 0.9)
            waves(ctx, 800, 820, T, VIOLET, a=ap(t, e[27]), ang=-math.pi / 2, spread=2.6, rmax=280, speed=1.5)
        faded(ctx, aH, d)

# ------------------------------------------------------------------ #4 polilla
def scene_polilla(ctx, t, T, st, e):
    s = times(e, "polilla")
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 1, N, col=VIOLET)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            x = 540 + 180 * math.sin(T * 0.9); y = 900 + 90 * math.sin(T * 1.7)
            glow(ctx, x, y, 300, VIOLET, 0.3)
            wax_moth(ctx, x, y, 1.6 * pop(t, 0.8), T, ang=0.2 * math.sin(T * 0.9))
        faded(ctx, aA, d)
        number_in(ctx, t, "#4", VIOLET)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            trophy_icon(ctx, 540, 760, 1.4 * pop(t, s[2]), a=1)
            wax_moth(ctx, 540, 1080, 1.0, T, ears=ap(t, e[4]), fly=0.6)
        faded(ctx, aB, d)
        tag(ctx, 540, 1290, "RÉCORD: EL OÍDO MÁS AGUDO", GOLD, win(t, e[3], s[3]))
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            k = clamp((t - e[8]) / 1.0)
            freq_wave(ctx, 80, 1000, 1080, T, lerp(3, 40, k), 70, VIOLET, 1)
            big_text(ctx, "%d kHz" % int(lerp(20, 300, eout(k))), 820, 170, VIOLET, ap(t, e[8] - 0.2))
            small_text(ctx, "SONIDOS ULTRA AGUDOS", 920, 38, VIOLET, ap(t, e[8]))
        faded(ctx, aC, d)
    aD = win(t, s[4], s[6])
    if aD > 0:
        def d():
            person_icon(ctx, 220, 560, 0.45, WHITE)
            hbars(ctx, (t - s[4]) / 1.2, [("TÚ · 20 kHz", 20, WHITE), ("POLILLA · 300 kHz", 300, VIOLET)], 640, VIOLET)
            big_text(ctx, "×15", 1180, 200, VIOLET, ap(t, e[12]))
        faded(ctx, aD, d)
    aE = win(t, s[6], s[7])
    if aE > 0:
        def d():
            wax_moth(ctx, 540, 900, 1.4, T, fly=0.4)
            qmarks(ctx, T, 1, [(200, 760), (780, 700), (820, 1150)])
        faded(ctx, aE, d)
    aF = win(t, s[7], s[8])
    if aF > 0:
        def d():
            night_sky(ctx, T, a=0.6)
            k = clamp((t - s[7]) / 3.0)
            bx = lerp(250, 420, k); by = 720
            bat(ctx, bx, by, 0.75, T)
            waves(ctx, bx + 80, by + 40, T, CORAL, a=1, ang=0.4, spread=0.45, rmax=420, speed=1.4)
            mx = lerp(780, 880, k); my = lerp(1000, 1180, eout((t - e[20]) / 0.6) if t > e[20] else 0)
            wax_moth(ctx, mx, my, 0.8, T, ears=1, ang=0.6 * ap(t, e[20]))
        faded(ctx, aF, d)
        tag(ctx, 540, 1290, "ULTRASONIDO", CORAL, win(t, e[19], s[8]))
    teaser(ctx, t, T, s[8] + 0.3, "#3", col=CYAN)

# ------------------------------------------------------------------ #3 ornitorrinco
UW = (30, 80, 110)
def underwater_bg(ctx, T, a=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0.05, 0.16, 0.22, 0.0); g.add_color_stop_rgba(0.3, 0.1, 0.32, 0.4, 0.8 * a)
    g.add_color_stop_rgba(0.7, 0.03, 0.1, 0.14, 0.9 * a); g.add_color_stop_rgba(1, 0.02, 0.05, 0.07, 0.0)
    ctx.set_source(g); ctx.paint()
    r = random.Random(9)
    for i in range(12):
        bx = r.uniform(40, W - 40); sp = r.uniform(40, 90); by = 1300 - ((T * sp + r.uniform(0, 800)) % 800)
        ctx.set_source_rgba(1, 1, 1, 0.22 * a); ctx.set_line_width(2); ctx.new_path(); ctx.arc(bx, by, r.uniform(4, 9), 0, 2 * math.pi); ctx.stroke()

def scene_ornitorrinco(ctx, t, T, st, e):
    s = times(e, "ornitorrinco")
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 2, N, col=CYAN)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            underwater_bg(ctx, T)
            reeds(ctx, T, 1250, n=10)
            mud(ctx, 1240)
            platypus(ctx, lerp(300, 600, clamp(t / 3.0)), 1000, 1.3 * pop(t, 0.6), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#3", CYAN)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            underwater_bg(ctx, T)
            platypus(ctx, 330, 740, 2.2, T, swim=0.3, eyes_closed=ap(t, e[3]))
            for k, (lab, tt) in enumerate((("OJOS", e[3]), ("OREJAS", e[4]), ("NARIZ", e[5]))):
                x = 200 + k * 340
                aa = ap(t, tt)
                if aa > 0:
                    font(ctx, 38, True); w = tw(ctx, lab)
                    ctx.set_source_rgba(0.04, 0.05, 0.08, 0.7 * aa); ctx.arc(x, 1120, 110, 0, 2 * math.pi); ctx.fill()
                    ctx.set_source_rgba(1, 1, 1, aa); ctx.move_to(x - w / 2, 1133); ctx.show_text(lab)
                    crossed(ctx, x, 1120, 110, aa * ap(t, tt + 0.3))
        faded(ctx, aB, d)
        tag(ctx, 540, 1300, "CERRADOS BAJO EL AGUA", CYAN, ap(t, e[3]) * aB)
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            underwater_bg(ctx, T)
            mud(ctx, 1150)
            platypus(ctx, lerp(180, 860, clamp((t - s[3]) / 3.4)), 1040, 1.0, T, eyes_closed=1)
            darkness(ctx, 0.35)
        faded(ctx, aC, d)
        tag(ctx, 540, 640, "A CIEGAS", WHITE, win(t, e[7], s[4]))
        tag(ctx, 540, 1290, "¡Y CAZA!", CYAN, win(t, e[9], s[4]))
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            bolt(ctx, 540, 820, 1.4 * pop(t, e[11]) * (1 + 0.05 * math.sin(T * 12)), ap(t, e[11]))
            qmarks(ctx, T, 1 - ap(t, e[11]), [(470, 860)])
        faded(ctx, aD, d)
        tag(ctx, 540, 1180, "ELECTRORRECEPCIÓN", CYAN, ap(t, e[11]) * aD)
    aE = win(t, s[5], s[6])
    if aE > 0:
        def d():
            underwater_bg(ctx, T)
            ctx.save(); zoom(ctx, 540, 900, 1.0)
            platypus(ctx, 60, 1080, 2.6, T, swim=0.2, eyes_closed=1, elec=ap(t, e[13]))
            ctx.restore()
            big_text(ctx, "40.000", 700, 170, CYAN, ap(t, e[13]))
            small_text(ctx, "SENSORES ELÉCTRICOS", 790, 40, CYAN, ap(t, e[14]))
        faded(ctx, aE, d)
    aF = win(t, s[6], s[7])
    if aF > 0:
        def d():
            underwater_bg(ctx, T)
            shrimp(ctx, 540, 860, 2.6, T)
            ctx.set_source_rgba(*rgb(CYAN, 0.9)); ctx.set_line_width(5)
            for i in range(0, 900, 4):
                xx = 90 + i; q = ((i / 900) * 3 - T * 0.8) % 1.0
                yy = 1150 - 70 * math.exp(-((q - 0.5) / 0.03) ** 2)
                (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
            ctx.stroke()
            shock_rings(ctx, 540, 860, t, s[6] + 0.2, CYAN, period=1.0, rmax=300)
        faded(ctx, aF, d)
        tag(ctx, 540, 1290, "MÚSCULOS = ELECTRICIDAD", CYAN, win(t, e[17], s[7]))
    aG = win(t, s[7], s[8])
    if aG > 0:
        def d():
            underwater_bg(ctx, T)
            mud(ctx, 1080)
            sx = 720
            shrimp(ctx, sx, 1170, 0.9, T, a=0.5)
            shock_rings(ctx, sx, 1170, t, s[7], CYAN, period=0.9, rmax=220)
            k = clamp((t - s[7]) / 3.4)
            px = lerp(150, 470, eout(k)); py = 960 + 60 * ap(t, e[23])
            platypus(ctx, px, py, 1.0, T, eyes_closed=1, elec=0.8 + 0.2 * math.sin(T * 8), swim=0.6)
            ctx.set_source_rgba(0.2, 0.16, 0.1, 0.0)
        faded(ctx, aG, d)
        tag(ctx, 540, 640, "ESCONDIDO EN EL BARRO", SAND, win(t, e[22], s[8]))
    teaser(ctx, t, T, s[8] + 0.3, "#2", col=GREEN)

# ------------------------------------------------------------------ #2 elefante
def savanna_ground(ctx, y, a=1.0):
    g = cairo.LinearGradient(0, y, 0, y + 300); g.add_color_stop_rgba(0, 0.56, 0.44, 0.24, 0.9 * a); g.add_color_stop_rgba(0.5, 0.3, 0.22, 0.12, 0.9 * a); g.add_color_stop_rgba(1, 0.2, 0.15, 0.08, 0)
    ctx.set_source(g); ctx.rectangle(0, y, W, 300); ctx.fill()

def scene_elefante(ctx, t, T, st, e):
    s = times(e, "elefante")
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 3, N, col=GREEN)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            acacia(ctx, 870, 1150, 1.0, a=0.8)
            savanna_ground(ctx, 1150)
            elephant(ctx, lerp(260, 480, clamp(t / 2.8)), 1170, 0.95 * pop(t, 0.5), T, walk=1)
        faded(ctx, aA, d)
        number_in(ctx, t, "#2", GREEN)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            dna_icon(ctx, 220, 900, 520, T)
            big_text(ctx, "2.000", 860, 170, GREEN, ap(t, e[4]), x=640)
            small_text(ctx, "GENES DEL OLFATO", 950, 38, GREEN, ap(t, e[5]), x=640)
            if t > e[6]:
                trophy_icon(ctx, 640, 1140, 0.8 * pop(t, e[6]), a=ap(t, e[6]))
        faded(ctx, aB, d)
        tag(ctx, 540, 1290, "ELEFANTE AFRICANO", GREEN, aB * ap(t, s[2]))
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            hbars(ctx, (t - s[3]) / 1.6, [("TÚ", 1, WHITE), ("PERRO", 2.2, SAND), ("ELEFANTE", 5, GREEN)], 600, GREEN)
            dog_head(ctx, 900, 720, 0.5, a=ap(t, e[9]))
            big_text(ctx, "×5", 1170, 180, GREEN, ap(t, e[10]))
        faded(ctx, aC, d)
    aD = win(t, s[4], s[7])
    if aD > 0:
        def d():
            savanna_ground(ctx, 1200, a=0.6)
            elephant(ctx, 210, 1210, 0.6, T, trunk=ap(t, e[14], 0.8) * 0.4 + 0.3, sniff=ap(t, e[14]), pal=dict(ELE, body=(160, 150, 150)))
            xr = ap(t, s[5] + 0.6)
            bucket(ctx, 620, 1210, 0.9, col=(110, 160, 210), seeds=30, xray=xr, seed=2)
            bucket(ctx, 900, 1210, 0.9, col=(110, 160, 210), seeds=180, xray=xr, seed=3)
            if t < s[5]: qmarks(ctx, T, ap(t, e[17]), [(590, 900), (870, 900)])
            check(ctx, 900, 760, 1.6, ap(t, e[21]))
            if t > s[6]:
                big_text(ctx, "150", 900, 110, WHITE, ap(t, e[24]), x=620)
                big_text(ctx, "180", 900, 110, GREEN, ap(t, e[23]), x=900)
        faded(ctx, aD, d)
        tag(ctx, 540, 640, "ELEFANTES ASIÁTICOS", SAND, win(t, e[13], s[5]))
        tag(ctx, 540, 640, "¡ELIGEN LA QUE TIENE MÁS!", GREEN, win(t, e[21], s[6]))
        tag(ctx, 540, 640, "CASI LA MISMA CANTIDAD", GREEN, win(t, s[6] + 0.4, s[7]))
    aE = win(t, s[7], s[8])
    if aE > 0:
        def d():
            elephant(ctx, 200, 1300, 1.15, T, trunk=0.9, sniff=1)
        faded(ctx, aE, d)
        tag(ctx, 540, 600, "SOLO CON EL OLFATO", GREEN, aE)
    teaser(ctx, t, T, s[8] + 0.3, "#1", col=GOLD)

# ------------------------------------------------------------------ #1 topo
def scene_topo(ctx, t, T, st, e):
    s = times(e, "topo")
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            crown(ctx, 540, 600, 0.9 * pop(t, 1.6), ap(t, 1.6))
            mud(ctx, 1080, col=(0.24, 0.2, 0.16))
            star_mole(ctx, 520, 1080, 1.6 * pop(t, 0.6), T, dig=1, sensors=0.5)
        faded(ctx, aA, d)
        number_in(ctx, t, "#1", GOLD)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            reeds(ctx, T, 1100, a=0.9, seed=4)
            mud(ctx, 1100, col=(0.2, 0.22, 0.16))
            star_mole(ctx, 380, 1100, 1.0, T, dig=0.5)
            hamster(ctx, 820, 1100, 1.4 * pop(t, e[3]), a=ap(t, e[3]))
            font(ctx, 80, True); ctx.set_source_rgba(1, 1, 1, ap(t, e[3])); ctx.move_to(590, 1020); ctx.show_text("≈")
        faded(ctx, aB, d)
        tag(ctx, 540, 640, "TAMAÑO DE UN HÁMSTER", SAND, win(t, e[3], e[5]))
        tag(ctx, 540, 640, "PANTANOS · NORTEAMÉRICA", GREEN, win(t, e[5], s[3]))
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            z = lerp(0.9, 1.05, clamp((t - s[3]) / 3.8))
            star_nose(ctx, 540, 840, 300 * z * pop(t, s[3]), T)
            big_text(ctx, "22", 1260, 140, PINK, ap(t, e[8]))
        faded(ctx, aC, d)
        tag(ctx, 540, 1300, "TENTÁCULOS", PINK, ap(t, e[9]) * aC)
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            star_nose(ctx, 540, 820, 280, T, sensors=ap(t, e[13]))
            ctx.set_source_rgba(1, 1, 1, ap(t, e[12])); ctx.set_line_width(5)
            ctx.move_to(260, 1130); ctx.line_to(820, 1130); ctx.stroke()
            for xx in (260, 820): ctx.move_to(xx, 1110); ctx.line_to(xx, 1150); ctx.stroke()
            font(ctx, 46, True); ctx.move_to(540 - tw(ctx, "1 cm") / 2, 1200); ctx.show_text("1 cm")
            big_text(ctx, "25.000", 1340, 130, GOLD, ap(t, e[13]))
        faded(ctx, aD, d)
    aE = win(t, s[5], s[6])
    if aE > 0:
        def d():
            mud(ctx, 1100, col=(0.24, 0.2, 0.16))
            worm(ctx, 820, 1120, 0.9, T, a=1 - ap(t, s[6] - 0.1))
            star_mole(ctx, lerp(320, 520, clamp((t - s[5]) / 1.5)), 1100, 1.4, T, dig=0.6, sensors=0.8, eat=ap(t, e[17]))
        faded(ctx, aE, d)
        tag(ctx, 540, 640, "TACTO", PINK, aE)
    aF = win(t, s[6], s[7])
    if aF > 0:
        def d():
            k = clamp((t - e[20]) / 0.6)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(1, 1, 1, 0.12); ctx.set_line_width(24); ctx.new_path(); ctx.arc(540, 820, 230, 0, 2 * math.pi); ctx.stroke()
            ctx.set_source_rgba(*rgb(GOLD, 1)); ctx.new_path(); ctx.arc(540, 820, 230, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(0.001, k)); ctx.stroke()
            font(ctx, 130, True); txt = "0,12 s"
            ctx.set_source_rgba(1, 1, 1, ap(t, e[20] - 0.2)); ctx.move_to(540 - tw(ctx, txt) / 2, 865); ctx.show_text(txt)
            star_mole(ctx, 480, 1230, 0.9, T, eat=0.5 + 0.5 * math.sin(T * 14), sensors=0.8)
            if t < e[20]: worm(ctx, 760, 1240, 0.6, T)
        faded(ctx, aF, d)
        tag(ctx, 540, 1330, "¡ÑAM!", GOLD, win(t, e[20] + 0.6, s[7]))
    aG = win(t, s[7], 99)
    if aG > 0:
        def d():
            crown(ctx, 540, 600, 0.8, 1)
            trophy_icon(ctx, 540, 1180, 0.9 * pop(t, s[7]), a=1)
            star_mole(ctx, 540, 1000, 1.3, T, sensors=1)
        faded(ctx, aG, d)
        tag(ctx, 540, 1320, "EL MAMÍFERO QUE COME MÁS RÁPIDO", GOLD, aG)

def build(EV):
    return [
        ("hook", BG((40, 30, 60), (8, 8, 18), PINK, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("lechuza", BG((24, 30, 60), (6, 8, 18), SAND, 2), lambda ctx, t, T, st: scene_lechuza(ctx, t, T, st, EV["lechuza"])),
        ("polilla", BG((40, 26, 70), (10, 6, 20), VIOLET, 3), lambda ctx, t, T, st: scene_polilla(ctx, t, T, st, EV["polilla"])),
        ("ornitorrinco", BG((14, 50, 70), (2, 10, 18), CYAN, 4), lambda ctx, t, T, st: scene_ornitorrinco(ctx, t, T, st, EV["ornitorrinco"])),
        ("elefante", BG((50, 50, 30), (14, 12, 8), GREEN, 5), lambda ctx, t, T, st: scene_elefante(ctx, t, T, st, EV["elefante"])),
        ("topo", BG((60, 30, 44), (14, 8, 12), GOLD, 6), lambda ctx, t, T, st: scene_topo(ctx, t, T, st, EV["topo"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][SENT["outro"][1]])),
    ]
