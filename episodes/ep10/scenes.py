"""Episode 10: 5 datos increíbles sobre el okapi (single-animal deep dive, little-known animal)."""
from render_lib import *

GOLD = (240, 190, 90)
LEAFC = (130, 210, 120)
PURP = (190, 130, 240)
TEAL = (100, 220, 210)
RED = (255, 110, 100)
PINK = (250, 150, 120)
SEPIA = (226, 190, 140)
N = 5
GY = 1250  # ground line

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))

def faded(ctx, a, fn):
    if a <= 0.003: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def big_text(ctx, txt, y, size, col, a, x=W / 2, italic=False):
    if a <= 0: return
    if italic: ctx.select_font_face(FONT, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    else: font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def cross(ctx, x, y, r, a, col=RED):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r, y - r); ctx.line_to(x + r, y + r); ctx.move_to(x + r, y - r); ctx.line_to(x - r, y + r); ctx.stroke()

def ring(ctx, x, y, r, col, a, w=7):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

def cam(ctx, cx, cy, z, sy=850):
    ctx.rectangle(0, 0, W, GY + 40); ctx.clip()
    ctx.translate(W / 2, sy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def lerp2(p, q, k): return (lerp(p[0], q[0], k), lerp(p[1], q[1], k), lerp(p[2], q[2], k))

def forest(ctx, T, st, a=1.0, glow_y=950):
    st["bg"].draw(ctx, T, glow_y=glow_y)
    jungle(ctx, T, a, y=GY)

def front_leaves(ctx, T, a, seed=4, ymin=1170, ymax=1300, n=9, col=(36, 90, 54)):
    if a <= 0: return
    r = random.Random(seed)
    for i in range(n):
        leaf(ctx, r.uniform(-60, W), r.uniform(ymin, ymax) + 5 * math.sin(T * 1.4 + i), r.uniform(1.2, 2.0), r.uniform(-2.6, -0.4), a, mix(col, (90, 170, 90), r.random() * 0.5))

def eyes_dark(ctx, x, y, T, a, col=(255, 220, 90)):
    """A predator's glowing eyes in the dark (leopard)."""
    if a <= 0: return
    blink = 1.0 if (T * 0.9) % 3.0 > 0.15 else 0.15
    for dx in (-26, 26):
        glow(ctx, x + dx, y, 40, col, 0.5 * a)
        ctx.save(); ctx.translate(x + dx, y); ctx.scale(1.0, 0.55 * blink); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, a); ctx.save(); ctx.translate(x + dx, y); ctx.scale(0.25, 0.5 * blink); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def poop(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    col = (130, 84, 50)
    for (yy, rx, ry) in ((0, 70, 30), (-38, 54, 26), (-70, 36, 22)):
        g = cairo.LinearGradient(0, yy - ry, 0, yy + ry)
        g.add_color_stop_rgba(0, *rgb(mul(col, 1.25), a)); g.add_color_stop_rgba(1, *rgb(col, a))
        ctx.set_source(g); ctx.save(); ctx.translate(0, yy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.move_to(-6, -86); ctx.curve_to(0, -110, 14, -104, 10, -96); ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(12); ctx.stroke()
    ctx.restore()

def smell(ctx, x, y, T, a, col=(170, 200, 110)):
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        k = (T * 0.5 + i / 3) % 1.0
        ctx.set_source_rgba(*rgb(col, a * (1 - k) * 0.9)); ctx.set_line_width(7)
        x0 = x + (i - 1) * 40; y0 = y - 260 * k
        ctx.move_to(x0, y0)
        for j in range(1, 8): ctx.line_to(x0 + 16 * math.sin(j * 1.1 + T * 3 + i), y0 - j * 14)
        ctx.stroke()

AFRICA = [(-17, 21), (-16, 12), (-12, 7), (-8, 4.5), (-3, 5), (5, 4), (9, 4), (9.5, 1), (12, -5), (13, -12), (12, -17), (15, -27),
          (18, -34), (20, -35), (26, -34), (31, -29), (33, -26), (35, -22), (35, -18), (40, -15), (40, -10), (39, -5), (42, 0), (47, 4),
          (51, 11), (44, 11), (43, 13), (38, 18), (36, 22), (33, 30), (30, 31), (25, 32), (20, 31), (15, 32), (10, 34), (10, 37), (3, 37),
          (-2, 35), (-6, 36), (-10, 30), (-13, 27)]
DRC = [(12.5, -6), (16, -6), (16.5, -4), (18, -3), (18.5, 2), (19.5, 4.5), (23, 4.5), (27, 5), (30.5, 3.5), (31, 2), (29.5, -1),
       (29, -4.5), (30.5, -8.5), (28.5, -8.5), (29.5, -12.5), (27.5, -12), (24, -11), (22, -11), (21.5, -7), (17, -7.5), (13, -6)]
UGANDA = [(29.6, -1), (30, 1), (31, 2.5), (33.9, 4), (35, 1.5), (33.5, -1), (30, -1)]

def map_pt(lon, lat, cx=W / 2, cy=820, k=10.0): return cx + (lon - 17) * k, cy - (lat - 1) * k

def poly(ctx, pts):
    for i, (lo, la) in enumerate(pts):
        x, y = map_pt(lo, la); ctx.line_to(x, y) if i else ctx.move_to(x, y)
    ctx.close_path()

def africa_map(ctx, t, T, a, drc_a, ug_a):
    if a <= 0: return
    poly(ctx, AFRICA); ctx.set_source_rgba(1, 1, 1, 0.14 * a); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.55 * a); ctx.set_line_width(4); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    if drc_a > 0:
        x, y = map_pt(23.5, -2.5); glow(ctx, x, y, 220, LEAFC, 0.5 * drc_a * (0.8 + 0.2 * math.sin(T * 4)))
        poly(ctx, DRC); ctx.set_source_rgba(*rgb(LEAFC, 0.9 * drc_a)); ctx.fill()
        x, y = map_pt(28.5, 1.8)  # Ituri forest dot
        ctx.set_source_rgba(1, 1, 1, drc_a); ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.fill()
        ring(ctx, x, y, 18 + 10 * ((T * 1.2) % 1.0), (255, 255, 255), drc_a * (1 - (T * 1.2) % 1.0), 4)
    if ug_a > 0:
        poly(ctx, UGANDA); ctx.set_source_rgba(*rgb(RED, 0.85 * ug_a)); ctx.fill()
        x, y = map_pt(32.3, 1.4); cross(ctx, x + 70, y - 70, 26, ug_a)

def ruler(ctx, x, y, cm, px_cm, a, col=(246, 214, 120)):
    if a <= 0: return
    w = cm * px_cm
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, x, y, w, 70, 8); ctx.fill()
    ctx.set_source_rgba(0.2, 0.15, 0.05, a); ctx.set_line_width(2.5)
    for i in range(int(cm) + 1):
        L = 32 if i % 10 == 0 else (22 if i % 5 == 0 else 12)
        ctx.move_to(x + i * px_cm, y); ctx.line_to(x + i * px_cm, y + L); ctx.stroke()
    font(ctx, 24, True)
    for i in range(0, int(cm) + 1, 10):
        if i == 0: continue
        s = str(i); ctx.move_to(x + i * px_cm - tw(ctx, s) / 2, y + 60); ctx.show_text(s)

