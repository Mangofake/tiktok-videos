"""Episode 21 (ilustrado): Top 5 los mejores constructores del reino animal
(pergolero satinado, pez globo de Amami, tejedor sociable, castor, termitas de Brasil)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (250, 200, 60)
RED = (230, 70, 60)
BLUE = (70, 140, 255)
SEA = (150, 210, 255)
GREEN = (90, 200, 110)
WARN = dict(bg=(60, 20, 20), border=RED, fg=(255, 200, 190))
COLD = dict(bg=(16, 40, 70), border=SEA, fg=(200, 235, 255))
EARTH = dict(bg=(70, 45, 20), border=GOLD, fg=(255, 226, 150))

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def pp(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)
def win(t, a, b): return ap(t, a) * (1 - ap(t, b)) if b is not None else ap(t, a)

def cam(ctx, t, dur, z0=1.0, z1=1.06, cx=W / 2, cy=900, px=0.0):
    k = ease(t / max(dur, 0.1)); z = lerp(z0, z1, k)
    ctx.translate(cx + px * k, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def counter(ctx, t, t0, a, b, y, col, size=170, dur=1.2, suffix="", prefix="", alpha=1.0, dec=0):
    if t < t0 or alpha <= 0: return
    v = lerp(a, b, eout((t - t0) / dur))
    txt = prefix + (f"{v:.{dec}f}".replace(".", ",") if dec else f"{int(round(v)):,}".replace(",", ".")) + suffix
    k = ap(t, t0, 0.15) * alpha; s = pp(t, t0)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    font(ctx, size, True)
    ctx.set_source_rgba(0, 0, 0, 0.45 * k); ctx.move_to(-tw(ctx, txt) / 2 + 6, size * 0.35 + 8); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, k)); ctx.move_to(-tw(ctx, txt) / 2, size * 0.35); ctx.show_text(txt)
    ctx.restore()

def bigtext(ctx, t, t0, txt, y, col=GOLD, size=150, alpha=1.0):
    if t < t0 or alpha <= 0: return
    k = ap(t, t0, 0.15) * alpha; s = pp(t, t0)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); font(ctx, size, True)
    ctx.set_source_rgba(0, 0, 0, 0.45 * k); ctx.move_to(-tw(ctx, txt) / 2 + 6, size * 0.35 + 8); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, k)); ctx.move_to(-tw(ctx, txt) / 2, size * 0.35); ctx.show_text(txt)
    ctx.restore()

def follow_pill(ctx, t, t0, dur=2.6):
    """'+ SÍGUEME' pop-in near the top (mid-video follow ask)."""
    k = win(t, t0, t0 + dur)
    if k <= 0: return
    s = pp(t, t0) * (1 + 0.04 * math.sin(t * 9))
    ctx.save(); ctx.translate(W / 2, 560); ctx.scale(s, s)
    pill(ctx, 0, 0, "+ SÍGUEME", bg=(200, 30, 70), border=(255, 255, 255), fg=(255, 255, 255), a=k, size=58)
    ctx.restore()

def bubbles(ctx, T, x, y, n=8, a=1.0, seed=2):
    r = random.Random(seed)
    for i in range(n):
        ph = (T * r.uniform(0.4, 0.8) + r.random()) % 1.0
        bubble(ctx, x + r.uniform(-60, 60) + 15 * math.sin(T * 3 + i), y - ph * 500, r.uniform(6, 16), a=a * (1 - ph))

def qmarks(ctx, t, t0, T, pts=((240, 700), (860, 650))):
    font(ctx, 180, True)
    for k, (qx, qy) in enumerate(pts):
        q = ap(t, t0 + 0.2 * k)
        if q > 0: ctx.set_source_rgba(1, 1, 1, q); ctx.move_to(qx, qy + 10 * math.sin(T * 3 + k)); ctx.show_text("?")

def blue_item(ctx, kind, x, y, s, a=1.0, rot=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    glow(ctx, 0, 0, 120, BLUE, 0.35 * a)
    ctx.set_source_rgba(*rgb((50, 110, 240), a))
    if kind == "cap":
        ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*rgb((30, 70, 190), a)); ctx.set_line_width(8)
        for k in range(24): th = k / 24 * 2 * math.pi; ctx.move_to(52 * math.cos(th), 52 * math.sin(th)); ctx.line_to(62 * math.cos(th), 62 * math.sin(th)); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 0.45 * a); _ellipse(ctx, -16, -18, 20, 10, -0.5); ctx.fill()
    elif kind == "peg":
        rrect(ctx, -110, -18, 220, 36, 10); ctx.fill(); rrect(ctx, -110, 22, 220, 30, 10); ctx.fill()
        ctx.set_source_rgba(0.8, 0.8, 0.85, a); ctx.rectangle(-30, -20, 30, 76); ctx.fill()
    elif kind == "feather":
        ctx.move_to(-120, 20); ctx.curve_to(-40, -60, 60, -60, 120, -10); ctx.curve_to(60, 30, -40, 50, -120, 20); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.7 * a); ctx.set_line_width(4); ctx.move_to(-130, 24); ctx.curve_to(-30, -10, 60, -20, 120, -10); ctx.stroke()
    else:
        for k in range(6): _ellipse(ctx, 40 * math.cos(k * 1.047), 40 * math.sin(k * 1.047), 34, 24, k * 1.047); ctx.fill()
        ctx.set_source_rgba(1, 0.86, 0.4, a); ctx.arc(0, 0, 20, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def sand_floor(ctx, y=1150, T=0.0):
    g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgba(0, 0.86, 0.8, 0.62); g.add_color_stop_rgba(1, 0.6, 0.54, 0.4)
    ctx.set_source(g); ctx.move_to(0, y); ctx.curve_to(300, y - 30, 700, y + 20, W, y - 10); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    halftone(ctx, a=0.10, cell=10, col=(80, 60, 30), y0=y, y1=H)

def seabed_top(ctx, T):
    """Looking down at the sandy sea floor (for the circle)."""
    g = cairo.RadialGradient(W / 2, 900, 100, W / 2, 900, 1100); g.add_color_stop_rgba(0, 0.82, 0.8, 0.66); g.add_color_stop_rgba(1, 0.32, 0.46, 0.5)
    ctx.set_source(g); ctx.paint()
    for i in range(5):
        x = 150 + i * 200 + 40 * math.sin(T * 0.5 + i)
        ctx.set_source_rgba(1, 1, 1, 0.07); _ellipse(ctx, x, 900 + 60 * math.sin(T * 0.4 + i * 2), 260, 60, 0.4); ctx.fill()
    halftone(ctx, a=0.12, cell=12)

def diver(ctx, x, y, s, T, a=1.0):
    """Scuba diver swimming left->right (horizontal)."""
    ctx.save(); ctx.translate(x, y + 8 * math.sin(T * 2)); ctx.scale(s, s)
    ctx.set_source_rgba(0.12, 0.14, 0.2, a); _ellipse(ctx, 0, 0, 150, 42); ctx.fill()
    ctx.set_source_rgba(0.95, 0.75, 0.15, a); rrect(ctx, -110, -80, 170, 44, 20); ctx.fill()
    kick = 0.4 * math.sin(T * 5)
    for k, ph in ((0, 0), (1, math.pi)):
        ctx.save(); ctx.translate(-140, 10); ctx.rotate(kick * (1 if k else -1))
        ctx.set_source_rgba(0.12, 0.14, 0.2, a); rrect(ctx, -110, -14, 110, 28, 12); ctx.fill()
        ctx.set_source_rgba(0.95, 0.45, 0.15, a); ctx.move_to(-110, -10); ctx.line_to(-190, -40); ctx.line_to(-190, 30); ctx.line_to(-110, 12); ctx.close_path(); ctx.fill()
        ctx.restore()
    ctx.set_source_rgba(0.95, 0.78, 0.62, a); ctx.arc(180, -6, 40, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.2, 0.25, 0.3, a); rrect(ctx, 175, -34, 50, 34, 8); ctx.fill()
    ctx.set_source_rgba(0.6, 0.85, 1, 0.9 * a); rrect(ctx, 182, -28, 38, 22, 6); ctx.fill()
    ctx.set_source_rgba(0.12, 0.14, 0.2, a); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(100, 10); ctx.line_to(170, 60 + 10 * math.sin(T * 3)); ctx.stroke()
    ctx.restore()
    bubbles(ctx, T, x + 200 * s, y - 40, n=5, a=a, seed=7)

def conifer(ctx, x, y, h, col, a=1.0):
    ctx.set_source_rgba(*rgb(col, a))
    for k in range(4):
        yy = y - h * (0.2 + k * 0.22); w = h * (0.32 - k * 0.06)
        ctx.move_to(x - w, yy + h * 0.2); ctx.line_to(x, yy - h * 0.2); ctx.line_to(x + w, yy + h * 0.2); ctx.close_path(); ctx.fill()
    ctx.rectangle(x - h * 0.03, y - h * 0.2, h * 0.06, h * 0.2); ctx.fill()

def north_forest(ctx, T, mood="day", water_y=1180):
    if mood == "day": sky(ctx, (110, 170, 215), (220, 236, 230), mid=(170, 210, 225))
    else: sky(ctx, (60, 50, 100), (250, 170, 110), mid=(220, 120, 110))
    sun(ctx, 820, 460, 80, col=(255, 236, 160) if mood == "day" else (255, 190, 120))
    hills(ctx, 900, (110, 140, 130), amp=40, seed=2, a=0.8)
    r = random.Random(4)
    for i in range(22): conifer(ctx, r.uniform(-20, W + 20), r.uniform(960, 1060), r.uniform(150, 260), (40, 80, 60) if i % 2 else (30, 64, 50))
    halftone(ctx, a=0.10, cell=14)
    g = cairo.LinearGradient(0, water_y - 120, 0, H); g.add_color_stop_rgba(0, 0.3, 0.55, 0.65); g.add_color_stop_rgba(1, 0.08, 0.2, 0.3)
    ctx.set_source(g); ctx.rectangle(0, water_y - 120, W, H); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(4)
    for k in range(8):
        xx = (k * 160 + T * 30) % (W + 200) - 100; yy = water_y - 80 + (k % 3) * 70
        ctx.move_to(xx, yy); ctx.line_to(xx + 80, yy); ctx.stroke()

def savanna_sky(ctx, T, mood="day"):
    th = dict(day=((120, 180, 230), (250, 224, 170), (190, 210, 220)), dusk=((60, 40, 90), (250, 160, 90), (220, 110, 90)),
              night=((8, 12, 36), (30, 40, 80), (16, 24, 56)))[mood]
    sky(ctx, th[0], th[1], mid=th[2])
    if mood == "night":
        r = random.Random(3)
        for i in range(70): ctx.set_source_rgba(1, 1, 1, 0.4 + 0.3 * math.sin(T * 2 + i)); ctx.arc(r.uniform(0, W), r.uniform(0, 900), r.uniform(1, 2.5), 0, 2 * math.pi); ctx.fill()
        sun(ctx, 820, 470, 60, col=(240, 240, 220))
    else: sun(ctx, 820, 520, 100, col=(255, 220, 120))
    halftone(ctx, a=0.08, cell=14)

def nest_tree(ctx, x, y, s, T, a=1.0, xray=0.0, warm=0.0, grow=1.0, birds=0.0, tilt=0.0, night=False):
    """Camelthorn tree with a sociable-weaver nest; (x, y) = trunk base."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    col = (60, 44, 32) if not night else (30, 26, 30)
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(-40, 0); ctx.curve_to(-30, -200, -50, -400, -20, -560); ctx.line_to(30, -560)
    ctx.curve_to(10, -400, 40, -200, 50, 0); ctx.close_path(); ctx.fill()
    ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, -540); ctx.line_to(-300, -760); ctx.stroke(); ctx.move_to(0, -540); ctx.line_to(320, -770); ctx.stroke()
    ctx.set_source_rgba(*rgb((70, 110, 60) if not night else (30, 50, 40), a)); _ellipse(ctx, 0, -830, 520, 110); ctx.fill()
    ctx.set_source_rgba(*rgb((90, 140, 70) if not night else (40, 64, 50), a)); _ellipse(ctx, -80, -870, 360, 70); ctx.fill()
    weaver_nest(ctx, 0, -760, 1.0, a=a, xray=xray, warm=warm, grow=grow, T=T, birds=birds)
    ctx.restore()

