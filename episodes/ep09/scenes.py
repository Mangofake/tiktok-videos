"""Episode 9: Top 5 los mejores saltadores del reino animal (canguro rojo, impala, rana de nariz puntiaguda, pulga, salivazo)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
RED = (255, 120, 80)
SAND = (240, 170, 90)
GREEN = (120, 220, 130)
TEAL = (90, 210, 200)
SKY = (130, 200, 255)
N = 5
GY = 1180  # ground line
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

def stat(ctx, t, t0, t1, num, unit, col, y=700, size=210):
    """Big number with a unit line under it; pops in at t0, fades at t1."""
    a = win(t, t0, t1)
    if a <= 0: return
    faded(ctx, a, lambda: (big_number(ctx, t, t0, num, col, y=y, size=size), small_text(ctx, unit, y + size * 0.35 + 70, 44, col, ap(t, t0 + 0.15))))

def ring(ctx, x, y, r, col, a, w=8):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()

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
    """Re-hook visual: glowing locked card with the next rank."""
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


def hop(t, t0, dur, x0, x1, gy, hgt):
    """Parabolic jump: returns (x, y, ph) with ph clamped 0..1."""
    ph = clamp((t - t0) / dur)
    return lerp(x0, x1, ph), gy - hgt * 4 * ph * (1 - ph), ph

def trail(ctx, ph, x0, x1, gy, hgt, col, a, n=40):
    if a <= 0 or ph <= 0: return
    ctx.set_source_rgba(*rgb(col, 0.7 * a)); ctx.set_line_width(5); ctx.set_dash([14, 14]); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(int(n * ph) + 1):
        p = i / n
        x, y = lerp(x0, x1, p), gy - hgt * 4 * p * (1 - p)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.stroke(); ctx.set_dash([])

def coil(ctx, x, y0, y1, w, col, a, n=6, lw=6):
    if a <= 0: return
    glow(ctx, x, (y0 + y1) / 2, 90, col, 0.5 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0)
    for i in range(1, n * 2 + 1):
        ctx.line_to(x + (w if i % 2 else -w), lerp(y0, y1, i / (n * 2)))
    ctx.line_to(x, y1); ctx.stroke()

def flipped(ctx, x, fn):
    ctx.save(); ctx.translate(x, 0); ctx.scale(-1, 1); ctx.translate(-x, 0); fn(); ctx.restore()

def ruler(ctx, x0, x1, y, n, col, a, txt):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, 0.25 * a)); rrect(ctx, x0 - 20, y - 10, x1 - x0 + 40, 70, 10); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85 * a); ctx.set_line_width(3)
    for i in range(n + 1):
        x = lerp(x0, x1, i / n); h = 36 if i % 5 == 0 else 20
        ctx.move_to(x, y - 10); ctx.line_to(x, y - 10 + h); ctx.stroke()
    font(ctx, 44, True); ctx.move_to(W / 2 - tw(ctx, txt) / 2, y + 120); ctx.show_text(txt)

def stem(ctx, T, a=1.0, x=540, y0=1300, y1=560):
    if a <= 0: return
    sw = 10 * math.sin(T * 0.8)
    ctx.set_source_rgba(0.35, 0.62, 0.3, a); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.curve_to(x - 20, (y0 + y1) / 2, x + 30 + sw, y1 + 120, x + sw, y1); ctx.stroke()
    for (ly, side, L) in ((1050, -1, 220), (880, 1, 200), (720, -1, 170)):
        ctx.save(); ctx.translate(x + side * 6, ly); ctx.rotate(side * (0.5 + 0.05 * math.sin(T + ly)))
        ctx.set_source_rgba(0.28, 0.56, 0.26, a)
        ctx.move_to(0, 0); ctx.curve_to(side * L * 0.4, -60, side * L * 0.8, -40, side * L, 0)
        ctx.curve_to(side * L * 0.8, 40, side * L * 0.4, 50, 0, 0); ctx.fill()
        ctx.set_source_rgba(0.5, 0.75, 0.4, 0.6 * a); ctx.set_line_width(3); ctx.move_to(0, 0); ctx.line_to(side * L * 0.95, 0); ctx.stroke()
        ctx.restore()

def building_jump(ctx, t, T, t0, a, col=GOLD):
    """Person jumping over a 60-floor building (hook + #1 callback)."""
    if a <= 0: return
    def d():
        building_icon(ctx, 560, GY, 170, 550 * eout((t - t0 + 0.6) / 0.7), floors=30)
        small_text(ctx, "60 PISOS", GY + 60, 40, col, ap(t, t0 + 0.3), x=560)
        x, y, ph = hop(t, t0 + 0.8, 2.0, 180, 930, GY, 630)
        trail(ctx, ph, 180, 930, GY, 630, col, 1)
        person_icon(ctx, x, y, 0.75, (255, 255, 255))
        glow(ctx, x, y - 60, 90, col, 0.3)
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(3); ctx.move_to(60, GY); ctx.line_to(W - 60, GY); ctx.stroke()
    faded(ctx, a, d)

def jump_card(ctx, x, y, r, col, a, draw, n=None, lock=False, T=0.0, hi=0.0):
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

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    stars(ctx, T, n=60)
    # 0..e6: froghopper teaser, then the person jumping a 60-floor building
    a0 = win(t, 0, e[3] - 0.1)
    if a0 > 0:
        glow(ctx, 540, 900, 300, GOLD, 0.35 * a0)
        froghopper(ctx, 540, 1000, 1.5 * pop(t, 0.1), T, ext=0.15 * (1 + math.sin(T * 3)) / 2, a=a0 * 0.95, pal=dict(HOPPER, body=(40, 34, 30), dark=(20, 16, 14), band=(70, 60, 50), eye=(240, 190, 90)))
        qmarks(ctx, T, a0 * ap(t, e[1]), [(220, 700), (800, 680)])
        small_text(ctx, "EL NÚMERO 1", 1250, 40, GOLD, a0 * ap(t, e[1]))
    building_jump(ctx, t, T, e[3] - 0.4, win(t, e[3] - 0.1, e[6]))
    ab = win(t, e[5], e[6]) 
    if ab > 0: big_text(ctx, "≈ 180 m", 620, 90, GOLD, ab, x=260)
    # lineup of the five jumpers
    row = ap(t, e[6])
    if row > 0:
        xs = [150, 345, 540, 735, 930]
        draws = [lambda x, y: kangaroo(ctx, x + 10, y + 75, 0.36, T, air=0.3),
                 lambda x, y: quad(ctx, IMPALA, x + 5, y + 70, 0.3, 0.2, 0.0, t=T),
                 lambda x, y: frog(ctx, x - 10, y + 40, 0.42, T),
                 lambda x, y: flea(ctx, x - 5, y + 50, 0.42, T)]
        for k in range(5):
            a = ap(t, e[7] - 0.4 + 0.2 * k) * (1 - ap(t, e[9] + 0.6) * (k < 4) * 0.7)
            last = k == 4
            hi = ap(t, e[9]) * (0.8 + 0.2 * math.sin(T * 5)) if last else 0
            cx, cy = xs[k], 800
            if last and t > e[9]:
                s = 1 + 0.5 * ap(t, e[9], 0.6)
                cx = lerp(930, 540, ap(t, e[9], 0.6)); cy = lerp(800, 860, ap(t, e[9], 0.6))
                jump_card(ctx, cx, cy, 82 * s, GOLD, a, None, n=None, lock=True, T=T, hi=hi)
            else:
                jump_card(ctx, cx, cy, 82, GOLD if last else SAND, a, (lambda d=draws[k] if k < 4 else None, x=cx, y=cy: d(x, y)) if k < 4 else None,
                          n=5 - k, lock=last, T=T)
        small_text(ctx, "LOS MEJORES SALTADORES", 1050, 44, SAND, ap(t, e[7]) * (1 - ap(t, e[9])))
    label(ctx, t, 0.4, "TOP 5 · SALTADORES DEL REINO ANIMAL", col=GOLD)

# ------------------------------------------------------------------ #5 canguro
def scene_canguro(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 0, N, col=RED)
    dur = st.get("dur", 28)
    # A: hopping intro
    aA = win(t, 0, e[2])
    if aA > 0:
        ground(ctx, GY, T, 300, SAND)
        ph = (t % 0.75) / 0.75
        kangaroo(ctx, 560, GY - 130 * math.sin(math.pi * ph), 1.05, T, air=math.sin(math.pi * ph), a=aA * ap(t, e[1] - 0.6))
        number_in(ctx, t, "#5", RED)
    # B: 2 m tall vs person
    aB = win(t, e[2], e[7])
    if aB > 0:
        def d():
            ground(ctx, GY, T, 0, SAND)
            z = lerp(1.0, 1.06, clamp((t - e[2]) / 4))
            kangaroo(ctx, 400, GY, 1.0 * z, T)
            person_icon(ctx, 760, GY, 2.0 * z, (255, 255, 255), a=0.8 * ap(t, e[5]))
            small_text(ctx, "1,7 m", GY + 60, 36, (255, 255, 255), ap(t, e[5]), x=760)
            arrow_v(ctx, 140, GY, GY - 400 * z, RED, ap(t, e[6] - 0.2), txt="2 m")
        faded(ctx, aB, d)
        tag(ctx, 540, 560, "EL MARSUPIAL MÁS GRANDE", RED, win(t, e[2] + 0.2, e[5]))
    # C: speed
    aC = win(t, e[7], e[10])
    if aC > 0:
        def d():
            ground(ctx, GY, T, 900, SAND); speed_lines(ctx, T, SAND, ymin=900, ymax=1150)
            ph = (t % 0.55) / 0.55
            kangaroo(ctx, 520, GY - 90 * math.sin(math.pi * ph), 0.65, T, air=math.sin(math.pi * ph))
            gauge(ctx, 540, 700, 170, 56 * eout((t - e[8]) / 1.0), 100, RED, 1)
        faded(ctx, aC, d)
    # D: vertical jump 1.8 m
    aD = win(t, e[10], e[13])
    if aD > 0:
        def d():
            ground(ctx, GY, T, 0, SAND)
            k = ((t - e[10] - 0.2) % 1.8) / 1.5
            hgt = 288 * 4 * min(k, 1) * (1 - min(k, 1)) if k < 1 else 0
            kangaroo(ctx, 540, GY - hgt, 0.8, T, air=clamp(math.sin(math.pi * min(k, 1)) * 1.4) if k < 1 else 0)
            ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_dash([10, 10]); ctx.set_line_width(3)
            ctx.move_to(220, GY - 288); ctx.line_to(860, GY - 288); ctx.stroke(); ctx.set_dash([])
            arrow_v(ctx, 880, GY, GY - 288, RED, ap(t, e[11]), txt="1,8 m", right=False)
        faded(ctx, aD, d)
    # E: record long jump 12.8 m, bus under the arc
    aE = win(t, e[13], e[19])
    if aE > 0:
        def d():
            ground(ctx, GY, T, 0, SAND)
            tag(ctx, 540, 580, "1951 · AUSTRALIA", RED, ap(t, e[13]))
            bus_icon(ctx, 130, GY, 820, a=ap(t, e[17]) * 0.95)
            tag(ctx, 540, 670, "AUTOBÚS ≈ 12 m", SAND, ap(t, e[18]))
            x, y, ph = hop(t, e[16] - 0.3, 1.8, 110, 960, GY, 330)
            trail(ctx, ph, 110, 960, GY, 330, RED, 1)
            air = clamp(math.sin(math.pi * ph) * 1.5) if 0 < ph < 1 else 0
            kangaroo(ctx, x, y, 0.36, T, air=air)
            arrow_h(ctx, 110, 960, GY + 70, RED, ap(t, e[16] + 1.3), txt="12,8 m")
        faded(ctx, aE, d)
    # F: springs + tail
    aF = win(t, e[19], e[23])
    if aF > 0:
        def d():
            ground(ctx, GY, T, 0, SAND)
            cyc = 0.5 - 0.5 * math.cos((t - e[19]) * 3.2)
            kangaroo(ctx, 600, GY - 60 * cyc, 1.15, T, air=0.15 + 0.5 * cyc)
            coil(ctx, 640, GY - 150, GY - 60 * cyc - 30, 22, SKY, ap(t, e[20] - 0.3), lw=7)
            glow(ctx, 380, GY - 60, 160, GOLD, 0.5 * ap(t, e[21]) * (0.7 + 0.3 * math.sin(T * 5)))
        faded(ctx, aF, d)
        tag(ctx, 760, 560, "RESORTES", SKY, ap(t, e[20]))
        tag(ctx, 300, 640, "EQUILIBRIO", GOLD, ap(t, e[21] + 0.2))
    teaser(ctx, t, T, e[23] + 0.2, "#4", col=SAND, y=800)
    label(ctx, t, e[1], "#5 · CANGURO ROJO", col=RED, t1=e[23])

def number_in(ctx, t, txt, col, t0=0.1, t1=1.6):
    faded(ctx, 1 - ap(t, t1), lambda: big_number(ctx, t, t0, txt, col, y=720))

# ------------------------------------------------------------------ #4 impala
def savanna(ctx, T, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(1, 0.75, 0.4, 0.14 * a); ctx.arc(900, 1010, 90, 0, 2 * math.pi); ctx.fill()
    acacia(ctx, 160, GY, 0.9, a=0.6 * a); acacia(ctx, 900, GY, 0.7, a=0.5 * a)

def impala_at(ctx, x, y, s, p, run, T, flip=False, a=1.0):
    def d(): quad(ctx, IMPALA, x, y, s, p, run, t=T)
    if flip: faded(ctx, a, lambda: flipped(ctx, x, d))
    else: faded(ctx, a, d)

def impala_jump(ctx, x, y, s, ph, T, flip=False, a=1.0):
    """impala mid-leap: tilt up on take-off, down on landing, legs tucked."""
    def d():
        ctx.save(); ctx.translate(x, y); ctx.rotate(lerp(-0.35, 0.35, ph) if 0 < ph < 1 else 0); ctx.translate(-x, -y)
        quad(ctx, IMPALA, x, y, s, 0.35 if 0 < ph < 1 else 0.0, 0.9 if 0 < ph < 1 else 0.05, t=T)
        ctx.restore()
    if flip: faded(ctx, a, lambda: flipped(ctx, x, d))
    else: faded(ctx, a, d)

def scene_impala(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=1000)
    savanna(ctx, T)
    chapter_bar(ctx, t, 1, N, col=SAND)
    aA = win(t, 0, e[5])
    if aA > 0:
        ground(ctx, GY, T, 120, SAND)
        impala_at(ctx, 560, GY, 0.95, t * 0.9, 0.25, T, a=aA * ap(t, e[1] - 0.6))
        number_in(ctx, t, "#4", SAND)
        tag(ctx, 540, 600, "SABANA AFRICANA", SAND, win(t, e[3], e[5]))
    aB = win(t, e[5], e[7])
    if aB > 0:
        def d():
            ground(ctx, GY, T, 1100, SAND); speed_lines(ctx, T, SAND, ymin=900, ymax=1150)
            quad(ctx, IMPALA, 540, GY, 0.6, t * 2.6, 1.0, t=T)
            gauge(ctx, 540, 700, 170, 90 * eout((t - e[6]) / 1.0), 100, SAND, 1)
        faded(ctx, aB, d)
    aC = win(t, e[7], e[9])
    if aC > 0:
        ground(ctx, GY, T, 0, SAND)
        impala_at(ctx, 540, GY, 0.8, 0, 0.0, T, a=aC)
        big_text(ctx, "SU ARMA:", 620, 80, SAND, aC * ap(t, e[7]))
        big_text(ctx, "EL SALTO", 740, 120, GOLD, aC * ap(t, e[8]))
    aD = win(t, e[9], e[14])
    if aD > 0:
        def d():
            ground(ctx, GY, T, 0, SAND)
            hoop_icon(ctx, 980, GY, 427, a=ap(t, e[11]))
            if t > e[12]: small_text(ctx, "ARO: 3,05 m", 640, 36, (255, 170, 100), ap(t, e[12]), x=860)
            k = ((t - e[9] - 0.2) % 2.2) / 1.7
            ph = min(k, 1.0)
            hgt = 420 * 4 * ph * (1 - ph)
            impala_jump(ctx, 470, GY - hgt, 0.6, ph if k < 1 else 1.0, T)
            ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_dash([10, 10]); ctx.set_line_width(3)
            ctx.move_to(160, GY - 420); ctx.line_to(820, GY - 420); ctx.stroke(); ctx.set_dash([])
            arrow_v(ctx, 140, GY, GY - 420, SAND, ap(t, e[10]), txt="3 m")
        faded(ctx, aD, d)
    aE = win(t, e[14], e[17])
    if aE > 0:
        def d():
            ground(ctx, GY, T, 0, SAND)
            x, y, ph = hop(t, e[14] - 0.1, 1.8, 130, 950, GY, 250)
            trail(ctx, ph, 130, 950, GY, 250, SAND, 1)
            impala_jump(ctx, x, y, 0.36, ph, T)
            arrow_h(ctx, 130, 950, GY + 70, SAND, ap(t, e[15]), txt="10 m")
        faded(ctx, aE, d)
    aF = win(t, e[17], e[22])
    if aF > 0:
        def d():
            ground(ctx, GY, T, 900, SAND); speed_lines(ctx, T, SAND, ymin=900, ymax=1150, a=0.25)
            quad(ctx, CHEETAH, 230 + 20 * math.sin(T * 2), GY, 0.5, t * 2.8, 1.0, t=T)
            k = (t - e[17]) / 0.9; i = int(k); ph = k - i
            xs = [700, 820, 640, 860, 700, 780, 660]
            x0, x1 = xs[i % 7], xs[(i + 1) % 7]
            hgt = 260 + 80 * (i % 2)
            impala_jump(ctx, lerp(x0, x1, ph), GY - hgt * 4 * ph * (1 - ph), 0.45, ph, T, flip=x1 < x0)
            if t > e[18]: tag(ctx, 230, 860, "DEPREDADOR", RED, ap(t, e[18]))
        faded(ctx, aF, d)
        qmarks(ctx, T, ap(t, e[19]) * aF, [(150, 720), (380, 640)])
    aG = win(t, e[22], e[26])
    if aG > 0:
        def d():
            ground(ctx, GY, T, 200, SAND)
            for k, (x, off, sc) in enumerate(((260, 0.0, 0.38), (560, 0.33, 0.45), (850, 0.66, 0.38))):
                q = ((t + off * 1.4) % 1.4) / 1.1; ph = min(q, 1)
                impala_jump(ctx, x, GY - 300 * 4 * ph * (1 - ph) * (q < 1), sc, ph if q < 1 else 1.0, T, flip=k == 2)
        faded(ctx, aG, d)
        tag(ctx, 540, 600, "SOLO POR DIVERSIÓN", GOLD, win(t, e[25] - 0.3, e[26]))
    aH = win(t, e[26], 99)
    if aH > 0:
        ground(ctx, GY, T, 0, SAND)
        s = lerp(0.8, 0.12, ap(t, e[27], 1.2))
        impala_at(ctx, 540, GY, s, 0, 0.0, T, a=aH * (1 - ap(t, e[28] + 0.4)))
        teaser(ctx, t, T, e[28] + 0.3, "#3", col=GREEN, y=800)
    label(ctx, t, e[1], "#4 · IMPALA", col=SAND, t1=e[26])

# ------------------------------------------------------------------ #3 rana
def scene_rana(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=1000)
    chapter_bar(ctx, t, 2, N, col=GREEN)
    aA = win(t, 0, e[6])
    if aA > 0:
        def d():
            ground(ctx, GY, T, 0, GREEN)
            z = lerp(1.6, 1.75, clamp(t / 6))
            frog(ctx, 520, GY - 60, z * pop(t, e[1] - 0.4), T)
            if t > e[4]:
                arrow_h(ctx, 330, 790, GY + 30, GREEN, ap(t, e[4]), txt="≈ 6 cm")
        faded(ctx, aA, d)
        number_in(ctx, t, "#3", GREEN)
    aC = win(t, e[6], e[12])
    if aC > 0:
        def d():
            ground(ctx, GY, T, 0, GREEN)
            tag(ctx, 540, 560, "1975 · CALIFORNIA", GREEN, ap(t, e[6]))
            if t > e[7]:
                trophy_icon(ctx, 540, 800, 0.9 * pop(t, e[7]), a=win(t, e[7], e[10]))
                small_text(ctx, "CONCURSO DE SALTO DE RANAS", 960, 36, GREEN, win(t, e[8], e[10]))
            x, y, ph = hop(t, e[10], 1.4, 110, 970, GY, 240)
            trail(ctx, ph, 110, 970, GY, 240, GREEN, 1)
            frog(ctx, x, y, 0.32, T, ext=clamp(math.sin(math.pi * ph) * 1.6) if 0 < ph < 1 else 0, a=ap(t, e[9]))
            arrow_h(ctx, 110, 970, GY + 70, GREEN, ap(t, e[11]), txt="5,35 m")
        faded(ctx, aC, d)
    aD = win(t, e[12], e[14])
    if aD > 0:
        def d():
            ground(ctx, GY, T, 0, GREEN)
            n = int(90 * clamp((t - e[12]) / 1.4))
            for i in range(n):
                x = 110 + i * (860 / 90)
                ctx.set_source_rgba(*rgb(GREEN, 0.9)); _ellipse(ctx, x + 4, GY - 10 - (i % 2) * 14, 4.5, 3); ctx.fill()
            big_text(ctx, "×90", 820, 240, GREEN, ap(t, e[12]))
            small_text(ctx, "SU PROPIO CUERPO", 920, 44, GREEN, ap(t, e[13]))
        faded(ctx, aD, d)
    aE = win(t, e[14], e[19])
    if aE > 0:
        def d():
            field_icon(ctx, 540, 1060, 760)
            x, y, ph = hop(t, e[15], 2.2, 140, 940, 1100, 560)
            trail(ctx, ph, 140, 940, 1100, 560, GREEN, 1)
            person_icon(ctx, x, y, 0.7, (255, 255, 255))
            small_text(ctx, "CASI 1,5 CANCHAS", 1260, 40, GREEN, ap(t, e[17]))
        faded(ctx, aE, d)
    if t > e[19]:
        teaser(ctx, t, T, e[19] + 0.1, "#2", col=TEAL, y=780)
        a = ap(t, e[21])
        paw_icon(ctx, 190, 1120, 0.18, col=TEAL, a=a); small_text(ctx, "PERRO", 1230, 36, TEAL, a, x=190)
        a = ap(t, e[22])
        paw_icon(ctx, 890, 1120, 0.15, col=TEAL, a=a); small_text(ctx, "GATO", 1230, 36, TEAL, a, x=890)
    label(ctx, t, e[1], "#3 · RANA DE NARIZ PUNTIAGUDA", col=GREEN, t1=e[19])

# ------------------------------------------------------------------ #2 pulga
def lens(ctx, x, y, r, a, T):
    if a <= 0: return
    glow(ctx, x, y, r * 1.4, TEAL, 0.25 * a)
    ctx.set_source_rgba(*rgb(TEAL, 0.08 * a)); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.85, 0.9, 0.95, a); ctx.set_line_width(16); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_width(34); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x + r * 0.72, y + r * 0.72); ctx.line_to(x + r * 1.05, y + r * 1.05); ctx.stroke()

