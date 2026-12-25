"""Episode 18: Top 5 migraciones más épicas (mariposa monarca, ballena jorobada, tortuga laúd, aguja colipinta, charrán ártico)."""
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
UW = (30, 80, 110)
def underwater_bg(ctx, T, a=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0.05, 0.16, 0.22, 0.0); g.add_color_stop_rgba(0.3, 0.1, 0.32, 0.4, 0.8 * a)
    g.add_color_stop_rgba(0.7, 0.03, 0.1, 0.14, 0.9 * a); g.add_color_stop_rgba(1, 0.02, 0.05, 0.07, 0.0)
    ctx.set_source(g); ctx.paint()
    r = random.Random(9)
    for i in range(12):
        bx = r.uniform(40, W - 40); sp = r.uniform(40, 90); by = 1300 - ((T * sp + r.uniform(0, 800)) % 800)
        ctx.set_source_rgba(1, 1, 1, 0.22 * a); ctx.set_line_width(2); ctx.new_path(); ctx.arc(bx, by, r.uniform(4, 9), 0, 2 * math.pi); ctx.stroke()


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


ORANGE = (255, 150, 50)
TEAL = (90, 220, 190)
ICE = (180, 220, 255)

def night_sky(ctx, T, a=1.0, seed=8):
    r = random.Random(seed)
    for i in range(60):
        x, y = r.uniform(0, W), r.uniform(420, 1250)
        ctx.set_source_rgba(1, 1, 1, a * (0.3 + 0.3 * math.sin(T * 2 + i))); ctx.arc(x, y, r.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()

MX0, MY0, MW, MH = 60, 520, 960, 640
def mapview(ctx, lon_c, lat_c, z, a=1.0, lon0=0.0, border=None):
    """World map card filling the main area; z = zoom (1 = the whole world fits the card width)."""
    w = MW * z; h = w / 2
    L = ((lon_c - lon0 + 180) % 360) - 180
    x0 = MX0 + MW / 2 - (L + 180) / 360 * w; y0 = MY0 + MH / 2 - (90 - lat_c) / 180 * h
    ctx.save(); rrect(ctx, MX0, MY0, MW, MH, 26); ctx.clip()
    ctx.set_source_rgba(0.05, 0.1, 0.17, 0.95 * a); ctx.paint()
    proj = world_map(ctx, x0, y0, w, h, a=a, lon0=lon0)
    ctx.restore()
    if border:
        ctx.set_source_rgba(*rgb(border, a)); ctx.set_line_width(5); rrect(ctx, MX0, MY0, MW, MH, 26); ctx.stroke()
    return proj

def counter(ctx, val, fmt, y, col, a, size=120, sub=None):
    if a <= 0: return
    big_text(ctx, fmt(val), y, size, col, a)
    if sub: small_text(ctx, sub, y + 56, 34, col, a)

def kfmt(v): return "{:,}".format(int(v)).replace(",", ".") + " km"

def clip_icon(ctx, x, y, s, a=1.0, col=(200, 206, 216)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-20, 60); ctx.line_to(-20, -60); ctx.arc(0, -60, 20, math.pi, 0); ctx.line_to(20, 40); ctx.arc(0, 40, 14, 0, math.pi)
    ctx.line_to(-6, -40); ctx.arc(4, -40, 10, math.pi, 0); ctx.line_to(14, 20); ctx.stroke()
    ctx.restore()

def scale_balance(ctx, x, y, tilt, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y)
    ctx.set_source_rgba(0.8, 0.82, 0.9, a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0); ctx.line_to(0, 300); ctx.stroke(); ctx.move_to(-120, 300); ctx.line_to(120, 300); ctx.stroke()
    ctx.save(); ctx.rotate(tilt); ctx.move_to(-300, 0); ctx.line_to(300, 0); ctx.stroke()
    for sd in (-1, 1):
        ctx.set_line_width(4); ctx.move_to(sd * 300, 0); ctx.line_to(sd * 250, 120); ctx.move_to(sd * 300, 0); ctx.line_to(sd * 350, 120); ctx.stroke()
        ctx.set_line_width(10); ctx.move_to(sd * 230, 120); ctx.line_to(sd * 370, 120); ctx.stroke()
    ctx.restore(); ctx.restore()

def pans(x, y, tilt):
    """Screen positions of the left/right pans of scale_balance."""
    c, s = math.cos(tilt), math.sin(tilt)
    return [(x + sd * 300 * c - 0, y + sd * 300 * s + 110) for sd in (-1, 1)]

def tree_trunk(ctx, x, w, a=1.0, col=(46, 36, 30)):
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, x - w / 2, 500, w, 820, w / 3); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.05 * a); rrect(ctx, x - w / 2 + 6, 500, w * 0.25, 820, w / 8); ctx.fill()

