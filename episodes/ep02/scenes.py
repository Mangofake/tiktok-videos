"""Episode 2: ¿Sabías que…? El pulpo: 3 corazones, sangre azul, neuronas en los brazos."""
from render_lib import *

OCEAN = ((12, 44, 74), (4, 12, 24), (90, 200, 255))
ACC = (90, 200, 255)
RED = (214, 52, 60)
BLUE = (60, 150, 255)

def bubbles(ctx, T, n=18, seed=8):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(80, W - 80); sp = r.uniform(40, 110); y = H - ((T * sp + r.random() * H) % (H + 200))
        rad = r.uniform(4, 12)
        ctx.set_source_rgba(0.7, 0.9, 1, 0.25); ctx.set_line_width(2); ctx.arc(x + 8 * math.sin(T + i), y, rad, 0, 2 * math.pi); ctx.stroke()

def rays(ctx, T):
    for i in range(5):
        x = 150 + i * 200 + 40 * math.sin(T * 0.3 + i)
        g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.10); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
        ctx.set_source(g); ctx.move_to(x - 30, 0); ctx.line_to(x + 30, 0); ctx.line_to(x + 160, 1300); ctx.line_to(x - 60, 1300); ctx.close_path(); ctx.fill()

def sea(ctx, T, st):
    st["bg"].draw(ctx, T, glow_y=950); rays(ctx, T); bubbles(ctx, T)

def scene_hook(ctx, t, T, st, ev):
    sea(ctx, T, st)
    lit = 0.25 + 0.75 * ease((t - 0.2) / 1.2)
    octopus(ctx, W / 2, 1060, 1.0, T, alpha=lit)
    hearts_a = ease((t - ev[1]) / 0.3) * (1 - ease((t - ev[2] + 0.1) / 0.3))
    for k, hx in enumerate((W / 2 - 170, W / 2, W / 2 + 170)):
        a = hearts_a * ease((t - ev[1] - k * 0.18) / 0.25)
        if a > 0:
            beat = 1 + 0.08 * max(0, math.sin(T * 7 + k))
            glow(ctx, hx, 600, 110, RED, 0.4 * a); heart(ctx, hx, 610, 1.25 * beat * (0.6 + 0.4 * eback((t - ev[1] - k * 0.18) / 0.4)), RED, a)
    da = ease((t - ev[2]) / 0.3)
    if da > 0:
        glow(ctx, W / 2, 600, 200, BLUE, 0.5 * da); drop(ctx, W / 2, 600, 1.2 * (0.7 + 0.3 * eback((t - ev[2]) / 0.5)), BLUE, da)

def scene_corazones(ctx, t, T, st, ev):
    sea(ctx, T, st)
    ox, oy, s = W / 2, 1120, 1.05
    octopus(ctx, ox, oy, s, T)
    beat = lambda ph: 1 + 0.12 * max(0, math.sin(T * 6.5 + ph)) ** 3
    gills = ease((t - ev[1]) / 0.35); body = ease((t - ev[4]) / 0.35)
    for k, gx in enumerate((-95, 95)):
        if gills > 0:
            hx, hy = ox + gx * s, oy - 150 * s
            glow(ctx, hx, hy, 80, RED, 0.45 * gills); heart(ctx, hx, hy, 0.75 * beat(k) * gills, RED, gills)
    if body > 0:
        hx, hy = ox, oy - 230 * s
        glow(ctx, hx, hy, 120, RED, 0.5 * body); heart(ctx, hx, hy, 1.15 * beat(2) * body, RED, body)
    ta = ease((t - ev[3]) / 0.3) * (1 - ease((t - ev[4] + 0.2) / 0.3))
    tag(ctx, W / 2 - 250, 640, "BRANQUIAS ×2", ACC, ta); tag(ctx, W / 2 + 250, 640, "BRANQUIAS ×2", ACC, 0)
    tag(ctx, W / 2, 560, "2 CORAZONES · BRANQUIAS", ACC, ta)
    tag(ctx, W / 2, 560, "1 CORAZÓN · CUERPO", (255, 140, 140), ease((t - ev[5]) / 0.3))
    label(ctx, t, ev[0], "PULPO · 3 CORAZONES", col=ACC)

def scene_sangre(ctx, t, T, st, ev):
    sea(ctx, T, st)
    octopus(ctx, W / 2, 1270, 0.45, T, alpha=0.9)
    slide = eout((t - ev[1]) / 0.6)
    bx = W / 2 + 200 * slide
    a1 = ease((t - ev[0]) / 0.35)
    glow(ctx, bx, 720, 220, BLUE, 0.5 * a1); drop(ctx, bx, 720, 1.5 * (0.7 + 0.3 * eback((t - ev[0]) / 0.5)), BLUE, a1)
    tag(ctx, bx, 930, "PULPO · COBRE (Cu)", BLUE, ease((t - ev[1] - 0.2) / 0.3))
    a2 = ease((t - ev[2]) / 0.35)
    if a2 > 0:
        rx = W / 2 - 200
        glow(ctx, rx, 720, 200, RED, 0.4 * a2); drop(ctx, rx, 720, 1.5 * (0.7 + 0.3 * eback((t - ev[2]) / 0.5)), RED, a2)
        tag(ctx, rx, 930, "HUMANO · HIERRO (Fe)", RED, a2)
    label(ctx, t, ev[1], "HEMOCIANINA · PROTEÍNA CON COBRE", col=BLUE)

def scene_brazos(ctx, t, T, st, ev):
    sea(ctx, T, st)
    order = (3, 4, 2, 5, 1, 6, 0, 7)
    glows = [0] * 8
    for k, i in enumerate(order): glows[i] = ease((t - ev[1] - k * 0.12) / 0.3)
    octopus(ctx, W / 2, 1090, 1.0, T, arm_glow=glows)
    a = ease((t - ev[1]) / 0.3)
    if a > 0:
        s = 0.7 + 0.3 * eback((t - ev[1]) / 0.5)
        ctx.save(); ctx.translate(W / 2, 540); ctx.scale(s, s)
        glow(ctx, 0, -40, 220, (255, 214, 120), 0.35 * a)
        font(ctx, 170, True); txt = "2/3"; ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 20); ctx.show_text(txt)
        font(ctx, 30, True); sub = "DE SUS NEURONAS"; ctx.set_source_rgba(*rgb((255, 214, 120), a)); spaced(ctx, sub, -spaced_w(ctx, sub, 3) / 2, 75, 3)
        ctx.restore()
    label(ctx, t, ev[3], "NEURONAS EN LOS BRAZOS", col=(255, 214, 120))

def build(EV):
    return [
        ("hook", BG(*OCEAN, 11), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("corazones", BG((40, 20, 44), (10, 6, 16), (255, 110, 120), 12), lambda ctx, t, T, st: scene_corazones(ctx, t, T, st, EV["corazones"])),
        ("sangre", BG((10, 30, 80), (4, 8, 24), (80, 160, 255), 13), lambda ctx, t, T, st: scene_sangre(ctx, t, T, st, EV["sangre"])),
        ("brazos", BG((40, 32, 16), (10, 8, 6), (255, 200, 110), 14), lambda ctx, t, T, st: scene_brazos(ctx, t, T, st, EV["brazos"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
