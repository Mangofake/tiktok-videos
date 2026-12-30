"""Episode 26 (ilustrado): Top 5 los récords más locos del sueño animal
(murciélago marrón, elefante africano, cachalote, pingüino barbijo, ave fragata)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (250, 200, 60)
RED = (230, 70, 60)
SEA = (150, 210, 255)
NIGHTB = (110, 150, 255)
WARN = dict(bg=(60, 20, 20), border=RED, fg=(255, 200, 190))
COLD = dict(bg=(16, 40, 70), border=SEA, fg=(200, 235, 255))
DREAM = dict(bg=(24, 24, 70), border=NIGHTB, fg=(210, 220, 255))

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

def qmarks(ctx, t, t0, T, pts=((240, 700), (860, 650))):
    font(ctx, 180, True)
    for k, (qx, qy) in enumerate(pts):
        q = ap(t, t0 + 0.2 * k)
        if q > 0: ctx.set_source_rgba(1, 1, 1, q); ctx.move_to(qx, qy + 10 * math.sin(T * 3 + k)); ctx.show_text("?")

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

def pointer(ctx, x0, y0, x1, y1, k, a=1.0, col=GOLD):
    if k <= 0: return
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(x0, y0); ctx.line_to(xe, ye); ctx.stroke()
    an = math.atan2(ye - y0, xe - x0)
    ctx.move_to(xe + 10 * math.cos(an), ye + 10 * math.sin(an)); ctx.line_to(xe - 30 * math.cos(an - 0.5), ye - 30 * math.sin(an - 0.5)); ctx.line_to(xe - 30 * math.cos(an + 0.5), ye - 30 * math.sin(an + 0.5)); ctx.close_path(); ctx.fill()

# ------------------------------------------------------------------ backdrops
def night_sky(ctx, T, mood="night", moon=True, stars_n=80):
    th = dict(night=((6, 10, 34), (40, 50, 100), (16, 24, 60)), dusk=((50, 40, 100), (250, 150, 90), (200, 100, 110)),
              sunset=((60, 70, 150), (255, 190, 110), (240, 120, 100)), day=((90, 160, 230), (230, 236, 230), (160, 200, 235)))[mood]
    sky(ctx, th[0], th[1], mid=th[2])
    if mood == "night":
        r = random.Random(3)
        for i in range(stars_n):
            ctx.set_source_rgba(1, 1, 1, 0.4 + 0.3 * math.sin(T * 2 + i)); ctx.arc(r.uniform(0, W), r.uniform(0, 1100), r.uniform(1, 2.6), 0, 2 * math.pi); ctx.fill()
        if moon: sun(ctx, 820, 520, 70, col=(240, 240, 220))
    elif mood in ("dusk", "sunset"): sun(ctx, 760, 1000, 130, col=(255, 200, 110))
    else: sun(ctx, 820, 520, 90, col=(255, 230, 140))
    halftone(ctx, a=0.08, cell=14)

def cave(ctx, T, glow_a=0.0):
    """Dark cave: rocky ceiling band at the top (roost line ~ y=470), stalactites, faint light from the mouth."""
    sky(ctx, (24, 20, 26), (10, 8, 14), mid=(40, 32, 38))
    if glow_a: glow(ctx, 900, 1300, 600, (120, 140, 200), glow_a)
    ctx.set_source_rgba(0.2, 0.16, 0.18, 1)
    ctx.move_to(0, 0); ctx.line_to(W, 0); ctx.line_to(W, 430)
    for x in range(W, -1, -60): ctx.line_to(x, 440 + 30 * math.sin(x / 70) + 10 * math.sin(x / 23))
    ctx.close_path(); ctx.fill()
    r = random.Random(5)
    for i in range(9):
        x = r.uniform(30, W - 30); L = r.uniform(60, 160)
        ctx.move_to(x - 22, 450); ctx.line_to(x + 22, 450); ctx.line_to(x + 3, 450 + L); ctx.close_path(); ctx.fill()
    for k in range(6): bush(ctx, -60 + k * 230, 1520, 200, (40, 34, 40), seed=40 + k)
    halftone(ctx, a=0.18, cell=11)

def ocean_night(ctx, T, mood="night", horizon=1120):
    night_sky(ctx, T, mood)
    g = cairo.LinearGradient(0, horizon, 0, H); g.add_color_stop_rgba(0, 0.1, 0.18, 0.35); g.add_color_stop_rgba(1, 0.02, 0.05, 0.12)
    if mood in ("dusk", "sunset"): g = cairo.LinearGradient(0, horizon, 0, H); g.add_color_stop_rgba(0, 0.55, 0.36, 0.4); g.add_color_stop_rgba(1, 0.1, 0.12, 0.26)
    if mood == "day": g = cairo.LinearGradient(0, horizon, 0, H); g.add_color_stop_rgba(0, 0.2, 0.5, 0.7); g.add_color_stop_rgba(1, 0.05, 0.2, 0.36)
    ctx.set_source(g); ctx.rectangle(0, horizon, W, H); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3); ctx.set_line_width(4)
    for k in range(12):
        xx = (k * 130 + T * 40) % (W + 200) - 100; yy = horizon + 30 + (k % 4) * 55
        ctx.move_to(xx, yy); ctx.line_to(xx + 60, yy); ctx.stroke()
    halftone(ctx, a=0.1, cell=14, y0=horizon, y1=H)

def sea_split(ctx, T, surf=600):
    """Ocean cross-section: sky + boat line above `surf`, deep blue below."""
    sky(ctx, (110, 170, 220), (230, 220, 190), mid=(170, 200, 220))
    sun(ctx, 860, 300, 70)
    g = cairo.LinearGradient(0, surf, 0, H); g.add_color_stop_rgba(0, 0.16, 0.46, 0.66); g.add_color_stop_rgba(1, 0.02, 0.08, 0.2)
    ctx.set_source(g); ctx.move_to(0, surf)
    for x in range(0, W + 20, 20): ctx.line_to(x, surf + 8 * math.sin(x / 60 + T * 2))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    for i in range(5):
        x = 120 + i * 210 + 20 * math.sin(T * 0.4 + i)
        gr = cairo.LinearGradient(0, surf, 0, 1500); gr.add_color_stop_rgba(0, 1, 1, 1, 0.12); gr.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(gr); ctx.move_to(x - 20, surf); ctx.line_to(x + 20, surf); ctx.line_to(x + 120, 1500); ctx.line_to(x - 40, 1500); ctx.close_path(); ctx.fill()
    halftone(ctx, a=0.12, cell=12)

def boat(ctx, x, y, s, T, a=1.0):
    ctx.save(); ctx.translate(x, y + 5 * math.sin(T * 1.8)); ctx.rotate(0.03 * math.sin(T * 1.3)); ctx.scale(s, s)
    ctx.set_source_rgba(0.92, 0.92, 0.9, a); ctx.move_to(-170, -40); ctx.line_to(170, -40); ctx.line_to(120, 30); ctx.line_to(-140, 30); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.8, 0.25, 0.2, a); ctx.rectangle(-160, -10, 310, 12); ctx.fill()
    ctx.set_source_rgba(0.95, 0.95, 0.95, a); rrect(ctx, -60, -110, 120, 70, 10); ctx.fill()
    ctx.set_source_rgba(0.3, 0.5, 0.7, a)
    for k in range(3): rrect(ctx, -48 + k * 34, -96, 24, 22, 4); ctx.fill()
    ctx.restore()

def calendar(ctx, x, y, s, day, a=1.0, mark=4):
    """Calendar page; `day` (float) highlights days 1..mark; the mark day gets a bed icon."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(1, 1, 1, a); rrect(ctx, -200, -170, 400, 340, 24); ctx.fill()
    ctx.set_source_rgba(*rgb(RED, a)); rrect(ctx, -200, -170, 400, 80, 24); ctx.fill(); ctx.rectangle(-200, -120, 400, 30); ctx.fill()
    for k in range(4):
        cx = -150 + k * 100; on = clamp(day - k)
        ctx.set_source_rgba(*rgb((230, 230, 236) if on <= 0 else mix((230, 230, 236), (120, 170, 255), on), a)); rrect(ctx, cx - 40, -40, 80, 140, 14); ctx.fill()
        font(ctx, 44, True); ctx.set_source_rgba(0.15, 0.15, 0.2, a); ctx.move_to(cx - tw(ctx, str(k + 1)) / 2, 20); ctx.show_text(str(k + 1))
        if k + 1 == mark and on > 0.5:
            ctx.set_source_rgba(0.2, 0.25, 0.5, a); rrect(ctx, cx - 30, 56, 60, 20, 6); ctx.fill(); ctx.arc(cx - 20, 52, 10, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def insects(ctx, T, x, y, n, a=1.0, seed=4, spread=380):
    if a <= 0: return
    r = random.Random(seed)
    for i in range(n):
        ix = x + r.uniform(-spread, spread) + 30 * math.sin(T * 3 + i); iy = y + r.uniform(-spread * 0.6, spread * 0.6) + 20 * math.cos(T * 4 + i * 1.3)
        ctx.set_source_rgba(1, 0.95, 0.7, 0.85 * a); ctx.arc(ix, iy, 4, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.4 * a); _ellipse(ctx, ix - 4, iy - 4, 5, 3); _ellipse(ctx, ix + 4, iy - 4, 5, 3); ctx.fill()

def sensor(ctx, x, y, s, T, a=1.0):
    if a <= 0: return
    glow(ctx, x, y, 50 * s, (120, 255, 160), 0.5 * a * (0.6 + 0.4 * math.sin(T * 6)))
    ctx.set_source_rgba(0.15, 0.15, 0.18, a); rrect(ctx, x - 22 * s, y - 14 * s, 44 * s, 28 * s, 6 * s); ctx.fill()
    ctx.set_source_rgba(0.4, 1, 0.6, a * (0.5 + 0.5 * math.sin(T * 6))); ctx.arc(x + 10 * s, y, 5 * s, 0, 2 * math.pi); ctx.fill()

def islands(ctx, T, y=1150):
    for (ix, iw, ih) in ((180, 240, 70), (520, 320, 110), (880, 200, 60)):
        ctx.set_source_rgba(0.85, 0.78, 0.55, 1); _ellipse(ctx, ix, y, iw / 2 + 16, ih / 2 + 8); ctx.fill()
        ctx.set_source_rgba(0.28, 0.5, 0.3, 1); _ellipse(ctx, ix, y - 8, iw / 2, ih / 2); ctx.fill()
        ctx.set_source_rgba(0.2, 0.38, 0.22, 1); _ellipse(ctx, ix - iw * 0.1, y - ih * 0.3, iw * 0.25, ih * 0.35); ctx.fill()

SKUA = dict(FRIGATE, body=(110, 84, 64), body_hi=(160, 128, 100), wing=(96, 72, 54), wing_hi=(140, 108, 84), bill=(40, 34, 30))

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e, dur):
    if t < e[3]:
        ctx.save(); cam(ctx, t, e[3], 1.0, 1.1, cy=800)
        ocean_night(ctx, T, "night")
        frigatebird(ctx, lerp(1300, 520, eout(t / 2.0)), 800, 0.8, T, flap=0.25, sleep=ap(t, e[1]), ang=-0.05)
        ctx.restore()
        zzz(ctx, 600, 640, T, a=ap(t, e[1]), s=1.4)
        pill(ctx, 540, 1370, "DUERME VOLANDO", **DREAM, a=ap(t, e[2]))
    elif t < e[7]:
        ctx.save(); cam(ctx, t - e[3], e[7] - e[3], 1.0, 1.06, cy=1100)
        studio(ctx, (60, 60, 150))
        roosting_bat(ctx, 150, 480, 0.8 * pp(t, e[3]), T, a=ap(t, e[3]))
        ctx.set_source_rgba(0.3, 0.22, 0.16, ap(t, e[3])); ctx.rectangle(60, 470, 180, 14); ctx.fill()
        elephant(ctx, 330, 1280, 0.38 * pp(t, e[3] + 0.2), T, a=ap(t, e[3] + 0.2))
        ctx.save(); ctx.translate(560, 1000); ctx.rotate(-math.pi / 2); sperm_whale(ctx, 0, 0, 0.32 * pp(t, e[3] + 0.4), T, a=ap(t, e[3] + 0.4)); ctx.restore()
        chinstrap_penguin(ctx, 730, 1280, 0.8 * pp(t, e[3] + 0.6), T, a=ap(t, e[3] + 0.6))
        frigatebird(ctx, 900, 820, 0.36 * pp(t, e[3] + 0.8), T, a=ap(t, e[3] + 0.8), sleep=1)
        ctx.restore()
        big_number(ctx, t, e[4], "TOP 5", GOLD, y=620, size=190)
        pill(ctx, 540, 1370, "RÉCORDS DEL SUEÑO ANIMAL", **DREAM, a=ap(t, e[6]))
    else:
        ctx.save(); cam(ctx, t - e[7], dur - e[7], 1.0, 1.15, cy=900)
        ocean_night(ctx, T, "night")
        ctx.set_source_rgba(0, 0, 0, 0.4); ctx.paint()
        frigatebird(ctx, 540, 820, 0.8, T, pal=dict(FRIGATE, body=(10, 10, 14), body_hi=(20, 20, 26), wing=(8, 8, 12), wing_hi=(16, 16, 22), chest=(16, 16, 20), bill=(20, 20, 24)))
        ctx.restore()
        big_number(ctx, t, e[7], "#1", GOLD, y=560, size=200)
        qmarks(ctx, t, e[7], T, pts=((140, 1100), (880, 1150)))
        pill(ctx, 540, 1370, "PARECE IMPOSIBLE", **WARN, a=ap(t, e[8]))

