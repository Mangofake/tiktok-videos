"""Episode 7: 5 mitos de animales que todos creen (mitos vs. realidad):
murciélago ciego, toro y el rojo, memoria del pez dorado, avestruz y la arena, joroba del camello."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
RED = (255, 90, 90)
GREEN = (120, 220, 130)
BLUE = (110, 180, 255)
VIOLET = (170, 110, 255)
SAND = (232, 186, 120)
N = 5

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def faded(ctx, a, fn):
    if a <= 0.001: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def number_in(ctx, t, txt, col, t0=0.1, t1=0.95):
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=720))

def big_text(ctx, txt, y, size, col, a, x=W / 2, s=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    font(ctx, size, True)
    glow(ctx, 0, -size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 0); ctx.show_text(txt)
    ctx.restore()

def cross(ctx, x, y, r, a, col=RED, w=16):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r, y - r); ctx.line_to(x + r, y + r); ctx.move_to(x + r, y - r); ctx.line_to(x - r, y + r); ctx.stroke()

def stamp(ctx, t, t0, txt, col=RED, x=W / 2, y=1080, rot=-0.14, t1=None, size=120):
    """Rubber-stamp word (FALSO / MENTIRA) that slams in."""
    k = t - t0
    if k < 0: return
    a = ease(k / 0.12) * (1 - ap(t, t1) if t1 else 1)
    if a <= 0: return
    s = lerp(1.8, 1.0, eout(k / 0.25))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    font(ctx, size, True); w = tw(ctx, txt)
    glow(ctx, 0, -size * 0.3, w * 0.9, col, 0.35 * a)
    ctx.set_source_rgba(0.06, 0.03, 0.04, 0.7 * a); rrect(ctx, -w / 2 - 40, -size - 10, w + 80, size + 50, 22); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(10); rrect(ctx, -w / 2 - 40, -size - 10, w + 80, size + 50, 22); ctx.stroke()
    ctx.move_to(-w / 2, 0); ctx.show_text(txt)
    ctx.restore()

def myth_pill(ctx, t, t0, t1, txt):
    label(ctx, t, t0, txt, col=RED, t1=t1)

def qmark_teaser(ctx, T, a, draw_sil, num):
    if a <= 0: return
    faded(ctx, a, draw_sil)
    font(ctx, 260, True)
    glow(ctx, W / 2, 620, 300, GOLD, 0.4 * a)
    ctx.set_source_rgba(1, 1, 1, a * (0.85 + 0.15 * math.sin(T * 4))); s = "?"
    ctx.move_to(W / 2 - tw(ctx, s) / 2, 720 + 10 * math.sin(T * 2)); ctx.show_text(s)
    if num: tag(ctx, W / 2, 490, num, GOLD, a)

def silhouette(ctx, fn):
    """draw fn() as a dark silhouette"""
    ctx.push_group(); fn(); pat = ctx.pop_group()
    ctx.set_source_rgba(0.02, 0.02, 0.05, 0.92); ctx.mask(pat)

def tv_icon(ctx, x, y, s, a, T):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.12, 0.13, 0.18, a); rrect(ctx, -170, -120, 340, 230, 26); ctx.fill()
    ctx.set_source_rgba(*rgb(GOLD, a)); ctx.set_line_width(6); rrect(ctx, -170, -120, 340, 230, 26); ctx.stroke()
    ctx.set_source_rgba(0.3, 0.5, 0.75, a); rrect(ctx, -145, -98, 290, 186, 14); ctx.fill()
    ctx.set_line_width(6); ctx.set_source_rgba(*rgb(GOLD, a))
    ctx.move_to(-50, -120); ctx.line_to(-90, -180); ctx.move_to(50, -120); ctx.line_to(90, -180); ctx.stroke()
    ctx.restore()

def cape(ctx, x, y, s, T, col, a=1.0):
    """Bullfighter's cape on a stick, waving."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.35, 0.25, 0.15, a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-120, -130); ctx.line_to(130, -150); ctx.stroke()
    w1, w2 = 20 * math.sin(T * 3), 26 * math.sin(T * 3 + 1.3)
    ctx.move_to(-115, -128); ctx.line_to(125, -148)
    ctx.curve_to(140 + w1, -40, 110 + w2, 60, 135 + w2, 150)
    ctx.curve_to(60, 130 + w1, -40, 170 + w2, -110 + w1, 140)
    ctx.curve_to(-90 + w2, 40, -125, -40, -115, -128); ctx.close_path()
    g = cairo.LinearGradient(-120, -150, 120, 150); g.add_color_stop_rgba(0, *rgb(mul(col, 1.15), a)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.7), a))
    ctx.set_source(g); ctx.fill()
    ctx.restore()

def flag(ctx, x, y, col, a, T, fall=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(1.3 * eout(fall))
    ctx.set_source_rgba(0.85, 0.85, 0.85, a); ctx.set_line_width(8); ctx.move_to(0, 0); ctx.line_to(0, -300); ctx.stroke()
    w = 12 * math.sin(T * 4 + x)
    ctx.move_to(0, -300); ctx.curve_to(60, -310 + w, 110, -290 - w, 160, -300 + w); ctx.line_to(160, -200 + w)
    ctx.curve_to(110, -190 - w, 60, -210 + w, 0, -200); ctx.close_path()
    ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.restore()

def arena(ctx, T, st, y=1180):
    st["bg"].draw(ctx, T, glow_y=1000)
    g = cairo.LinearGradient(0, y, 0, y + 320); g.add_color_stop_rgba(0, 0.78, 0.6, 0.38, 0.9); g.add_color_stop_rgba(1, 0.3, 0.2, 0.12, 0)
    ctx.set_source(g); ctx.rectangle(0, y, W, 320); ctx.fill()
    ctx.set_source_rgba(0.95, 0.85, 0.65, 0.7); ctx.set_line_width(4); ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()

def bubbles(ctx, T, a=1.0, n=22, seed=4):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(60, W - 60); sp = r.uniform(40, 110); rad = r.uniform(5, 16)
        y = 1300 - ((T * sp + r.uniform(0, 900)) % 900)
        ctx.set_source_rgba(1, 1, 1, 0.25 * a); ctx.set_line_width(2.5); ctx.new_path(); ctx.arc(x + 8 * math.sin(T + i), y, rad, 0, 2 * math.pi); ctx.stroke()

def seabed(ctx, T, st):
    st["bg"].draw(ctx, T, glow_y=700)
    for i in range(6):
        x = 80 + i * 190; sw = 20 * math.sin(T * 1.5 + i)
        ctx.set_source_rgba(0.25, 0.65, 0.45, 0.55); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, 1290); ctx.curve_to(x + sw, 1220, x - sw, 1170, x + sw, 1110 - (i % 3) * 30); ctx.stroke()
    bubbles(ctx, T)