def hz_scale(ctx, t, e_ok, e_hu, a, T):
    """Frequency strip 0–40 Hz: the band under 20 Hz is silent for humans."""
    if a <= 0: return
    x0, x1, y = 120, 960, 820; px = (x1 - x0) / 40
    ctx.set_source_rgba(1, 1, 1, 0.10 * a); rrect(ctx, x0, y - 40, x1 - x0, 80, 40); ctx.fill()
    kz = ap(t, e_hu, 0.5)
    ctx.set_source_rgba(*rgb(TEAL, 0.35 * a * kz)); rrect(ctx, x0, y - 40, 20 * px * kz, 80, 40); ctx.fill()
    font(ctx, 26, True)
    for v in range(0, 41, 10):
        s = str(v); ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.move_to(x0 + v * px - tw(ctx, s) / 2, y + 85); ctx.show_text(s)
    ctx.move_to(x1 - tw(ctx, "Hz") + 10, y + 125); ctx.show_text("Hz")
    for (v, e, txt, col, yy) in ((14, e_ok, "OKAPI · 14 Hz", TEAL, y - 150), (20, e_hu, "OÍDO HUMANO · 20 Hz", GOLD, y - 260)):
        k = ap(t, e, 0.35)
        if k <= 0: continue
        xx = x0 + v * px
        ctx.set_source_rgba(*rgb(col, k * a)); ctx.set_line_width(5); ctx.move_to(xx, y - 40); ctx.line_to(xx, yy + 30); ctx.stroke()
        ctx.arc(xx, y, 16, 0, 2 * math.pi); ctx.fill()
        tag(ctx, min(max(xx, 260), W - 260), yy, txt, col, k * a)
    if kz > 0:
        font(ctx, 34, True); s = "NO LO OYES"
        ctx.set_source_rgba(1, 1, 1, kz * a); ctx.move_to(x0 + 10 * px - tw(ctx, s) / 2, y + 190); ctx.show_text(s)
    sound_waves(ctx, W / 2, 1150, T * 0.5, TEAL, 0.5 * a, n=5, spread=0.5, ang=-math.pi / 2, rmax=120)

