"""Episode 13: Top 5 los animales que más aguantan sin respirar (perezoso, cachalote, elefante marino, zifio de Cuvier, tortuga pintada)."""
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
GREEN = (120, 220, 130)
SAND = (236, 196, 120)
BLUE = (110, 180, 255)
CORAL = (255, 130, 100)
TEAL = (90, 210, 200)
WHITE = (255, 255, 255)
N = 5
GY = 1180
def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def small_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True); w = spaced_w(ctx, txt, 4)
    ctx.set_source_rgba(*rgb(col, a)); spaced(ctx, txt, x - w / 2, y, 4)

def arrow_h(ctx, x0, x1, y, col, a, txt=None, size=44):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
    for x, d in ((x0, 1), (x1, -1)):
        ctx.move_to(x + 22 * d, y - 16); ctx.line_to(x, y); ctx.line_to(x + 22 * d, y + 16); ctx.stroke()
    if txt:
        font(ctx, size, True); w = tw(ctx, txt)
        ctx.set_source_rgba(0.04, 0.05, 0.08, 0.75 * a); rrect(ctx, (x0 + x1) / 2 - w / 2 - 20, y - size - 4, w + 40, size + 26, 14); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, a); ctx.move_to((x0 + x1) / 2 - w / 2, y - 4); ctx.show_text(txt)

def arrow_v(ctx, x, y0, y1, col, a, txt=None, right=True):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.stroke()
    for y, d in ((y0, 1), (y1, -1)):
        ctx.move_to(x - 16, y + 22 * d); ctx.line_to(x, y); ctx.line_to(x + 16, y + 22 * d); ctx.stroke()
    if txt:
        font(ctx, 46, True); w = tw(ctx, txt)
        ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x + 28 if right else x - 28 - w, (y0 + y1) / 2 + 15); ctx.show_text(txt)

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

def teaser(ctx, t, T, t0, txt, col=GOLD, y=760):
    a = ap(t, t0)
    if a <= 0: return
    s = pop(t, t0) * (1 + 0.04 * math.sin(T * 3.5))
    ctx.save(); ctx.translate(W / 2, y); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a * (0.8 + 0.2 * math.sin(T * 4)))
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 30); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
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
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=720))

def cross_word(ctx, t, t0, txt, y, col=CORAL, a=1.0):
    """Word that appears and then gets struck through."""
    aa = ap(t, t0) * a
    if aa <= 0: return
    font(ctx, 120, True); w = tw(ctx, txt)
    ctx.set_source_rgba(1, 1, 1, 0.85 * aa); ctx.move_to(W / 2 - w / 2, y); ctx.show_text(txt)
    k = eout((t - t0 - 0.5) / 0.3)
    if k > 0:
        ctx.set_source_rgba(*rgb(col, aa)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(W / 2 - w / 2 - 20, y - 40); ctx.line_to(W / 2 - w / 2 - 20 + (w + 40) * k, y - 40); ctx.stroke()

def db_meter(ctx, x, y, h, val, vmax, col, a, label_txt="dB"):
    """Vertical loudness meter: segmented bar that fills to val/vmax, with the value on top."""
    if a <= 0: return
    n = 16; seg = h / n
    k = clamp(val / vmax)
    for i in range(n):
        on = (i + 1) / n <= k + 1e-6
        c = mix((120, 220, 130), (255, 90, 70), i / (n - 1))
        ctx.set_source_rgba(*rgb(c if on else (255, 255, 255), (0.95 if on else 0.1) * a))
        rrect(ctx, x - 50, y - (i + 1) * seg + 4, 100, seg - 8, 6); ctx.fill()
    if k > 0: glow(ctx, x, y - h * k, 120, col, 0.4 * a)
    font(ctx, 64, True); s = str(int(round(val)))
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, s) / 2, y - h - 30); ctx.show_text(s)
    small_text(ctx, label_txt, y + 50, 32, col, a, x=x)

def underwater(ctx, T, a=1.0, col=(30, 90, 150), surface=None):
    """Light rays + bubbles for underwater scenes."""
    if a <= 0: return
    r = random.Random(5)
    for i in range(5):
        x = r.uniform(100, W - 100); w = r.uniform(50, 120)
        g = cairo.LinearGradient(0, 280, 0, 1300); sa = 0.09 * a * (0.7 + 0.3 * math.sin(T * 0.7 + i))
        g.add_color_stop_rgba(0, 0.8, 0.95, 1, sa); g.add_color_stop_rgba(1, 0.8, 0.95, 1, 0)
        ctx.set_source(g); ctx.move_to(x, 280); ctx.line_to(x + w, 280); ctx.line_to(x + w - 200, 1300); ctx.line_to(x - 200, 1300); ctx.close_path(); ctx.fill()
    for i in range(14):
        bx = r.uniform(40, W - 40); sp = r.uniform(40, 90); by = 1300 - ((T * sp + r.uniform(0, 900)) % 900)
        ctx.set_source_rgba(1, 1, 1, 0.25 * a); ctx.set_line_width(2); ctx.new_path(); ctx.arc(bx + 6 * math.sin(T * 2 + i), by, r.uniform(4, 10), 0, 2 * math.pi); ctx.stroke()