def monarch_cluster(ctx, x, y, n, T, seed=3, spread=(160, 260), a=1.0):
    r = random.Random(seed)
    for i in range(n):
        dx, dy = r.uniform(-spread[0], spread[0]), r.uniform(-spread[1], spread[1])
        monarch(ctx, x + dx, y + dy, r.uniform(0.11, 0.16), T + i, a=a, flap=0.0, rest=0.75 + 0.25 * math.sin(T * 1.5 + i), ang=r.uniform(-0.4, 0.4))

def photo_frame(ctx, x, y, w, h, a, draw, cap=None, rot=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_source_rgba(0.95, 0.95, 0.96, a); rrect(ctx, -w / 2 - 16, -h / 2 - 16, w + 32, h + 90, 10); ctx.fill()
    ctx.save(); ctx.rectangle(-w / 2, -h / 2, w, h); ctx.clip()
    ctx.set_source_rgba(0.12, 0.3, 0.45, a); ctx.paint(); faded(ctx, a, draw); ctx.restore()
    if cap:
        font(ctx, 34, True); ctx.set_source_rgba(0.1, 0.1, 0.14, a); ctx.move_to(-tw(ctx, cap) / 2, h / 2 + 56); ctx.show_text(cap)
    ctx.restore()

def flash(ctx, t, t0, a=1.0):
    k = (t - t0) / 0.35
    if 0 < k < 1: ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - k) * a); ctx.paint()

