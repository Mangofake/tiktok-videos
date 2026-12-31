"""Episode 30 (ilustrado): Top 5 los animales más fuertes del planeta
(elefante africano, cocodrilo de agua salada, hormiga tejedora asiática, escarabajo pelotero con cuernos, ácaro del musgo)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (250, 200, 60)
RED = (230, 70, 60)
SEA = (150, 210, 255)
WARN = dict(bg=(60, 20, 20), border=RED, fg=(255, 200, 190))
COLD = dict(bg=(16, 40, 70), border=SEA, fg=(200, 235, 255))
EARTH = dict(bg=(60, 36, 18), border=(250, 190, 90), fg=(255, 226, 170))

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def pp(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)
def win(t, a, b): return ap(t, a) * (1 - ap(t, b)) if b is not None else ap(t, a)

def cam(ctx, t, dur, z0=1.0, z1=1.06, cx=W / 2, cy=900, px=0.0):
    k = ease(t / max(dur, 0.1)); z = lerp(z0, z1, k)
    ctx.translate(cx + px * k, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def counter(ctx, t, t0, a, b, y, col, size=170, dur=1.2, suffix="", prefix="", alpha=1.0):
    if t < t0 or alpha <= 0: return
    v = lerp(a, b, eout((t - t0) / dur))
    txt = prefix + f"{int(round(v)):,}".replace(",", ".") + suffix
    k = ap(t, t0, 0.15) * alpha; s = pp(t, t0)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    font(ctx, size, True)
    ctx.set_source_rgba(0, 0, 0, 0.45 * k); ctx.move_to(-tw(ctx, txt) / 2 + 6, size * 0.35 + 8); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, k)); ctx.move_to(-tw(ctx, txt) / 2, size * 0.35); ctx.show_text(txt)
    ctx.restore()

def bigtext(ctx, t, t0, txt, y, col=GOLD, size=150, alpha=1.0, x=W / 2):
    if t < t0 or alpha <= 0: return
    k = ap(t, t0, 0.15) * alpha; s = pp(t, t0)
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3)); font(ctx, size, True)
    ctx.set_source_rgba(0, 0, 0, 0.45 * k); ctx.move_to(-tw(ctx, txt) / 2 + 6, size * 0.35 + 8); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, k)); ctx.move_to(-tw(ctx, txt) / 2, size * 0.35); ctx.show_text(txt)
    ctx.restore()

def follow_pill(ctx, t, t0, dur=2.6):
    k = win(t, t0, t0 + dur)
    if k <= 0: return
    s = pp(t, t0) * (1 + 0.04 * math.sin(t * 9))
    ctx.save(); ctx.translate(W / 2, 560); ctx.scale(s, s)
    pill(ctx, 0, 0, "+ SÍGUEME", bg=(200, 30, 70), border=(255, 255, 255), fg=(255, 255, 255), a=k, size=58)
    ctx.restore()

def qmarks(ctx, t, t0, T, pts=((200, 700), (880, 650))):
    font(ctx, 180, True)
    for k, (qx, qy) in enumerate(pts):
        q = ap(t, t0 + 0.2 * k)
        if q > 0: ctx.set_source_rgba(1, 1, 1, q); ctx.move_to(qx, qy + 10 * math.sin(T * 3 + k)); ctx.show_text("?")

def kg_tag(ctx, x, y, txt, a=1.0):
    pill(ctx, x, y, txt, bg=(250, 200, 60), border=(60, 40, 10), fg=(40, 26, 10), a=a, size=40)

# ------------------------------------------------------------------ backdrops
def savanna_bg(ctx, T, mood="day"):
    if mood == "day": sky(ctx, (90, 160, 225), (240, 220, 160), mid=(170, 200, 220)); sun(ctx, 820, 470, 90, col=(255, 230, 140))
    else: sky(ctx, (60, 50, 120), (255, 180, 100), mid=(240, 130, 90)); sun(ctx, 540, 980, 170, col=(255, 200, 110))
    hills(ctx, 1150, (196, 150, 90) if mood == "day" else (150, 80, 70), amp=40, seed=2)
    acacia(ctx, 160, 1170, 0.9, col=(70, 60, 40) if mood == "day" else (50, 30, 30))
    acacia(ctx, 930, 1160, 0.7, col=(70, 60, 40) if mood == "day" else (50, 30, 30))
    halftone(ctx, a=0.1, cell=14)
    g = cairo.LinearGradient(0, 1230, 0, H); g.add_color_stop_rgba(0, 0.82, 0.68, 0.42); g.add_color_stop_rgba(1, 0.55, 0.42, 0.24)
    ctx.set_source(g); ctx.move_to(0, 1260); ctx.curve_to(300, 1230, 780, 1230, W, 1260); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    for k in range(18):
        gx = k * 64 + 20; ctx.set_source_rgba(0.5, 0.4, 0.18, 0.8); ctx.set_line_width(4)
        ctx.move_to(gx, 1270); ctx.line_to(gx + 8 + 4 * math.sin(T * 2 + k), 1230); ctx.stroke()
    halftone(ctx, a=0.12, cell=10, col=(80, 60, 30), y0=1240, y1=H)

def river(ctx, T, mood="day"):
    if mood == "day": sky(ctx, (110, 170, 210), (220, 226, 190), mid=(160, 200, 200)); sun(ctx, 830, 420, 80)
    else: sky(ctx, (40, 30, 70), (240, 140, 90), mid=(150, 80, 90)); sun(ctx, 540, 900, 150, col=(255, 190, 110))
    for k in range(8): bush(ctx, -40 + k * 160, 1020 + 20 * math.sin(k), 140, (40, 90, 50) if mood == "day" else (40, 40, 40), seed=k)
    halftone(ctx, a=0.12, cell=13)

def river_water(ctx, T, y=1080, mood="day"):
    col = (50, 110, 100) if mood == "day" else (80, 60, 80)
    ctx.set_source_rgba(*rgb(col, 0.92)); ctx.move_to(0, y)
    for i in range(0, W + 21, 20): ctx.line_to(i, y + 8 * math.sin(i * 0.02 + T * 2.2))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3); ctx.set_line_width(4)
    for k in range(10):
        xx = (k * 140 + T * 30) % (W + 200) - 100; yy = y + 40 + (k % 4) * 60
        ctx.move_to(xx, yy); ctx.line_to(xx + 60, yy); ctx.stroke()
    halftone(ctx, a=0.12, cell=12, y0=y, y1=H)

def leafy_macro(ctx, T, col=(40, 110, 60)):
    """Macro world: giant blurred leaves / moss blobs, for tiny animals."""
    sky(ctx, mul(col, 1.6), mul(col, 0.4), mid=col)
    r = random.Random(4)
    for k in range(9):
        glow(ctx, r.uniform(0, W), r.uniform(200, 1500), r.uniform(120, 260), (220, 255, 170), 0.18)
    leaf(ctx, -80, 500, 520, 0.4, mul(col, 0.8), w=0.35)
    leaf(ctx, 1160, 720, 480, math.pi - 0.3, mul(col, 0.9), w=0.35)
    halftone(ctx, a=0.14, cell=12)

def moss_ground(ctx, y, T, col=(70, 130, 50)):
    r = random.Random(11)
    ctx.set_source_rgba(*rgb(mul(col, 0.6))); ctx.rectangle(0, y + 20, W, H - y); ctx.fill()
    for k in range(70):
        mx = r.uniform(-20, W + 20); my = y + r.uniform(-10, 60); rr = r.uniform(18, 46)
        ctx.set_source_rgba(*rgb(mul(col, r.uniform(0.7, 1.2)))); ctx.arc(mx, my, rr, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(4)
    for k in range(40):
        mx = r.uniform(0, W); ctx.set_source_rgba(*rgb(mul(col, 1.3))); ctx.move_to(mx, y + 10)
        ctx.line_to(mx + 6 * math.sin(T * 2 + k), y - r.uniform(30, 70)); ctx.stroke()
    halftone(ctx, a=0.14, cell=10, y0=y - 40, y1=H)

def tunnel_bg(ctx, T):
    sky(ctx, (70, 46, 28), (30, 18, 10), mid=(100, 66, 38))
    ctx.set_source_rgba(0.2, 0.12, 0.06, 1); _ellipse(ctx, 540, 1050, 640, 330); ctx.fill()
    g = cairo.RadialGradient(540, 1050, 40, 540, 1050, 600); g.add_color_stop_rgba(0, 0.55, 0.38, 0.22, 1); g.add_color_stop_rgba(1, 0.3, 0.18, 0.1, 1)
    ctx.set_source(g); _ellipse(ctx, 540, 1050, 560, 260); ctx.fill()
    r = random.Random(3)
    for k in range(40):
        ctx.set_source_rgba(0.2, 0.12, 0.06, 0.6); ctx.arc(r.uniform(0, W), r.uniform(300, 1700), r.uniform(4, 12), 0, 2 * math.pi); ctx.fill()
    halftone(ctx, a=0.2, cell=11)

def lab_bg(ctx, T, col=(40, 60, 110)):
    studio(ctx, col)

def glass_ceiling(ctx, y, a=1.0):
    g = cairo.LinearGradient(0, y - 90, 0, y); g.add_color_stop_rgba(0, 0.75, 0.9, 1, 0.5 * a); g.add_color_stop_rgba(1, 0.9, 0.97, 1, 0.85 * a)
    ctx.set_source(g); ctx.rectangle(0, y - 90, W, 90); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.set_line_width(3); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    for k in range(5):
        ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.move_to(100 + k * 220, y - 80); ctx.line_to(160 + k * 220, y - 10); ctx.stroke()

def camera_icon(ctx, x, y, s, T, a=1.0, flash=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.15, 0.15, 0.18, a); rrect(ctx, -90, -55, 180, 110, 18); ctx.fill(); rrect(ctx, -40, -75, 70, 30, 8); ctx.fill()
    ctx.set_source_rgba(0.35, 0.4, 0.5, a); ctx.arc(0, 0, 40, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.1, 0.12, 0.2, a); ctx.arc(0, 0, 26, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.arc(-10, -10, 8, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    if flash > 0: glow(ctx, x, y, 400 * s, (255, 255, 240), 0.8 * flash)

def chip(ctx, x, y, s, a=1.0, ang=0.0, broken=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_source_rgba(0.96, 0.78, 0.36, a); ctx.arc(0, 0, 50, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.85, 0.6, 0.25, a)
    r = random.Random(5)
    for k in range(9): ctx.arc(r.uniform(-34, 34), r.uniform(-34, 34), 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def bite_bar(ctx, x, y, s, a=1.0, glow_a=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if glow_a: glow(ctx, 0, 0, 80, (255, 90, 70), 0.8 * glow_a)
    ctx.set_source_rgba(0.75, 0.78, 0.82, a); rrect(ctx, -160, -14, 320, 28, 10); ctx.fill()
    ctx.set_source_rgba(0.2, 0.22, 0.25, a); rrect(ctx, -60, -22, 120, 44, 8); ctx.fill()
    ctx.set_source_rgba(1, 0.3, 0.2, a); ctx.arc(30, 0, 7, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.3, 0.3, 0.32, a); ctx.set_line_width(5); ctx.move_to(160, 0); ctx.curve_to(220, 0, 240, 60, 300, 90); ctx.stroke()
    ctx.restore()

def press_meter(ctx, x, y, k, a=1.0):
    """Vertical bite meter with fill k (0..1)."""
    if a <= 0: return
    ctx.set_source_rgba(0, 0, 0, 0.45 * a); rrect(ctx, x - 40, y - 400, 80, 400, 20); ctx.fill()
    hh = 400 * clamp(k)
    g = cairo.LinearGradient(0, y, 0, y - 400); g.add_color_stop_rgba(0, 1, 0.85, 0.2, a); g.add_color_stop_rgba(1, 1, 0.25, 0.2, a)
    ctx.set_source(g); rrect(ctx, x - 40, y - hh, 80, hh, 20); ctx.fill()

def mouth_icon(ctx, x, y, s, a=1.0, col=(236, 190, 150)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.3, 0.08, 0.1, a); _ellipse(ctx, 0, 30, 50, 28); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.rectangle(-40, 8, 80, 14); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.1, a); ctx.arc(-32, -24, 9, 0, 2 * math.pi); ctx.fill(); ctx.arc(32, -24, 9, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def finger(ctx, x, y, s, a=1.0, skin=(236, 190, 150)):
    """Giant fingertip coming from the bottom, tip at (x, y)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    g = cairo.LinearGradient(-150, 0, 150, 0); g.add_color_stop_rgba(0, *rgb(mul(skin, 0.8), a)); g.add_color_stop_rgba(0.5, *rgb(skin, a)); g.add_color_stop_rgba(1, *rgb(mul(skin, 0.75), a))
    ctx.set_source(g); ctx.move_to(-150, 900); ctx.line_to(-150, 150); ctx.curve_to(-150, -40, 150, -40, 150, 150); ctx.line_to(150, 900); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 0.9, 0.85, 0.7 * a); rrect(ctx, -80, 20, 160, 150, 60); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(skin, 0.7), 0.6 * a)); ctx.set_line_width(3)
    for k in range(4): ctx.new_path(); ctx.arc(0, 260, 40 + k * 22, math.pi + 0.5, 2 * math.pi - 0.5); ctx.stroke()
    ctx.restore()

