"""Episode 11: Top 5 los animales más ruidosos (mono aullador, barquero acuático, ballena azul, camarón pistola, cachalote)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
GREEN = (120, 220, 130)
SAND = (236, 196, 120)
BLUE = (110, 180, 255)
CORAL = (255, 130, 100)
TEAL = (90, 210, 200)
WHITE = (255, 255, 255)
N = 5
GY = 1180
def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def small_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True); w = spaced_w(ctx, txt, 4)
    ctx.set_source_rgba(*rgb(col, a)); spaced(ctx, txt, x - w / 2, y, 4)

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

def arrow_v(ctx, x, y0, y1, col, a, txt=None, right=True):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.line_to(x, y1); ctx.stroke()
    for y, d in ((y0, 1), (y1, -1)):
        ctx.move_to(x - 16, y + 22 * d); ctx.line_to(x, y); ctx.line_to(x + 16, y + 22 * d); ctx.stroke()
    if txt:
        font(ctx, 46, True); w = tw(ctx, txt)
        ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x + 28 if right else x - 28 - w, (y0 + y1) / 2 + 15); ctx.show_text(txt)

def qmarks(ctx, T, a, pts):
    if a <= 0: return
    font(ctx, 110, True)
    for k, (qx, qy) in enumerate(pts):
        ctx.set_source_rgba(1, 1, 1, a * (0.55 + 0.3 * math.sin(T * 3 + k))); ctx.move_to(qx, qy + 10 * math.sin(T * 2 + k)); ctx.show_text("?")

def teaser(ctx, t, T, t0, txt, col=GOLD, y=760):
    a = ap(t, t0)
    if a <= 0: return
    s = pop(t, t0) * (1 + 0.04 * math.sin(T * 3.5))
    ctx.save(); ctx.translate(W / 2, y); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a * (0.8 + 0.2 * math.sin(T * 4)))
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 30); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

def crown(ctx, x, y, s, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, 0, 220, GOLD, 0.4 * a)
    ctx.set_source_rgba(*rgb(GOLD, a))
    ctx.move_to(-110, 60); ctx.line_to(-130, -60); ctx.line_to(-60, 0); ctx.line_to(0, -90); ctx.line_to(60, 0); ctx.line_to(130, -60); ctx.line_to(110, 60); ctx.close_path(); ctx.fill()
    ctx.restore()

def card(ctx, x, y, r, col, a, draw, n=None, lock=False, hi=0.0):
    if a <= 0: return
    glow(ctx, x, y, r * 1.7 * (1 + hi), col, (0.3 + 0.4 * hi) * a)
    ctx.set_source_rgba(0.05, 0.06, 0.1, 0.88 * a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    if lock:
        font(ctx, r * 1.1, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, "?") / 2, y + r * 0.38); ctx.show_text("?")
    else:
        ctx.save(); ctx.arc(x, y, r - 6, 0, 2 * math.pi); ctx.clip(); faded(ctx, a, draw); ctx.restore()
    if n is not None:
        font(ctx, 34, True); s = "#%d" % n
        ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(x - tw(ctx, s) / 2, y + r + 46); ctx.show_text(s)

def number_in(ctx, t, txt, col, t0=0.1, t1=1.6):
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=720))

def cross_word(ctx, t, t0, txt, y, col=CORAL, a=1.0):
    """Word that appears and then gets struck through."""
    aa = ap(t, t0) * a
    if aa <= 0: return
    font(ctx, 120, True); w = tw(ctx, txt)
    ctx.set_source_rgba(1, 1, 1, 0.85 * aa); ctx.move_to(W / 2 - w / 2, y); ctx.show_text(txt)
    k = eout((t - t0 - 0.5) / 0.3)
    if k > 0:
        ctx.set_source_rgba(*rgb(col, aa)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(W / 2 - w / 2 - 20, y - 40); ctx.line_to(W / 2 - w / 2 - 20 + (w + 40) * k, y - 40); ctx.stroke()

def db_meter(ctx, x, y, h, val, vmax, col, a, label_txt="dB"):
    """Vertical loudness meter: segmented bar that fills to val/vmax, with the value on top."""
    if a <= 0: return
    n = 16; seg = h / n
    k = clamp(val / vmax)
    for i in range(n):
        on = (i + 1) / n <= k + 1e-6
        c = mix((120, 220, 130), (255, 90, 70), i / (n - 1))
        ctx.set_source_rgba(*rgb(c if on else (255, 255, 255), (0.95 if on else 0.1) * a))
        rrect(ctx, x - 50, y - (i + 1) * seg + 4, 100, seg - 8, 6); ctx.fill()
    if k > 0: glow(ctx, x, y - h * k, 120, col, 0.4 * a)
    font(ctx, 64, True); s = str(int(round(val)))
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, s) / 2, y - h - 30); ctx.show_text(s)
    small_text(ctx, label_txt, y + 50, 32, col, a, x=x)

def underwater(ctx, T, a=1.0, col=(30, 90, 150), surface=None):
    """Light rays + bubbles for underwater scenes."""
    if a <= 0: return
    r = random.Random(5)
    for i in range(5):
        x = r.uniform(100, W - 100); w = r.uniform(50, 120)
        g = cairo.LinearGradient(0, 280, 0, 1300); sa = 0.09 * a * (0.7 + 0.3 * math.sin(T * 0.7 + i))
        g.add_color_stop_rgba(0, 0.8, 0.95, 1, sa); g.add_color_stop_rgba(1, 0.8, 0.95, 1, 0)
        ctx.set_source(g); ctx.move_to(x, 280); ctx.line_to(x + w, 280); ctx.line_to(x + w - 200, 1300); ctx.line_to(x - 200, 1300); ctx.close_path(); ctx.fill()
    for i in range(14):
        bx = r.uniform(40, W - 40); sp = r.uniform(40, 90); by = 1300 - ((T * sp + r.uniform(0, 900)) % 900)
        ctx.set_source_rgba(1, 1, 1, 0.25 * a); ctx.set_line_width(2); ctx.new_path(); ctx.arc(bx + 6 * math.sin(T * 2 + i), by, r.uniform(4, 10), 0, 2 * math.pi); ctx.stroke()

def shock_rings(ctx, x, y, t, t0, col, a=1.0, n=3, rmax=420):
    if a <= 0 or t < t0: return
    for i in range(n):
        k = (t - t0 - i * 0.18) / 0.9
        if 0 < k < 1:
            ctx.set_source_rgba(*rgb(col, a * (1 - k))); ctx.set_line_width(10 * (1 - k) + 2)
            ctx.new_path(); ctx.arc(x, y, 30 + rmax * eout(k), 0, 2 * math.pi); ctx.stroke()

def lowwave(ctx, x0, x1, y, T, amp, wl, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(6)
    for i in range(0, int(x1 - x0) + 1, 6):
        xx = x0 + i; yy = y + amp * math.sin(i / wl * 2 * math.pi - T * 3)
        (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
    ctx.stroke()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    aA = win(t, 0, e[5])
    if aA > 0:
        def d():
            sound_waves(ctx, 540, 820, T, GOLD, a=0.6 * ap(t, e[0]), n=5, spread=math.pi, rmax=420)
            cross_word(ctx, t, e[1] + 0.2, "RUGIDO", 760)
            cross_word(ctx, t, e[3], "GRITO", 980)
            qmarks(ctx, T, ap(t, e[4]), [(150, 1150), (860, 1120)])
        faded(ctx, aA, d)
    row = win(t, e[5], 99)
    if row > 0:
        xs = [150, 345, 540, 735, 930]
        draws = [lambda x, y: howler_monkey(ctx, x - 10, y + 75, 0.3, T, howl=0.6 + 0.4 * math.sin(T * 3)),
                 lambda x, y: water_boatman(ctx, x, y, 0.42, T),
                 lambda x, y: blue_whale(ctx, x + 10, y, 0.16, T),
                 lambda x, y: pistol_shrimp(ctx, x - 20, y + 5, 0.25, T, snap=0.5 + 0.5 * math.sin(T * 4))]
        for k in range(5):
            a = ap(t, e[5] - 0.2 + 0.2 * k) * (1 - ap(t, e[9]) * (k < 4) * 0.7)
            last = k == 4
            if last and t > e[9]:
                q = ap(t, e[9], 0.6); s = 1 + 0.6 * q
                card(ctx, lerp(930, 540, q), lerp(800, 860, q), 82 * s, GOLD, a, None, lock=True, hi=q * (0.8 + 0.2 * math.sin(T * 5)))
                if t > e[10]: sound_waves(ctx, 540, 860, T, GOLD, a=ap(t, e[10]), n=4, spread=math.pi, rmax=380)
            else:
                card(ctx, xs[k], 800, 82, GOLD if last else SAND, a, (lambda d=draws[k] if k < 4 else None, x=xs[k]: d(x, 800)) if k < 4 else None,
                     n=5 - k, lock=last)
        small_text(ctx, "LOS MÁS RUIDOSOS", 1050, 48, SAND, ap(t, e[6]) * (1 - ap(t, e[9])))
        big_text(ctx, "#1", 1170, 120, GOLD, ap(t, e[11]))
    label(ctx, t, 0.4, "TOP 5 · LOS ANIMALES MÁS RUIDOSOS", col=GOLD)

# ------------------------------------------------------------------ #5 mono aullador
def scene_mono(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=1000)
    jungle(ctx, T, a=0.8)
    chapter_bar(ctx, t, 0, N, col=GREEN)
    aA = win(t, 0, e[4])
    if aA > 0:
        def d():
            tree_branch(ctx, 60, 1020, 1120, T)
            z = lerp(1.0, 1.1, clamp(t / 4))
            howler_monkey(ctx, 520, 1110, 1.05 * z * pop(t, e[1] - 0.4), T, howl=0.0)
        faded(ctx, aA, d)
        number_in(ctx, t, "#5", GREEN)
        tag(ctx, 540, 600, "SELVAS DE AMÉRICA", GREEN, win(t, e[2], e[4]))
    aB = win(t, e[4], e[7])
    if aB > 0:
        def d():
            tree_branch(ctx, 60, 700, 1120, T)
            hw = 0.5 + 0.5 * math.sin((t - e[4]) * 2.5)
            howler_monkey(ctx, 300, 1110, 0.85, T, howl=0.4 + 0.6 * hw)
            sound_waves(ctx, 420, 850, T * 2, GOLD, a=1, n=5, spread=0.7, ang=-0.15, rmax=600)
            arrow_h(ctx, 420, 1000, 1240, GOLD, ap(t, e[6]), txt="≈ 4,8 km")
        faded(ctx, aB, d)
    aC = win(t, e[7], e[10])
    if aC > 0:
        def d():
            # city blocks grid: 50 blocks lighting up between the monkey and the listener
            k = clamp((t - e[8]) / 1.4)
            for i in range(50):
                cx = 170 + (i % 10) * 76; cy = 700 + (i // 10) * 76
                on = i < int(50 * k)
                ctx.set_source_rgba(*rgb(GOLD if on else WHITE, 0.85 if on else 0.12)); rrect(ctx, cx, cy, 62, 62, 8); ctx.fill()
            howler_monkey(ctx, 150, 1260, 0.32, T, howl=1)
            person_icon(ctx, 960, 1260, 0.75, WHITE)
            big_text(ctx, "50 CUADRAS", 640, 80, GOLD, ap(t, e[9]))
        faded(ctx, aC, d)
    aD = win(t, e[10], e[20])
    if aD > 0:
        def d():
            z = lerp(1.0, 1.1, clamp((t - e[10]) / 6))
            hw = 0.5 + 0.5 * math.sin((t - e[10]) * 2.2)
            ctx.save(); ctx.rectangle(0, 0, W, 1290); ctx.clip(); ctx.translate(540, 1000); ctx.scale(z, z); ctx.translate(-540, -1000)
            howler_monkey(ctx, 440, 1380, 1.75, T, howl=hw * ap(t, e[13]), hyoid=ap(t, e[11]))
            ctx.restore()
            if t > e[13]: sound_waves(ctx, 760, 760, T * 2, GOLD, a=ap(t, e[13]) * 0.8, n=4, spread=0.6, ang=-0.5, rmax=280)
        faded(ctx, aD, d)
        tag(ctx, 300, 600, "HUESO HIOIDES", GOLD, win(t, e[11], e[14]))
        tag(ctx, 540, 1250, "CAJA DE RESONANCIA", GOLD, win(t, e[12] + 0.3, e[14]))
        if t > e[14]:
            tag(ctx, 300, 600, "MACHOS: MÁS GRANDE", BLUE, win(t, e[14], e[20]))
            big_text(ctx, "+ FUERTE", 1260, 70, GOLD, win(t, e[17], e[20]))
    aE = win(t, e[20], e[24])
    if aE > 0:
        def d():
            tree_branch(ctx, 80, 1000, 620, T)
            sw = 0.12 * math.sin(T * 1.5)
            ctx.save(); ctx.translate(540, 640); ctx.rotate(math.pi + sw)
            howler_monkey(ctx, 20, -180, 0.95, T, hang=ap(t, e[22]))
            ctx.restore()
        faded(ctx, aE, d)
        tag(ctx, 540, 1250, "COLA = UNA MANO MÁS", GOLD, ap(t, e[23] - 0.2) * aE)
    aF = win(t, e[24], e[29])
    if aF > 0:
        def d():
            sun_icon(ctx, 540, 1150 - 260 * eout((t - e[24]) / 2.5), 80, T, a=0.9)
            tree_branch(ctx, 0, 420, 1000, T); tree_branch(ctx, 660, 1080, 960, T)
            k = (t - e[24]) % 2.0
            howler_monkey(ctx, 230, 990, 0.6, T, howl=clamp(math.sin(k / 2.0 * 2 * math.pi) * 1.5))
            howler_monkey(ctx, 860, 950, 0.6, T, howl=clamp(-math.sin(k / 2.0 * 2 * math.pi) * 1.5), flip=True)
            if math.sin(k / 2.0 * 2 * math.pi) > 0: sound_waves(ctx, 330, 780, T * 2, GOLD, a=0.8, n=3, spread=0.5, ang=-0.2, rmax=260)
            else: sound_waves(ctx, 760, 740, T * 2, TEAL, a=0.8, n=3, spread=0.5, ang=math.pi + 0.2, rmax=260)
        faded(ctx, aF, d)
        tag(ctx, 540, 600, "AL AMANECER", GOLD, win(t, e[25], e[26]) * aF)
        tag(ctx, 540, 600, "ESTOS ÁRBOLES SON MÍOS", GREEN, win(t, e[26], e[29]) * aF)
    if t > e[29]:
        teaser(ctx, t, T, e[29] + 0.1, "#4", col=SAND, y=800)
        if t > e[31]: small_text(ctx, "DIMINUTO", 1150, 48, SAND, ap(t, e[31]))
    label(ctx, t, e[1], "#5 · MONO AULLADOR", col=GREEN, t1=e[29])

# ------------------------------------------------------------------ #4 barquero acuático
def river(ctx, T, y=520, a=1.0):
    water(ctx, y, T, a=a, col=(60, 130, 120))
    ctx.set_source_rgba(0.5, 0.42, 0.3, 0.8 * a); ctx.rectangle(0, 1250, W, 60); ctx.fill()
    r = random.Random(3)
    for i in range(14):
        stone(ctx, r.uniform(0, W), 1255 + r.uniform(-10, 10), r.uniform(18, 40), a=0.9 * a, seed=i)

def scene_barquero(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 1, N, col=SAND)
    aA = win(t, 0, e[4])
    if aA > 0:
        def d():
            river(ctx, T)
            x = lerp(420, 620, clamp(t / 4))
            water_boatman(ctx, x, 900, 1.6 * pop(t, e[1] - 0.4), T)
        faded(ctx, aA, d)
        number_in(ctx, t, "#4", SAND)
        tag(ctx, 540, 1350 - 120, "INSECTO DE RÍO", SAND, win(t, e[2], e[4]))
    aB = win(t, e[4], e[9])
    if aB > 0:
        def d():
            ctx.set_source_rgba(1, 1, 1, 0.25); rrect(ctx, 180, 1060, 720, 60, 10); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(3)
            for i in range(11):
                xx = 180 + i * 72; ctx.move_to(xx, 1060); ctx.line_to(xx, 1060 + (36 if i % 5 == 0 else 20)); ctx.stroke()
            # 1 cm = 720 px -> 2 mm = 144 px
            water_boatman(ctx, 252, 990, 144 / 300, T, row=0.4)
            arrow_h(ctx, 180, 324, 1170, SAND, ap(t, e[5]), txt="2 mm", size=36)
            # rice grain ~6 mm
            ra = ap(t, e[7])
            if ra > 0:
                ctx.set_source_rgba(0.97, 0.96, 0.9, ra); _ellipse(ctx, 700, 990, 216, 70); ctx.fill()
                ctx.set_source_rgba(1, 1, 1, 0.5 * ra); _ellipse(ctx, 680, 970, 150, 18); ctx.fill()
                small_text(ctx, "ARROZ", 900, 40, WHITE, ra, x=700)
            small_text(ctx, "1 cm", 1250, 36, WHITE, 1)
        faded(ctx, aB, d)
    aC = win(t, e[9], e[12])
    if aC > 0:
        def d():
            db_meter(ctx, 540, 1180, 520, 99 * eout((t - e[10]) / 1.2), 110, SAND, 1, "DECIBELIOS")
            water_boatman(ctx, 230, 760, 0.45, T, sing=0.6 + 0.4 * math.sin(T * 12))
            sound_waves(ctx, 300, 760, T * 3, SAND, a=0.8, n=3, spread=0.6, rmax=200)
        faded(ctx, aC, d)
    aD = win(t, e[12], e[16])
    if aD > 0:
        def d():
            river(ctx, T, y=760)
            # bank with a person listening
            ctx.set_source_rgba(0.35, 0.5, 0.3, 1); ctx.move_to(0, 560); ctx.line_to(380, 560); ctx.line_to(470, 780); ctx.line_to(0, 780); ctx.close_path(); ctx.fill()
            person_icon(ctx, 220, 560, 0.9, WHITE)
            water_boatman(ctx, 720, 1020, 0.55, T, sing=0.7 + 0.3 * math.sin(T * 12))
            sound_waves(ctx, 700, 1000, T * 2.4, SAND, a=0.9, n=4, spread=0.45, ang=-2.3, rmax=520)
        faded(ctx, aD, d)
        tag(ctx, 540, 1250, "BAJO EL AGUA", TEAL, ap(t, e[14]) * aD)
    aE = win(t, e[16], e[21])
    if aE > 0:
        def d():
            glow(ctx, 540, 880, 330, SAND, 0.2)
            ctx.set_source_rgba(0.8, 0.9, 1, 0.08); ctx.arc(540, 880, 330, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(0.85, 0.9, 0.95, 1); ctx.set_line_width(16); ctx.arc(540, 880, 330, 0, 2 * math.pi); ctx.stroke()
            # a human hair crossing the lens
            ctx.set_source_rgba(0.35, 0.24, 0.16, 1); ctx.set_line_width(48); ctx.move_to(260, 760); ctx.curve_to(450, 820, 620, 900, 820, 1000); ctx.stroke()
            small_text(ctx, "PELO HUMANO", 690, 36, WHITE, ap(t, e[19]), x=540)
            glow(ctx, 540, 1010, 60, GOLD, 0.8 * (0.6 + 0.4 * math.sin(T * 12)))
            ctx.set_source_rgba(*rgb(GOLD)); rrect(ctx, 516, 1000, 48, 18, 8); ctx.fill()
            small_text(ctx, "≈ 0,05 mm", 1110, 40, GOLD, ap(t, e[17]), x=540)
        faded(ctx, aE, d)
    aF = win(t, e[21], e[25])
    if aF > 0:
        def d():
            river(ctx, T)
            water_boatman(ctx, 380, 900, 0.9, T, sing=0.6 + 0.4 * math.sin(T * 12))
            water_boatman(ctx, 780, 940, 0.8, T, flip=True)
            sound_waves(ctx, 480, 880, T * 2.4, SAND, a=0.8, n=3, spread=0.5, rmax=200)
            if t > e[24]: heart(ctx, 760, 770 + 8 * math.sin(T * 3), 1.2 * pop(t, e[24]), CORAL, a=ap(t, e[24]))
        faded(ctx, aF, d)
        tag(ctx, 380, 1100, "MACHO", BLUE, ap(t, e[22]) * aF); tag(ctx, 780, 1100, "HEMBRA", CORAL, ap(t, e[24]) * aF)
    aG = win(t, e[25], e[29])
    if aG > 0:
        def d():
            water_boatman(ctx, 540, 1050, 1.3, T, sing=0.5)
            crown(ctx, 560, 820 + 8 * math.sin(T * 3), 0.6 * pop(t, e[25]), ap(t, e[25]))
            small_text(ctx, "RÉCORD PARA SU TAMAÑO", 650, 44, GOLD, ap(t, e[26]))
        faded(ctx, aG, d)
    aH = win(t, e[29], 99)
    if aH > 0:
        def d():
            water(ctx, lerp(1500, 700, eout((t - e[29]) / 1.2)), T, col=(30, 100, 170))
            big_text(ctx, "#3  #2  #1", 1000, 110, BLUE, ap(t, e[31]))
            small_text(ctx, "VIVEN EN EL MAR", 1120, 48, WHITE, ap(t, e[33] - 0.3))
        faded(ctx, aH, d)
    label(ctx, t, e[1], "#4 · BARQUERO ACUÁTICO", col=SAND, t1=e[29])

# ------------------------------------------------------------------ #3 ballena azul
def scene_ballena(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    underwater(ctx, T)
    chapter_bar(ctx, t, 2, N, col=BLUE)
    aA = win(t, 0, e[4])
    if aA > 0:
        x = lerp(1500, 600, eout(t / 3.0))
        blue_whale(ctx, x, 980, 1.25, T, a=aA)
        number_in(ctx, t, "#3", BLUE)
        tag(ctx, 540, 1250, "EL ANIMAL MÁS GRANDE DE LA HISTORIA", BLUE, win(t, e[2], e[4]))
    aB = win(t, e[4], e[6])
    if aB > 0:
        def d():
            blue_whale(ctx, 540, 900, 0.88, T)
            arrow_h(ctx, 60, 1020, 1120, BLUE, ap(t, e[5] - 0.2), txt="30 m")
            # scale: 960 px = 30 m -> a 12 m bus = 384 px; 2.5 buses
            ba = ap(t, e[5])
            bus_icon(ctx, 60, 1280, 380, a=0.85 * ba); bus_icon(ctx, 444, 1280, 380, a=0.85 * ba)
            ctx.save(); ctx.rectangle(828, 1100, 192, 200); ctx.clip(); bus_icon(ctx, 828, 1280, 380, a=0.85 * ba); ctx.restore()
        faded(ctx, aB, d)
    aC = win(t, e[6], e[10])
    if aC > 0:
        def d():
            b = 1 + 0.06 * max(0, math.sin(T * 4)) ** 8
            heart(ctx, 540, 860, 5.0 * b * pop(t, e[6]), (220, 70, 90))
            car_icon(ctx, 540, 1200, 420 * pop(t, e[8]), a=ap(t, e[8]))
            small_text(ctx, "≈", 1010, 70, WHITE, ap(t, e[8]))
        faded(ctx, aC, d)
        tag(ctx, 540, 600, "SU CORAZÓN", CORAL, aC)
    aD = win(t, e[10], e[17])
    if aD > 0:
        def d():
            hx, hy = blue_whale(ctx, 330, 1060, 0.62, T)
            sound_waves(ctx, hx, hy, T * 1.5, BLUE, a=1, n=5, spread=0.8, rmax=420)
            if t > e[11]: big_text(ctx, "188 dB", 760, 150, BLUE, ap(t, e[11]))
            if t > e[13]:
                k = eout((t - e[13]) / 1.4)
                ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_dash([12, 12]); ctx.set_line_width(4)
                ctx.move_to(hx, 1250); ctx.line_to(lerp(hx, 1020, k), 1250); ctx.stroke(); ctx.set_dash([])
                small_text(ctx, "CIENTOS DE KM", 1320, 40, BLUE, ap(t, e[14]))
        faded(ctx, aD, d)
    aE = win(t, e[17], e[21])
    if aE > 0:
        def d():
            ear_icon(ctx, 220, 860, 1.3, a=1)
            lowwave(ctx, 380, 1020, 860, T * 0.5, 120, 520, BLUE, 1)
            small_text(ctx, "MUY GRAVE", 1080, 56, BLUE, ap(t, e[17] + 0.3))
            qmarks(ctx, T, ap(t, e[19]), [(150, 690)])
        faded(ctx, aE, d)
    aF = win(t, e[21], e[30])
    if aF > 0:
        def d():
            ctx.set_source_rgba(0.6, 0.8, 1, 0.12); ctx.rectangle(0, 560, W / 2 - 6, 700); ctx.fill()
            ctx.set_source_rgba(0.15, 0.45, 0.85, 0.25); ctx.rectangle(W / 2 + 6, 560, W / 2, 700); ctx.fill()
            small_text(ctx, "AIRE", 660, 54, WHITE, 1, x=270); small_text(ctx, "AGUA", 660, 54, BLUE, 1, x=810)
            big_text(ctx, "≠", 1000, 220, GOLD, ap(t, e[23]))
            ear_icon(ctx, 270, 950, 0.8, a=0.9); blue_whale(ctx, 820, 950, 0.38, T)
            if t > e[26]: tag(ctx, 540, 1180, "AUN ASÍ: ENORME", GOLD, ap(t, e[26]))
        faded(ctx, aF, d)
    if t > e[30]:
        teaser(ctx, t, T, e[30] + 0.1, "#2", col=CORAL, y=780)
        if t > e[31]: tag(ctx, 540, 1150, "CASI LA IGUALA", CORAL, ap(t, e[31]))
        if t > e[32]: small_text(ctx, "Y CABE EN TU MANO", 1250, 40, WHITE, ap(t, e[32]))
    label(ctx, t, e[1], "#3 · BALLENA AZUL", col=BLUE, t1=e[30])

# ------------------------------------------------------------------ #2 camarón pistola
def reef(ctx, T, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(0.85, 0.75, 0.55, 0.35 * a); ctx.rectangle(0, 1240, W, 80); ctx.fill()
    r = random.Random(9)
    for i in range(9):
        x = r.uniform(0, W); h = r.uniform(80, 200); c = r.choice([(240, 120, 150), (250, 170, 90), (150, 110, 220)])
        ctx.set_source_rgba(*rgb(c, 0.55 * a)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(3):
            ctx.move_to(x, 1250); ctx.curve_to(x + (j - 1) * 20, 1250 - h * 0.5, x + (j - 1) * 50 + 8 * math.sin(T + i), 1250 - h * 0.8, x + (j - 1) * 40, 1250 - h); ctx.stroke()

def finger(ctx, x, y, L, a=1.0):
    """Pinky finger pointing left, tip at (x, y), length L."""
    if a <= 0: return
    ctx.set_source_rgba(0.93, 0.76, 0.64, a); rrect(ctx, x, y - 34, L, 68, 34); ctx.fill()
    ctx.set_source_rgba(1, 0.93, 0.9, 0.9 * a); rrect(ctx, x + 8, y - 24, 46, 40, 16); ctx.fill()
    ctx.set_source_rgba(0.7, 0.52, 0.42, 0.6 * a); ctx.set_line_width(3)
    for k in (0.42, 0.75): ctx.move_to(x + L * k, y - 26); ctx.curve_to(x + L * k - 6, y - 6, x + L * k - 6, y + 6, x + L * k, y + 26); ctx.stroke()

def scene_camaron(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=950)
    underwater(ctx, T, a=0.7)
    reef(ctx, T)
    chapter_bar(ctx, t, 3, N, col=CORAL)
    aA = win(t, 0, e[5])
    if aA > 0:
        def d():
            if t < e[2]:
                pistol_shrimp(ctx, 480, 940, 1.3 * pop(t, e[1] - 0.4), T, snap=0.0)
            else:
                pistol_shrimp(ctx, 440, 940, 0.95, T, snap=0.0)
                finger(ctx, 210, 1130, 560 * eout((t - e[2]) / 0.5), a=ap(t, e[2]))
                small_text(ctx, "≈ 5 cm", 1230, 44, CORAL, ap(t, e[4]))
        faded(ctx, aA, d)
        number_in(ctx, t, "#2", CORAL)
    aB = win(t, e[5], e[10])
    if aB > 0:
        def d():
            k = (t - e[5]) % 1.6
            snap = 0.0 if k < 1.0 else ease((k - 1.0) / 0.06)
            tx, ty = pistol_shrimp(ctx, 300, 1060, 0.62, T, snap=snap)
            if k > 1.0:
                q = clamp((k - 1.0) / 0.5)
                ctx.set_source_rgba(0.8, 0.95, 1, 0.8 * (1 - q)); ctx.set_line_width(8)
                for j in range(4): ctx.move_to(tx + 20 + 300 * q - j * 40, ty - 18 + j * 12); ctx.line_to(tx + 20 + 300 * q - j * 40 + 120, ty - 18 + j * 12); ctx.stroke()
            gauge(ctx, 540, 720, 170, 90 * eout((t - e[8]) / 1.0), 100, CORAL, ap(t, e[7]))
        faded(ctx, aB, d)
        tag(ctx, 540, 1250, "CHORRO DE AGUA", TEAL, win(t, e[7], e[10]))
    aC = win(t, e[10], e[15])
    if aC > 0:
        def d():
            tx, ty = pistol_shrimp(ctx, 330, 1060, 0.62, T, snap=1.0)
            bx = tx + 160
            g = clamp((t - e[11]) / 0.9); burst = t > e[12] + 0.2
            if not burst: bubble(ctx, bx, ty, 20 + 90 * eout(g), a=ap(t, e[11]))
            else:
                bubble(ctx, bx, ty, max(2, 110 * (1 - eout((t - e[12] - 0.2) / 0.15))), a=1, flash=1 - clamp((t - e[12] - 0.2) / 0.5))
                shock_rings(ctx, bx, ty, (t - e[12] - 0.2) % 1.6, 0, WHITE, a=0.9, rmax=500)
            if t > e[13]: big_text(ctx, "189 dB", 720, 150, CORAL, ap(t, e[13]))
        faded(ctx, aC, d)
    aD = win(t, e[15], e[17])
    if aD > 0:
        def d():
            bars(ctx, (t - e[15]) / 1.0, [("BALLENA AZUL", 188, BLUE), ("CAMARÓN PISTOLA", 189, CORAL)], CORAL, unit_max=200, y0=760)
            tag(ctx, 540, 1180, "DECIBELIOS BAJO EL AGUA", WHITE, 0.9)
        faded(ctx, aD, d)
    aE = win(t, e[17], e[25])
    if aE > 0:
        def d():
            r = 200 + 10 * math.sin(T * 6)
            bubble(ctx, 380, 900, r, a=1, flash=0.25 + 0.15 * math.sin(T * 8))
            thermometer(ctx, 860, 1150, 520, (t - e[19]) / 1.6, a=ap(t, e[18]))
            if t > e[20]: big_text(ctx, "+4.700 °C", 680, 110, CORAL, ap(t, e[20]))
            if t > e[22]:
                sun_icon(ctx, 380, 900, 120 * pop(t, e[22]), T, a=ap(t, e[22]) * 0.9)
                tag(ctx, 540, 1200, "≈ SUPERFICIE DEL SOL", GOLD, ap(t, e[23]))
        faded(ctx, aE, d)
        tag(ctx, 380, 600, "POR UN INSTANTE", WHITE, win(t, e[19], e[20] + 0.6))
    aF = win(t, e[25], e[29])
    if aF > 0:
        def d():
            k = (t - e[25]) % 1.4
            tx, ty = pistol_shrimp(ctx, 330, 1000, 0.62, T, snap=1.0 if k > 0.2 else 0.0)
            fl = clamp(1 - (k - 0.25) / 0.5) if k > 0.25 else 0
            bubble(ctx, tx + 140, ty, 14, a=fl, flash=fl)
            big_text(ctx, "¡FLASH!", 700, 120, GOLD, ap(t, e[27]))
        faded(ctx, aF, d)
    aG = win(t, e[29], e[32])
    if aG > 0:
        def d():
            tx, ty = pistol_shrimp(ctx, 260, 1050, 0.55, T, snap=1.0)
            dz = ap(t, e[30])
            small_fish(ctx, 800 - 40 * dz, 960 + 60 * dz, 1.4, T, dazed=dz, flip=True)
            shock_rings(ctx, tx + 60, ty, t, e[29] + 0.3, WHITE, a=0.8, rmax=380)
        faded(ctx, aG, d)
        tag(ctx, 540, 640, "PRESA ATURDIDA", CORAL, ap(t, e[30]) * aG)
    if t > e[32]:
        teaser(ctx, t, T, e[32] + 0.1, "#1", col=GOLD, y=800)
        if t > e[34]: small_text(ctx, "RÉCORD ABSOLUTO", 1150, 46, GOLD, ap(t, e[34]))
    label(ctx, t, e[1], "#2 · CAMARÓN PISTOLA", col=CORAL, t1=e[32])

# ------------------------------------------------------------------ #1 cachalote
def scene_cachalote(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900, glow_a=0.2)
    underwater(ctx, T, a=0.5)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    aA = win(t, 0, e[5])
    if aA > 0:
        def d():
            x = lerp(1500, 540, eout(t / 2.5))
            sperm_whale(ctx, x, 960, 0.92, T)
            if t > e[2]: arrow_h(ctx, 70, 1030, 1170, GOLD, ap(t, e[3]), txt="≈ 16 m")
        faded(ctx, aA, d)
        number_in(ctx, t, "#1", GOLD)
        tag(ctx, 540, 1260, "MACHOS", BLUE, win(t, e[2], e[5]))
    aB = win(t, e[5], e[9])
    if aB > 0:
        def d():
            sperm_whale(ctx, 540, 960, 0.92, T)
            k = ap(t, e[7])
            ctx.set_source_rgba(*rgb(GOLD, 0.9 * k)); ctx.set_line_width(6); rrect(ctx, 650, 820, 390, 270, 30); ctx.stroke()
            glow(ctx, 845, 950, 260, GOLD, 0.25 * k)
            big_text(ctx, "1/3", 760, 110, GOLD, k, x=845)
        faded(ctx, aB, d)
        tag(ctx, 540, 1250, "LA CABEZA", GOLD, ap(t, e[5]) * aB)
    aC = win(t, e[9], e[13])
    if aC > 0:
        def d():
            hx, hy = sperm_whale(ctx, 420, 960, 0.92, T, xray=ap(t, e[10]))
            if t > e[12]:
                k = (t - e[12]) % 0.45
                for j in range(4):
                    kk = k + j * 0.45
                    xx = hx + 40 + kk * 400
                    if xx < W: ctx.set_source_rgba(1, 0.9, 0.6, 0.9 * (1 - kk / 2)); ctx.set_line_width(10); ctx.new_path(); ctx.arc(xx - 60, hy, 60, -0.6, 0.6); ctx.stroke()
        faded(ctx, aC, d)
        tag(ctx, 540, 640, "ÓRGANO DEL ESPERMACETI", GOLD, ap(t, e[10]) * aC)
        if t > e[12]: big_text(ctx, "CLIC CLIC", 1260, 70, GOLD, ap(t, e[12]) * aC)
    aD = win(t, e[13], e[20])
    if aD > 0:
        shake = 10 * win(t, e[15], e[15] + 1.2)
        ctx.save(); ctx.translate(shake * math.sin(T * 60), shake * math.cos(T * 47))
        def d():
            hx, hy = sperm_whale(ctx, 300, 1080, 0.55, T, xray=0.5)
            shock_rings(ctx, hx, hy, (t - e[13]) % 1.5, 0, GOLD, a=0.9, rmax=520)
            db_meter(ctx, 880, 1250, 560, 230 * eout((t - e[14]) / 1.4), 240, GOLD, 1, "dB")
            if t > e[16]:
                crown(ctx, 400, 720 + 8 * math.sin(T * 3), 0.6 * pop(t, e[16]), ap(t, e[16]))
                small_text(ctx, "RÉCORD MUNDIAL", 880, 44, GOLD, ap(t, e[17]), x=400)
        faded(ctx, aD, d)
        ctx.restore()
    aE = win(t, e[20], e[28])
    if aE > 0:
        def d():
            dk = clamp((t - e[23]) / 2.5)
            ctx.set_source_rgba(0, 0, 0.02, 0.6 * dk); ctx.paint()
            k = eout((t - e[20]) / 6.0)
            y = lerp(700, 1050, k)
            ctx.save(); ctx.translate(560, y); ctx.rotate(0.5); ctx.translate(-560, -y)
            hx, hy = sperm_whale(ctx, 560, y, 0.5, T, xray=0.3)
            ctx.restore()
            sx, sy = 900, 1220
            sound_waves(ctx, 790, y + 150, T * 2, GOLD, a=ap(t, e[21]), n=4, spread=0.4, ang=0.75, rmax=280)
            squid(ctx, sx, sy, 0.5, T, a=ap(t, e[22]) * (0.5 + 0.5 * math.sin(T * 5) ** 2), flip=True)
            # depth meter
            dep = 3000 * eout((t - e[24]) / 1.5)
            ctx.set_source_rgba(1, 1, 1, 0.2); rrect(ctx, 80, 560, 22, 640, 11); ctx.fill()
            ctx.set_source_rgba(*rgb(BLUE, 0.9)); rrect(ctx, 80, 560, 22, 640 * dep / 3000 + 1, 11); ctx.fill()
            font(ctx, 46, True); s = "%s m" % format(int(dep), ",").replace(",", ".")
            ctx.set_source_rgba(1, 1, 1, ap(t, e[24])); ctx.move_to(124, 560 + 640 * dep / 3000 + 16); ctx.show_text(s)
        faded(ctx, aE, d)
        tag(ctx, 540, 600, "SONAR", GOLD, win(t, e[21], e[23]) * aE)
        tag(ctx, 540, 600, "SIN NADA DE LUZ", WHITE, win(t, e[27], e[28] + 0.2) * aE)
    aF = win(t, e[28], 99)
    if aF > 0:
        def d():
            brain_big(ctx, 380, 900, 1.9 * pop(t, e[28]), a=1)
            brain_big(ctx, 850, 960, 0.9 * pop(t, e[32]), a=ap(t, e[32]))
            small_text(ctx, "CACHALOTE", 1150, 40, GOLD, 1, x=380); small_text(ctx, "TÚ", 1150, 40, WHITE, ap(t, e[32]), x=850)
            if t > e[33]: big_text(ctx, "×5", 760, 150, GOLD, ap(t, e[33]), x=850)
            crown(ctx, 380, 680 + 8 * math.sin(T * 3), 0.45, ap(t, e[30]))
        faded(ctx, aF, d)
        tag(ctx, 540, 1250, "EL CEREBRO MÁS GRANDE", GOLD, ap(t, e[29]) * aF)
    label(ctx, t, e[1], "#1 · CACHALOTE", col=GOLD, t1=e[28])

def build(EV):
    return [
        ("hook", BG((34, 26, 70), (8, 8, 20), GOLD, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("mono", BG((30, 80, 50), (6, 20, 12), GREEN, 2), lambda ctx, t, T, st: scene_mono(ctx, t, T, st, EV["mono"])),
        ("barquero", BG((40, 80, 76), (8, 18, 18), SAND, 3), lambda ctx, t, T, st: scene_barquero(ctx, t, T, st, EV["barquero"])),
        ("ballena", BG((20, 70, 130), (4, 14, 34), BLUE, 4), lambda ctx, t, T, st: scene_ballena(ctx, t, T, st, EV["ballena"])),
        ("camaron", BG((24, 80, 110), (6, 16, 30), CORAL, 5), lambda ctx, t, T, st: scene_camaron(ctx, t, T, st, EV["camaron"])),
        ("cachalote", BG((14, 36, 70), (2, 6, 14), GOLD, 6), lambda ctx, t, T, st: scene_cachalote(ctx, t, T, st, EV["cachalote"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][5])),
    ]
