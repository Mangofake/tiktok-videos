"""Episode 24 (ilustrado): Top 5 los mejores padres del reino animal
(cálao bicorne, elefante africano, rana de Darwin, caballito de mar, pulpo Graneledone boreopacifica)."""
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

def dim_arrow(ctx, x0, y0, x1, y1, k, a=1.0, col=(255, 255, 255)):
    if k <= 0: return
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6); ctx.move_to(x0, y0); ctx.line_to(xe, ye); ctx.stroke()
    ang = math.atan2(ye - y0, xe - x0)
    for (px, py, an) in ((x0, y0, ang + math.pi), (xe, ye, ang)):
        ctx.move_to(px, py); ctx.line_to(px - 26 * math.cos(an - 0.5), py - 26 * math.sin(an - 0.5)); ctx.line_to(px - 26 * math.cos(an + 0.5), py - 26 * math.sin(an + 0.5)); ctx.close_path(); ctx.fill()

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

PINK = (240, 80, 110)
DEEP = dict(bg=(10, 20, 50), border=(120, 180, 255), fg=(200, 225, 255))

def bar_row(ctx, y, label, val, vmax, col, k, a=1.0, txt=None):
    if a <= 0: return
    w = 760 * val / vmax * clamp(k)
    font(ctx, 40, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(160, y - 20); ctx.show_text(label)
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); rrect(ctx, 160, y, 760, 80, 14); ctx.fill()
    if w > 4: ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, 160, y, w, 80, 14); ctx.fill()
    if txt and k > 0.6:
        font(ctx, 44, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(180, y + 56); ctx.show_text(txt)

def deep_sea(ctx, T, dark=0.55, ledge=True):
    underwater(ctx, T, col=(10, 40, 80))
    ctx.set_source_rgba(0, 0.02, 0.06, dark); ctx.paint()
    r = random.Random(9)
    for i in range(70):  # marine snow
        ph = (T * r.uniform(0.03, 0.08) + r.random()) % 1.0
        ctx.set_source_rgba(1, 1, 1, 0.5 * r.random()); ctx.arc(r.uniform(0, W) + 10 * math.sin(T + i), ph * 1500, r.uniform(1.5, 3.5), 0, 2 * math.pi); ctx.fill()
    if ledge:
        ctx.set_source_rgba(0.16, 0.16, 0.2, 1)
        ctx.move_to(-20, 560); ctx.curve_to(200, 520, 420, 600, 640, 640); ctx.curve_to(700, 660, 700, 700, 620, 710)
        ctx.curve_to(400, 720, 200, 700, -20, 740); ctx.close_path(); ctx.fill()
        ctx.move_to(-20, 0); ctx.line_to(-20, 580); ctx.curve_to(100, 560, 60, 200, 140, 0); ctx.close_path(); ctx.fill()
        halftone(ctx, a=0.12, cell=12)

def mom_octopus(ctx, T, x=720, y=1040, s=0.95, a=1.0, eggs=1.0, hatch=0.0, embryo=0.0):
    """Mother octopus guarding the egg cluster under the rock ledge."""
    egg_cluster(ctx, 420, 700, 2.2, T, a=eggs, n=60, embryo=embryo)
    if a > 0:
        octopus(ctx, x, y, s, T, palette=dict(top=(150, 90, 130), body=(214, 150, 170), belly=(240, 200, 210), sucker=(255, 230, 236)), alpha=a)
    r = random.Random(4)
    for i in range(10):
        if hatch <= 0: break
        ph = clamp(hatch * 1.4 - r.random() * 0.4)
        if ph <= 0: continue
        bx = 420 + r.uniform(-100, 100) + ph * r.uniform(-450, 450); by = 760 - ph * r.uniform(-500, 250)
        octopus(ctx, bx, by, 0.12 + 0.02 * r.random(), T + i, palette=dict(top=(170, 110, 150), body=(230, 170, 190), belly=(250, 220, 230), sucker=(255, 236, 240)), alpha=min(1, ph * 3))

def tree_hole(ctx, T, seal=0.0, female=1.0, xray=0.0, molt=0.0, cx=540, cy=860):
    """Close-up of a big trunk with a nest cavity; seal 0..1 mud wall closing to a slit; xray shows the inside."""
    sky(ctx, (90, 150, 110), (200, 220, 160), mid=(140, 180, 120))
    for k in range(5): bush(ctx, -60 + k * 300, 1500, 220, (50, 100, 60), seed=30 + k)
    g = cairo.LinearGradient(300, 0, 780, 0); g.add_color_stop_rgba(0, 0.30, 0.22, 0.16); g.add_color_stop_rgba(0.5, 0.48, 0.36, 0.26); g.add_color_stop_rgba(1, 0.26, 0.19, 0.14)
    ctx.set_source(g); ctx.move_to(300, 0); ctx.line_to(780, 0); ctx.curve_to(760, 600, 790, 1200, 860, 1500); ctx.line_to(220, 1500); ctx.curve_to(290, 1200, 320, 600, 300, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.18, 0.12, 0.08, 0.6); ctx.set_line_width(5)
    r = random.Random(2)
    for i in range(16):
        x = r.uniform(330, 750); y0 = r.uniform(0, 1300)
        ctx.move_to(x, y0); ctx.curve_to(x + 10, y0 + 60, x - 10, y0 + 120, x + 4, y0 + 180); ctx.stroke()
    halftone(ctx, a=0.12, cell=10)
    rx, ry = 120, 170
    ctx.save(); _ellipse(ctx, cx, cy, rx, ry); ctx.clip()
    ctx.set_source_rgba(0.08, 0.05, 0.04, 1); ctx.paint()
    if female > 0:
        hornbill(ctx, cx - 30, cy + 150, 0.62, T, a=female, look=0.3)
        if molt > 0:
            rr = random.Random(7)
            for i in range(14):
                ph = (T * 0.5 + rr.random()) % 1.0
                ctx.set_source_rgba(0.15, 0.15, 0.18, molt * (1 - ph * 0.5)); _ellipse(ctx, cx + rr.uniform(-90, 90), cy - 60 + ph * 220, 18, 6, rr.uniform(0, 3)); ctx.fill()
    hw = lerp(rx + 10, 10, clamp(seal))
    mud = (0.52, 0.38, 0.24, 1 - 0.75 * xray)
    ctx.set_source_rgba(*mud); ctx.rectangle(cx - rx - 10, cy - ry - 10, rx + 10 - hw, 2 * ry + 20); ctx.fill()
    ctx.rectangle(cx + hw, cy - ry - 10, rx + 10 - hw, 2 * ry + 20); ctx.fill()
    if seal > 0.05:
        ctx.set_source_rgba(0.35, 0.25, 0.15, (1 - 0.75 * xray) * 0.8)
        for i in range(40):
            px = cx + rr_(i, 1) * (rx); py = cy + rr_(i, 2) * ry
            if abs(px - cx) > hw + 6: ctx.arc(px, py, 6 + 4 * rr_(i, 3) ** 2, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(0.2, 0.13, 0.08, 1); ctx.set_line_width(14); _ellipse(ctx, cx, cy, rx, ry); ctx.stroke()

def rr_(i, k): return math.sin(i * 12.9898 + k * 78.233) * 0.5 + 0.5 - 0.5 if False else (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 2 - 1

def sail_ship(ctx, x, y, s, T, a=1.0):
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 1.4)); ctx.rotate(0.03 * math.sin(T)); ctx.scale(s, s)
    ctx.set_source_rgba(0.36, 0.22, 0.12, a); ctx.move_to(-220, 0); ctx.line_to(220, 0); ctx.line_to(170, 80); ctx.line_to(-180, 80); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.9, 0.8, 0.5, a); ctx.rectangle(-200, 20, 380, 10); ctx.fill()
    for mx, h in ((-110, 330), (0, 400), (110, 300)):
        ctx.set_source_rgba(0.3, 0.2, 0.12, a); ctx.rectangle(mx - 5, -h, 10, h); ctx.fill()
        for k in range(2):
            yy = -h + 30 + k * h * 0.45; ww = 80 - k * 0
            ctx.set_source_rgba(0.96, 0.93, 0.85, a); ctx.move_to(mx - ww, yy); ctx.line_to(mx + ww, yy)
            ctx.curve_to(mx + ww + 14, yy + h * 0.2, mx + ww + 14, yy + h * 0.3, mx + ww, yy + h * 0.38); ctx.line_to(mx - ww, yy + h * 0.38)
            ctx.curve_to(mx - ww + 14, yy + h * 0.3, mx - ww + 14, yy + h * 0.2, mx - ww, yy); ctx.fill()
    ctx.set_source_rgba(0.85, 0.2, 0.2, a); ctx.move_to(5, -400); ctx.line_to(60, -385); ctx.line_to(5, -370); ctx.fill()
    ctx.restore()