def shock_rings(ctx, x, y, t, t0, col, a=1.0, n=3, rmax=420):
    if a <= 0 or t < t0: return
    for i in range(n):
        k = (t - t0 - i * 0.18) / 0.9
        if 0 < k < 1:
            ctx.set_source_rgba(*rgb(col, a * (1 - k))); ctx.set_line_width(10 * (1 - k) + 2)
            ctx.new_path(); ctx.arc(x, y, 30 + rmax * eout(k), 0, 2 * math.pi); ctx.stroke()

def lowwave(ctx, x0, x1, y, T, amp, wl, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6)
    for i in range(0, int(x1 - x0) + 1, 6):
        xx = x0 + i; yy = y + amp * math.sin(i / wl * 2 * math.pi - T * 3)
        (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
LAKE = (60, 150, 120)
ICE = (170, 220, 255)

def times(e, name):
    return [e[i] for i in SENT[name]] + [99.0]

def breath_ring(ctx, x, y, R, k, txt, col, a, sub="SIN RESPIRAR", size=96):
    """Clock ring that fills with k (0..1), big value in the middle: how long they hold their breath."""
    if a <= 0: return
    glow(ctx, x, y, R * 1.7, col, 0.25 * a)
    ctx.set_source_rgba(0.04, 0.05, 0.08, 0.75 * a); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(1, 1, 1, 0.12 * a); ctx.set_line_width(22); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.stroke()
    if k > 0:
        ctx.set_source_rgba(*rgb(col, a)); ctx.new_path(); ctx.arc(x, y, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(k)); ctx.stroke()
    for i in range(12):
        aa = i / 12 * 2 * math.pi
        ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.new_path(); ctx.arc(x + (R - 34) * math.cos(aa), y + (R - 34) * math.sin(aa), 4, 0, 2 * math.pi); ctx.fill()
    font(ctx, size, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y + size * 0.3); ctx.show_text(txt)
    if sub:
        font(ctx, 24, True); w = spaced_w(ctx, sub, 3)
        ctx.set_source_rgba(*rgb(col, a)); spaced(ctx, sub, x - w / 2, y + size * 0.3 + 52, 3)

def depth_meter(ctx, x, y0, h, dep, dmax, col, a):
    if a <= 0: return
    ctx.set_source_rgba(1, 1, 1, 0.2 * a); rrect(ctx, x, y0, 22, h, 11); ctx.fill()
    k = clamp(dep / dmax)
    ctx.set_source_rgba(*rgb(col, 0.95 * a)); rrect(ctx, x, y0, 22, h * k + 1, 11); ctx.fill()
    glow(ctx, x + 11, y0 + h * k, 60, col, 0.5 * a)
    font(ctx, 46, True); s = "%s m" % format(int(dep), ",").replace(",", ".")
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x + 40, y0 + h * k + 16); ctx.show_text(s)

def darkness(ctx, k):
    if k > 0: ctx.set_source_rgba(0, 0, 0.02, 0.65 * clamp(k)); ctx.paint()

def o2_bubbles(ctx, x, y, T, a, n=6, rise=260, seed=3):
    if a <= 0: return
    r = random.Random(seed)
    for i in range(n):
        k = (T * 0.6 + r.random()) % 1.0
        bx = x + r.uniform(-30, 30) + 10 * math.sin(T * 3 + i); by = y - rise * k
        ctx.set_source_rgba(0.85, 0.95, 1, 0.8 * a * (1 - k)); ctx.set_line_width(3); ctx.new_path(); ctx.arc(bx, by, r.uniform(8, 16), 0, 2 * math.pi); ctx.stroke()

def crossed(ctx, x, y, r, a, col=CORAL):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(x - r * 0.7, y + r * 0.7); ctx.line_to(x + r * 0.7, y - r * 0.7); ctx.stroke()

def mud(ctx, y, a=1.0):
    g = cairo.LinearGradient(0, y, 0, y + 120); g.add_color_stop_rgba(0, 0.32, 0.26, 0.18, 0.95 * a); g.add_color_stop_rgba(1, 0.18, 0.14, 0.1, 0.95 * a)
    ctx.set_source(g); ctx.move_to(0, y)
    for i in range(0, W + 41, 40): ctx.line_to(i, y + 10 * math.sin(i * 0.02))
    ctx.line_to(W, y + 140); ctx.line_to(0, y + 140); ctx.close_path(); ctx.fill()

def reeds(ctx, T, y, a=1.0):
    r = random.Random(14)
    for i in range(14):
        x = r.uniform(0, W); h = r.uniform(120, 260)
        ctx.set_source_rgba(0.2, 0.45, 0.28, 0.6 * a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, y); ctx.curve_to(x + 6, y - h * 0.5, x + 12 * math.sin(T + i), y - h * 0.8, x + 16 * math.sin(T * 0.8 + i), y - h); ctx.stroke()