def choco_bar(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.85, 0.15, 0.2, a); rrect(ctx, -150, -70, 300, 140, 14); ctx.fill()
    ctx.set_source_rgba(0.36, 0.2, 0.12, a); rrect(ctx, -150, -70, 120, 140, 14); ctx.fill()
    ctx.set_source_rgba(0.28, 0.15, 0.09, a); ctx.set_line_width(4)
    for k in range(2): ctx.move_to(-150 + k * 40 + 40, -70); ctx.line_to(-150 + k * 40 + 40, 70); ctx.stroke()
    ctx.move_to(-150, 0); ctx.line_to(-30, 0); ctx.stroke()
    font(ctx, 40, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(0, 14); ctx.show_text("100 g")
    ctx.restore()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    s = times(e, "hook")
    st["bg"].draw(ctx, T, glow_y=850)
    aA = win(t, 0, s[1])
    if aA > 0:
        def d():
            night_sky(ctx, T)
            k = clamp(t / s[1])
            arctic_tern(ctx, lerp(120, 900, k), 860 - 60 * math.sin(k * 3), 1.3 * pop(t, 0.1), T, ang=-0.05)
            small_text(ctx, "100 g", 1180, 70, ICE, ap(t, e[1]))
        faded(ctx, aA, d)
    aB = win(t, s[1], s[2])
    if aB > 0:
        def d():
            tt = t - s[1]
            globe(ctx, 540, 860, 260, T, spin=tt * 40)
            k = clamp(tt / 3.0) * 1.8
            ctx.set_source_rgba(*rgb(GOLD, 0.9)); ctx.set_line_width(6)
            ctx.new_path(); ctx.arc(540, 860, 330, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(0.001, k)); ctx.stroke()
            ang = -math.pi / 2 + 2 * math.pi * k
            arctic_tern(ctx, 540 + 330 * math.cos(ang), 860 + 330 * math.sin(ang), 0.42, T, ang=ang + math.pi / 2)
            big_text(ctx, "×%.1f" % (min(k, 1.8)) if k < 1.79 else "≈ ×2", 1290, 110, GOLD, ap(t, e[6]))
        faded(ctx, aB, d)
        tag(ctx, 540, 520, "VUELTAS AL MUNDO · CADA AÑO", GOLD, ap(t, e[6]) * aB)
    row = win(t, s[2], 99)
    if row > 0:
        xs = [150, 345, 540, 735, 930]
        draws = [lambda x, y: monarch(ctx, x, y, 0.33, T),
                 lambda x, y: humpback(ctx, x + 10, y, 0.17, T),
                 lambda x, y: leatherback(ctx, x, y, 0.24, T),
                 lambda x, y: godwit(ctx, x - 20, y + 10, 0.4, T)]
        icons = ["4.800 KM", "13.000 KM", "20.558 KM", "13.560 KM", "?"]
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
        small_text(ctx, "MIGRACIONES ÉPICAS", 1080, 52, CYAN, ap(t, e[9]) * (1 - ap(t, s[3])))
        if t > s[3]:
            qmarks(ctx, T, ap(t, e[13]), [(170, 760), (850, 700), (240, 1150), (820, 1160)])
            big_text(ctx, "#1", 1230, 120, GOLD, ap(t, e[14]))
    label(ctx, t, 0.4, "TOP 5 · MIGRACIONES", col=CYAN, t1=s[1])

# ------------------------------------------------------------------ #5 monarca
def scene_monarca(ctx, t, T, st, e):
    s = times(e, "monarca")
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 0, N, col=ORANGE)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            x = 540 + 160 * math.sin(T * 0.8); y = 900 + 80 * math.sin(T * 1.5)
            glow(ctx, x, y, 320, ORANGE, 0.3)
            monarch(ctx, x, y, 1.5 * pop(t, 0.6), T, ang=0.15 * math.sin(T * 0.8))
        faded(ctx, aA, d)
        number_in(ctx, t, "#5", ORANGE)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            tilt = -0.12 * ap(t, e[4], 0.6)
            scale_balance(ctx, 540, 800, tilt)
            (lx, ly), (rx, ry) = pans(540, 800, tilt)
            monarch(ctx, lx, ly - 60, 0.4, T, rest=0.6, flap=0.3)
            clip_icon(ctx, rx, ry - 70, 0.7, a=ap(t, e[4]))
            big_text(ctx, "0,5 g", 700, 120, ORANGE, ap(t, e[3]))
        faded(ctx, aB, d)
        tag(ctx, 540, 1290, "MENOS QUE UN CLIP", ORANGE, win(t, e[4], s[3]))
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            tt = t - s[3]
            proj = mapview(ctx, -95, 35, 3.2 + 0.3 * clamp(tt / 5), border=ORANGE)
            pts = [proj(-80, 46), proj(-88, 40), proj(-97, 30), proj(-100.3, 19.6)]
            k = clamp((t - e[7]) / 2.6)
            (hx, hy), ang = route(ctx, pts, k, ORANGE)
            map_pin(ctx, *pts[0], ORANGE, label="CANADÁ", a=ap(t, e[8] - 0.3))
            map_pin(ctx, *pts[-1], ORANGE, label="MÉXICO", below=True, a=ap(t, e[9]))
            if k > 0: monarch(ctx, hx, hy, 0.25, T, ang=ang + math.pi / 2)
            counter(ctx, 4800 * eout(k), kfmt, 1290, ORANGE, ap(t, e[7] - 0.2), size=100)
        faded(ctx, aC, d)
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            tt = t - s[4]
            ctx.save(); zoom(ctx, 540, 900, lerp(1.0, 1.1, clamp(tt / 6)))
            for x, w in ((180, 110), (520, 150), (880, 120)): tree_trunk(ctx, x, w)
            for k, (x, y) in enumerate(((180, 760), (520, 700), (880, 820), (520, 1060), (180, 1080))):
                monarch_cluster(ctx, x, y, 26, T, seed=k + 3, spread=(110, 120), a=ap(t, e[13] - 0.3 + 0.2 * k))
            ctx.restore()
            for i in range(6):
                ph = (T * 0.25 + i / 6) % 1
                monarch(ctx, 100 + i * 170 + 40 * math.sin(T + i), 1250 - ph * 800, 0.18, T + i)
        faded(ctx, aD, d)
        tag(ctx, 540, 520, "MICHOACÁN, MÉXICO", GREEN, win(t, e[12] - 0.2, e[13]) * aD)
        tag(ctx, 540, 520, "MILLONES", ORANGE, win(t, e[13], s[5]) * aD)
    aE = win(t, s[5], s[7])
    if aE > 0:
        def d():
            monarch(ctx, 540, 600, 0.5, T, flap=0.6)
            hbars(ctx, (t - s[5]) / 1.0 if t < s[6] else 1.0, [("NORMAL · 2-6 SEMANAS", 1.3, WHITE)], 800, ORANGE)
            if t > s[6]:
                hbars(ctx, 1.0, [("NORMAL · 2-6 SEMANAS", 1.3, WHITE), ("LA QUE MIGRA · HASTA 8 MESES", 8, ORANGE)], 800, ORANGE)
            big_text(ctx, "8 MESES", 1250, 120, ORANGE, ap(t, e[23]))
        faded(ctx, aE, d)
    aF = win(t, s[7], s[9])
    if aF > 0:
        def d():
            labs = ["BISABUELA", "ABUELA", "MAMÁ", "ELLA"]
            for k in range(4):
                x = 180 + k * 240; aa = ap(t, s[7] + 0.4 * k)
                card(ctx, x, 860, 95, ORANGE if k < 3 else GOLD, aa, lambda x=x, k=k: monarch(ctx, x, 860, 0.38, T + k, flap=0.4))
                font(ctx, 26, True); w = tw(ctx, labs[k]); ctx.set_source_rgba(1, 1, 1, aa); ctx.move_to(x - w / 2, 1000); ctx.show_text(labs[k])
                if k < 3:
                    ctx.set_source_rgba(1, 1, 1, 0.5 * aa); ctx.set_line_width(5); ctx.move_to(x + 105, 860); ctx.line_to(x + 135, 860); ctx.stroke()
            hi = ap(t, s[8])
            if hi > 0:
                ctx.set_source_rgba(*rgb(GREEN, hi)); ctx.set_line_width(8); rrect(ctx, 70, 740, 220, 300, 30); ctx.stroke()
                check(ctx, 180, 680, 1.0, hi)
                crossed(ctx, 900, 680, 46, hi)
        faded(ctx, aF, d)
        tag(ctx, 540, 1180, "NUNCA HIZO EL VIAJE... Y LO ENCUENTRA", ORANGE, win(t, e[25], 99) * aF)
    teaser(ctx, t, T, s[9] + 0.3, "#4", col=BLUE)