def sea_surface(ctx, T):
    sky(ctx, (110, 170, 220), (240, 220, 180), mid=(170, 200, 220))
    sun(ctx, 820, 520, 90)
    g = cairo.LinearGradient(0, 1080, 0, H); g.add_color_stop_rgba(0, 0.2, 0.45, 0.65); g.add_color_stop_rgba(1, 0.05, 0.18, 0.32)
    ctx.set_source(g); ctx.rectangle(0, 1080, W, H); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_line_width(4)
    for k in range(10):
        xx = (k * 140 + T * 40) % (W + 200) - 100; yy = 1110 + (k % 4) * 60
        ctx.move_to(xx, yy); ctx.line_to(xx + 70, yy); ctx.stroke()
    halftone(ctx, a=0.10, cell=14)

def crab(ctx, x, y, s, T, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.85, 0.3, 0.2, a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sd in (-1, 1):
        for k in range(3): ctx.move_to(sd * 30, 10); ctx.line_to(sd * (60 + k * 8), 30 + k * 10); ctx.line_to(sd * (70 + k * 8), 50 + k * 8); ctx.stroke()
        ctx.move_to(sd * 34, -10); ctx.line_to(sd * 64, -40); ctx.stroke(); ctx.arc(sd * 70, -50, 16, 0, 2 * math.pi); ctx.fill()
    _ellipse(ctx, 0, 0, 50, 34); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, a); ctx.arc(-12, -30, 5, 0, 2 * math.pi); ctx.fill(); ctx.arc(12, -30, 5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def mud_pool(ctx, x, y, rx, a=1.0):
    ctx.set_source_rgba(0.42, 0.3, 0.18, a); _ellipse(ctx, x, y, rx, rx * 0.22); ctx.fill()
    ctx.set_source_rgba(0.55, 0.42, 0.28, a); _ellipse(ctx, x - 30, y - 8, rx * 0.7, rx * 0.1); ctx.fill()

def frog_eggs(ctx, pts, T, a=1.0, wiggle=0.0):
    for i, (x, y) in enumerate(pts):
        ctx.set_source_rgba(0.95, 0.95, 0.9, 0.85 * a); ctx.arc(x, y, 20, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.2, 0.18, 0.15, a); ctx.arc(x + 4 * wiggle * math.sin(T * 9 + i), y + 2, 8, 0, 2 * math.pi); ctx.fill()

def forest_floor(ctx, T, mood="day"):
    jungle(ctx, T, mood)
    ctx.set_source_rgba(0.24, 0.18, 0.1, 1); ctx.move_to(0, 1240); ctx.curve_to(300, 1210, 700, 1250, W, 1220); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    r = random.Random(3)
    for i in range(30):
        ctx.set_source_rgba(*rgb(((150, 100, 50), (120, 140, 60), (90, 70, 40))[i % 3])); _ellipse(ctx, r.uniform(0, W), r.uniform(1240, 1500), r.uniform(30, 60), r.uniform(10, 18), r.uniform(-0.5, 0.5)); ctx.fill()
    halftone(ctx, a=0.10, cell=12, y0=1220, y1=H)

LINEUP = [("hornbill", 150, 1270, 0.55), ("elephant", 380, 1270, 0.42), ("frog", 600, 1270, 0.85), ("seahorse", 780, 1080, 0.65), ("octopus", 960, 1210, 0.42)]
def draw_any(ctx, kind, x, y, s, T, a=1.0):
    if kind == "hornbill": hornbill(ctx, x, y, s, T, a=a)
    elif kind == "elephant": elephant(ctx, x, y, s, T, a=a)
    elif kind == "frog": frog(ctx, x, y, s, T, a=a, pal=DARWIN_FROG)
    elif kind == "seahorse": seahorse(ctx, x, y, s, T, a=a)
    else: octopus(ctx, x, y, s, T, alpha=a)

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.12, cy=900)
        deep_sea(ctx, T); mom_octopus(ctx, T)
        ctx.restore()
        if t < e[2]: qmarks(ctx, t, e[0], T, pts=((160, 1000), (900, 560)))
        bigtext(ctx, t, e[2], "4,5 AÑOS", 470, GOLD, size=150)
        pill(ctx, 540, 1370, "SIN COMER", **WARN, a=ap(t, e[3]))
    elif t < e[7]:
        ctx.save(); cam(ctx, t - e[4], e[7] - e[4], 1.3, 1.5, cy=760, px=80)
        deep_sea(ctx, T); mom_octopus(ctx, T, embryo=0.8)
        ctx.restore()
        heart(ctx, 540, 520 + 8 * math.sin(T * 3), 1.0 * pp(t, e[5]), PINK, a=ap(t, e[5]))
        pill(ctx, 540, 1370, "PARA CUIDAR A SUS HIJOS", a=ap(t, e[4]))
    elif t < e[11]:
        ctx.save(); cam(ctx, t - e[7], e[11] - e[7], 1.0, 1.06, cy=1200)
        studio(ctx, (150, 70, 100))
        for i, (kind, x, y, s) in enumerate(LINEUP):
            q = ap(t, e[7] + 0.2 * i)
            draw_any(ctx, kind, x, y, s * pp(t, e[7] + 0.2 * i), T, a=q)
        ctx.restore()
        big_number(ctx, t, e[8], "TOP 5", GOLD, y=600, size=190)
        pill(ctx, 540, 1370, "LOS MEJORES PADRES", a=ap(t, e[9]))
    else:
        ctx.save(); cam(ctx, t - e[11], dur - e[11], 1.0, 1.15, cy=900)
        deep_sea(ctx, T, dark=0.75); mom_octopus(ctx, T, a=0.35)
        ctx.restore()
        trophy_icon(ctx, 540, 860, 1.6 * pp(t, e[12]), a=ap(t, e[12]))
        pill(ctx, 540, 1370, "RÉCORD DEL PLANETA", a=ap(t, e[12]))