def calendar(ctx, t, t0, t1, a, T):
    """8 week boxes: 1–4 fill, then 5–8 glow as the range '4 a 8 semanas'."""
    if a <= 0: return
    bw, gap = 190, 26; x0 = (W - 4 * bw - 3 * gap) / 2; y0 = 640
    for i in range(8):
        x = x0 + (i % 4) * (bw + gap); y = y0 + (i // 4) * (bw + gap)
        k = ap(t, t0 + i * 0.12, 0.25)
        inrange = i >= 3
        col = PINK if inrange and t > t1 else (200, 200, 210)
        ctx.set_source_rgba(1, 1, 1, 0.10 * a); rrect(ctx, x, y, bw, bw, 22); ctx.fill()
        if k > 0:
            ctx.set_source_rgba(*rgb(col, (0.75 if inrange and t > t1 else 0.35) * a * k)); rrect(ctx, x, y, bw, bw, 22); ctx.fill()
            font(ctx, 80, True); s = str(i + 1); ctx.set_source_rgba(1, 1, 1, a * k); ctx.move_to(x + bw / 2 - tw(ctx, s) / 2, y + bw / 2 + 28); ctx.show_text(s)
        if i == 7 and t > t1: glow(ctx, x + bw / 2, y + bw / 2, 200, PINK, 0.3 * a)
    font(ctx, 34, True); s = "SEMANAS"; ctx.set_source_rgba(1, 1, 1, 0.7 * a)
    spaced(ctx, s, W / 2 - spaced_w(ctx, s, 4) / 2, y0 + 2 * bw + gap + 70, 4)

def hoofprints(ctx, T, a, x0, col=TEAL):
    if a <= 0: return
    for i in range(7):
        x = x0 - i * 120; y = GY + 40 + (i % 2) * 34
        if x < -40 or x > W + 40: continue
        k = clamp(1 - i * 0.13)
        glow(ctx, x, y, 60, col, 0.35 * a * k)
        ctx.set_source_rgba(*rgb(col, 0.8 * a * k))
        for dx in (-11, 11):
            ctx.save(); ctx.translate(x + dx, y); ctx.scale(9, 16); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def sparkles(ctx, T, a, cx, cy, n=10, R=300, col=GOLD):
    if a <= 0: return
    r = random.Random(9)
    for i in range(n):
        ang = r.uniform(0, 2 * math.pi); rr = r.uniform(R * 0.5, R)
        x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang) * 0.7
        s = (0.5 + 0.5 * math.sin(T * 4 + i * 1.7)) * r.uniform(10, 22)
        ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(x, y - s); ctx.line_to(x + s * 0.3, y); ctx.line_to(x, y + s); ctx.line_to(x - s * 0.3, y); ctx.close_path(); ctx.fill()
        ctx.move_to(x - s, y); ctx.line_to(x, y + s * 0.3); ctx.line_to(x + s, y); ctx.line_to(x, y - s * 0.3); ctx.close_path(); ctx.fill()

def teaser5(ctx, t, T, a, col):
    """Locked '#5' card used in re-hooks."""
    if a <= 0: return
    s = 0.7 + 0.3 * eback(a)
    ctx.save(); ctx.translate(W / 2, 800); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a)
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, "#5") / 2, 30); ctx.show_text("#5")
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

def okapi_walk(ctx, T, x, s=1.15, speed=0.0, **kw):
    okapi(ctx, x, GY, s, T, p=T * 0.9, walk=1.0 if speed else 0.0, **kw)

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, E):
    forest(ctx, T, st)
    # camera: rump close-up -> zoom out with giraffe -> mystery -> reveal
    z = lerp(2.5, 1.0, eout((t - E[2]) / 0.9))
    cx = lerp(250, 540, eout((t - E[2]) / 0.9)); cy = lerp(1040, 900, eout((t - E[2]) / 0.9))
    dim = win(t, E[4], E[7], 0.4)
    gir_a = ap(t, E[2] + 0.3, 0.4) * (1 - ap(t, E[4], 0.4))
    walk_in = eout((t - E[7]) / 1.2)
    def scene():
        ctx.save(); cam(ctx, cx, cy, z)
        faded(ctx, gir_a, lambda: okapi(ctx, 860, GY, 0.9, T, pal=GIRAFFE, neck=2.0, flip=True))
        ox = 400 if t < E[7] else lerp(400, 470, walk_in)
        okapi(ctx, ox, GY, 1.1, T, p=T * 0.9, walk=1.0 if E[7] < t < E[7] + 1.2 else 0.0)
        ctx.restore()
    faded(ctx, 1 - 0.75 * max(dim, 0.8 * ap(t, E[8])), scene)
    front_leaves(ctx, T, 1.0)
    tag(ctx, 300, 560, "¿CEBRA?", GOLD, win(t, E[1], E[2] + 0.2))
    tag(ctx, 780, 560, "¿JIRAFA?", GOLD, win(t, E[3], E[4]))
    qmarks(ctx, T, 0.8 * dim, [(150, 640), (860, 700), (230, 1100)])
    faded(ctx, win(t, E[6], E[7], 0.25), lambda: big_number(ctx, t, E[6], "1901", GOLD, y=860, size=240))
    font(ctx, 36, True)
    a5 = win(t, E[8], 99)
    faded(ctx, a5, lambda: big_number(ctx, t, E[8], "5", GOLD, y=720, size=200))
    chapter_bar(ctx, t - E[8], -1, N, a=a5)
    teaser_a = ap(t, E[10], 0.3)
    if teaser_a > 0:
        tag(ctx, W / 2, 1020, "EL ÚLTIMO: ¿?", GOLD, teaser_a)
    label(ctx, t, E[7], "EL OKAPI · OKAPIA JOHNSTONI", col=LEAFC)