def sat_view(ctx, T, col=(80, 120, 70), seed=4):
    ctx.set_source_rgba(*rgb(col)); ctx.paint()
    r = random.Random(seed)
    for i in range(60):
        ctx.set_source_rgba(*rgb(mul(col, r.uniform(0.7, 1.25)), 0.6)); _ellipse(ctx, r.uniform(0, W), r.uniform(0, H), r.uniform(40, 160), r.uniform(30, 90), r.uniform(0, 3)); ctx.fill()
    halftone(ctx, a=0.10, cell=10)

def viewfinder(ctx, a=1.0, T=0.0, txt="SAT"):
    ctx.set_source_rgba(0.6, 1, 0.6, 0.9 * a); ctx.set_line_width(6)
    for (x, y, dx, dy) in ((120, 470, 1, 1), (960, 470, -1, 1), (120, 1250, 1, -1), (960, 1250, -1, -1)):
        ctx.move_to(x, y + dy * 70); ctx.line_to(x, y); ctx.line_to(x + dx * 70, y); ctx.stroke()
    font(ctx, 28, True); ctx.move_to(150, 520); ctx.show_text(txt)
    if int(T * 2) % 2: ctx.arc(930, 510, 10, 0, 2 * math.pi); ctx.fill()

def bar_row(ctx, y, label, val, vmax, col, k, a=1.0, txt=None):
    if a <= 0: return
    w = 760 * val / vmax * clamp(k)
    font(ctx, 40, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(160, y - 20); ctx.show_text(label)
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); rrect(ctx, 160, y, 760, 80, 14); ctx.fill()
    if w > 4: ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, 160, y, w, 80, 14); ctx.fill()
    if txt and k > 0.6:
        font(ctx, 44, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(180, y + 56); ctx.show_text(txt)

def dim_arrow(ctx, x0, y0, x1, y1, k, a=1.0, col=(255, 255, 255)):
    if k <= 0: return
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6); ctx.move_to(x0, y0); ctx.line_to(xe, ye); ctx.stroke()
    ang = math.atan2(ye - y0, xe - x0)
    for (px, py, an) in ((x0, y0, ang + math.pi), (xe, ye, ang)):
        ctx.move_to(px, py); ctx.line_to(px - 26 * math.cos(an - 0.5), py - 26 * math.sin(an - 0.5)); ctx.line_to(px - 26 * math.cos(an + 0.5), py - 26 * math.sin(an + 0.5)); ctx.close_path(); ctx.fill()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.12, cy=1000)
        space_bg(ctx, T)
        globe(ctx, 540, 1100, 380, T, spin=T * 0.1)
        satellite(ctx, 540 + 40 * math.sin(T * 0.6), 560, 0.7, T, beam=ap(t, e[2], 0.6))
        ctx.restore()
        qmarks(ctx, t, e[0], T, pts=((150, 820), (860, 780)))
        pill(ctx, 540, 1370, "SE VE DESDE EL ESPACIO", a=ap(t, e[3]))
    elif t < e[6]:
        north_forest(ctx, T)
        beaver(ctx, 520, 1180, 1.5, T, swim=1.0, look=0.2)
        k = ap(t, e[5], 0.25)
        if k > 0:
            ctx.set_source_rgba(*rgb(RED, k)); ctx.set_line_width(36); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(330, 700); ctx.line_to(330 + 420 * k, 700 + 420 * k); ctx.stroke()
            ctx.move_to(750, 700); ctx.line_to(750 - 420 * k, 700 + 420 * k); ctx.stroke()
        pill(ctx, 540, 1370, "NO ES EL CASTOR", **WARN, a=ap(t, e[5]))
    elif t < e[10]:
        ctx.save(); cam(ctx, t - e[6], e[10] - e[6], 1.0, 1.06, cy=1200)
        studio(ctx, (40, 100, 160))
        q = lambda i: ap(t, e[7] + 0.18 * i)
        songbird(ctx, 150, 1270, 1.0 * pp(t, e[7]), T, a=q(0), pal=SATIN)
        pufferfish(ctx, 360, 1110, 0.9 * pp(t, e[7] + 0.18), T, a=q(1))
        songbird(ctx, 560, 1270, 0.95 * pp(t, e[7] + 0.36), T, a=q(2), pal=WEAVER, phase=1)
        beaver(ctx, 780, 1270, 0.65 * pp(t, e[7] + 0.54), T, a=q(3))
        termite(ctx, 975, 1260, 1.2 * pp(t, e[7] + 0.72), T, a=q(4), walk=0.3)
        ctx.restore()
        big_number(ctx, t, e[7], "TOP 5", GOLD, y=620, size=190)
        pill(ctx, 540, 1370, "LOS MEJORES CONSTRUCTORES", a=ap(t, e[8]))
    else:
        ctx.save(); cam(ctx, t - e[10], dur - e[10], 1.0, 1.15, cy=1150)
        caatinga(ctx, T, mood="dusk", mounds=14)
        ctx.set_source_rgba(0.1, 0.05, 0.1, 0.35); ctx.paint()
        ctx.restore()
        qmarks(ctx, t, e[10], T, pts=((480, 1010),))
        counter(ctx, t, e[11], 0, 4000, 620, GOLD, size=170, suffix=" AÑOS", dur=1.3)
        pill(ctx, 540, 1370, "EL Nº 1… SIGUE TRABAJANDO", a=ap(t, e[10]))