# ------------------------------------------------------------------ #5 cálao bicorne
def scene_calao(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=1150)
        jungle(ctx, T, "day")
        branch(ctx, -50, 1230, 1130, 1200)
        hornbill(ctx, lerp(1300, 520, eout(t / 1.3)), 1215, 1.15, T, flap=1 - ap(t, 1.1, 0.4))
        ctx.restore()
        big_number(ctx, t, e[0], "#5", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "CÁLAO BICORNE", a=ap(t, e[1]))
    elif t < e[6]:
        ctx.save(); cam(ctx, t - e[2], e[6] - e[2], 1.0, 1.12, cy=900, px=-40)
        studio(ctx, (40, 110, 70))
        k = ap(t, e[4])
        glow(ctx, 640, 880, 160, GOLD, 0.6 * k * (0.7 + 0.3 * math.sin(T * 6)))
        hornbill(ctx, 420, 1280, 1.55, T, beak=0.3 * math.sin(T * 3) ** 2)
        ctx.restore()
        pill(ctx, 540, 600, "ASIA", **EARTH, a=ap(t, e[3]))
        pill(ctx, 540, 1370, "UN CASCO SOBRE EL PICO", a=ap(t, e[4]))
        if t < e[4]: pill(ctx, 540, 1370, "UN AVE ENORME", a=ap(t, e[2]))
    elif t < e[11]:
        ctx.save(); cam(ctx, t - e[6], e[11] - e[6], 1.0, 1.1, cy=860)
        k = ap(t, e[8], 1.6)
        tree_hole(ctx, T, female=k)
        if k < 1: hornbill(ctx, lerp(900, 600, k), lerp(1250, 1010, k), lerp(0.8, 0.5, k), T, a=1 - k, flap=1.0)
        ctx.restore()
        if t < e[8]: penguin_egg(ctx, 540, 560, 0.7 * pp(t, e[7]), a=ap(t, e[7]))
        pill(ctx, 540, 1370, "SE METE EN UN HUECO", a=ap(t, e[9]))
    elif t < e[17]:
        ctx.save(); cam(ctx, t - e[11], e[17] - e[11], 1.1, 1.3, cy=860)
        tree_hole(ctx, T, seal=ap(t, e[11], e[16] - e[11]))
        ctx.restore()
        pill(ctx, 540, 1370, "SE ENCIERRA ELLA MISMA", a=win(t, e[11], e[13]))
        pill(ctx, 540, 1370, "TAPA CON SU PROPIA CACA", **EARTH, a=win(t, e[13], e[16]))
        pill(ctx, 540, 1370, "SOLO UNA RENDIJA", **WARN, a=ap(t, e[16]))
    elif t < e[21]:
        ctx.save(); cam(ctx, t - e[17], e[21] - e[17], 1.0, 1.06, cy=900)
        tree_hole(ctx, T, seal=1.0)
        reach = 0.5 + 0.5 * math.sin(T * 3)
        hornbill(ctx, 830 - 40 * reach, 1160, 0.85, T, flip=True, fruit=True, beak=0.2 * reach)
        ctx.restore()
        counter(ctx, t, e[20], 1, 30, 560, GOLD, size=130, prefix="DÍA ", dur=1.8)
        pill(ctx, 540, 1370, "EL PAPÁ LE PASA FRUTA", a=ap(t, e[18]))
    elif t < e[25]:
        ctx.save(); cam(ctx, t - e[21], e[25] - e[21], 1.3, 1.6, cy=860)
        tree_hole(ctx, T, seal=1.0, xray=ap(t, e[21], 0.6), molt=ap(t, e[23]))
        ctx.restore()
        pill(ctx, 540, 1370, "CAMBIA TODAS SUS PLUMAS", a=win(t, e[22], e[24]))
        pill(ctx, 540, 1370, "NO PUEDE VOLAR", **WARN, a=ap(t, e[24]))
    elif t < e[27]:
        ctx.save(); cam(ctx, t - e[25], e[27] - e[25], 1.0, 0.92, cy=860)
        tree_hole(ctx, T, seal=1.0)
        ctx.restore()
        counter(ctx, t, e[26], 0, 3, 560, GOLD, size=150, suffix=" MESES", dur=0.8)
        pill(ctx, 540, 1370, "ENCERRADA", a=ap(t, e[25]))
    else:
        ctx.save(); cam(ctx, t - e[27], dur - e[27], 1.0, 1.1, cy=1200)
        jungle(ctx, T, "sunset")
        branch(ctx, -50, 1230, 1130, 1200)
        hornbill(ctx, 520, 1215, 1.2, T, look=-0.3)
        ctx.restore()
        follow_pill(ctx, t, e[27], dur=2.8)
        pill(ctx, 540, 1370, "LO QUE VIENE ES MÁS RARO", a=ap(t, e[29]))
    chapter_bar(ctx, t, 0, 5)