def scene_pulga(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 3, N, col=TEAL)
    aA = win(t, 0, e[2])
    if aA > 0:
        lens(ctx, 520, 880, 330, aA, T)
        flea(ctx, 540, 1030, 1.35 * pop(t, e[1] - 0.3), T, a=aA * ap(t, e[1] - 0.5))
        number_in(ctx, t, "#2", TEAL)
    aB = win(t, e[2], e[5])
    if aB > 0:
        def d():
            ruler(ctx, 240, 840, 1060, 10, TEAL, 1, "1 cm")
            flea(ctx, 470, 1050, 0.62, T)
            big_text(ctx, "2–3 mm", 760, 130, TEAL, ap(t, e[3]))
        faded(ctx, aB, d)
    aC = win(t, e[5], e[11])
    if aC > 0:
        def d():
            ground(ctx, GY, T, 0, TEAL)
            k = (t - e[5]) % 2.4; x, y, ph = hop(k, 0.2, 1.1, 160, 930, GY, 520)
            trail(ctx, ph, 160, 930, GY, 520, TEAL, 1)
            flea(ctx, x, y, 0.16, T, ext=clamp(math.sin(math.pi * ph) * 2) if 0 < ph < 1 else 0)
            arrow_h(ctx, 160, 930, GY + 70, TEAL, ap(t, e[6]), txt="+30 cm")
            big_text(ctx, "×100", 560, 170, TEAL, ap(t, e[9]))
            small_text(ctx, "SU TAMAÑO", 640, 40, TEAL, ap(t, e[10]))
        faded(ctx, aC, d)
    aD = win(t, e[11], e[20])
    if aD > 0:
        def d():
            ground(ctx, GY, T, 0, TEAL)
            comp = ap(t, e[15], 0.8) * (1 - ap(t, e[17], 0.08))
            fly = ap(t, e[17], 0.5)
            y = GY - 900 * eout((t - e[17]) / 0.6) if t > e[17] else GY
            flea(ctx, 560, y + 40 * comp, 1.6, T, ext=fly, spring=(0.01 + comp) * ap(t, e[12]) if t < e[17] + 0.2 else 0)
            if t > e[17]:
                for i in range(6):
                    ang = i / 6 * 2 * math.pi
                    rr = 80 + 300 * clamp((t - e[17]) / 0.5)
                    ctx.set_source_rgba(*rgb(SKY, 0.7 * (1 - clamp((t - e[17]) / 0.6)))); ctx.set_line_width(6)
                    ctx.move_to(560 + rr * math.cos(ang), GY - 80 + rr * 0.5 * math.sin(ang)); ctx.line_to(560 + (rr + 60) * math.cos(ang), GY - 80 + (rr + 60) * 0.5 * math.sin(ang)); ctx.stroke()
            if t > e[19]:
                big_text(ctx, "¡CATAPULTA!", 760, 100, SKY, ap(t, e[19]))
        faded(ctx, aD, d)
        tag(ctx, 300, 600, "MÚSCULOS…", (255, 255, 255), win(t, e[11], e[12]))
        tag(ctx, 540, 600, "RESORTE: RESILINA", SKY, win(t, e[12], e[17]))
        tag(ctx, 540, 680, "GUARDA ENERGÍA", GOLD, win(t, e[16], e[17] + 0.3))
    aE = win(t, e[20], e[24])
    if aE > 0:
        def d():
            ground(ctx, GY, T, 0, TEAL)
            flea(ctx, 540, GY, 1.1, T)
            crown(ctx, 520, 760 + 10 * math.sin(T * 3), 0.7 * pop(t, e[21]), ap(t, e[21]))
            small_text(ctx, "CAMPEONA DEL SALTO", 560, 46, GOLD, ap(t, e[21]))
        faded(ctx, aE, d)
    aF = win(t, e[24], 99)
    if aF > 0:
        big_text(ctx, "2003", 760, 200, GOLD, aF)
        sil = dict(HOPPER, body=(30, 26, 24), dark=(14, 12, 10), band=(46, 40, 36), eye=(240, 190, 90), leg=(30, 26, 24))
        froghopper(ctx, 560, 1180, 1.3 * pop(t, e[26]), T, a=ap(t, e[26]), pal=sil)
        glow(ctx, 560, 1100, 260, GOLD, 0.25 * ap(t, e[26]))
        small_text(ctx, "UN RIVAL", 920, 52, GOLD, ap(t, e[27]))
        qmarks(ctx, T, ap(t, e[27]), [(180, 1050), (860, 1000)])
    label(ctx, t, e[1], "#2 · PULGA", col=TEAL, t1=e[24])