def pin(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.75, 0.78, 0.82, a); ctx.move_to(-6, 0); ctx.line_to(6, 0); ctx.line_to(0, 700); ctx.close_path(); ctx.fill()
    g = cairo.RadialGradient(-20, -30, 5, 0, -10, 70); g.add_color_stop_rgba(0, 1, 0.6, 0.6, a); g.add_color_stop_rgba(1, 0.8, 0.1, 0.15, a)
    ctx.set_source(g); ctx.arc(0, -10, 60, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def scientist_duo(ctx, T, a=1.0):
    person(ctx, 280, 1340, 0.9, T, shirt=(30, 110, 120), badge="CIENTÍFICO")
    person(ctx, 800, 1340, 0.9, T, shirt=(140, 60, 120), hair=(40, 30, 24), badge="CIENTÍFICA", wave=0.5)

def mini_elephants(ctx, t, t0, n, y, a=1.0):
    for i in range(n):
        k = ap(t, t0 + 0.08 * i)
        if k > 0: elephant(ctx, 130 + (i % 5) * 200, y + (i // 5) * 200, 0.22 * pp(t, t0 + 0.08 * i), 0, a=k * a)

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.15, cy=950)
        leafy_macro(ctx, T)
        moss_ground(ctx, 1160, T)
        moss_mite(ctx, 540, 1150, 1.3, T, walk=0.4, grip=ap(t, e[2]))
        ctx.restore()
        weight_block(ctx, 540, 640 - 30 * ap(t, e[2]), 380, 150, "x1.000", a=ap(t, e[2]))
        pill(ctx, 540, 1370, "MIDE 1 MILÍMETRO", a=ap(t, e[1]))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[4], e[8] - e[4], 1.0, 1.06, cy=1100)
        studio(ctx, (120, 60, 40))
        elephant(ctx, 220, 1280, 0.36 * pp(t, e[4]), T, a=ap(t, e[4]), trunk=0.6)
        crocodile(ctx, 610, 1260, 0.42 * pp(t, e[4] + 0.15), T, a=ap(t, e[4] + 0.15), gape=0.5 + 0.3 * math.sin(T * 3))
        weaver_ant(ctx, 260, 860, 0.45 * pp(t, e[4] + 0.3), T, a=ap(t, e[4] + 0.3))
        dung_beetle(ctx, 780, 860, 0.6 * pp(t, e[4] + 0.45), T, a=ap(t, e[4] + 0.45))
        ctx.restore()
        big_number(ctx, t, e[5], "TOP 5", GOLD, y=600, size=190)
        pill(ctx, 540, 1370, "LOS MÁS FUERTES DEL PLANETA", a=ap(t, e[6]))
    else:
        ctx.save(); cam(ctx, t - e[8], dur - e[8], 1.0, 1.15, cy=900)
        leafy_macro(ctx, T, col=(30, 60, 40))
        ctx.set_source_rgba(0, 0, 0, 0.45); ctx.paint()
        moss_mite(ctx, 540, 1000, 0.25, T, pal=dict(MITE, body=(10, 10, 10), body_hi=(30, 30, 30), leg=(10, 10, 10), hair=(10, 10, 10), claw=(20, 20, 20)))
        ctx.restore()
        big_number(ctx, t, e[8], "#1", GOLD, y=620, size=200)
        qmarks(ctx, t, e[8], T, pts=((160, 1100), (860, 1150)))
        pill(ctx, 540, 1370, "CASI NO SE VE", **WARN, a=ap(t, e[9]))

# ------------------------------------------------------------------ #5 elefante
def scene_elefante(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.1, cy=1000)
        savanna_bg(ctx, T); elephant(ctx, lerp(820, 600, ease(t / 3)), 1280, 0.9, T, walk=1 - ap(t, 2.5, 0.5), flip=True)
        ctx.restore()
        big_number(ctx, t, e[0], "#5", GOLD, y=620, size=200)
        pill(ctx, 540, 1370, "ELEFANTE AFRICANO", a=ap(t, e[1]))
    elif t < e[5]:
        ctx.save(); cam(ctx, t - e[2], e[5] - e[2], 1.1, 1.0, cy=1100)
        savanna_bg(ctx, T); elephant(ctx, 640, 1280, 0.8, T, flip=True)
        person_icon(ctx, 220, 1280, 1.0 * pp(t, e[3]), (40, 40, 60), a=ap(t, e[3]))
        ctx.restore()
        trophy_icon(ctx, 540, 600, 1.4 * pp(t, e[3]), a=ap(t, e[3]))
        pill(ctx, 540, 1370, "EL ANIMAL TERRESTRE MÁS GRANDE", a=ap(t, e[3]))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[5], e[8] - e[5], 1.5, 1.75, cx=260, cy=1000)
        savanna_bg(ctx, T); elephant(ctx, 520, 1280, 0.8, T, flip=True, trunk=0.5 + 0.4 * math.sin(T * 1.5))
        ctx.restore()
        pill(ctx, 540, 1370, "UNA MÁQUINA DE FUERZA", a=ap(t, e[6]))
    elif t < e[11]:
        ctx.save(); cam(ctx, t - e[8], e[11] - e[8], 1.6, 1.8, cx=220, cy=950)
        studio(ctx, (60, 50, 120))
        elephant(ctx, 420, 1300, 0.85, T, flip=True, trunk=0.45 + 0.3 * math.sin(T * 1.2))
        ctx.restore()
        counter(ctx, t, e[9], 0, 40000, 650, GOLD, size=150, dur=1.0)
        pill(ctx, 540, 1180, "MÚSCULOS", a=ap(t, e[9]))
        if t > e[10]:
            k = ap(t, e[10]); font(ctx, 260, True); ctx.set_source_rgba(1, 0.3, 0.25, k)
            ctx.set_line_width(28); ctx.move_to(700, 980); ctx.line_to(960, 1220); ctx.move_to(960, 980); ctx.line_to(700, 1220); ctx.stroke()
        pill(ctx, 540, 1370, "Y NI UN SOLO HUESO", **WARN, a=ap(t, e[10]))
    elif t < e[13]:
        studio(ctx, (40, 90, 120))
        person(ctx, 540, 1300, 1.2 * pp(t, e[11]), T, badge="TÚ")
        counter(ctx, t, e[12], 0, 600, 640, (255, 255, 255), size=170, prefix="~", dur=0.8)
        pill(ctx, 540, 1370, "MÚSCULOS EN TODO TU CUERPO", **COLD, a=ap(t, e[12]))
    elif t < e[16]:
        ctx.save(); cam(ctx, t - e[13], e[16] - e[13], 1.0, 1.08, cy=1000)
        savanna_bg(ctx, T, "sunset")
        lift = ap(t, e[14], 1.4)
        elephant(ctx, 360, 1280, 0.8, T, trunk=lift)
        log_prop(ctx, 640, lerp(1220, 860, lift), 380, 50, ang=-0.1)
        ctx.restore()
        kg_tag(ctx, 540, 620, "+300 KG", a=ap(t, e[15]))
        pill(ctx, 540, 1370, "LEVANTA TRONCOS", a=ap(t, e[14]))
    elif t < e[18]:
        studio(ctx, (110, 70, 40))
        for i in range(4):
            k = ap(t, e[17] + 0.12 * i); person_icon(ctx, 270 + i * 180, 1250, 1.2 * pp(t, e[17] + 0.12 * i), (250, 230, 200), a=k)
        bigtext(ctx, t, e[16], "= 4 PERSONAS", 650, GOLD, size=110)
        pill(ctx, 540, 1370, "~300 KG", a=ap(t, e[17]))
    elif t < e[24]:
        ctx.save(); cam(ctx, t - e[18], e[24] - e[18], 1.3, 1.55, cx=700, cy=900)
        savanna_bg(ctx, T)
        lift = ap(t, e[21], 1.2)
        elephant(ctx, 360, 1280, 0.8, T, trunk=0.2 + 0.5 * lift, sniff=0.4)
        chip(ctx, lerp(650, 690, lift), lerp(1240, 1030, lift), 0.8, a=ap(t, e[20]))
        ctx.restore()
        pill(ctx, 540, 600, "DELICADA", **COLD, a=win(t, e[19], e[22]))
        pill(ctx, 540, 600, "¡SIN ROMPERLA!", a=ap(t, e[23]))
        pill(ctx, 540, 1370, "UNA TOSTADA FINA", a=ap(t, e[22]))
    else:
        ctx.save(); cam(ctx, t - e[24], dur - e[24], 1.0, 1.1, cy=1000)
        river(ctx, T); crocodile(ctx, 470, 1120, 0.95, T, swim=1, gape=0.35 * ap(t, e[27]))
        river_water(ctx, T, y=1135)
        ctx.restore()
        follow_pill(ctx, t, e[24], dur=2.8)
        pill(ctx, 540, 1370, "EL SIGUIENTE MUERDE...", **WARN, a=ap(t, e[27]))
    chapter_bar(ctx, t, 0, 5)