# ------------------------------------------------------------------ #5 murciélago marrón
BROWNBAT = dict(wing=(86, 62, 52), wing_d=(52, 38, 32), body=(150, 104, 64), belly=(190, 146, 100), ear=(80, 56, 46))

def bat_roost(ctx, T, main_s=1.6, x=540, others=True, sleep=1.0):
    cave(ctx, T, glow_a=0.15)
    if others:
        for k, (bx, bs) in enumerate(((150, 0.75), (300, 0.6), (800, 0.65), (950, 0.8))):
            roosting_bat(ctx, bx, 455 + 20 * math.sin(bx), bs, T, phase=k * 1.7, a=0.85)
    roosting_bat(ctx, x, 460, main_s, T, sleep=sleep)

def scene_murcielago(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.12, cy=600)
        bat_roost(ctx, T)
        ctx.restore()
        zzz(ctx, 640, 1000, T, a=0.8)
        big_number(ctx, t, e[0], "#5", GOLD, y=1050, size=200)
        pill(ctx, 540, 1370, "MURCIÉLAGO MARRÓN", a=ap(t, e[1]))
    elif t < e[5]:
        studio(ctx, (40, 50, 130))
        k = ap(t, e[2], e[4] - e[2] + 0.6)
        sleep_clock(ctx, 540, 860, 250, 19.9 * k)
        roosting_bat(ctx, 540, 600, 0.45, T)
        counter(ctx, t, e[3], 0, 20, 1200, GOLD, size=130, suffix=" HORAS", dur=1.0)
        pill(ctx, 540, 1370, "DURMIENDO, CADA DÍA", **DREAM, a=ap(t, e[4]))
    elif t < e[8]:
        ctx.save(); cam(ctx, t - e[5], e[8] - e[5], 1.25, 1.45, cy=700)
        bat_roost(ctx, T, others=False, main_s=1.5)
        ctx.restore()
        trophy_icon(ctx, 540, 1060, 1.5 * pp(t, e[6]), a=ap(t, e[6]))
        pill(ctx, 540, 1370, "EL MAMÍFERO QUE MÁS DUERME", a=ap(t, e[6]))
    elif t < e[13]:
        ctx.save(); cam(ctx, t - e[8], e[13] - e[8], 1.0, 1.08, cy=900)
        night_sky(ctx, T, "dusk")
        hills(ctx, 1180, (60, 40, 70), amp=50); hills(ctx, 1260, (40, 28, 50), amp=40, seed=4)
        insects(ctx, T, 540, 800, 18, a=ap(t, e[11]))
        bat(ctx, 540 + 200 * math.sin(T * 0.9), 780 + 80 * math.sin(T * 1.7), 0.75, T, pal=BROWNBAT, a=ap(t, e[8], 0.5))
        ctx.restore()
        pill(ctx, 540, 600, "AL ATARDECER", a=win(t, e[10], e[12]))
        bigtext(ctx, t, e[12], "4 HORAS", 600, GOLD, size=140)
        pill(ctx, 540, 1370, "SALE A CAZAR", a=ap(t, e[11]))
    elif t < e[15]:
        ctx.save(); cam(ctx, t - e[13], e[15] - e[13], 1.0, 1.15, cy=600)
        bat_roost(ctx, T)
        ctx.restore()
        zzz(ctx, 640, 1000, T, a=1.0, s=1.3)
        pill(ctx, 540, 1370, "¡OTRA VEZ A DORMIR!", **DREAM, a=ap(t, e[13]))
    elif t < e[19]:
        ctx.save(); cam(ctx, t - e[15], e[19] - e[15], 1.05, 1.0, cy=900)
        night_sky(ctx, T, "night")
        hills(ctx, 1240, (20, 22, 40), amp=50)
        left = 1 - ap(t, e[17], e[19] - e[17])
        insects(ctx, T, 540, 850, int(30 * left) + 1, spread=420)
        bx = 540 + 260 * math.sin(T * 1.3); by = 820 + 120 * math.sin(T * 2.1)
        bat(ctx, bx, by, 0.7, T, pal=BROWNBAT)
        ctx.restore()
        counter(ctx, t, e[17], 0, 1000, 580, GOLD, size=150, dur=1.4)
        pill(ctx, 540, 1370, "INSECTOS EN UNA HORA", a=ap(t, e[17]))
    elif t < e[24]:
        ctx.save(); cam(ctx, t - e[19], e[24] - e[19], 1.6, 2.0, cy=560)
        bat_roost(ctx, T, others=False, main_s=1.3)
        ctx.restore()
        pointer(ctx, 860, 760, 640, 620, ap(t, e[22], 0.5))
        bigtext(ctx, t, e[21], "BOCA ABAJO", 1180, GOLD, size=90)
        pill(ctx, 540, 1370, "AGARRADO CON LAS PATAS", a=ap(t, e[22]))
        if t < e[22]: pill(ctx, 540, 1370, "COLGADO", a=ap(t, e[19]))
    else:
        ctx.save(); cam(ctx, t - e[24], dur - e[24], 1.0, 1.1, cy=600)
        bat_roost(ctx, T)
        ctx.restore()
        follow_pill(ctx, t, e[24], dur=2.8)
        zzz(ctx, 640, 1000, T, a=0.8)
        pill(ctx, 540, 1370, "EL SIGUIENTE CASI NO DUERME", **WARN, a=ap(t, e[26]))
    chapter_bar(ctx, t, 0, 5)