# ------------------------------------------------------------------ #1 salivazo
def scene_salivazo(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=950)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    shake = 0
    aA = win(t, 0, e[6])
    if aA > 0:
        def d():
            stem(ctx, T, a=ap(t, e[4] - 1.2), x=560)
            z = lerp(1.6, 1.75, clamp(t / 5))
            glow(ctx, 540, 900, 320, GOLD, 0.3 * (1 - ap(t, e[4] - 1.2)))
            hy = lerp(1000, 860, ap(t, e[4] - 1.2, 0.6))
            froghopper(ctx, lerp(540, 600, ap(t, e[4] - 1.2, 0.6)), hy, z * pop(t, e[1] - 0.3) * lerp(1, 0.62, ap(t, e[4] - 1.2, 0.6)), T, a=ap(t, e[1] - 0.5))
            if t > e[2] and t < e[4] + 0.2:
                arrow_h(ctx, 260, 820, 1130, GOLD, win(t, e[3] - 0.3, e[4] - 0.3), txt="≈ 6 mm")
        faded(ctx, aA, d)
        number_in(ctx, t, "#1", GOLD)
        tag(ctx, 540, 580, "PLANTAS Y JARDINES", GREEN, win(t, e[5], e[6]))
    aD = win(t, e[6], e[12])
    if aD > 0:
        def d():
            stem(ctx, T, x=560)
            nymph = dict(HOPPER, body=(150, 200, 110), dark=(90, 140, 70), band=(190, 230, 150), eye=(200, 80, 70), leg=(150, 200, 110))
            froghopper(ctx, 560, 900, 0.75, T, pal=nymph, a=1 - 0.6 * ap(t, e[8]))
            foam(ctx, 560, 840, 170, T, a=ap(t, e[7]), grow=eout((t - e[7]) / 1.4))
        faded(ctx, aD, d)
        tag(ctx, 820, 620, "ESPUMA", SKY, ap(t, e[8]) * aD)
        tag(ctx, 540, 1240, "SALIVAZO = PARECE SALIVA", GOLD, ap(t, e[10]) * aD)
    aE = win(t, e[12], e[16])
    if aE > 0:
        def d():
            ground(ctx, GY, T, 0, GOLD)
            k = (t - e[12] - 0.3) % 2.4 / 1.6; ph = min(k, 1)
            yy = GY - 700 * 4 * ph * (1 - ph) if k < 1 else GY
            froghopper(ctx, 540, yy, 0.35, T, ext=clamp(math.sin(math.pi * ph) * 1.8) if k < 1 else 0)
            ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_dash([10, 10]); ctx.set_line_width(3)
            ctx.move_to(200, GY - 700); ctx.line_to(880, GY - 700); ctx.stroke(); ctx.set_dash([])
            arrow_v(ctx, 160, GY, GY - 700, GOLD, ap(t, e[14] - 0.2), txt="70 cm")
        faded(ctx, aE, d)
    aF = win(t, e[16], e[20])
    if aF > 0:
        def d():
            big_text(ctx, "×100 SU CUERPO", 560, 70, GOLD, ap(t, e[16]))
            bars(ctx, (t - e[18] + 0.3) / 1.2, [("PULGA (ALTO)", 20, TEAL), ("SALIVAZO", 70, GOLD)], GOLD, unit_max=75, y0=760)
            small_text(ctx, "CENTÍMETROS DE ALTURA", 1200, 36, GOLD, ap(t, e[18]))
        faded(ctx, aF, d)
    aG = win(t, e[20], e[23])
    if aG > 0:
        shake = 10 * aG * ap(t, e[22]) * (1 - ap(t, e[23] - 0.3))
        ctx.save(); ctx.translate(shake * math.sin(T * 60), shake * math.cos(T * 47))
        def d():
            ground(ctx, GY, T, 0, GOLD)
            y = GY - 560 * eout((t - e[20] - 0.4) / 0.5) if t > e[20] + 0.4 else GY
            froghopper(ctx, 540, y, 0.9, T, ext=ap(t, e[20] + 0.3, 0.12))
            speed_lines(ctx, T, GOLD, ymin=500, ymax=1150, a=0.3 * ap(t, e[20] + 0.4))
            big_text(ctx, "400 G", 800, 230, GOLD, ap(t, e[22]))
        faded(ctx, aG, d)
        ctx.restore()
    aH = win(t, e[23], e[27])
    if aH > 0:
        def d():
            bars(ctx, (t - e[23]) / 1.4, [("ASTRONAUTA (COHETE)", 3, SKY), ("SALIVAZO", 400, GOLD)], GOLD, unit_max=410, y0=640)
            rocket_icon(ctx, 540, 1080, 0.55, T, a=ap(t, e[25]))
            small_text(ctx, "FUERZA G AL DESPEGAR", 1250, 36, GOLD, ap(t, e[23]))
        faded(ctx, aH, d)
    building_jump(ctx, t, T, e[28] - 0.2, win(t, e[27], e[33]))
    if t > e[29]: big_text(ctx, "TÚ", 600, 90, GOLD, win(t, e[29], e[33]), x=240)
    aJ = win(t, e[33], 99)
    if aJ > 0:
        def d():
            trophy_icon(ctx, 540, 720, 1.1 * pop(t, e[33]), a=1)
            froghopper(ctx, 540, 1180, 1.25, T, ext=0.1 * (1 + math.sin(T * 4)) / 2)
            crown(ctx, 620, 1010 + 8 * math.sin(T * 3), 0.45, ap(t, e[36]))
            small_text(ctx, "CAMPEÓN DEL SALTO", 920, 48, GOLD, ap(t, e[33] + 0.3))
        faded(ctx, aJ, d)
    label(ctx, t, e[1], "#1 · SALIVAZO", col=GOLD)

def build(EV):
    return [
        ("hook", BG((34, 26, 70), (8, 8, 20), GOLD, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("canguro", BG((120, 56, 34), (30, 14, 10), RED, 2), lambda ctx, t, T, st: scene_canguro(ctx, t, T, st, EV["canguro"])),
        ("impala", BG((150, 90, 40), (36, 20, 10), SAND, 3), lambda ctx, t, T, st: scene_impala(ctx, t, T, st, EV["impala"])),
        ("rana", BG((30, 80, 50), (6, 20, 12), GREEN, 4), lambda ctx, t, T, st: scene_rana(ctx, t, T, st, EV["rana"])),
        ("pulga", BG((20, 60, 70), (4, 14, 18), TEAL, 5), lambda ctx, t, T, st: scene_pulga(ctx, t, T, st, EV["pulga"])),
        ("salivazo", BG((60, 70, 30), (12, 14, 6), GOLD, 6), lambda ctx, t, T, st: scene_salivazo(ctx, t, T, st, EV["salivazo"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][4])),
    ]
