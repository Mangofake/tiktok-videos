"""Episode 22: 5 datos increíbles sobre el flamenco (color, tobillo, come al revés, una pata, lago Natron). Style neon."""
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
PINK = (250, 130, 160)
CORAL = (255, 120, 100)
CYAN = (120, 220, 255)
GREEN = (120, 220, 150)
RED = (235, 70, 60)
WHITE = (255, 255, 255)
N = 5
GROUND = 1230

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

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

def pal_mix(p1, p2, k):
    return {key: mix(p1[key], p2[key], k) for key in p1}

def teaser(ctx, t, T, t0, txt, col=GOLD, y=820):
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

def crossed(ctx, x, y, r, a, col=CORAL):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(x - r * 0.7, y + r * 0.7); ctx.line_to(x + r * 0.7, y - r * 0.7); ctx.stroke()

def check(ctx, x, y, s, a, col=GREEN):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(16 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 40 * s, y); ctx.line_to(x - 10 * s, y + 30 * s); ctx.line_to(x + 45 * s, y - 35 * s); ctx.stroke()

def ring(ctx, x, y, r, T, col, a):
    if a <= 0: return
    glow(ctx, x, y, r * 2.2, col, 0.5 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(7)
    ctx.new_path(); ctx.arc(x, y, r * (1 + 0.08 * math.sin(T * 6)), 0, 2 * math.pi); ctx.stroke()

def arrow(ctx, x0, y0, x1, y1, col, a, w=8):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.move_to(x1, y1); ctx.line_to(x1 - 30 * math.cos(ang - 0.5), y1 - 30 * math.sin(ang - 0.5))
    ctx.line_to(x1 - 30 * math.cos(ang + 0.5), y1 - 30 * math.sin(ang + 0.5)); ctx.close_path(); ctx.fill()

def follow_pill(ctx, t, t0, t1, T):
    a = win(t, t0, t1)
    if a <= 0: return
    s = pop(t, t0)
    ctx.save(); ctx.translate(W / 2, 540); ctx.scale(s, s)
    font(ctx, 52, True); txt = "+ SÍGUEME"; w = tw(ctx, txt) + 80
    glow(ctx, 0, 0, 300, PINK, 0.5 * a * (0.8 + 0.2 * math.sin(T * 6)))
    ctx.set_source_rgba(*rgb((236, 60, 110), a)); rrect(ctx, -w / 2, -50, w, 100, 50); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 18); ctx.show_text(txt)
    ctx.restore()