# ------------------------------------------------------------------ #4 ballena
def scene_ballena(ctx, t, T, st, e):
    s = times(e, "ballena")
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 1, N, col=BLUE)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            underwater_bg(ctx, T)
            humpback(ctx, lerp(380, 600, clamp(t / 3)), 960, 0.95 * pop(t, 0.5), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#4", BLUE)
    aB = win(t, s[2], s[4])
    if aB > 0:
        def d():
            proj = mapview(ctx, -20, -5, 1.6, border=BLUE)
            c1 = proj(-77.5, 4); c2 = proj(39.2, -6.1)
            map_pin(ctx, *c1, BLUE, label="COLOMBIA · 2013", a=ap(t, e[5] - 0.2))
            map_pin(ctx, *c2, CORAL, label="ZANZÍBAR · 2022", a=ap(t, e[9] - 0.2))
            for tt in (e[3], e[7]):
                if t > tt:
                    ctx.save(); ctx.translate(540, 1240); ctx.scale(0.8, 0.8)
                    ctx.restore()
        faded(ctx, aB, d)
        flash(ctx, t, e[3]); flash(ctx, t, e[8])
        tag(ctx, 540, 1250, "¿LA MISMA BALLENA?", WHITE, win(t, e[8], s[4]) * aB)
    aC = win(t, s[4], s[5])
    if aC > 0:
        def d():
            def fl(): whale_fluke(ctx, 0, 30, 0.52, seed=7)
            photo_frame(ctx, 300, 800, 380, 280, ap(t, s[4]), fl, cap="2013", rot=-0.06)
            photo_frame(ctx, 780, 800, 380, 280, ap(t, s[4] + 0.6), fl, cap="2022", rot=0.05)
            big_text(ctx, "=", 850, 120, WHITE, ap(t, e[13]))
            check(ctx, 540, 1150, 1.6, ap(t, e[14]))
        faded(ctx, aC, d)
        tag(ctx, 540, 1290, "LA COLA = HUELLA DIGITAL", BLUE, win(t, e[13], s[5]))
    aD = win(t, s[5], s[7])
    if aD > 0:
        def d():
            proj = mapview(ctx, -20, -20, 1.5, border=BLUE)
            ll = [(-77.5, 4), (-84, -15), (-76, -45), (-62, -60), (-35, -55), (0, -45), (25, -38), (42, -25), (39.2, -6.1)]
            pts = [proj(*p) for p in ll]
            k = clamp((t - e[16]) / 4.0)
            (hx, hy), ang = route(ctx, pts, k, BLUE, dash=True)
            map_pin(ctx, *pts[0], BLUE); map_pin(ctx, *pts[-1], CORAL)
            if k > 0: humpback(ctx, hx, hy, 0.09, T, flip=abs(ang) > math.pi / 2)
            for txt, lo, la, tt in (("PACÍFICO", -110, -20, e[18]), ("ATLÁNTICO", -25, -25, e[19]), ("ÍNDICO", 75, -25, e[20])):
                x, y = proj(lo, la); tag(ctx, clamp(x, 200, 880), y, txt, CYAN, ap(t, tt))
            counter(ctx, 13000 * eout(k), kfmt, 1290, BLUE, ap(t, e[17] - 0.2), size=100, sub="AL MENOS" if t < s[6] else None)
            if t > s[6]: trophy_icon(ctx, 900, 1250, 0.5 * pop(t, s[6]), a=ap(t, s[6]))
        faded(ctx, aD, d)
        tag(ctx, 540, 470, "RÉCORD DE SU ESPECIE", GOLD, win(t, s[6], s[7]) * aD)
    aE = win(t, s[7], s[9])
    if aE > 0:
        def d():
            underwater_bg(ctx, T)
            humpback(ctx, 330, 940, 0.55, T)
            humpback(ctx, 800, 1060, 0.45, T + 1, flip=True, col=(64, 70, 86))
            if t < s[8]: qmarks(ctx, T, 1, [(480, 700), (640, 660)])
            heart(ctx, 560, 720, 1.4 * pop(t, e[28]), CORAL, a=ap(t, e[28]))
            # song notes / sound arcs
            waves(ctx, 640, 880, T, CYAN, a=0.6, ang=0.0, spread=0.6, rmax=200, speed=0.7)
        faded(ctx, aE, d)
        tag(ctx, 540, 1290, "BUSCABA PAREJA", CORAL, win(t, e[28], 99) * aE)
    teaser(ctx, t, T, s[9] + 0.3, "#3", col=TEAL)

# ------------------------------------------------------------------ #3 tortuga laúd
def scene_tortuga(ctx, t, T, st, e):
    s = times(e, "tortuga")
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 2, N, col=TEAL)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            underwater_bg(ctx, T)
            leatherback(ctx, lerp(380, 620, clamp(t / 2.8)), 950, 1.05 * pop(t, 0.5), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#3", TEAL)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            underwater_bg(ctx, T, a=0.6)
            leatherback(ctx, 600, 920, 1.05, T)
            person_icon(ctx, 160, 1060, 1.3, WHITE, a=ap(t, e[3]) * 0.8)
            big_text(ctx, "+500 kg", 1290, 130, TEAL, ap(t, e[6]))
        faded(ctx, aB, d)
        tag(ctx, 540, 600, "LA TORTUGA MÁS GRANDE", TEAL, win(t, e[3], s[3]) * aB)
    aC = win(t, s[3], s[4])
    if aC > 0:
        def d():
            k = clamp((t - s[3]) / 2.6)
            g = cairo.LinearGradient(0, 450, 0, 1300); g.add_color_stop_rgba(0, 0.1, 0.4, 0.55, 1); g.add_color_stop_rgba(1, 0.0, 0.02, 0.05, 1)
            ctx.set_source(g); rrect(ctx, 100, 450, 880, 860, 30); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3)
            for i, m in enumerate((0, 250, 500, 750, 1000)):
                y = 480 + i * 200
                ctx.move_to(130, y); ctx.line_to(170, y); ctx.stroke()
                font(ctx, 30, True); ctx.move_to(180, y + 10); ctx.show_text("%d m" % m)
            ty = lerp(520, 1270, eout(k))
            for j, (jx, jy) in enumerate(((720, 1180), (860, 1230), (600, 1260))): jelly_small(ctx, jx, jy, 0.6, T, a=0.9)
            ctx.save(); ctx.translate(600, ty); ctx.rotate(0.9 * (1 - ap(t, s[3] + 2.6))); leatherback(ctx, 0, 0, 0.38, T); ctx.restore()
            big_text(ctx, "%d m" % int(1000 * eout(k)), 640, 110, TEAL, ap(t, e[9] - 0.3), x=700)
        faded(ctx, aC, d)
        tag(ctx, 540, 1350, "CAZA MEDUSAS", PINK, win(t, e[10], s[4]))
    aD = win(t, s[4], s[5])
    if aD > 0:
        def d():
            underwater_bg(ctx, T, a=0.5)
            satellite(ctx, 760, 620, 0.9 * pop(t, e[15]), T, a=ap(t, e[15] - 0.3), beam=ap(t, e[15]))
            leatherback(ctx, 420, 1080, 0.75, T)
            if t > e[15]:
                ctx.set_source_rgba(*rgb(TEAL, 0.6 + 0.4 * math.sin(T * 8))); ctx.set_line_width(4); ctx.set_dash([10, 10])
                ctx.move_to(440, 1010); ctx.line_to(740, 660); ctx.stroke(); ctx.set_dash([])
            big_text(ctx, "2008", 600, 120, WHITE, ap(t, s[4]), x=300)
        faded(ctx, aD, d)
        tag(ctx, 540, 1290, "RASTREO SATELITAL", TEAL, win(t, e[15], s[5]) * aD)
    aE = win(t, s[5], s[8])
    if aE > 0:
        def d():
            proj = mapview(ctx, 175, 18, 2.0, lon0=170, border=TEAL)
            ll = [(132.6, -0.4), (150, 8), (175, 22), (-160, 30), (-140, 38), (-124.5, 44)]
            pts = [proj(*p) for p in ll]
            k = clamp((t - e[17]) / (s[7] - e[17] + 2.0))
            (hx, hy), ang = route(ctx, pts, k, TEAL)
            map_pin(ctx, *pts[0], TEAL, label="INDONESIA", below=True, a=ap(t, e[17] - 0.2))
            map_pin(ctx, *pts[-1], CORAL, label="OREGÓN, EE.UU.", a=ap(t, e[19]))
            if k > 0: leatherback(ctx, hx, hy, 0.1, T, flip=abs(ang) > math.pi / 2)
            kk = clamp((t - s[7]) / 1.8)
            if t > s[7]:
                counter(ctx, 20558 * eout(kk), kfmt, 1280, TEAL, ap(t, s[7] - 0.1), size=100)
                small_text(ctx, "%d DÍAS" % int(647 * eout(clamp((t - e[22]) / 1.5))), 1350, 46, WHITE, ap(t, e[22] - 0.2))
        faded(ctx, aE, d)
    aF = win(t, s[8], s[9])
    if aF > 0:
        def d():
            trophy_icon(ctx, 540, 760, 1.3 * pop(t, s[8]), a=1)
            leatherback(ctx, 540, 1100, 0.6, T)
        faded(ctx, aF, d)
        tag(ctx, 540, 1290, "RÉCORD: LA MIGRACIÓN MÁS LARGA DE UN REPTIL", GOLD, aF)
    teaser(ctx, t, T, s[9] + 0.3, "#2", col=SAND)