# ------------------------------------------------------------------ #4 elefante africano
def scene_elefante(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=1150)
        savanna_sky(ctx, T); savanna(ctx, T, y=1290)
        elephant(ctx, lerp(1400, 560, eout(t / 1.8)), 1280, 1.05, T, walk=1 - ap(t, 1.6, 0.5))
        ctx.restore()
        big_number(ctx, t, e[0], "#4", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "ELEFANTE AFRICANO", a=ap(t, e[1]))
    elif t < e[4]:
        studio(ctx, (160, 110, 60))
        elephant(ctx, 520, 1280, 0.95, T, trunk=0.2)
        counter(ctx, t, e[3], 0, 22, 560, GOLD, size=170, suffix=" MESES", dur=1.0)
        pill(ctx, 540, 1370, "DE EMBARAZO", a=ap(t, e[2]))
    elif t < e[8]:
        studio(ctx, (90, 70, 130))
        bar_row(ctx, 700, "HUMANO", 9, 22, (120, 200, 255), ap(t, e[4], 0.8), txt="9 MESES")
        bar_row(ctx, 900, "ELEFANTE", 22, 22, GOLD, ap(t, e[4] + 0.5, 1.2), txt="22 MESES")
        elephant(ctx, 800, 1270, 0.35, T); person_icon(ctx, 300, 1270, 1.4, (240, 230, 210))
        pill(ctx, 540, 1370, "RÉCORD EN TIERRA", a=ap(t, e[5]))
    elif t < e[11]:
        ctx.save(); cam(ctx, t - e[8], e[11] - e[8], 1.0, 1.12, cy=1150)
        savanna_sky(ctx, T); savanna(ctx, T, y=1290)
        elephant(ctx, 420, 1280, 0.95, T, trunk=0.3 + 0.2 * math.sin(T))
        elephant(ctx, 760, 1290, 0.38 * pp(t, e[8]), T, a=ap(t, e[8]))
        ctx.restore()
        counter(ctx, t, e[10], 0, 100, 560, GOLD, size=170, suffix=" kg", dur=1.0)
        pill(ctx, 540, 1370, "LA CRÍA AL NACER", a=ap(t, e[8]))
    elif t < e[17]:
        ctx.save(); cam(ctx, t - e[11], e[17] - e[11], 1.1, 1.0, cy=1150)
        savanna_sky(ctx, T, "dusk"); savanna(ctx, T, y=1290)
        elephant(ctx, 160, 1270, 0.6, T, a=ap(t, e[13])); elephant(ctx, 960, 1270, 0.6, T, flip=True, a=ap(t, e[14]))
        elephant(ctx, 330, 1300, 0.75, T); elephant(ctx, 780, 1300, 0.7, T, flip=True, a=ap(t, e[15]))
        elephant(ctx, 560, 1310, 0.33, T)
        ctx.restore()
        pill(ctx, 540, 1370, "NO LA CRÍA SOLA", a=win(t, e[11], e[13]))
        for k, (txt, x) in enumerate((("HERMANAS", 200), ("TÍAS", 540), ("PRIMAS", 860))):
            pill(ctx, x, 620 + 60 * (k % 2), txt, a=ap(t, e[13 + k]), size=38)
        pill(ctx, 540, 1370, "LA FAMILIA AYUDA", a=ap(t, e[16]))
    elif t < e[21]:
        ctx.save(); cam(ctx, t - e[17], e[21] - e[17], 1.0, 1.15, cy=1200)
        savanna_sky(ctx, T); savanna(ctx, T, y=1290, trees=False)
        mud_pool(ctx, 560, 1290, 330)
        stuck = 1 - ap(t, e[19] + 0.6, 1.2)
        elephant(ctx, 250, 1290, 0.75, T, trunk=0.5 * ap(t, e[19]))
        elephant(ctx, 880, 1290, 0.75, T, flip=True, trunk=0.5 * ap(t, e[19]))
        elephant(ctx, 560, 1300 + 50 * stuck, 0.36, T)
        mud_pool(ctx, 560, 1305, 220, a=stuck)
        ctx.restore()
        for k, txt in enumerate(("LA GUÍAN", "LA PROTEGEN", "LA RESCATAN")):
            pill(ctx, 540, 1370, txt, **(WARN if k == 2 else {}), a=win(t, e[17 + k], e[18 + k] if k < 2 else None))
    elif t < e[24]:
        ctx.save(); cam(ctx, t - e[21], e[24] - e[21], 1.1, 1.25, cy=1150)
        savanna_sky(ctx, T, "dusk"); savanna(ctx, T, y=1290)
        elephant(ctx, 520, 1280, 1.0, T)
        elephant(ctx, 470, 1290, 0.34, T, trunk=0.6)
        ctx.restore()
        bigtext(ctx, t, e[23], "+2 AÑOS", 560, GOLD, size=160)
        pill(ctx, 540, 1370, "TOMA LECHE DE MAMÁ", a=ap(t, e[21]))
    else:
        ctx.save(); cam(ctx, t - e[24], dur - e[24], 1.0, 1.12, cy=1150)
        forest_floor(ctx, T, "night")
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
        frog(ctx, 540, 1260, 1.2, T, pal=dict(DARWIN_FROG, top=(30, 30, 34), body=(40, 40, 46), belly=(30, 30, 34), stripe=(50, 50, 56), spot=(30, 30, 34)))
        ctx.restore()
        qmarks(ctx, t, e[24], T, pts=((200, 760), (860, 740)))
        pill(ctx, 540, 1370, "Nº 3: LO HACE PAPÁ", a=ap(t, e[26]))
    chapter_bar(ctx, t, 1, 5)