# ------------------------------------------------------------------ dato 1: not a zebra
def scene_d1(ctx, t, T, st, E):
    forest(ctx, T, st)
    chapter_bar(ctx, t, 0, N)
    b = [0, E[2], E[5], E[9], E[11], E[16], E[18], E[22], E[27], 99]
    k = max(i for i in range(len(b) - 1) if t >= b[i])
    # camera per beat
    cams = {0: (540, 900, 1.0), 1: (700, 860, 0.8), 2: (500, 920, 1.0), 3: (620, 920, 0.95), 4: (700, 760, 2.0),
            5: (520, 900, 1.05), 6: (330, 1110, 1.8), 7: (520, 900, 1.05), 8: (520, 900, 1.05)}
    prev = cams[max(0, k - 1)]; cur = cams[k]
    cc = lerp2(prev, cur, eout((t - b[k]) / 0.7)) if k else cur
    dark = ap(t, E[27], 0.5)
    shafts = win(t, E[22], E[27], 0.5)
    def world():
        ctx.save(); cam(ctx, *cc)
        if k == 1: okapi(ctx, 1180, GY, 0.95, T, pal=GIRAFFE, neck=2.0, flip=True, a=ap(t, b[1] + 0.2))
        if k == 3: person_icon(ctx, 860, GY, 1.6, (220, 220, 235), ap(t, b[3] + 0.2))
        okapi(ctx, 460, GY, 1.15, T, p=T * 0.9, walk=1.0 if k in (5, 8) else 0.0)
        if k == 2:  # height arrow + weight
            ha = ap(t, E[5] + 0.1)
            x = 720; y0, y1 = GY, GY - 222 * 1.15 * 1.0 - 110 * 1.15
            ctx.set_source_rgba(*rgb(GOLD, ha)); ctx.set_line_width(6); ctx.move_to(x, y0); ctx.line_to(x, lerp(y0, y1, eout((t - E[5]) / 0.8))); ctx.stroke()
            for yy in (y0, y1): ctx.move_to(x - 20, yy); ctx.line_to(x + 20, yy); ctx.stroke()
        if k == 6:
            ring(ctx, 345, 1160, 62, GOLD, ap(t, E[20]), 4); ring(ctx, 290, 975, 62, GOLD, ap(t, E[21]), 4)
        ctx.restore()
    faded(ctx, 1 - 0.6 * dark, world)
    if shafts > 0:  # bright light shafts over the animal = stripes vanish
        r = random.Random(2)
        for i in range(7):
            x = r.uniform(0, W); w = r.uniform(30, 80)
            g = cairo.LinearGradient(0, 420, 0, GY)
            g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0); g.add_color_stop_rgba(0.5, 1, 0.97, 0.8, 0.28 * shafts); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0.05)
            ctx.set_source(g); ctx.move_to(x, 420); ctx.line_to(x + w, 420); ctx.line_to(x + w - 120, GY); ctx.line_to(x - 120, GY); ctx.close_path(); ctx.fill()
        front_leaves(ctx, T, shafts, seed=7, ymin=900, ymax=1260, n=22)
    front_leaves(ctx, T, 1.0)
    # overlays
    faded(ctx, 1 - ap(t, E[1] - 0.1), lambda: big_number(ctx, t, 0.1, "#1", GOLD, y=760))
    tg = win(t, E[1], E[2]); tag(ctx, W / 2, 620, "CEBRA", RED, tg); cross(ctx, W / 2 + 150, 620, 26, tg)
    tag(ctx, W / 2, 560, "FAMILIA DE LA JIRAFA", GOLD, win(t, E[3], E[5]))
    tag(ctx, 830, 800, "1,5 m", GOLD, win(t, E[5] + 0.3, E[9])); tag(ctx, 830, 640, "200–350 kg", GOLD, win(t, E[7], E[9]))
    tag(ctx, 560, 560, "TAMAÑO DE UN CABALLO", GOLD, win(t, E[9] + 0.2, E[11]))
    tag(ctx, 380, 560, "OSICONOS", GOLD, win(t, E[12], E[16])); tag(ctx, 720, 1130, "CUBIERTOS DE PIEL", GOLD, win(t, E[13], E[16]))
    ta = win(t, E[17], E[18])
    if ta > 0:
        ctx.set_source_rgba(*rgb(OKAPI["body"], ta)); ctx.arc(W / 2 - 250, 590, 34, 0, 2 * math.pi); ctx.fill()
        ring(ctx, W / 2 - 250, 590, 34, (255, 255, 255), ta, 4); tag(ctx, W / 2 + 40, 590, "MARRÓN ROJIZO", GOLD, ta)
    tag(ctx, 760, 1180, "PATAS", GOLD, win(t, E[20], E[22])); tag(ctx, 760, 900, "TRASERO", GOLD, win(t, E[21], E[22]))
    tag(ctx, W / 2, 560, "CAMUFLAJE PERFECTO", LEAFC, win(t, E[25], E[27]))
    qmarks(ctx, T, dark, [(180, 700), (820, 640), (520, 560)])
    label(ctx, t, E[2], "OKAPI · PARIENTE DE LA JIRAFA")