# ------------------------------------------------------------------ #4 cocodrilo
def scene_cocodrilo(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.12, cy=1000)
        river(ctx, T); crocodile(ctx, lerp(950, 600, ease(t / 2.4)), 1110, 1.0, T, swim=1, flip=True)
        river_water(ctx, T, y=1135)
        ctx.restore()
        big_number(ctx, t, e[0], "#4", GOLD, y=620, size=200)
        pill(ctx, 540, 1370, "COCODRILO DE AGUA SALADA", a=ap(t, e[1]))
    elif t < e[6]:
        studio(ctx, (40, 100, 80))
        crocodile(ctx, 420, 1100, 0.85 * pp(t, e[3]), T)
        k = ap(t, e[5], 0.9)
        dim = lambda: None
        ctx.set_source_rgba(1, 1, 1, ap(t, e[5])); ctx.set_line_width(6)
        x0, x1 = 60, lerp(60, 1030, k); ctx.move_to(x0, 1210); ctx.line_to(x1, 1210); ctx.stroke()
        person_icon(ctx, 980, 1250, 0.9, (250, 230, 200), a=ap(t, e[4]))
        bigtext(ctx, t, e[5], "+5 METROS", 640, GOLD, size=130)
        pill(ctx, 540, 1370, "EL REPTIL MÁS GRANDE", a=ap(t, e[3]))
    elif t < e[10]:
        studio(ctx, (40, 60, 110))
        scientist_duo(ctx, T)
        bigtext(ctx, t, e[6], "2012", 640, GOLD, size=170)
        pill(ctx, 540, 1370, "MIDIERON SU MORDIDA", **COLD, a=ap(t, e[8]))
    elif t < e[13]:
        ctx.save(); cam(ctx, t - e[10], e[13] - e[10], 1.3, 1.5, cx=760, cy=1000)
        studio(ctx, (40, 60, 110))
        crocodile(ctx, 300, 1100, 0.9, T, gape=0.8)
        bite_bar(ctx, 720, 1030, 0.7, a=ap(t, e[11]))
        ctx.restore()
        pill(ctx, 540, 1370, "BARRA CON SENSORES", a=ap(t, e[11]))
    elif t < e[16]:
        ctx.save(); sh = 8 * math.sin(T * 50) * win(t, e[13], e[13] + 0.6); ctx.translate(sh, 0)
        cam(ctx, t - e[13], e[16] - e[13], 1.5, 1.6, cx=760, cy=1000)
        studio(ctx, (90, 30, 30))
        crocodile(ctx, 300, 1100, 0.9, T, gape=0.8 * (1 - ap(t, e[13], 0.15)) + 0.1)
        bite_bar(ctx, 720, 1040, 0.7, glow_a=ap(t, e[13]))
        ctx.restore()
        press_meter(ctx, 980, 1250, ap(t, e[13], 1.2))
        counter(ctx, t, e[14], 0, 1680, 640, GOLD, size=170, suffix=" KG", dur=1.0)
        pill(ctx, 540, 1370, "DE FUERZA", **WARN, a=ap(t, e[15]))
    elif t < e[20]:
        ctx.save(); cam(ctx, t - e[16], e[20] - e[16], 1.0, 1.1, cy=1000)
        river(ctx, T); crocodile(ctx, 440, 1110, 0.95, T, swim=1, gape=0.6 + 0.2 * math.sin(T * 2))
        river_water(ctx, T, y=1135)
        ctx.restore()
        trophy_icon(ctx, 540, 620, 1.4 * pp(t, e[17]), a=ap(t, e[17]))
        pill(ctx, 540, 1370, "LA MORDIDA MÁS FUERTE MEDIDA", a=ap(t, e[17]))
    elif t < e[24]:
        studio(ctx, (50, 50, 70))
        mouth_icon(ctx, 540, 900, 1.6 * pp(t, e[20]), a=ap(t, e[20]))
        kg_tag(ctx, 540, 640, "< 100 KG", a=ap(t, e[23]))
        pill(ctx, 540, 1370, "TU MORDIDA", **COLD, a=ap(t, e[20]))
    elif t < e[27]:
        studio(ctx, (90, 40, 40))
        car_icon(ctx, 540, 1150, 620 * pp(t, e[25]), a=ap(t, e[25]))
        bigtext(ctx, t, e[24], "1.680 KG", 640, GOLD, size=150)
        pill(ctx, 540, 1370, "EL PESO DE UN AUTO", a=ap(t, e[25]))
    else:
        ctx.save(); cam(ctx, t - e[27], dur - e[27], 1.0, 1.15, cy=700)
        leafy_macro(ctx, T)
        finger(ctx, 540, 820, 1.0, a=ap(t, e[28]))
        for i, f in enumerate((weaver_ant, dung_beetle, moss_mite)):
            k = ap(t, e[29] + 0.2 * i)
            if k > 0: f(ctx, 440 + i * 100, 830 - 10 * i, 0.16 * pp(t, e[29] + 0.2 * i), T, a=k, pal=dict(WANT if i == 0 else BEETLE if i == 1 else MITE))
        ctx.restore()
        pill(ctx, 540, 1370, "CABEN EN TU DEDO", a=ap(t, e[28]))
    chapter_bar(ctx, t, 1, 5)