# ------------------------------------------------------------------ #5 pergolero satinado
def scene_pergolero(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.08, cy=1150)
        jungle(ctx, T, "day")
        x = lerp(1200, 560, eout(t / 1.4))
        songbird(ctx, x, 1290, 1.7, T, pal=SATIN, hop=1.0 - ap(t, 1.3, 0.4))
        ctx.restore()
        big_number(ctx, t, e[0], "#5", GOLD, y=600, size=200)
        pill(ctx, 540, 1370, "PERGOLERO SATINADO", a=ap(t, e[1]))
        pill(ctx, 540, 780, "AUSTRALIA", **COLD, a=ap(t, e[3]), size=34)
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[4], e[8] - e[4], 1.0, 1.1, cy=1250)
        jungle(ctx, T, "day")
        bower(ctx, 540, 1260, 1.25, build=ap(t, e[4], 3.0), deco=0.0)
        songbird(ctx, 850, 1290, 1.0, T, pal=SATIN, flip=True, twig=True, hop=0.5)
        ctx.restore()
        pill(ctx, 540, 1370, "UN PASILLO DE RAMITAS", a=ap(t, e[5]))
    elif t < e[12]:
        ctx.save(); cam(ctx, t - e[8], e[12] - e[8], 1.1, 1.35, cy=1250)
        jungle(ctx, T, "day")
        bower(ctx, 540, 1260, 1.25, build=1.0, deco=ap(t, e[9], 2.2))
        songbird(ctx, 260, 1300, 0.95, T, pal=SATIN, item=(50, 110, 240), look=0.3 * math.sin(T * 2))
        ctx.restore()
        pill(ctx, 540, 1370, "SOLO COSAS AZULES", bg=(16, 30, 80), border=BLUE, fg=(190, 215, 255), a=ap(t, e[11]))
    elif t < e[16]:
        studio(ctx, (40, 50, 120))
        items = (("feather", 300, 720, e[12], -0.3), ("flower", 780, 700, e[12] + 0.5, 0.0), ("cap", 300, 1040, e[14], 0.0), ("peg", 760, 1060, e[15], 0.3))
        for kind, x, y, t0, rot in items:
            blue_item(ctx, kind, x, y + 8 * math.sin(T * 2 + x), 1.2 * pp(t, t0), a=ap(t, t0), rot=rot)
        songbird(ctx, 540, 1290, 0.9, T, pal=SATIN, look=0.2)
        pill(ctx, 540, 1370, "TAPAS · PINZAS · PLUMAS", bg=(16, 30, 80), border=BLUE, fg=(190, 215, 255), a=ap(t, e[14]))
    elif t < e[19]:
        ctx.save(); cam(ctx, t - e[16], e[19] - e[16], 1.25, 1.45, cy=1200, px=-60)
        jungle(ctx, T, "dusk")
        bower(ctx, 540, 1260, 1.25, build=1.0, deco=1.0, paint=ap(t, e[16], 2.0))
        songbird(ctx, 470, 1100, 0.9, T, pal=SATIN, beak=0.6 + 0.4 * math.sin(T * 8), twig=False)
        ctx.restore()
        for k in range(3):
            ph = (T * 1.4 + k / 3) % 1.0
            drop(ctx, 620 + 20 * k, lerp(980, 1100, ph), 0.4, (150, 190, 120), a=(1 - ph) * ap(t, e[17]))
        pill(ctx, 540, 1370, "PINTA CON SALIVA", a=ap(t, e[16]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[19], e[22] - e[19], 1.0, 1.08, cy=1250)
        jungle(ctx, T, "day")
        bower(ctx, 540, 1260, 1.0, build=1.0, deco=1.0, paint=1.0)
        songbird(ctx, 260, 1300, 1.05, T, pal=SATIN, hop=0.8, flap=1.0, beak=0.5)
        fx = lerp(1250, 830, eout((t - e[19]) / 1.4))
        songbird(ctx, fx, 1300, 0.95, T, pal=GREENBIRD, flip=True, phase=2.0)
        ctx.restore()
        heart(ctx, 560, 820 + 8 * math.sin(T * 3), 1.0 * pp(t, e[21]), (240, 80, 100), a=ap(t, e[21]))
        pill(ctx, 540, 1370, "PARA IMPRESIONAR A LA HEMBRA", a=ap(t, e[20]))
    else:
        ctx.save(); cam(ctx, t - e[22], dur - e[22], 1.0, 1.1, cy=1200)
        jungle(ctx, T, "sunset")
        songbird(ctx, 540, 1290, 1.6, T, pal=SATIN, look=-0.2)
        ctx.restore()
        follow_pill(ctx, t, e[22], dur=2.8)
        pill(ctx, 540, 1370, "LO QUE VIENE ES MÁS RARO", a=ap(t, e[24]))
    chapter_bar(ctx, t, 0, 5)

# ------------------------------------------------------------------ #4 pez globo
def scene_pezglobo(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.1)
        underwater(ctx, T)
        sand_floor(ctx, 1220)
        pufferfish(ctx, lerp(-150, 540, eout(t / 1.6)), 900, 2.2, T)
        ctx.restore()
        big_number(ctx, t, e[0], "#4", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "PEZ GLOBO · JAPÓN", **COLD, a=ap(t, e[1]))
    elif t < e[5]:
        studio(ctx, (20, 100, 140))
        pufferfish(ctx, 540, 1080, 1.9, T)
        ruler(ctx, 340, 1240, 10, 40, ap(t, e[3]))
        counter(ctx, t, e[4], 0, 10, 640, GOLD, size=170, suffix=" cm", dur=0.8)
        pill(ctx, 540, 1370, "MÁS PEQUEÑO QUE TU MANO", **COLD, a=ap(t, e[4] + 0.4))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[5], e[8] - e[5], 1.0, 1.08)
        seabed_top(ctx, T)
        sand_circle(ctx, 540, 960, 430, prog=ap(t, e[6], 1.6), maze=ap(t, e[6] + 1.0, 1.0), tilt=0.5, T=T)
        pufferfish(ctx, 540 + 430 * math.cos(T * 1.5), 960 + 215 * math.sin(T * 1.5), 0.5, T, ang=0.0, flip=math.sin(T * 1.5) > 0)
        ctx.restore()
        counter(ctx, t, e[7], 0, 2, 600, GOLD, size=170, suffix=" METROS", dur=0.8)
        pill(ctx, 540, 1370, "UN CÍRCULO EN LA ARENA", a=ap(t, e[6]))
    elif t < e[12]:
        ctx.save(); cam(ctx, t - e[8], e[12] - e[8], 1.15, 1.25, cy=1000)
        seabed_top(ctx, T)
        k = ap(t, e[8], 4.0)
        sand_circle(ctx, 540, 1000, 400, prog=0.3 + 0.7 * k, maze=0.0, tilt=0.5, T=T)
        th = -math.pi / 2 + (0.3 + 0.7 * k) * 2 * math.pi
        pufferfish(ctx, 540 + 330 * math.cos(th), 1000 + 165 * math.sin(th), 0.7, T, flip=math.sin(th) > 0)
        for q in range(4): foam(ctx, 540 + 330 * math.cos(th - 0.1 - q * 0.05), 1000 + 165 * math.sin(th - 0.1 - q * 0.05), 20, T, a=0.5, seed=q)
        ctx.restore()
        counter(ctx, t, e[11], 1, 9, 600, GOLD, size=150, prefix="DÍA ", dur=1.6)
        pill(ctx, 540, 1370, "AGITANDO SUS ALETAS", a=win(t, e[9], e[11]))
        pill(ctx, 540, 1370, "7 A 9 DÍAS SIN PARAR", **WARN, a=ap(t, e[11]))
    elif t < e[16]:
        ctx.save(); cam(ctx, t - e[12], e[16] - e[12], 1.1, 1.45, cy=1000)
        seabed_top(ctx, T)
        sand_circle(ctx, 540, 1000, 400, prog=1.0, maze=ap(t, e[14], 1.2), tilt=0.5, T=T)
        pufferfish(ctx, 540, 1000, 0.5, T)
        ctx.restore()
        pill(ctx, 300, 640, "CRESTAS", a=ap(t, e[12]))
        pill(ctx, 780, 640, "SURCOS", a=ap(t, e[13]))
        pill(ctx, 540, 1370, "UN LABERINTO EN EL CENTRO", a=ap(t, e[14]))
    elif t < e[21]:
        ctx.save(); cam(ctx, t - e[16], e[21] - e[16], 1.0, 1.06)
        underwater(ctx, T, col=(20, 80, 130))
        sand_floor(ctx, 1150)
        sand_circle(ctx, 540, 1250, 420, prog=1.0, maze=1.0, tilt=0.22, T=T)
        diver(ctx, lerp(-200, 520, eout((t - e[16]) / 2.5)), 900, 1.0, T)
        ctx.restore()
        big_number(ctx, t, e[18], "1995", GOLD, y=560, size=170) if t < e[19] else qmarks(ctx, t, e[19], T, pts=((200, 620), (840, 600), (520, 560)))
        pill(ctx, 540, 1370, "LOS BUZOS LOS VEÍAN…", **COLD, a=win(t, e[16], e[19]))
        pill(ctx, 540, 1370, "¿QUIÉN LOS HACÍA?", **WARN, a=ap(t, e[19]))
    elif t < e[24]:
        ctx.save(); cam(ctx, t - e[21], e[24] - e[21], 1.2, 1.5, cy=1000)
        seabed_top(ctx, T)
        sand_circle(ctx, 540, 1000, 400, prog=1.0, maze=1.0, tilt=0.5, T=T)
        pufferfish(ctx, 470, 980, 0.75, T)
        pufferfish(ctx, lerp(1200, 620, eout((t - e[21]) / 1.2)), 990, 0.7, T, flip=True, pal=dict(PUFFER, body=(150, 130, 100)))
        k = ap(t, e[22], 0.8)
        r = random.Random(3)
        for i in range(int(30 * k)):
            ctx.set_source_rgba(1, 0.9, 0.5, 0.95); ctx.arc(545 + r.gauss(0, 30), 1035 + r.gauss(0, 12), 6, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        heart(ctx, 540, 720 + 8 * math.sin(T * 3), 0.9 * pp(t, e[21]), (240, 80, 100), a=ap(t, e[21]))
        pill(ctx, 540, 1370, "HUEVOS EN EL CENTRO", a=ap(t, e[22]))
    else:
        ctx.save(); cam(ctx, t - e[24], dur - e[24], 1.0, 1.12, cy=1100)
        savanna_sky(ctx, T, "dusk"); savanna(ctx, T, y=1250, trees=False)
        ctx.set_source_rgba(0, 0, 0, 0.55); ctx.paint()
        nest_tree(ctx, 540, 1290, 0.8, T, a=0.7)
        ctx.restore()
        qmarks(ctx, t, e[24], T, pts=((170, 760), (880, 760)))
        pill(ctx, 540, 1370, "Nº 3: UN EDIFICIO ENTERO", a=ap(t, e[25]))
    chapter_bar(ctx, t, 1, 5)

# ------------------------------------------------------------------ #3 tejedor sociable
def scene_tejedor(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.1, cy=1200)
        savanna_sky(ctx, T); savanna(ctx, T, y=1300)
        ctx.set_source_rgba(0.35, 0.25, 0.16, 1); ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-50, 1190); ctx.curve_to(300, 1170, 700, 1180, 1130, 1150); ctx.stroke()
        songbird(ctx, 560, 1175, 2.0, T, pal=WEAVER, hop=1.0 - ap(t, 1.0, 0.4))
        ctx.restore()
        big_number(ctx, t, e[0], "#3", GOLD, y=600, size=200)
        pill(ctx, 540, 1370, "TEJEDOR SOCIABLE", a=ap(t, e[1]))
        pill(ctx, 540, 780, "ÁFRICA", **EARTH, a=ap(t, e[3]), size=34)
    elif t < e[6]:
        studio(ctx, (150, 100, 50))
        songbird(ctx, 540, 1270, 1.3, T, pal=WEAVER, look=0.2)
        counter(ctx, t, e[5], 0, 30, 640, GOLD, size=170, suffix=" g", dur=0.8)
        pill(ctx, 540, 1370, "UN PAJARITO", a=ap(t, e[4]))
    elif t < e[10]:
        ctx.save(); cam(ctx, t - e[6], e[10] - e[6], 1.0, 1.06, cy=1100)
        savanna_sky(ctx, T); savanna(ctx, T, y=1300, trees=False)
        nest_tree(ctx, 540, 1330, 0.85, T, grow=lerp(0.35, 1.0, ap(t, e[6], 3.5)))
        r = random.Random(5)
        for i in range(10):
            ph = (T * 0.35 + r.random()) % 1.0
            sx = r.choice((-150, 1230)); tx, ty = 540 + r.uniform(-200, 200), 760
            bx = lerp(sx, tx, ph); by = lerp(r.uniform(500, 1200), ty, ph) - 120 * math.sin(math.pi * ph)
            songbird(ctx, bx, by, 0.35, T, pal=WEAVER, flip=sx > 0, flap=1.0, twig=True, a=ap(t, e[6] + 0.1 * i) * min(1, (1 - ph) * 4), phase=i)
        ctx.restore()
        pill(ctx, 540, 1370, "CIENTOS DE PÁJAROS JUNTOS", a=ap(t, e[6]))
    elif t < e[14]:
        ctx.save(); cam(ctx, t - e[10], e[14] - e[10], 1.0, 1.05, cy=1100)
        savanna_sky(ctx, T); savanna(ctx, T, y=1300, trees=False)
        nest_tree(ctx, 540, 1330, 0.85, T)
        person_icon(ctx, 950, 1310, 2.4, (40, 50, 70), a=ap(t, e[10]))
        dim_arrow(ctx, 540 - 0.85 * 380, 1330 - 0.85 * 760 + 300 * 0.85 + 40, 540 + 0.85 * 380, 1330 - 0.85 * 760 + 300 * 0.85 + 40, ap(t, e[11], 0.8))
        ctx.restore()
        if t < e[12]: counter(ctx, t, e[11], 0, 6, 1150, GOLD, size=150, suffix=" METROS", dur=0.8)
        else: bigtext(ctx, t, e[12], "1 TONELADA", 1150, GOLD, size=105)
        pill(ctx, 540, 1370, "DE ANCHO", a=win(t, e[11], e[12]))
        pill(ctx, 540, 1370, "O MÁS", **WARN, a=ap(t, e[13]))
    elif t < e[18]:
        sh = 6 * math.sin(T * 40) * win(t, e[15], e[15] + 1.2)
        ctx.save(); ctx.translate(sh, 0); cam(ctx, t - e[14], e[18] - e[14], 1.1, 1.25, cy=900)
        savanna_sky(ctx, T, "dusk"); savanna(ctx, T, y=1300, trees=False)
        nest_tree(ctx, 540, 1330, 0.85, T, tilt=-0.06 * ap(t, e[15], 0.8))
        k = ap(t, e[16], 0.4)
        if k > 0:
            ctx.set_source_rgba(1, 1, 1, k); ctx.set_line_width(7)
            ctx.move_to(800, 640); ctx.line_to(830, 600); ctx.line_to(815, 580); ctx.line_to(850, 540); ctx.stroke()
        ctx.restore()
        pill(ctx, 540, 1370, "¡ROMPE EL ÁRBOL!", **WARN, a=ap(t, e[15]))
    elif t < e[21]:
        ctx.save(); cam(ctx, t - e[18], e[21] - e[18], 1.3, 1.6, cy=760)
        savanna_sky(ctx, T); savanna(ctx, T, y=1300, trees=False)
        nest_tree(ctx, 540, 1330, 0.85, T, xray=ap(t, e[18], 0.8), birds=ap(t, e[19]))
        ctx.restore()
        counter(ctx, t, e[19], 0, 100, 1170, GOLD, size=130, suffix=" CÁMARAS", dur=1.0)
        pill(ctx, 540, 1370, "COMO DEPARTAMENTOS", a=ap(t, e[20]))
    elif t < e[25]:
        ctx.save(); cam(ctx, t - e[21], e[25] - e[21], 1.3, 1.5, cy=760)
        savanna_sky(ctx, T, "night"); savanna(ctx, T, y=1300, trees=False, col=(70, 70, 90))
        nest_tree(ctx, 540, 1330, 0.85, T, xray=1.0, warm=ap(t, e[22], 1.0), birds=1.0, night=True)
        ctx.restore()
        thermometer(ctx, 130, 1100, 300, lerp(0.15, 0.7, ap(t, e[23], 1.0)), a=ap(t, e[21]))
        pill(ctx, 540, 1370, "DE NOCHE: AL CENTRO", **COLD, a=ap(t, e[21]))
    elif t < e[28]:
        ctx.save(); cam(ctx, t - e[25], e[28] - e[25], 1.0, 1.08, cy=1100)
        savanna_sky(ctx, T, "dusk"); savanna(ctx, T, y=1300, trees=False)
        nest_tree(ctx, 540, 1330, 0.85, T)
        ctx.restore()
        counter(ctx, t, e[27], 0, 100, 1150, GOLD, size=150, prefix="+", suffix=" AÑOS", dur=1.0)
        pill(ctx, 540, 1370, "EL MISMO NIDO", a=ap(t, e[25]))
    else:
        ctx.save(); cam(ctx, t - e[28], dur - e[28], 1.0, 1.15, cy=1000)
        space_bg(ctx, T)
        globe(ctx, 540, 1100, 380, T, spin=T * 0.1)
        satellite(ctx, 540, 560, 0.7, T, beam=ap(t, e[30], 0.6))
        ctx.restore()
        pill(ctx, 540, 1370, "Nº 2: SE VE DESDE EL ESPACIO", a=ap(t, e[29]))
    chapter_bar(ctx, t, 2, 5)