# ------------------------------------------------------------------ #3 rana de Darwin
FROG_S = 1.7
def mouth_pt(x, y, s): return x + 150 * s, y - 66 * s

def scene_rana(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=1150)
        forest_floor(ctx, T)
        k = ap(t, 0.0, 1.2); hopx = lerp(-200, 470, k)
        frog(ctx, hopx, 1260 - 160 * math.sin(math.pi * k) * (k < 1), FROG_S, T, ext=math.sin(math.pi * k) if k < 1 else 0, pal=DARWIN_FROG)
        ctx.restore()
        big_number(ctx, t, e[0], "#3", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "RANA DE DARWIN", a=ap(t, e[1]))
    elif t < e[6]:
        studio(ctx, (60, 120, 70))
        frog(ctx, 430, 1120, 1.05, T, pal=DARWIN_FROG)
        ruler(ctx, 320, 1180, 3, 90, ap(t, e[2]), step=1)
        counter(ctx, t, e[3], 0, 3, 600, GOLD, size=170, suffix=" cm", dur=0.6)
        pill(ctx, 540, 1370, "CHILE · ARGENTINA", **EARTH, a=ap(t, e[5]))
        if t < e[5]: pill(ctx, 540, 1370, "DIMINUTA", a=ap(t, e[2]))
    elif t < e[10]:
        ctx.save(); cam(ctx, t - e[6], e[10] - e[6], 1.0, 1.08, cy=1100)
        sea_surface(ctx, T)
        sail_ship(ctx, lerp(1200, 720, eout((t - e[6]) / 2.5)), 1130, 1.1, T)
        person(ctx, 280, 1320, 1.15, T, shirt=(60, 70, 90), hair=(120, 110, 100), badge="DARWIN")
        ctx.restore()
        pill(ctx, 540, 600, "CHARLES DARWIN", a=ap(t, e[7]))
        pill(ctx, 540, 1370, "VIAJE DEL BEAGLE", **COLD, a=ap(t, e[9]))
    elif t < e[16]:
        ctx.save(); cam(ctx, t - e[10], e[16] - e[10], 1.1, 1.3, cy=1150, px=-60)
        forest_floor(ctx, T)
        fx, fy = 300, 1270
        frog(ctx, fx, fy, FROG_S, T, pal=DARWIN_FROG)
        mx, my = mouth_pt(fx, fy, FROG_S)
        r = random.Random(5); pts = []
        g = ap(t, e[15], 0.8)
        for i in range(8):
            ex, ey = 720 + r.uniform(-120, 120), 1240 + r.uniform(-30, 20)
            pts.append((lerp(ex, mx, g), lerp(ey, my, g)))
        frog_eggs(ctx, pts, T, a=1 - ap(t, e[15] + 0.6, 0.3), wiggle=ap(t, e[14]))
        ctx.restore()
        pill(ctx, 540, 1370, "VIGILA LOS HUEVOS", a=win(t, e[10], e[14]))
        pill(ctx, 540, 1370, "LOS BEBÉS SE MUEVEN", a=win(t, e[14], e[15]))
        pill(ctx, 540, 1370, "¡SE LOS TRAGA!", **WARN, a=ap(t, e[15]))
    elif t < e[25]:
        ctx.save(); cam(ctx, t - e[16], e[25] - e[16], 1.0, 1.1, cy=900)
        studio(ctx, (30, 60, 80))
        fx, fy, s = 330, 1180, 2.6
        frog(ctx, fx, fy, s, T, pal=DARWIN_FROG)
        sx, sy = fx + 105 * s, fy - 40 * s
        xr = ap(t, e[17], 0.5)
        glow(ctx, sx, sy, 200, (120, 220, 255), 0.5 * xr)
        ctx.set_source_rgba(0.75, 0.9, 1, 0.55 * xr); _ellipse(ctx, sx, sy + 10, 110, 70); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.9 * xr); ctx.set_line_width(4); _ellipse(ctx, sx, sy + 10, 110, 70); ctx.stroke()
        grow = ap(t, e[21], e[24] - e[21] + 0.6)
        for i in range(6):
            px = sx + 60 * math.cos(T * 1.3 + i); py = sy + 10 + 30 * math.sin(T * 1.7 + i * 2)
            if grow < 0.7: tadpole(ctx, px, py, 0.7 + 0.5 * grow, T, a=xr, ang=T * 1.3 + i + 1.6, phase=i)
            else: frog(ctx, px, py + 20, 0.14, T, a=xr, pal=DARWIN_FROG)
        ctx.restore()
        pill(ctx, 540, 1370, "NO SE LOS COME", a=win(t, e[16], e[17]))
        pill(ctx, 540, 1370, "EN SU SACO VOCAL", **COLD, a=win(t, e[17], e[21]))
        if t >= e[21]: counter(ctx, t, e[23], 1, 6, 560, GOLD, size=140, prefix="SEMANA ", dur=1.6)
        pill(ctx, 540, 1370, "CRECEN ADENTRO", a=ap(t, e[21]))
    elif t < e[29]:
        ctx.save(); cam(ctx, t - e[25], e[29] - e[25], 1.1, 1.0, cy=1150)
        forest_floor(ctx, T)
        fx, fy = 300, 1270
        frog(ctx, fx, fy, FROG_S, T, pal=DARWIN_FROG)
        mx, my = mouth_pt(fx, fy, FROG_S)
        for i in range(6):
            k = clamp((t - e[26] - 0.3 * i) / 1.2)
            if k <= 0: continue
            bx = lerp(mx, 560 + i * 85, k); by = lerp(my, 1250, k) - 120 * math.sin(math.pi * k)
            frog(ctx, bx, by, 0.3, T, ext=math.sin(math.pi * k), pal=DARWIN_FROG)
        ctx.restore()
        pill(ctx, 540, 1370, "¡SALEN POR SU BOCA!", **WARN, a=ap(t, e[26]))
    else:
        ctx.save(); cam(ctx, t - e[29], dur - e[29], 1.0, 1.12, cy=900)
        underwater(ctx, T, col=(20, 60, 110)); ctx.set_source_rgba(0, 0, 0, 0.4); ctx.paint()
        seahorse(ctx, 520, 960, 1.9, T, pal=dict(SEAHORSE, body=(30, 40, 60), body_d=(20, 26, 40), belly=(40, 50, 70), ring=(20, 26, 40), fin=(60, 70, 90)))
        ctx.restore()
        qmarks(ctx, t, e[29], T, pts=((180, 760), (880, 700)))
        pill(ctx, 540, 1370, "Nº 2: TODAVÍA MÁS LEJOS", a=ap(t, e[30]))
    chapter_bar(ctx, t, 2, 5)