# ------------------------------------------------------------------ #3 hormiga tejedora
def scene_hormiga(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.12, cy=1000)
        leafy_macro(ctx, T, col=(50, 120, 60))
        leaf(ctx, -60, 1180, 1250, -0.05, (70, 150, 70), w=0.18)
        weaver_ant(ctx, lerp(-200, 540, ease(t / 2.2)), 1140, 1.0, T)
        ctx.restore()
        big_number(ctx, t, e[0], "#3", GOLD, y=620, size=200)
        pill(ctx, 540, 1370, "HORMIGA TEJEDORA ASIÁTICA", a=ap(t, e[1]))
    elif t < e[6]:
        studio(ctx, (40, 60, 110))
        person(ctx, 360, 1340, 1.0, T, badge="CAMBRIDGE")
        camera_icon(ctx, 760, 900, 1.2 * pp(t, e[5]), T, a=ap(t, e[5]), flash=win(t, e[5] + 0.3, e[5] + 0.7))
        pill(ctx, 540, 1370, "UN CIENTÍFICO DE CAMBRIDGE", **COLD, a=ap(t, e[4]))
    elif t < e[11]:
        ctx.save(); cam(ctx, t - e[6], e[11] - e[6], 1.0, 1.15, cy=800)
        studio(ctx, (30, 40, 70))
        glass_ceiling(ctx, 640)
        hk = ap(t, e[8])
        weaver_ant(ctx, 520, 640, 1.0, T, upside=True, walk=0.1, hold=hk)
        weight_block(ctx, 690, 700, 110 * max(hk, 0.01), 110 * max(hk, 0.01), "", a=hk)
        ctx.restore()
        pill(ctx, 540, 1370, "BOCA ABAJO, EN UN VIDRIO", a=win(t, e[6], e[10]))
        bigtext(ctx, t, e[10], "x100 SU PESO", 1180, GOLD, size=110)
    elif t < e[15]:
        studio(ctx, (100, 60, 40))
        glass_ceiling(ctx, 560)
        person(ctx, 540, 900, 0.7, T, badge="TÚ")
        k = ap(t, e[14], 0.5)
        elephant(ctx, 360, lerp(1500, 1380, k), 0.55, T, a=k)
        pill(ctx, 540, 1370, "COLGADO, MORDIENDO UN ELEFANTE", a=ap(t, e[12]))
    elif t < e[21]:
        ctx.save(); cam(ctx, t - e[15], e[21] - e[15], 1.4, 1.8, cx=560, cy=700)
        studio(ctx, (30, 40, 70)); glass_ceiling(ctx, 640)
        weaver_ant(ctx, 520, 640, 1.0, T, upside=True, walk=0.6, pads=ap(t, e[17]))
        ctx.restore()
        pill(ctx, 540, 1370, "¿EL TRUCO?", a=win(t, e[15], e[17]))
        pill(ctx, 540, 1370, "ALMOHADILLAS PEGAJOSAS", a=ap(t, e[17]))
    else:
        ctx.save(); cam(ctx, t - e[21], dur - e[21], 1.0, 1.1, cy=1000)
        tunnel_bg(ctx, T)
        dung_beetle(ctx, 540, 1200, 0.5, T, pal=dict(BEETLE, shell=(10, 10, 10), shell_hi=(30, 30, 30), sheen=(40, 40, 40), leg=(10, 10, 10), horn=(10, 10, 10)))
        ctx.restore()
        big_number(ctx, t, e[21], "#2", GOLD, y=640, size=200)
        pill(ctx, 540, 1370, "x100 NO ES NADA", **WARN, a=ap(t, e[23]))
    chapter_bar(ctx, t, 2, 5)