# ------------------------------------------------------------------ #2 aguja colipinta
def scene_aguja(ctx, t, T, st, e):
    s = times(e, "aguja")
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 3, N, col=SAND)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            speed_lines(ctx, T, SAND, a=0.25)
            godwit(ctx, 540 + 40 * math.sin(T), 880 + 30 * math.sin(T * 1.3), 1.6 * pop(t, 0.5), T, ang=-0.05)
        faded(ctx, aA, d)
        number_in(ctx, t, "#2", SAND)
    aB = win(t, s[2], s[4])
    if aB > 0:
        def d():
            proj = mapview(ctx, 175, 5, 1.9, lon0=170, border=SAND)
            ll = [(-162, 60), (-168, 35), (-178, 10), (172, -15), (160, -32), (147.3, -42)]
            pts = [proj(*p) for p in ll]
            k = clamp((t - s[3]) / (s[4] - s[3] + 0.6))
            (hx, hy), ang = route(ctx, pts, k, SAND)
            map_pin(ctx, *pts[0], SAND, label="ALASKA", a=ap(t, e[5] - 0.2))
            map_pin(ctx, *pts[-1], CORAL, label="TASMANIA", below=True, a=ap(t, e[9] - 0.2))
            if k > 0: godwit(ctx, hx, hy, 0.28, T, ang=ang, flip=False)
            if t > s[3]:
                small_text(ctx, "DÍA %d" % (1 + int(10 * eout(k))), 1290, 54, SAND, ap(t, s[3]))
            else:
                small_text(ctx, "5 MESES DE EDAD", 1290, 46, SAND, ap(t, e[3]))
        faded(ctx, aB, d)
        tag(ctx, 540, 470, "SIN PARAR", CORAL, win(t, e[8], s[4] + 0.5) * aB)
    aC = win(t, s[4], s[5])
    if aC > 0:
        def d():
            speed_lines(ctx, T, SAND, a=0.3)
            godwit(ctx, 540, 1080, 0.9, T)
            counter(ctx, 13560 * eout(clamp((t - s[4]) / 1.3)), kfmt, 800, SAND, 1, size=140)
        faded(ctx, aC, d)
    aD = win(t, s[5], s[6])
    if aD > 0:
        def d():
            for k, (lab, tt) in enumerate((("COMER", e[12]), ("BEBER", e[13]), ("ATERRIZAR", e[14]))):
                x = 200 + k * 340; aa = ap(t, tt)
                if aa > 0:
                    font(ctx, 34, True); w = tw(ctx, lab)
                    ctx.set_source_rgba(0.04, 0.05, 0.08, 0.7 * aa); ctx.arc(x, 820, 120, 0, 2 * math.pi); ctx.fill()
                    if k == 0: plate_icon(ctx, x, 800, 50, a=aa)
                    if k == 1: drop(ctx, x, 790, 0.9, CYAN, a=aa)
                    if k == 2: ground(ctx, 830, T, 0, SAND) if False else None
                    ctx.set_source_rgba(1, 1, 1, aa); ctx.move_to(x - w / 2, 990); ctx.show_text(lab)
                    crossed(ctx, x, 820, 120, aa * ap(t, tt + 0.3))
            godwit(ctx, lerp(-100, 1180, clamp((t - s[5]) / 3.5)), 1180, 0.5, T)
        faded(ctx, aD, d)
    aE = win(t, s[6], s[7])
    if aE > 0:
        def d():
            trophy_icon(ctx, 540, 780, 1.3 * pop(t, s[6]), a=1)
            godwit(ctx, 540, 1100, 0.7, T)
        faded(ctx, aE, d)
        tag(ctx, 540, 1290, "RÉCORD MUNDIAL SIN ESCALAS", GOLD, aE)
    aF = win(t, s[7], s[9])
    if aF > 0:
        def d():
            x, y, sc = 470, 960, 2.3
            fat = ap(t, e[25], 0.8)
            godwit(ctx, x, y, sc, T, fly=0, fat=0.3 * fat)
            # x-ray organs shrinking, fat glowing
            sh = 1 - 0.55 * ap(t, e[22], 1.0)
            ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
            ctx.set_source_rgba(0.02, 0.04, 0.08, 0.45 * ap(t, s[7])); _ellipse(ctx, 0, 4, 80, 32); ctx.fill()
            ctx.set_source_rgba(0.9, 0.4, 0.45, 0.9 * ap(t, e[21])); _ellipse(ctx, 10, 8, 30 * sh, 14 * sh); ctx.fill()
            ctx.set_source_rgba(0.7, 0.3, 0.5, 0.9 * ap(t, e[21])); _ellipse(ctx, -24, 10, 18 * sh, 10 * sh); ctx.fill()
            if fat > 0:
                glow(ctx, 0, 0, 90, GOLD, 0.5 * fat)
                ctx.set_source_rgba(*rgb(GOLD, 0.7 * fat))
                for (fx, fy) in ((-50, -8), (40, -14), (-10, 22), (55, 10), (-60, 12)): ctx.arc(fx, fy, 10, 0, 2 * math.pi); ctx.fill()
            ctx.restore()
            if t > e[22] and t < s[8]: tag(ctx, 800, 640, "ÓRGANOS MÁS PEQUEÑOS", CORAL, ap(t, e[22]))
            if t > s[8]: tag(ctx, 800, 640, "COMBUSTIBLE: GRASA", GOLD, ap(t, s[8]))
        faded(ctx, aF, d)
    teaser(ctx, t, T, s[9] + 0.3, "#1", col=GOLD)