# ------------------------------------------------------------------ dato 2: discovered in 1901
def scene_d2(ctx, t, T, st, E):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 1, N, col=SEPIA)
    b = [0, E[4], E[7], E[10], E[14], E[17], E[20], E[28], E[31], 99]
    k = max(i for i in range(len(b) - 1) if t >= b[i])
    A = lambda i: win(t, b[i], b[i + 1], 0.3)
    faded(ctx, 1 - ap(t, E[2] - 0.2), lambda: big_number(ctx, t, 0.15, "#2", SEPIA, y=760))
    faded(ctx, win(t, E[3] - 0.1, E[4]), lambda: big_number(ctx, t, E[3] - 0.1, "1901", SEPIA, y=820, size=240))
    # forest peoples knew it
    def peoples():
        jungle(ctx, T, 1.0)
        okapi(ctx, 330, GY, 1.0, T)
        for i, x in enumerate((700, 820, 940)):
            person_icon(ctx, x, GY, 1.25 - 0.1 * i, (232, 200, 160), ap(t, E[5] + i * 0.15))
        tag(ctx, 800, 700, "YA LO CONOCÍAN", SEPIA, ap(t, E[6]))
    faded(ctx, A(1), peoples)
    def rumors():
        jungle(ctx, T, 0.6)
        ctx.push_group(); okapi(ctx, 540, GY, 1.1, T); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.25)
        qmarks(ctx, T, 1.0, [(140, 640), (840, 620), (300, 1000), (760, 1050), (520, 560)])
        tag(ctx, W / 2, 1120, "SOLO RUMORES", SEPIA, ap(t, E[9]))
    faded(ctx, A(2), rumors)
    def specimen():  # old museum card with okapi sketch
        ctx.save(); ctx.translate(W / 2, 860); ctx.rotate(-0.03)
        ctx.set_source_rgba(0.93, 0.87, 0.74, 1); rrect(ctx, -380, -330, 760, 660, 18); ctx.fill()
        ctx.set_source_rgba(0.55, 0.42, 0.28, 1); ctx.set_line_width(5); rrect(ctx, -356, -306, 712, 612, 10); ctx.stroke()
        ctx.restore()
        ctx.push_group(); okapi(ctx, 520, 1080, 0.85, T, pal=dict(OKAPI, body=(120, 90, 60), top=(90, 64, 40), belly=(110, 80, 52), stripe=(110, 80, 52), leg=(236, 222, 196))); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.85)
        font(ctx, 40, True); s = "1901"; ctx.set_source_rgba(0.35, 0.25, 0.15, 1); ctx.move_to(W / 2 - tw(ctx, s) / 2, 1150); ctx.show_text(s)
        tag(ctx, W / 2, 610, "HARRY JOHNSTON", SEPIA, ap(t, E[11]))
        tag(ctx, W / 2, 1260, "PIELES Y CRÁNEOS", SEPIA, ap(t, E[12]))
    faded(ctx, A(3), specimen)
    def sciname():
        okapi(ctx, 540, GY, 1.0, T)
        big_text(ctx, "Okapia johnstoni", 620, 92, SEPIA, ap(t, E[16] - 0.2), italic=True)
        tag(ctx, W / 2, 470 + 0 * T, "NOMBRE CIENTÍFICO", SEPIA, ap(t, E[15]))
    faded(ctx, A(4), sciname)
    def unicorn():
        jungle(ctx, T, 0.8)
        glow(ctx, W / 2, 900, 420, (255, 230, 160), 0.35)
        okapi(ctx, 470, GY, 1.15, T, p=T * 0.9, walk=1.0)
        sparkles(ctx, T, 1.0, W / 2, 860, n=14, R=380)
        tag(ctx, W / 2, 560, "EL UNICORNIO AFRICANO", GOLD, ap(t, E[18]))
    faded(ctx, A(5), unicorn)
    def mapa():
        africa_map(ctx, t, T, 1.0, ap(t, E[22] + 0.2), ap(t, E[26]))
        tag(ctx, W / 2, 1240, "R. D. DEL CONGO", LEAFC, ap(t, E[24]) * (1 - ap(t, E[26])))
        tag(ctx, W / 2, 1240, "UGANDA: YA NO HAY", RED, ap(t, E[26]))
    faded(ctx, A(6), mapa)
    def danger():
        jungle(ctx, T, 0.7)
        okapi(ctx, 470, GY, 1.15, T)
        a = ap(t, E[29])
        glow(ctx, W / 2, 620, 260, RED, 0.4 * a)
        ctx.set_source_rgba(*rgb(RED, a)); rrect(ctx, W / 2 - 300, 560, 600, 110, 55); ctx.fill()
        font(ctx, 50, True); s = "EN PELIGRO"; ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(W / 2 - tw(ctx, s) / 2, 632); ctx.show_text(s)
    faded(ctx, A(7), danger)
    def tease():
        jungle(ctx, T, 1.0)
        ctx.save(); cam(ctx, 700, 760, 2.0)
        okapi(ctx, 460, GY, 1.15, T, tongue=0.25 + 0.1 * math.sin(T * 5))
        ctx.restore()
        tag(ctx, W / 2, 1150, "¿Y ESA LENGUA?", PURP, ap(t, E[32]))
    faded(ctx, A(8), tease)
    label(ctx, t, E[1], "DESCUBIERTO EN 1901", col=SEPIA)

