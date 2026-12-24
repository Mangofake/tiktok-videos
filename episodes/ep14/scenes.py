"""Episode 14 (ilustrado): Historia real, el tití león dorado (200 -> 4800, vacuna contra la fiebre amarilla)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (250, 200, 60)
RED = (230, 70, 60)
GREEN = (90, 200, 110)

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def pp(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def cam(ctx, t, dur, z0=1.0, z1=1.06, cx=W / 2, cy=900):
    """Slow push-in for the whole shot."""
    z = lerp(z0, z1, ease(t / max(dur, 0.1)))
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def counter(ctx, t, t0, a, b, y, col, size=170, dur=1.2, suffix="", alpha=1.0):
    if t < t0 or alpha <= 0: return
    v = lerp(a, b, eout((t - t0) / dur)); txt = f"{int(round(v)):,}".replace(",", ".") + suffix
    k = ap(t, t0, 0.15) * alpha; s = pp(t, t0)
    ctx.save(); ctx.translate(W / 2, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    font(ctx, size, True)
    ctx.set_source_rgba(0, 0, 0, 0.45 * k); ctx.move_to(-tw(ctx, txt) / 2 + 6, size * 0.35 + 8); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, k)); ctx.move_to(-tw(ctx, txt) / 2, size * 0.35); ctx.show_text(txt)
    ctx.restore()

def hands(ctx, x, y, s, skin=(236, 190, 150), a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    for sx in (-1, 1):
        ctx.set_source_rgba(*rgb(skin, a)); ctx.move_to(sx * 10, 40)
        ctx.curve_to(sx * 220, 60, sx * 260, -40, sx * 200, -70); ctx.curve_to(sx * 150, -20, sx * 60, -10, sx * 10, -10); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*rgb(mul(skin, 0.8), a)); ctx.set_line_width(4)
        for k in range(3): ctx.move_to(sx * (120 + k * 30), -40 + k * 6); ctx.line_to(sx * (150 + k * 30), -10 + k * 6); ctx.stroke()
    ctx.restore()

def south_america(ctx, x, y, s, a=1.0):
    pts = [(0, -300), (80, -280), (160, -200), (230, -120), (220, -40), (160, 40), (110, 120), (60, 220), (20, 330), (-10, 360),
           (-30, 300), (-40, 200), (-70, 100), (-130, 20), (-150, -80), (-120, -200), (-60, -260)]
    ctx.save(); ctx.translate(x, y); ctx.scale(max(s, 1e-3), max(s, 1e-3))
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path(); ctx.set_source_rgba(0.35, 0.7, 0.35, a); ctx.fill_preserve()
    ctx.set_source_rgba(0.15, 0.4, 0.2, a); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source_rgba(0.2, 0.55, 0.25, 0.9 * a)
    for (bx, by) in ((150, -40), (130, 10), (110, 60), (160, -90)): ctx.arc(bx, by, 26, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def sapling(ctx, x, y, h, T, a=1.0):
    if h <= 0.02: return
    ctx.set_source_rgba(0.45, 0.3, 0.18, a); ctx.set_line_width(10 * h); ctx.move_to(x, y); ctx.line_to(x, y - 120 * h); ctx.stroke()
    for k in range(5):
        leaf(ctx, x, y - 120 * h + k * 10, 70 * h, -math.pi / 2 + (k - 2) * 0.6 + 0.05 * math.sin(T * 2 + k), (60, 160, 70), a=a)

def tamarin_family(ctx, T, y=980, n=3, s=0.55, x0=260, dx=280, sick=0.0):
    branch(ctx, -20, y + 10, W + 20, y - 20)
    for k in range(n): tamarin(ctx, x0 + k * dx, y - 2 - k * 10, s * (1.0 if k != 1 else 0.85), T + k * 0.7, look=math.sin(T + k), sick=sick)

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e, dur):
    ctx.save(); cam(ctx, t, dur, 1.0, 1.08)
    jungle(ctx, T, "sunset")
    branch(ctx, 60, 1060, 1020, 1010)
    tamarin(ctx, 540, 1040, 1.25, T, look=math.sin(T * 0.8), mouth_open=0.0)
    ctx.restore()
    counter(ctx, t, e[1], 0, 200, 520, (255, 255, 255), alpha=1 - ap(t, e[2]))
    counter(ctx, t, e[2], 200, 5000, 520, GOLD, dur=1.4, alpha=1 - ap(t, e[5] - 0.1))
    if t > e[5]:
        syringe(ctx, 540, 540, 1.4 * pp(t, e[5]), -0.25 + 0.05 * math.sin(T * 3), fill=1.0)
    pill(ctx, 540, 1300, "HISTORIA REAL", a=ap(t, e[6]))

# ------------------------------------------------------------------ quien
def scene_quien(ctx, t, T, st, e, dur):
    if t < e[8]:
        ctx.save(); cam(ctx, t, e[8], 1.0, 1.12, cy=1000)
        jungle(ctx, T, "day")
        if t < e[4]:
            if t > e[3]: hands(ctx, 540, 1150, 1.3 * pp(t, e[3]))
            tamarin(ctx, 540, 1090, 1.35, T, look=math.sin(T))
            ctx.restore()
            pill(ctx, 540, 1330, "NARANJA BRILLANTE", a=ap(t, e[1]) * (1 - ap(t, e[2])))
            pill(ctx, 540, 1330, "MELENA DE LEÓN", a=ap(t, e[2]) * (1 - ap(t, e[3])))
            pill(ctx, 540, 1330, "CABE EN TUS MANOS", a=ap(t, e[3]))
        else:
            calling = t > e[5]
            tamarin_family(ctx, T, y=1010, n=3, s=0.62)
            ctx.restore()
            if calling:
                sound_waves(ctx, 640, 690, 1.3, T, a=ap(t, e[5]))
                sound_waves(ctx, 440, 690, 1.3, T + 0.5, a=ap(t, e[5]))
            pill(ctx, 540, 600, "VIVE EN FAMILIAS", a=ap(t, e[4]) * (1 - ap(t, e[6])))
            pill(ctx, 540, 600, "«AQUÍ ESTOY»", a=ap(t, e[7]))
    else:
        studio(ctx, (30, 70, 190))
        south_america(ctx, 540, 900, 1.25 * pp(t, e[8]))
        pa = ap(t, e[10])
        if pa > 0:
            ctx.save(); ctx.translate(540 + 175 * 1.25, 900 - 20 * 1.25)
            ctx.scale(pp(t, e[10]), pp(t, e[10]))
            ctx.move_to(0, 0); ctx.curve_to(-40, -50, -40, -100, 0, -100); ctx.curve_to(40, -100, 40, -50, 0, 0); ctx.close_path()
            ctx.set_source_rgba(*rgb(RED, pa)); ctx.fill(); ctx.set_source_rgba(1, 1, 1, pa); ctx.arc(0, -70, 14, 0, 2 * math.pi); ctx.fill()
            ctx.restore()
        pill(ctx, 540, 520, "BOSQUE ATLÁNTICO", a=ap(t, e[10]))
        pill(ctx, 540, 1340, "RÍO DE JANEIRO · BRASIL", a=ap(t, e[12]))
        if t > e[13]:
            k = ap(t, e[13], 1.2)
            ctx.set_source_rgba(0.4, 0.3, 0.2, 0.55 * k)
            ctx.save(); ctx.translate(540, 900); ctx.scale(1.25, 1.25)
            for (bx, by) in ((150, -40), (130, 10), (110, 60), (160, -90)): ctx.arc(bx, by, 26 + 6 * k, 0, 2 * math.pi); ctx.fill()
            ctx.restore()

# ------------------------------------------------------------------ caida
def scene_caida(ctx, t, T, st, e, dur):
    ctx.save(); cam(ctx, t, dur, 1.06, 1.0)
    if t < e[6]:
        jungle(ctx, T, "dusk")
        lost = ap(t, e[0], 1.0)
        ctx.set_source_rgba(0.85, 0.55, 0.35, 0.75 * lost); ctx.rectangle(0, 1200, W, 400); ctx.fill()
        for k in range(6): stump(ctx, 90 + k * 180, 1330 + 30 * (k % 2), 1.0 * ap(t, e[0] + 0.15 * k))
        if t > e[2]:
            for k in range(3):
                crate(ctx, 260 + k * 280, 1150, 0.9 * pp(t, e[3] + 0.2 * k), label="VENTA", a=ap(t, e[3] + 0.2 * k))
        ctx.restore()
        pill(ctx, 540, 560, "DEFORESTACIÓN", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[0]) * (1 - ap(t, e[3])))
        pill(ctx, 540, 560, "CAPTURADOS COMO MASCOTAS", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[3]))
    else:
        jungle(ctx, T, "night")
        branch(ctx, 300, 1080, 800, 1060); tamarin(ctx, 540, 1065, 0.95, T, sick=0.3)
        ctx.restore()
        counter(ctx, t, e[8], 3000, 200, 540, (255, 255, 255), dur=1.0)
        pill(ctx, 540, 690, "AÑOS 70", a=ap(t, e[6]))
        pill(ctx, 540, 1330, "AL BORDE DE LA EXTINCIÓN", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[10]))

# ------------------------------------------------------------------ rescate
def scene_rescate(ctx, t, T, st, e, dur):
    if t < e[8]:
        studio(ctx, (30, 120, 110))
        person(ctx, 340, 1320, 1.15, T, wave=1.0 if t < e[4] else 0.0)
        tamarin(ctx, 800, 1300, 0.8, T, look=-0.8)
        pill(ctx, 540, 560, "EL PLAN", a=ap(t, e[3]) * (1 - ap(t, e[4])))
        pill(ctx, 540, 560, "1ª RESERVA BIOLÓGICA DE BRASIL", a=ap(t, e[5]))
    elif t < e[12]:
        studio(ctx, (40, 90, 170))
        for k in range(4):
            cx = 160 + k * 255; a = ap(t, e[8] + 0.25 * k)
            crate(ctx, cx, 1290, 0.95 * pp(t, e[8] + 0.25 * k), label="ZOO", a=a)
            if t > e[10]:
                hop = clamp((t - e[10] - 0.2 * k) / 1.0)
                if hop > 0: tamarin(ctx, cx, lerp(1140, 1250, hop) - 160 * math.sin(math.pi * hop), 0.42, T + k)
        counter(ctx, t, e[9], 0, 146, 680, GOLD)
    elif t < e[20]:
        ctx.save(); cam(ctx, t - e[12], dur - e[12], 1.0, 1.06)
        jungle(ctx, T, "day")
        for k in range(8):
            sapling(ctx, 70 + k * 135, 1420 + 20 * (k % 2), 1.4 * ap(t, e[12] + 0.15 * k, 0.8), T)
        if t > e[13]:
            ca = ap(t, e[13], 0.8)
            branch(ctx, -20, 1000, 1100, 980, w=30)
            tamarin(ctx, lerp(-100, 700, clamp((t - e[13]) / 3.0)), 990, 0.6, T)
        ctx.restore()
        pill(ctx, 540, 560, "CORREDORES DE BOSQUE", a=ap(t, e[15]) * (1 - ap(t, e[17])))
        counter(ctx, t, e[18], 0, 400, 640, GREEN, suffix=" ha")
    else:
        jungle(ctx, T, "sunset")
        tamarin_family(ctx, T, y=1020, n=3, s=0.6)
        counter(ctx, t, e[22], 200, 3700, 540, GOLD, alpha=1 - ap(t, e[25]))
        pill(ctx, 540, 1330, "2014", a=ap(t, e[20]) * (1 - ap(t, e[25])))
        if t > e[25]:
            ctx.set_source_rgba(0, 0, 0, 0.55 * ap(t, e[25], 0.8)); ctx.paint()

# ------------------------------------------------------------------ fiebre
def scene_fiebre(ctx, t, T, st, e, dur):
    if t < e[13]:
        jungle(ctx, T, "night")
        r = random.Random(4)
        n = 4 + int(14 * ap(t, e[8], 2.0))
        for k in range(n):
            mx = (r.uniform(0, W) + 80 * math.sin(T * 1.3 + k)) % W; my = r.uniform(500, 1300) + 40 * math.cos(T * 1.7 + k)
            mosquito(ctx, mx, my, r.uniform(0.6, 1.0), T + k)
        if t > e[10]:
            fall = clamp((t - e[10]) / 1.4)
            tamarin(ctx, 540, lerp(900, 1330, fall ** 2), 0.7, T, sick=fall)
        pill(ctx, 540, 560, "FIEBRE AMARILLA", bg=(70, 60, 10), border=GOLD, a=ap(t, e[3]) * (1 - ap(t, e[5])))
        pill(ctx, 540, 560, "+250 PERSONAS · MILES DE MONOS", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[6]) * (1 - ap(t, e[8])))
        pill(ctx, 540, 560, "TRANSMITIDA POR MOSQUITOS", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[8]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[13], e[22] - e[13], 1.0, 1.08, cy=1200)
        jungle(ctx, T, "dusk")
        ctx.set_source_rgba(0.3, 0.2, 0.12, 0.6); ctx.rectangle(0, 1250, W, 400); ctx.fill()
        if t < e[18]:
            tamarin(ctx, 540, 1300, 0.9, T, sick=1.0)
            ctx.restore()
            pill(ctx, 540, 600, "SIN FUERZA PARA TREPAR", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[16]))
        else:
            person(ctx, 300, 1400, 1.0, T)
            branch(ctx, 500, 1000, 1060, 980)
            ctx.restore()
            if t > e[20]:
                font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, ap(t, e[20])); ctx.move_to(720, 900); ctx.show_text("?")
            pill(ctx, 540, 560, "RESERVA PRINCIPAL", a=ap(t, e[19]))
    else:
        studio(ctx, (120, 30, 40))
        for k in range(12):
            gone = k >= 8 and t > e[23]
            tamarin(ctx, 150 + (k % 4) * 260, 1000 + (k // 4) * 170, 0.32, T + k, sick=0.8 if gone else 0.0) if not (gone and ap(t, e[24]) > 0.5) else None
        counter(ctx, t, e[26], 3700, 3700, 600, (255, 255, 255), alpha=1 - ap(t, e[27]))
        counter(ctx, t, e[27], 3700, 2500, 600, RED, dur=1.4)
        pill(ctx, 540, 1400, "MURIÓ CASI 1 DE CADA 3", bg=(60, 20, 20), border=RED, fg=(255, 200, 190), a=ap(t, e[23]))

# ------------------------------------------------------------------ vacuna
def scene_vacuna(ctx, t, T, st, e, dur):
    if t < e[13]:
        studio(ctx, (30, 130, 120))
        person(ctx, 330, 1320, 1.15, T)
        tamarin(ctx, 800, 1300, 0.85, T, look=-1)
        if t > e[3]:
            pos = clamp((t - e[8]) / 0.6) if t > e[8] else 0
            syringe(ctx, lerp(600, 690, pos), lerp(700, 1000, pos), 1.2 * pp(t, e[3]), lerp(-0.3, 0.6, pos), fill=1 - 0.6 * pos)
        pill(ctx, 540, 560, "LO NUNCA ANTES HECHO", a=ap(t, e[1]) * (1 - ap(t, e[3])))
        pill(ctx, 540, 560, "VACUNA HUMANA → MONOS".replace("→", "PARA"), a=ap(t, e[4]) * (1 - ap(t, e[11])))
        pill(ctx, 540, 560, "PRUEBAS: 2021", a=ap(t, e[11]))
    elif t < e[20]:
        jungle(ctx, T, "day")
        branch(ctx, -20, 1040, 1100, 1010)
        tamarin(ctx, 760, 1025, 0.75, T, mouth_open=1.0 if t > e[17] else 0.0)
        if t > e[14]:
            ctx.set_source_rgba(0.2, 0.2, 0.22, 1); rrect(ctx, 150, 1180, 150, 110, 14); ctx.fill()
            ctx.set_source_rgba(0.5, 0.5, 0.55, 1); ctx.arc(225, 1235, 36, 0, 2 * math.pi); ctx.fill()
            sound_waves(ctx, 300, 1235, 1.2, T)
        if t > e[17]: sound_waves(ctx, 840, 880, 1.3, T + 0.3)
        pill(ctx, 540, 560, "¡FUNCIONÓ!", bg=(20, 70, 30), border=GREEN, fg=(190, 255, 190), a=ap(t, e[13]) * (1 - ap(t, e[14])))
        pill(ctx, 540, 560, "«AQUÍ ESTOY»", a=ap(t, e[19]))
    else:
        ctx.save(); cam(ctx, t - e[20], dur - e[20], 1.0, 1.1, cy=1000)
        jungle(ctx, T, "sunset")
        for row in range(3):
            y = 880 + row * 210
            branch(ctx, -20, y + 10, W + 20, y - 15, w=24)
            for k in range(4):
                a = ap(t, e[21] + 0.12 * (row * 4 + k))
                if a > 0: tamarin(ctx, 140 + k * 270 + 60 * (row % 2), y, 0.36, T + row + k)
        if t > e[28]:
            sound_waves(ctx, 540, 640, 1.4, T)
        ctx.restore()
        counter(ctx, t, e[21], 2500, 4800, 520, GOLD, dur=1.6, alpha=1 - ap(t, e[26]))
        pill(ctx, 540, 1375, "2023 · MÁS QUE NUNCA", a=ap(t, e[23]) * (1 - ap(t, e[26])))
        pill(ctx, 540, 1375, "TODAVÍA EN PELIGRO", bg=(70, 60, 10), border=GOLD, a=ap(t, e[26]) * (1 - ap(t, e[29])))
        pill(ctx, 540, 1375, "«AQUÍ ESTOY»", a=ap(t, e[30]))

def build(EV):
    import json, os
    TL = json.load(open(os.path.join(os.path.dirname(__file__), "timeline.json")))
    D = {s["name"]: s["dur"] for s in TL["scenes"]}
    mk = lambda f, n: (lambda ctx, t, T, st: f(ctx, t, T, st, EV[n], D[n]))
    return [
        ("hook", BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1), mk(scene_hook, "hook")),
        ("quien", BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1), mk(scene_quien, "quien")),
        ("caida", BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1), mk(scene_caida, "caida")),
        ("rescate", BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1), mk(scene_rescate, "rescate")),
        ("fiebre", BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1), mk(scene_fiebre, "fiebre")),
        ("vacuna", BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1), mk(scene_vacuna, "vacuna")),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