# ------------------------------------------------------------------ #2 caballito de mar
def scene_caballito(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.1, cy=950)
        underwater(ctx, T)
        seahorse(ctx, lerp(-200, 520, eout(t / 1.5)), 1000, 1.9, T)
        ctx.restore()
        big_number(ctx, t, e[0], "#2", GOLD, y=500, size=200)
        pill(ctx, 540, 1370, "CABALLITO DE MAR", **COLD, a=ap(t, e[1]))
    elif t < e[6]:
        studio(ctx, (30, 90, 150))
        glow(ctx, 590, 1010, 180, PINK, 0.6 * ap(t, e[4]) * (0.7 + 0.3 * math.sin(T * 5)))
        seahorse(ctx, 520, 960, 1.8, T, pouch=0.6 * ap(t, e[4], 0.8))
        pill(ctx, 540, 520, "EMBARAZADO", bg=(80, 20, 50), border=PINK, fg=(255, 210, 225), a=ap(t, e[4]))
        pill(ctx, 540, 1370, "ES EL MACHO", a=ap(t, e[5]))
    elif t < e[9]:
        ctx.save(); cam(ctx, t - e[6], e[9] - e[6], 1.0, 1.08, cy=950)
        underwater(ctx, T, col=(40, 80, 150))
        th = T * 0.8
        seahorse(ctx, 540 - 200 * math.cos(th), 980 + 40 * math.sin(th), 1.5, T)
        seahorse(ctx, 540 + 200 * math.cos(th), 980 - 40 * math.sin(th), 1.4, T, flip=True, pal=dict(SEAHORSE, body=(240, 200, 90), body_d=(200, 140, 50)))
        ctx.restore()
        heart(ctx, 540, 640 + 10 * math.sin(T * 3), 0.9 * pp(t, e[7]), PINK, a=ap(t, e[7]))
        counter(ctx, t, e[8], 0, 8, 520, GOLD, size=140, suffix=" HORAS", dur=0.8)
        pill(ctx, 540, 1370, "BAILAN JUNTOS", a=ap(t, e[6]))
    elif t < e[13]:
        ctx.save(); cam(ctx, t - e[9], e[13] - e[9], 1.05, 1.2, cy=950)
        underwater(ctx, T, col=(40, 80, 150))
        seahorse(ctx, 360, 980, 1.6, T, pouch=0.3 * ap(t, e[11], 1.5))
        seahorse(ctx, 760, 980, 1.5, T, flip=True, pal=dict(SEAHORSE, body=(240, 200, 90), body_d=(200, 140, 50)))
        r = random.Random(2)
        for i in range(14):
            k = clamp((t - e[10] - 0.12 * i) / 1.0)
            if 0 < k < 1:
                ctx.set_source_rgba(1, 0.75, 0.3, 1); ctx.arc(lerp(700, 430, k) + r.uniform(-10, 10), lerp(1030, 1020, k) - 60 * math.sin(math.pi * k) + r.uniform(-10, 10), 9, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        pill(ctx, 540, 1370, "LOS HUEVOS VAN A SU BOLSA", a=ap(t, e[10]))
    elif t < e[15]:
        studio(ctx, (30, 90, 150))
        seahorse(ctx, 520, 980, 1.8, T, pouch=lerp(0.4, 1.0, ap(t, e[13], 2.5)))
        counter(ctx, t, e[14], 10, 25, 500, GOLD, size=140, prefix="DÍA ", dur=1.6)
        pill(ctx, 540, 1370, "DE 10 A 25 DÍAS", a=ap(t, e[14]))
    elif t < e[18]:
        ctx.save(); cam(ctx, t - e[15], e[18] - e[15], 1.0, 1.12, cy=1050)
        studio(ctx, (20, 70, 120))
        seahorse(ctx, 480, 940, 2.0, T, pouch=1.0)
        px, py = 480 + 2.0 * 58, 940 + 2.0 * 40
        k = ap(t, e[15] + 0.2, 0.5)
        ctx.set_source_rgba(0.75, 0.9, 1, 0.5 * k); _ellipse(ctx, px, py, 120, 150); ctx.fill()
        r = random.Random(8)
        for i in range(24):
            ctx.set_source_rgba(1, 0.75, 0.3, k); ctx.arc(px + r.uniform(-80, 80), py + r.uniform(-110, 110), 9, 0, 2 * math.pi); ctx.fill()
        for i in range(6):
            ph = (T * 0.6 + i / 6) % 1.0
            ctx.set_source_rgba(1, 1, 1, ap(t, e[16]) * (1 - ph)); ctx.rectangle(px - 160 + i * 60, py - 200 + ph * 80, 12, 12); ctx.fill()
        ctx.restore()
        pill(ctx, 540, 1370, "AJUSTA LA SAL DEL AGUA", **COLD, a=ap(t, e[16]))
    elif t < e[23]:
        sh = 8 * math.sin(T * 30) * win(t, e[20], e[21] + 0.5)
        ctx.save(); ctx.translate(sh, 0); cam(ctx, t - e[18], e[23] - e[18], 1.0, 1.08, cy=950)
        underwater(ctx, T)
        seahorse(ctx, 380, 1000, 1.6, T, pouch=1 - 0.5 * ap(t, e[21], 2.0), push=ap(t, e[20]))
        r = random.Random(11)
        n = int(60 * ap(t, e[21], 2.5))
        ox, oy = 380 + 1.6 * 60, 1000 + 1.6 * 40
        for i in range(n):
            k = clamp((t - e[21] - i * 0.04) / 2.0)
            ang = r.uniform(-1.0, 0.9); d = 120 + 600 * eout(k) * r.uniform(0.5, 1.0)
            seahorse(ctx, ox + d * math.cos(ang), oy + d * math.sin(ang) - 200 * k, 0.12, T + i, a=clamp(k * 4), sway=0.3)
        ctx.restore()
        pill(ctx, 540, 1370, "CONTRACCIONES", **WARN, a=win(t, e[20], e[21]))
        counter(ctx, t, e[22], 0, 2000, 520, GOLD, size=150, dur=1.2)
        pill(ctx, 540, 1370, "HASTA 2.000 BEBÉS", a=ap(t, e[22]))
    else:
        ctx.save(); cam(ctx, t - e[23], dur - e[23], 1.0, 1.12, cy=900)
        deep_sea(ctx, T, dark=0.8); mom_octopus(ctx, T, a=0.3, eggs=0.4)
        ctx.restore()
        qmarks(ctx, t, e[23], T, pts=((200, 900), (880, 860)))
        pill(ctx, 540, 1370, "Nº 1: NADA SE COMPARA", a=ap(t, e[24]))
    chapter_bar(ctx, t, 3, 5)

# ------------------------------------------------------------------ #1 pulpo de las profundidades
def scene_pulpo(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.1, cy=900)
        deep_sea(ctx, T, ledge=False)
        octopus(ctx, 540, lerp(1500, 1150, eout(t / 1.6)), 1.0, T, palette=dict(top=(150, 90, 130), body=(214, 150, 170), belly=(240, 200, 210), sucker=(255, 230, 236)))
        ctx.restore()
        big_number(ctx, t, e[0], "#1", GOLD, y=520, size=200)
        pill(ctx, 540, 1370, "PULPO DE LAS PROFUNDIDADES", **DEEP, a=ap(t, e[1]), size=32)
    elif t < e[7]:
        k = ap(t, e[4], e[7] - e[4])
        g = cairo.LinearGradient(0, 0, 0, H); top = mix((40, 120, 180), (4, 10, 26), k)
        g.add_color_stop_rgba(0, *rgb(top)); g.add_color_stop_rgba(1, *rgb(mul(top, 0.4))); ctx.set_source(g); ctx.paint()
        halftone(ctx, a=0.14, cell=12)
        rov(ctx, 640, 900 + 40 * math.sin(T), 1.2, T, light=k)
        bigtext(ctx, t, e[3], "2007", 520, GOLD, size=150, alpha=1 - ap(t, e[5]))
        counter(ctx, t, e[5], 0, 1400, 520, GOLD, size=140, suffix=" m", dur=1.5)
        pill(ctx, 540, 1370, "ROBOT SUBMARINO", a=win(t, e[4], e[6]))
        pill(ctx, 540, 1370, "FRENTE A CALIFORNIA", **COLD, a=ap(t, e[6]))
    elif t < e[11]:
        ctx.save(); cam(ctx, t - e[7], e[11] - e[7], 1.0, 1.15, cy=820)
        deep_sea(ctx, T); mom_octopus(ctx, T)
        rov(ctx, 1150, 600, 0.8, T)
        ctx.restore()
        pill(ctx, 540, 1370, "ABRAZADA A SUS HUEVOS", a=ap(t, e[8]))
    elif t < e[15]:
        ctx.save(); cam(ctx, t - e[11], e[15] - e[11], 1.1, 1.2, cy=820)
        deep_sea(ctx, T); mom_octopus(ctx, T)
        vis = (t * 1.2) % 1.0
        rov(ctx, 1150 - 120 * math.sin(math.pi * vis), 600, 0.8, T, a=math.sin(math.pi * vis))
        ctx.restore()
        counter(ctx, t, e[11], 1, 4, 520, GOLD, size=140, prefix="AÑO ", dur=e[15] - e[11])
        pill(ctx, 540, 1370, "SEGUÍA AHÍ", a=ap(t, e[14]))
        if t < e[14]: pill(ctx, 540, 1370, "VOLVIERON UNA Y OTRA VEZ", a=ap(t, e[11]))
    elif t < e[19]:
        ctx.save(); cam(ctx, t - e[15], e[19] - e[15], 1.0, 1.1, cy=900)
        deep_sea(ctx, T); mom_octopus(ctx, T)
        arm = ap(t, e[16], 1.0)
        rov(ctx, 1080, 1180, 0.8, T, arm=arm)
        crab(ctx, 1080 - 0.8 * 220 * arm - 10, 1180 + 0.8 * 110 + 30, 0.9, T, a=ap(t, e[17]))
        ctx.restore()
        pill(ctx, 540, 1370, "NUNCA LA VIERON COMER", **WARN, a=win(t, e[15], e[18]))
        pill(ctx, 540, 1370, "LO IGNORÓ", **WARN, a=ap(t, e[18]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[19], e[22] - e[19], 1.2, 1.4, cy=900)
        deep_sea(ctx, T); mom_octopus(ctx, T)
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
        ctx.restore()
        if t < e[21]: counter(ctx, t, e[20], 0, 53, 620, GOLD, size=190, suffix=" MESES", dur=1.4)
        else: bigtext(ctx, t, e[21], "4,5 AÑOS", 620, GOLD, size=170)
        pill(ctx, 540, 1370, "SIN SEPARARSE", a=ap(t, e[19]))
    elif t < e[27]:
        studio(ctx, (110, 60, 130))
        trophy_icon(ctx, 540, 760, 2.0 * pp(t, e[22]), a=ap(t, e[22]))
        octopus(ctx, 540, 1230, 0.6, T, palette=dict(top=(150, 90, 130), body=(214, 150, 170), belly=(240, 200, 210), sucker=(255, 230, 236)))
        pill(ctx, 540, 1370, "RÉCORD DEL REINO ANIMAL", a=ap(t, e[24]))
    elif t < e[30]:
        studio(ctx, (40, 60, 110))
        bar_row(ctx, 720, "PINGÜINO EMPERADOR", 2, 53, (120, 200, 255), ap(t, e[27], 0.6), txt="2")
        bar_row(ctx, 920, "PULPO", 53, 53, GOLD, ap(t, e[28], 1.4), txt="53 MESES")
        emperor_penguin(ctx, 250, 1290, 0.5, T, egg=1.0)
        octopus(ctx, 800, 1230, 0.45, T, palette=dict(top=(150, 90, 130), body=(214, 150, 170), belly=(240, 200, 210), sucker=(255, 230, 236)))
        pill(ctx, 540, 1370, "26 VECES MÁS", a=ap(t, e[29]))
    else:
        ctx.save(); cam(ctx, t - e[30], dur - e[30], 1.0, 1.12, cy=850)
        deep_sea(ctx, T)
        fade_m = 1 - ap(t, e[34] + 0.4, 1.8)
        mom_octopus(ctx, T, a=fade_m, eggs=1 - ap(t, e[31], 2.0), hatch=ap(t, e[30], e[34] - e[30]))
        ctx.restore()
        heart(ctx, 540, 520 + 8 * math.sin(T * 3), 0.9 * pp(t, e[34]), PINK, a=ap(t, e[34]))
        pill(ctx, 540, 1370, "PULPOS ADULTOS EN MINIATURA", a=win(t, e[32], e[34]), size=32)
        pill(ctx, 540, 1370, "GRACIAS, MAMÁ", bg=(80, 20, 50), border=PINK, fg=(255, 210, 225), a=ap(t, e[34] + 0.4))
    chapter_bar(ctx, t, 4, 5)

def build(EV):
    import json, os
    TL = json.load(open(os.path.join(os.path.dirname(__file__), "timeline.json")))
    D = {s["name"]: s["dur"] for s in TL["scenes"]}
    mk = lambda f, n: (lambda ctx, t, T, st: f(ctx, t, T, st, EV[n], D[n]))
    nob = BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1)
    return [
        ("hook", nob, mk(scene_hook, "hook")),
        ("calao", nob, mk(scene_calao, "calao")),
        ("elefante", nob, mk(scene_elefante, "elefante")),
        ("rana", nob, mk(scene_rana, "rana")),
        ("caballito", nob, mk(scene_caballito, "caballito")),
        ("pulpo", nob, mk(scene_pulpo, "pulpo")),
        ("outro", BG((70, 40, 60), (20, 10, 16), (250, 200, 120), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