# ------------------------------------------------------------------ dato 3: tongue
def scene_d3(ctx, t, T, st, E):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 2, N, col=PURP)
    b = [0, E[4], E[6], E[8], E[12], E[16], E[19], E[26], 99]
    k = max(i for i in range(len(b) - 1) if t >= b[i])
    A = lambda i: win(t, b[i], b[i + 1], 0.3)
    def head_close():
        jungle(ctx, T, 0.8)
        ctx.save(); cam(ctx, 700, 760, 2.1, sy=900)
        okapi(ctx, 460, GY, 1.15, T, tongue=ap(t, E[2] - 0.3, 1.2))
        ctx.restore()
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#3", PURP, y=760))
        faded(ctx, ap(t, E[3] - 0.1), lambda: big_number(ctx, t, E[3] - 0.1, "45 cm", PURP, y=640, size=170))
    faded(ctx, A(0), head_close)
    def rulers():
        px = 18.0; x0 = (W - 45 * px) / 2
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        kk = eout((t - b[1]) / 1.0)
        ctx.set_source_rgba(*rgb(OKAPI["tongue"], 1)); ctx.set_line_width(46); ctx.move_to(x0, 700); ctx.line_to(x0 + 45 * px * kk, 700); ctx.stroke()
        font(ctx, 36, True); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.move_to(x0, 640); ctx.show_text("LENGUA DEL OKAPI · 45 cm")
        ruler(ctx, x0, 860, 30, px, ap(t, E[5] - 0.6))
        ruler(ctx, x0 + 30 * px + 8, 860, 15, px, ap(t, E[5] + 0.3), col=(246, 180, 100))
        tag(ctx, x0 + 15 * px, 1010, "30 cm", GOLD, ap(t, E[5] - 0.4)); tag(ctx, x0 + 37.5 * px, 1010, "+ 15", GOLD, ap(t, E[5] + 0.4))
    faded(ctx, A(1), rulers)
    def compare():
        bars(ctx, t - b[2], [("Okapi", 45, PURP), ("Jirafa", 50, (230, 182, 104))], PURP, unit_max=55, y0=700)
        tag(ctx, W / 2, 1180, "CENTÍMETROS", PURP, ap(t, b[2] + 0.5))
    faded(ctx, A(2), compare)
    def proportion():
        jungle(ctx, T, 0.6)
        okapi(ctx, 1010, GY, 0.85, T, pal=GIRAFFE, neck=2.0, flip=True, tongue=0.5)
        okapi(ctx, 250, GY, 0.95, T, tongue=0.9)
        tag(ctx, W / 2, 560, "EN PROPORCIÓN: MÁS LARGA", PURP, ap(t, E[11]))
    faded(ctx, A(3), proportion)
    def color():
        jungle(ctx, T, 0.8)
        ctx.save(); cam(ctx, 720, 760, 2.3, sy=880)
        okapi(ctx, 460, GY, 1.15, T, tongue=0.85 + 0.1 * math.sin(T * 3))
        ctx.restore()
        a = ap(t, E[13])
        ctx.set_source_rgba(*rgb(OKAPI["tongue"], a)); ctx.arc(W / 2 - 200, 560, 34, 0, 2 * math.pi); ctx.fill()
        ring(ctx, W / 2 - 200, 560, 34, (255, 255, 255), a, 4); tag(ctx, W / 2 + 40, 560, "CASI MORADA", PURP, a)
        tag(ctx, W / 2, 1200, "PRENSIL: COMO UNA MANO", PURP, ap(t, E[15]))
    faded(ctx, A(4), color)
    def browse():
        st["bg"].draw(ctx, T, glow_y=900)
        jungle(ctx, T, 0.9)
        branch(ctx, 560, 640, 1080, 560)
        r = random.Random(3)
        pull = ap(t, E[17], 0.8)
        for i in range(7):
            lx = 640 + i * 60; ly = 640 - i * 12 + 30 * (i % 2)
            fall = clamp((t - E[17] - i * 0.15) / 1.4) if i < 3 else 0
            leaf(ctx, lx - 80 * fall, ly + 500 * fall * fall, 1.3, -1.2 + i * 0.4 + 3 * fall, 1 - fall * 0.8)
        okapi(ctx, 380, GY, 1.15, T, tongue=0.4 + 0.6 * pull, head_dip=-0.25)
        tag(ctx, W / 2, 1180, "ARRANCA HOJAS", LEAFC, ap(t, E[17]))
    faded(ctx, A(5), browse)
    def lick():
        jungle(ctx, T, 0.8)
        to_ear = ap(t, E[22], 0.6)
        lk = ap(t, E[20], 0.6) * (0.85 + 0.15 * math.sin(T * 6))
        ctx.save(); cam(ctx, 720, 760, 2.4, sy=880)
        okapi(ctx, 460, GY, 1.15, T, tongue=1.0, lick=lk, lick_to=(lerp(14, -22, to_ear), lerp(-10, -36, to_ear)))
        ctx.restore()
        tag(ctx, 260, 560, "OJOS", PURP, ap(t, E[21])); tag(ctx, 820, 560, "OREJAS", PURP, ap(t, E[22]))
        tag(ctx, W / 2, 1200, "¡SE LIMPIA SOLO!", GOLD, ap(t, E[23]))
    faded(ctx, A(6), lick)
    faded(ctx, A(7), lambda: teaser5(ctx, t, T, ap(t, b[7], 0.4), PURP))
    label(ctx, t, E[1], "LENGUA · HASTA 45 CM", col=PURP)