# ------------------------------------------------------------------ #4 elefante africano
def savanna_bg(ctx, T, mood="day"):
    night_sky(ctx, T, mood)
    savanna(ctx, T, y=1290, col=(150, 120, 60) if mood != "night" else (50, 50, 80))
    halftone(ctx, a=0.06, cell=14)

def scene_elefante(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=1150)
        savanna_bg(ctx, T, "day")
        elephant(ctx, lerp(1400, 560, eout(t / 1.8)), 1280, 1.05, T, walk=1 - ap(t, 1.6, 0.5))
        ctx.restore()
        big_number(ctx, t, e[0], "#4", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "ELEFANTE AFRICANO", a=ap(t, e[1]))
    elif t < e[7]:
        ctx.save(); cam(ctx, t - e[2], e[7] - e[2], 1.0, 1.12, cy=1050)
        savanna_bg(ctx, T, "dusk")
        elephant(ctx, 330, 1290, 0.78, T, walk=0.0)
        elephant(ctx, 800, 1300, 0.72, T, flip=True)
        ctx.restore()
        sensor(ctx, 420, 850, 1.3, T, a=ap(t, e[4])); sensor(ctx, 700, 880, 1.2, T, a=ap(t, e[4] + 0.2))
        bigtext(ctx, t, e[2], "2017", 580, GOLD, size=140)
        pill(ctx, 540, 1370, "SENSORES · BOTSUANA", **COLD, a=ap(t, e[4]))
    elif t < e[11]:
        studio(ctx, (150, 100, 50))
        k = ap(t, e[9], 1.0)
        sleep_clock(ctx, 540, 860, 250, 2 * k)
        if t < e[9]: qmarks(ctx, t, e[7], T, pts=((180, 800), (860, 820)))
        counter(ctx, t, e[9], 0, 2, 1200, GOLD, size=140, suffix=" HORAS", dur=0.6)
        pill(ctx, 540, 1370, "AL DÍA", **DREAM, a=ap(t, e[10]))
    elif t < e[14]:
        ctx.save(); cam(ctx, t - e[11], e[14] - e[11], 1.1, 1.25, cy=1100)
        savanna_bg(ctx, T, "night")
        elephant(ctx, 540, 1290, 0.95, T)
        ctx.restore()
        trophy_icon(ctx, 540, 560, 1.4 * pp(t, e[12]), a=ap(t, e[12]))
        pill(ctx, 540, 1370, "EL MAMÍFERO QUE MENOS DUERME", **WARN, a=ap(t, e[12]))
    elif t < e[18]:
        studio(ctx, (80, 70, 130))
        bar_row(ctx, 700, "CABALLO", 2.9, 3, (120, 200, 255), ap(t, e[15], 0.8), txt="CASI 3 H")
        bar_row(ctx, 900, "ELEFANTE", 2.0, 3, GOLD, ap(t, e[14], 0.8), txt="2 H")
        elephant(ctx, 540, 1280, 0.4, T)
        pill(ctx, 540, 1370, "MENOS QUE UN CABALLO", a=ap(t, e[14]))
    elif t < e[21]:
        ctx.save(); cam(ctx, t - e[18], e[21] - e[18], 1.0, 1.15, cy=1000)
        savanna_bg(ctx, T, "night")
        elephant(ctx, 540, 1290, 1.0, T)
        ctx.restore()
        zzz(ctx, 760, 760, T, a=ap(t, e[18]), s=1.4)
        pill(ctx, 540, 1370, "DORMÍAN DE PIE", **DREAM, a=ap(t, e[19]))
    elif t < e[24]:
        studio(ctx, (60, 90, 150))
        calendar(ctx, 540, 820, 1.4, lerp(0, 4, ap(t, e[21], e[23] - e[21] + 0.5)), a=ap(t, e[21]))
        pill(ctx, 540, 1370, "SE ACOSTABAN CADA 3–4 DÍAS", a=ap(t, e[21]))
    elif t < e[29]:
        cyc = (t - e[24]) * 0.9
        mood = "night" if int(cyc) % 2 == 0 else "day"
        ctx.save(); cam(ctx, t - e[24], e[29] - e[24], 1.0, 1.1, cy=1100)
        savanna_bg(ctx, T, mood)
        elephant(ctx, lerp(200, 880, (t - e[24]) / (e[29] - e[24])), 1290, 0.8, T, walk=1.0)
        ctx.restore()
        counter(ctx, t, e[25], 0, 46, 580, GOLD, size=160, suffix=" H", dur=1.4)
        pill(ctx, 540, 1370, "SIN DORMIR", **WARN, a=win(t, e[25], e[27]))
        pill(ctx, 540, 1370, "¡CASI 2 DÍAS!", **WARN, a=ap(t, e[27]))
    else:
        ctx.save(); cam(ctx, t - e[29], dur - e[29], 1.0, 1.12, cy=900)
        underwater(ctx, T, col=(10, 40, 80))
        ctx.set_source_rgba(0, 0, 0, 0.45); ctx.paint()
        ctx.save(); ctx.translate(540, 900); ctx.rotate(-math.pi / 2); sperm_whale(ctx, 0, 0, 0.7, T, col=(20, 22, 28)); ctx.restore()
        ctx.restore()
        qmarks(ctx, t, e[29], T, pts=((160, 800), (860, 760)))
        pill(ctx, 540, 1370, "Nº 3: ¿EN QUÉ POSICIÓN?", a=ap(t, e[31]))
    chapter_bar(ctx, t, 1, 5)

