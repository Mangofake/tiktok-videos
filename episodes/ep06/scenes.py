"""Episode 6: 5 datos increíbles sobre el pangolín (single-animal deep dive, little-known animal)."""
from render_lib import *
from render_lib import _ellipse, _pg_scale

GOLD = (240, 190, 90)
SAND = (232, 176, 110)
LEAF = (130, 210, 120)
PINK = (236, 112, 132)
RED = (255, 110, 100)
N = 5

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def number_in(ctx, t, txt, col, t0=0.1, t1=1.6):
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=720))

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def ring(ctx, x, y, r, col, a, w=8):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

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

def cross(ctx, x, y, r, a, col=RED):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r, y - r); ctx.line_to(x + r, y + r); ctx.move_to(x + r, y - r); ctx.line_to(x - r, y + r); ctx.stroke()

def soil(ctx, y, T, a=1.0):
    if a <= 0: return
    g = cairo.LinearGradient(0, y, 0, y + 300)
    g.add_color_stop_rgba(0, 0.36, 0.25, 0.15, a); g.add_color_stop_rgba(1, 0.12, 0.08, 0.05, 0)
    ctx.set_source(g); ctx.rectangle(0, y, W, 300); ctx.fill()
    ctx.set_source_rgba(0.55, 0.42, 0.24, 0.8 * a); ctx.set_line_width(4); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    r = random.Random(3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(26):
        x = r.uniform(0, W); h = r.uniform(18, 46); sw = 6 * math.sin(T * 1.5 + i)
        ctx.set_source_rgba(0.45, 0.62, 0.3, 0.7 * a); ctx.set_line_width(4)
        for d in (-8, 0, 8):
            ctx.move_to(x, y + 2); ctx.line_to(x + d + sw, y - h); ctx.stroke()

def savanna(ctx, T, st, moon=0.6):
    st["bg"].draw(ctx, T, glow_y=950)
    stars(ctx, T, n=50)
    if moon > 0:
        glow(ctx, 860, 560, 200, (255, 230, 170), 0.25 * moon)
        ctx.set_source_rgba(1, 0.95, 0.8, 0.7 * moon); ctx.arc(860, 560, 46, 0, 2 * math.pi); ctx.fill()

def pinecone(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    pal = dict(PANGO); pal["scale"] = (150, 96, 56); pal["hi"] = (196, 140, 86)
    ctx.save(); _ellipse(ctx, 0, 0, 70, 110); ctx.clip()
    ctx.set_source_rgba(*rgb((110, 70, 40), a)); ctx.paint()
    for row in range(8):
        for k in range(4):
            _pg_scale(ctx, -45 + k * 30 + (row % 2) * 15, -95 + row * 27, 20, -math.pi / 2, pal, a)
    ctx.restore()
    ctx.set_source_rgba(*rgb((90, 150, 70), a)); ctx.set_line_width(8)
    for d in (-24, 0, 24):
        ctx.move_to(0, -104); ctx.line_to(d, -150); ctx.stroke()
    ctx.restore()

def teaser(ctx, t, T, t0, txt, col=GOLD, y=780):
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

def nail_icon(ctx, x, y, s, a=1.0):
    """Fingertip with a nail, pointing up."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb((240, 196, 166), a)); rrect(ctx, -70, -150, 140, 300, 70); ctx.fill()
    g = cairo.LinearGradient(-50, -130, 50, -10); g.add_color_stop_rgba(0, 1, 0.92, 0.9, a); g.add_color_stop_rgba(1, 0.94, 0.74, 0.74, a)
    ctx.set_source(g); rrect(ctx, -50, -132, 100, 120, 44); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.set_line_width(5); ctx.move_to(-40, -118); ctx.curve_to(-20, -130, 20, -130, 40, -118); ctx.stroke()
    ctx.restore()

def warn(ctx, x, y, s, a, T):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (1 + 0.05 * math.sin(T * 6)), s * (1 + 0.05 * math.sin(T * 6)))
    glow(ctx, 0, 0, 180, RED, 0.4 * a)
    ctx.set_source_rgba(*rgb(RED, a)); ctx.move_to(0, -100); ctx.line_to(100, 80); ctx.line_to(-100, 80); ctx.close_path(); ctx.fill()
    font(ctx, 130, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, "!") / 2, 66); ctx.show_text("!")
    ctx.restore()

def tooth(ctx, x, y, s, a, rot=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.set_source_rgba(1, 1, 0.96, a)
    ctx.move_to(-30, -20); ctx.line_to(0, 60); ctx.line_to(30, -20); ctx.curve_to(20, -40, -20, -40, -30, -20); ctx.close_path(); ctx.fill()
    ctx.restore()

def stink(ctx, x, y, T, a):
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        p = ((T * 0.6 + k * 0.25) % 1.0)
        ctx.set_source_rgba(*rgb(LEAF, a * (1 - p) * 0.9)); ctx.set_line_width(8)
        x0 = x - 30 * k; y0 = y - p * 320
        ctx.move_to(x0, y0)
        for i in range(1, 12):
            ctx.line_to(x0 + 22 * math.sin(i * 0.9 + T * 4 + k), y0 - i * 12)
        ctx.stroke()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    savanna(ctx, T, st)
    soil(ctx, 1230, T)
    show5 = ap(t, e[7])
    walk_in = eout(t / 2.2)
    zoom = 1.0 + 0.35 * win(t, e[6], e[7], 0.5)
    s = lerp(1.0, 0.75, show5) * zoom
    px = lerp(-300, W / 2 - 20, walk_in) - 60 * win(t, e[4], e[6])
    pangolin(ctx, px, 1230, s, T, p=T * 0.9, walk=1 - ap(t, 2.2, 0.6) + 0.0)
    glow(ctx, px, 1230 - 120 * s, 380, SAND, 0.3 * win(t, e[1], e[2]))
    tag(ctx, W / 2, 660, "EXISTE DE VERDAD", GOLD, win(t, e[1], e[2]))
    qmarks(ctx, T, win(t, e[2], e[4]), [(160, 640), (860, 700), (230, 860), (820, 900)])
    pa = win(t, e[4], e[6])
    if pa > 0:
        pinecone(ctx, 830, 780, 1.1 * pop(t, e[4]), pa)
        font(ctx, 90, True); ctx.set_source_rgba(1, 1, 1, pa); ctx.move_to(640, 810); ctx.show_text("≈")
        tag(ctx, W / 2, 600, "¿UNA PIÑA CON PATAS?", GOLD, ap(t, e[5]) * pa)
    big_text(ctx, "PANGOLÍN", 700, 140, SAND, win(t, e[6], e[7]))
    if show5 > 0:
        xs = [160, 350, 540, 730, 920]
        for k in range(5):
            a = ap(t, e[7] + 0.18 * k)
            last = k == 4
            dim = 1 - 0.55 * ap(t, e[9]) * (not last)
            cx, cy = xs[k], 700
            col = GOLD if last else SAND
            gl = 1 + (0.8 * ap(t, e[9]) * (0.8 + 0.2 * math.sin(T * 5)) if last else 0)
            glow(ctx, cx, cy, 120 * gl, col, 0.35 * a * dim)
            ctx.set_source_rgba(0.08, 0.06, 0.05, 0.85 * a); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(col, a * dim)); ctx.set_line_width(6); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.stroke()
            font(ctx, 70, True); s_ = "?" if (last and t > e[9]) else str(k + 1)
            ctx.set_source_rgba(1, 1, 1, a * dim); ctx.move_to(cx - tw(ctx, s_) / 2, cy + 25); ctx.show_text(s_)
    label(ctx, t, 0.5, "5 DATOS · PANGOLÍN", col=SAND)

# ------------------------------------------------------------------ dato 1: armadura
def scene_d1(ctx, t, T, st, e):
    savanna(ctx, T, st, moon=0.3)
    chapter_bar(ctx, t, 0, N, col=SAND)
    big = 1 - ap(t, e[6] - 0.2)
    species = win(t, e[6], e[9])
    nail = win(t, e[9], e[13])
    person = win(t, e[13], e[18])
    pct = win(t, e[18], e[22])
    traf = win(t, e[22], e[28])
    tease = ap(t, e[28])
    if big > 0:
        soil(ctx, 1240, T, big)
        z = lerp(1.0, 1.45, ap(t, e[2], 1.0))
        pangolin(ctx, W / 2 + 90 * (z - 1) / 0.45 - 40, 1240, z, T, walk=0, alpha=big)
        tag(ctx, W / 2, 640, "ÚNICO MAMÍFERO", GOLD, win(t, e[3], e[6]) * big)
        tag(ctx, W / 2, 740, "CUBIERTO DE ESCAMAS", SAND, win(t, e[5], e[6]) * big)
    if species > 0:
        for k in range(8):
            row = k // 4; col_ = k % 4
            a = ap(t, (e[7] if row == 0 else e[8]) + 0.12 * col_) * species
            if a <= 0: continue
            x = 200 + col_ * 230; y = 720 + row * 330
            pangolin(ctx, x + 40, y, 0.27 * pop(t, (e[7] if row == 0 else e[8]) + 0.12 * col_), T, p=T + k * 0.3, walk=1, alpha=a,
                     flip=row == 1)
        tag(ctx, W / 2, 560, "ÁFRICA · 4", SAND, ap(t, e[7]) * species)
        tag(ctx, W / 2, 890, "ASIA · 4", LEAF, ap(t, e[8]) * species)
        big_text(ctx, "8 ESPECIES", 1210, 70, GOLD, ap(t, e[6] + 0.2) * species)
    if nail > 0:
        pal = PANGO
        _pg_scale(ctx, 300, 800, 150 * pop(t, e[9]), -math.pi / 2, pal, nail)
        tag(ctx, 300, 1040, "ESCAMA", SAND, nail)
        na = ap(t, e[11]) * nail
        nail_icon(ctx, 790, 840, 1.0 * pop(t, e[11]), na)
        tag(ctx, 790, 1040, "TU UÑA", (255, 190, 190), na)
        big_text(ctx, "=", 870, 120, GOLD, na, x=W / 2 + 10)
        tag(ctx, W / 2, 560, "QUERATINA", GOLD, ap(t, e[10]) * nail)
    if person > 0:
        px, py = W / 2, 1180
        person_icon(ctx, px, py, 3.4, (240, 196, 166), person)
        r = random.Random(9)
        for k in range(34):
            a = ap(t, e[15] + 0.06 * k) * person
            if a <= 0: continue
            sx = px + r.uniform(-95, 95); sy = py - r.uniform(30, 560)
            _pg_scale(ctx, sx, sy, 28 * pop(t, e[15] + 0.06 * k), -math.pi / 2, PANGO, a)
        tag(ctx, W / 2, 560, "IMAGÍNATE…", GOLD, person * ap(t, e[13]))
    if pct > 0:
        big_text(ctx, "%d %%" % int(round(20 * eout((t - e[20]) / 1.0))) if t > e[20] else "", 760, 190, GOLD, pct)
        x0, w0, y0 = 160, 760, 900
        ctx.set_source_rgba(1, 1, 1, 0.15 * pct); rrect(ctx, x0, y0, w0, 80, 40); ctx.fill()
        f = 0.2 * eout((t - e[20]) / 1.0)
        if f > 0:
            ctx.set_source_rgba(*rgb(GOLD, pct)); rrect(ctx, x0, y0, max(80, w0 * f), 80, 40); ctx.fill()
        tag(ctx, W / 2, 1060, "DE SU PESO = ESCAMAS", SAND, pct * ap(t, e[21]))
        pangolin(ctx, W / 2 - 40, 1260, 0.5, T, p=T, walk=1, alpha=pct)
    if traf > 0:
        soil(ctx, 1240, T, traf)
        pangolin(ctx, W / 2 - 60, 1240, 0.9, T, walk=0, alpha=traf)
        warn(ctx, W / 2, 720, 1.0 * pop(t, e[22]), traf, T)
        tag(ctx, W / 2, 900, "EL MÁS TRAFICADO", RED, traf * ap(t, e[26]))
        tag(ctx, W / 2, 980, "PROTEGERLO ES CLAVE", GOLD, traf * ap(t, e[27]))
    if tease > 0:
        soil(ctx, 1240, T, tease)
        pangolin(ctx, lerp(-250, W / 2 - 40, eout((t - e[28]) / 1.5)), 1240, 0.95, T, p=T, walk=1, alpha=tease)
        qmarks(ctx, T, tease * ap(t, e[30]), [(200, 700), (500, 640), (800, 720)])
        tag(ctx, W / 2, 860, "UN TRUCO MEJOR", GOLD, ap(t, e[30]) * tease)
    number_in(ctx, t, "#1", SAND)
    label(ctx, t, e[1], "DATO 1 · ARMADURA DE ESCAMAS", col=SAND)

# ------------------------------------------------------------------ dato 2: bola
def scene_d2(ctx, t, T, st, e):
    savanna(ctx, T, st, moon=0.5)
    chapter_bar(ctx, t, 1, N, col=GOLD)
    roll = ap(t, e[4], 0.5)
    size = win(t, e[6], e[10])
    parts = win(t, e[10], e[14])
    smell = win(t, e[14], e[19])
    name = win(t, e[19], e[24])
    lion = win(t, e[24], e[29])
    teeth = win(t, e[29], e[31])
    tease = ap(t, e[31])
    first = 1 - max(size, parts, smell, name, lion, teeth, tease)
    if t < e[10] or first > 0:
        soil(ctx, 1240, T)
    if first > 0 and t < e[6] + 0.3:
        a = first
        danger = win(t, e[2], e[6])
        if danger > 0:
            for j in range(3):
                rr = 60 + ((T * 160 + j * 80) % 260)
                ctx.set_source_rgba(*rgb(RED, danger * (1 - (rr - 60) / 260) * 0.8)); ctx.set_line_width(6)
                ctx.arc(W / 2, 1060, rr, 0, 2 * math.pi); ctx.stroke()
            tag(ctx, W / 2, 620, "¡PELIGRO!", RED, danger)
        pangolin(ctx, W / 2 - 40, 1240, 1.0, T, p=T * 0.9, walk=1 - ap(t, e[2]), alpha=a * (1 - roll))
        pangolin_ball(ctx, W / 2, 1240, lerp(1.3, 1.0, roll), T, roll=T * 0.3, alpha=a * roll, squash=0.5 * math.sin(T * 5) * (1 - ap(t, e[5])))
        tag(ctx, W / 2, 720, "SE ENROLLA", GOLD, ap(t, e[4]) * a * danger)
    if size > 0:
        ctx.save(); ctx.set_source_rgba(1, 1, 1, 0.22 * size)
        pangolin(ctx, W / 2 - 20, 1240, 1.0, T, walk=0, alpha=0.25 * size)
        ctx.restore()
        k = eout((t - e[6]) / 0.8)
        pangolin_ball(ctx, W / 2, 1240, lerp(1.0, 0.85, k), T, roll=0.2, alpha=size)
        arrow_h(ctx, W / 2 - 440, W / 2 + 280, 860, SAND, size * ap(t, e[6] + 0.2), None)
        arrow_h(ctx, W / 2 - 128, W / 2 + 128, 960, GOLD, size * ap(t, e[8]), None)
        tag(ctx, W / 2, 700, "MENOS DE LA MITAD", GOLD, size * ap(t, e[8]))
    if parts > 0:
        soil(ctx, 1240, T, parts)
        ps, px = 1.15, W / 2 - 40
        pangolin(ctx, px, 1240, ps, T, walk=0, alpha=parts)
        fx, fy = px + 245 * ps, 1240 - 82 * ps
        ring(ctx, fx, fy, 80 + 5 * math.sin(T * 5), GOLD, parts * ap(t, e[10]))
        tag(ctx, fx - 20, fy - 150, "CARA", GOLD, parts * ap(t, e[10]))
        bx_, by_ = px - 10, 1240 - 22 * ps
        ring(ctx, bx_, by_, 70 + 5 * math.sin(T * 5 + 1), SAND, parts * ap(t, e[11]))
        tag(ctx, bx_, by_ + 120 - 400, "PANZA", SAND, parts * ap(t, e[11]))
        tag(ctx, W / 2, 620, "SIN ESCAMAS", RED, parts * ap(t, e[12]))
    if smell > 0:
        soil(ctx, 1240, T, smell)
        pangolin(ctx, W / 2 + 60, 1240, 1.0, T, walk=0, alpha=smell)
        stink(ctx, W / 2 - 100, 1140, T, smell * ap(t, e[15]))
        ring(ctx, W / 2 - 110, 1150, 60, LEAF, smell * win(t, e[17], e[19]))
        tag(ctx, W / 2, 640, "OLOR MUY FUERTE", LEAF, smell * ap(t, e[16]))
        tag(ctx, W / 2 - 140, 760, "BASE DE LA COLA", LEAF, smell * ap(t, e[17]))
    if name > 0:
        soil(ctx, 1240, T, name)
        xx = lerp(150, 900, ((t - e[19]) / 5.0) % 1.0)
        pangolin_ball(ctx, xx, 1240, 0.7, T, roll=(xx - 150) / 105, alpha=name)
        tag(ctx, W / 2, 600, "VIENE DEL MALAYO", SAND, name * ap(t, e[20]))
        big_text(ctx, "«EL QUE", 780, 100, GOLD, name * ap(t, e[22]))
        big_text(ctx, "SE ENROLLA»", 900, 100, GOLD, name * ap(t, e[23]))
    if lion > 0:
        soil(ctx, 1240, T, lion)
        hit = (math.sin((t - e[24]) * 3.2) + 1) / 2 * (1 - ap(t, e[28]))
        bx_ = W / 2 - 100 - 50 * hit
        pangolin_ball(ctx, bx_, 1240, 1.05, T, roll=-(t - e[24]) * 0.8 * (1 - ap(t, e[28])), alpha=lion, squash=0.3 * hit)
        px = lerp(W + 160, W / 2 + 280 - 120 * hit, ap(t, e[24] + 0.3, 0.5)) + 300 * ap(t, e[28], 0.6)
        ctx.save(); ctx.translate(px, 980); ctx.rotate(-1.3)
        paw_icon(ctx, 0, 0, 0.75, col=(222, 160, 80), a=lion)
        ctx.restore()
        tag(ctx, W / 2, 620, "LEÓN VS. PANGOLÍN", GOLD, lion * win(t, e[25], e[28]))
        tag(ctx, W / 2, 620, "EL LEÓN SE RINDE", LEAF, lion * ap(t, e[28]))
    if teeth > 0:
        soil(ctx, 1240, T, teeth)
        pangolin_ball(ctx, W / 2, 1240, 1.1, T, roll=0.3, alpha=teeth)
        for k in range(4):
            cyc = ((t - e[29]) * 1.4 + k * 0.25) % 1.0
            d = 260 - 160 * math.sin(cyc * math.pi)
            an = -math.pi / 2 + (k - 1.5) * 0.7
            x = W / 2 + d * math.cos(an); y = 1075 + d * math.sin(an)
            tooth(ctx, x, y, 1.1, teeth, rot=an - math.pi / 2 + math.pi)
            if cyc > 0.4 and cyc < 0.6: glow(ctx, W / 2 + 160 * math.cos(an), 1075 + 160 * math.sin(an), 60, (255, 255, 220), 0.7 * teeth)
        tag(ctx, W / 2, 1320 - 400 - 260, "NO PUEDEN ATRAVESARLAS", GOLD, teeth * ap(t, e[29] + 0.3))
    if tease > 0:
        soil(ctx, 1240, T, tease)
        u = ap(t, e[31], 0.6)
        pangolin_ball(ctx, W / 2, 1240, 1.0, T, alpha=tease * (1 - u))
        pangolin(ctx, W / 2 - 40, 1240, 1.0, T, walk=0, alpha=tease * u)
        glow(ctx, W / 2 - 20, 1150, 160, GOLD, 0.6 * tease * ap(t, e[33]) * (0.7 + 0.3 * math.sin(T * 6)))
        qmarks(ctx, T, tease * ap(t, e[33]), [(W / 2 - 30, 980)])
        tag(ctx, W / 2, 660, "SU ESTÓMAGO…", GOLD, tease * ap(t, e[33]))
    number_in(ctx, t, "#2", GOLD)
    label(ctx, t, e[1], "DATO 2 · SE HACE BOLA", col=GOLD)

# ------------------------------------------------------------------ dato 3: sin dientes
def stomach(ctx, cx, cy, R, T, t, t0, a, grind=1.0):
    if a <= 0: return
    g = cairo.RadialGradient(cx, cy, 20, cx, cy, R)
    g.add_color_stop_rgba(0, 0.55, 0.22, 0.28, a); g.add_color_stop_rgba(1, 0.85, 0.42, 0.45, a)
    ctx.set_source(g); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 0.75, 0.75, a); ctx.set_line_width(8); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.stroke()
    sp = ap(t, t0)
    for k in range(22):   # keratin spines pointing inward
        an = k / 22 * 2 * math.pi
        L = 46 * sp
        ctx.set_source_rgba(0.98, 0.9, 0.7, a)
        ctx.move_to(cx + R * math.cos(an - 0.07), cy + R * math.sin(an - 0.07)); ctx.line_to(cx + (R - L) * math.cos(an), cy + (R - L) * math.sin(an))
        ctx.line_to(cx + R * math.cos(an + 0.07), cy + R * math.sin(an + 0.07)); ctx.close_path(); ctx.fill()
    rot = T * 1.6 * grind
    for k in range(6):
        an = rot + k * 1.05; rr = R * (0.35 + 0.15 * (k % 3))
        stone(ctx, cx + rr * math.cos(an), cy + rr * math.sin(an), 30 + 6 * (k % 3), a, seed=k + 3)
    for k in range(10):
        an = -rot * 0.7 + k * 0.63; rr = R * (0.2 + 0.07 * (k % 5))
        sh = clamp(1 - (t - t0 - 1.5 - 0.2 * k) / 1.5) if grind > 0 else 1
        if sh > 0: ant(ctx, cx + rr * math.cos(an), cy + rr * math.sin(an), 1.4 * sh, T, a, col=(30, 18, 14), rot=an * 2)

def millstone(ctx, x, y, s, T, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for k, (yy, rot) in enumerate(((40, -T), (-40, T * 1.3))):
        ctx.save(); ctx.translate(0, yy); ctx.scale(1, 0.38)
        ctx.set_source_rgba(0.55, 0.53, 0.5, a); ctx.arc(0, 0, 200, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.35, 0.33, 0.3, a); ctx.set_line_width(6)
        for j in range(8):
            an = rot + j * math.pi / 4
            ctx.move_to(30 * math.cos(an), 30 * math.sin(an)); ctx.line_to(190 * math.cos(an + 0.3), 190 * math.sin(an + 0.3)); ctx.stroke()
        ctx.set_source_rgba(0.2, 0.18, 0.16, a); ctx.arc(0, 0, 26, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    ctx.restore()

def scene_d3(ctx, t, T, st, e):
    savanna(ctx, T, st, moon=0.2)
    chapter_bar(ctx, t, 2, N, col=PINK)
    head = win(t, 0.0, e[5])
    swallow = win(t, e[5], e[12])
    stom = win(t, e[12], e[19])
    mill = win(t, e[19], e[22])
    eat = win(t, e[22], e[28])
    tease = ap(t, e[28])
    if head > 0:
        z = lerp(1.2, 2.6, ap(t, e[1], 0.8))
        pangolin(ctx, W / 2 - 330 * z * 0.85, 1000 + 80 * z, z, T, walk=0, alpha=head)
        mx = W / 2 - 330 * z * 0.85 + (150 + 140) * z; my = 1000 + 80 * z + (-80 + 10) * z
        ring(ctx, mx - 40, my, 80, RED, head * win(t, e[1] + 0.4, e[3]))
        big_text(ctx, "0 DIENTES", 700, 110, RED, head * win(t, e[2], e[3] + 0.2))
        cross(ctx, W / 2, 760, 0, 0)
        qmarks(ctx, T, head * ap(t, e[3]), [(200, 640), (520, 580), (820, 660)])
    if swallow > 0:
        soil(ctx, 1240, T, swallow)
        px = W / 2 - 180
        pangolin(ctx, px, 1240, 1.15, T, walk=0, sniff=0.2, alpha=swallow)
        mx, my = px + 1.15 * 296, 1240 - 1.15 * 70
        for k in range(7):
            u = ((t * 0.7 + k / 7) % 1.0)
            ant(ctx, lerp(W + 30, mx + 10, u), my + 8 * math.sin(u * 9 + k), 1.3, T, swallow * clamp((1 - u) * 6) * win(t, e[5], e[9]), col=(250, 230, 200), rot=math.pi)
        tag(ctx, W / 2, 640, "SE LA TRAGA ENTERA", GOLD, swallow * win(t, e[6], e[9]))
        sa = ap(t, e[10]) * swallow
        for k in range(5):
            u = clamp((t - e[10] - 0.25 * k) / 0.9)
            if 0 < u < 1:
                stone(ctx, lerp(W - 60, mx + 10, u), lerp(600, my, u) - 160 * math.sin(u * math.pi), 22, sa, seed=k)
        tag(ctx, W / 2, 640, "SE TRAGA PIEDRITAS", SAND, sa)
        glow(ctx, px - 20, 1150, 140, GOLD, 0.5 * sa * ap(t, e[11]))
    if stom > 0:
        stomach(ctx, W / 2, 850, 330 * pop(t, e[12]), T, t, e[13], stom, grind=ap(t, e[17]))
        tag(ctx, W / 2, 1230, "ESPINAS DE QUERATINA", GOLD, stom * win(t, e[13], e[15]))
        tag(ctx, W / 2, 1230, "+ PIEDRAS = TRITURA", SAND, stom * ap(t, e[15]))
    if mill > 0:
        millstone(ctx, W / 2, 860, 1.4 * pop(t, e[19]), T * 2, mill)
        tag(ctx, W / 2, 1150, "UN MOLINO EN LA PANZA", GOLD, mill * ap(t, e[20]))
    if eat > 0:
        z = 2.2
        px = W / 2 - 330 * z * 0.85
        pangolin(ctx, px, 1000 + 80 * z, z, T, walk=0, alpha=eat)
        r = random.Random(4)
        for k in range(26):
            ant(ctx, r.uniform(560, 1040) + 30 * math.sin(T * 2 + k), r.uniform(650, 1150) + 20 * math.cos(T * 1.7 + k), 1.2, T, eat, col=(250, 230, 200), rot=r.uniform(0, 6))
        ex, ey = px + (150 + 10) * z, 1000 + 80 * z + (-80 - 18) * z
        ring(ctx, ex, ey, 60, GOLD, eat * ap(t, e[23]))
        tag(ctx, ex + 20, ey - 110, "OREJAS: CERRADAS", GOLD, eat * ap(t, e[23]))
        nx, ny = px + (150 + 146) * z * 0.97, 1000 + 80 * z + (-80 + 6) * z
        ring(ctx, min(nx, W - 70), ny, 55, SAND, eat * ap(t, e[24]))
        tag(ctx, W / 2 + 60, ny + 120, "NARIZ: CERRADA", SAND, eat * ap(t, e[24]))
    if tease > 0:
        teaser(ctx, t, T, e[28], "#4", col=GOLD)
        qmarks(ctx, T, ap(t, e[30]) * tease, [(170, 700), (830, 760)])
    number_in(ctx, t, "#3", PINK)
    label(ctx, t, e[1], "DATO 3 · CERO DIENTES", col=PINK)

# ------------------------------------------------------------------ dato 4: apetito
def scene_d4(ctx, t, T, st, e):
    savanna(ctx, T, st, moon=0.4)
    chapter_bar(ctx, t, 3, N, col=LEAF)
    intro = win(t, 0.0, e[2])
    bugs = win(t, e[2], e[5])
    dig = win(t, e[5], e[10])
    count = win(t, e[10], e[16])
    comp = win(t, e[16], e[20])
    pest = win(t, e[20], e[23])
    tease = ap(t, e[23])
    if intro > 0:
        soil(ctx, 1240, T, intro)
        pangolin(ctx, W / 2 - 40, 1240, 1.0, T, p=T, walk=1, sniff=0.5, alpha=intro)
    if bugs > 0:
        ant(ctx, 330, 820, 6 * pop(t, e[3]), T, bugs * ap(t, e[3]), col=(200, 70, 50))
        ant(ctx, 760, 820, 6 * pop(t, e[4]), T, bugs * ap(t, e[4]), col=(240, 226, 196))
        tag(ctx, 330, 1000, "HORMIGAS", (255, 140, 110), bugs * ap(t, e[3]))
        tag(ctx, 760, 1000, "TERMITAS", SAND, bugs * ap(t, e[4]))
    if dig > 0:
        soil(ctx, 1240, T, dig)
        termite_mound(ctx, 760, 1240, 1.4, dig, broken=ap(t, e[6], 1.2))
        k = ap(t, e[6], 0.5)
        dig_ph = math.sin((t - e[5]) * 10) * ap(t, e[6])
        pangolin(ctx, 330 + 30 * dig_ph * 0.3, 1240, 0.95, T, p=dig_ph * 0.15, walk=1 * k, sniff=0.3, alpha=dig)
        for j in range(12):
            u = ((t * 0.5 + j / 12) % 1.0)
            ant(ctx, 820 + 160 * u * math.cos(j), 1070 + 160 * u, 1.2, T, dig * ap(t, e[7]) * (1 - u), col=(250, 230, 200), rot=j)
        tag(ctx, W / 2, 640, "GARRAS EXCAVADORAS", GOLD, dig * ap(t, e[5]))
    if count > 0:
        r = random.Random(11)
        k = eout((t - e[13]) / 1.6)
        nants = int(150 * ap(t, e[10], 2.0) + 120 * k)
        for j in range(nants):
            x = r.uniform(20, W - 20) + 10 * math.sin(T * 2 + j); y = r.uniform(480, 1260) + 10 * math.cos(T * 1.5 + j)
            ant(ctx, x, y, 0.9, T + j, count * 0.55, col=(200, 160, 110), rot=r.uniform(0, 6.3))
        ctx.set_source_rgba(0.04, 0.03, 0.03, 0.55 * count); rrect(ctx, 60, 680, W - 120, 300, 40); ctx.fill()
        v = 70_000_000 * k
        s_ = "{:,}".format(int(round(v / 1000) * 1000)).replace(",", ".") if t > e[13] else "?"
        big_text(ctx, s_, 860, 130, LEAF, count * ap(t, e[11]))
        tag(ctx, W / 2, 940, "INSECTOS · 1 AÑO", GOLD, count * ap(t, e[15]))
    if comp > 0:
        bars(ctx, t - e[16], [("Personas en España", 49, (150, 160, 190)), ("Insectos / año (1 pangolín)", 70, LEAF)], LEAF, y0=700)
        font(ctx, 30, True); ctx.set_source_rgba(1, 1, 1, 0.6 * comp); s_ = "MILLONES"; ctx.move_to(W / 2 - tw(ctx, s_) / 2, 1140); ctx.show_text(s_)
    if pest > 0:
        soil(ctx, 1240, T, pest)
        pangolin(ctx, 330, 1240, 0.9, T, walk=0, alpha=pest)
        ctx.save(); ctx.translate(780, 900); ctx.scale(pop(t, e[20]), pop(t, e[20]))
        glow(ctx, 0, 0, 220, LEAF, 0.4 * pest)
        ctx.set_source_rgba(*rgb(LEAF, pest)); ctx.move_to(0, -150); ctx.curve_to(80, -120, 120, -110, 130, -100)
        ctx.curve_to(130, 20, 80, 110, 0, 160); ctx.curve_to(-80, 110, -130, 20, -130, -100); ctx.curve_to(-120, -110, -80, -120, 0, -150); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(0.05, 0.1, 0.05, pest); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-55, 5); ctx.line_to(-10, 55); ctx.line_to(65, -45); ctx.stroke()
        ctx.restore()
        tag(ctx, W / 2, 620, "CONTROL DE PLAGAS", LEAF, pest * ap(t, e[21]))
    if tease > 0:
        soil(ctx, 1240, T, tease)
        pangolin(ctx, W / 2 - 120, 1240, 1.1, T, walk=0, sniff=0.4, alpha=tease)
        mx, my = W / 2 - 120 + 1.1 * 296, 1240 - 1.1 * 92
        glow(ctx, mx, my, 160, PINK, 0.7 * tease * (0.7 + 0.3 * math.sin(T * 6)))
        tag(ctx, W / 2, 640, "UN ARMA SECRETA", PINK, tease * ap(t, e[26]))
        qmarks(ctx, T, tease * ap(t, e[27]), [(200, 820), (820, 800)])
        tag(ctx, W / 2, 740, "EL DATO MÁS LOCO", GOLD, tease * ap(t, e[28]))
    number_in(ctx, t, "#4", LEAF)
    label(ctx, t, e[1], "DATO 4 · 70 MILLONES DE INSECTOS", col=LEAF)

# ------------------------------------------------------------------ dato 5: lengua
def scene_d5(ctx, t, T, st, e):
    savanna(ctx, T, st, moon=0.7)
    chapter_bar(ctx, t, 4, N, col=PINK)
    out1 = win(t, 0.0, e[4])
    comp = win(t, e[4], e[10])
    where = win(t, e[10], e[13])
    xr = win(t, e[13], e[25])
    you = win(t, e[25], e[29])
    tun = ap(t, e[29])
    if out1 > 0:
        soil(ctx, 1240, T, out1)
        tg = eout((t - e[1]) / 0.5)
        px = 150
        pangolin(ctx, px, 1240, 0.95, T, walk=0, tongue=tg * 0.95, alpha=out1)
        mx = px + 0.95 * 296
        arrow_h(ctx, mx, mx + 0.95 * 560 * 0.95 * 0.98, 1000, PINK, out1 * ap(t, e[3]), "+40 CM")
    if comp > 0:
        soil(ctx, 1240, T, comp)
        s_ = 0.62; px = 260
        pangolin(ctx, px, 1240, s_, T, walk=0, tongue=1.0, alpha=comp)
        hx0 = px - 190 * s_; hx1 = px + 296 * s_
        arrow_h(ctx, hx0, hx1, 960, SAND, comp * ap(t, e[7]), "CUERPO", size=34)
        arrow_h(ctx, hx1, hx1 + 560 * s_, 1060, PINK, comp * ap(t, e[6]), "LENGUA", size=34)
        tag(ctx, W / 2, 640, "MÁS LARGA QUE SU CUERPO", PINK, comp * ap(t, e[9]))
        tag(ctx, W / 2, 740, "(EN ALGUNAS ESPECIES)", SAND, comp * ap(t, e[9] + 0.2))
    if where > 0:
        soil(ctx, 1240, T, where)
        tg = 1 - eout((t - e[10]) / 0.6)
        pangolin(ctx, W / 2 - 120, 1240, 1.1, T, walk=0, tongue=tg, alpha=where)
        qmarks(ctx, T, where * ap(t, e[11]), [(220, 760), (520, 700), (820, 780)])
        cross(ctx, W / 2 - 120 + 1.1 * 280, 1240 - 1.1 * 75, 40, where * ap(t, e[12]))
    if xr > 0:
        s_ = 1.75; px = W / 2 - 40; py = 1180
        pangolin(ctx, px, py, s_, T, walk=0, xray=ap(t, e[13], 0.5), tongue_in=eout((t - e[13] - 0.4) / 1.6), alpha=xr)
        tag(ctx, W / 2, 620, "DENTRO DEL PECHO", PINK, xr * win(t, e[13] + 0.3, e[15]))
        tag(ctx, W / 2, 620, "FUNDA DE MÚSCULO", GOLD, xr * win(t, e[16], e[20]))
        if win(t, e[18], e[20]) > 0:
            a = win(t, e[18], e[20]) * xr
            ctx.save(); ctx.translate(W / 2, 730); ctx.rotate(0.0)
            ctx.set_source_rgba(0.85, 0.88, 0.95, a); ctx.move_to(-200, -10); ctx.line_to(140, -10); ctx.line_to(180, 0); ctx.line_to(140, 10); ctx.line_to(-200, 10); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(*rgb(GOLD, a)); rrect(ctx, -230, -36, 20, 72, 8); ctx.fill(); rrect(ctx, -300, -10, 70, 20, 8); ctx.fill()
            ctx.restore()
        pa = ap(t, e[20]) * xr
        hipx, hipy = px - 125 * s_, py - 110 * s_
        ring(ctx, hipx, hipy, 70 + 6 * math.sin(T * 5), GOLD, pa)
        tag(ctx, hipx + 60, hipy - 200, "ANCLADA AQUÍ", GOLD, pa)
        tag(ctx, W / 2, 620, "CADERA + COSTILLAS", PINK, xr * ap(t, e[22]))
    if you > 0:
        px, py = W / 2, 1240
        person_icon(ctx, px, py, 4.2, (240, 196, 166), you)
        p = eout((t - e[26]) / 1.2)
        wy = py - 4.2 * 80; my_ = py - 4.2 * 150
        ctx.set_source_rgba(*rgb(PINK, you)); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if p > 0:
            ctx.move_to(px, wy); ctx.line_to(px, lerp(wy, my_, p)); ctx.stroke()
        glow(ctx, px, wy, 90, PINK, 0.7 * you * ap(t, e[28]))
        tag(ctx, px + 250, wy, "CINTURA", PINK, you * ap(t, e[28]))
    if tun > 0:
        top = 1000
        ctx.set_source_rgba(0.3, 0.2, 0.12, tun); ctx.rectangle(0, top, W, 300); ctx.fill()
        soil(ctx, top, T, tun)
        ctx.set_source_rgba(0.12, 0.07, 0.04, tun); ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(560, top + 10); ctx.curve_to(620, top + 120, 760, top + 160, 950, top + 200); ctx.stroke()
        pangolin(ctx, 200, top, 0.75, T, walk=0, sniff=0.6, alpha=tun)
        k = 0.5 + 0.5 * math.sin((t - e[29]) * 2.2 - 1.5)
        ctx.set_source_rgba(*rgb(PINK, tun)); ctx.set_line_width(8)
        sx, sy = 200 + 0.75 * 296, top - 0.75 * 70
        ctx.move_to(sx, sy); ctx.curve_to(sx + 120, sy, 540, top - 20, 560, top + 10)
        ctx.curve_to(lerp(560, 620, k), lerp(top + 10, top + 120, k), lerp(560, 760, k), lerp(top + 10, top + 160, k), lerp(560, 950, k), lerp(top + 10, top + 200, k)); ctx.stroke()
        for j in range(8):
            ax = 700 + j * 40; ay = top + 150 + 30 * (j / 8)
            stuck = ax < lerp(560, 950, k)
            ant(ctx, ax, ay, 1.0, T + j, tun, col=(240, 220, 190), rot=0.3)
        tag(ctx, W / 2, 640, "PEGAJOSA", PINK, tun * ap(t, e[29]))
        tag(ctx, W / 2, 740, "TÚNELES DE HORMIGAS", SAND, tun * ap(t, e[33]))
    number_in(ctx, t, "#5", PINK)
    label(ctx, t, e[1], "DATO 5 · LENGUA DE +40 CM", col=PINK)

def build(EV):
    return [
        ("hook", BG((60, 40, 22), (14, 10, 8), (232, 176, 110), 61), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((56, 42, 26), (12, 10, 8), (232, 176, 110), 62), lambda ctx, t, T, st: scene_d1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((62, 36, 20), (14, 8, 6), (240, 190, 90), 63), lambda ctx, t, T, st: scene_d2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((58, 24, 36), (12, 6, 10), (236, 112, 132), 64), lambda ctx, t, T, st: scene_d3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((26, 50, 28), (6, 12, 8), (130, 210, 120), 65), lambda ctx, t, T, st: scene_d4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((50, 22, 44), (10, 6, 12), (236, 112, 132), 66), lambda ctx, t, T, st: scene_d5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][6])),
    ]
