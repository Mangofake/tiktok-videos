"""Episode 17 (ilustrado): 5 datos increíbles sobre el pingüino emperador."""
from render_lib import *
from render_lib import _ellipse

GOLD = (250, 200, 60)
RED = (230, 70, 60)
ICE = (150, 210, 255)
GREEN = (90, 200, 110)
WARN = dict(bg=(60, 20, 20), border=RED, fg=(255, 200, 190))
COLD = dict(bg=(16, 40, 70), border=ICE, fg=(200, 235, 255))

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def pp(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)
def win(t, a, b): return ap(t, a) * (1 - ap(t, b)) if b is not None else ap(t, a)

def cam(ctx, t, dur, z0=1.0, z1=1.06, cx=W / 2, cy=900):
    z = lerp(z0, z1, ease(t / max(dur, 0.1)))
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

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

def bubbles(ctx, T, x, y, n=8, a=1.0, seed=2):
    r = random.Random(seed)
    for i in range(n):
        ph = (T * r.uniform(0.4, 0.8) + r.random()) % 1.0
        bubble(ctx, x + r.uniform(-60, 60) + 15 * math.sin(T * 3 + i), y - ph * 500, r.uniform(6, 16), a=a * (1 - ph))

def deep(ctx, T, dark=0.0):
    underwater(ctx, T, col=(int(lerp(20, 6, dark)), int(lerp(90, 22, dark)), int(lerp(150, 50, dark))))
    if dark > 0:
        ctx.set_source_rgba(0, 0.02, 0.06, 0.55 * dark); ctx.paint()