# ------------------------------------------------------------------ #3 cachalote
def vwhale(ctx, x, y, s, T, a=1.0, lean=0.0, col=(78, 82, 92)):
    """Sperm whale resting vertically, head up at about y - 540*s."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(-math.pi / 2 + lean); sperm_whale(ctx, 0, 0, s, T * 0.3, a=a, col=col); ctx.restore()

def scene_cachalote(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=900)
        underwater(ctx, T, col=(20, 70, 120))
        sperm_whale(ctx, lerp(1500, 520, eout(t / 1.8)), 950, 0.85, T)
        ctx.restore()
        big_number(ctx, t, e[0], "#3", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "CACHALOTE", a=ap(t, e[1]))
    elif t < e[6]:
        ctx.save(); cam(ctx, t - e[2], e[6] - e[2], 1.0, 1.1, cy=900)
        underwater(ctx, T, col=(20, 70, 120))
        k = ap(t, e[2], 1.4)
        ctx.save(); ctx.translate(540, 950); ctx.rotate(-math.pi / 2 * k); sperm_whale(ctx, 0, 0, lerp(0.85, 0.75, k), T * (1 - 0.7 * k)); ctx.restore()
        ctx.restore()
        pill(ctx, 540, 1370, "DUERME DE PIE", **DREAM, a=ap(t, e[3]))
        pill(ctx, 540, 560, "EN MEDIO DEL OCÉANO", **COLD, a=ap(t, e[5]))
    elif t < e[12]:
        ctx.save(); cam(ctx, t - e[6], e[12] - e[6], 1.15, 1.0, cy=800)
        sea_split(ctx, T, surf=520)
        for k, (wx, wy, ws) in enumerate(((180, 600 + 540 * 0.5, 0.5), (400, 570 + 540 * 0.58, 0.58), (640, 610 + 540 * 0.52, 0.52), (870, 575 + 540 * 0.56, 0.56), (1020, 640 + 540 * 0.4, 0.4))):
            vwhale(ctx, wx, wy + 8 * math.sin(T * 0.6 + k), ws, T + k, lean=0.05 * math.sin(k * 2.1))
        ctx.restore()
        pointer(ctx, 540, 380, 470, 480, ap(t, e[9], 0.5), col=(255, 255, 255))
        pill(ctx, 540, 1370, "VERTICAL", **DREAM, a=win(t, e[7], e[10]))
        pill(ctx, 540, 1370, "COMO TRONCOS GIGANTES", a=ap(t, e[10]))
        zzz(ctx, 700, 900, T, a=ap(t, e[10]), s=1.2)
    elif t < e[16]:
        ctx.save(); cam(ctx, t - e[12], e[16] - e[12], 1.0, 1.1, cy=900)
        underwater(ctx, T, col=(16, 50, 100))
        vwhale(ctx, 540, 1050, 0.75, T)
        ctx.restore()
        timer_ring(ctx, t, e[12], NIGHTB) if False else None
        bigtext(ctx, t, e[14], "10–15 MIN", 560, GOLD, size=140)
        pill(ctx, 540, 1370, "CADA SIESTA", **DREAM, a=ap(t, e[12]))
    elif t < e[25]:
        bx = lerp(1300, 560, ap(t, e[16], e[19] - e[16] + 0.8))
        touch = ap(t, e[23], 0.2)
        ctx.save(); cam(ctx, t - e[16], e[25] - e[16], 1.0, 1.12, cy=620)
        sea_split(ctx, T, surf=600)
        for k, (wx, wy, ws) in enumerate(((260, 670 + 540 * 0.55, 0.55), (480, 650 + 540 * 0.6, 0.6), (720, 680 + 540 * 0.55, 0.55))):
            jolt = 14 * touch * math.sin((t - e[23]) * 30) * math.exp(-(t - e[23]) * 3) if (k == 1 and t > e[23]) else 0
            vwhale(ctx, wx + jolt, wy, ws, T + k)
        boat(ctx, bx, 600, 0.9, T)
        ctx.restore()
        bigtext(ctx, t, e[16], "2008", 360 + 140, GOLD, size=110) if t < e[19] else None
        pill(ctx, 540, 1370, "UN BARCO SE ACERCA", a=win(t, e[17], e[20]))
        pill(ctx, 540, 1370, "NI SE MOVIERON", **DREAM, a=win(t, e[20], e[23]))
        if t >= e[23]: bigtext(ctx, t, e[23], "¡TOC!", 800, (255, 255, 255), size=150)
        pill(ctx, 540, 1370, "HASTA QUE TOCÓ A UNO", **WARN, a=ap(t, e[23]))
    elif t < e[29]:
        studio(ctx, (30, 70, 130))
        sleep_clock(ctx, 540, 860, 250, 24 * 0.071 * ap(t, e[26], 1.2))
        counter(ctx, t, e[27], 0, 7, 1200, GOLD, size=140, suffix=" %", dur=0.8)
        pill(ctx, 540, 1370, "DE SU TIEMPO DURMIENDO", **DREAM, a=ap(t, e[27]))
    else:
        ctx.save(); cam(ctx, t - e[29], dur - e[29], 1.0, 1.1, cy=1100)
        antarctica(ctx, T, "dusk")
        chinstrap_penguin(ctx, 540, 1250, 1.3, T, pal=dict(CHIN, back=(20, 20, 26), back_hi=(30, 30, 36), belly=(30, 30, 36), belly_d=(26, 26, 30), face=(30, 30, 36), foot=(30, 30, 36)))
        ctx.restore()
        qmarks(ctx, t, e[29], T, pts=((160, 800), (860, 760)))
        pill(ctx, 540, 1370, "Nº 2: MILES DE SIESTAS", a=ap(t, e[30]))
    chapter_bar(ctx, t, 2, 5)

# ------------------------------------------------------------------ #2 pingüino barbijo
def colony(ctx, T, y=1270, n=6, s=1.0, nod_rate=1.0, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x = 80 + i * (920 / (n - 1)); yy = y - (i % 2) * 60; ss = s * (0.85 if i % 2 else 1.0)
        ph = r.uniform(0, 10)
        cyc = (T * nod_rate * 0.25 + ph) % 1.0      # ~4 s cycle: doze briefly, snap awake
        doze = 1.0 if cyc < 0.45 else 0.0
        chinstrap_penguin(ctx, x, yy, ss, T, flip=(i % 3 == 0), nod=0.6 * doze, sleep=doze, phase=ph)

def scene_pinguino(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=1150)
        antarctica(ctx, T, "day")
        chinstrap_penguin(ctx, lerp(-200, 520, eout(t / 1.6)), 1270, 1.7, T, waddle=1 - ap(t, 1.4, 0.4))
        ctx.restore()
        big_number(ctx, t, e[0], "#2", GOLD, y=560, size=200)
        pill(ctx, 540, 1370, "PINGÜINO BARBIJO", a=ap(t, e[1]))
    elif t < e[8]:
        z = lerp(1.0, 1.7, ap(t, e[3], 1.0))
        ctx.save(); cam(ctx, 1, 1, z, z, cx=560, cy=700)
        antarctica(ctx, T, "day")
        chinstrap_penguin(ctx, 520, 1270, 1.7, T, look=0.2)
        ctx.restore()
        pill(ctx, 540, 560, "ANTÁRTIDA", **COLD, a=win(t, e[2], e[4]))
        pointer(ctx, 860, 1120, 680, 930, ap(t, e[4], 0.5))
        pill(ctx, 540, 1370, "LÍNEA NEGRA BAJO LA CARA", a=win(t, e[4], e[6]))
        pill(ctx, 540, 1370, "COMO LA CORREA DE UN CASCO", a=ap(t, e[6]))
    elif t < e[14]:
        ctx.save(); cam(ctx, t - e[8], e[14] - e[8], 1.0, 1.08, cy=1100)
        antarctica(ctx, T, "day")
        person(ctx, 290, 1290, 1.0, T, shirt=(200, 70, 50), badge="CIENTÍFICA")
        chinstrap_penguin(ctx, 760, 1270, 1.2, T, flip=True)
        sensor(ctx, 735, 940, 1.0, T, a=ap(t, e[10]))
        ctx.restore()
        brain_big(ctx, 760, 620, 0.9 * pp(t, e[11]), a=ap(t, e[11]))
        bigtext(ctx, t, e[8], "2023", 520, GOLD, size=110) if t < e[11] else None
        pill(ctx, 540, 1370, "ISLA REY JORGE", **COLD, a=ap(t, e[12]))
    elif t < e[19]:
        ctx.save(); cam(ctx, t - e[14], e[19] - e[14], 1.0, 1.1, cy=1100)
        antarctica(ctx, T, "day")
        colony(ctx, T, nod_rate=1.6)
        ctx.restore()
        counter(ctx, t, e[16], 0, 10000, 580, GOLD, size=150, prefix="+", dur=1.6)
        pill(ctx, 540, 1370, "SIESTAS AL DÍA", **DREAM, a=ap(t, e[17]))
    elif t < e[22]:
        cyc = ((t - e[19]) / 4.0) % 1.0
        doze = 1.0 if cyc < 0.7 else 0.0
        ctx.save(); cam(ctx, t - e[19], e[22] - e[19], 1.3, 1.45, cx=560, cy=700)
        antarctica(ctx, T, "day")
        chinstrap_penguin(ctx, 520, 1270, 1.7, T, nod=0.6 * doze, sleep=doze)
        ctx.restore()
        counter(ctx, t, e[19], 0, 4, 560, GOLD, size=150, suffix=" s", dur=e[21] - e[19] + 0.3)
        pill(ctx, 540, 1370, "CADA SIESTA: 4 SEGUNDOS", **DREAM, a=ap(t, e[21]))
    elif t < e[26]:
        studio(ctx, (40, 80, 140))
        sleep_clock(ctx, 540, 860, 250, 11.2 * ap(t, e[22], 1.6))
        chinstrap_penguin(ctx, 920, 700, 0.5, T, sleep=1, nod=0.3, flip=True)
        counter(ctx, t, e[24], 0, 11, 1200, GOLD, size=130, prefix="+", suffix=" HORAS", dur=0.8)
        pill(ctx, 540, 1370, "SUMADAS", **DREAM, a=ap(t, e[22]))
    elif t < e[34]:
        ctx.save(); cam(ctx, t - e[26], e[34] - e[26], 1.0, 1.1, cy=1100)
        antarctica(ctx, T, "storm" if t > e[30] else "day")
        for k in range(14):
            ang = k / 14 * 2 * math.pi
            stone(ctx, 560 + 120 * math.cos(ang), 1272 + 22 * math.sin(ang), 18, seed=k)
        alert = ap(t, e[30], 0.4)
        chinstrap_penguin(ctx, 500, 1270, 1.5, T, egg=ap(t, e[28]), look=-0.8 * alert, flap=0.4 * alert)
        sk = ap(t, e[30], 1.4)
        frigatebird(ctx, lerp(1300, 760, sk), lerp(520, 640, sk) + 30 * math.sin(T * 2), 0.42, T, flip=True, pal=SKUA, female=False, flap=0.8, a=sk)
        ctx.restore()
        pill(ctx, 540, 1370, "CUIDA SUS HUEVOS", a=win(t, e[27], e[30]))
        pill(ctx, 540, 1370, "PÁGALOS: ROBAN HUEVOS", **WARN, a=win(t, e[30], e[32]))
        pill(ctx, 540, 1370, "NO PUEDE BAJAR LA GUARDIA", **WARN, a=ap(t, e[32]))
    else:
        ctx.save(); cam(ctx, t - e[34], dur - e[34], 1.0, 1.1, cy=800)
        ocean_night(ctx, T, "sunset")
        frigatebird(ctx, 540, 760, 0.7, T, pal=dict(FRIGATE, body=(20, 16, 24), body_hi=(30, 24, 34), wing=(16, 12, 20), wing_hi=(26, 20, 30), chest=(28, 22, 30), bill=(30, 26, 34)), female=False)
        ctx.restore()
        qmarks(ctx, t, e[34], T, pts=((150, 1100), (860, 1150)))
        pill(ctx, 540, 1370, "Nº 1: DUERME EN EL AIRE", a=ap(t, e[35]))
    chapter_bar(ctx, t, 3, 5)

# ------------------------------------------------------------------ #1 ave fragata
def scene_fragata(ctx, t, T, st, e, dur):
    if t < e[2]:
        ctx.save(); cam(ctx, t, e[2], 1.0, 1.08, cy=900)
        ocean_night(ctx, T, "sunset")
        frigatebird(ctx, lerp(1500, 520, eout(t / 1.6)), 860, 0.72, T, flap=0.3)
        ctx.restore()
        big_number(ctx, t, e[0], "#1", GOLD, y=520, size=200)
        pill(ctx, 540, 1370, "AVE FRAGATA", a=ap(t, e[1]))
    elif t < e[5]:
        studio(ctx, (40, 90, 150))
        frigatebird(ctx, 560, 830, 0.95, T, flap=0.1, ang=-math.pi / 2 + 0.02)
        dim_arrow(ctx, 70, 1180, 1010, 1180, ap(t, e[2], 0.8))
        person_icon(ctx, 950, 1290, 1.3, (240, 230, 210), a=ap(t, e[3]))
        bigtext(ctx, t, e[4], "+2 METROS", 1060, GOLD, size=110)
        pill(ctx, 540, 1370, "DE ALA A ALA", a=ap(t, e[3]))
    elif t < e[9]:
        dip = ap(t, e[5], 1.2) * (1 - ap(t, e[7] + 0.4, 0.8))
        ctx.save(); cam(ctx, t - e[5], e[9] - e[5], 1.0, 1.1, cy=1100)
        ocean_night(ctx, T, "day", horizon=1000)
        frigatebird(ctx, 540, lerp(820, 960, dip), 0.55, T, flap=0.4)
        ctx.restore()
        if t > e[7]:
            k = ap(t, e[7], 0.3)
            ctx.set_source_rgba(*rgb(RED, k)); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(380, 1050); ctx.line_to(700, 1250); ctx.move_to(700, 1050); ctx.line_to(380, 1250); ctx.stroke()
        pill(ctx, 540, 560, "PLUMAS NO IMPERMEABLES", **WARN, a=ap(t, e[6]))
        pill(ctx, 540, 1370, "NO PUEDE POSARSE EN EL MAR", **WARN, a=ap(t, e[8]))
    elif t < e[15]:
        studio(ctx, (20, 80, 150), floor=(30, 100, 170))
        r = random.Random(2)
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(4)
        for i in range(30):
            xx = r.uniform(0, W); yy = r.uniform(500, 1400); ctx.move_to(xx, yy); ctx.line_to(xx + 40, yy); ctx.stroke()
        k = ap(t, e[9], e[14] - e[9])
        pts = [(120, 1200), (300, 800), (600, 1050), (820, 700), (960, 950)]
        (hx, hy), an = route(ctx, pts, k, GOLD, dash=True)
        frigatebird(ctx, hx, hy, 0.22, T, ang=an, flap=0.3)
        counter(ctx, t, e[12], 0, 10, 520, GOLD, size=120, suffix=" DÍAS", dur=0.8, alpha=1 - ap(t, e[13]))
        counter(ctx, t, e[13], 0, 3000, 520, GOLD, size=120, suffix=" km", dur=0.8)
        pill(ctx, 540, 1370, "SIN ATERRIZAR", **WARN, a=ap(t, e[14]))
        if t < e[14]: pill(ctx, 540, 1370, "SOBRE EL OCÉANO", **COLD, a=ap(t, e[10]))
    elif t < e[20]:
        ctx.save(); cam(ctx, t - e[15], e[20] - e[15], 1.0, 1.1, cy=900)
        ocean_night(ctx, T, "day", horizon=900)
        islands(ctx, T, y=1180)
        frigatebird(ctx, 540 + 160 * math.sin(T * 0.5), 720, 0.6, T, flap=0.2)
        sensor(ctx, 540 + 160 * math.sin(T * 0.5) + 80, 712 + 8 * math.sin(T * 1.3), 0.9, T, a=ap(t, e[17]))
        ctx.restore()
        bigtext(ctx, t, e[15], "2016", 520, GOLD, size=110)
        pill(ctx, 540, 1370, "ISLAS GALÁPAGOS", **COLD, a=win(t, e[16], e[18]))
        pill(ctx, 540, 1370, "SU CEREBRO, EN PLENO VUELO", a=ap(t, e[18]))
    elif t < e[22]:
        ctx.save(); cam(ctx, t - e[20], e[22] - e[20], 1.05, 1.2, cy=800)
        ocean_night(ctx, T, "night")
        frigatebird(ctx, 540, 820, 0.7, T, flap=0.15, sleep=1)
        ctx.restore()
        zzz(ctx, 640, 640, T, s=1.5)
        bigtext(ctx, t, e[21], "¡DUERME VOLANDO!", 1180, GOLD, size=90)
    elif t < e[25]:
        ctx.save(); cam(ctx, 1, 1, 1.6, 1.6, cx=560, cy=820)
        ocean_night(ctx, T, "night")
        cyc = ((t - e[22]) / 2.4) % 1.0
        frigatebird(ctx, 420, 880, 0.55, T, flap=0.1, sleep=1.0 if cyc < 0.75 else 0.0)
        ctx.restore()
        counter(ctx, t, e[23], 0, 12, 560, GOLD, size=150, suffix=" s", dur=1.0)
        pill(ctx, 540, 1370, "SIESTAS DE 12 SEGUNDOS", **DREAM, a=ap(t, e[22]))
    elif t < e[30]:
        ctx.save(); cam(ctx, t - e[25], e[30] - e[25], 1.0, 1.12, cy=900)
        ocean_night(ctx, T, "night")
        frigatebird(ctx, 470, 980, 0.62, T, flap=0.15)
        ctx.restore()
        ctx.save(); ctx.translate(540, 520); ctx.scale(2.2, 2.2)
        hk = ap(t, e[26])
        for sd, col in ((-1, NIGHTB), (1, GOLD)):
            kk = hk if sd < 0 else ap(t, e[28])
            if kk <= 0: continue
            glow(ctx, sd * 26, 0, 70, col, 0.4 * kk)
            ctx.set_source_rgba(*rgb(col, kk)); ctx.move_to(0, -34); ctx.curve_to(sd * 60, -40, sd * 66, 30, 0, 30); ctx.close_path(); ctx.fill()
        ctx.restore()
        pill(ctx, 300, 700, "DORMIDO", **DREAM, a=ap(t, e[26]), size=38)
        pill(ctx, 780, 700, "ALERTA", a=ap(t, e[28]), size=38)
        pill(ctx, 540, 1370, "MEDIO CEREBRO", **DREAM, a=ap(t, e[26]))
    elif t < e[34]:
        studio(ctx, (30, 40, 110))
        sleep_clock(ctx, 540, 860, 250, 0.7 * ap(t, e[31], 1.0))
        counter(ctx, t, e[32], 0, 42, 1200, GOLD, size=130, suffix=" MIN", dur=0.8)
        pill(ctx, 540, 1370, "EN VUELO, AL DÍA", **DREAM, a=ap(t, e[30]))
        frigatebird(ctx, 860, 560, 0.25, T, sleep=1, flip=True)
    else:
        ctx.save(); cam(ctx, t - e[34], dur - e[34], 1.0, 1.1, cy=1000)
        ocean_night(ctx, T, "sunset", horizon=1000)
        islands(ctx, T, y=1150)
        ctx.restore()
        sleep_clock(ctx, 540, 720, 200, 12 * ap(t, e[35], 1.0), a=ap(t, e[34]))
        counter(ctx, t, e[36], 0, 12, 1050, GOLD, size=110, prefix="+", suffix=" HORAS", dur=0.6)
        pill(ctx, 540, 1370, "EN TIERRA", **COLD, a=ap(t, e[34]))
    chapter_bar(ctx, t, 4, 5)

def build(EV):
    import json, os
    TL = json.load(open(os.path.join(os.path.dirname(__file__), "timeline.json")))
    D = {s["name"]: s["dur"] for s in TL["scenes"]}
    mk = lambda f, n: (lambda ctx, t, T, st: f(ctx, t, T, st, EV[n], D[n]))
    nob = BG((0, 0, 0), (0, 0, 0), (0, 0, 0), 1)
    return [
        ("hook", nob, mk(scene_hook, "hook")),
        ("murcielago", nob, mk(scene_murcielago, "murcielago")),
        ("elefante", nob, mk(scene_elefante, "elefante")),
        ("cachalote", nob, mk(scene_cachalote, "cachalote")),
        ("pinguino", nob, mk(scene_pinguino, "pinguino")),
        ("fragata", nob, mk(scene_fragata, "fragata")),
        ("outro", BG((30, 30, 80), (8, 8, 20), (150, 170, 255), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