# ------------------------------------------------------------------ #1 charrán ártico
def scene_charran(ctx, t, T, st, e):
    s = times(e, "charran")
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    aA = win(t, 0, s[2])
    if aA > 0:
        def d():
            crown(ctx, 540, 600, 0.9 * pop(t, 1.6), ap(t, 1.6))
            arctic_tern(ctx, 540 + 60 * math.sin(T * 0.9), 950 + 40 * math.sin(T * 1.4), 1.7 * pop(t, 0.5), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#1", GOLD)
    aB = win(t, s[2], s[3])
    if aB > 0:
        def d():
            tilt = 0.0
            scale_balance(ctx, 540, 820, tilt)
            (lx, ly), (rx, ry) = pans(540, 820, tilt)
            arctic_tern(ctx, lx + 10, ly - 30, 0.55, T, fly=0)
            choco_bar(ctx, rx, ry - 50, 0.55, a=ap(t, e[4]))
            big_text(ctx, "100 g", 720, 120, ICE, ap(t, e[3]))
        faded(ctx, aB, d)
        tag(ctx, 540, 1290, "COMO UNA BARRA DE CHOCOLATE", GOLD, win(t, e[4], s[3]))
    aC = win(t, s[3], s[5])
    if aC > 0:
        def d():
            proj = mapview(ctx, -10, 0, 1.0 + 0.05 * clamp((t - s[3]) / 8), border=GOLD)
            ll = [(-22, 72), (-25, 45), (-20, 15), (-5, -15), (10, -40), (0, -62), (-40, -70), (-55, -55), (-40, -30), (-35, 0), (-45, 30), (-30, 60), (-22, 72)]
            pts = [proj(*p) for p in ll]
            k = clamp((t - e[7]) / (s[5] - e[7] - 0.2))
            (hx, hy), ang = route(ctx, pts, k, GOLD)
            map_pin(ctx, *pts[0], ICE, label="ÁRTICO", a=ap(t, e[8] - 0.2))
            ax, ay = proj(-25, -72); map_pin(ctx, ax, ay, ICE, label="ANTÁRTIDA", a=ap(t, e[9] - 0.2))
            if k > 0: arctic_tern(ctx, hx, hy, 0.2, T, ang=ang, flip=False)
            if t > s[4]: counter(ctx, 70900 * eout(clamp((t - e[12] + 0.2) / 1.5)), kfmt, 1290, GOLD, ap(t, e[12] - 0.3), size=100, sub="CADA AÑO")
        faded(ctx, aC, d)
    aD = win(t, s[5], s[6])
    if aD > 0:
        def d():
            crown(ctx, 540, 600, 0.8, 1)
            arctic_tern(ctx, 540, 830, 1.0, T)
            trophy_icon(ctx, 540, 1170, 0.8 * pop(t, s[5]), a=1)
        faded(ctx, aD, d)
        tag(ctx, 540, 1330, "LA MIGRACIÓN MÁS LARGA DEL MUNDO", GOLD, aD)
    aE = win(t, s[6], s[8])
    if aE > 0:
        def d():
            yrs = int(30 * eout(clamp((t - e[18] + 0.3) / 1.2)))
            big_text(ctx, "%d AÑOS" % yrs, 740, 120, ICE, ap(t, e[18] - 0.3))
            arctic_tern(ctx, 540, 960, 0.8, T)
            if t > s[7]:
                kk = clamp((t - e[21] + 0.3) / 1.4)
                v = 2.4 * eout(kk)
                big_text(ctx, ("%.1f" % v).replace(".", ",") + " MILLONES", 1220, 100, GOLD, ap(t, s[7]))
                small_text(ctx, "DE KM EN SU VIDA", 1290, 40, GOLD, ap(t, e[22]))
        faded(ctx, aE, d)
    aF = win(t, s[8], s[9])
    if aF > 0:
        def d():
            stars(ctx, T, n=70)
            ex, ey, mx, my = 260, 1080, 830, 640
            globe(ctx, ex, ey, 140, T, spin=T * 20)
            moon_ball(ctx, mx, my, 70, a=ap(t, e[24] - 0.3))
            loops = 3 * clamp((t - e[25] + 0.4) / (s[9] - e[25]))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(3):
                kk = clamp(loops - i)
                if kk <= 0: continue
                off = (i - 1) * 40
                ctx.set_source_rgba(*rgb(GOLD, 0.85)); ctx.set_line_width(6)
                ctx.move_to(ex + 120, ey - 60 + off)
                n = 40
                for j in range(1, int(n * kk) + 1):
                    q = j / n
                    if q < 0.5: xx, yy = lerp(ex + 120, mx - 50, q * 2), lerp(ey - 60, my + 20, q * 2) - 120 * math.sin(q * 2 * math.pi) + off
                    else: xx, yy = lerp(mx - 50, ex + 120, (q - 0.5) * 2), lerp(my + 20, ey - 60, (q - 0.5) * 2) + 120 * math.sin((q - 0.5) * 2 * math.pi) + off
                    ctx.line_to(xx, yy)
                ctx.stroke()
            big_text(ctx, "×%d" % max(1, min(3, int(loops + 0.999))) if loops > 0 else "", 620, 140, GOLD, ap(t, e[26] - 0.2), x=420)
        faded(ctx, aF, d)
        tag(ctx, 540, 1300, "IDA Y VUELTA A LA LUNA", ICE, win(t, e[24], s[9]) * aF)
    aG = win(t, s[9], 99)
    if aG > 0:
        def d():
            globe(ctx, 540, 900, 250, T, spin=T * 15)
            pulse = 0.8 + 0.2 * math.sin(T * 3)
            k = (math.sin(T * 1.2) + 1) / 2
            glow(ctx, 540, 610, 200, GOLD, 0.6 * pulse * (0.4 + 0.6 * k)); sun_icon(ctx, 540, 560, 50, T, a=0.4 + 0.6 * k)
            glow(ctx, 540, 1190, 200, GOLD, 0.6 * pulse * (1 - 0.6 * k)); sun_icon(ctx, 540, 1240, 50, T, a=1 - 0.6 * k)
            ang = T * 0.9
            arctic_tern(ctx, 540 + 330 * math.cos(ang), 900 + 330 * math.sin(ang), 0.35, T, ang=ang + math.pi / 2)
        faded(ctx, aG, d)
        tag(ctx, 540, 1350, "MÁS LUZ DEL SOL QUE NADIE", GOLD, ap(t, e[30]) * aG)

def build(EV):
    return [
        ("hook", BG((24, 34, 64), (6, 8, 20), CYAN, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("monarca", BG((60, 34, 20), (14, 8, 6), ORANGE, 2), lambda ctx, t, T, st: scene_monarca(ctx, t, T, st, EV["monarca"])),
        ("ballena", BG((14, 40, 76), (2, 8, 20), BLUE, 3), lambda ctx, t, T, st: scene_ballena(ctx, t, T, st, EV["ballena"])),
        ("tortuga", BG((10, 54, 60), (2, 12, 16), TEAL, 4), lambda ctx, t, T, st: scene_tortuga(ctx, t, T, st, EV["tortuga"])),
        ("aguja", BG((56, 44, 28), (14, 10, 8), SAND, 5), lambda ctx, t, T, st: scene_aguja(ctx, t, T, st, EV["aguja"])),
        ("charran", BG((30, 40, 70), (8, 10, 20), GOLD, 6), lambda ctx, t, T, st: scene_charran(ctx, t, T, st, EV["charran"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][SENT["outro"][1]])),
    ]