def beach(ctx, y, a=1.0):
    ctx.set_source_rgba(0.85, 0.75, 0.55, 0.85 * a); ctx.rectangle(0, y, W, 120); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.set_line_width(3); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    s = times(e, "hook")
    st["bg"].draw(ctx, T, glow_y=900)
    aA = win(t, 0, s[1])
    if aA > 0:
        def d():
            z = lerp(1.0, 1.12, clamp(t / 5))
            ctx.save(); ctx.translate(540, 950); ctx.scale(z, z); ctx.translate(-540, -950)
            ice_sheet(ctx, 600, T)
            mud(ctx, 1200)
            painted_turtle(ctx, 540, 1000, 1.05, T, paddle=0.15, sleep=1.0)
            ctx.restore()
            big_text(ctx, "MESES", 800, 150, ICE, ap(t, e[1]) * (0.85 + 0.15 * math.sin(T * 4)))
            for k in range(6): snowflake(ctx, 120 + k * 170, 480 + 40 * math.sin(T + k), 18, a=0.7, rot=T * 0.5 + k)
        faded(ctx, aA, d)
        tag(ctx, 540, 1260, "SIN SALIR A RESPIRAR", ICE, ap(t, e[3]) * aA)
    row = win(t, s[1], 99)
    if row > 0:
        xs = [150, 345, 540, 735, 930]
        draws = [lambda x, y: sloth(ctx, x - 20, y - 50, 0.3, T),
                 lambda x, y: sperm_whale(ctx, x + 10, y, 0.15, T),
                 lambda x, y: elephant_seal(ctx, x - 10, y + 45, 0.2, T),
                 lambda x, y: beaked_whale(ctx, x, y, 0.15, T)]
        sp = win(t, s[2], s[3])
        for k in range(5):
            a = ap(t, s[1] - 0.2 + 0.25 * k) * (1 - ap(t, s[3]) * (k < 4) * 0.7)
            last = k == 4
            if last and t > s[3]:
                q = ap(t, s[3], 0.6); sc = 1 + 0.6 * q
                card(ctx, lerp(930, 540, q), lerp(800, 860, q), 82 * sc, GOLD, a, None, lock=True, hi=q * (0.8 + 0.2 * math.sin(T * 5)))
            else:
                card(ctx, xs[k], 800, 82, GOLD if last else BLUE, a * (1 - 0.75 * sp), (lambda d=draws[k] if k < 4 else None, x=xs[k]: d(x, 800)) if k < 4 else None,
                     n=5 - k, lock=last)
        small_text(ctx, "AGUANTAN SIN RESPIRAR", 1020, 46, BLUE, ap(t, e[7]) * (1 - ap(t, s[2])))
        if sp > 0:
            small_fish(ctx, 540, 1060, 2.4 * pop(t, s[2]), T, a=sp)
            crossed(ctx, 540, 1060, 170, sp * ap(t, e[11]))
            small_text(ctx, "NINGUNO ES UN PEZ", 1290, 44, CORAL, sp * ap(t, e[11]))
        big_text(ctx, "#1", 1170, 120, GOLD, ap(t, e[14]))
    label(ctx, t, 0.4, "TOP 5 · AGUANTAN SIN RESPIRAR", col=BLUE, t1=s[2])

