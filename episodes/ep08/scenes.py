"""Episode 8: 5 datos increíbles sobre el colibrí (single-animal deep dive, famous animal)."""
from render_lib import *

GOLD = (240, 190, 90)
GREEN = (120, 230, 160)
SKY = (130, 200, 255)
ORANGE = (255, 170, 90)
RED = (255, 96, 110)
PINK = (255, 90, 170)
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

def arrow_dir(ctx, x, y, dx, dy, col, a, L=120):
    if a <= 0: return
    n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    x1, y1 = x + ux * L, y + uy * L
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y); ctx.line_to(x1, y1); ctx.stroke()
    px, py = -uy, ux
    ctx.move_to(x1 + ux * 26, y1 + uy * 26); ctx.line_to(x1 + px * 30, y1 + py * 30); ctx.line_to(x1 - px * 30, y1 - py * 30); ctx.close_path(); ctx.fill()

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
    ctx.save(); ctx.translate(W / 2, 800); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a * (0.8 + 0.2 * math.sin(T * 4)))
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, "#5") / 2, 30); ctx.show_text("#5")
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

def garden(ctx, T, st, night=0.0, glow_y=950):
    st["bg"].draw(ctx, T, glow_y=glow_y)
    # leaf silhouettes on the sides
    r = random.Random(8)
    for k in range(9):
        side = k % 2
        x = (-30 if side == 0 else W + 30) + r.uniform(-40, 40)
        y = 1250 - k * 95 + r.uniform(-20, 20)
        ang = (0.6 if side == 0 else math.pi - 0.6) + r.uniform(-0.4, 0.4) + 0.05 * math.sin(T * 0.9 + k)
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(150 + r.uniform(0, 60), 46)
        ctx.arc(0.8, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(0.05, 0.22, 0.14, 0.55); ctx.fill()
    if night > 0:
        ctx.set_source_rgba(0.02, 0.03, 0.10, 0.72 * night); ctx.paint()
        r = random.Random(3)
        for i in range(60):
            x, y = r.uniform(0, W), r.uniform(80, 1250)
            ctx.set_source_rgba(1, 1, 1, night * (0.3 + 0.3 * math.sin(T * 2 + i))); ctx.arc(x, y, r.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()
        glow(ctx, 860, 560, 180, (220, 230, 255), 0.35 * night)
        ctx.set_source_rgba(0.95, 0.95, 0.88, night); ctx.arc(860, 560, 60, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.02, 0.03, 0.10, night); ctx.arc(885, 545, 55, 0, 2 * math.pi); ctx.fill()

def hb_inverted(ctx, x, y, s, T, k, **kw):
    """Hummingbird rotated around its long axis: k=0 normal, k=1 upside down."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1, math.cos(math.pi * k) if abs(math.cos(math.pi * k)) > 0.08 else 0.08)
    hummingbird(ctx, 0, 0, s, T, **kw); ctx.restore()

def bee(ctx, x, y, s, T, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.push_group()
    for k in (-1, 1):
        ctx.set_source_rgba(0.85, 0.92, 1, 0.55); ctx.save(); ctx.translate(-6 * k, -40); ctx.rotate(0.5 * k + 0.4 * math.sin(T * 40)); ctx.scale(26, 40); ctx.arc(0, -0.6, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(1, 0.8, 0.2, 1); ctx.save(); ctx.scale(60, 40); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.06, 1)
    for sx in (-28, -4, 20): rrect(ctx, sx, -38, 12, 76, 6); ctx.fill()
    ctx.arc(62, -4, 20, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(68, -10, 5, 0, 2 * math.pi); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def battery(ctx, x, y, frac, a=1.0, blink=0.0, T=0.0):
    if a <= 0: return
    col = mix((255, 80, 80), (120, 230, 140), clamp((frac - 0.15) / 0.6))
    ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.set_line_width(8); rrect(ctx, x - 150, y - 70, 300, 140, 22); ctx.stroke()
    rrect(ctx, x + 154, y - 28, 22, 56, 8); ctx.fill()
    al = a * (1 - blink * (0.5 + 0.5 * math.sin(T * 14)))
    ctx.set_source_rgba(*rgb(col, al)); rrect(ctx, x - 136, y - 56, max(14, 272 * frac), 112, 12); ctx.fill()

def ecg(ctx, y, T, rate, col, a, amp=90):
    """Scrolling heartbeat line; rate = beats drawn per second."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    period = 1.0 / rate
    for i in range(0, W + 1, 4):
        tt = (i / W) * 2.2 - T * 1.0  # 2.2 "seconds" across the screen
        ph = (tt % period) / period
        v = 0.0
        if 0.40 < ph < 0.46: v = -1.0 * math.sin((ph - 0.40) / 0.06 * math.pi)
        elif 0.46 < ph < 0.52: v = 0.45 * math.sin((ph - 0.46) / 0.06 * math.pi)
        yy = y + v * amp
        ctx.line_to(i, yy) if i else ctx.move_to(i, yy)
    ctx.stroke()

def finger(ctx, x0, x1, y, a=1.0):
    if a <= 0: return
    ctx.push_group()
    g = cairo.LinearGradient(0, y - 70, 0, y + 70)
    g.add_color_stop_rgba(0, 0.94, 0.76, 0.62, 1); g.add_color_stop_rgba(1, 0.80, 0.58, 0.46, 1)
    ctx.set_source(g); rrect(ctx, x0, y - 70, x1 - x0, 140, 70); ctx.fill()
    ctx.set_source_rgba(1, 0.88, 0.84, 1); rrect(ctx, x1 - 130, y - 54, 104, 84, 36); ctx.fill()
    ctx.set_source_rgba(0.6, 0.42, 0.34, 0.6); ctx.set_line_width(4)
    for xx in (x1 - 260, x1 - 470):
        ctx.move_to(xx, y - 40); ctx.curve_to(xx - 10, y - 10, xx - 10, y + 10, xx, y + 40); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def cuba(ctx, x, y, a=1.0):
    if a <= 0: return
    pts = [(-260, 10), (-230, -20), (-150, -30), (-60, -26), (20, -14), (110, -4), (190, 14), (250, 30), (270, 50), (220, 56),
           (150, 40), (60, 30), (-40, 20), (-130, 22), (-210, 34), (-262, 30)]
    ctx.save(); ctx.translate(x, y); ctx.scale(1.2, 1.4)
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgba(0.45, 0.78, 0.5, a); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()
    # pin
    px, py = x - 60, y - 40
    ctx.set_source_rgba(*rgb(RED, a)); ctx.arc(px, py - 60, 28, 0, 2 * math.pi); ctx.fill()
    ctx.move_to(px - 24, py - 48); ctx.line_to(px, py); ctx.line_to(px + 24, py - 48); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(px, py - 60, 10, 0, 2 * math.pi); ctx.fill()

def zzz(ctx, x, y, T, a):
    if a <= 0: return
    for k in range(3):
        ph = (T * 0.6 + k / 3) % 1
        font(ctx, 40 + 20 * ph, True); ctx.set_source_rgba(1, 1, 1, a * math.sin(ph * math.pi))
        ctx.move_to(x + 50 * ph, y - 140 * ph); ctx.show_text("z")

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    garden(ctx, T, st)
    show5 = ap(t, e[8])
    jet = win(t, e[3], e[7])
    k_in = eout(t / 1.0)
    bx = lerp(-200, W / 2, k_in) - 180 * jet
    by = 840 + 14 * math.sin(T * 2.1)
    s = 1.45 + 0.35 * ap(t, e[7], 0.5) * (1 - show5)
    by = lerp(by, 1060, show5); s = lerp(s, 1.0, show5)
    glow(ctx, bx, by, 300 * s, GREEN, 0.35)
    hummingbird(ctx, bx, by, s, T)
    flower(ctx, 900, 800, 1.1, T, a=ap(t, e[7]) * (1 - show5))
    tag(ctx, bx + 40, by + 150, "MENOS DE 2 GRAMOS", GREEN, win(t, e[2], e[3] + 0.6))
    if jet > 0:
        jx = lerp(1150, 790, eout((t - e[3]) / 0.8))
        jet_icon(ctx, jx, 640 + 8 * math.sin(T * 3), 1.0, a=jet)
        tag(ctx, 790, 790, "PILOTO DE CAZA", SKY, jet * ap(t, e[5]))
        big_text(ctx, "VS", 900, 90, GOLD, jet * ap(t, e[4]), x=W / 2 + 60)
    if show5 > 0:
        xs = [160, 350, 540, 730, 920]
        for k in range(5):
            a = ap(t, e[8] + 0.18 * k)
            last = k == 4
            dim = 1 - 0.55 * ap(t, e[10]) * (not last)
            cx, cy = xs[k], 660
            col = GOLD if last else GREEN
            gl = 1 + (0.8 * ap(t, e[10]) * (0.8 + 0.2 * math.sin(T * 5)) if last else 0)
            glow(ctx, cx, cy, 120 * gl, col, 0.35 * a * dim)
            ctx.set_source_rgba(0.05, 0.07, 0.12, 0.85 * a); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(col, a * dim)); ctx.set_line_width(6); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.stroke()
            font(ctx, 70, True); s_ = "?" if (last and t > e[10]) else str(k + 1)
            ctx.set_source_rgba(1, 1, 1, a * dim); ctx.move_to(cx - tw(ctx, s_) / 2, cy + 25); ctx.show_text(s_)
    label(ctx, t, e[7], "5 DATOS · EL COLIBRÍ", col=GREEN)

# ------------------------------------------------------------------ dato 1: el más pequeño
PALS = [HUMMER, ANNA, BEE_H,
        dict(HUMMER, gorget=(255, 140, 40), back=(200, 120, 60), back_d=(140, 80, 40)),
        dict(HUMMER, gorget=(150, 90, 255), back=(70, 140, 200), back_d=(40, 80, 140)),
        dict(HUMMER, gorget=(255, 220, 60), back=(60, 160, 90), back_d=(30, 100, 60))]

def scene_d1(ctx, t, T, st, e):
    garden(ctx, T, st)
    chapter_bar(ctx, t, 0, N, col=GREEN)
    grid = win(t, e[19], e[23])
    fly_off = ap(t, e[23], 1.0)
    main_a = 1 - grid
    # main bird position / size by phase
    bx, by, s = W / 2, 820, 1.6
    if t < 1.6: by = lerp(1060, 820, ap(t, 1.2, 0.5)); s = lerp(1.0, 1.6, ap(t, 1.2, 0.5))
    if e[4] <= t < e[7]: s = lerp(1.6, 1.2, ap(t, e[4])); by = lerp(820, 740, ap(t, e[4]))
    if e[7] - 0.3 <= t < e[7] + 0.3: by = lerp(740, 820, ap(t, e[7] - 0.3)); s = lerp(1.2, 1.6, ap(t, e[7] - 0.3))
    if e[14] <= t: s = lerp(1.6, 1.1, ap(t, e[14])); by = lerp(820, 700, ap(t, e[14]))
    if e[19] <= t: s, by = 1.1, 700
    by += 10 * math.sin(T * 2.3)
    bx += lerp(0, 900, fly_off * fly_off)
    glow(ctx, bx, by, 280 * s, GREEN, 0.3 * main_a)
    hummingbird(ctx, bx, by, s, T, pal=BEE_H, a=main_a * (1 - ap(t, 0.1, 0.2) * (1 - ap(t, 1.2))) if t < 1.6 else main_a)
    number_in(ctx, t, "#1", GREEN)
    tag(ctx, W / 2, 1110, "EL AVE MÁS PEQUEÑA", GOLD, win(t, e[1], e[4]))
    # Cuba
    ca = win(t, e[4], e[7])
    cuba(ctx, W / 2 + 20, 1090, ca)
    tag(ctx, W / 2, 1235, "ZUNZUNCITO", GREEN, ca * ap(t, e[5]))
    tag(ctx, W / 2 + 250, 1000, "CUBA", GREEN, ca * ap(t, e[6]))
    # ruler 5,7 cm
    ra = win(t, e[7], e[11] + 0.6)
    if ra > 0:
        x0, x1 = W / 2 - 132 * 1.6, W / 2 + 208 * 1.6
        p = eout((t - e[8] + 0.2) / 0.8)
        arrow_h(ctx, x0, lerp(x0 + 1, x1, p), 1010, GREEN, ra, "5,7 CM" if p > 0.6 else None)
        tag(ctx, 790, 1110, "PICO", GOLD, ra * ap(t, e[9] + 0.3))
        tag(ctx, 310, 1110, "COLA", GOLD, ra * ap(t, e[9] + 0.5))
    big_text(ctx, "1,6 g", 1230, 120, GOLD, win(t, e[11], e[12]))
    # finger
    fa = win(t, e[12], e[14])
    if fa > 0:
        finger(ctx, W / 2 - 132 * 1.6 - 60, W / 2 + 208 * 1.6 + 120, 1060, fa)
        tag(ctx, W / 2, 1200, "TU DEDO ÍNDICE", GOLD, fa * ap(t, e[13]))
    # Guinness record
    ga = win(t, e[14], e[19])
    if ga > 0:
        sc = pop(t, e[14])
        ctx.save(); ctx.translate(W / 2, 1010); ctx.scale(sc, sc)
        glow(ctx, 0, 0, 220, GOLD, 0.45 * ga)
        ctx.set_source_rgba(*rgb(GOLD, ga)); ctx.arc(0, 0, 105, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.35, 0.25, 0.08, ga); ctx.set_line_width(6); ctx.arc(0, 0, 86, 0, 2 * math.pi); ctx.stroke()
        font(ctx, 56, True); s_ = "1,6 g"; ctx.move_to(-tw(ctx, s_) / 2, 20); ctx.show_text(s_)
        ctx.restore()
        tag(ctx, W / 2, 1200, "RÉCORD · LÍMITE DE PESO", GOLD, ga * ap(t, e[15]))
    # species grid
    if grid > 0:
        big_text(ctx, "+330 ESPECIES", 580, 90, GREEN, grid * ap(t, e[20]))
        for k in range(12):
            gx = 190 + (k % 4) * 233; gy = 760 + (k // 4) * 165
            a = grid * ap(t, e[19] + 0.08 * k)
            hummingbird(ctx, gx + 6 * math.sin(T * 2 + k), gy, 0.48 * pop(t, e[19] + 0.08 * k), T + k * 0.37, pal=PALS[k % 6], a=a, flip=(k % 2 == 1))
        tag(ctx, W / 2, 1240, "SOLO EN AMÉRICA", GOLD, grid * ap(t, e[22]))
    label(ctx, t, e[0], "DATO 1 · EL MÁS PEQUEÑO", col=GREEN)

# ------------------------------------------------------------------ dato 2: su vuelo
def scene_d2(ctx, t, T, st, e):
    garden(ctx, T, st)
    chapter_bar(ctx, t, 1, N, col=SKY)
    tease = ap(t, e[22])
    bat_a = win(t, e[18], e[22])
    still = win(t, e[10], e[14])
    moves = win(t, e[14], e[18])
    # base pose
    bx, by, s, blur = W / 2 - 40, 900, 1.5, 0.6
    if t < 1.6: by = 1060; s = 1.0
    if e[2] - 0.3 <= t < e[5]: s = lerp(1.5, 2.0, ap(t, e[2] - 0.3)); by = 930
    if e[5] <= t < e[8]: s, by, blur = 2.0, 930, 1.0
    if e[8] <= t < e[10]: s = lerp(2.0, 1.4, ap(t, e[8])); bx = lerp(W / 2 - 40, 380, ap(t, e[8])); by = 900
    if still > 0 or (e[10] <= t < e[14]): bx, by, s = 420, 840, 1.3
    bob = 12 * math.sin(T * 2.3) * (1 - still)
    inv = 0.0
    if e[14] <= t < e[18]:
        bx, by, s = 560, 860, 1.2
        bx -= 220 * ap(t, e[15], 0.6) - 220 * ap(t, e[16], 0.4)
        by -= 200 * ap(t, e[16], 0.6) - 200 * ap(t, e[17], 0.4)
        inv = ap(t, e[17], 0.7)
    if e[18] <= t: bx, by, s = W / 2, 720, 1.0
    if t > 1.6 or t < 0.1:
        if moves > 0: hb_inverted(ctx, bx, by, s, T, inv, blur=blur, a=1 - tease)
        else: hummingbird(ctx, bx, by + bob, s, T, blur=blur, a=1 - tease, wing_rate=9 + 6 * ap(t, e[5]) * (t < e[8]))
    else:
        hummingbird(ctx, bx, by + bob, s, T, blur=blur, a=ap(t, 1.2, 0.3))
    number_in(ctx, t, "#2", SKY)
    # wingbeat counter
    ca = win(t, e[3], e[8])
    if ca > 0:
        v = int(round(80 * eout((t - e[3]) / 1.0)))
        big_text(ctx, "%d / SEG" % v, 1230, 100, SKY, ca)
    tag(ctx, W / 2, 1120, "¡UN BORRÓN!", GOLD, win(t, e[7], e[8]))
    # bee + buzz
    ba = win(t, e[8], e[10])
    if ba > 0:
        bee(ctx, 820, 620 + 12 * math.sin(T * 5), 1.2, T, ba * ap(t, e[9]))
        for k in range(3):
            ph = (T * 1.5 + k / 3) % 1
            ctx.set_source_rgba(1, 1, 1, ba * (1 - ph) * 0.7); ctx.set_line_width(5)
            ctx.arc(700, 880, 60 + 140 * ph, -0.6, 0.6); ctx.stroke()
        tag(ctx, 800, 1100, "ZZZ… ZUMBIDO", GOLD, ba)
    # hovering perfectly still
    if still > 0:
        flower(ctx, 860, 830, 1.2, T, a=still)
        ctx.set_source_rgba(*rgb(SKY, still * 0.9)); ctx.set_line_width(4); ctx.set_dash([18, 14], T * 20)
        ctx.arc(440, 820, 230, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        for ang in range(4):
            aa = ang * math.pi / 2
            ctx.move_to(440 + 200 * math.cos(aa), 820 + 200 * math.sin(aa)); ctx.line_to(440 + 260 * math.cos(aa), 820 + 260 * math.sin(aa)); ctx.stroke()
        tag(ctx, W / 2, 1150, "QUIETA EN EL AIRE", SKY, still * ap(t, e[12]))
    # direction arrows
    if moves > 0:
        arrow_dir(ctx, 760, 1120, -1, 0, SKY, moves * win(t, e[15], e[16]), L=200)
        tag(ctx, 660, 1210, "ATRÁS", SKY, moves * win(t, e[15], e[16]))
        arrow_dir(ctx, 880, 1000, 0, -1, SKY, moves * win(t, e[16], e[17]), L=200)
        tag(ctx, 880, 1210, "ARRIBA", SKY, moves * win(t, e[16], e[17]))
        tag(ctx, W / 2, 1210, "BOCA ABAJO", GOLD, moves * ap(t, e[17] + 0.3))
    # energy battery
    if bat_a > 0:
        frac = lerp(1.0, 0.12, eout((t - e[18] - 0.2) / 1.6))
        battery(ctx, W / 2, 1060, frac, bat_a, blink=ap(t, e[19] + 0.6), T=T)
        tag(ctx, W / 2, 1210, "ENERGÍA", ORANGE, bat_a)
    teaser5(ctx, t, T, e[22])
    label(ctx, t, e[0], "DATO 2 · SU VUELO", col=SKY)

# ------------------------------------------------------------------ dato 3: su hambre
def scene_d3(ctx, t, T, st, e):
    night = ap(t, e[24], 0.8)
    garden(ctx, T, st, night=night)
    chapter_bar(ctx, t, 2, N, col=ORANGE)
    eq = win(t, e[2], e[6])
    fl = win(t, e[6], e[10])
    tongue_ = win(t, e[10], e[14])
    hum = win(t, e[14], e[18])
    plates = win(t, e[18], e[21])
    danger = win(t, e[21], e[24])
    # intro bird
    if t < e[2]:
        hummingbird(ctx, W / 2, lerp(1060, 860, ap(t, 1.3, 0.5)) + 10 * math.sin(T * 2), lerp(1.0, 1.5, ap(t, 1.3, 0.5)), T, a=1 - ap(t, e[2] - 0.3))
    number_in(ctx, t, "#3", ORANGE)
    if eq > 0:
        hummingbird(ctx, 300, 860 + 10 * math.sin(T * 2), 1.0, T, a=eq)
        big_text(ctx, "=", 900, 140, ORANGE, eq * ap(t, e[3]), x=560)
        for k in range(2):
            a = eq * ap(t, e[3] + 0.2 * k)
            drop(ctx, 740 + 170 * k, 840, 0.9 * pop(t, e[3] + 0.2 * k), (255, 190, 90), a)
        tag(ctx, W / 2, 1120, "×2 SU PESO · CADA DÍA", GOLD, eq * ap(t, e[3] + 0.4))
        tag(ctx, W / 2, 1210, "O MÁS", ORANGE, eq * ap(t, e[5]))
    if fl > 0:
        r = random.Random(4)
        cols = [(232, 60, 110), (255, 140, 60), (200, 80, 220), (255, 90, 90)]
        for k in range(14):
            x, y = r.uniform(140, 940), r.uniform(560, 1160)
            flower(ctx, x, y, 0.55 * pop(t, e[6] + 0.06 * k), T + k, col=cols[k % 4], a=fl * ap(t, e[6] + 0.06 * k), stem=False, ang=r.uniform(-0.5, 0.5))
        ia = fl * ap(t, e[8])
        r2 = random.Random(9)
        for k in range(90):
            cx, cy = r2.uniform(100, 980), r2.uniform(540, 1200)
            x = cx + 30 * math.sin(T * r2.uniform(2, 5) + k); y = cy + 20 * math.cos(T * r2.uniform(2, 5) + k)
            ctx.set_source_rgba(0.12, 0.1, 0.08, ia * 0.9); ctx.arc(x, y, 4, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, ia * 0.5); ctx.arc(x - 3, y - 4, 3, 0, 2 * math.pi); ctx.fill()
        hummingbird(ctx, W / 2, 860 + 10 * math.sin(T * 2), 1.0, T, a=fl)
        tag(ctx, W / 2, 1120, "CIENTOS DE FLORES", ORANGE, fl * win(t, e[6], e[8]))
        tag(ctx, W / 2, 1120, "MILES DE INSECTOS", GOLD, fl * ap(t, e[8]))
    if tongue_ > 0:
        tg = 0.5 + 0.5 * math.sin(T * 2 * math.pi * 2.2)
        hummingbird(ctx, 300, 860, 2.1, T, a=tongue_, tongue=tg, blur=0.8)
        flower(ctx, 840, 818, 1.6, T * 0, a=tongue_, stem=False)
        v = int(round(13 * eout((t - e[12]) / 0.8)))
        if t > e[12]: big_text(ctx, "%d / SEG" % v, 1230, 100, ORANGE, tongue_)
        tag(ctx, W / 2, 1110, "SU LENGUA", ORANGE, tongue_ * win(t, e[10], e[12]))
    if hum > 0:
        person_icon(ctx, W / 2, 1200, 2.3 * pop(t, e[14]), (255, 210, 150), hum)
        v = int(round(155000 * eout((t - e[16]) / 1.2)))
        s_ = "{:,}".format(v).replace(",", ".") + " kcal"
        if t > e[15]: big_text(ctx, s_, 690, 100, ORANGE, hum)
        tag(ctx, W / 2, 1260 - 30, "SI FUERA HUMANO", GOLD, hum * ap(t, e[14] + 0.3)) if False else None
    if plates > 0:
        for k in range(70):
            px = 150 + (k % 10) * 87; py = 600 + (k // 10) * 86
            a = plates * ap(t, e[18] + 0.012 * k, 0.15)
            ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.arc(px, py, 32, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(ORANGE, a)); ctx.arc(px, py, 20, 0, 2 * math.pi); ctx.fill()
        tag(ctx, W / 2, 1230, "×70 LO QUE COMES TÚ", GOLD, plates * ap(t, e[19]))
    if danger > 0:
        cx, cy = W / 2, 780
        ctx.set_source_rgba(1, 1, 1, danger); ctx.set_line_width(10); ctx.arc(cx, cy, 150, 0, 2 * math.pi); ctx.stroke()
        for (L, sp) in ((110, 6.0), (80, 0.6)):
            aa = (t - e[21]) * sp - math.pi / 2
            ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(cx, cy); ctx.line_to(cx + L * math.cos(aa), cy + L * math.sin(aa)); ctx.stroke()
        battery(ctx, W / 2, 1080, 0.08, danger, blink=1.0, T=T)
        tag(ctx, W / 2, 1220, "¡PELIGRO!", RED, danger * ap(t, e[23]))
    if night > 0:
        hummingbird(ctx, W / 2 - 80, 900 + 10 * math.sin(T * 2), 1.3, T, a=night)
        qmarks(ctx, T, night * ap(t, e[25]), [(180, 700), (820, 900), (250, 1120)])
    label(ctx, t, e[0], "DATO 3 · SU HAMBRE", col=ORANGE)

# ------------------------------------------------------------------ dato 4: su corazón
def scene_d4(ctx, t, T, st, e):
    night = win(t, e[13] - 0.2, e[26], 0.6)
    garden(ctx, T, st, night=night)
    chapter_bar(ctx, t, 3, N, col=RED)
    big = win(t, e[2] - 0.4, e[6])
    split = win(t, e[6], e[8])
    xray = win(t, e[8], e[13] - 0.2)
    tease = ap(t, e[29])
    if t < e[2] - 0.4:
        hummingbird(ctx, W / 2, lerp(1060, 860, ap(t, 1.3, 0.5)) + 10 * math.sin(T * 2), lerp(1.0, 1.5, ap(t, 1.3, 0.5)), T, a=1 - ap(t, e[2] - 0.7))
    number_in(ctx, t, "#4", RED)
    if big > 0:
        beat = 1 + 0.12 * max(0, math.sin(T * 2 * math.pi * 5))
        glow(ctx, W / 2, 780, 320, RED, 0.4 * big)
        heart(ctx, W / 2, 800, 3.6 * beat * pop(t, e[2] - 0.4), RED, big)
        ecg(ctx, 1060, T, 6.0, RED, big * 0.9)
        v = int(round(1200 * eout((t - e[4]) / 1.0)))
        if t > e[4]: big_text(ctx, "{:,}".format(v).replace(",", ".") + " LPM", 1240, 90, RED, big)
    if split > 0:
        b1 = 1 + 0.12 * max(0, math.sin(T * 2 * math.pi * 5)); b2 = 1 + 0.12 * max(0, math.sin(T * 2 * math.pi * 1.15))
        heart(ctx, 300, 800, 2.4 * b1, RED, split); heart(ctx, 780, 800, 2.4 * b2, (230, 130, 140), split)
        big_text(ctx, "1.200", 1040, 90, RED, split, x=300); big_text(ctx, "70", 1040, 90, (230, 130, 140), split * ap(t, e[7]), x=780)
        tag(ctx, 300, 1150, "COLIBRÍ", RED, split); tag(ctx, 780, 1150, "TÚ", (230, 130, 140), split * ap(t, e[7]))
    if xray > 0:
        bx, by = W / 2 - 60, 850
        hummingbird(ctx, bx, by + 8 * math.sin(T * 2), 2.0, T, a=xray, blur=0.8)
        beat = 1 + 0.15 * max(0, math.sin(T * 2 * math.pi * 5))
        glow(ctx, bx + 40, by + 10, 140, RED, 0.7 * xray)
        heart(ctx, bx + 40, by + 16, 0.75 * beat, RED, xray)
        tag(ctx, W / 2, 1150, "≈2,5 % DE SU PESO", GOLD, xray * ap(t, e[9]))
        tag(ctx, W / 2, 1230, "EL MÁS GRANDE · EN PROPORCIÓN", RED, xray * ap(t, e[11]))
    if night > 0 or (e[13] <= t < e[29]):
        na = win(t, e[13] - 0.2, e[29], 0.4)
        wake = ap(t, e[26] + 0.3, 0.6); fly = ap(t, e[27] + 0.2, 1.0)
        frost = win(t, e[21], e[26], 0.5)
        branch(ctx, 120, 1110, 980, 1090, na * (1 - fly))
        s = 1.7
        hx, hy = 560 + 400 * fly * fly, 1102 - 48 * s - 520 * fly
        hummingbird(ctx, hx, hy, s, T, a=na, perch=1 - fly, eyes=wake, blur=0.6, pal=dict(HUMMER, belly=mix(HUMMER["belly"], (200, 225, 255), frost)))
        if frost > 0:
            glow(ctx, hx, hy, 260, (170, 210, 255), 0.45 * frost)
            for k in range(26):
                r = random.Random(k)
                x0 = r.uniform(60, W - 60); sp = r.uniform(60, 140)
                y = (r.uniform(0, 800) + T * sp) % 800 + 480
                snowflake(ctx, x0 + 20 * math.sin(T + k), y, r.uniform(8, 16), 0.7 * frost, T * 0.5 + k)
        zzz(ctx, hx + 100, hy - 60, T, na * (1 - wake) * ap(t, e[15]))
        tag(ctx, W / 2, 1220, "LETARGO", SKY, na * win(t, e[15], e[16]))
        # readouts
        ra = win(t, e[16], e[18]) * na
        if ra > 0:
            v = int(round(lerp(1200, 40, eout((t - e[17]) / 1.2))))
            heart(ctx, 330, 640, 0.9, RED, ra)
            big_text(ctx, "{:,}".format(v).replace(",", ".") + " LPM", 680, 90, RED, ra, x=W / 2 + 90)
            ecg(ctx, 1230, T, lerp(6.0, 0.7, ap(t, e[17], 1.0)), RED, ra * 0.7, amp=40)
        ma = win(t, e[18], e[21]) * na
        if ma > 0:
            p = lerp(1.0, 0.05, eout((t - e[19]) / 1.2))
            font(ctx, 36, True); ctx.set_source_rgba(1, 1, 1, ma); s_ = "METABOLISMO"; ctx.move_to(W / 2 - spaced_w(ctx, s_, 3) / 2, 580); spaced(ctx, s_, W / 2 - spaced_w(ctx, s_, 3) / 2, 580, 3)
            ctx.set_source_rgba(1, 1, 1, 0.12 * ma); rrect(ctx, 140, 620, 800, 60, 30); ctx.fill()
            ctx.set_source_rgba(*rgb(ORANGE, ma)); rrect(ctx, 140, 620, max(60, 800 * p), 60, 30); ctx.fill()
            big_text(ctx, "−95 %", 800, 90, ORANGE, ma * ap(t, e[20]))
        ta = win(t, e[21], e[26]) * na
        if ta > 0:
            big_text(ctx, "3,3 °C", 700, 130, SKY, ta * ap(t, e[23]))
            tag(ctx, W / 2, 560, "LOS ANDES", SKY, ta)
            tag(ctx, W / 2, 1220, "¡CASI CONGELADO!", SKY, ta * ap(t, e[25]))
        tag(ctx, W / 2, 1220, "¡SE DESPIERTA!", GOLD, na * ap(t, e[27]))
    teaser5(ctx, t, T, e[29])
    label(ctx, t, e[0], "DATO 4 · SU CORAZÓN", col=RED)

# ------------------------------------------------------------------ dato 5: la picada
def dive_pos(k):
    """J-shaped courtship dive. k 0..1 -> (x, y, angle)."""
    k = clamp(k)
    if k < 0.65:
        q = k / 0.65; q = q * q
        x = lerp(220, 500, q); y = lerp(560, 1060, q)
        ang = math.atan2(500, 280)
    else:
        q = (k - 0.65) / 0.35
        x = 500 + 220 * math.sin(q * math.pi / 2); y = 1060 - 380 * (1 - math.cos(q * math.pi / 2))
        ang = lerp(math.atan2(500, 280), -1.2, q)
    return x, y, ang

def scene_d5(ctx, t, T, st, e):
    garden(ctx, T, st, glow_y=850)
    chapter_bar(ctx, t, 4, N, col=PINK)
    intro = win(t, 1.3, e[3])
    court = win(t, e[3], e[6])
    dive = win(t, e[6], e[10])
    ruler = win(t, e[10], e[12])
    rec = win(t, e[12], e[19])
    cmp_ = win(t, e[19], e[23])
    gs = win(t, e[23], e[26])
    pil = ap(t, e[26])
    number_in(ctx, t, "#5", GOLD)
    if t < 1.6:
        hummingbird(ctx, W / 2, 1060, 1.0, T, pal=ANNA, a=ap(t, 1.2, 0.3))
    if intro > 0:
        glow(ctx, W / 2, 860, 300, PINK, 0.4 * intro)
        hummingbird(ctx, W / 2, 860 + 10 * math.sin(T * 2), 1.6, T, pal=ANNA, a=intro)
        tag(ctx, W / 2, 1150, "COLIBRÍ DE ANNA", PINK, intro * ap(t, e[2]))
    if court > 0 or dive > 0:
        ba = max(court, dive)
        branch(ctx, 600, 1200, 1060, 1180, ba)
        hummingbird(ctx, 830, 1196 - 48 * 0.9, 0.9, T, a=ba, perch=1, flip=True, pal=dict(HUMMER, gorget=(200, 210, 200)))
        heart(ctx, 760, 1000 + 10 * math.sin(T * 3), 0.9 * pop(t, e[4]), PINK, ba * ap(t, e[4]))
    if court > 0:
        up = eout((t - e[5]) / 1.0)
        hummingbird(ctx, lerp(W / 2, 220, up), lerp(860, 560, up) + 8 * math.sin(T * 2), lerp(1.6, 0.8, ap(t, e[3])), T, pal=ANNA, a=court)
        arrow_dir(ctx, 140, 900, 0, -1, PINK, court * ap(t, e[5]), L=220)
    if dive > 0:
        k = ((t - e[6]) % 1.9) / 1.6
        if k <= 1:
            x, y, ang = dive_pos(k)
            # streak trail
            for j in range(10):
                xx, yy, _ = dive_pos(k - j * 0.025)
                glow(ctx, xx, yy, 40, PINK, 0.25 * dive * (1 - j / 10))
            hummingbird(ctx, x, y, 0.75, T, ang=ang, pal=ANNA, a=dive, blur=0.2)
        ga = win(t, e[8], e[10] + 0.3)
        if ga > 0:
            v = 98 * eout((t - e[9]) / 1.0)
            gauge(ctx, W / 2 + 120, 640, 150, v, 100, PINK, ga)
    if ruler > 0:
        hummingbird(ctx, W / 2, 840 + 8 * math.sin(T * 2), 1.2, T, pal=ANNA, a=ruler)
        x0, x1 = W / 2 - 132 * 1.2, W / 2 + 208 * 1.2
        p = eout((t - e[11]) / 0.7)
        arrow_h(ctx, x0, lerp(x0 + 1, x1, p), 1050, PINK, ruler, "10 CM" if p > 0.6 else None)
    if rec > 0:
        big_text(ctx, "385", 760, 220, PINK, rec * ap(t, e[12]))
        tag(ctx, W / 2, 840, "LARGOS DE SU CUERPO", GOLD, rec * ap(t, e[13]))
        tag(ctx, W / 2, 920, "POR SEGUNDO", GOLD, rec * ap(t, e[14]))
        for k in range(6):
            x = ((T * 900 + k * 220) % (W + 300)) - 150
            hummingbird(ctx, x, 1080, 0.45, T + k, pal=ANNA, a=rec * 0.9, ang=0.0, blur=1.0)
        tag(ctx, W / 2, 1220, "UC BERKELEY · 2009", SKY, rec * ap(t, e[16]))
    if cmp_ > 0:
        font(ctx, 34, True); s_ = "LARGOS DEL CUERPO / SEGUNDO"
        ctx.set_source_rgba(1, 1, 1, 0.8 * cmp_); spaced(ctx, s_, W / 2 - spaced_w(ctx, s_, 3) / 2, 580, 3)
        faded(ctx, cmp_, lambda: bars(ctx, t - e[19], [("Golondrina en picada", 350, SKY), ("Colibrí de Anna", 385, PINK)], PINK, unit_max=400, y0=720))
        tag(ctx, W / 2, 1150, "RÉCORD ENTRE VERTEBRADOS", GOLD, cmp_ * ap(t, e[21]))
    if gs > 0:
        sh = 6 * math.sin(T * 40) * ap(t, e[24])
        big_text(ctx, "9 G", 780 + sh, 240, RED, gs * ap(t, e[24]))
        k = ap(t, e[23], 0.8)
        hummingbird(ctx, W / 2, 1060, 1.1, T, pal=ANNA, a=gs, ang=lerp(0.8, -0.9, k), blur=0.5)
        tag(ctx, W / 2, 1230, "AL FRENAR LA PICADA", PINK, gs * ap(t, e[25]))
    if pil > 0:
        jet_icon(ctx, W / 2, 560, 0.75, a=pil)
        faded(ctx, pil, lambda: bars(ctx, t - e[26], [("Piloto de caza: se desmaya", 7, SKY), ("Colibrí de Anna", 9, PINK)], PINK, unit_max=10, y0=760))
        tag(ctx, W / 2, 1180, "FUERZA G", GOLD, pil * ap(t, e[27]))
    label(ctx, t, e[0], "DATO 5 · LA PICADA", col=PINK)


def build(EV):
    return [
        ("hook", BG((26, 72, 58), (6, 20, 18), (120, 230, 160), 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((24, 66, 52), (6, 18, 16), (120, 230, 160), 2), lambda ctx, t, T, st: scene_d1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((22, 52, 84), (6, 14, 26), (130, 200, 255), 3), lambda ctx, t, T, st: scene_d2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((84, 48, 22), (20, 12, 8), (255, 170, 90), 4), lambda ctx, t, T, st: scene_d3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((80, 24, 40), (18, 6, 12), (255, 96, 110), 5), lambda ctx, t, T, st: scene_d4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((70, 22, 64), (16, 6, 18), (255, 90, 170), 6), lambda ctx, t, T, st: scene_d5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][-1])),
    ]