# ------------------------------------------------------------------ #2 escarabajo pelotero
def scene_escarabajo(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.12, cy=1000)
        savanna_bg(ctx, T)
        r = ap(t, 0, 2.5)
        dung_ball(ctx, lerp(200, 640, r), 1200, 110, T, roll=r * 6)
        dung_beetle(ctx, lerp(20, 460, r), 1290, 0.8, T, flip=False)
        ctx.restore()
        big_number(ctx, t, e[0], "#2", GOLD, y=620, size=200)
        pill(ctx, 540, 1370, "ESCARABAJO PELOTERO CON CUERNOS", a=ap(t, e[1]))
    elif t < e[5]:
        studio(ctx, (60, 90, 50))
        ruler(ctx, 140, 1150, 2, 400, ap(t, e[3]))
        dung_beetle(ctx, 360, 1140, 1.3 * pp(t, e[3]), T, walk=0.3)
        bigtext(ctx, t, e[4], "~1 CM", 640, GOLD, size=150)
        pill(ctx, 540, 1370, "DIMINUTO", a=ap(t, e[3]))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[5], e[8] - e[5], 1.0, 1.08, cy=1100)
        studio(ctx, (100, 50, 40))
        dung_beetle(ctx, 300, 1250, 0.9, T, walk=0.6, push=0.6, strain=1, flip=True)
        ctx.set_source_rgba(0.9, 0.85, 0.7, 1); ctx.set_line_width(6); ctx.move_to(170, 1205); ctx.line_to(560, 1205); ctx.stroke()
        weight_block(ctx, 760, 1060, 360, 200, "x1.141", a=ap(t, e[6]))
        ctx.restore()
        counter(ctx, t, e[6], 0, 1141, 640, GOLD, size=170, prefix="x", dur=1.2)
        pill(ctx, 540, 1370, "SU PROPIO PESO", a=ap(t, e[7]))
    elif t < e[14]:
        ctx.save(); cam(ctx, t - e[8], e[14] - e[8], 1.0, 1.06, cy=1000)
        sky(ctx, (120, 180, 230), (230, 230, 220), mid=(180, 210, 230)); halftone(ctx, a=0.1, cell=13)
        ctx.set_source_rgba(0.4, 0.4, 0.44, 1); ctx.rectangle(0, 1200, W, 300); ctx.fill()
        person_icon(ctx, 120, 1200, 0.9, (40, 40, 60))
        for i in range(6):
            k = ap(t, e[11] + 0.12 * i)
            if k > 0: bus_icon(ctx, 160 + (i % 3) * 275, 1200 - (i // 3) * 90, 260, a=k, col=(220, 60, 50))
        ctx.restore()
        kg_tag(ctx, 540, 640, "PERSONA DE 70 KG", a=ap(t, e[9]))
        bigtext(ctx, t, e[11], "= 6 AUTOBUSES", 800, GOLD, size=100)
        pill(ctx, 540, 1370, "DE DOS PISOS, LLENOS", a=ap(t, e[12]))
    elif t < e[16]:
        studio(ctx, (80, 60, 30))
        dung_beetle(ctx, 540, 1150, 1.4, T, walk=0.2)
        qmarks(ctx, t, e[14], T, pts=((160, 800), (860, 760)))
        pill(ctx, 540, 1370, "¿PARA QUÉ TANTA FUERZA?", a=ap(t, e[14]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[16], e[22] - e[16], 1.0, 1.15, cy=1050)
        tunnel_bg(ctx, T)
        push = 0.5 + 0.5 * math.sin(T * 3)
        dung_beetle(ctx, 330 + 20 * push, 1180, 0.85, T, walk=0.3, push=0.8, strain=0.6)
        dung_beetle(ctx, 760 - 20 * push, 1180, 0.85, T, walk=0.3, push=0.8, strain=0.6, flip=True, pal=dict(BEETLE, shell=(60, 36, 30), shell_hi=(140, 90, 70)))
        ctx.restore()
        pill(ctx, 540, 620, "PELEAN EN TÚNELES", **EARTH, a=ap(t, e[17]))
        pill(ctx, 540, 1370, "CUERNO CONTRA CUERNO", a=ap(t, e[20]))
    elif t < e[25]:
        ctx.save(); cam(ctx, t - e[22], e[25] - e[22], 1.1, 1.25, cy=1050)
        tunnel_bg(ctx, T)
        k = ap(t, e[22], 1.2)
        dung_beetle(ctx, 300 + 200 * k, 1180, 0.85, T, walk=0.8, push=0.8, strain=0.4)
        dung_beetle(ctx, 760 + 260 * k, 1180 - 80 * k, 0.85, T, walk=0.5, flip=True, pal=dict(BEETLE, shell=(60, 36, 30), shell_hi=(140, 90, 70)))
        ctx.restore()
        trophy_icon(ctx, 540, 640, 1.3 * pp(t, e[23]), a=ap(t, e[23]))
        pill(ctx, 540, 1370, "EL MÁS FUERTE GANA", a=ap(t, e[22]))
    else:
        ctx.save(); cam(ctx, t - e[25], dur - e[25], 1.0, 1.15, cy=1000)
        leafy_macro(ctx, T, col=(30, 60, 40)); ctx.set_source_rgba(0, 0, 0, 0.4); ctx.paint()
        dung_beetle(ctx, 540, 1150, 1.0, T, walk=0, a=1 - ap(t, e[27]))
        moss_mite(ctx, 540, 1100, 0.6, T, a=ap(t, e[27]), pal=dict(MITE, body=(10, 10, 10), body_hi=(30, 30, 30), leg=(10, 10, 10), hair=(10, 10, 10), claw=(20, 20, 20)))
        ctx.restore()
        pill(ctx, 540, 640, "EL INSECTO MÁS FUERTE", a=win(t, e[25], e[27] - 0.3))
        big_number(ctx, t, e[27], "#1", GOLD, y=640, size=200)
        pill(ctx, 540, 1370, "NI SIQUIERA ES UN INSECTO", **WARN, a=ap(t, e[28]))
    chapter_bar(ctx, t, 3, 5)

# ------------------------------------------------------------------ #1 ácaro del musgo
def scene_acaro(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.15, 1.0, cy=1000)
        leafy_macro(ctx, T); moss_ground(ctx, 1170, T)
        moss_mite(ctx, 540, 1160, 1.4, T, walk=0.6)
        ctx.restore()
        big_number(ctx, t, e[0], "#1", GOLD, y=620, size=200)
        pill(ctx, 540, 1370, "ÁCARO DEL MUSGO", a=ap(t, e[1]))
    elif t < e[6]:
        ctx.save(); cam(ctx, t - e[3], e[6] - e[3], 1.0, 1.1, cy=900)
        studio(ctx, (70, 40, 90))
        pin(ctx, 540, 760, 2.4 * pp(t, e[4]), a=ap(t, e[4]))
        moss_mite(ctx, 540, 640, 0.42, T, walk=0.4)
        ctx.restore()
        bigtext(ctx, t, e[3], "1 MM", 1180, GOLD, size=130)
        pill(ctx, 540, 1370, "COMO LA CABEZA DE UN ALFILER", a=ap(t, e[5]))
    elif t < e[10]:
        studio(ctx, (40, 60, 110))
        scientist_duo(ctx, T)
        bigtext(ctx, t, e[6], "2007", 640, GOLD, size=170)
        pill(ctx, 540, 1370, "MIDIERON SUS GARRAS", **COLD, a=ap(t, e[8]))
    elif t < e[13]:
        ctx.save(); cam(ctx, t - e[10], e[13] - e[10], 1.0, 1.08, cy=1000)
        studio(ctx, (100, 40, 40))
        moss_mite(ctx, 540, 1240, 1.2, T, walk=0.0, grip=ap(t, e[10]))
        ctx.set_source_rgba(0.9, 0.9, 0.9, 1); ctx.set_line_width(5); ctx.move_to(540, 1000); ctx.line_to(540, 900); ctx.stroke()
        ctx.restore()
        counter(ctx, t, e[11], 0, 1180, 640, GOLD, size=190, prefix="x", dur=1.2)
        pill(ctx, 540, 1370, "SU PROPIO PESO", **WARN, a=ap(t, e[12]))
    elif t < e[17]:
        studio(ctx, (40, 80, 90))
        bar_w = 760
        rows = (("ESPERADO", 0.2, (150, 170, 190)), ("REAL", 1.0, GOLD))
        for i, (lab, v, col) in enumerate(rows):
            y = 760 + i * 200; k = ap(t, e[13] + 0.4 * i, 0.8)
            font(ctx, 44, True); ctx.set_source_rgba(1, 1, 1, ap(t, e[13])); ctx.move_to(160, y - 20); ctx.show_text(lab)
            ctx.set_source_rgba(0, 0, 0, 0.35); rrect(ctx, 160, y, bar_w, 90, 16); ctx.fill()
            if k > 0: ctx.set_source_rgba(*rgb(col)); rrect(ctx, 160, y, max(20, bar_w * v * k), 90, 16); ctx.fill()
        bigtext(ctx, t, e[13], "x5", 620, GOLD, size=150)
        moss_mite(ctx, 840, 1260, 0.4, T, walk=0.5)
        pill(ctx, 540, 1370, "MÁS DE LO ESPERADO", a=ap(t, e[14]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[17], e[22] - e[17], 1.0, 1.05, cy=1000)
        studio(ctx, (110, 70, 40))
        person(ctx, 540, 1340, 0.9, T, badge="TÚ")
        mini_elephants(ctx, t, e[21], 10, 760)
        ctx.restore()
        kg_tag(ctx, 540, 620, "+80 TONELADAS", a=ap(t, e[20]))
        pill(ctx, 540, 1370, "= +10 ELEFANTES", a=ap(t, e[21]))
    else:
        ctx.save(); cam(ctx, t - e[22], dur - e[22], 1.0, 1.2, cy=1000)
        leafy_macro(ctx, T); moss_ground(ctx, 1170, T)
        moss_mite(ctx, 540, 1160, 1.3, T, walk=0.3, grip=0.5 + 0.5 * math.sin(T * 3))
        ctx.restore()
        trophy_icon(ctx, 540, 640, 1.5 * pp(t, e[24]), a=ap(t, e[24]))
        pill(ctx, 540, 1370, "EL MÁS FUERTE PARA SU TAMAÑO", a=ap(t, e[24]))
    chapter_bar(ctx, t, 4, 5)

def build(EV):
    import json, os
    TL = json.load(open(os.path.join(os.path.dirname(__file__), "timeline.json")))
    D = {s["name"]: s["dur"] for s in TL["scenes"]}
    mk = lambda f, n: (lambda ctx, t, T, st: f(ctx, t, T, st, EV[n], D[n]))
    nob = BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1)
    return [
        ("hook", nob, mk(scene_hook, "hook")),
        ("elefante", nob, mk(scene_elefante, "elefante")),
        ("cocodrilo", nob, mk(scene_cocodrilo, "cocodrilo")),
        ("hormiga", nob, mk(scene_hormiga, "hormiga")),
        ("escarabajo", nob, mk(scene_escarabajo, "escarabajo")),
        ("acaro", nob, mk(scene_acaro, "acaro")),
        ("outro", BG((80, 40, 20), (20, 10, 6), (255, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