# ------------------------------------------------------------------ dato 4: infrasound
def scene_d4(ctx, t, T, st, E):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 3, N, col=TEAL)
    b = [0, E[5], E[11], E[14], E[17], E[21], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.3)
    def mom_calf(waves=1.0, eyes=0.0, dark=0.0):
        jungle(ctx, T, 1.0)
        okapi(ctx, 330, GY, 1.1, T, head_dip=0.35)
        okapi(ctx, 800, GY, 0.62, T, calf=True, flip=True)
        sound_waves(ctx, 590, 900, T, TEAL, waves, n=4, spread=0.5, ang=0.3, rmax=180)
        if dark > 0: ctx.set_source_rgba(0.0, 0.03, 0.04, 0.55 * dark); ctx.paint()
        eyes_dark(ctx, 930, 620, T, eyes)
    def s0():
        mom_calf(ap(t, E[4]))
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#4", TEAL, y=760))
        tag(ctx, W / 2, 560, "SHHH… HABLA EN SECRETO", TEAL, win(t, E[1], E[2] + 0.5))
        tag(ctx, W / 2, 560, "INFRASONIDOS", TEAL, ap(t, E[4]))
    faded(ctx, A(0), s0)
    faded(ctx, A(1), lambda: hz_scale(ctx, t, E[8], E[9] + 0.3, 1.0, T))
    def s2():
        bowhead(ctx, W / 2 + 40, 980, 0.85, T)
        tag(ctx, W / 2, 620, "ELEFANTES", TEAL, ap(t, E[11]))
        tag(ctx, W / 2, 720, "BALLENAS", TEAL, ap(t, E[12]))
        tag(ctx, W / 2, 1240, "TAMBIÉN USAN INFRASONIDOS", TEAL, ap(t, E[13]))
    faded(ctx, A(2), s2)
    def s3():
        mom_calf(0.5, ap(t, E[14] + 0.3), 0.6)
        tag(ctx, W / 2, 1180, "SIN DELATARSE", TEAL, ap(t, E[16]))
    faded(ctx, A(3), s3)
    def s4():
        jungle(ctx, T, 1.0)
        x = lerp(200, 760, clamp((t - b[4]) / 3.5))
        hoofprints(ctx, T, ap(t, E[19]), x - 120)
        okapi(ctx, x, GY, 1.1, T, p=T * 0.9, walk=1.0)
        tag(ctx, W / 2, 560, "GLÁNDULAS EN LAS PEZUÑAS", TEAL, ap(t, E[19]))
    faded(ctx, A(4), s4)
    faded(ctx, A(5), lambda: teaser5(ctx, t, T, ap(t, b[5], 0.4), TEAL))
    label(ctx, t, E[2], "INFRASONIDOS · 14 HZ", col=TEAL)