def desert(ctx, T, st, y=1180):
    st["bg"].draw(ctx, T, glow_y=900)
    glow(ctx, 170, 520, 220, (255, 220, 140), 0.45)
    ctx.set_source_rgba(1, 0.9, 0.6, 0.9); ctx.arc(170, 520, 60, 0, 2 * math.pi); ctx.fill()
    for k, (yy, col, amp) in enumerate(((y - 60, (196, 142, 84), 40), (y, (222, 172, 104), 26))):
        ctx.move_to(0, yy)
        for i in range(0, W + 21, 20): ctx.line_to(i, yy - amp * math.sin(i * 0.006 + k * 2))
        ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
        g = cairo.LinearGradient(0, yy - 40, 0, yy + 400); g.add_color_stop_rgba(0, *rgb(col, 0.95)); g.add_color_stop_rgba(1, *rgb(mul(col, 0.3), 0.0))
        ctx.set_source(g); ctx.fill()

def savanna(ctx, T, st, y=1180):
    st["bg"].draw(ctx, T, glow_y=950)
    for (tx, ts) in ((150, 1.0), (930, 0.7)):
        ctx.set_source_rgba(0.12, 0.1, 0.1, 0.55); ctx.set_line_width(14 * ts)
        ctx.move_to(tx, y); ctx.line_to(tx + 10 * ts, y - 230 * ts); ctx.stroke()
        _ellipse(ctx, tx + 10 * ts, y - 240 * ts, 130 * ts, 30 * ts); ctx.fill()
    g = cairo.LinearGradient(0, y, 0, y + 320); g.add_color_stop_rgba(0, 0.82, 0.66, 0.4, 0.95); g.add_color_stop_rgba(1, 0.3, 0.22, 0.12, 0)
    ctx.set_source(g); ctx.rectangle(0, y, W, 320); ctx.fill()