# ------------------------------------------------------------------ #2 castor
def scene_castor(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.1, cy=1150)
        north_forest(ctx, T)
        beaver(ctx, lerp(1300, 560, eout(t / 1.6)), 1180, 1.6, T, swim=1.0, flip=True, stick=True)
        ctx.restore()
        big_number(ctx, t, e[0], "#2", GOLD, y=580, size=200)
        pill(ctx, 540, 1370, "EL CASTOR", a=ap(t, e[1]))
    elif t < e[5]:
        studio(ctx, (30, 60, 100))
        proj = world_map(ctx, 60, 560, 960, 480, a=1.0, land=(90, 130, 100), sea=(20, 50, 90), border=GOLD)
        px, py = proj(-112, 59.5)
        map_pin(ctx, px, py, RED, a=ap(t, e[3]), label="WOOD BUFFALO", below=True, T=T)
        pill(ctx, 540, 1370, "NORTE DE CANADÁ", a=ap(t, e[4]))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[5], e[8] - e[5], 1.0, 1.04, cy=1150)
        north_forest(ctx, T, water_y=1220)
        k = ap(t, e[5], 3.0)
        beaver_dam(ctx, -40, 1120, 1140, prog=k, h=90, water=False)
        beaver(ctx, lerp(-20, 1120, k), 1090, 0.6, T, walk=1.0)
        ctx.restore()
        counter(ctx, t, e[7], 0, 850, 620, GOLD, size=170, suffix=" m", dur=1.0)
        pill(ctx, 540, 1370, "UNA PRESA DE CASTORES", a=ap(t, e[5]))
    elif t < e[10]:
        studio(ctx, (120, 80, 30))
        trophy_icon(ctx, 540, 1150, 2.0 * pp(t, e[8]), a=ap(t, e[8]))
        beaver(ctx, 280, 1290, 0.7, T, look=0.2)
        pill(ctx, 540, 1370, "LA MÁS LARGA DEL MUNDO", a=ap(t, e[8]))
    elif t < e[13]:
        studio(ctx, (30, 90, 70))
        bar_row(ctx, 760, "PRESA DE CASTORES", 850, 850, GOLD, ap(t, e[10], 1.0), txt="~850 m")
        bar_row(ctx, 1000, "PRESA HOOVER (EE. UU.)", 380, 850, (150, 160, 180), ap(t, e[11], 1.0))
        pill(ctx, 540, 1370, "¡MÁS DEL DOBLE!", **WARN, a=ap(t, e[12]))
    elif t < e[18]:
        z = lerp(1.0, 1.5, ease((t - e[14]) / 2.0)) if t > e[14] else 1.0
        ctx.save(); ctx.translate(540, 860); ctx.scale(z, z); ctx.translate(-540, -860)
        sat_view(ctx, T, col=(70, 100, 60))
        ctx.set_source_rgba(0.2, 0.36, 0.5, 1); _ellipse(ctx, 560, 700, 300, 170, 0.2); ctx.fill()
        ctx.set_source_rgba(0.38, 0.28, 0.2, 1); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(260, 760); ctx.curve_to(420, 900, 700, 900, 860, 780); ctx.stroke()
        ctx.restore()
        viewfinder(ctx, a=ap(t, e[13]), T=T, txt="GOOGLE EARTH")
        if t > e[16]:
            k = ap(t, e[16])
            ctx.set_source_rgba(1, 0.3, 0.3, k); ctx.set_line_width(6); rrect(ctx, 200, 700, 680, 320, 10); ctx.stroke()
        if t < e[15]: big_number(ctx, t, e[14], "2007", GOLD, y=1120, size=170)
        pill(ctx, 540, 1370, "NADIE LA HABÍA VISTO…", **COLD, a=win(t, e[13], e[15]))
        pill(ctx, 540, 1370, "¡ENCONTRADA EN GOOGLE EARTH!", a=ap(t, e[16]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[18], e[22] - e[18], 1.0, 1.08, cy=1200)
        north_forest(ctx, T, mood="dusk", water_y=1220)
        beaver_dam(ctx, -40, 1120, 1140, prog=1.0, h=90, water=False)
        for i, (bx, bs) in enumerate(((260, 0.75), (560, 0.55), (800, 0.4))):
            beaver(ctx, bx + 20 * math.sin(T + i), 1090, bs * pp(t, e[19] + 0.2 * i), T, walk=0.6, a=ap(t, e[19] + 0.2 * i), stick=i == 0)
        ctx.restore()
        bigtext(ctx, t, e[21], "DESDE LOS AÑOS 70", 620, GOLD, size=100)
        pill(ctx, 540, 1370, "VARIAS GENERACIONES", a=ap(t, e[19]))
    else:
        ctx.save(); cam(ctx, t - e[22], dur - e[22], 1.0, 1.25, cy=1000)
        space_bg(ctx, T)
        globe(ctx, 540, 1100, 380, T, spin=T * 0.1)
        ctx.restore()
        pill(ctx, 540, 1370, "Nº 1: MUCHO MÁS GRANDE", **WARN, a=ap(t, e[23]))
    chapter_bar(ctx, t, 3, 5)

# ------------------------------------------------------------------ #1 termitas
def gb_shape(ctx, x, y, s, a=1.0, col=(120, 170, 230)):
    pts = [(0, -1.0), (0.18, -0.85), (0.12, -0.6), (0.3, -0.35), (0.42, -0.05), (0.38, 0.2), (0.48, 0.42), (0.3, 0.55), (0.0, 0.6),
           (-0.35, 0.72), (-0.22, 0.48), (-0.1, 0.32), (-0.25, 0.2), (-0.1, 0.0), (-0.2, -0.3), (-0.12, -0.6), (-0.2, -0.85)]
    ctx.move_to(x + pts[0][0] * s, y + pts[0][1] * s)
    for px, py in pts[1:]: ctx.line_to(x + px * s, y + py * s)
    ctx.close_path(); ctx.set_source_rgba(*rgb(col, a)); ctx.fill()

def tunnels(ctx, T, k=1.0, a=1.0):
    """Underground cross-section: a mound on top, tunnel network below, termites carrying soil."""
    sky(ctx, (120, 180, 230), (240, 220, 170))
    ctx.set_source_rgba(0.55, 0.38, 0.24, a); ctx.rectangle(0, 760, W, H); ctx.fill()
    halftone(ctx, a=0.15, cell=10, col=(60, 30, 10), y0=760, y1=H)
    termite_mound(ctx, 540, 770, 0.9, a=a, col=(196, 150, 100))
    for lx in (160, 330, 760, 920):
        leaf(ctx, lx, 760, 70, -0.3 + 0.2 * math.sin(lx), (180, 140, 60), a=a)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    paths = [[(540, 770), (520, 900), (300, 980), (150, 920), (120, 775)], [(540, 770), (580, 920), (800, 1000), (950, 900), (940, 775)],
             [(520, 900), (480, 1100), (250, 1180)], [(580, 920), (650, 1120), (880, 1200)]]
    for pts in paths:
        route(ctx, pts, k, (40, 22, 12), a=a, width=34)
    r = random.Random(2)
    for i in range(8):
        pts = paths[i % 4]; ph = (T * 0.12 + r.random()) % 1.0
        (hx, hy), ang = route(ctx, pts, max(0.02, ph * k), (40, 22, 12), a=0.0, width=1)
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang); termite(ctx, 0, 14, 0.55, T, soil=i % 2 == 0, a=a); ctx.restore()

