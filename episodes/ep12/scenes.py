"""Episode 12: 5 datos increíbles sobre la jirafa (single-animal deep dive, famous animal)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
SAND = (236, 190, 110)
LEAFC = (130, 210, 120)
BLUE = (130, 150, 240)
TEAL = (100, 220, 210)
RED = (255, 100, 100)
PINK = (250, 150, 150)
N = 5
GY = 1250          # ground line
GH = 890           # giraffe height (hooves to ossicone tips) at s = 1

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))

def faded(ctx, a, fn):
    if a <= 0.003: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

def cross(ctx, x, y, r, a, col=RED):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r, y - r); ctx.line_to(x + r, y + r); ctx.move_to(x + r, y - r); ctx.line_to(x - r, y + r); ctx.stroke()

def cam(ctx, cx, cy, z, sy=850):
    ctx.rectangle(0, 425, W, GY + 40 - 425); ctx.clip()
    ctx.translate(W / 2, sy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def scr(x, y, s, pt): return x + pt[0] * s, y + pt[1] * s

def head_pt(x, y, s, local, drink=0.0, calf=False):
    """Screen position of a point given in the giraffe head's local frame (mouth ~ (96, 40))."""
    P = giraffe_points(1.0, drink)
    hrot = P["ang"] + lerp(1.2, 0.3, drink)
    lx, ly = local[0] - 10, local[1]
    rx, ry = lx * math.cos(hrot) - ly * math.sin(hrot), lx * math.sin(hrot) + ly * math.cos(hrot)
    return x + (P["head"][0] + rx) * s, y + (P["head"][1] + ry) * s

def scene_bg(ctx, T, st, glow_y=900, trees=True, seed=3):
    st["bg"].draw(ctx, T, glow_y=glow_y)
    savanna(ctx, T, 1.0, y=GY, seed=seed, trees=trees)

def meter(ctx, x, pxm, val, a, col, maxm=6, text=None):
    """Vertical measuring stick from the ground: ticks every metre, a fill up to `val` metres."""
    if a <= 0: return
    top = GY - maxm * pxm
    ctx.set_source_rgba(1, 1, 1, 0.12 * a); rrect(ctx, x - 14, top, 28, GY - top, 14); ctx.fill()
    h = val * pxm
    glow(ctx, x, GY - h, 120, col, 0.5 * a)
    ctx.set_source_rgba(*rgb(col, 0.95 * a)); rrect(ctx, x - 14, GY - h, 28, h, 14); ctx.fill()
    font(ctx, 26, True)
    for m in range(1, maxm + 1):
        yy = GY - m * pxm
        ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.set_line_width(3); ctx.move_to(x - 26, yy); ctx.line_to(x - 14, yy); ctx.stroke()
        s_ = f"{m} m"; ctx.move_to(x - 40 - tw(ctx, s_), yy + 9); ctx.show_text(s_)
    if text:
        font(ctx, 52, True); ctx.set_source_rgba(1, 1, 1, a)
        ctx.move_to(x + 30, GY - h + 18); ctx.show_text(text)

def bracket(ctx, x, y0, y1, text, col, a, side=1):
    """Vertical measuring bracket from y0 to y1 at x, with a label."""
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 16, y0); ctx.line_to(x + 16, y0); ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.move_to(x - 16, y1); ctx.line_to(x + 16, y1); ctx.stroke()
    font(ctx, 48, True); ctx.set_source_rgba(1, 1, 1, a)
    xx = x + 30 if side > 0 else x - 30 - tw(ctx, text)
    ctx.move_to(xx, (y0 + y1) / 2 + 16); ctx.show_text(text)