def egg(ctx, x, y, s, a=1.0, rot=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    g = cairo.LinearGradient(-30 * s, -40 * s, 30 * s, 40 * s); g.add_color_stop_rgba(0, 1, 0.98, 0.9, a); g.add_color_stop_rgba(1, 0.86, 0.8, 0.66, a)
    ctx.set_source(g); _ellipse(ctx, 0, 0, 34 * s, 44 * s); ctx.fill()
    ctx.restore()

def bottle(ctx, x, y, s, fill, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(1, 1, 1, 0.25 * a); rrect(ctx, -14, -30, 28, 60, 8); ctx.fill(); ctx.rectangle(-6, -40, 12, 12); ctx.fill()
    if fill > 0:
        ctx.set_source_rgba(*rgb(BLUE, a)); rrect(ctx, -14, 30 - 60 * fill, 28, 60 * fill, 8); ctx.fill()
    ctx.restore()

def bolt(ctx, x, y, s, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, 0, 160, (255, 220, 80), 0.5 * a)
    ctx.move_to(20, -110); ctx.line_to(-50, 10); ctx.line_to(0, 10); ctx.line_to(-20, 110); ctx.line_to(55, -20); ctx.line_to(5, -20); ctx.close_path()
    ctx.set_source_rgba(1, 0.86, 0.3, a); ctx.fill()
    ctx.restore()

def column(ctx, x, y, s, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgba(0.92, 0.88, 0.8, a)
    ctx.rectangle(-90, -20, 180, 30); ctx.fill(); ctx.rectangle(-80, -360, 160, 26); ctx.fill()
    ctx.move_to(-110, -380); ctx.line_to(110, -380); ctx.line_to(0, -450); ctx.close_path(); ctx.fill()
    for k in range(-2, 3): ctx.rectangle(k * 28 - 10, -334, 20, 314); ctx.fill()
    ctx.restore()

def rock(ctx, x, y, s, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-200, 0); ctx.curve_to(-210, -90, -120, -150, -20, -140); ctx.curve_to(90, -150, 190, -100, 200, 0); ctx.close_path()
    g = cairo.LinearGradient(0, -150, 0, 0); g.add_color_stop_rgba(0, 0.55, 0.52, 0.5, a); g.add_color_stop_rgba(1, 0.32, 0.3, 0.3, a)
    ctx.set_source(g); ctx.fill()
    ctx.restore()

def spectrum(ctx, x0, y, w, a, uv_a, human_a=0.0, uv_cross=0.0):
    if a <= 0: return
    uvw = w * 0.18
    g = cairo.LinearGradient(x0 + uvw, 0, x0 + w, 0)
    for k, col in enumerate(((120, 60, 255), (60, 120, 255), (60, 220, 120), (250, 230, 60), (255, 140, 40), (240, 50, 50))):
        g.add_color_stop_rgba(k / 5, *rgb(col, a))
    ctx.set_source(g); rrect(ctx, x0 + uvw, y, w - uvw, 60, 12); ctx.fill()
    if uv_a > 0:
        glow(ctx, x0 + uvw / 2, y + 30, 150, VIOLET, 0.6 * uv_a)
        ctx.set_source_rgba(*rgb(VIOLET, uv_a)); rrect(ctx, x0, y, uvw - 8, 60, 12); ctx.fill()
        font(ctx, 36, True); ctx.set_source_rgba(1, 1, 1, uv_a); ctx.move_to(x0 + uvw / 2 - tw(ctx, "UV") / 2, y + 44); ctx.show_text("UV")
    if human_a > 0:
        ctx.set_source_rgba(1, 1, 1, human_a); ctx.set_line_width(4)
        ctx.move_to(x0 + uvw, y + 90); ctx.line_to(x0 + w, y + 90); ctx.stroke()
        font(ctx, 32, True); s = "LO QUE VES TÚ"; ctx.move_to(x0 + uvw + (w - uvw) / 2 - tw(ctx, s) / 2, y + 140); ctx.show_text(s)
    cross(ctx, x0 + uvw / 2, y + 30, 50, uv_cross, w=12)


def build(EV):
    # ------------------------------------------------------------------ hook
    E = EV["hook"]
    def hook(ctx, t, T, st):
        savanna(ctx, T, st, y=1290)
        a_an = 1 - ap(t, E[4] - 0.1)
        pos = [(lambda tt: bat(ctx, 280, 600, 0.55, tt), 0.0), (lambda tt: goldfish(ctx, 800, 600, 0.9, tt), 0.45),
               (lambda tt: bull(ctx, 250, 1270, 0.55, tt), 0.9), (lambda tt: ostrich(ctx, 610, 1290, 0.5, tt), 1.35),
               (lambda tt: camel(ctx, 830, 1290, 0.48, tt), 1.8)]
        for fn, d in pos:
            k = ap(t, E[0] + d, 0.25) * a_an
            if k <= 0: continue
            faded(ctx, k, lambda: (ctx.save(), ctx.translate(0, 40 * (1 - eout((t - E[0] - d) / 0.4))), fn(T), ctx.restore()))
        stamp(ctx, t, E[3], "MENTIRA", y=980, t1=E[4] - 0.1)
        a5 = win(t, E[4], E[7] - 0.1)
        faded(ctx, a5, lambda: (big_number(ctx, t, E[5], "5", GOLD, y=820, size=320), big_text(ctx, "MITOS", 1090, 110, GOLD, ap(t, E[5] + 0.2))))
        faded(ctx, a5 * ap(t, E[6]), lambda: tag(ctx, W / 2, 1210, "VS. REALIDAD", GREEN, 1.0))
        qmark_teaser(ctx, T, ap(t, E[7]), lambda: silhouette(ctx, lambda: camel(ctx, 540, 1230, 0.75, T)), "#1")

    # ------------------------------------------------------------------ 5: bat
    E1 = EV["murcielago"]
    def murcielago(ctx, t, T, st):
        E = E1
        st["bg"].draw(ctx, T, glow_y=900); stars(ctx, T, n=60)
        glow(ctx, 860, 560, 180, (255, 235, 180), 0.25); ctx.set_source_rgba(1, 0.96, 0.85, 0.75); ctx.arc(860, 560, 44, 0, 2 * math.pi); ctx.fill()
        chapter_bar(ctx, t, 0, N)
        number_in(ctx, t, "#5", GOLD)
        # main bat: blindfold myth -> eyes open
        a_main = ap(t, E[1]) * (1 - ap(t, E[5] - 0.15))
        bf = 1 - ap(t, E[2] + 0.35, 0.5)
        zoom = 1 + 0.12 * ap(t, E[3], 1.5)
        bat(ctx, 540, 830 + 14 * math.sin(T * 2), 1.15 * zoom, T, a=a_main, blindfold=bf, eye_glow=ap(t, E[3]))
        myth_pill(ctx, t, E[1], E[2], "MITO: CIEGOS")
        stamp(ctx, t, E[2], "FALSO", y=1180, t1=E[3] + 0.5)
        label(ctx, t, E[3] + 0.6, "TODOS PUEDEN VER", col=GREEN, t1=E[5] - 0.15)
        # species grid
        a_sp = win(t, E[5], E[8] - 0.1)
        if a_sp > 0:
            for i in range(24):
                cx, cy = 190 + (i % 6) * 140, 520 + (i // 6) * 110
                k = ap(t, E[5] + i * 0.05, 0.2) * a_sp
                bat(ctx, cx, cy, 0.17, T + i * 0.3, a=k)
            n = int(1300 * eout((t - E[6]) / 1.0)) if t > E[6] else 0
            big_text(ctx, "+%s" % f"{n:,}".replace(",", "."), 1120, 150, GOLD, a_sp * ap(t, E[6]))
            label(ctx, t, E[6] + 0.2, "ESPECIES", t1=E[8] - 0.1)
        # fruit bat: no echolocation, uses its eyes
        a_fr = win(t, E[8], E[13] - 0.1)
        if a_fr > 0:
            fx = 360 + 30 * math.sin(T * 1.3)
            faded(ctx, a_fr, lambda: (
                bat(ctx, fx, 820, 0.8, T, eye_glow=ap(t, E[11])),
                ctx.set_source_rgba(1, 0.6, 0.2, 1), _ellipse(ctx, fx, 940, 36, 46), ctx.fill(),
                ctx.set_source_rgba(0.3, 0.7, 0.3, 1), _ellipse(ctx, fx + 10, 892, 18, 8, -0.5), ctx.fill()))
            for k in range(4):
                r = 60 + ((T * 120 + k * 50) % 200)
                ctx.set_source_rgba(1, 1, 1, a_fr * 0.6 * (1 - (r - 60) / 200)); ctx.set_line_width(6); ctx.new_path()
                ctx.arc(700, 820, r, -0.7, 0.7); ctx.stroke()
            cross(ctx, 800, 820, 90, a_fr * ap(t, E[10]))
            tag(ctx, 800, 1000, "ECOLOCACIÓN", RED, a_fr * ap(t, E[10]))
            label(ctx, t, E[11], "SE GUÍAN CON LA VISTA", col=GREEN, t1=E[13] - 0.1)
            label(ctx, t, E[8], "MURCIÉLAGO DE LA FRUTA", t1=E[11] - 0.05)
        # eye + UV spectrum
        a_uv = win(t, E[13], E[19] - 0.1)
        if a_uv > 0:
            eo = 0.3 + 0.7 * ap(t, E[13], 0.5)
            faded(ctx, a_uv, lambda: eye_icon(ctx, 540, 720, 2.6 + 0.2 * ap(t, E[14], 1.0), eo))
            glow(ctx, 540, 720, 260, VIOLET, 0.3 * a_uv * ap(t, E[15]))
            spectrum(ctx, 140, 1000, 800, a_uv * ap(t, E[15]), a_uv * ap(t, E[16]), a_uv * ap(t, E[17]), a_uv * ap(t, E[18]))
            label(ctx, t, E[16], "LUZ ULTRAVIOLETA", col=VIOLET, t1=E[19] - 0.1)
        # teaser: TV
        a_tv = ap(t, E[19])
        if a_tv > 0:
            tv_icon(ctx, 540, 820, 1.4 + 0.05 * math.sin(T * 3), a_tv, T)
            faded(ctx, a_tv, lambda: cape(ctx, 540, 830, 0.55, T, RED))
            big_text(ctx, "x1000", 1160, 90, GOLD, ap(t, E[22]))

    # ------------------------------------------------------------------ 4: bull
    E2 = EV["toro"]
    def toro(ctx, t, T, st):
        E = E2
        arena(ctx, T, st)
        chapter_bar(ctx, t, 1, N)
        number_in(ctx, t, "#4", GOLD)
        # bull vs red cape (myth), then cape turns dull (bull's view)
        a1 = ap(t, E[1]) * (1 - ap(t, E[9] - 0.15))
        dull = ap(t, E[7], 0.8)
        capecol = mix((220, 30, 40), (120, 116, 70), dull)
        if a1 > 0:
            stomp = math.sin(T * 6) * 0.5 + 0.5
            faded(ctx, a1 * (1 - win(t, E[4], E[7] - 0.1) * 0.85), lambda: (
                bull(ctx, 380, 1190, 0.95, T, p=0.0, run=0.0, head_low=0.6 * stomp * ap(t, E[2]) if t < E[3] else 0.2),
                cape(ctx, 880, 940, 1.0, T, capecol)))
        myth_pill(ctx, t, E[1], E[3], "MITO: EL ROJO LOS ENFURECE")
        stamp(ctx, t, E[3], "FALSO", y=760, t1=E[4] - 0.05)
        # red vs green -> same dull colour
        a2 = win(t, E[4], E[7] - 0.1)
        if a2 > 0:
            k = ap(t, E[6] + 0.2, 0.8)
            for x, col, name in ((330, (230, 40, 40), "ROJO"), (750, (60, 200, 80), "VERDE")):
                c2 = mix(col, (140, 130, 80), k)
                glow(ctx, x, 800, 220, c2, 0.4 * a2)
                ctx.set_source_rgba(*rgb(c2, a2)); ctx.arc(x, 800, 150 * pop(t, E[4]), 0, 2 * math.pi); ctx.fill()
                tag(ctx, x, 1020, name, (255, 255, 255), a2)
            big_text(ctx, "=", 840, 160, GOLD, a2 * k)
            label(ctx, t, E[6] + 0.2, "ASÍ LOS VE EL TORO", t1=E[7] - 0.1)
        label(ctx, t, E[7], "PARA ÉL, NO ES ROJA", col=GOLD, t1=E[9] - 0.15)
        # 2007 MythBusters
        a3 = win(t, E[9], E[12] - 0.1)
        if a3 > 0:
            tv_icon(ctx, 540, 1000, 1.2, a3 * ap(t, E[10]), T)
            big_text(ctx, "2007", 760, 190, GOLD, a3, s=pop(t, E[9]))
            label(ctx, t, E[10], "MYTHBUSTERS", t1=E[12] - 0.1)
        # three flags, bull charges all three
        a4 = win(t, E[12], E[16] - 0.1)
        if a4 > 0:
            run_k = clamp((t - E[14]) / (E[16] - E[14] - 0.2))
            bx = lerp(-150, 1250, run_k)
            for i, (fx, col) in enumerate(((330, (230, 40, 40)), (560, (60, 110, 230)), (790, (245, 245, 245)))):
                fa = a4 * ap(t, E[12] + i * 0.45)
                hit = clamp((bx + 220 - fx) / 120) if t > E[14] else 0
                flag(ctx, fx, 1180, col, fa, T, fall=hit)
                if 0 < hit < 1: glow(ctx, fx, 1000, 160, GOLD, 0.6 * a4)
            if t > E[14] - 0.4:
                bull(ctx, bx, 1190, 0.8, T, p=T * 2.2, run=1.0, head_low=1.0, a=a4)
                speed_lines(ctx, T, (255, 255, 255), a=0.3 * a4 * ap(t, E[14]))
            label(ctx, t, E[15], "EMBISTIÓ LAS 3", t1=E[16] - 0.1)
        # still person in red vs moving people
        a5 = win(t, E[16], E[22] - 0.1)
        if a5 > 0:
            person_icon(ctx, 820, 1180, 1.6, (230, 40, 40), a5 * ap(t, E[17]))
            tag(ctx, 820, 860, "QUIETO", RED, a5 * ap(t, E[18]))
            mv = ap(t, E[20] - 0.3)
            for k, (px, col) in enumerate(((280, (240, 240, 240)), (450, (90, 150, 240)))):
                xx = px + 40 * math.sin(T * 5 + k * 2) + 90 * mv * (1 + k * 0.4) * math.sin(T * 0.9 + k)
                person_icon(ctx, xx, 1180, 1.3, col, a5 * ap(t, E[16] + 0.2))
            prog = clamp((t - E[19]) / (E[21] - E[19] + 0.8))
            bull(ctx, lerp(-250, 120, prog), 1190, 0.6, T, p=T * 2.0, run=ap(t, E[19]), head_low=0.8, a=a5 * ap(t, E[19] - 0.3))
            label(ctx, t, E[20], "VA POR LOS QUE SE MUEVEN", col=GREEN, t1=E[22] - 0.1)
        # movement, not colour
        a6 = win(t, E[22], E[25] - 0.1)
        if a6 > 0:
            speed_lines(ctx, T, GOLD, a=0.5 * a6, ymin=600, ymax=900)
            big_text(ctx, "MOVIMIENTO", 820, 120, GREEN, a6 * ap(t, E[23]), x=W / 2 + 12 * math.sin(T * 10) * ap(t, E[23]))
            big_text(ctx, "COLOR", 1080, 90, RED, a6 * ap(t, E[24]))
            if t > E[24]:
                ctx.set_source_rgba(*rgb(RED, a6)); ctx.set_line_width(10)
                ctx.move_to(370, 1050); ctx.line_to(lerp(370, 710, ap(t, E[24] + 0.2, 0.3)), 1050); ctx.stroke()
        # teaser: speech bubble
        a7 = ap(t, E[25])
        if a7 > 0:
            s = pop(t, E[25])
            ctx.save(); ctx.translate(540, 820); ctx.scale(s, s)
            ctx.set_source_rgba(1, 1, 1, 0.92 * a7); rrect(ctx, -220, -130, 440, 230, 60); ctx.fill()
            ctx.move_to(-60, 98); ctx.line_to(-120, 170); ctx.line_to(10, 98); ctx.close_path(); ctx.fill()
            for k in range(3):
                ctx.set_source_rgba(0.1, 0.1, 0.15, a7 * (0.5 + 0.5 * math.sin(T * 6 - k))); ctx.arc(-80 + k * 80, -15, 22, 0, 2 * math.pi); ctx.fill()
            ctx.restore()

    # ------------------------------------------------------------------ 3: goldfish
    E3 = EV["pez"]
    def pez(ctx, t, T, st):
        E = E3
        seabed(ctx, T, st)
        chapter_bar(ctx, t, 2, N)
        number_in(ctx, t, "#3", GOLD)
        # myth: 3-second countdown
        a1 = ap(t, E[1]) * (1 - ap(t, E[5] - 0.15))
        if a1 > 0:
            goldfish(ctx, 540 + 80 * math.sin(T * 0.8), 760 + 20 * math.sin(T * 1.6), 1.6, T, a=a1, flip=math.cos(T * 0.8) < 0)
            ta = a1 * ap(t, E[2]) * (1 - ap(t, E[4]))
            if ta > 0:
                k = clamp((t - E[3]) / 3.0)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.set_source_rgba(1, 1, 1, 0.15 * ta); ctx.set_line_width(16); ctx.new_path(); ctx.arc(540, 1080, 110, 0, 2 * math.pi); ctx.stroke()
                ctx.set_source_rgba(*rgb(RED, ta)); ctx.new_path(); ctx.arc(540, 1080, 110, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - k)); ctx.stroke()
                font(ctx, 100, True); s = "%ds" % max(1, int(math.ceil(3 * (1 - k)))); ctx.set_source_rgba(1, 1, 1, ta)
                ctx.move_to(540 - tw(ctx, s) / 2, 1115); ctx.show_text(s)
        myth_pill(ctx, t, E[1], E[4], "MITO: MEMORIA DE 3 SEGUNDOS")
        stamp(ctx, t, E[4], "FALSO", y=1120, t1=E[5] - 0.05)
        # decades of research
        a2 = win(t, E[5], E[8] - 0.1)
        if a2 > 0:
            goldfish(ctx, 470, 760, 1.1, T, a=a2)
            ctx.set_source_rgba(1, 1, 1, a2); ctx.set_line_width(14); ctx.new_path(); ctx.arc(600, 740, 140, 0, 2 * math.pi); ctx.stroke()
            ctx.move_to(700, 840); ctx.line_to(800, 950); ctx.stroke()
            big_text(ctx, "DÉCADAS", 1140, 110, GOLD, a2 * ap(t, E[6]))
            label(ctx, t, E[7] - 0.3, "CIENTOS DE ESTUDIOS", t1=E[8] - 0.1)
        # lever -> food
        a3 = win(t, E[8], E[11] - 0.1)
        if a3 > 0:
            cyc = (t - E[8]) % 1.6; push = clamp(1 - abs(cyc - 0.8) / 0.4)
            goldfish(ctx, 380 + 90 * push, 820, 1.0, T, a=a3)
            ctx.set_source_rgba(0.75, 0.75, 0.8, a3); rrect(ctx, 660, 900, 160, 50, 12); ctx.fill()
            ctx.save(); ctx.translate(740, 900); ctx.rotate(-0.5 + 0.7 * push)
            ctx.set_source_rgba(*rgb(RED, a3)); ctx.set_line_width(16); ctx.move_to(0, 0); ctx.line_to(0, -200); ctx.stroke(); ctx.arc(0, -200, 26, 0, 2 * math.pi); ctx.fill()
            ctx.restore()
            if t > E[10]:
                for i in range(6):
                    py = 520 + ((t - E[10]) * 260 + i * 60) % 400
                    ctx.set_source_rgba(0.85, 0.55, 0.25, a3); ctx.arc(500 + i * 25, py, 9, 0, 2 * math.pi); ctx.fill()
            label(ctx, t, E[9], "PALANCA = COMIDA", t1=E[11] - 0.1)
        # maze + net
        a4 = win(t, E[11], E[14] - 0.1)
        if a4 > 0:
            ctx.set_source_rgba(1, 1, 1, 0.75 * a4 * (1 - ap(t, E[12]))); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for (x0, y0, x1, y1) in ((240, 520, 840, 520), (240, 520, 240, 1120), (840, 520, 840, 1000), (240, 1120, 840, 1120),
                                     (360, 640, 720, 640), (360, 640, 360, 1000), (480, 760, 840, 760), (480, 880, 720, 880), (360, 1000, 720, 1000)):
                ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
            path = [(300, 580), (780, 580), (780, 700), (420, 700), (420, 940), (780, 940), (780, 1060), (900, 1060)]
            k = clamp((t - E[11]) / (E[12] - E[11] + 0.3)) * (len(path) - 1)
            i = min(int(k), len(path) - 2); f = k - i
            fx, fy = lerp(path[i][0], path[i + 1][0], f), lerp(path[i][1], path[i + 1][1], f)
            esc = ap(t, E[12], 0.6)
            goldfish(ctx, lerp(fx, 760, esc), lerp(fy, 820, esc), lerp(0.45, 0.9, esc), T, a=a4)
            na = a4 * ap(t, E[12] + 0.1)
            if na > 0:
                nx = lerp(260, 420, clamp((t - E[12]) / 1.0)) - 200 * ap(t, E[13] + 0.3, 0.5)
                ctx.set_source_rgba(1, 1, 1, 0.7 * na); ctx.set_line_width(5)
                ctx.new_path(); ctx.arc(nx, 820, 140, math.pi * 0.5, math.pi * 1.5); ctx.stroke()
                for k2 in range(-3, 4):
                    ctx.move_to(nx, 820 + k2 * 38); ctx.line_to(nx - math.sqrt(max(0, 140 ** 2 - (k2 * 38) ** 2)), 820 + k2 * 38); ctx.stroke()
                ctx.set_line_width(10); ctx.move_to(nx, 680); ctx.line_to(nx - 260, 560); ctx.stroke()
            label(ctx, t, E[11], "LABERINTOS", t1=E[12] - 0.05)
            label(ctx, t, E[12], "ESCAPAN DE LA RED", col=GREEN, t1=E[14] - 0.1)
        # feeding side of the tank
        a5 = win(t, E[14], E[18] - 0.1)
        if a5 > 0:
            ctx.set_source_rgba(0.6, 0.85, 1, 0.15 * a5); rrect(ctx, 140, 540, 800, 620, 30); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.7 * a5); ctx.set_line_width(8); rrect(ctx, 140, 540, 800, 620, 30); ctx.stroke()
            side = ap(t, E[16], 0.4)
            glow(ctx, 280, 760, 240, GOLD, 0.5 * a5 * side)
            tx = lerp(700, 320, ap(t, E[16] + 0.3, 1.2))
            goldfish(ctx, tx + 20 * math.sin(T * 2), 840 + 10 * math.sin(T * 3), 0.9, T, a=a5, flip=t < E[16] + 1.5)
            for i in range(5):
                py = 560 + ((T * 90 + i * 70) % 300)
                ctx.set_source_rgba(0.85, 0.55, 0.25, a5 * side); ctx.arc(230 + i * 30, py, 9, 0, 2 * math.pi); ctx.fill()
            label(ctx, t, E[16], "SIEMPRE AQUÍ", t1=E[17] - 0.05)
            label(ctx, t, E[17], "TE ESPERAN", col=GREEN, t1=E[18] - 0.1)
        # 3 months
        a6 = win(t, E[18], E[21] - 0.1)
        if a6 > 0:
            mth = 1 + min(2, int(max(0, t - E[19]) / 0.6))
            ctx.save(); ctx.translate(540, 780); s = pop(t, E[18]); ctx.scale(s, s)
            ctx.set_source_rgba(1, 1, 1, a6); rrect(ctx, -170, -150, 340, 300, 30); ctx.fill()
            ctx.set_source_rgba(*rgb(RED, a6)); rrect(ctx, -170, -150, 340, 90, 30); ctx.fill(); ctx.rectangle(-170, -90, 340, 30); ctx.fill()
            font(ctx, 150, True); ctx.set_source_rgba(0.1, 0.1, 0.15, a6); s2 = str(mth); ctx.move_to(-tw(ctx, s2) / 2, 120); ctx.show_text(s2)
            ctx.restore()
            big_text(ctx, "MESES" if mth > 1 else "MES", 1110, 100, GOLD, a6 * ap(t, E[19]))
            label(ctx, t, E[20], "COMO MÍNIMO", t1=E[21] - 0.1)
        # x 2 million
        a7 = win(t, E[21], E[24] - 0.1)
        if a7 > 0:
            big_text(ctx, "x2.000.000", 820, 140, GOLD, a7 * ap(t, E[22]), s=pop(t, E[22]))
            big_text(ctx, "3 MESES  vs  3 s", 1050, 70, BLUE, a7)
        # teaser: ostrich
        qmark_teaser(ctx, T, ap(t, E[24]), lambda: silhouette(ctx, lambda: ostrich(ctx, 540, 1230, 0.85, T, head_down=1)), "#2")

    # ------------------------------------------------------------------ 2: ostrich
    E4 = EV["avestruz"]
    def avestruz(ctx, t, T, st):
        E = E4
        savanna(ctx, T, st)
        chapter_bar(ctx, t, 3, N)
        number_in(ctx, t, "#2", GOLD)
        def mound(x, y, a):
            if a <= 0: return
            ctx.set_source_rgba(0.84, 0.68, 0.42, a); _ellipse(ctx, x, y, 110, 40); ctx.fill()
        # myth: head in sand -> comes up
        a1 = ap(t, E[1]) * (1 - ap(t, E[7] - 0.15))
        if a1 > 0:
            hd = 1 - ap(t, E[4] + 0.3, 0.7)
            ostrich(ctx, 420, 1180, 1.05, T, head_down=hd, a=a1)
            mound(420 + 215 * 1.05, 1185, a1 * hd)
            ra = a1 * win(t, E[5], E[7] - 0.15)
            if ra > 0:
                for k in range(4):
                    r = 40 + ((T * 60 + k * 30) % 120)
                    ctx.set_source_rgba(*rgb(BLUE, ra * (1 - (r - 40) / 120))); ctx.set_line_width(6); ctx.new_path(); ctx.arc(820, 700, r, 0, 2 * math.pi); ctx.stroke()
                tag(ctx, 820, 700, "AIRE", BLUE, ra)
                cross(ctx, 820, 700, 110, ra * ap(t, E[6]))
        myth_pill(ctx, t, E[1], E[4], "MITO: ESCONDE LA CABEZA")
        stamp(ctx, t, E[4], "FALSO", y=760, t1=E[5] - 0.05)
        label(ctx, t, E[6], "SE ASFIXIARÍA", col=RED, t1=E[7] - 0.15)
        # digs a hole for its eggs, turns them with its beak
        a2 = win(t, E[7], E[15] - 0.1)
        if a2 > 0:
            hx = 380 + 215 * 1.0
            ctx.set_source_rgba(0.25, 0.17, 0.1, a2 * ap(t, E[8])); _ellipse(ctx, hx, 1190, max(1.0, 150 * ap(t, E[8], 0.6)), 36); ctx.fill()
            for i in range(4):
                egg(ctx, hx - 75 + i * 50, 1185, 0.75, a2 * ap(t, E[10] + i * 0.15), rot=1.4 + 0.4 * ap(t, E[13], 0.6) * math.sin(T * 3 + i))
            hd = ap(t, E[11], 0.6)
            ostrich(ctx, 380, 1180, 1.0, T, head_down=hd, a=a2)
            label(ctx, t, E[8], "UN HOYO PARA LOS HUEVOS", t1=E[11] - 0.05)
            # zoom inset
            ia = a2 * ap(t, E[12])
            if ia > 0:
                ctx.save(); ctx.set_source_rgba(0.1, 0.08, 0.06, 0.9 * ia); ctx.new_path(); ctx.arc(540, 640, 160, 0, 2 * math.pi); ctx.fill_preserve()
                ctx.set_source_rgba(*rgb(GOLD, ia)); ctx.set_line_width(6); ctx.stroke()
                for i in range(3):
                    egg(ctx, 470 + i * 70, 690, 1.0, ia, rot=1.4 + (t - E[12]) * 2.0 * (1 if i % 2 else -1) * ap(t, E[13]))
                ctx.set_source_rgba(*rgb(OSTRICH["skin"], ia)); ctx.set_line_width(26); ctx.move_to(560, 480); ctx.line_to(560, 590 + 10 * math.sin(T * 4)); ctx.stroke()
                ctx.set_source_rgba(0.93, 0.78, 0.58, ia); ctx.move_to(545, 590 + 10 * math.sin(T * 4)); ctx.line_to(560, 640 + 10 * math.sin(T * 4)); ctx.line_to(575, 590 + 10 * math.sin(T * 4)); ctx.close_path(); ctx.fill()
                ctx.restore()
                ctx.set_source_rgba(*rgb(GOLD, 0.5 * ia)); ctx.set_line_width(3); ctx.move_to(540, 800); ctx.line_to(hx, 1130); ctx.stroke()
            label(ctx, t, E[13], "VOLTEA LOS HUEVOS", col=GREEN, t1=E[15] - 0.1)
        # from far away
        a3 = win(t, E[15], E[18] - 0.1)
        if a3 > 0:
            ostrich(ctx, 470, 1180, 0.5, T, head_down=1.0, a=a3)
            mound(470 + 215 * 0.5, 1185, 0.0)
            ctx.set_source_rgba(1, 0.95, 0.85, 0.08 * a3); ctx.paint()
            ctx.set_source_rgba(*rgb(GOLD, a3)); ctx.set_line_width(6); ctx.set_dash([18, 14]); ctx.new_path(); ctx.arc(578, 1150, 90 * pop(t, E[16]), 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
            big_text(ctx, "?", 900, 200, GOLD, a3 * ap(t, E[16]), x=760)
            label(ctx, t, E[15], "DESDE LEJOS…", t1=E[18] - 0.1)
        # danger: lies flat, looks like a rock
        a4 = win(t, E[18], E[23] - 0.1)
        if a4 > 0:
            fl = ap(t, E[19], 0.6)
            ostrich(ctx, 400, 1180, 1.0, T, flat=fl, a=a4 * (1 - 0.85 * ap(t, E[22], 0.5)))
            rock(ctx, 470, 1185, 1.0, a4 * 0.9 * ap(t, E[22], 0.5))
            wa = a4 * (1 - ap(t, E[19] + 0.5))
            if wa > 0:
                ctx.set_source_rgba(*rgb(RED, wa)); ctx.move_to(820, 560); ctx.line_to(960, 800); ctx.line_to(680, 800); ctx.close_path(); ctx.fill()
                big_text(ctx, "!", 780, 150, (255, 255, 255), wa, x=820)
            label(ctx, t, E[19], "PEGADO AL SUELO", t1=E[21] - 0.05)
            label(ctx, t, E[21], "PARECE UNA ROCA", col=GREEN, t1=E[23] - 0.1)
        # ancient Rome
        a5 = win(t, E[23], E[25] - 0.1)
        if a5 > 0:
            for i, cx in enumerate((330, 540, 750)): column(ctx, cx, 1150, 1.0, a5 * ap(t, E[23] + i * 0.15))
            big_text(ctx, "ROMA", 640, 130, GOLD, a5 * ap(t, E[24]))
            label(ctx, t, E[24], "UN MITO DE HACE 2.000 AÑOS" if False else "UN MITO ANTIGUO", t1=E[25] - 0.1)
        qmark_teaser(ctx, T, ap(t, E[25]), lambda: silhouette(ctx, lambda: camel(ctx, 480, 1230, 0.8, T)), "#1")

    # ------------------------------------------------------------------ 1: camel
    E5 = EV["camello"]
    def camello(ctx, t, T, st):
        E = E5
        desert(ctx, T, st)
        chapter_bar(ctx, t, 4, N)
        number_in(ctx, t, "#1", GOLD)
        # myth: water in hump -> fat
        a1 = ap(t, E[1]) * (1 - ap(t, E[16] - 0.15))
        if a1 > 0:
            wtr = ap(t, E[2]) * (1 - ap(t, E[4] + 0.2))
            fat = ap(t, E[5])
            hump = 1.0 - 0.55 * clamp(0.5 + 0.5 * math.sin((t - E[13]) * 3)) * win(t, E[13], E[16] - 0.2)
            cx = 400 if t > E[7] - 0.2 else 500
            cx = lerp(500, 400, ap(t, E[7] - 0.3, 0.5))
            camel(ctx, cx, 1200, 0.95, T, hump=hump, xray=max(wtr, fat), kind="water" if wtr > 0.01 and t < E[5] else "fat", a=a1)
            myth_pill(ctx, t, E[1], E[4], "MITO: AGUA EN LA JOROBA")
            stamp(ctx, t, E[4], "FALSO", y=1120, t1=E[5] - 0.05)
            label(ctx, t, E[5], "GRASA", col=GOLD, t1=E[7] - 0.15)
            # 36 kg
            a2 = win(t, E[7], E[10] - 0.1)
            if a2 > 0:
                ctx.save(); ctx.translate(880, 600); s = pop(t, E[8]); ctx.scale(s, s)
                ctx.set_source_rgba(0.25, 0.27, 0.32, a2); ctx.move_to(-90, 80); ctx.line_to(-60, -40); ctx.line_to(60, -40); ctx.line_to(90, 80); ctx.close_path(); ctx.fill()
                ctx.set_line_width(14); ctx.set_source_rgba(0.25, 0.27, 0.32, a2); ctx.new_path(); ctx.arc(0, -55, 30, math.pi, 2 * math.pi); ctx.stroke()
                font(ctx, 60, True); ctx.set_source_rgba(1, 1, 1, a2); ctx.move_to(-tw(ctx, "36") / 2, 50); ctx.show_text("36")
                ctx.restore()
                big_text(ctx, "36 KG", 820, 100, GOLD, a2 * ap(t, E[8]), x=870)
                label(ctx, t, E[8], "DE GRASA", t1=E[10] - 0.1)
            # energy
            a3 = win(t, E[10], E[13] - 0.1)
            if a3 > 0:
                bolt(ctx, 830, 700 + 10 * math.sin(T * 3), 1.3 * pop(t, E[11]), a3 * ap(t, E[11]))
                for i in range(5):
                    k = ((t - E[11]) * 0.8 + i * 0.2) % 1.0
                    if t > E[11]:
                        ctx.set_source_rgba(1, 0.86, 0.36, a3 * (1 - k)); ctx.arc(lerp(420, 800, k), lerp(820, 700, k) - 80 * math.sin(k * math.pi), 14, 0, 2 * math.pi); ctx.fill()
                label(ctx, t, E[11], "DE GRASA A ENERGÍA", col=GOLD, t1=E[13] - 0.1)
            # hump changes size
            a4 = win(t, E[13], E[16] - 0.1)
            if a4 > 0:
                for i in range(3):
                    ctx.set_source_rgba(0.35, 0.7, 0.3, a4 * ap(t, E[15] + i * 0.15)); _ellipse(ctx, 760 + i * 70, 760, 30, 14, -0.6 + i * 0.6); ctx.fill()
                ctx.set_source_rgba(1, 1, 1, a4); ctx.set_line_width(6)
                yy = 600 + 40 * math.sin((t - E[13]) * 3)
                ctx.move_to(890, 560); ctx.line_to(890, 700); ctx.stroke()
                for d in (-1, 1): ctx.move_to(870, 630 + d * 70 - d * 20); ctx.line_to(890, 630 + d * 70); ctx.line_to(910, 630 + d * 70 - d * 20); ctx.stroke()
                label(ctx, t, E[14], "CAMBIA DE TAMAÑO", t1=E[16] - 0.1)
        # where is the water? -> blood
        a5 = win(t, E[16], E[19] - 0.1)
        if a5 > 0:
            big_text(ctx, "¿Y EL AGUA?", 660, 100, BLUE, a5, s=pop(t, E[16]))
            va = a5 * ap(t, E[17])
            if va > 0:
                ctx.set_source_rgba(0.6, 0.08, 0.12, va); rrect(ctx, 100, 880, 880, 160, 80); ctx.fill()
                for i in range(9):
                    x = 120 + ((T * 160 + i * 110) % 860)
                    ctx.set_source_rgba(0.95, 0.25, 0.3, va); _ellipse(ctx, x, 960 + 30 * math.sin(i * 2.1), 30, 20); ctx.fill()
                for i in range(4):
                    k = ((t - E[17]) * 0.7 + i * 0.25) % 1.0
                    drop(ctx, 300 + i * 160, lerp(740, 960, k), 0.3, BLUE, va * (1 - k))
            label(ctx, t, E[18], "EN LA SANGRE", col=RED, t1=E[19] - 0.1)
        # drinks 70+ litres at once
        a6 = win(t, E[19], E[23] - 0.1)
        if a6 > 0:
            ctx.set_source_rgba(0.3, 0.6, 0.95, 0.85 * a6); _ellipse(ctx, 620, 1200, 160, 30); ctx.fill()
            camel(ctx, 320, 1180, 0.85, T, drink=ap(t, E[19], 0.6), a=a6)
            lv = clamp((t - E[20]) / 2.2)
            ctx.set_source_rgba(1, 1, 1, 0.15 * a6); rrect(ctx, 860, 520, 120, 520, 30); ctx.fill()
            ctx.set_source_rgba(*rgb(BLUE, a6)); rrect(ctx, 860, 1040 - 520 * lv * 0.9, 120, 520 * lv * 0.9, 30); ctx.fill()
            big_text(ctx, "%d L" % int(70 * eout(lv)), 1150, 90, BLUE, a6 * ap(t, E[20]), x=920)
            label(ctx, t, E[20], "MÁS DE 70 LITROS", t1=E[23] - 0.1)
        # 140 bottles
        a7 = ap(t, E[23])
        if a7 > 0:
            for i in range(140):
                cx, cy = 180 + (i % 14) * 55, 560 + (i // 14) * 62
                f = clamp((t - E[24] - i * 0.018) / 0.25)
                bottle(ctx, cx, cy, 0.8, f, a7)
            big_text(ctx, "140", 1250, 110, GOLD, a7 * ap(t, E[24]), x=540)
            label(ctx, t, E[25], "BOTELLAS DE MEDIO LITRO", y=1340)

    return [
        ("hook", BG((70, 52, 40), (30, 22, 18), GOLD, 1), hook),
        ("murcielago", BG((24, 26, 60), (10, 10, 26), VIOLET, 2), murcielago),
        ("toro", BG((90, 40, 36), (36, 18, 16), (255, 120, 80), 3), toro),
        ("pez", BG((20, 80, 130), (8, 30, 60), BLUE, 4), pez),
        ("avestruz", BG((150, 96, 60), (60, 36, 24), GOLD, 5), avestruz),
        ("camello", BG((200, 120, 70), (90, 50, 30), (255, 200, 120), 6), camello),
        ("outro", BG((30, 30, 50), (12, 12, 22), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