def stopwatch(ctx, x, y, r, k, a=1.0, col=GOLD):
    ctx.set_source_rgba(0.1, 0.12, 0.18, 0.85 * a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(14); ctx.arc(x, y, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(6); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    rrect(ctx, x - 22, y - r - 34, 44, 28, 6); ctx.fill()
    ang = -math.pi / 2 + 2 * math.pi * k
    ctx.set_line_width(8); ctx.move_to(x, y); ctx.line_to(x + (r - 40) * math.cos(ang), y + (r - 40) * math.sin(ang)); ctx.stroke()

def crown(ctx, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(GOLD, a)); ctx.move_to(-60, 0); ctx.line_to(-70, -70); ctx.line_to(-30, -30); ctx.line_to(0, -85)
    ctx.line_to(30, -30); ctx.line_to(70, -70); ctx.line_to(60, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.85, 0.2, 0.25, a); ctx.arc(0, -20, 10, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def bar_row(ctx, y, label, val, vmax, col, k, a=1.0, txt=None):
    if a <= 0: return
    w = 760 * val / vmax * clamp(k)
    font(ctx, 40, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(160, y - 20); ctx.show_text(label)
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); rrect(ctx, 160, y, 760, 80, 14); ctx.fill()
    if w > 4: ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, 160, y, w, 80, 14); ctx.fill()
    if txt and k > 0.6:
        font(ctx, 44, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(180, y + 56); ctx.show_text(txt)

def viewfinder(ctx, a=1.0, T=0.0):
    ctx.set_source_rgba(0.6, 1, 0.6, 0.9 * a); ctx.set_line_width(6)
    for (x, y, dx, dy) in ((120, 470, 1, 1), (960, 470, -1, 1), (120, 1250, 1, -1), (960, 1250, -1, -1)):
        ctx.move_to(x, y + dy * 70); ctx.line_to(x, y); ctx.line_to(x + dx * 70, y); ctx.stroke()
    font(ctx, 28, True); ctx.move_to(150, 520); ctx.show_text("SAT · 2012")
    if int(T * 2) % 2: ctx.arc(930, 510, 10, 0, 2 * math.pi); ctx.fill()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.1, cy=1100)
        antarctica(ctx, T, "day", snow=0.4)
        emperor_penguin(ctx, 520, 1270, 1.55, T, flap=0.9 * ap(t, e[1]) * abs(math.sin(T * 6)), look=-0.3)
        ctx.restore()
        pill(ctx, 540, 1370, "NO VUELA", **WARN, a=ap(t, e[1]))
    elif t < e[5]:
        deep(ctx, T, dark=0.3 * ap(t, e[2], 2))
        empire_state(ctx, 250, 1420, 900, a=0.55, col=(20, 50, 80), win=(120, 170, 220))
        py = lerp(420, 1180, ease((t - e[2]) / (e[5] - e[2])))
        emperor_penguin(ctx, 700, py, 0.8, T, ang=2.3, flap=0.6)
        bubbles(ctx, T, 760, py - 100, n=6)
        pill(ctx, 540, 1370, "MÁS HONDO QUE UN RASCACIELOS", **COLD, a=ap(t, e[3]))
    elif t < e[9]:
        ctx.save(); cam(ctx, t - e[5], e[9] - e[5], 1.0, 1.15, cy=1200)
        antarctica(ctx, T, "dusk", snow=0.3)
        emperor_penguin(ctx, 540, 1290, 1.5, T, egg=1.0, look=0.4)
        ctx.restore()
        font(ctx, 180, True)
        for k, (qx, qy) in enumerate(((240, 700), (860, 650))):
            q = ap(t, e[7] + 0.2 * k)
            if q > 0: ctx.set_source_rgba(1, 1, 1, q); ctx.move_to(qx, qy + 10 * math.sin(T * 3 + k)); ctx.show_text("?")
        pill(ctx, 540, 1370, "SU PAPÁ…", a=ap(t, e[6]))
    else:
        ctx.save(); cam(ctx, t - e[9], dur - e[9], 1.05, 1.0)
        antarctica(ctx, T, "night")
        emperor_penguin(ctx, 540, 1270, 1.3, T, look=-0.2)
        ctx.restore()
        big_number(ctx, t, e[10], "5", GOLD, y=560, size=220)
        pill(ctx, 540, 1370, "DATOS INCREÍBLES", a=ap(t, e[9]))

# ------------------------------------------------------------------ dato1: el más grande
def scene_dato1(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.08, cy=1100)
        antarctica(ctx, T, "day", snow=0.2)
        x = lerp(1200, 560, eout(t / 2.2))
        emperor_penguin(ctx, x, 1280, 1.5, T, flip=True, waddle=1.0 - ap(t, 2.0, 0.5), look=0.2)
        ctx.restore()
        big_number(ctx, t, e[0], "#1", GOLD, y=620, size=160) if t < e[2] else None
        if t > e[2]: crown(ctx, 470, 610 + 6 * math.sin(T * 3), 1.2 * pp(t, e[2]), a=ap(t, e[2]))
        pill(ctx, 540, 1370, "EL PINGÜINO MÁS GRANDE", a=ap(t, e[2]))
    elif t < e[8]:
        studio(ctx, (30, 90, 170))
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(6)
        top = 1270 - 504; ctx.move_to(830, 1270); ctx.line_to(830, 1270 - 504 * ap(t, e[5], 0.8)); ctx.stroke()
        for k in range(7):
            yy = 1270 - k * 84
            if yy >= 1270 - 504 * ap(t, e[5], 0.8): ctx.move_to(810, yy); ctx.line_to(850, yy); ctx.stroke()
        emperor_penguin(ctx, 480, 1270, 1.2, T, look=0.2)
        counter(ctx, t, e[5], 0, 1.2, 560, (255, 255, 255), size=140, dec=2, suffix=" m", alpha=1 - ap(t, e[7]))
        counter(ctx, t, e[7], 0, 40, 560, GOLD, size=150, suffix=" kg")
    elif t < e[12]:
        studio(ctx, (40, 110, 140))
        person_icon(ctx, 330, 1270, 4.3, (50, 60, 80), a=ap(t, e[8]))
        emperor_penguin(ctx, 700, 1270, 1.2, T, flip=True, look=-0.3)
        if t > e[11]:
            yy = 1270 - 504; k = ap(t, e[11])
            ctx.set_source_rgba(*rgb(GOLD, k)); ctx.set_line_width(5); ctx.set_dash([18, 12])
            ctx.move_to(150, yy); ctx.line_to(930, yy); ctx.stroke(); ctx.set_dash([])
        pill(ctx, 540, 1370, "TE LLEGA AL PECHO", a=ap(t, e[11]))
    elif t < e[16]:
        ctx.save(); cam(ctx, t - e[12], e[16] - e[12], 1.0, 1.06, cy=1100)
        antarctica(ctx, T, "day")
        sizes = [0.42, 0.5, 0.58, 0.68, 0.8, 1.15]
        for i, sz in enumerate(sizes):
            k = ap(t, e[12] + 0.15 * i)
            if k > 0: emperor_penguin(ctx, 100 + i * 150 + (30 if i == 5 else 0), 1290, sz * pp(t, e[12] + 0.15 * i), T, phase=i, a=k)
        if t > e[15]: crown(ctx, 880, 1290 - 1.15 * 420 - 50 + 6 * math.sin(T * 3), 0.9 * pp(t, e[15]), a=ap(t, e[15]))
        ctx.restore()
        big_number(ctx, t, e[12], "18", GOLD, y=640, size=200)
        pill(ctx, 540, 820, "ESPECIES DE PINGÜINOS", a=ap(t, e[13]))
        pill(ctx, 540, 1370, "EMPERADOR = EL MÁS GRANDE", a=ap(t, e[15]))
    else:
        antarctica(ctx, T, "night")
        emperor_penguin(ctx, 540, 1280, 1.3, T, look=-1.6 * ap(t, e[16], 0.8))
        sx = lerp(-200, 1300, (t - e[16]) / (dur - e[16]))
        satellite(ctx, sx, 560, 0.7, T, a=ap(t, e[17]))
        pill(ctx, 540, 1370, "¿DESDE EL ESPACIO?", a=ap(t, e[18]))
    chapter_bar(ctx, t, 0, 5)

# ------------------------------------------------------------------ dato2: desde el espacio
def scene_dato2(ctx, t, T, st, e, dur):
    if t < e[4]:
        space_bg(ctx, T)
        earth_south(ctx, 540, 1150, 520 * pp(t, 0.0), T)
        satellite(ctx, 540 + 60 * math.sin(T * 0.6), 620, 0.75, T, beam=ap(t, e[2], 0.6))
        pill(ctx, 540, 1370, "SE VEN DESDE EL ESPACIO", a=ap(t, e[3]))
    elif t < e[12]:
        z = lerp(1.0, 1.6, ease((t - e[10]) / 1.5)) if t > e[10] else 1.0
        ctx.save(); ctx.translate(540, 860); ctx.scale(z, z); ctx.translate(-540, -860)
        g = cairo.LinearGradient(0, 0, W, H); g.add_color_stop_rgba(0, 0.9, 0.94, 0.98); g.add_color_stop_rgba(1, 0.75, 0.82, 0.9)
        ctx.set_source(g); ctx.paint(); halftone(ctx, a=0.08, cell=10, col=(60, 80, 120))
        ctx.set_source_rgba(0.2, 0.4, 0.6, 1); ctx.move_to(0, 1500)
        for xx in range(0, W + 41, 40): ctx.line_to(xx, 1420 + 30 * math.sin(xx * 0.008))
        ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
        st_k = ap(t, e[6], 1.2)
        for (gx, gy, rx, sd) in ((540, 860, 260, 3), (300, 640, 110, 5), (800, 1100, 140, 7)):
            guano_stain(ctx, gx, gy, rx * (0.4 + 0.6 * st_k), rx * 0.6 * (0.4 + 0.6 * st_k), a=0.3 + 0.9 * st_k, seed=sd)
        r = random.Random(9)
        for i in range(160):
            px, py = 540 + r.gauss(0, 120), 860 + r.gauss(0, 70)
            ctx.set_source_rgba(0.1, 0.1, 0.14, 0.9); ctx.arc(px, py, 3, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
        viewfinder(ctx, a=ap(t, e[4]), T=T)
        if t > e[10]:
            k = ap(t, e[11])
            ctx.set_source_rgba(1, 0.3, 0.3, k); ctx.set_line_width(6); rrect(ctx, 300, 640, 480, 420, 10); ctx.stroke()
            sy = 470 + ((t * 500) % 780); ctx.set_source_rgba(0.6, 1, 0.6, 0.5); ctx.set_line_width(4); ctx.move_to(120, sy); ctx.line_to(960, sy); ctx.stroke()
        pill(ctx, 540, 1370, "MANCHAS DE CACA", bg=(70, 45, 20), border=GOLD, a=win(t, e[6], e[9]))
        pill(ctx, 540, 1370, "HIELO COLOR CAFÉ", bg=(70, 45, 20), border=GOLD, a=win(t, e[9], e[11]))
        pill(ctx, 540, 1370, "¡DETECTADO!", **WARN, a=ap(t, e[11]))
    elif t < e[17]:
        studio(ctx, (20, 40, 110))
        person(ctx, 330, 1300, 1.1, T, badge="CIENTÍFICA", wave=1.0 if t > e[16] else 0.0)
        satellite(ctx, 780, 760 + 20 * math.sin(T), 0.8, T)
        big_number(ctx, t, e[12], "2012", GOLD, y=560, size=170)
        pill(ctx, 760, 1000, "1ER CONTEO DESDE EL ESPACIO", a=ap(t, e[15]), size=30)
    elif t < e[20]:
        ctx.save(); cam(ctx, t - e[17], e[20] - e[17], 1.0, 1.1, cy=1200)
        antarctica(ctx, T, "day")
        penguin_huddle(ctx, 540, 1330, T, n_rows=4, per_row=8, s=0.27)
        ctx.restore()
        counter(ctx, t, e[18], 0, 595000, 620, GOLD, size=150, dur=1.6)
        pill(ctx, 540, 780, "PINGÜINOS EMPERADOR", a=ap(t, e[19]))
    elif t < e[23]:
        studio(ctx, (30, 90, 70))
        k = ap(t, e[20], 1.0)
        bar_row(ctx, 720, "ANTES SE CREÍA", 310, 595, (150, 160, 180), k, txt="270–350 MIL")
        bar_row(ctx, 960, "CONTEO 2012", 595, 595, GOLD, ap(t, e[20] + 0.4, 1.0), txt="595 MIL")
        pill(ctx, 540, 1370, "¡CASI EL DOBLE!", **WARN, a=ap(t, e[20]))
    else:
        ctx.save(); cam(ctx, t - e[23], dur - e[23], 1.0, 1.08, cy=1200)
        antarctica(ctx, T, "day", sea=True, y=1000)
        water(ctx, 1260, T, col=(30, 100, 170))
        ctx.set_source_rgba(0.93, 0.96, 1, 1); rrect(ctx, -40, 1180, 620, 120, 20); ctx.fill()
        jump = clamp((t - e[25]) / 1.0)
        if jump <= 0: emperor_penguin(ctx, 430, 1200, 0.9, T, look=0.4)
        else: emperor_penguin(ctx, lerp(430, 760, jump), 1200 - 260 * math.sin(math.pi * jump) + 160 * jump, 0.9, T, ang=lerp(0, 2.2, jump), flap=0.8)
        ctx.restore()
        pill(ctx, 540, 1370, "BAJO EL AGUA…", **COLD, a=ap(t, e[24]))
    chapter_bar(ctx, t, 1, 5)

# ------------------------------------------------------------------ dato3: el buzo
def scene_dato3(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.1)
        deep(ctx, T, dark=0.2)
        py = lerp(500, 1000, ease(t / e[4]))
        emperor_penguin(ctx, 560, py, 1.0, T, ang=2.5, flap=0.7)
        bubbles(ctx, T, 600, py - 120, n=10)
        ctx.restore()
        pill(ctx, 540, 1370, "EL AVE QUE BUCEA MÁS HONDO", **COLD, a=ap(t, e[3]))
    elif t < e[9]:
        g = cairo.LinearGradient(0, 470, 0, 1300); g.add_color_stop_rgba(0, 0.2, 0.55, 0.85); g.add_color_stop_rgba(1, 0.02, 0.05, 0.14)
        ctx.set_source(g); ctx.paint(); halftone(ctx, a=0.14, cell=12)
        ctx.set_source_rgba(0.85, 0.93, 1, 1); ctx.rectangle(0, 440, W, 40); ctx.fill()
        surf, bot = 480, 1250
        dk = ap(t, e[5], 1.4); yy = lerp(surf, bot, dk)
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(4); ctx.set_dash([14, 10]); ctx.move_to(800, surf); ctx.line_to(800, yy); ctx.stroke(); ctx.set_dash([])
        emperor_penguin(ctx, 800, yy + 40, 0.4, T, ang=3.0, flap=0.6)
        if t > e[6]:
            hk = ap(t, e[6], 0.8)
            empire_state(ctx, 330, bot, (bot - surf) * 443 / 564 * hk, col=(30, 40, 60), win=(200, 210, 120))
            font(ctx, 34, True); ctx.set_source_rgba(1, 1, 1, ap(t, e[8])); ctx.move_to(200, bot - (bot - surf) * 443 / 564 - 30); ctx.show_text("443 m")
        counter(ctx, t, e[5], 0, 564, 640, GOLD, size=130, suffix=" m", alpha=1.0)
        pill(ctx, 540, 1370, "EMPIRE STATE: 443 m", a=ap(t, e[8]), size=32)
    elif t < e[14]:
        deep(ctx, T, dark=0.85)
        ctx.save(); cam(ctx, t - e[9], e[14] - e[9], 1.0, 1.12)
        emperor_penguin(ctx, 600 + 30 * math.sin(T), 1000, 0.9, T, ang=1.57, flap=0.4)
        ctx.restore()
        if t > e[11]:
            k = ap(t, e[11]); sq = 1 - 0.06 * abs(math.sin(T * 4))
            ctx.set_source_rgba(*rgb(ICE, k)); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(8):
                ang = i / 8 * 2 * math.pi; r0, r1 = 470 * sq, 360 * sq
                cx, cy = 560, 880
                ctx.move_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)); ctx.stroke()
        pill(ctx, 540, 1370, "CASI OSCURO", **COLD, a=win(t, e[10], e[12]))
        pill(ctx, 540, 1370, "PRESIÓN: +50 VECES", **WARN, a=ap(t, e[12]))
    elif t < e[19]:
        deep(ctx, T, dark=0.4)
        emperor_penguin(ctx, 300 + 300 * ((t - e[14]) / (e[19] - e[14])), 1180, 0.65, T, ang=1.57, flap=0.4)
        k = clamp((t - e[16]) / 1.3) if t > e[16] else 0
        stopwatch(ctx, 540, 760, 220, 32 / 60 * k, a=ap(t, e[14]))
        counter(ctx, t, e[16], 0, 32, 790, (255, 255, 255), size=110, dur=1.3, suffix=" min")
        pill(ctx, 540, 1370, "MEDIA HORA SIN RESPIRAR", a=ap(t, e[17]))
    else:
        ctx.save(); cam(ctx, t - e[19], dur - e[19], 1.0, 1.1, cy=1200)
        antarctica(ctx, T, "storm", snow=0.8, wind=0.4)
        emperor_penguin(ctx, 540, 1290, 1.3, T, egg=ap(t, e[19], 0.8), look=0.3)
        ctx.restore()
        pill(ctx, 540, 1370, "TODAVÍA MÁS DURO", **WARN, a=ap(t, e[20]))
    chapter_bar(ctx, t, 2, 5)

# ------------------------------------------------------------------ dato4: el abrazo
def scene_dato4(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.1, cy=1150)
        antarctica(ctx, T, "night", snow=0.4)
        emperor_penguin(ctx, 420, 1300, 1.2, T, look=0.3)
        penguin_chick(ctx, 700, 1300, 1.0 * pp(t, e[1]), T, a=ap(t, e[1]), flip=True)
        ctx.restore()
        pill(ctx, 540, 1370, "INVIERNO ANTÁRTICO", **COLD, a=ap(t, e[3]))
    elif t < e[10]:
        windy = ap(t, e[7], 0.8)
        antarctica(ctx, T, "storm", snow=1.0, wind=0.3 + 0.7 * windy)
        for i, x in enumerate((230, 480, 730)):
            emperor_penguin(ctx, x, 1300, 0.8, T, phase=i, ang=-0.12 * windy, flip=True)
        if t < e[7]:
            thermometer(ctx, 960, 1000, 380, 1 - ap(t, e[5], 1.0), col=(120, 190, 255))
            counter(ctx, t, e[5], 0, -50, 640, ICE, size=150, suffix=" °C")
        else:
            counter(ctx, t, e[9], 0, 200, 640, (255, 255, 255), size=150, suffix=" km/h")
            pill(ctx, 540, 1370, "VIENTOS HURACANADOS", **WARN, a=ap(t, e[9]))
    elif t < e[16]:
        ctx.save(); cam(ctx, t - e[10], e[16] - e[10], 1.0, 1.12, cy=1150)
        antarctica(ctx, T, "storm", snow=0.8, wind=0.4)
        rows = 2 + int(3 * ap(t, e[11], 1.5))
        penguin_huddle(ctx, 540, 1330, T, n_rows=rows, per_row=7 + rows // 2, s=0.3, spread=135 - 8 * rows)
        ctx.restore()
        pill(ctx, 540, 640, "MILES JUNTOS", a=win(t, e[11], e[14]))
        pill(ctx, 540, 640, "10 POR METRO CUADRADO", a=ap(t, e[14]))
    elif t < e[19]:
        studio(ctx, (110, 50, 40))
        k = ap(t, e[16] + 0.3, 1.0)
        bar_row(ctx, 760, "SOLO", 100, 100, RED, k, txt="100 %")
        bar_row(ctx, 1000, "EN GRUPO", 50, 100, GREEN, ap(t, e[17], 1.0), txt="50 %")
        pill(ctx, 540, 600, "CALOR QUE PIERDEN", **WARN, a=ap(t, e[16]))
        pill(ctx, 540, 1370, "AHORRAN LA MITAD", bg=(20, 70, 30), border=GREEN, fg=(190, 255, 190), a=ap(t, e[17]))
    elif t < e[24]:
        ctx.save(); cam(ctx, t - e[19], e[24] - e[19], 1.0, 1.08, cy=1150)
        antarctica(ctx, T, "night", snow=0.6)
        penguin_huddle(ctx, 540, 1330, T, n_rows=5, per_row=8, s=0.3, spread=100, warm=ap(t, e[19], 1.0))
        ctx.restore()
        thermometer(ctx, 900, 1000, 380, ap(t, e[21], 1.2), col=(255, 110, 70))
        counter(ctx, t, e[21], -50, 35, 600, (255, 150, 80), size=160, dur=1.3, suffix=" °C")
        pill(ctx, 540, 1370, "¡EN LA ANTÁRTIDA!", **WARN, a=ap(t, e[23]))
    else:
        antarctica(ctx, T, "night")
        ctx.set_source_rgba(0, 0, 0, 0.55); ctx.paint()
        glow(ctx, 540, 1100, 340, (255, 230, 160), 0.5)
        penguin_egg(ctx, 540, 1120, 1.2 * pp(t, e[24]), a=ap(t, e[24]))
        big_number(ctx, t, e[25], "DATO 5", GOLD, y=680, size=150)
        pill(ctx, 540, 1370, "EL MÁS LOCO", **WARN, a=ap(t, e[27]))
    chapter_bar(ctx, t, 3, 5)

# ------------------------------------------------------------------ dato5: el súper papá
def scene_dato5(ctx, t, T, st, e, dur):
    if t < e[4]:
        ctx.save(); cam(ctx, t, e[4], 1.0, 1.12, cy=1200)
        antarctica(ctx, T, "dusk", snow=0.3)
        emperor_penguin(ctx, 540, 1300, 1.5, T, egg=1.0, look=0.3)
        ctx.restore()
        pill(ctx, 540, 1370, "EL PAPÁ CUIDA EL HUEVO", a=ap(t, e[3]))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[4], e[8] - e[4], 1.0, 1.05, cy=1200)
        antarctica(ctx, T, "dusk", snow=0.3)
        emperor_penguin(ctx, 330, 1300, 1.1, T, look=0.4)
        mx = 680 + (0 if t < e[6] else 700 * ease((t - e[6]) / 2.0))
        emperor_penguin(ctx, mx, 1300, 1.0, T, waddle=1.0 if t > e[6] else 0.0, phase=1.0)
        if t > e[5] and t < e[6] + 0.3: penguin_egg(ctx, 520, 1270, 0.5 * pp(t, e[5]), a=ap(t, e[5]))
        elif t >= e[6] + 0.3: penguin_egg(ctx, 420, 1270, 0.45)
        ctx.restore()
        pill(ctx, 540, 640, "LA MAMÁ: UN SOLO HUEVO", a=win(t, e[5], e[6]))
        pill(ctx, 540, 640, "SE VA AL MAR A COMER", **COLD, a=ap(t, e[6]))
    elif t < e[11]:
        antarctica(ctx, T, "day", sea=True, y=900)
        k = ap(t, e[8], 2.5)
        ctx.set_source_rgba(0.3, 0.3, 0.4, 0.8); ctx.set_line_width(8); ctx.set_dash([20, 16])
        ctx.move_to(160, 1350); ctx.curve_to(400, 1100, 600, 1250, lerp(160, 900, k), lerp(1350, 940, k)); ctx.stroke(); ctx.set_dash([])
        emperor_penguin(ctx, lerp(160, 900, k), lerp(1350, 940, k), lerp(0.5, 0.25, k), T, waddle=1.0)
        counter(ctx, t, e[9], 0, 120, 620, GOLD, size=150, suffix=" km")
        pill(ctx, 540, 1370, "CAMINANDO SOBRE EL HIELO", a=ap(t, e[8]))
    elif t < e[18]:
        ctx.save()
        z = lerp(1.0, 1.3, ease((t - e[11]) / 2.5)); ctx.translate(560, 1280); ctx.scale(z, z); ctx.translate(-560, -1280)
        antarctica(ctx, T, "storm", snow=0.6, wind=0.3)
        emperor_penguin(ctx, 520, 1300, 1.0, T, egg=1.0, look=0.5)
        ctx.restore()
        pill(ctx, 540, 1370, "SOBRE SUS PATAS", a=win(t, e[13], e[14]))
        pill(ctx, 540, 1370, "BAJO UN PLIEGUE DE PIEL", a=ap(t, e[14]))
        counter(ctx, t, e[16], 0, 65, 560, GOLD, size=140, suffix=" días")
    elif t < e[24]:
        antarctica(ctx, T, "night", snow=0.9, wind=0.5)
        th = ap(t, e[21], 2.0)
        emperor_penguin(ctx, 540, 1300, 1.3, T, egg=1.0, thin=th, look=-0.2)
        if t < e[21]:
            counter(ctx, t, e[19], 0, 4, 620, (255, 255, 255), size=160, dur=0.8, suffix=" meses")
            pill(ctx, 540, 1370, "SIN COMER NADA", **WARN, a=ap(t, e[20]))
        else:
            counter(ctx, t, e[22], 0, 45, 620, RED, size=160, dur=1.0, prefix="−", suffix=" %")
            pill(ctx, 540, 1370, "CASI LA MITAD DE SU PESO", **WARN, a=ap(t, e[22]))
    elif t < e[32]:
        ctx.save(); cam(ctx, t - e[24], e[32] - e[24], 1.0, 1.1, cy=1200)
        antarctica(ctx, T, "dusk", snow=0.2)
        emperor_penguin(ctx, 380, 1300, 1.25, T, look=0.6 if t > e[27] else 0.2, beak_open=1.0 if (t > e[29] and math.sin(T * 6) > 0) else 0.0)
        if t < e[25]:
            penguin_egg(ctx, 700, 1250, 0.6, crack=ap(t, e[24], 0.8))
        else:
            penguin_chick(ctx, 720, 1300, 1.0 * pp(t, e[25]), T, flip=True, beg=1.0 if t > e[27] else 0.3)
        ctx.restore()
        if t > e[29]:
            for k in range(3):
                ph = (T * 1.2 + k / 3) % 1.0
                drop(ctx, lerp(600, 680, ph), lerp(910, 980, ph), 0.45, (250, 245, 230), a=(1 - ph))
        pill(ctx, 540, 640, "¿Y LA MAMÁ?", a=win(t, e[25], e[27]))
        pill(ctx, 540, 640, "«LECHE» DE PAPÁ", a=ap(t, e[29]))
    else:
        ctx.save(); cam(ctx, t - e[32], dur - e[32], 1.0, 1.08, cy=1200)
        antarctica(ctx, T, "dusk")
        emperor_penguin(ctx, 420, 1300, 1.3, T, look=0.6, thin=0.6)
        penguin_chick(ctx, 700, 1300, 1.0, T, flip=True, beg=0.6)
        ctx.restore()
        heart(ctx, 560, 760 + 8 * math.sin(T * 3), 1.2 * pp(t, e[34]), (240, 80, 100), a=ap(t, e[34]))
        pill(ctx, 540, 1370, "UN SÚPER PAPÁ", a=ap(t, e[32]))
    chapter_bar(ctx, t, 4, 5)

def build(EV):
    import json, os
    TL = json.load(open(os.path.join(os.path.dirname(__file__), "timeline.json")))
    D = {s["name"]: s["dur"] for s in TL["scenes"]}
    mk = lambda f, n: (lambda ctx, t, T, st: f(ctx, t, T, st, EV[n], D[n]))
    nob = BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1)
    return [
        ("hook", nob, mk(scene_hook, "hook")),
        ("dato1", nob, mk(scene_dato1, "dato1")),
        ("dato2", nob, mk(scene_dato2, "dato2")),
        ("dato3", nob, mk(scene_dato3, "dato3")),
        ("dato4", nob, mk(scene_dato4, "dato4")),
        ("dato5", nob, mk(scene_dato5, "dato5")),
        ("outro", BG((30, 44, 70), (8, 12, 22), (150, 200, 255), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