# ------------------------------------------------------------------ #5 perezoso
def scene_perezoso(ctx, t, T, st, e):
    s = times(e, "perezoso")
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 0, N, col=GREEN)
    aA = win(t, 0, s[3])
    if aA > 0:
        def d():
            jungle(ctx, T, a=0.8)
            z = lerp(1.0, 1.15, clamp(t / 6))
            ctx.save(); ctx.translate(540, 800); ctx.scale(z, z); ctx.translate(-540, -800)
            branch(ctx, 0, 640, 1080, 620)
            sloth(ctx, 480, 632, 1.25 * pop(t, s[1] - 0.3), T * (0.25 if t > s[2] else 1.0))
            ctx.restore()
        faded(ctx, aA, d)
        number_in(ctx, t, "#5", GREEN)
        tag(ctx, 540, 1180, "VIVE EN CÁMARA LENTA", GREEN, win(t, s[2], s[3]))
        small_text(ctx, "× 0,25", 1100, 60, WHITE, win(t, e[3], s[3]))
    aB = win(t, s[3], s[4])
    if aB > 0:
        def d():
            water(ctx, 820, T, col=(40, 130, 120))
            x = lerp(-150, 1250, clamp((t - s[3]) / 6.0))
            if t < e[6]: sloth(ctx, x, 860, 1.0, T * 1.6, swim=1)
            else:
                sloth(ctx, 820, 960, 0.6, T * 1.6, swim=1)
                bars(ctx, (t - e[6]) / 1.0, [("EN TIERRA", 1, SAND), ("EN EL AGUA", 3, TEAL)], TEAL, unit_max=3.2, y0=560)
                big_text(ctx, "×3", 1200, 110, TEAL, ap(t, e[7]), x=380)
        faded(ctx, aB, d)
        tag(ctx, 540, 600, "BUEN NADADOR", TEAL, win(t, e[5], e[6]))
    aC = win(t, s[4], s[5])
    if aC > 0:
        def d():
            water(ctx, 520, T, col=(40, 130, 120))
            sloth(ctx, 540 + 40 * math.sin(T * 0.6), 1150, 0.75, T * 1.2, swim=1)
            o2_bubbles(ctx, 700, 1100, T, 0.6, n=4)
            breath_ring(ctx, 540, 800, 170, clamp((t - e[11]) / 1.6), "40", GREEN, ap(t, s[4] + 0.1), sub="MINUTOS")
        faded(ctx, aC, d)
    aD = win(t, s[5], s[6])
    if aD > 0:
        def d():
            person_icon(ctx, 230, 1240, 0.8, WHITE)
            branch(ctx, 600, 1122, 920, 1122)
            sloth(ctx, 760, 1124, 0.38, T)
            bars(ctx, (t - s[5] - 0.3) / 1.0, [("TÚ: 30 s – 2 min", 2, WHITE), ("PEREZOSO: 40 min", 40, GREEN)], GREEN, unit_max=41, y0=640)
        faded(ctx, aD, d)
    aE = win(t, s[6], s[7])
    if aE > 0:
        def d():
            k = clamp((t - s[6]) / 3.0)
            period = lerp(0.5, 1.8, k)
            ph = ((t - s[6]) % period) / period
            b = max(0, math.sin(ph * math.pi * 2)) ** 6
            heart(ctx, 540, 930, 4.0 * (1 + 0.12 * b) * pop(t, s[6]), (220, 70, 90))
            ctx.set_source_rgba(*rgb(GREEN, 0.9)); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(0, 900, 6):
                xx = 90 + i; q = ((i / 900) * 3 + (t - s[6]) * 0.6) % 1.0
                yy = 1180 - (80 * math.exp(-((q - 0.5) / 0.03) ** 2) if k < 0.99 else 0) * (1 - 0.6 * k)
                (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
            ctx.stroke()
            if t > e[20]: drop(ctx, 860, 640, 0.7 * pop(t, e[20]), (110, 190, 255), a=ap(t, e[20]))
        faded(ctx, aE, d)
        tag(ctx, 540, 600, "BAJA EL RITMO", GREEN, win(t, e[18], s[7]))
        tag(ctx, 540, 1270, "AHORRA OXÍGENO", BLUE, win(t, e[20], s[7]))
    if t > s[7]:
        teaser(ctx, t, T, s[7] + 0.1, "#4", col=BLUE, y=800)
        if t > e[25]: small_text(ctx, "MÁS DEL DOBLE", 1150, 50, BLUE, ap(t, e[25]))
    label(ctx, t, e[1], "#5 · PEREZOSO", col=GREEN, t1=s[7])

# ------------------------------------------------------------------ #4 cachalote
def scene_cachalote(ctx, t, T, st, e):
    s = times(e, "cachalote")
    st["bg"].draw(ctx, T, glow_y=900)
    underwater(ctx, T)
    chapter_bar(ctx, t, 1, N, col=BLUE)
    aA = win(t, 0, s[2])
    if aA > 0:
        x = lerp(1500, 540, eout(t / 2.5))
        sperm_whale(ctx, x, 980, 0.92, T, a=aA)
        number_in(ctx, t, "#4", BLUE)
        tag(ctx, 540, 1250, "CABEZA GIGANTE", BLUE, win(t, e[3], s[2]))
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            sperm_whale(ctx, 540, 930, 0.92, T)
            arrow_h(ctx, 70, 1030, 1150, BLUE, ap(t, e[5]), txt="≈ 16 m")
            person_icon(ctx, 980, 1290, 0.6, WHITE, a=ap(t, e[5]))
        faded(ctx, aB, d)
        tag(ctx, 540, 640, "MACHOS", BLUE, aB)
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            sperm_whale(ctx, 540, 960, 0.92, T)
            k = ap(t, e[8])
            ctx.set_source_rgba(*rgb(GOLD, 0.9 * k)); ctx.set_line_width(6); rrect(ctx, 650, 820, 390, 270, 30); ctx.stroke()
            glow(ctx, 845, 950, 260, GOLD, 0.25 * k)
            big_text(ctx, "1/3", 760, 110, GOLD, k, x=845)
        faded(ctx, aC, d)
        tag(ctx, 540, 1250, "LA CABEZA", GOLD, aC)
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            darkness(ctx, (t - s[4]) / 3.0)
            k = eout((t - s[4]) / 5.0)
            y = lerp(700, 1080, k)
            ctx.save(); ctx.translate(600, y); ctx.rotate(0.55); ctx.translate(-600, -y)
            sperm_whale(ctx, 600, y, 0.55, T)
            ctx.restore()
            depth_meter(ctx, 80, 560, 640, 2200 * eout((t - e[12]) / 1.5), 2200, BLUE, ap(t, e[11]))
        faded(ctx, aD, d)
        tag(ctx, 600, 1260, "NI UN RAYO DE LUZ", WHITE, win(t, e[13], s[5]) * aD)
    aE = win(t, s[5], s[6])
    if aE > 0:
        def d():
            darkness(ctx, 1)
            hx, hy = sperm_whale(ctx, 380, 980, 0.55, T)
            sound_waves(ctx, hx, hy, T * 2, GOLD, a=0.8, n=4, spread=0.4, rmax=320)
            squid(ctx, 860, 950, 0.7, T, a=0.5 + 0.5 * math.sin(T * 5) ** 2, flip=True)
            glow(ctx, 860, 950, 160, (255, 140, 120), 0.25)
        faded(ctx, aE, d)
        tag(ctx, 540, 640, "CALAMARES", CORAL, ap(t, e[17]) * aE)
        tag(ctx, 540, 1260, "A OSCURAS", WHITE, ap(t, e[18]) * aE)
    aF = win(t, s[6], s[7])
    if aF > 0:
        def d():
            sperm_whale(ctx, 540, 1170, 0.45, T)
            o2_bubbles(ctx, 800, 1130, T, 0.6, n=5)
            breath_ring(ctx, 540, 800, 190, clamp((t - e[20]) / 1.6), "90", BLUE, ap(t, s[6]), sub="MINUTOS")
        faded(ctx, aF, d)
    aG = win(t, s[7], s[8])
    if aG > 0:
        def d():
            film_icon(ctx, 540, 860, 1.4 * pop(t, s[7]), T)
            sperm_whale(ctx, 540, 1180, 0.4, T)
        faded(ctx, aG, d)
        tag(ctx, 540, 600, "UNA PELÍCULA ENTERA", GOLD, ap(t, e[23]) * aG)
    if t > s[8]:
        teaser(ctx, t, T, s[8] + 0.1, "#3", col=SAND, y=800)
        if t > e[26]: small_text(ctx, "¿UNA FOCA?", 1150, 50, SAND, ap(t, e[26]))
        if t > e[28]: small_text(ctx, "QUE PARECE UN ELEFANTE", 1230, 40, WHITE, ap(t, e[28]))
    label(ctx, t, e[1], "#4 · CACHALOTE", col=BLUE, t1=s[8])

# ------------------------------------------------------------------ #3 elefante marino
def scene_elefante(ctx, t, T, st, e):
    s = times(e, "elefante")
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 2, N, col=SAND)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            water(ctx, 700, T, a=0.6, col=(50, 110, 160)); beach(ctx, 1110)
            x = lerp(380, 560, clamp(t / 4))
            elephant_seal(ctx, x, 1130, 1.1 * pop(t, e[1] - 0.4), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#3", SAND)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            beach(ctx, 1110)
            elephant_seal(ctx, 470, 1130, 1.05, T)
            seal(ctx, 930, 1130, 0.5 * pop(t, e[2] + 0.3), T, a=ap(t, e[2] + 0.3))
            crown(ctx, 520, 640 + 8 * math.sin(T * 3), 0.5 * pop(t, e[2]), ap(t, e[2]))
        faded(ctx, aB, d)
        tag(ctx, 540, 1250, "LA FOCA MÁS GRANDE", GOLD, aB)
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            z = lerp(1.0, 1.25, ease((t - s[3]) / 2.0))
            ctx.save(); ctx.rectangle(0, 400, W, 900); ctx.clip()
            ctx.translate(560, 900); ctx.scale(z, z); ctx.translate(-560, -900)
            beach(ctx, 1110)
            elephant_seal(ctx, 380, 1130, 1.2, T, raise_=ap(t, e[7], 0.8))
            ctx.restore()
        faded(ctx, aC, d)
        tag(ctx, 540, 600, "NARIZ = TROMPA", GOLD, ap(t, e[8]) * aC)
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            water(ctx, 520, T, col=(40, 100, 160))
            elephant_seal(ctx, 540 + 60 * math.sin(T * 0.5), 1180, 0.5, T, swim=1)
            breath_ring(ctx, 540, 820, 180, clamp((t - e[11]) / 1.6), "≈ 2 h", SAND, ap(t, s[4]), sub="SIN RESPIRAR", size=84)
        faded(ctx, aD, d)
    aE = win(t, s[5], s[6])
    if aE > 0:
        def d():
            darkness(ctx, (t - s[5]) / 2.5)
            k = eout((t - s[5]) / 3.0)
            y = lerp(650, 1100, k)
            ctx.save(); ctx.translate(620, y); ctx.rotate(1.0); ctx.translate(-620, -y)
            elephant_seal(ctx, 620, y, 0.45, T, swim=1)
            ctx.restore()
            depth_meter(ctx, 80, 560, 640, 2388 * eout((t - e[14]) / 1.4), 2388, SAND, ap(t, s[5]))
        faded(ctx, aE, d)
    aF = win(t, s[6], s[7])
    if aF > 0:
        def d():
            # 6 Empire State buildings (≈381 m each) stacked vs a 2.388 m dive line. 660 px = 2.388 m.
            px = 660 / 2388; bh = 381 * px
            for i in range(6):
                k = ap(t, s[6] + 0.25 * i)
                if k <= 0: continue
                yb = 1230 - i * bh
                building_icon(ctx, 380, yb, 70, bh - 8, a=k, floors=8)
                ctx.set_source_rgba(0.6, 0.65, 0.8, k); ctx.rectangle(377, yb - bh, 6, 10); ctx.fill()
            arrow_v(ctx, 680, 1230 - 2388 * px, 1230, SAND, ap(t, s[6] + 0.3), txt="2.388 m")
            big_text(ctx, "×6", 1210, 80, GOLD, ap(t, e[16]), x=200)
        faded(ctx, aF, d)
        tag(ctx, 380, 510, "EMPIRE STATE", WHITE, aF * ap(t, e[17]))
    aG = win(t, s[7], s[9])
    if aG > 0:
        def d():
            wy = 640
            water(ctx, wy, T, col=(40, 100, 160))
            cyc = ((t - s[7]) % 3.0) / 3.0
            up = math.exp(-((cyc - 0.5) / 0.14) ** 2)
            y = lerp(1180, wy + 40, up)
            elephant_seal(ctx, 540, y, 0.55, T, swim=1 - up)
            if up > 0.8: o2_bubbles(ctx, 700, wy - 10, T * 2, 0.8, n=4, rise=120)
            arrow_v(ctx, 160, wy + 30, 1220, WHITE, 0.6)
        faded(ctx, aG, d)
        tag(ctx, 540, 580, "SOLO UNOS MINUTOS ARRIBA", SAND, win(t, e[23], s[8]) * aG)
        tag(ctx, 540, 580, "RESPIRA… Y VUELVE A BAJAR", BLUE, win(t, s[8], s[9]) * aG)
    if t > s[9]:
        teaser(ctx, t, T, s[9] + 0.1, "#2", col=TEAL, y=800)
        if t > e[30]: small_text(ctx, "TODOS LOS RÉCORDS", 1150, 50, TEAL, ap(t, e[30]))
    label(ctx, t, e[1], "#3 · ELEFANTE MARINO", col=SAND, t1=s[9])

# ------------------------------------------------------------------ #2 zifio de Cuvier
def scene_zifio(ctx, t, T, st, e):
    s = times(e, "zifio")
    st["bg"].draw(ctx, T, glow_y=900)
    underwater(ctx, T, a=0.7)
    chapter_bar(ctx, t, 3, N, col=TEAL)
    aA = win(t, 0, s[2])
    if aA > 0:
        x = lerp(1500, 520, eout(t / 2.5))
        bx, by = beaked_whale(ctx, x, 980, 0.95, T, a=aA)
        number_in(ctx, t, "#2", TEAL)
        if t > e[3]:
            glow(ctx, bx - 30, by, 90, GOLD, 0.6 * win(t, e[3], s[2]) * (0.6 + 0.4 * math.sin(T * 6)))
        tag(ctx, 540, 1250, "BALLENA CON PICO", TEAL, win(t, e[3], s[2]))
        qmarks(ctx, T, win(t, e[4], s[2]), [(130, 700), (880, 680)])
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            beaked_whale(ctx, 540, 1020, 0.85, T)
            crown(ctx, 540, 700 + 8 * math.sin(T * 3), 0.6 * pop(t, s[2]), ap(t, s[2]))
        faded(ctx, aB, d)
        tag(ctx, 540, 1250, "RÉCORD DE PROFUNDIDAD", GOLD, aB)
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            darkness(ctx, (t - s[3]) / 2.0)
            k = eout((t - s[3]) / 3.0)
            y = lerp(650, 1120, k)
            ctx.save(); ctx.translate(640, y); ctx.rotate(1.1); ctx.translate(-640, -y)
            beaked_whale(ctx, 640, y, 0.42, T)
            ctx.restore()
            depth_meter(ctx, 80, 560, 640, 2992 * eout((t - s[3] - 0.2) / 1.4), 2992, TEAL, ap(t, s[3]))
            big_text(ctx, "≈ 3 KM", 1230, 90, TEAL, ap(t, e[11]), x=760)
        faded(ctx, aC, d)
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            beaked_whale(ctx, 540, 1180, 0.5, T)
            breath_ring(ctx, 540, 800, 180, clamp((t - s[4]) / 1.6) * 60 / 222, "1 h", TEAL, ap(t, s[4]), sub="NORMALMENTE")
        faded(ctx, aD, d)
    aE = win(t, s[5], s[7])
    if aE > 0:
        def d():
            k = clamp((t - e[21]) / 2.5)
            mins = int(60 + 162 * eout(k)) if t > e[21] else 60
            breath_ring(ctx, 540, 860, 230, mins / 222, "%d:%02d" % (mins // 60, mins % 60), GOLD, 1, sub="HORAS SIN RESPIRAR", size=120)
            if t > s[6]:
                for i in range(10):
                    aa = T * 0.8 + i / 10 * 2 * math.pi
                    glow(ctx, 540 + 290 * math.cos(aa), 860 + 290 * math.sin(aa), 30, GOLD, 0.6)
        faded(ctx, aE, d)
        big_text(ctx, "2020", 620, 90, TEAL, win(t, e[17], e[21] + 0.4) * aE)
        tag(ctx, 540, 1250, "RÉCORD: 3 h 42 min", GOLD, ap(t, e[22] + 0.5) * aE)
    aF = win(t, s[7], s[8])
    if aF > 0:
        def d():
            field_icon(ctx, 540, 720, 640 * pop(t, s[7]), a=ap(t, s[7]))
            field_icon(ctx, 540, 1000, 640 * pop(t, e[28]), a=ap(t, e[28]))
            small_text(ctx, "90 MIN", 600, 40, WHITE, ap(t, s[7]))
            small_text(ctx, "+ 90 MIN", 1150, 40, WHITE, ap(t, e[28]))
            big_text(ctx, "180 < 222", 1290, 80, GOLD, ap(t, e[29]))
        faded(ctx, aF, d)
    if t > s[8]:
        teaser(ctx, t, T, s[8] + 0.1, "#1", col=GOLD, y=800)
        if t > e[33]: big_text(ctx, "¿MESES?", 1180, 80, ICE, ap(t, e[33]))
    label(ctx, t, e[1], "#2 · ZIFIO DE CUVIER", col=TEAL, t1=s[8])

# ------------------------------------------------------------------ #1 tortuga pintada
def scene_tortuga(ctx, t, T, st, e):
    s = times(e, "tortuga")
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            water(ctx, 560, T, col=(50, 130, 110)); reeds(ctx, T, 1250); mud(ctx, 1230)
            x = lerp(-200, 560, eout(t / 3.0))
            painted_turtle(ctx, x, 950, 1.1 * pop(t, e[1] - 0.4), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#1", GOLD)
        tag(ctx, 540, 640, "LAGOS DE NORTEAMÉRICA", LAKE, win(t, e[3], s[2]))
    aB = win(t, s[2], s[5])
    if aB > 0:
        def d():
            water(ctx, 560, T, col=(40, 100, 130)); mud(ctx, 1230)
            fr = ap(t, e[6], 1.2)
            ice_sheet(ctx, lerp(500, 640, fr), T, a=fr)
            for k in range(7): snowflake(ctx, 80 + k * 150, 420 + 30 * math.sin(T + k) + 120 * ((T * 0.2 + k * 0.37) % 1.0), 16, a=0.7 * fr, rot=T + k)
            sk = ap(t, e[7], 2.0)
            painted_turtle(ctx, 540, lerp(900, 1150, sk), 0.9, T, paddle=1 - sk, sleep=sk)
            if t > s[3]:
                thermometer(ctx, 140, 1150, 380, 0.15, a=ap(t, s[3]), col=(110, 180, 255))
                small_text(ctx, "3 °C", 720, 46, ICE, ap(t, e[13]), x=140)
                n = int(100 * eout((t - e[11]) / 1.8)) if t > e[11] else 0
                if t < s[4]: big_text(ctx, "%d DÍAS" % n, 860, 110, GOLD, ap(t, e[11]))
                font(ctx, 60, True); s_ = "O2"
                xo, yo = 900, 900
                ctx.set_source_rgba(1, 1, 1, ap(t, e[14])); ctx.move_to(xo - tw(ctx, s_) / 2, yo + 20); ctx.show_text(s_)
                crossed(ctx, xo, yo, 70, ap(t, e[14] + 0.2))
            if t > s[4]:
                months = ["DIC", "ENE", "FEB", "MAR"]
                for i, m in enumerate(months):
                    k = ap(t, e[16] + 0.5 * i)
                    if k <= 0: continue
                    cx = 300 + i * 160; cy = 860
                    ctx.set_source_rgba(1, 1, 1, 0.92 * k); rrect(ctx, cx - 65, cy - 70, 130, 140, 16); ctx.fill()
                    ctx.set_source_rgba(*rgb(CORAL, k)); rrect(ctx, cx - 65, cy - 70, 130, 40, 16); ctx.fill()
                    font(ctx, 40, True); ctx.set_source_rgba(0.1, 0.1, 0.15, k); ctx.move_to(cx - tw(ctx, m) / 2, cy + 50); ctx.show_text(m)
        faded(ctx, aB, d)
        tag(ctx, 540, 500, "BAJO EL HIELO", ICE, win(t, e[8], s[3]) * aB)
        tag(ctx, 540, 500, "EN LABORATORIO", WHITE, win(t, s[3], s[4]) * aB)
        tag(ctx, 540, 500, "3 O 4 MESES", GOLD, win(t, s[4], s[5]) * aB)
    aC = win(t, s[5], s[7])
    if aC > 0:
        def d():
            ice_sheet(ctx, 600, T, a=0.8); mud(ctx, 1230)
            painted_turtle(ctx, 540, 1150, 0.8, T, paddle=0, sleep=1)
            if t < s[6]:
                pk = ap(t, e[22]) * pop(t, e[22])
                ctx.set_source_rgba(1, 1, 1, 0.9 * ap(t, e[22]))
                for dx in (-45, 25): rrect(ctx, 540 + dx * pk, 880 - 80 * pk, 40 * pk, 160 * pk, 10); ctx.fill()
                glow(ctx, 540, 880, 200, ICE, 0.3 * ap(t, e[22]))
            else:
                lv = 1 - 0.99 * eout((t - e[24]) / 1.6) if t > e[24] else 1
                battery_icon(ctx, 540, 860, 360, lv, a=ap(t, s[6]))
                big_text(ctx, "−99 %", 1060, 110, CORAL, ap(t, e[25]))
        faded(ctx, aC, d)
        tag(ctx, 540, 500, "CASI EN PAUSA", ICE, win(t, e[22], s[6]) * aC)
        tag(ctx, 540, 500, "MENOS ENERGÍA", CORAL, win(t, e[25], s[7]) * aC)
    aD = win(t, s[7], s[9])
    if aD > 0:
        def d():
            water(ctx, 560, T, col=(40, 100, 130), a=0.6)
            painted_turtle(ctx, 560, 1000, 1.05, T, paddle=0.2, sleep=0.3)
            pts = [(e[29], 560, 880, "PIEL", 380, 720), (e[30], 900, 990, "BOCA", 900, 760), (e[31], 300, 1040, "CLOACA", 220, 1220)]
            for tt, px, py, txt, lx, ly in pts:
                k = ap(t, tt)
                if k <= 0: continue
                ctx.set_source_rgba(1, 1, 1, 0.7 * k); ctx.set_line_width(3); ctx.move_to(lx, ly + 25); ctx.line_to(px, py); ctx.stroke()
                ctx.arc(px, py, 8, 0, 2 * math.pi); ctx.fill()
                tag(ctx, lx, ly, txt, GOLD if txt == "CLOACA" else WHITE, k)
                o2_bubbles(ctx, px, py, T, 0.6 * k, n=3, rise=120, seed=len(txt))
            if t > s[8]:
                big_text(ctx, "¡POR EL TRASERO!", 680, 84, GOLD, ap(t, e[34]) * (0.85 + 0.15 * math.sin(T * 6)))
                glow(ctx, 300, 1040, 140, GOLD, 0.5 * ap(t, s[8]) * (0.6 + 0.4 * math.sin(T * 5)))
        faded(ctx, aD, d)
    aE = win(t, s[9], 99)
    if aE > 0:
        def d():
            painted_turtle(ctx, 540, 1030, 1.1, T, paddle=0.2)
            k = ap(t, e[37])
            glow(ctx, 540, 930, 360, GOLD, 0.45 * k * (0.7 + 0.3 * math.sin(T * 4)))
            for i in range(8):
                aa = T * 0.6 + i / 8 * 2 * math.pi
                ctx.set_source_rgba(*rgb(CORAL, 0.8 * (1 - k))); ctx.arc(540 + 330 * math.cos(aa), 930 + 220 * math.sin(aa), 14, 0, 2 * math.pi); ctx.fill()
            crown(ctx, 540, 640 + 8 * math.sin(T * 3), 0.5 * pop(t, s[9]), ap(t, s[9] + 0.6))
        faded(ctx, aE, d)
        tag(ctx, 540, 1270, "CAPARAZÓN = ANTIÁCIDO", GOLD, ap(t, e[37]) * aE)
    label(ctx, t, e[1], "#1 · TORTUGA PINTADA", col=GOLD, t1=s[7])

def build(EV):
    return [
        ("hook", BG((20, 50, 90), (4, 10, 22), BLUE, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("perezoso", BG((30, 80, 50), (6, 20, 12), GREEN, 2), lambda ctx, t, T, st: scene_perezoso(ctx, t, T, st, EV["perezoso"])),
        ("cachalote", BG((20, 60, 120), (4, 12, 30), BLUE, 3), lambda ctx, t, T, st: scene_cachalote(ctx, t, T, st, EV["cachalote"])),
        ("elefante", BG((40, 70, 100), (10, 14, 24), SAND, 4), lambda ctx, t, T, st: scene_elefante(ctx, t, T, st, EV["elefante"])),
        ("zifio", BG((14, 50, 80), (2, 8, 18), TEAL, 5), lambda ctx, t, T, st: scene_zifio(ctx, t, T, st, EV["zifio"])),
        ("tortuga", BG((26, 70, 70), (6, 16, 18), GOLD, 6), lambda ctx, t, T, st: scene_tortuga(ctx, t, T, st, EV["tortuga"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][SENT["outro"][1]])),
    ]