def hbracket(ctx, x0, x1, y, text, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y - 14); ctx.line_to(x0, y + 14); ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.move_to(x1, y - 14); ctx.line_to(x1, y + 14); ctx.stroke()
    font(ctx, 46, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to((x0 + x1) / 2 - tw(ctx, text) / 2, y - 26); ctx.show_text(text)

def human_neck(ctx, x, y, s, a, k=1.0):
    """Side x-ray of a human head and neck with 7 cervical vertebrae (k = how many shown, 0..1)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.55, 0.65, 0.9, 0.35 * a)
    _ellipse(ctx, 0, -150, 95, 110); ctx.fill(); rrect(ctx, -45, -70, 90, 150, 30); ctx.fill(); rrect(ctx, -140, 60, 280, 120, 50); ctx.fill()
    ctx.set_source_rgba(0.8, 0.88, 1, 0.8 * a); ctx.set_line_width(4)
    _ellipse(ctx, 0, -150, 95, 110); ctx.stroke(); rrect(ctx, -45, -70, 90, 150, 30); ctx.stroke()
    for i in range(7):
        if i / 7 >= k: break
        yy = -60 + i * 20
        ctx.set_source_rgba(0.93, 0.92, 0.86, a); rrect(ctx, -20, yy, 40, 15, 5); ctx.fill()
    ctx.restore()

def thorny_branch(ctx, x0, y0, x1, y1, T, a, leaves=1.0, seed=2):
    if a <= 0: return
    branch(ctx, x0, y0, x1, y1, a)
    r = random.Random(seed)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(9):
        f = (i + 0.5) / 9; bx, by = lerp(x0, x1, f), lerp(y0, y1, f)
        up = -1 if i % 2 else 1
        ctx.set_source_rgba(0.96, 0.94, 0.88, a); ctx.set_line_width(4)
        ctx.move_to(bx, by); ctx.line_to(bx + r.uniform(-10, 10), by + up * 34); ctx.stroke()
        if leaves > 0 and i % 2 == 0:
            leaf(ctx, bx + 8, by, 0.7, up * 1.2 + 0.2 * math.sin(T * 2 + i), a * leaves, (110, 190, 90))

def clock(ctx, cx, cy, R, frac, a, col, txt):
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(1, 1, 1, 0.1 * a); ctx.set_line_width(26); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.stroke()
    glow(ctx, cx, cy, R * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); ctx.stroke()
    font(ctx, 120, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(cx - tw(ctx, txt) / 2, cy + 42); ctx.show_text(txt)
    font(ctx, 28, True); s_ = "DE 24 HORAS"; ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.move_to(cx - tw(ctx, s_) / 2, cy + 92); ctx.show_text(s_)

def falling_arrow(ctx, x, y0, y1, T, a, col):
    if a <= 0: return
    k = (T * 1.2) % 1.0
    yy = lerp(y0, y1, eout(k))
    ctx.set_source_rgba(*rgb(col, a * (1 - k * 0.5))); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.line_to(x, yy); ctx.stroke()
    ctx.move_to(x - 40, yy - 40); ctx.line_to(x, yy); ctx.line_to(x + 40, yy - 40); ctx.stroke()

def blood_dots(ctx, pts, T, a, speed=1.0, n=10, col=(255, 70, 70), rev=False):
    """Dots streaming along a polyline (list of points)."""
    if a <= 0: return
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.hypot(b[0] - a_[0], b[1] - a_[1]) for a_, b in segs]; tot = sum(lens)
    for i in range(n):
        f = (i / n + T * speed * 0.5) % 1.0
        if rev: f = 1 - f
        d = f * tot
        for (p0, p1), L in zip(segs, lens):
            if d <= L:
                k = d / L; x, y = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
                glow(ctx, x, y, 26, col, 0.5 * a); ctx.set_source_rgba(*rgb(col, a)); ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.fill()
                break
            d -= L

def pond(ctx, T, x=720, a=1.0):
    ctx.set_source_rgba(0.2, 0.45, 0.7, 0.9 * a); _ellipse(ctx, x, GY + 14, 230, 34); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3 * a); ctx.set_line_width(3)
    for i in range(3):
        k = (T * 0.5 + i / 3) % 1.0; _ellipse(ctx, x, GY + 14, 60 + 150 * k, 10 + 22 * k); ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - k) * a); ctx.stroke()

def teaser(ctx, t, T, a, col, txt="?"):
    if a <= 0: return
    qmarks(ctx, T, a, [(640, 720), (800, 640), (940, 780)])
    big_text(ctx, txt, 1060, 62, col, a, x=760)

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, E):
    scene_bg(ctx, T, st)
    b = [0, E[1] - 0.1, E[4], E[7], E[9], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.25)
    def s0():  # giraffe walks in
        x = lerp(-150, 430, eout(clamp(t / 1.4)))
        giraffe(ctx, x, GY, 0.85, T, p=T * 0.9, walk=1.0 - ap(t, 1.0, 0.5))
    faded(ctx, A(0), s0)
    def s1():  # zoom on the neck, x-ray, 7 bones
        z = lerp(1.0, 1.35, ap(t, b[1], 0.8))
        ctx.save(); cam(ctx, lerp(540, 600, z - 1), lerp(850, 820, z - 1), z, sy=880)
        k = clamp((t - E[2]) / 0.9)
        giraffe(ctx, 430, GY, 0.85, T, xray=ap(t, E[1], 0.5), vert_glow=int(k * 7) - 1 if k < 1 else -1)
        ctx.restore()
        tag(ctx, 800, 560, "7 HUESOS", GOLD, ap(t, E[2]))
        human_neck(ctx, 860, 1060, 0.9, ap(t, E[3]))
        tag(ctx, 860, 770, "TÚ: 7", GOLD, ap(t, E[3] + 0.2))
    faded(ctx, A(1), s1)
    def s2():  # neck longer than a person
        pxm = 120
        giraffe(ctx, 360, GY, 0.85, T)
        P = giraffe_points(); nb = scr(360, GY, 0.85, P["nb"]); hd = scr(360, GY, 0.85, P["head"])
        person_icon(ctx, 820, GY, 1.7 * pxm / 170, (200, 220, 255), ap(t, E[5]))
        bracket(ctx, 690, nb[1], hd[1], "", GOLD, ap(t, E[5]))
        bracket(ctx, 960, GY - 1.7 * pxm, GY, "", (200, 220, 255), ap(t, E[6]))
        tag(ctx, 540, 520, "CUELLO > PERSONA", GOLD, ap(t, E[6]))
    faded(ctx, A(2), s2)
    def s3():  # 5 datos
        giraffe(ctx, 540 - 150, GY, 0.85, T, chew=1.0)
        big_number(ctx, t, b[3], "5 DATOS", SAND, y=600, size=170)
    faded(ctx, A(3), s3)
    def s4():  # last one seems impossible: x-ray heart teaser
        ctx.set_source_rgba(0, 0, 0, 0.4); ctx.paint()
        giraffe(ctx, 380, GY, 0.85, T, xray=1.0, beat=max(0.0, math.sin(T * 7)))
        qmarks(ctx, T, ap(t, E[10]), [(760, 860), (900, 1000)])
        tag(ctx, 800, 720, "¿IMPOSIBLE?", RED, ap(t, E[10]))
    faded(ctx, A(4), s4)

# ------------------------------------------------------------------ dato 1: height
def scene_d1(ctx, t, T, st, E):
    scene_bg(ctx, T, st)
    chapter_bar(ctx, t, 0, N, col=SAND)
    b = [0, E[4], E[7], E[11], E[15], E[18], E[22], E[25], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.25)
    S = 0.82; pxm = GH * S / 5.5; GX = 430
    def s0():
        giraffe(ctx, GX, GY, S, T, p=T * 0.8, walk=0.0)
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#1", SAND, y=760))
        tag(ctx, 780, 600, "EL MÁS ALTO", SAND, ap(t, E[2]))
        tag(ctx, 780, 690, "DEL PLANETA", SAND, ap(t, E[3]))
    faded(ctx, A(0), s0)
    def s1():
        giraffe(ctx, GX, GY, S, T)
        v = 5.5 * eout(clamp((t - E[5]) / 1.2))
        meter(ctx, 880, pxm, v, 1.0, SAND, text=f"{v:.1f} m".replace(".", ","))
        tag(ctx, 300, 520, "MACHO ADULTO", SAND, ap(t, E[4]))
    faded(ctx, A(1), s1)
    def s2():
        giraffe(ctx, GX, GY, S * 5.8 / 5.5, T, pal=dict(GIR, spot=(140, 74, 36)))
        v = lerp(5.5, 5.8, eout(clamp((t - E[10]) / 0.8)))
        meter(ctx, 900, pxm, v, 1.0, GOLD, text=f"{v:.1f} m".replace(".", ","))
        trophy_icon(ctx, 230, 560, 0.7, ap(t, E[7]))
        tag(ctx, 330, 470, "GEORGE · RÉCORD", GOLD, ap(t, E[8]))
    faded(ctx, A(2), s2)
    def s3():
        giraffe(ctx, 360, GY, S * 5.8 / 5.5, T)
        ps = 1.7 * pxm / 170
        for i in range(3):
            pa = ap(t, E[12] + i * 0.35)
            if pa > 0: person_icon(ctx, 860, GY - i * 1.7 * pxm - (1 - pa) * 60, ps, (200, 220, 255), pa)
        tag(ctx, 860, 1250 - 5.8 * pxm - 60, "3 PERSONAS = 5,1 M", (200, 220, 255), ap(t, E[13]))
    faded(ctx, A(3), s3)
    def s4():  # legs ~ 2 m
        giraffe(ctx, 360, GY, S, T)
        ps = 1.7 * pxm / 170
        person_icon(ctx, 820, GY, ps, (200, 220, 255), ap(t, E[15] + 0.3))
        bracket(ctx, 600, GY - 1.85 * pxm, GY, "≈2 m", SAND, ap(t, E[16]))
        tag(ctx, 540, 560, "SOLO LAS PATAS", SAND, ap(t, E[15]))
    faded(ctx, A(4), s4)
    def s5():  # hooves ~ 30 cm, plate
        giraffe(ctx, 300, GY, S, T)
        hx = 300 + 128 * S
        glow(ctx, hx, GY - 8, 90, SAND, 0.6); ctx.set_source_rgba(*rgb(SAND, 0.95)); ctx.set_line_width(6); _ellipse(ctx, hx, GY - 6, 46, 22); ctx.stroke()
        plate_icon(ctx, 800, 1200, 160, ap(t, E[20] + 0.2))
        tag(ctx, 540, 520, "PEZUÑA ≈ 30 CM", SAND, ap(t, E[19]))
        tag(ctx, 800, 1090, "UN PLATO GRANDE", SAND, ap(t, E[21]))
    faded(ctx, A(5), s5)
    def s6():  # running
        speed_lines(ctx, T, (255, 240, 210), a=0.3)
        giraffe(ctx, 330, GY, 0.62, T, p=T * 1.6, walk=1.0)
        gauge(ctx, 760, 700, 190, 55 * eout(clamp((t - E[23]) / 1.0)), 100, SAND, 1.0)
    faded(ctx, A(6), s6)
    def s7():
        ctx.save(); cam(ctx, 560, 700, 1.5 + 0.1 * (t - b[7]))
        giraffe(ctx, GX, GY, S, T)
        ctx.restore()
        qmarks(ctx, T, ap(t, E[26]), [(780, 900), (900, 760)])
    faded(ctx, A(7), s7)
    label(ctx, t, E[2], "ALTURA · HASTA 5,5 M", col=SAND)

# ------------------------------------------------------------------ dato 2: neck
def scene_d2(ctx, t, T, st, E):
    scene_bg(ctx, T, st, seed=5)
    chapter_bar(ctx, t, 1, N, col=GOLD)
    b = [0, E[2], E[4], E[7], E[10], E[15], E[20], E[24], E[28], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.25)
    S = 0.82; GX = 380
    P = giraffe_points(); nb = scr(GX, GY, S, P["nb"]); hd = scr(GX, GY, S, P["head"])
    def s0():
        ctx.save(); cam(ctx, 560, 720, lerp(1.0, 1.4, ap(t, 0.6, 1.2)))
        giraffe(ctx, GX, GY, S, T)
        ctx.restore()
        faded(ctx, 1 - ap(t, E[1] + 0.4), lambda: big_number(ctx, t, 0.1, "#2", GOLD, y=760))
        tag(ctx, 800, 1150, "EL CUELLO", GOLD, ap(t, E[1]))
    faded(ctx, A(0), s0)
    def s1():
        giraffe(ctx, GX, GY, S, T)
        pxm = GH * S / 5.5
        bracket(ctx, hd[0] + 130, nb[1] + 40, hd[1], "2,4 m", GOLD, ap(t, E[3]))
        person_icon(ctx, 930, GY, 1.7 * pxm / 170, (200, 220, 255), ap(t, E[2] + 0.3))
    faded(ctx, A(1), s1)
    def s2():  # x-ray: count 7 vertebrae
        ctx.save(); cam(ctx, 600, 700, 1.5)
        k = clamp((t - E[5]) / 1.4)
        giraffe(ctx, GX, GY, S, T, xray=ap(t, b[2], 0.4), vert_glow=min(6, int(k * 7)))
        ctx.restore()
        n = min(7, int(k * 7) + 1) if t > E[5] else 0
        if n: big_text(ctx, str(n), 1150, 140, GOLD, 1.0, x=880)
        tag(ctx, 300, 560, "SOLO 7 VÉRTEBRAS", GOLD, ap(t, E[6]))
    faded(ctx, A(2), s2)
    def s3():  # same as you
        human_neck(ctx, 300, 900, 1.3, ap(t, b[3], 0.4), k=clamp((t - b[3]) / 1.0))
        ctx.save(); cam(ctx, 620, 700, 1.0, sy=800)
        giraffe(ctx, GX + 330, GY, S * 0.85, T, xray=1.0)
        ctx.restore()
        big_text(ctx, "7 = 7", 620, 110, GOLD, ap(t, E[8]))
        tag(ctx, 300, 1180, "TÚ", (200, 220, 255), ap(t, E[9]))
    faded(ctx, A(3), s3)
    def s4():  # one vertebra 25 cm
        ctx.save(); ctx.translate(W / 2, 800); ctx.rotate(-0.05 + 0.03 * math.sin(T))
        glow(ctx, 0, 0, 380, GOLD, 0.3)
        ctx.set_source_rgba(0.94, 0.92, 0.85, 1); rrect(ctx, -300, -55, 600, 110, 50); ctx.fill()
        for sx in (-1, 1):
            _ellipse(ctx, sx * 300, 0, 60, 90); ctx.fill()
        ctx.set_source_rgba(0.8, 0.78, 0.7, 1); rrect(ctx, -80, -100, 160, 50, 20); ctx.fill()
        ctx.restore()
        ruler(ctx, 540 - 25 * 24 / 2, 1000, 25, 24, ap(t, E[13]), step=5)
        tag(ctx, 540, 560, "1 VÉRTEBRA", GOLD, ap(t, E[11]))
        big_text(ctx, "≈25 CM", 1180, 80, GOLD, ap(t, E[14]))
    faded(ctx, A(4), s4)
    def s5():  # imagine: your neck bones the size of a ruler
        person_icon(ctx, 300, 1150, 2.6, (200, 220, 255), 1.0)
        ctx.save(); ctx.translate(300, 1150 - 2.6 * 135)
        k = ap(t, E[17], 0.8)
        ctx.set_source_rgba(200 / 255, 220 / 255, 1, 1); rrect(ctx, -22, -260 * k, 44, 260 * k + 20, 20); ctx.fill()
        ctx.arc(0, -260 * k - 40, 60, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        ruler(ctx, 470, 760, 30, 17, ap(t, E[18]), step=10)
        tag(ctx, 720, 640, "UNA REGLA", GOLD, ap(t, E[19]))
        qmarks(ctx, T, ap(t, E[16]), [(560, 1000)])
    faded(ctx, A(5), s5)
    def s6():  # reaches leaves others can't
        acacia(ctx, 680, GY, 3.2, 1.0, (60, 80, 40))
        for i in range(10): leaf(ctx, 380 + i * 60, 640 + 20 * math.sin(i), 0.9, -1.2 + 0.3 * math.sin(T + i), 1.0, (110, 190, 90))
        giraffe(ctx, 330, GY, 0.82, T, chew=1.0)
        quad(ctx, IMPALA if "IMPALA" in globals() else PRONG, 860, GY, 0.55, T * 0.8, 0.0, T)
        tag(ctx, 840, 920, "NO ALCANZA", RED, ap(t, E[23]))
        tag(ctx, 640, 500, "SOLO ELLA", LEAFC, ap(t, E[21]))
    faded(ctx, A(6), s6)
    def s7():  # to drink: splay legs
        k = ap(t, E[25], 1.2)
        pond(ctx, T)
        giraffe(ctx, 360, GY, 0.85, T, drink=k)
        tag(ctx, 540, 560, "PARA BEBER", TEAL, ap(t, b[7]))
        tag(ctx, 540, 650, "ABRE LAS PATAS", TEAL, ap(t, E[25] + 0.3))
    faded(ctx, A(7), s7)
    def s8():
        giraffe(ctx, 230, GY, 0.85, T, drink=1.0 - ap(t, b[8], 1.0))
        teaser(ctx, t, T, ap(t, E[29]), GOLD, "LO MEJOR VIENE…")
    faded(ctx, A(8), s8)
    label(ctx, t, E[1], "CUELLO · 7 VÉRTEBRAS", col=GOLD)

# ------------------------------------------------------------------ dato 3: tongue
def scene_d3(ctx, t, T, st, E):
    scene_bg(ctx, T, st, seed=8)
    chapter_bar(ctx, t, 2, N, col=BLUE)
    b = [0, E[4], E[6], E[8], E[13], E[20], E[25], E[29], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.25)
    S = 1.0; GX = 300
    HX, HY = head_pt(GX, GY, S, (0, 0))
    def close(z=2.2, **kw):
        ctx.save(); cam(ctx, HX + 120, HY + 40, z, sy=820)
        giraffe(ctx, GX, GY, S, T, **kw)
        ctx.restore()
    def s0():
        close(tongue=ap(t, E[1], 0.8))
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#3", BLUE, y=760))
        ruler(ctx, 140, 1080, 50, 16, ap(t, E[3]), step=10)
        big_text(ctx, "50 CM", 1220, 70, BLUE, ap(t, E[3] + 0.2))
    faded(ctx, A(0), s0)
    def s1():
        close(z=1.6, tongue=1.0)
        forearm_icon(ctx, 280, 1100, 300 * ap(t, E[5], 0.6) + 1, ap(t, E[5] - 0.2))
        tag(ctx, 540, 1000, "> TU ANTEBRAZO", BLUE, ap(t, E[5]))
    faded(ctx, A(1), s1)
    def s2():
        close(z=3.0, tongue=1.0)
        for i, col in enumerate(((58, 50, 98), (36, 30, 56))):
            ctx.set_source_rgba(*rgb(col, ap(t, E[6 + i]))); ctx.arc(300 + i * 480, 1100, 70, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.6 * ap(t, E[6 + i])); ctx.set_line_width(4); ctx.arc(300 + i * 480, 1100, 70, 0, 2 * math.pi); ctx.stroke()
        tag(ctx, 300, 980, "AZUL OSCURO", BLUE, ap(t, E[6]))
        tag(ctx, 780, 980, "CASI NEGRA", BLUE, ap(t, E[7]))
    faded(ctx, A(2), s2)
    def s3():  # sunscreen
        sun_icon(ctx, 860, 560, 80, T, 1.0)
        close(z=1.6, tongue=1.0)
        k = ap(t, E[10])
        if k > 0:
            ctx.save(); ctx.translate(300, 1080); ctx.scale(k, k)
            ctx.move_to(0, -90); ctx.curve_to(50, -70, 80, -70, 80, -60); ctx.curve_to(80, 20, 40, 70, 0, 95)
            ctx.curve_to(-40, 70, -80, 20, -80, -60); ctx.curve_to(-80, -70, -50, -70, 0, -90); ctx.close_path()
            ctx.set_source_rgba(*rgb(BLUE, 0.9)); ctx.fill()
            font(ctx, 40, True); ctx.set_source_rgba(1, 1, 1, 1); ctx.move_to(-tw(ctx, "UV") / 2, 15); ctx.show_text("UV")
            ctx.restore()
        tag(ctx, 640, 1100, "PROTECTOR SOLAR", BLUE, k)
        tag(ctx, 540, 520, "¿POR QUÉ?", BLUE, win(t, E[8], E[10]))
    faded(ctx, A(3), s3)
    def s4():  # like a hand: wraps a thorny branch
        tip = head_pt(GX, GY, S, (96 + 0.85 * 190, 40 + 0.45 * 190))
        ctx.save(); cam(ctx, HX + 160, HY + 60, 2.0, sy=820)
        thorny_branch(ctx, tip[0] - 140, tip[1] - 40, tip[0] + 260, tip[1] - 70, T, 1.0, leaves=1.0 - ap(t, E[18], 0.8))
        giraffe(ctx, GX, GY, S, T, tongue=1.0, curl=ap(t, E[15], 0.5), chew=ap(t, E[18]))
        ctx.restore()
        tag(ctx, 300, 560, "COMO UNA MANO", BLUE, ap(t, E[14]))
        tag(ctx, 780, 1160, "ESPINAS", RED, ap(t, E[17]))
        tag(ctx, 780, 1160 - 90, "SOLO HOJAS", LEAFC, ap(t, E[19]))
    faded(ctx, A(4), s4)
    def s5():  # thick tough layer
        close(z=3.2, tongue=1.0)
        k = ap(t, E[23], 0.6)
        ctx.set_source_rgba(1, 1, 1, 0.12 * k); rrect(ctx, 140, 1030, 800, 120, 40); ctx.fill()
        for i in range(24):
            ctx.set_source_rgba(*rgb(BLUE, k)); ctx.arc(180 + i * 31, 1090 + 10 * math.sin(i), 11, 0, 2 * math.pi); ctx.fill()
        tag(ctx, 540, 560, "CAPA GRUESA", BLUE, ap(t, E[24]))
        cross(ctx, 880, 700, 50, ap(t, E[22]))
    faded(ctx, A(5), s5)
    def s6():
        giraffe(ctx, 280, GY, 0.7, T, chew=1.0)
        clock(ctx, 760, 760, 170, 16 / 24 * ap(t, E[27], 1.2), 1.0, BLUE, "16 H")
    faded(ctx, A(6), s6)
    def s7():
        giraffe(ctx, 230, GY, 0.85, T)
        teaser(ctx, t, T, ap(t, E[30]), PINK, "…AL NACER")
    faded(ctx, A(7), s7)
    label(ctx, t, E[2], "LENGUA · HASTA 50 CM", col=BLUE)

# ------------------------------------------------------------------ dato 4: birth
def scene_d4(ctx, t, T, st, E):
    scene_bg(ctx, T, st, seed=11)
    chapter_bar(ctx, t, 3, N, col=PINK)
    b = [0, E[4], E[8], E[15], E[17], E[21], E[23], E[28], E[33], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.25)
    S = 0.8; GX = 520; pxm = GH * S / 5.5
    CS = 1.8 / 5.5 * S * 1.25   # calf drawn a bit bigger than true scale so it reads
    def s0():
        giraffe(ctx, GX, GY, S, T)
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#4", PINK, y=760))
        falling_arrow(ctx, 880, 600, 1100, T, ap(t, E[3]), PINK)
        tag(ctx, 300, 560, "NACE CON UNA CAÍDA", PINK, ap(t, E[3]))
    faded(ctx, A(0), s0)
    def s1():
        giraffe(ctx, 380, GY, S, T)
        big_number(ctx, t, E[5] - 0.1, "15 MESES", PINK, y=620, size=140)
        heart(ctx, 210, 940, 0.9, PINK, ap(t, E[6]))
    faded(ctx, A(1), s1)
    def s2():  # standing birth, calf drops ~2 m
        giraffe(ctx, GX, GY, S, T)
        tail = (GX - 195 * S, GY - 420 * S)
        f = clamp((t - E[12]) / 0.7)
        cy = lerp(tail[1] + 40, GY, f * f)
        if t < E[12]:
            ctx.set_source_rgba(*rgb(PINK, 0.5)); glow(ctx, tail[0], tail[1], 80, PINK, 0.4 * ap(t, E[11]))
        else:
            ctx.save(); ctx.translate(tail[0] - 40, cy); ctx.rotate(lerp(1.2, 0.0, f))
            giraffe(ctx, 0, 0, CS * 0.9, T, calf=True, eyes=0.2)
            ctx.restore()
        bracket(ctx, tail[0] - 190, tail[1], GY, "2 m", PINK, ap(t, E[13]), side=-1)
        tag(ctx, 280, 560, "DA A LUZ DE PIE", PINK, ap(t, E[10]))
    faded(ctx, A(2), s2)
    def s3():  # the height of a door
        door_icon(ctx, 760, GY, 2.0 * pxm * 1.4)
        giraffe(ctx, 360, GY, 1.8 * pxm * 1.4 / (GH * 0.92), T, calf=True)
        bracket(ctx, 960, GY - 2.0 * pxm * 1.4, GY, "2 m", PINK, ap(t, E[16]))
        tag(ctx, 540, 560, "¡COMO UNA PUERTA!", PINK, ap(t, E[16]))
    faded(ctx, A(3), s3)
    def s4():  # the baby is already 1.80 m
        k = 1.4
        giraffe(ctx, 380, GY, 1.8 * pxm * k / (GH * 0.92), T, calf=True)
        person_icon(ctx, 820, GY, 1.8 * pxm * k / 170, (200, 220, 255), ap(t, E[21]))
        v = 1.8 * eout(clamp((t - E[19]) / 0.8))
        bracket(ctx, 640, GY - v * pxm * k, GY, f"{v:.2f} m".replace(".", ",") if v > 0.01 else "", PINK, ap(t, E[19]), side=1)
        tag(ctx, 380, 560, "RECIÉN NACIDA", PINK, ap(t, E[18]))
    faded(ctx, A(4), s4)
    def s5():
        giraffe(ctx, 380, GY, 1.8 * pxm * 1.4 / (GH * 0.92), T, calf=True)
        person_icon(ctx, 760, GY, 1.8 * pxm * 1.4 / 170, (200, 220, 255), 1.0)
        big_text(ctx, "=", 1110, 140, PINK, 1.0, x=580)
        tag(ctx, 760, 560, "UN HOMBRE ADULTO", (200, 220, 255), ap(t, E[22]))
    faded(ctx, A(5), s5)
    def s6():  # standing within an hour
        stand = ap(t, E[25] - 0.4, 0.8)
        run = ap(t, E[27] - 0.2)
        x = 300 + 500 * clamp((t - E[27]) / 2.0) * run
        if stand < 0.5:
            ctx.save(); ctx.translate(x, GY); ctx.scale(1, lerp(0.55, 1.0, stand * 2))
            giraffe(ctx, 0, 0, 0.32, T, calf=True); ctx.restore()
        else:
            giraffe(ctx, x, GY, 0.32, T, calf=True, p=T * 1.6, walk=run)
        clock(ctx, 760, 720, 175, ap(t, E[23], 1.0) * 0.999, 1.0, PINK, "<1 H")
        tag(ctx, 300, 540, "¡YA CORRE!", PINK, ap(t, E[27]))
    faded(ctx, A(6), s6)
    def s7():  # lions near
        giraffe(ctx, 300, GY, 0.32, T, calf=True)
        giraffe(ctx, 200, GY, 0.62, T)
        ctx.set_source_rgba(0.02, 0.02, 0.05, 0.5 * ap(t, E[30])); ctx.paint()
        lion_eyes(ctx, 820, 1180, T, ap(t, E[31]))
        lion_eyes(ctx, 980, 1120, T + 1.3, ap(t, E[31] + 0.4))
        tag(ctx, 800, 1040, "LEONES", RED, ap(t, E[31]))
    faded(ctx, A(7), s7)
    def s8():
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
        giraffe(ctx, 360, GY, 0.85, T, xray=ap(t, b[8], 0.6), beat=max(0.0, math.sin(T * 7)))
        qmarks(ctx, T, ap(t, E[34]), [(760, 640), (900, 800)])
        tag(ctx, 800, 700, "EL MÁS LOCO", RED, ap(t, E[34]))
    faded(ctx, A(8), s8)
    label(ctx, t, E[3], "LA CRÍA · CAE 2 M AL NACER", col=PINK)

# ------------------------------------------------------------------ dato 5: heart
def scene_d5(ctx, t, T, st, E):
    scene_bg(ctx, T, st, seed=14)
    chapter_bar(ctx, t, 4, N, col=RED)
    b = [0, E[2], E[6], E[10], E[14], E[18], E[21], E[24], E[30], E[36], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.25)
    S = 0.85; GX = 380
    beat = max(0.0, math.sin(T * 7)) ** 2
    def xr(drink=0.0, xa=1.0, dark=0.35):
        ctx.set_source_rgba(0, 0, 0, dark); ctx.paint()
        giraffe(ctx, GX, GY, S, T, xray=xa, beat=beat, drink=drink)
    def s0():
        xr(xa=ap(t, E[1], 0.5))
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#5", RED, y=760))
        tag(ctx, 800, 800, "EL CORAZÓN", RED, ap(t, E[1]))
    faded(ctx, A(0), s0)
    def s1():
        heart_organ(ctx, 540, 820, 1.3, T, 1.0, beat)
        tag(ctx, 280, 1150, "11 KG", RED, ap(t, E[3]))
        tag(ctx, 800, 1150, "60 CM", RED, ap(t, E[5]))
        hbracket(ctx, 360, 720, 560, "", RED, ap(t, E[5]))
    faded(ctx, A(1), s1)
    def s2():  # 60 L per minute
        heart_organ(ctx, 300, 800, 0.8, T, 1.0, beat)
        n = int(60 * clamp((t - E[7]) / 2.0))
        big_text(ctx, f"{n} L", 820, 150, RED, ap(t, E[7]), x=760)
        tag(ctx, 760, 900, "POR MINUTO", RED, ap(t, E[9]))
        for i in range(6):
            k = (T * 0.8 + i / 6) % 1.0
            drop(ctx, lerp(420, 620, k), 760 + 40 * math.sin(k * 6), 0.35, (220, 50, 60), (1 - k) * ap(t, E[6]))
    faded(ctx, A(2), s2)
    def s3():  # pump 2 m up to the brain
        xr()
        P = giraffe_points()
        h = scr(GX, GY, S, P["heart"]); nb = scr(GX, GY, S, P["nb"]); hd = scr(GX, GY, S, P["head"])
        blood_dots(ctx, [h, nb, hd], T, ap(t, E[10]), speed=0.8)
        bracket(ctx, hd[0] + 140, hd[1], h[1], "2 m", RED, ap(t, E[11]))
        tag(ctx, hd[0], hd[1] - 110, "CEREBRO", PINK, ap(t, E[13]))
    faded(ctx, A(3), s3)
    def s4():  # blood pressure bars
        heart_organ(ctx, 880, 560, 0.45, T, 1.0, beat)
        bars(ctx, clamp((t - E[15]) / 1.6), [("TÚ", 120, (140, 170, 255)), ("JIRAFA", 220, RED)], RED, unit_max=240, y0=860)
        tag(ctx, 380, 600, "PRESIÓN (mmHg)", RED, ap(t, E[14]))
    faded(ctx, A(4), s4)
    def s5():  # lowers head to drink
        pond(ctx, T)
        giraffe(ctx, GX, GY, S, T, drink=ap(t, E[19], 1.4))
        tag(ctx, 760, 560, "A BEBER…", TEAL, ap(t, E[20]))
    faded(ctx, A(5), s5)
    def s6():  # all that blood would rush down
        xr(drink=1.0)
        P = giraffe_points(1.0, 1.0)
        h = scr(GX, GY, S, P["heart"]); nb = scr(GX, GY, S, P["nb"]); hd = scr(GX, GY, S, P["head"])
        blood_dots(ctx, [h, nb, hd], T, 1.0, speed=2.2, n=16)
        flash = 0.5 + 0.5 * math.sin(T * 10)
        glow(ctx, hd[0], hd[1], 200, (255, 40, 40), 0.6 * flash * ap(t, E[22]))
        tag(ctx, 760, 560, "¡DE GOLPE!", RED, ap(t, E[22]))
    faded(ctx, A(6), s6)
    def s7():  # valves + net of vessels
        xr(drink=1.0, dark=0.2)
        P = giraffe_points(1.0, 1.0)
        nb = scr(GX, GY, S, P["nb"]); hd = scr(GX, GY, S, P["head"])
        for i in range(4):
            va = ap(t, E[25] + i * 0.25)
            if va <= 0: continue
            f = 0.2 + i * 0.2; vx, vy = lerp(nb[0], hd[0], f) - 34, lerp(nb[1], hd[1], f) + 8
            sw = 0.5 + 0.5 * math.sin(T * 7 + i)
            glow(ctx, vx, vy, 50, (140, 170, 255), 0.5 * va)
            ctx.set_source_rgba(*rgb((150, 180, 255), va)); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(vx - 26, vy - 18); ctx.line_to(vx, vy + 4 + 10 * sw); ctx.line_to(vx + 26, vy - 18); ctx.stroke()
        tag(ctx, 800, 620, "VÁLVULAS", (150, 180, 255), ap(t, E[25]))
        na = ap(t, E[27])
        if na > 0:
            r = random.Random(5); ctx.set_line_width(3)
            cx, cy = lerp(nb[0], hd[0], 0.85), lerp(nb[1], hd[1], 0.85)
            glow(ctx, cx, cy, 110, (255, 80, 80), 0.4 * na)
            for i in range(22):
                x0, y0 = cx + r.uniform(-45, 45), cy + r.uniform(-45, 45)
                ctx.set_source_rgba(1, 0.4, 0.4, 0.85 * na); ctx.move_to(x0, y0)
                ctx.curve_to(x0 + r.uniform(-30, 30), y0 + r.uniform(-30, 30), x0 + r.uniform(-30, 30), y0 + r.uniform(-30, 30), x0 + r.uniform(-45, 45), y0 + r.uniform(-45, 45)); ctx.stroke()
            tag(ctx, 800, 720, "RED DE VASOS", RED, na)
        tag(ctx, 800, 820, "FRENA LA PRESIÓN", LEAFC, ap(t, E[28]))
    faded(ctx, A(7), s7)
    def s8():  # head up: pressure drops, no dizziness
        k = ap(t, E[30], 1.2)
        giraffe(ctx, GX, GY, S, T, drink=1.0 - k)
        tag(ctx, 800, 720, "BAJA LA PRESIÓN", RED, ap(t, E[32]))
        hd = scr(GX, GY, S, giraffe_points()["head"])
        da = win(t, E[33], E[35] + 0.2)
        if da > 0:
            for i in range(3):
                aa = T * 4 + i * 2.1
                ctx.set_source_rgba(1, 0.9, 0.4, da); ctx.arc(hd[0] + 60 * math.cos(aa), hd[1] - 70 + 20 * math.sin(aa), 10, 0, 2 * math.pi); ctx.fill()
        tag(ctx, 800, 810, "SIN MAREOS", LEAFC, ap(t, E[35]))
    faded(ctx, A(8), s8)
    def s9():  # tight skin = compression socks
        giraffe(ctx, 300, GY, S, T)
        k = ap(t, E[37], 0.6)
        for lx in (300 + 128 * S, 300 - 112 * S):
            for j in range(6):
                yy = GY - 30 - j * 26
                ctx.set_source_rgba(*rgb((150, 180, 255), 0.75 * k)); ctx.set_line_width(5)
                ctx.move_to(lx - 16, yy); ctx.line_to(lx + 16, yy - 6); ctx.stroke()
        glow(ctx, 300, GY - 100, 260, (150, 180, 255), 0.3 * k)
        sock_icon(ctx, 820, 1200, 0.9, ap(t, E[40]), T=T)
        tag(ctx, 800, 620, "PIEL APRETADA", PINK, ap(t, E[38]))
        tag(ctx, 800, 710, "= MEDIAS DE", (150, 180, 255), ap(t, E[40]))
        tag(ctx, 800, 800, "COMPRESIÓN", (150, 180, 255), ap(t, E[41]))
    faded(ctx, A(9), s9)
    label(ctx, t, E[3], "CORAZÓN · 11 KG", col=RED)

def build(EV):
    return [
        ("hook", BG((120, 84, 44), (30, 20, 12), (250, 200, 120), 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((110, 80, 46), (28, 20, 12), (236, 190, 110), 2), lambda ctx, t, T, st: scene_d1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((96, 84, 40), (24, 22, 10), (240, 190, 90), 3), lambda ctx, t, T, st: scene_d2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((54, 52, 96), (14, 12, 28), (130, 150, 240), 4), lambda ctx, t, T, st: scene_d3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((110, 64, 60), (28, 14, 14), (250, 150, 150), 5), lambda ctx, t, T, st: scene_d4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((96, 34, 34), (24, 8, 10), (255, 100, 100), 6), lambda ctx, t, T, st: scene_d5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((60, 40, 22), (12, 9, 8), (240, 190, 90), 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][5])),
    ]