# ------------------------------------------------------------------ dato 5: calves don't poop
def scene_d5(ctx, t, T, st, E):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 4, N, col=PINK)
    b = [0, E[3], E[6], E[9], E[12], E[17], E[21], E[24], E[27], 99]
    A = lambda i: win(t, b[i], b[i + 1], 0.3)
    def nest(calf_a=1.0, x=540, s=0.8, leaves=1.0):
        jungle(ctx, T, 1.0)
        okapi(ctx, x, GY, s, T, calf=True, a=calf_a)
        front_leaves(ctx, T, leaves, seed=11, ymin=1050, ymax=1270, n=18)
    def s0():
        nest()
        faded(ctx, 1 - ap(t, E[1]), lambda: big_number(ctx, t, 0.1, "#5", PINK, y=760))
        pa = ap(t, E[2]); poop(ctx, W / 2, 760, 1.6, pa); cross(ctx, W / 2, 700, 120, pa)
    faded(ctx, A(0), s0)
    def s1():
        jungle(ctx, T, 1.0)
        okapi(ctx, 520, GY, 0.8, T, calf=True, p=T * 0.9, walk=ap(t, E[4]))
        faded(ctx, ap(t, E[5] - 0.1), lambda: big_number(ctx, t, E[5] - 0.1, "30 min", PINK, y=640, size=160))
        tag(ctx, W / 2, 470, "YA CAMINA", PINK, ap(t, E[4]))
    faded(ctx, A(1), s1)
    def s2():
        nest(leaves=ap(t, E[7], 0.8))
        tag(ctx, W / 2, 560, "ESCONDIDA EN UN NIDO", LEAFC, ap(t, E[7]))
    faded(ctx, A(2), s2)
    faded(ctx, A(3), lambda: calendar(ctx, t, b[3], E[10], 1.0, T))
    def s4():
        nest(leaves=1.0)
        why = win(t, E[12], E[13])
        big_text(ctx, "¿POR QUÉ?", 760, 110, PINK, why)
        sm = ap(t, E[13])
        poop(ctx, 300, 1160, 0.8, sm); smell(ctx, 300, 1060, T, sm)
        eyes_dark(ctx, 860, 640, T, ap(t, E[15]))
        tag(ctx, 860, 560, "LEOPARDO", RED, ap(t, E[16]))
    faded(ctx, A(4), s4)
    def s5():
        jungle(ctx, T, 1.0)
        okapi(ctx, lerp(820, 1200, ap(t, E[18], 1.5)), GY, 1.0, T, p=T * 0.9, walk=1.0, a=1 - ap(t, E[19]))
        okapi(ctx, 330, GY, 0.75, T, calf=True)
        sound_waves(ctx, 470, 980, T, PINK, ap(t, E[19] - 0.4), n=3, spread=0.5, ang=-0.2, rmax=180)
        tag(ctx, 300, 600, "BALA", PINK, ap(t, E[19])); tag(ctx, 560, 680, "TOSE", PINK, ap(t, E[20])); tag(ctx, 800, 600, "SILBA", PINK, ap(t, E[20] + 0.4))
    faded(ctx, A(5), s5)
    def s6():
        nest(calf_a=1 - 0.8 * ap(t, E[23], 0.8))
        eyes_dark(ctx, lerp(200, 900, clamp((t - b[6]) / 3.2)), 620, T, 1.0)
        tag(ctx, W / 2, 1180 - 600, "CASI INVISIBLE", PINK, ap(t, E[23]))
    faded(ctx, A(6), s6)
    def s7():
        jungle(ctx, T, 1.0)
        okapi(ctx, 400, GY, 1.15, T, head_dip=0.5)
        okapi(ctx, 520, GY, 0.6, T, calf=True, head_dip=0.6)
        heart(ctx, W / 2 + 160, 620 + 8 * math.sin(T * 3), 1.0, PINK, ap(t, E[26]))
    faded(ctx, A(7), s7)
    def s8():
        jungle(ctx, T, 1.0)
        okapi(ctx, lerp(300, 620, clamp((t - b[8]) / 3)), GY, 0.95, T, p=T * 0.9, walk=1.0)
        faded(ctx, ap(t, b[8]), lambda: big_number(ctx, t, b[8], "6 meses", PINK, y=640, size=150))
        tag(ctx, W / 2, 470, "¡INDEPENDIENTE!", PINK, ap(t, E[29]))
    faded(ctx, A(8), s8)
    label(ctx, t, E[2], "LAS CRÍAS · 4 A 8 SEMANAS SIN CACA", col=PINK)

def build(EV):
    return [
        ("hook", BG((26, 64, 44), (8, 20, 14), (140, 220, 150), 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((30, 66, 40), (10, 22, 14), (240, 200, 120), 2), lambda ctx, t, T, st: scene_d1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((70, 52, 34), (20, 14, 10), (226, 190, 140), 3), lambda ctx, t, T, st: scene_d2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((48, 30, 74), (14, 10, 24), (190, 130, 240), 4), lambda ctx, t, T, st: scene_d3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((18, 60, 66), (6, 18, 22), (100, 220, 210), 5), lambda ctx, t, T, st: scene_d4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((74, 40, 34), (20, 10, 10), (250, 150, 120), 6), lambda ctx, t, T, st: scene_d5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][4])),
    ]