def scene_termitas(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.1, cy=1200)
        studio(ctx, (150, 90, 40))
        termite(ctx, lerp(-200, 560, eout(t / 1.5)), 1240, 4.0, T, soil=True, walk=1.0 - ap(t, 1.4, 0.4))
        ctx.restore()
        big_number(ctx, t, e[0], "#1", GOLD, y=580, size=200)
        pill(ctx, 540, 1370, "LAS TERMITAS DE BRASIL", a=ap(t, e[1]))
    elif t < e[7]:
        ctx.save(); cam(ctx, t - e[3], e[7] - e[3], 1.0, 1.15, cy=1150)
        caatinga(ctx, T, mounds=34, seed=8)
        ctx.restore()
        counter(ctx, t, e[5], 0, 200, 580, GOLD, size=190, dur=1.4)
        bigtext(ctx, t, e[5] + 0.2, "MILLONES", 740, (255, 255, 255), size=90)
        pill(ctx, 540, 1370, "NORESTE DE BRASIL", a=win(t, e[3], e[6]))
        pill(ctx, 540, 1370, "DE MONTÍCULOS DE TIERRA", **EARTH, a=ap(t, e[6]))
    elif t < e[10]:
        studio(ctx, (60, 110, 160))
        termite_mound(ctx, 540, 1280, 1.3 * pp(t, e[7]), a=ap(t, e[7]), col=(196, 150, 100))
        person_icon(ctx, 900, 1280, 2.6, (40, 50, 70), a=ap(t, e[7]))
        dim_arrow(ctx, 270, 1280, 270, 1280 - 1.3 * 430, ap(t, e[8], 0.8))
        dim_arrow(ctx, 540 - 1.3 * 170, 1320, 540 + 1.3 * 170, 1320, ap(t, e[9], 0.8))
        if t < e[9]:
            counter(ctx, t, e[8], 0, 2.5, 540, GOLD, size=170, suffix=" m", dec=1, dur=0.8)
            pill(ctx, 540, 1370, "DE ALTO", a=ap(t, e[8]))
        else:
            counter(ctx, t, e[9], 0, 9, 540, GOLD, size=170, suffix=" m", dur=0.8)
            pill(ctx, 540, 1370, "DE ANCHO", a=ap(t, e[9]))
    elif t < e[14]:
        studio(ctx, (20, 50, 90))
        k = ap(t, e[10], 0.8)
        ctx.save(); ctx.translate(320, 950); ctx.scale(pp(t, e[10]), pp(t, e[10]))
        ctx.set_source_rgba(*rgb((196, 150, 100), k)); _ellipse(ctx, 0, 0, 220, 190, 0.3); ctx.fill()
        r = random.Random(1)
        for i in range(160):
            px, py = r.uniform(-200, 200), r.uniform(-170, 170)
            if (px / 220) ** 2 + (py / 190) ** 2 < 0.85: ctx.set_source_rgba(0.45, 0.3, 0.18, k); ctx.arc(px, py, 4, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        font(ctx, 90, True); ctx.set_source_rgba(1, 1, 1, ap(t, e[12])); ctx.move_to(510, 980); ctx.show_text("=")
        gb_shape(ctx, 800, 950, 300 * pp(t, e[12]), a=ap(t, e[12]))
        pill(ctx, 320, 1200, "MONTÍCULOS", **EARTH, a=k, size=30)
        pill(ctx, 800, 1200, "GRAN BRETAÑA", **COLD, a=ap(t, e[13]), size=30)
        pill(ctx, 540, 1370, "EL MISMO TAMAÑO", a=ap(t, e[13]))
    elif t < e[18]:
        if t < e[16]:
            space_bg(ctx, T)
            globe(ctx, 540, 1100, 380, T, spin=T * 0.1)
            satellite(ctx, 540, 560, 0.7, T, beam=ap(t, e[14], 0.6))
        else:
            sat_view(ctx, T, col=(150, 130, 90), seed=7)
            r = random.Random(4)
            for i in range(420):
                px, py = r.uniform(80, 1000), r.uniform(450, 1300)
                ctx.set_source_rgba(0.88, 0.8, 0.62, 0.95 * ap(t, e[16] + (i % 20) * 0.03)); ctx.arc(px, py, 7, 0, 2 * math.pi); ctx.fill()
            viewfinder(ctx, a=1.0, T=T, txt="SATÉLITE")
        pill(ctx, 540, 1370, "SE VEN DESDE EL ESPACIO", a=ap(t, e[15]))
    elif t < e[23]:
        studio(ctx, (90, 60, 120))
        person(ctx, 300, 1300, 1.0, T, badge="CIENTÍFICA", wave=0.0)
        termite_mound(ctx, 760, 1280, 1.0, a=1.0, col=(196, 150, 100), broken=ap(t, e[19], 0.6))
        counter(ctx, t, e[22], 0, 4000, 600, GOLD, size=190, dur=1.2)
        bigtext(ctx, t, e[22] + 0.2, "AÑOS", 760, (255, 255, 255), size=90)
        pill(ctx, 540, 1370, "FECHARON LA TIERRA", a=ap(t, e[19]))
    elif t < e[27]:
        ctx.save(); cam(ctx, t - e[23], e[27] - e[23], 1.0, 1.1, cy=1100)
        savanna_sky(ctx, T, "dusk")
        ctx.set_source_rgba(0.85, 0.7, 0.45, 1); ctx.rectangle(0, 1000, W, H); ctx.fill()
        n = int(48 * ap(t, e[24], 2.0))
        for i in range(n):
            row, col = divmod(i, 8); pyramid_icon(ctx, 90 + col * 130 + (row % 2) * 40, 1060 + row * 50, 0.38)
        ctx.restore()
        counter(ctx, t, e[25], 0, 4000, 580, GOLD, size=190, dur=1.2)
        bigtext(ctx, t, e[25] + 0.2, "PIRÁMIDES", 740, (255, 255, 255), size=90)
        pill(ctx, 540, 1370, "TODA ESA TIERRA", **EARTH, a=ap(t, e[23]))
    elif t < e[29]:
        ctx.save(); cam(ctx, t - e[27], e[29] - e[27], 1.0, 1.1, cy=1100)
        caatinga(ctx, T, mounds=10, seed=3)
        termite_mound(ctx, 540, 1300, 1.2, col=(196, 150, 100))
        ctx.restore()
        k = ap(t, e[28], 0.25)
        if k > 0:
            ctx.set_source_rgba(*rgb(RED, k)); ctx.set_line_width(36); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(330, 760); ctx.line_to(330 + 420 * k, 760 + 420 * k); ctx.stroke()
            ctx.move_to(750, 760); ctx.line_to(750 - 420 * k, 760 + 420 * k); ctx.stroke()
        pill(ctx, 540, 1370, "¡NO SON NIDOS!", **WARN, a=ap(t, e[28]))
    else:
        tunnels(ctx, T, k=ap(t, e[29], 1.5))
        pill(ctx, 540, 1370, "TÚNELES PARA BUSCAR HOJAS", **EARTH, a=ap(t, e[31]))
    chapter_bar(ctx, t, 4, 5)

def build(EV):
    import json, os
    TL = json.load(open(os.path.join(os.path.dirname(__file__), "timeline.json")))
    D = {s["name"]: s["dur"] for s in TL["scenes"]}
    mk = lambda f, n: (lambda ctx, t, T, st: f(ctx, t, T, st, EV[n], D[n]))
    nob = BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1)
    return [
        ("hook", nob, mk(scene_hook, "hook")),
        ("pergolero", nob, mk(scene_pergolero, "pergolero")),
        ("pezglobo", nob, mk(scene_pezglobo, "pezglobo")),
        ("tejedor", nob, mk(scene_tejedor, "tejedor")),
        ("castor", nob, mk(scene_castor, "castor")),
        ("termitas", nob, mk(scene_termitas, "termitas")),
        ("outro", BG((60, 44, 30), (20, 12, 8), (250, 200, 120), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
