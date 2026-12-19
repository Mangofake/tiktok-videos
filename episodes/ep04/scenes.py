"""Episode 4: 5 datos increíbles sobre el oso polar (single-animal deep dive)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
ICE = (150, 205, 255)
N = 5

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def number_in(ctx, t, txt, col, t0=0.1, t1=1.6):
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=720))

def arctic(ctx, T, st, aurora=0.6):
    st["bg"].draw(ctx, T, glow_y=900)
    stars(ctx, T, n=70)
    for i in range(3):
        ctx.move_to(-50, 520 + i * 60)
        for x in range(0, W + 101, 40):
            ctx.line_to(x, 520 + i * 60 + 50 * math.sin(x * 0.006 + T * 0.5 + i * 1.7))
        ctx.set_source_rgba(0.4, 1.0, 0.75, 0.05 * aurora); ctx.set_line_width(90 - i * 20); ctx.stroke()

def falling_snow(ctx, T, n=40, a=0.7, seed=12):
    r = random.Random(seed)
    for i in range(n):
        x0, sp, sz, off = r.uniform(0, W), r.uniform(40, 110), r.uniform(3, 8), r.uniform(0, H)
        y = (off + T * sp) % (H - 300)
        x = x0 + 20 * math.sin(T * 0.8 + i)
        ctx.set_source_rgba(1, 1, 1, a * 0.6); ctx.arc(x, y, sz, 0, 2 * math.pi); ctx.fill()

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

def arrow_v(ctx, x, y0, y1, col, a, txt=None):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.stroke()
    for y, d in ((y0, 1), (y1, -1)):
        ctx.move_to(x - 16, y + 22 * d); ctx.line_to(x, y); ctx.line_to(x + 16, y + 22 * d); ctx.stroke()
    if txt:
        font(ctx, 44, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x + 28, (y0 + y1) / 2 + 15); ctx.show_text(txt)

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def ring(ctx, x, y, r, col, a, w=8):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

def teaser5(ctx, t, T, t0, col=GOLD):
    """Re-hook visual: glowing locked '#5' card."""
    a = ap(t, t0)
    if a <= 0: return
    s = pop(t, t0) * (1 + 0.04 * math.sin(T * 3.5))
    ctx.save(); ctx.translate(W / 2, 780); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a * (0.8 + 0.2 * math.sin(T * 4)))
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, "#5") / 2, 30); ctx.show_text("#5")
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    arctic(ctx, T, st)
    falling_snow(ctx, T)
    snow_ground(ctx, 1230, T)
    show5 = ap(t, e[5])
    walk_in = eout(t / 2.2)
    bx = lerp(-300, W / 2 - 40, walk_in)
    flick = 0.0
    if e[2] < t < e[3]: flick = 0.65 * (0.5 + 0.5 * math.sin((t - e[2]) * 14)) * win(t, e[2], e[3] - 0.2)
    bs = lerp(1.05, 0.8, show5); by = lerp(1230, 1240, show5)
    polar_bear(ctx, bx, by, bs, T, p=T * 0.9, walk=1 - ap(t, 2.0, 0.6), fur=1 - flick)
    if e[1] < t < e[5]:
        glow(ctx, bx, by - 200 * bs, 380, ICE, 0.3 * win(t, e[1], e[5]))
    qmarks(ctx, T, win(t, e[3], e[5]), [(160, 640), (860, 700), (230, 860), (820, 900)])
    if show5 > 0:
        xs = [160, 350, 540, 730, 920]
        for k in range(5):
            a = ap(t, e[5] + 0.18 * k)
            last = k == 4
            dim = 1 - 0.55 * ap(t, e[7]) * (not last)
            cx, cy = xs[k], 700
            col = GOLD if last else ICE
            gl = 1 + (0.8 * ap(t, e[7]) * (0.8 + 0.2 * math.sin(T * 5)) if last else 0)
            glow(ctx, cx, cy, 120 * gl, col, 0.35 * a * dim)
            ctx.set_source_rgba(0.05, 0.07, 0.12, 0.85 * a); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(col, a * dim)); ctx.set_line_width(6); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.stroke()
            font(ctx, 70, True); s_ = "?" if (last and t > e[7]) else str(k + 1)
            ctx.set_source_rgba(1, 1, 1, a * dim); ctx.move_to(cx - tw(ctx, s_) / 2, cy + 25); ctx.show_text(s_)
    label(ctx, t, 0.5, "5 DATOS · OSO POLAR", col=ICE)

# ------------------------------------------------------------------ dato 1: el más grande
def scene_d1(ctx, t, T, st, e):
    arctic(ctx, T, st, aurora=0.4)
    snow_ground(ctx, 1240, T)
    chapter_bar(ctx, t, 0, N, col=ICE)
    pair = win(t, e[11], e[15] - 0.1)
    ruler = ap(t, e[15])
    walking = 1 - ap(t, e[15] - 0.4, 0.5) + ap(t, e[24], 0.5)
    # main bear (hidden while the male/female pair is shown)
    main_a = 1 - pair
    zoom = lerp(0.85, 1.25, ap(t, e[1], 0.8)) * (1 - 0.35 * ap(t, e[8], 0.5)) * (1 + 0.35 * ap(t, e[11] + 0.6, 0.01) * 0)
    zoom = zoom * (1 - ap(t, e[15] - 0.3, 0.5)) + 1.05 * ap(t, e[15] - 0.3, 0.5)
    bx = W / 2 - 40 + 12 * math.sin(T * 0.7)
    if t > e[24]: bx = W / 2 - 40 + 40 * math.sin((t - e[24]) * 5) * ap(t, e[24])
    polar_bear(ctx, bx, 1240, zoom, T, p=T * 0.8, walk=walking, alpha=main_a)
    # crown + "#1 en tierra"
    ca = win(t, e[1] + 0.2, e[5])
    if ca > 0:
        cx, cy = W / 2, 640
        ctx.save(); ctx.translate(cx, cy); ctx.scale(pop(t, e[1] + 0.2), pop(t, e[1] + 0.2))
        glow(ctx, 0, 0, 220, GOLD, 0.4 * ca)
        ctx.set_source_rgba(*rgb(GOLD, ca))
        ctx.move_to(-110, 60); ctx.line_to(-130, -60); ctx.line_to(-60, 0); ctx.line_to(0, -90); ctx.line_to(60, 0); ctx.line_to(130, -60); ctx.line_to(110, 60); ctx.close_path(); ctx.fill()
        ctx.restore()
        tag(ctx, W / 2, 790, "CARNÍVORO TERRESTRE Nº1", GOLD, win(t, e[2], e[5]))
    # weight counter
    wa = win(t, e[5], e[8] + 0.1)
    if wa > 0:
        v = 650 * eout((t - e[6]) / 1.4)
        big_text(ctx, "+%d kg" % int(round(v)), 700, 170, ICE, wa)
        tag(ctx, W / 2, 790, "MACHO ADULTO", ICE, wa)
    # 8 people
    pa = win(t, e[8], e[11])
    if pa > 0:
        for k in range(8):
            a = ap(t, e[8] + 0.6 + 0.12 * k) * pa
            person_icon(ctx, 200 + (k % 4) * 227, 640 + (k // 4) * 220, 0.9 * pop(t, e[8] + 0.6 + 0.12 * k), (255, 210, 140), a)
        tag(ctx, W / 2, 900, "≈ 8 PERSONAS ADULTAS", GOLD, ap(t, e[10]) * pa)
    # male vs female
    if pair > 0:
        polar_bear(ctx, 330, 1240, 0.82, T, p=T * 0.7, walk=0.6, alpha=pair)
        polar_bear(ctx, 800, 1240, 0.55, T, p=T * 0.9 + 0.3, walk=0.6, alpha=pair * ap(t, e[11] + 0.3))
        tag(ctx, 330, 820, "MACHO · +650 KG", ICE, pair)
        tag(ctx, 800, 900, "HEMBRA · 150–250 KG", (255, 170, 200), pair * ap(t, e[13]))
    # length ruler
    if ruler > 0:
        ra = ruler * (1 - ap(t, e[24]))
        s_ = 1.05; x0 = bx - 228 * s_; x1 = bx + 352 * s_
        p = eout((t - e[16]) / 0.9)
        arrow_h(ctx, x0, lerp(x0 + 1, x1, p), 880, ICE, ra, "3 M" if p > 0.6 else None)
        tag(ctx, x0 + 40, 1320 - 360, "COLA", ICE, ra * ap(t, e[20])) if False else None
        if t > e[19]:
            tag(ctx, x1 - 30, 1000, "NARIZ", ICE, ra * win(t, e[19], e[21]))
            tag(ctx, x0 + 30, 1000, "COLA", ICE, ra * win(t, e[20], e[21] + 0.2))
        ba = win(t, e[21], e[24])
        if ba > 0:  # bed under the ruler for scale
            bw = (x1 - x0) * 0.66; bxx = W / 2 - bw / 2 - 40
            ctx.set_source_rgba(0.55, 0.38, 0.28, 0.95 * ba); rrect(ctx, bxx, 560, bw, 130, 14); ctx.fill()
            ctx.set_source_rgba(0.95, 0.95, 1, ba); rrect(ctx, bxx + 14, 548, bw - 28, 70, 18); ctx.fill()
            ctx.set_source_rgba(0.75, 0.82, 0.95, ba); rrect(ctx, bxx + 22, 538, 120, 50, 18); ctx.fill()
            tag(ctx, W / 2 - 40, 750, "CAMA MATRIMONIAL", GOLD, ba)
    # slippery ice teaser
    sa = ap(t, e[24])
    if sa > 0:
        for k in range(6):
            x = (k * 210 + T * 300) % (W + 200) - 100
            ctx.set_source_rgba(1, 1, 1, 0.5 * sa); ctx.set_line_width(4); ctx.move_to(x, 1262); ctx.line_to(x + 90, 1262); ctx.stroke()
        qmarks(ctx, T, sa, [(250, 760), (780, 800)])
    number_in(ctx, t, "#1", ICE)
    label(ctx, t, e[0], "DATO 1 · EL MÁS GRANDE", col=ICE)

# ------------------------------------------------------------------ dato 2: patas
def scene_d2(ctx, t, T, st, e):
    arctic(ctx, T, st, aurora=0.3)
    chapter_bar(ctx, t, 1, N, col=ICE)
    paw1 = win(t, e[1], e[8])
    walk = win(t, e[8], e[13])
    paw2 = win(t, e[13], e[21])
    swim = win(t, e[21], e[28])
    tease = ap(t, e[28])
    if paw1 > 0:
        plate = ap(t, e[5])
        if plate > 0:
            ctx.set_source_rgba(0.95, 0.96, 1, 0.9 * plate); ctx.arc(W / 2, 800, 330, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(0.8, 0.84, 0.92, plate); ctx.arc(W / 2, 800, 250, 0, 2 * math.pi); ctx.fill()
            tag(ctx, W / 2, 1180, "≈ UN PLATO GRANDE", GOLD, plate)
        bear_paw(ctx, W / 2, 800, 1.25 * pop(t, e[1]) * (1 + 0.02 * math.sin(T * 2)), a=paw1)
        arrow_h(ctx, W / 2 - 240, W / 2 + 240, 560 if plate == 0 else 520, ICE, win(t, e[3], e[5] + 0.4), "30 CM")
    if walk > 0:
        snow_ground(ctx, 1240, T, walk)
        polar_bear(ctx, W / 2 - 60, 1240, 1.0, T, p=T * 0.8, walk=1, alpha=walk)
        for k, fx in enumerate((W / 2 - 200, W / 2 + 120)):
            for j in range(3):
                rr = 40 + ((T * 60 + j * 30) % 90)
                ctx.set_source_rgba(*rgb(ICE, walk * (1 - (rr - 40) / 90) * 0.8)); ctx.set_line_width(4)
                ctx.save(); ctx.translate(fx, 1250); ctx.scale(1, 0.3); ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
        # snowshoe icon
        sa = ap(t, e[11]) * walk
        if sa > 0:
            ctx.save(); ctx.translate(W / 2, 640); ctx.rotate(-0.3 + 0.05 * math.sin(T * 2)); ctx.scale(pop(t, e[11]), pop(t, e[11]))
            ctx.set_source_rgba(*rgb(GOLD, sa)); ctx.set_line_width(10); _ellipse(ctx, 0, 0, 80, 150); ctx.stroke()
            ctx.set_line_width(3)
            for k in range(-4, 5):
                ctx.move_to(k * 16, -140 + abs(k) * 6); ctx.line_to(k * 16, 140 - abs(k) * 6); ctx.move_to(-75 + abs(k) * 2, k * 30); ctx.line_to(75 - abs(k) * 2, k * 30)
            ctx.stroke(); ctx.restore()
            tag(ctx, W / 2, 840, "RAQUETAS DE NIEVE", GOLD, sa)
    if paw2 > 0:
        pz = 1.25 + 0.3 * ap(t, e[14], 0.8)
        bear_paw(ctx, W / 2, 820, pz, a=paw2, papillae=ap(t, e[14], 1.0))
        tag(ctx, W / 2, 1215, "BULTITOS = PAPILAS", ICE, win(t, e[14], e[18]) * paw2)
        ga = ap(t, e[18]) * paw2
        if ga > 0:
            tag(ctx, W / 2, 1215, "ANTIDESLIZANTE", GOLD, ga)
            ctx.set_source_rgba(*rgb(GOLD, ga)); ctx.set_line_width(6)
            for k in range(5):
                y = 1110 + k * 14
                ctx.move_to(W / 2 - 200 + k * 10, y); ctx.line_to(W / 2 + 200 - k * 10, y); ctx.stroke()
    if swim > 0:
        st["bg"].draw(ctx, T, glow_y=700) if False else None
        wy = 900
        polar_bear(ctx, W / 2 - 40, wy + 200, 1.15, T, walk=0, swim=1, alpha=swim)
        water(ctx, wy, T, swim)
        fa = win(t, e[22], e[25]) * swim; ha = ap(t, e[25]) * swim
        if fa > 0:
            ring(ctx, W / 2 + 140, wy + 150, 120, GOLD, fa); tag(ctx, W / 2 + 140, 700, "REMO", GOLD, fa)
        if ha > 0:
            ring(ctx, W / 2 - 230, wy + 120, 110, ICE, ha); tag(ctx, W / 2 - 230, 700, "TIMÓN", ICE, ha)
        for k in range(8):
            bx_ = (W / 2 + 200 - ((T * 120 + k * 140) % 900)); by_ = wy + 120 + 60 * math.sin(k * 2.1)
            ctx.set_source_rgba(1, 1, 1, 0.4 * swim); ctx.set_line_width(3); ctx.arc(bx_, by_ - (T * 40 + k * 17) % 80, 8 + k % 3 * 3, 0, 2 * math.pi); ctx.stroke()
    if tease > 0:
        teaser5(ctx, t, T, e[28])
    number_in(ctx, t, "#2", ICE)
    label(ctx, t, e[1], "DATO 2 · PATAS DE 30 CM", col=ICE)

# ------------------------------------------------------------------ dato 3: olfato
def scent(ctx, x0, y0, x1, y1, T, a, col=(255, 220, 140)):
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ctx.set_source_rgba(*rgb(col, a * (0.7 - 0.18 * k))); ctx.set_line_width(7 - 2 * k)
        n = 40
        for i in range(n + 1):
            u = i / n; x = lerp(x0, x1, u); y = lerp(y0, y1, u) + (18 + 10 * k) * math.sin(u * 14 - T * 5 + k * 2)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        ctx.stroke()

def scene_d3(ctx, t, T, st, e):
    arctic(ctx, T, st, aurora=0.7)
    chapter_bar(ctx, t, 2, N, col=GOLD)
    sniff = win(t, 0.0, e[5])
    dist = win(t, e[5], e[10])
    fields = win(t, e[10], e[15])
    under = win(t, e[15], e[19])
    hole = win(t, e[19], e[24])
    sea = ap(t, e[24])
    if sniff > 0:
        snow_ground(ctx, 1240, T, sniff)
        bx = W / 2 - 160
        polar_bear(ctx, bx, 1240, 1.15, T, walk=0, sniff=ap(t, e[1], 0.6), alpha=sniff)
        nx, ny = bx + (262 + 92) * 1.15, 1240 + (-196 - 42 - 50) * 1.15
        glow(ctx, nx, ny, 160, GOLD, 0.5 * ap(t, e[1]) * sniff * (0.7 + 0.3 * math.sin(T * 6)))
        scent(ctx, W + 40, ny - 220, nx + 20, ny, T, ap(t, e[1]) * sniff)
        tag(ctx, W / 2, 620, "SU SENTIDO Nº1 PARA CAZAR", GOLD, ap(t, e[2]) * sniff)
    if dist > 0:
        snow_ground(ctx, 1150, T, dist)
        polar_bear(ctx, 200, 1150, 0.5, T, walk=0, sniff=1, alpha=dist)
        seal(ctx, 900, 1150, 0.62, T, a=dist * ap(t, e[6]))
        p = eout((t - e[7]) / 1.0)
        scent(ctx, 850, 1105, lerp(850, 330, p), 1060, T, dist * ap(t, e[6]))
        arrow_h(ctx, 200, 900, 820, GOLD, dist * ap(t, e[7]), "+1 KM")
    if fields > 0:
        for k in range(10):
            a = ap(t, e[11] + 0.12 * k) * fields
            if a <= 0: continue
            col_, row = k % 2, k // 2
            x = 200 + col_ * 285; y = 520 + row * 152
            w_, h_ = 270, 130
            ctx.set_source_rgba(0.2, 0.62, 0.3, a); rrect(ctx, x - w_ / 2 + 140 * 0, y, w_, h_, 8); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.8 * a); ctx.set_line_width(3)
            ctx.rectangle(x - w_ / 2 + 8, y + 8, w_ - 16, h_ - 16); ctx.stroke()
            ctx.move_to(x, y + 8); ctx.line_to(x, y + h_ - 8); ctx.stroke(); ctx.arc(x, y + h_ / 2, 22, 0, 2 * math.pi); ctx.stroke()
        tag(ctx, 830, 760, "10 CANCHAS", GOLD, ap(t, e[11]) * fields)
        tag(ctx, 830, 860, "≈ 1 KM", GOLD, ap(t, e[13]) * fields)
    if under > 0:
        top_, bot = 900, 1200
        g = cairo.LinearGradient(0, top_, 0, bot); g.add_color_stop_rgba(0, 0.93, 0.96, 1, under); g.add_color_stop_rgba(1, 0.7, 0.8, 0.92, under)
        ctx.set_source(g); ctx.rectangle(0, top_, W, bot - top_); ctx.fill()
        ctx.set_source_rgba(0.25, 0.3, 0.42, under); _ellipse(ctx, 620, 1120, 190, 70); ctx.fill()
        seal(ctx, 620, 1160, 0.6, T, a=under)
        polar_bear(ctx, 330, top_, 0.62, T, walk=0, sniff=1, alpha=under)
        scent(ctx, 620, 1060, 450, top_ - 120, T, under * ap(t, e[16]))
        arrow_v(ctx, 960, top_ + 10, bot - 10, GOLD, under * ap(t, e[17]), "1 M")
        tag(ctx, W / 2, 620, "BAJO LA NIEVE", ICE, under * ap(t, e[15] + 0.3))
    if hole > 0:
        snow_ground(ctx, 1000, T, hole)
        ctx.set_source_rgba(0.05, 0.12, 0.25, hole); _ellipse(ctx, 640, 1080, 120, 34); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.6 * hole); ctx.set_line_width(4); _ellipse(ctx, 640, 1080, 124, 38); ctx.stroke()
        cyc = ((t - e[21]) % 3.0) / 3.0 if t > e[21] else 0
        up = math.sin(cyc * math.pi) if t > e[21] else 0
        if up > 0.05:
            ctx.save(); ctx.rectangle(0, 0, W, 1080); ctx.clip()
            ctx.translate(640, 1100 - 70 * up); ctx.rotate(-1.3)
            seal(ctx, 0, 0, 0.45, T, a=hole); ctx.restore()
        polar_bear(ctx, 270, 1100, 0.62, T, walk=0, sniff=0.3 + 0.3 * math.sin(T), alpha=hole)
        tag(ctx, 640, 700, "AGUJERO PARA RESPIRAR", ICE, hole * ap(t, e[21]))
    if sea > 0:
        polar_bear(ctx, lerp(-250, 420, eout((t - e[24]) / 2.5)), 1000 + 190 * 0.75, 0.75, T, walk=0, swim=1, alpha=sea)
        water(ctx, 1000, T, sea)
        qmarks(ctx, T, sea, [(220, 760), (500, 700), (780, 780)])
    number_in(ctx, t, "#3", GOLD)
    label(ctx, t, e[1], "DATO 3 · OLFATO · +1 KM", col=GOLD)

# ------------------------------------------------------------------ dato 4: nadadora
def scene_d4(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=800)
    chapter_bar(ctx, t, 3, N, col=(120, 200, 255))
    A = (120, 200, 255)
    wy = 1000
    compare = win(t, e[16], e[20])
    fat = win(t, e[23], e[29])
    tease = ap(t, e[29])
    swim_a = 1 - max(compare, fat, tease, win(t, e[20], e[23]))
    if swim_a > 0:
        bxs = 1.05 - 0.25 * win(t, e[7], e[16])
        polar_bear(ctx, W / 2 - 40, wy + 210 * bxs, bxs, T, walk=0, swim=1, gps=ap(t, e[5]), alpha=swim_a)
        water(ctx, wy, T, swim_a)
        for k in range(10):
            x = (W - ((T * 160 + k * 130) % (W + 100)))
            y = wy + 180 + 260 * ((k * 0.37) % 1)
            ctx.set_source_rgba(1, 1, 1, 0.3 * swim_a); ctx.set_line_width(3); ctx.arc(x, y, 6 + k % 4 * 3, 0, 2 * math.pi); ctx.stroke()
        ga = win(t, e[5], e[7]) * swim_a
        if ga > 0:
            cx, cy = W / 2 - 40 + 208 * bxs, wy + 210 * bxs - 200 * bxs
            for j in range(3):
                rr = 30 + ((T * 90 + j * 50) % 150)
                ctx.set_source_rgba(1, 0.6, 0.3, ga * (1 - (rr - 30) / 150)); ctx.set_line_width(5); ctx.arc(cx, cy, rr, 0, 2 * math.pi); ctx.stroke()
            tag(ctx, W / 2, 640, "COLLAR GPS", (255, 150, 90), ga)
        tag(ctx, W / 2, 640, "NADADOR DE RESISTENCIA", A, win(t, e[2], e[5]) * swim_a)
        ka = win(t, e[7], e[10]) * swim_a
        if ka > 0:
            v = 687 * eout((t - e[8]) / 2.2)
            big_text(ctx, "%d km" % int(round(v)), 700, 170, A, ka)
            tag(ctx, W / 2, 800, "SIN PARAR", GOLD, ka * ap(t, e[9]))
        da = win(t, e[10], e[13]) * swim_a
        if da > 0:
            for k in range(9):
                a = ap(t, e[10] + 0.15 * k) * da
                cx = 140 + k * 100
                ctx.set_source_rgba(*rgb(A, a)); ctx.arc(cx, 620, 38, 0, 2 * math.pi); ctx.fill()
                font(ctx, 36, True); s_ = str(k + 1); ctx.set_source_rgba(0.03, 0.06, 0.12, a); ctx.move_to(cx - tw(ctx, s_) / 2, 633); ctx.show_text(s_)
            tag(ctx, W / 2, 740, "9 DÍAS SEGUIDOS · ÁRTICO", A, da * ap(t, e[11]))
        pa = win(t, e[13], e[16]) * swim_a
        if pa > 0:
            big_text(ctx, "+70 km", 690, 170, GOLD, pa)
            tag(ctx, W / 2, 790, "CADA DÍA", GOLD, pa * ap(t, e[15]))
    if compare > 0:
        bars(ctx, t - e[16], [("Los Ángeles – San Francisco (en auto)", 611, (150, 160, 190)), ("La osa, nadando", 687, A)], A, y0=640)
        font(ctx, 30, True); ctx.set_source_rgba(1, 1, 1, 0.6 * compare); s_ = "KILÓMETROS"; ctx.move_to(W / 2 - tw(ctx, s_) / 2, 1080); ctx.show_text(s_)
    wa = win(t, e[20], e[23])
    if wa > 0:
        snow_ground(ctx, 1150, T, wa)
        polar_bear(ctx, W / 2 - 40, 1150, 0.9, T, walk=0, alpha=wa * 0.25)
        k = eout((t - e[21]) / 1.2)
        polar_bear(ctx, W / 2 - 40, 1150, 0.9 * (1 - 0.22 * k), T, walk=0, alpha=wa)
        big_text(ctx, "−22%", 720, 180, (255, 120, 110), wa * ap(t, e[21]))
        tag(ctx, W / 2, 820, "DE SU PESO", (255, 120, 110), wa * ap(t, e[22]))
    if fat > 0:
        # skin cross-section: fur / skin / fat / muscle
        x0, x1 = 160, 920
        layers = [("PELO", (240, 244, 248), 90), ("PIEL", (40, 40, 50), 30), ("GRASA", (250, 214, 140), 230), ("MÚSCULO", (190, 80, 80), 120)]
        y = 560
        for i, (nm, col, h) in enumerate(layers):
            a = ap(t, e[23] + 0.25 * i) * fat
            if nm == "GRASA": h = h * eout((t - e[25]) / 1.0) + 20
            ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, x0, y, x1 - x0 - 140, h, 10); ctx.fill()
            if nm == "PELO":
                ctx.set_source_rgba(0.8, 0.85, 0.9, a); ctx.set_line_width(3)
                for k in range(40): ctx.move_to(x0 + 10 + k * 15, y + h); ctx.line_to(x0 + 18 + k * 15 + 6 * math.sin(T * 2 + k), y + 6); ctx.stroke()
            font(ctx, 28, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x1 - 125, y + h / 2 + 10); ctx.show_text(nm)
            if nm == "GRASA":
                arrow_v(ctx, x0 + (x1 - x0 - 140) / 2, y + 8, y + h - 8, (120, 60, 20), a * ap(t, e[27]))
                gy = y + h / 2
                if t > e[27]:
                    font(ctx, 60, True); ctx.set_source_rgba(0.35, 0.18, 0.05, a * ap(t, e[27])); s_ = "11 cm"
                    ctx.move_to(x0 + 60, gy + 20); ctx.show_text(s_)
            y += h
    if tease > 0:
        teaser5(ctx, t, T, e[29])
        tag(ctx, W / 2, 1110, "EL MÁS SORPRENDENTE", GOLD, ap(t, e[32]))
        qmarks(ctx, T, ap(t, e[31]), [(170, 700), (830, 760)])
    number_in(ctx, t, "#4", A)
    label(ctx, t, e[1], "DATO 4 · 687 KM NADANDO", col=A)

# ------------------------------------------------------------------ dato 5: no es blanco
def hair(ctx, x, y, L, w, T, a, hollow=0.0, tilt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt + 0.04 * math.sin(T * 1.5 + x))
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55 * a); g.add_color_stop_rgba(0.3, 1, 1, 1, 0.12 * a); g.add_color_stop_rgba(0.7, 1, 1, 1, 0.1 * a); g.add_color_stop_rgba(1, 1, 1, 1, 0.5 * a)
    ctx.set_source(g); rrect(ctx, -w / 2, -L, w, L, w / 2); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.7 * a); ctx.set_line_width(2.5); rrect(ctx, -w / 2, -L, w, L, w / 2); ctx.stroke()
    if hollow > 0:
        ctx.set_source_rgba(0.6, 0.85, 1, 0.5 * a * hollow); rrect(ctx, -w / 5, -L + 20, w * 0.4, L - 40, w / 5); ctx.fill()
    ctx.restore()

def scene_d5(ctx, t, T, st, e):
    arctic(ctx, T, st, aurora=1.0)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    skin = win(t, e[3] - 0.2, e[5], 0.8)
    hairs = win(t, e[5], e[13])
    light = win(t, e[13], e[18])
    nose = win(t, e[18], e[24])
    sun = ap(t, e[24])
    bear_a = 1 - max(hairs, light * 0.0)
    if bear_a > 0 and nose == 0 and light == 0 and sun == 0:
        snow_ground(ctx, 1240, T, bear_a)
        polar_bear(ctx, W / 2 - 40, 1240, 1.15, T, walk=0, fur=1 - skin, alpha=bear_a)
        tag(ctx, W / 2, 700, "¿BLANCO?", GOLD, win(t, e[1], e[3]) * bear_a)
        if t > e[2] and t < e[3] + 0.3:
            ctx.set_source_rgba(1, 0.35, 0.3, win(t, e[2], e[3] + 0.3)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            p = eout((t - e[2]) / 0.4)
            ctx.move_to(W / 2 - 60, 500); ctx.line_to(W / 2 - 60 + 120 * p, 500 + 120 * p); ctx.stroke()
            ctx.move_to(W / 2 + 60, 500); ctx.line_to(W / 2 + 60 - 120 * p, 500 + 120 * p); ctx.stroke()
        tag(ctx, W / 2, 640, "PIEL NEGRA", GOLD, win(t, e[3] + 0.3, e[5]) * bear_a)
    if hairs > 0:
        ctx.set_source_rgba(0.14, 0.14, 0.18, hairs); ctx.rectangle(0, 1150, W, 120); ctx.fill()
        tag(ctx, W / 2, 1220, "PIEL NEGRA", GOLD, hairs)
        zoom_h = 1 - ap(t, e[9], 0.6)
        for k in range(7):
            x = 170 + k * 125
            hair(ctx, x, 1150, 560 + 30 * math.sin(k * 1.7), 54, T, hairs * zoom_h * ap(t, e[5] + 0.1 * k), tilt=0.08 * (k - 3))
        tag(ctx, W / 2, 520, "CADA PELO: TRANSPARENTE", ICE, ap(t, e[7]) * zoom_h * hairs)
        ha = ap(t, e[9], 0.6) * hairs
        if ha > 0:
            hair(ctx, W / 2 - 200, 1150, 600, 150, T, ha, hollow=ap(t, e[11]))
            cx, cy = W / 2 + 200, 820
            ctx.set_source_rgba(1, 1, 1, 0.25 * ha); ctx.arc(cx, cy, 150, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.8 * ha); ctx.set_line_width(5); ctx.arc(cx, cy, 150, 0, 2 * math.pi); ctx.stroke()
            ho = ap(t, e[11])
            ctx.set_source_rgba(0.04, 0.06, 0.12, ha * ho); ctx.arc(cx, cy, 70 * eout((t - e[11]) / 0.6), 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(0.6, 0.85, 1, ha * ho); ctx.set_line_width(3); ctx.arc(cx, cy, 70 * eout((t - e[11]) / 0.6), 0, 2 * math.pi); ctx.stroke()
            tag(ctx, cx, 1030, "CORTE", ICE, ha)
            tag(ctx, W / 2, 520, "PELOS HUECOS", GOLD, ho)
    if light > 0:
        snow_ground(ctx, 1240, T, light)
        polar_bear(ctx, W / 2 - 40, 1240, 1.0, T, walk=0, fur=ap(t, e[13], 0.8), alpha=light)
        # incoming light rays and reflections
        for k in range(5):
            x = 260 + k * 140
            p = clamp((t - e[14] - 0.15 * k) / 0.6)
            yy = lerp(450, 1000, p)
            ctx.set_source_rgba(1, 0.95, 0.6, 0.85 * light); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(x - 120, 450); ctx.line_to(lerp(x - 120, x, p), yy); ctx.stroke()
            if p >= 1:
                q = clamp((t - e[14] - 0.15 * k - 0.6) / 0.5)
                ctx.set_source_rgba(1, 1, 1, 0.8 * light); ctx.move_to(x, 1000); ctx.line_to(x + 120 * q, 1000 - 400 * q); ctx.stroke()
        tag(ctx, W / 2, 640 - 120, "REFLEJA LA LUZ", GOLD, ap(t, e[14]) * light)
        snowflake(ctx, 900, 620, 50, ap(t, e[16]) * light, T * 0.5)
        tag(ctx, W / 2, 640, "COMO EL HIELO", ICE, ap(t, e[16]) * light)
    if nose > 0:
        snow_ground(ctx, 1260, T, nose)
        s_ = lerp(1.0, 1.9, eout((t - e[18]) / 1.0))
        bx = lerp(W / 2 - 40, W / 2 - 520, eout((t - e[18]) / 1.0))
        polar_bear(ctx, bx, 1260, s_, T, walk=0, alpha=nose)
        nx, ny = bx + (262 + 92) * s_, 1260 + (-196 + 8) * s_
        ring(ctx, nx, ny, 70 + 6 * math.sin(T * 5), GOLD, nose * ap(t, e[21]))
        tag(ctx, W / 2, 560, "LA NARIZ = PIEL NEGRA", GOLD, nose * ap(t, e[22]))
        qmarks(ctx, T, win(t, e[18], e[20]) * nose, [(840, 640)])
    if sun > 0:
        snow_ground(ctx, 1240, T, sun)
        sx, sy = 880, 560
        glow(ctx, sx, sy, 260, (255, 200, 90), 0.6 * sun)
        ctx.set_source_rgba(1, 0.85, 0.4, sun); ctx.arc(sx, sy, 80, 0, 2 * math.pi); ctx.fill()
        ctx.save(); ctx.translate(sx, sy); ctx.rotate(T * 0.4)
        ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(12):
            ctx.move_to(110, 0); ctx.line_to(150, 0); ctx.stroke(); ctx.rotate(math.pi / 6)
        ctx.restore()
        heat = ap(t, e[25], 0.8)
        polar_bear(ctx, W / 2 - 120, 1240, 0.95, T, walk=0, fur=1 - 0.7 * heat * (0.6 + 0.4 * math.sin(T * 2)), alpha=sun)
        glow(ctx, W / 2 - 100, 1050, 340, (255, 140, 60), 0.4 * heat)
        for k in range(4):
            p = ((T * 0.8 + k * 0.25) % 1.0)
            ctx.set_source_rgba(1, 0.8, 0.4, 0.8 * sun * (1 - p)); ctx.set_line_width(5)
            ctx.move_to(lerp(sx - 60, 560, p) + k * 30, lerp(sy + 60, 960, p)); ctx.line_to(lerp(sx - 60, 560, p) + k * 30 - 30, lerp(sy + 60, 960, p) + 40); ctx.stroke()
        tag(ctx, 420, 600, "ABSORBE CALOR", (255, 160, 80), heat)
    number_in(ctx, t, "#5", GOLD)
    label(ctx, t, e[1], "DATO 5 · NO ES BLANCO", col=GOLD)

def build(EV):
    return [
        ("hook", BG((18, 36, 72), (4, 8, 20), (140, 200, 255), 41), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((22, 40, 78), (6, 10, 24), (150, 205, 255), 42), lambda ctx, t, T, st: scene_d1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((16, 48, 70), (4, 12, 22), (120, 220, 230), 43), lambda ctx, t, T, st: scene_d2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((36, 30, 70), (8, 8, 20), (240, 190, 90), 44), lambda ctx, t, T, st: scene_d3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((10, 50, 90), (2, 10, 26), (90, 190, 255), 45), lambda ctx, t, T, st: scene_d4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((40, 26, 60), (8, 6, 16), (240, 190, 90), 46), lambda ctx, t, T, st: scene_d5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][5])),
    ]