def shrimp(ctx, x, y, s, T, a=1.0, col=(240, 110, 90)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(6):
        ang = -0.3 - i * 0.42; r = 34
        sx, sy = r * math.cos(ang) - 10, -r * math.sin(ang) * 0.9
        ctx.set_source_rgba(*rgb(mul(col, 1.0 - 0.05 * i), a)); ctx.arc(sx, sy, 20 - i * 2.2, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 30, -2, 26, 18); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.8), a)); ctx.set_line_width(3)
    for k in range(2): ctx.move_to(50, -8); ctx.curve_to(80, -40 - k * 10, 110, -30, 120 + 5 * math.sin(T * 6 + k), -20 - k * 14); ctx.stroke()
    ctx.set_source_rgba(0.05, 0.05, 0.05, a); ctx.arc(40, -8, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def algae(ctx, x, y, r, T, a=1.0, col=(90, 200, 120), seed=0):
    if a <= 0: return
    glow(ctx, x, y, r * 2.2, col, 0.25 * a)
    ctx.set_source_rgba(*rgb(col, 0.85 * a)); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.arc(x - r * 0.3, y - r * 0.3, r * 0.3, 0, 2 * math.pi); ctx.fill()

def pigments(ctx, x, y, T, a, n=14, R=160):
    if a <= 0: return
    for i in range(n):
        ang = i / n * 2 * math.pi + T * 0.8; rr = R * (0.6 + 0.4 * math.sin(T * 2 + i))
        glow(ctx, x + rr * math.cos(ang), y + rr * math.sin(ang), 26, (255, 80, 110), 0.7 * a)

def night(ctx, T, a=1.0):
    r = random.Random(8)
    for i in range(70):
        x, y = r.uniform(0, W), r.uniform(430, 1150)
        ctx.set_source_rgba(1, 1, 1, a * (0.3 + 0.3 * math.sin(T * 2 + i))); ctx.arc(x, y, r.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()
    glow(ctx, 860, 560, 200, (200, 220, 255), 0.35 * a)
    ctx.set_source_rgba(0.95, 0.96, 1, a); ctx.arc(860, 560, 60, 0, 2 * math.pi); ctx.fill()

def zzz(ctx, x, y, T, a):
    if a <= 0: return
    for k in range(3):
        ph = (T * 0.6 + k / 3) % 1
        font(ctx, 40 + 20 * k, True); ctx.set_source_rgba(1, 1, 1, a * (1 - ph))
        ctx.move_to(x + 40 * ph + 30 * k, y - 120 * ph - 40 * k); ctx.show_text("z")

def leg_diagram(ctx, x, y, s, a, kind, T, hi=0.0):
    """Stick leg: kind 'human' (on tiptoe) or 'flamingo'. Coloured joints: hip white, knee cyan, ankle gold."""
    if a <= 0: return
    if kind == "human":
        pts = [(0, -520), (10, -290), (-10, -80), (30, -10), (90, 0)]
    else:
        pts = [(0, -520), (20, -440), (-40, -250), (-10, 0), (60, 0)]
    pts = [(x + px * s, y + py * s) for px, py in pts]
    col = (232, 186, 150) if kind == "human" else (240, 120, 140)
    if kind == "flamingo":   # feathered body hides the thigh + knee
        ctx.set_source_rgba(*rgb((246, 128, 150), 0.35 * a)); _ellipse(ctx, x + 10 * s, y - 480 * s, 120 * s, 70 * s); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(22 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.stroke()
    for (px, py), c, r in ((pts[0], WHITE, 14), (pts[1], CYAN, 18), (pts[2], GOLD, 18)):
        glow(ctx, px, py, 60 * s * (1 + hi), c, 0.6 * a)
        ctx.set_source_rgba(*rgb(c, a)); ctx.arc(px, py, r * s * (1 + 0.2 * hi * math.sin(T * 6)), 0, 2 * math.pi); ctx.fill()

def comb(ctx, cx, cy, w, h, T, a, k_in):
    """Bill cross-section: comb of lamellae; water passes, food stays."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb((250, 226, 220), 0.95 * a)); rrect(ctx, cx - w / 2, cy - h / 2 - 40, w, 40, 20); ctx.fill()
    ctx.set_source_rgba(*rgb((250, 226, 220), 0.9 * a)); ctx.set_line_width(8)
    n = 16
    for i in range(n):
        xx = cx - w / 2 + 20 + i * (w - 40) / (n - 1)
        ctx.move_to(xx, cy - h / 2); ctx.line_to(xx, cy + h / 2); ctx.stroke()
    r = random.Random(3)
    for i in range(26):   # water drops pass through to below
        ph = (T * 0.5 + r.random()) % 1
        xx = cx - w / 2 + r.random() * w; yy = cy - h / 2 - 120 + ph * (h + 260)
        ctx.set_source_rgba(0.6, 0.85, 1, 0.8 * a * (1 - ph)); ctx.arc(xx, yy, 7, 0, 2 * math.pi); ctx.fill()
    for i in range(7):    # food piles up on top
        xx = cx - w / 2 + 50 + i * (w - 100) / 6; yy = cy - h / 2 - 90 + 50 * clamp(k_in * 1.5 - i * 0.08)
        shrimp(ctx, xx, yy, 0.35, T + i, a=a)

def ph_bar(ctx, x, y, w, k, a):
    if a <= 0: return
    g = cairo.LinearGradient(x, 0, x + w, 0)
    for st, c in ((0, (230, 60, 60)), (0.3, (240, 200, 70)), (0.5, (110, 210, 110)), (0.75, (70, 140, 230)), (1, (130, 60, 200))):
        g.add_color_stop_rgba(st, *rgb(c, a))
    ctx.set_source(g); rrect(ctx, x, y, w, 40, 20); ctx.fill()
    font(ctx, 28, True); ctx.set_source_rgba(1, 1, 1, 0.8 * a)
    for v in (0, 7, 14):
        s = str(v); ctx.move_to(x + w * v / 14 - tw(ctx, s) / 2, y + 80); ctx.show_text(s)
    px = x + w * 10.5 / 14 * clamp(k)
    glow(ctx, px, y + 20, 70, GOLD, 0.6 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(px, y - 10); ctx.line_to(px - 18, y - 40); ctx.line_to(px + 18, y - 40); ctx.close_path(); ctx.fill()

def island(ctx, x, y, w, a, T, chicks=4):
    if a <= 0: return
    ctx.set_source_rgba(*rgb((210, 200, 180), a)); _ellipse(ctx, x, y, w / 2, 34); ctx.fill()
    for i in range(chicks):
        cx = x - w / 2 + 70 + i * (w - 140) / max(1, chicks - 1)
        ctx.set_source_rgba(*rgb((150, 130, 110), a)); _ellipse(ctx, cx, y - 14, 40, 18); ctx.fill()
        flamingo(ctx, cx, y - 20, 0.16, T + i, a=a, pal=FLAMINGO_CHICK, bill_bend=0, legs=0.5, flip=i % 2 == 1)

STONE = dict(FLAMINGO_CHICK, body=(150, 146, 140), body_hi=(196, 192, 184), wing=(130, 126, 120), neck=(170, 166, 160),
             leg=(140, 136, 130), leg_d=(110, 106, 100), bill=(160, 156, 150), black=(100, 96, 92), eye=(90, 90, 90))

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=850)
    aA = win(t, 0, e[1])
    if aA > 0:
        def d():
            z = lerp(0.9, 1.1, clamp(t / 3))
            ctx.save(); zoom(ctx, 540, 900, z)
            k = ap(t, 1.6, 1.0)
            flamingo(ctx, 360, GROUND, 0.42, T, pal=FLAMINGO_CHICK, bill_bend=0, legs=0.6)
            glow(ctx, 700, 850, 380, PINK, 0.4 * k)
            flamingo(ctx, 680, GROUND, 0.95, T, a=k, one_leg=0.0)
            ctx.restore()
            tag(ctx, 360, 1300, "GRIS", (190, 190, 200), ap(t, 0.6))
            tag(ctx, 700, 1300, "¿ROSADO?", PINK, ap(t, 2.0))
        faded(ctx, aA, d)
    aB = win(t, e[1], e[3])
    if aB > 0:
        def d():
            z = 1.15 + 0.04 * (t - e[1])
            ctx.save(); zoom(ctx, 520, 1150, z)
            j = flamingo(ctx, 540, GROUND - 40, 0.8, T, walk=0.6)
            ctx.restore()
            ax, ay = j["ankle"]; ax = 520 + (ax - 520) * z; ay = 1150 + (ay - 1150) * z
            ring(ctx, ax, ay, 46, T, GOLD, ap(t, e[2]))
            tag(ctx, ax + 210, ay - 70, "¿RODILLA?", GOLD, ap(t, e[2]))
            crossed(ctx, ax + 210, ay + 40, 44, ap(t, e[2] + 0.6))
        faded(ctx, aB, d)
    aC = ap(t, e[3])
    if aC > 0:
        def d():
            lake(ctx, 1150, T, red=0.8, crust=0.6)
            glow(ctx, 540, 1100, 500, RED, 0.35)
            teaser(ctx, t, T, e[3], "#5", RED, y=800)
            tag(ctx, 540, 1180, "EXTREMO", RED, ap(t, e[4]))
        faded(ctx, aC, d)

# ------------------------------------------------------------------ dato1: color
def scene_dato1(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 0, N, PINK)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            lake(ctx, GROUND - 20, T)
            flamingo(ctx, lerp(260, 560, clamp(t / 3.5)), GROUND, 0.9, T, walk=1.0)
            faded(ctx, 1 - ap(t, 1.6), lambda: big_number(ctx, t, 0.1, "#1", PINK, y=700))
            label(ctx, t, e[1], "EL COLOR", col=PINK)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[5])
    if a1 > 0:
        def d():
            ctx.save(); zoom(ctx, 540, 1000, lerp(1.0, 1.15, clamp((t - e[2]) / 3)))
            ctx.set_source_rgba(0.75, 0.68, 0.6, 0.5); _ellipse(ctx, 540, GROUND + 10, 260, 40); ctx.fill()
            flamingo(ctx, 520, GROUND, 0.75, T, pal=FLAMINGO_CHICK, bill_bend=0, legs=0.55)
            ctx.restore()
            label(ctx, t, e[3], "POLLITO: GRIS", col=(200, 200, 210))
        faded(ctx, a1, d)
    a2 = win(t, e[5], e[10])
    if a2 > 0:
        def d():
            lake(ctx, 1050, T, col=(30, 90, 120))
            flamingo(ctx, 330, 1150, 0.75, T, feed=1.0)
            r = random.Random(2)
            for i in range(10):
                bx = 560 + r.uniform(0, 420) - 60 * ((T * 0.3 + i * 0.1) % 1); by = 1120 + r.uniform(0, 180)
                if i % 2: algae(ctx, bx, by, 16, T, a=ap(t, e[7]))
                else: shrimp(ctx, bx, by, 0.6, T + i, a=ap(t, e[7]))
            pigments(ctx, 760, 760, T, ap(t, e[9]), R=140)
            if t >= e[9]: big_text(ctx, "CAROTENOIDES", 790, 76, (255, 90, 120), ap(t, e[9]))
            tag(ctx, 760, 620, "ALGAS + CAMARONES", GREEN, ap(t, e[7]) * (1 - ap(t, e[9])))
        faded(ctx, a2, d)
    a3 = win(t, e[10], e[13])
    if a3 > 0:
        def d():
            k = clamp((t - e[10]) / 3.5)
            glow(ctx, 540, 850, 420, PINK, 0.5 * k)
            flamingo(ctx, 520, GROUND, 1.0, T, pal=pal_mix(FLAMINGO_PALE, FLAMINGO, k), one_leg=1.0)
            pigments(ctx, 540, 820, T, 1 - k, R=220)
            label(ctx, t, e[12], "TINTE NATURAL", col=PINK)
        faded(ctx, a3, d)
    a4 = win(t, e[13], e[15])
    if a4 > 0:
        def d():
            k = clamp((t - e[13]) / 2.5)
            for i, (pal, sc, bend, lg) in enumerate(((FLAMINGO_CHICK, 0.42, 0, 0.55), (pal_mix(FLAMINGO_CHICK, FLAMINGO, 0.45), 0.62, 0.6, 0.8), (FLAMINGO, 0.75, 1, 1))):
                kk = ap(t, e[13] + i * 0.5)
                flamingo(ctx, 200 + i * 330, GROUND - 40, sc, T + i, a=kk, pal=pal, bill_bend=bend, legs=lg)
            ctx.set_source_rgba(1, 1, 1, 0.2); rrect(ctx, 140, 1260, 800, 18, 9); ctx.fill()
            ctx.set_source_rgba(*rgb(PINK)); rrect(ctx, 140, 1260, max(18, 800 * k), 18, 9); ctx.fill()
            big_text(ctx, "3 AÑOS", 650, 120, PINK, ap(t, e[13]))
        faded(ctx, a4, d)
    a5 = win(t, e[15], e[18])
    if a5 > 0:
        def d():
            k = clamp((t - e[16]) / 2.5)
            flamingo(ctx, 600, GROUND, 1.0, T, pal=pal_mix(FLAMINGO, FLAMINGO_PALE, k))
            shrimp(ctx, 250, 760, 1.4, T)
            crossed(ctx, 250, 760, 110, ap(t, e[15] + 0.4))
        faded(ctx, a5, d)
    a6 = ap(t, e[18])
    if a6 > 0:
        def d():
            lake(ctx, GROUND - 20, T)
            flamingo(ctx, lerp(300, 620, clamp((t - e[18]) / 3.5)), GROUND, 0.9, T, walk=1.0)
            follow_pill(ctx, t, e[18], 99, T)
        faded(ctx, a6, d)

# ------------------------------------------------------------------ dato2: tobillo
def scene_dato2(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 1, N, GOLD)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            flamingo(ctx, 540, GROUND, 0.95, T, look=math.sin(T))
            faded(ctx, 1 - ap(t, 1.6), lambda: big_number(ctx, t, 0.1, "#2", GOLD, y=700))
            label(ctx, t, e[1], "LA RODILLA AL REVÉS", col=GOLD)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[8])
    if a1 > 0:
        def d():
            z = 1.5
            ctx.save(); zoom(ctx, 540, 1100, z)
            j = flamingo(ctx, 560, GROUND - 20, 0.7, T, walk=0.7 if t < e[5] else 0.0)
            ctx.restore()
            ax, ay = j["ankle"]; ax = 540 + (ax - 540) * z; ay = 1100 + (ay - 1100) * z
            if t < e[5]:
                arrow(ctx, ax + 220, ay - 160, ax + 50, ay - 30, GOLD, ap(t, e[3]))
                tag(ctx, ax + 230, ay - 200, "¿RODILLA?", GOLD, ap(t, e[3]))
            else:
                ring(ctx, ax, ay, 50, T, GOLD, ap(t, e[5]))
                big_text(ctx, "TOBILLO", 640, 110, GOLD, ap(t, e[7]))
                check(ctx, ax + 160, ay, 1.4, ap(t, e[7] + 0.3))
        faded(ctx, a1, d)
    a2 = win(t, e[8], e[11])
    if a2 > 0:
        def d():
            j = flamingo(ctx, 540, GROUND, 1.05, T, a=0.55)
            kx, ky = j["knee"]
            ring(ctx, kx, ky, 40, T, CYAN, ap(t, e[8]))
            ring(ctx, *j["ankle"], 34, T, GOLD, 0.8)
            tag(ctx, kx - 220, ky - 40, "RODILLA REAL", CYAN, ap(t, e[9]))
            tag(ctx, j["ankle"][0] - 190, j["ankle"][1], "TOBILLO", GOLD, ap(t, e[8] + 0.4))
            label(ctx, t, e[10], "ESCONDIDA BAJO LAS PLUMAS", col=CYAN)
        faded(ctx, a2, d)
    a3 = win(t, e[11], e[14])
    if a3 > 0:
        def d():
            k = ap(t, e[12], 0.8)
            flamingo(ctx, 420, GROUND, 1.0, T)
            # 1.5 m bar next to the bird
            top = GROUND - 690
            ctx.set_source_rgba(*rgb(GOLD, k)); ctx.set_line_width(6)
            ctx.move_to(160, GROUND); ctx.line_to(160, lerp(GROUND, top, k)); ctx.stroke()
            for yy in (GROUND, lerp(GROUND, top, k)): ctx.move_to(140, yy); ctx.line_to(180, yy); ctx.stroke()
            big_text(ctx, "1,5 m", top - 30, 90, GOLD, k, x=200)
            if t >= e[13]:
                glow(ctx, 420, GROUND - 170, 300, PINK, 0.4 * ap(t, e[13]))
                tag(ctx, 420, GROUND + 70, "CASI TODO ES PATA", PINK, ap(t, e[13]))
        faded(ctx, a3, d)
    a4 = win(t, e[14], e[20])
    if a4 > 0:
        def d():
            hi = ap(t, e[17])
            leg_diagram(ctx, 320, GROUND, 1.25, ap(t, e[14]), "human", T, hi)
            leg_diagram(ctx, 760, GROUND, 1.25, ap(t, e[14] + 0.3), "flamingo", T, hi)
            tag(ctx, 320, GROUND + 70, "TÚ, DE PUNTILLAS", (232, 186, 150), ap(t, e[15]))
            tag(ctx, 760, GROUND + 70, "FLAMENCO", PINK, ap(t, e[16]))
            if t >= e[17]:
                font(ctx, 40, True); ctx.set_source_rgba(*rgb(CYAN, hi)); ctx.move_to(450, 560); ctx.show_text("RODILLA")
                ctx.set_source_rgba(*rgb(GOLD, hi)); ctx.move_to(450, 1040); ctx.show_text("TOBILLO")
        faded(ctx, a4, d)
    a5 = ap(t, e[20])
    if a5 > 0:
        def d():
            lake(ctx, GROUND - 30, T)
            flamingo(ctx, 420, GROUND, 0.95, T, feed=ap(t, e[21], 1.2))
            tag(ctx, 540, 600, "¿CÓMO COME?", CYAN, ap(t, e[21]))
        faded(ctx, a5, d)

# ------------------------------------------------------------------ dato3: come al revés
def scene_dato3(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 2, N, CYAN)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            lake(ctx, GROUND - 30, T)
            flamingo(ctx, 400, GROUND, 0.95, T, feed=1.0)
            faded(ctx, 1 - ap(t, 1.6), lambda: big_number(ctx, t, 0.1, "#3", CYAN, y=700))
            label(ctx, t, e[1], "COME CABEZA ABAJO", col=CYAN)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[5])
    if a1 > 0:
        def d():
            z = lerp(1.6, 1.9, clamp((t - e[2]) / 4))
            ctx.save(); zoom(ctx, 640, 1180, z)
            lake(ctx, GROUND - 30, T)
            j = flamingo(ctx, 420, GROUND, 0.95, T, feed=1.0)
            ctx.restore()
            tag(ctx, 540, 640, "CABEZA AL REVÉS", CYAN, ap(t, e[3]))
            tag(ctx, 540, 1330, "PICO HACIA LAS PATAS", GOLD, ap(t, e[4]))
        faded(ctx, a1, d)
    a2 = win(t, e[5], e[11])
    if a2 > 0:
        def d():
            lake(ctx, 1050, T, col=(30, 90, 130))
            ctx.save(); zoom(ctx, 460, 1040, 1.8)
            flamingo(ctx, 400, 1035, 0.8, T, feed=1.0, pump=1.0)
            ctx.restore()
            ph = math.sin(T * 2 * math.pi * 4 / 1.0) if t >= e[7] else math.sin(T * 6)
            big_text(ctx, "4", 760, 200, CYAN, ap(t, e[7]), x=880)
            font(ctx, 34, True); ctx.set_source_rgba(1, 1, 1, ap(t, e[7]))
            s = "VECES/SEG"; ctx.move_to(880 - tw(ctx, s) / 2, 810); ctx.show_text(s)
            arrow(ctx, 200, 620 + 30 * ph, 200, 720 + 30 * ph, CYAN, ap(t, e[9]) * (0.5 + 0.5 * ph))
            arrow(ctx, 260, 720 - 30 * ph, 260, 620 - 30 * ph, (160, 200, 255), ap(t, e[10]) * (0.5 - 0.5 * ph))
            label(ctx, t, e[6], "LENGUA = BOMBA", col=CYAN)
        faded(ctx, a2, d)
    a3 = win(t, e[11], e[17])
    if a3 > 0:
        def d():
            comb(ctx, 540, 900, 760, 200, T, ap(t, e[11]), clamp((t - e[14]) / 2.5))
            tag(ctx, 540, 1180, "LÁMINAS COMO UN PEINE", GOLD, ap(t, e[12]))
            if t >= e[14]:
                tag(ctx, 260, 1080, "AGUA SALE", CYAN, ap(t, e[14]))
                tag(ctx, 800, 620, "COMIDA SE QUEDA", PINK, ap(t, e[15]))
        faded(ctx, a3, d)
    a4 = win(t, e[17], e[20])
    if a4 > 0:
        def d():
            glow(ctx, 540, 860, 360, GREEN, 0.3)
            ctx.set_source_rgba(0.05, 0.12, 0.1, 0.9); ctx.arc(540, 860, 300, 0, 2 * math.pi); ctx.fill()
            ctx.save(); ctx.arc(540, 860, 296, 0, 2 * math.pi); ctx.clip()
            r = random.Random(5)
            for i in range(22):
                algae(ctx, 540 + r.uniform(-260, 260) + 10 * math.sin(T + i), 860 + r.uniform(-260, 260), r.uniform(16, 34), T, a=1.0, col=(90, 210, 150))
            ctx.restore()
            ctx.set_source_rgba(*rgb(GREEN)); ctx.set_line_width(10); ctx.new_path(); ctx.arc(540, 860, 300, 0, 2 * math.pi); ctx.stroke()
            ctx.set_line_width(40); ctx.move_to(750, 1070); ctx.line_to(860, 1180); ctx.stroke()
            big_text(ctx, "0,5 mm", 1290, 80, GREEN, ap(t, e[19]))
        faded(ctx, a4, d)
    a5 = win(t, e[20], e[22])
    if a5 > 0:
        def d():
            blue_whale(ctx, 560, 760, 0.85, T)
            lake(ctx, 1080, T, a=0.0)
            flamingo(ctx, 760, GROUND, 0.45, T, feed=1.0)
            tag(ctx, 540, 1300, "MISMO TRUCO: FILTRAR", CYAN, ap(t, e[20] + 0.3))
        faded(ctx, a5, d)
    teaser(ctx, t, T, e[22], "#4", GOLD)

# ------------------------------------------------------------------ dato4: una pata
def scene_dato4(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 3, N, GOLD)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            lake(ctx, GROUND - 30, T)
            flamingo(ctx, 540, GROUND, 1.0, T, one_leg=ap(t, 1.0, 1.2))
            faded(ctx, 1 - ap(t, 1.6), lambda: big_number(ctx, t, 0.1, "#4", GOLD, y=700))
            label(ctx, t, e[1], "EN UNA PATA", col=GOLD)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[5])
    if a1 > 0:
        def d():
            night(ctx, T)
            lake(ctx, GROUND - 30, T, col=(20, 50, 90))
            sl = ap(t, e[3], 1.0)
            flamingo(ctx, 520, GROUND, 1.0, T, one_leg=1.0, sleep=sl)
            zzz(ctx, 560, 820, T, sl)
        faded(ctx, a1, d)
    a2 = win(t, e[5], e[8])
    if a2 > 0:
        def d():
            big_text(ctx, "2017", 760, 220, GOLD, ap(t, e[5]))
            person_icon(ctx, 400, 1200, 1.6, (140, 180, 230), a=ap(t, e[6]))
            person_icon(ctx, 680, 1200, 1.6, (230, 160, 190), a=ap(t, e[6] + 0.2))
            tag(ctx, 540, 1290, "ESTUDIO EN EE. UU.", CYAN, ap(t, e[6]))
            tag(ctx, 540, 560, "PRUEBA RARÍSIMA", GOLD, ap(t, e[7]))
        faded(ctx, a2, d)
    a3 = win(t, e[8], e[12])
    if a3 > 0:
        def d():
            ctx.set_source_rgba(0.3, 0.3, 0.36, 1); rrect(ctx, 260, GROUND, 560, 40, 12); ctx.fill()
            k = ap(t, e[8] + 0.3, 1.2)
            flamingo(ctx, 540, GROUND, 1.0, 0.0, pal=FLAMINGO_PALE, one_leg=k, sleep=0.0)
            if t >= e[11]:
                check(ctx, 860, 760, 1.6, ap(t, e[11]))
                tag(ctx, 540, 1320, "¡SE QUEDÓ PARADO!", GREEN, ap(t, e[11]))
            else:
                tag(ctx, 540, 1320, "SIN VIDA, SIN MÚSCULOS ACTIVOS", (200, 200, 210), ap(t, e[9]))
        faded(ctx, a3, d)
    a4 = win(t, e[12], e[18])
    if a4 > 0:
        def d():
            j = flamingo(ctx, 460, GROUND, 1.0, T, one_leg=1.0, a=0.6)
            hx, hy = j["knee"]; ax, ay = j["ankle"]
            k = ap(t, e[15], 0.6)
            ctx.set_source_rgba(*rgb(GOLD, k)); ctx.set_line_width(8)
            ctx.move_to(hx - 60, hy - 20); ctx.curve_to(hx - 40, hy + 120, ax + 40, ay - 120, ax + 30, ay); ctx.stroke()
            glow(ctx, (hx + ax) / 2, (hy + ay) / 2, 200, GOLD, 0.4 * k)
            tag(ctx, 820, 900, "HAMACA", GOLD, k)
            # muscle effort meter at ~0
            ctx.set_source_rgba(1, 1, 1, 0.15 * ap(t, e[13])); rrect(ctx, 740, 620, 60, 220, 30); ctx.fill()
            ctx.set_source_rgba(*rgb(GREEN, ap(t, e[13]))); rrect(ctx, 740, 820, 60, 20, 10); ctx.fill()
            tag(ctx, 770, 580, "MÚSCULOS ≈ 0", GREEN, ap(t, e[14]))
        faded(ctx, a4, d)
    a5 = win(t, e[18], e[21])
    if a5 > 0:
        def d():
            flamingo(ctx, 540, GROUND, 1.0, T, pal=FLAMINGO_PALE)
            crossed(ctx, 540, 900, 260, ap(t, e[20]))
            tag(ctx, 540, 1320, "CON DOS PATAS: NO", CORAL, ap(t, e[18] + 0.4))
        faded(ctx, a5, d)
    a6 = ap(t, e[21])
    if a6 > 0:
        def d():
            lake(ctx, 1150, T, red=0.8, crust=0.5)
            teaser(ctx, t, T, e[21], "#5", RED)
            island(ctx, 540, 1230, 420, ap(t, e[23]), T)
        faded(ctx, a6, d)

# ------------------------------------------------------------------ dato5: lago Natron
def scene_dato5(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 4, N, RED)
    a0 = win(t, 0, e[3])
    if a0 > 0:
        def d():
            glow(ctx, 540, 1100, 600, RED, 0.35)
            lake(ctx, 1100, T, red=0.85, crust=0.6)
            for i in range(4): flamingo(ctx, 200 + i * 220, 1180 + 10 * (i % 2), 0.4, T + i, feed=float(i % 2))
            faded(ctx, 1 - ap(t, 1.4), lambda: big_number(ctx, t, 0.1, "#5", RED, y=700))
            if t > 1.4: big_text(ctx, "LAGO NATRON", 760, 100, RED, ap(t, e[1]))
            label(ctx, t, e[2], "TANZANIA, ÁFRICA", col=CORAL)
        faded(ctx, a0, d)
    a1 = win(t, e[3], e[6])
    if a1 > 0:
        def d():
            lake(ctx, 1100, T, red=0.9, crust=0.4)
            big_text(ctx, "pH 10+", 700, 150, GOLD, ap(t, e[3]))
            ph_bar(ctx, 190, 830, 700, ap(t, e[3], 1.0), 1.0)
            tag(ctx, 540, 1040, "⚠ QUEMA LA PIEL", CORAL, ap(t, e[4]))
        faded(ctx, a1, d)
    a2 = win(t, e[6], e[9])
    if a2 > 0:
        def d():
            lake(ctx, 1100, T, red=0.9, crust=0.7)
            thermometer(ctx, 230, 1000, 380, ap(t, e[6], 1.2) * 0.75)
            big_text(ctx, "60 °C", 640, 100, CORAL, ap(t, e[6]), x=280)
            if t >= e[8]:
                flamingo(ctx, 690, 1150, 0.7, 0.0, pal=STONE, sleep=1.0, one_leg=1.0, a=ap(t, e[8]))
                tag(ctx, 690, 1280, "COMO DE PIEDRA", (200, 196, 190), ap(t, e[8]))
        faded(ctx, a2, d)
    a3 = win(t, e[9], e[13])
    if a3 > 0:
        def d():
            z = lerp(1.0, 1.12, clamp((t - e[9]) / 5))
            ctx.save(); zoom(ctx, 540, 1100, z)
            lake(ctx, 1000, T, red=0.85, crust=0.5)
            flamingo_crowd(ctx, 1090, T, n=8, s=0.24, seed=3)
            flamingo_crowd(ctx, 1230, T, n=7, s=0.32, seed=9)
            ctx.restore()
            big_text(ctx, "75 %", 760, 230, GOLD, ap(t, e[10]))
            label(ctx, t, e[11], "DE LOS FLAMENCOS ENANOS", col=PINK)
        faded(ctx, a3, d)
    a4 = win(t, e[13], e[16])
    if a4 > 0:
        def d():
            ctx.save(); zoom(ctx, 540, 1215, 1.6)
            lake(ctx, 1160, T, red=0.9)
            j = flamingo(ctx, 540, 1215, 0.6, T)
            ctx.restore()
            k = ap(t, e[14])
            glow(ctx, 530, 1060, 240, GREEN, 0.45 * k)
            ctx.set_source_rgba(*rgb(GREEN, 0.8 * k)); ctx.set_line_width(6)
            ctx.new_path(); _ellipse(ctx, 530, 1065, 110, 180); ctx.stroke()
            tag(ctx, 540, 640, "PIEL GRUESA", GREEN, k)
        faded(ctx, a4, d)
    a5 = win(t, e[16], e[21])
    if a5 > 0:
        def d():
            lake(ctx, 820, T, red=0.85, crust=0.3)
            ctx.set_source_rgba(0.22, 0.17, 0.12, 1); ctx.rectangle(0, 1240, W, 200); ctx.fill()
            for i in range(3): lion_eyes(ctx, 240 + i * 300, 1320, T + i, ap(t, e[16]))
            island(ctx, 540, 1000, 520, ap(t, e[19]), T)
            crossed(ctx, 540, 1160, 60, ap(t, e[17]))
            tag(ctx, 540, 620, "FOSO PROTECTOR", RED, ap(t, e[19]))
        faded(ctx, a5, d)
    a6 = win(t, e[21], e[25])
    if a6 > 0:
        def d():
            ctx.set_source_rgba(0.75, 0.68, 0.6, 0.6); _ellipse(ctx, 540, GROUND + 10, 380, 50); ctx.fill()
            j = flamingo(ctx, 360, GROUND, 0.95, T, look=1.2)
            flamingo(ctx, 720, GROUND, 0.42, T, pal=FLAMINGO_CHICK, bill_bend=0, legs=0.5, flip=True)
            k = ap(t, e[23])
            for i in range(4):
                ph = (T * 0.8 + i / 4) % 1
                drop(ctx, lerp(j["head"][0] + 80, 640, ph), lerp(j["head"][1] + 40, 1080, ph) - 60 * math.sin(ph * math.pi), 0.22, RED, a=k * (1 - ph * 0.5))
            tag(ctx, 540, 600, "LECHE ROJA", RED, k)
        faded(ctx, a6, d)
    a7 = ap(t, e[25])
    if a7 > 0:
        def d():
            k = clamp((t - e[25]) / 2.2)
            glow(ctx, 540, 850, 420, PINK, 0.4 * (1 - k))
            flamingo(ctx, 540, GROUND, 1.05, T, pal=pal_mix(FLAMINGO, FLAMINGO_PALE, k))
            tag(ctx, 540, 1320, "CASI BLANCOS", (230, 230, 236), ap(t, e[27]))
        faded(ctx, a7, d)

def build(EV):
    return [
        ("hook", BG((50, 24, 50), (10, 6, 16), PINK, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((56, 26, 56), (12, 6, 18), PINK, 2), lambda ctx, t, T, st: scene_dato1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((40, 30, 60), (8, 8, 20), GOLD, 3), lambda ctx, t, T, st: scene_dato2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((14, 46, 70), (2, 10, 20), CYAN, 4), lambda ctx, t, T, st: scene_dato3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((30, 30, 66), (6, 6, 20), GOLD, 5), lambda ctx, t, T, st: scene_dato4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((70, 24, 30), (16, 6, 8), RED, 6), lambda ctx, t, T, st: scene_dato5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][SENT["outro"][1]])),
    ]
