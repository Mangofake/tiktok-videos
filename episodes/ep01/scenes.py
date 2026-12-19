"""Episode 1 scenes: Top 3 animales más rápidos. Example of an episode's scenes.py.
build(EV) returns [(scene_name, BG, draw_fn(ctx, t, T))]; scene names must match script.json scene names.
EV[name] = list of local start times (s) of that scene's caption chunks, in order."""
from render_lib import *

def scene_hook(ctx, t, T, st, EV):
    st["bg"].draw(ctx, T, glow_y=1080)
    speed_lines(ctx, T, (180, 160, 255), a=0.22 + 0.25 * ease((t - EV["hook"][3]) / 0.5))
    ground(ctx, 1180, T, 520, (170, 150, 255))
    lit = lambda k: 0.35 + 0.65 * ease((t - k) / 0.3)
    v = EV["hook"][3]; up = ease((t - v) / 0.8)
    for (i, k) in ((0, 0.4), (1, 0.9)):
        ctx.push_group()
        sp = PRONG if i == 0 else CHEETAH
        quad(ctx, sp, 250 if i == 0 else 560, 1180, 0.62, T * (2.1 + 0.6 * i) + i * 0.3, 1.0, T)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(lit(k) * (1 - 0.5 * up))
    fx = lerp(860, 600, up); fy = lerp(1000, 760, eout((t - v) / 0.9))
    fs = lerp(0.55, 1.05, eout((t - v) / 0.9))
    glow(ctx, fx, fy, 260 * fs, (200, 180, 255), 0.4 * lit(1.4))
    ctx.push_group()
    falcon(ctx, fx, fy + 10 * math.sin(T * 6), fs, -0.12, 1.0, math.sin(T * 9))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(lit(1.4))
    label(ctx, t, 0.6, "TOP 3 · LOS MÁS RÁPIDOS", col=(190, 170, 255))


def scene_run(ctx, t, T, st, sp, n, name_t, label_txt, vmax_val, accent, rate, speed, extra=None, gs=2.3):
    st["bg"].draw(ctx, T, glow_y=1060)
    speed_lines(ctx, T, accent, a=0.28, speed=speed * 2.4)
    ground(ctx, 1200, T, speed, accent)
    ein = eout((t - 0.05) / 0.7)
    x = lerp(-250, W / 2 + 10, ein) + 14 * math.sin(T * 1.7)
    quad(ctx, sp, x, 1200, 1.0 if sp["horns"] else 1.15, T * rate, 1.0, T)
    num_badge(ctx, t, 0.05, n, accent)
    # gauge
    ga = ease((t - gs) / 0.3)
    if extra is not None: ga *= 1 - ease((t - extra["swap"]) / 0.3)
    val = vmax_val * eout((t - gs - 0.1) / 1.2)
    if t > gs: gauge(ctx, W / 2, 640, 190, val, 400, accent, ga)
    if extra is not None: extra["draw"](ctx, t, T)
    label(ctx, t, name_t, label_txt, col=accent)


def scene_falcon(ctx, t, T, st, EV):
    e = EV["halcon"]; g0 = e[3]; bt = e[4] - 0.25
    st["bg"].draw(ctx, T, glow_y=900, glow_a=0.32)
    accent = (120, 200, 255)
    dive = t < bt
    if dive:
        # vertical streaks (we fall through the sky)
        r = random.Random(5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        boost = 0.4 + 0.6 * ease((t - g0) / 0.6)
        for i in range(26):
            x = r.uniform(60, W - 60); L = r.uniform(120, 380); off = r.random() * 4000
            y = (-(T * 2600 * boost * r.uniform(0.7, 1.3)) - off) % (H + 600) - 300
            y = H - y
            lg = cairo.LinearGradient(0, y, 0, y + L)
            lg.add_color_stop_rgba(0, *rgb(accent, 0)); lg.add_color_stop_rgba(1, *rgb(accent, 0.35))
            ctx.set_source(lg); ctx.set_line_width(r.uniform(2, 4)); ctx.move_to(x - 0.4 * L * 0, y); ctx.line_to(x, y + L); ctx.stroke()
        k = eout(t / 1.0)
        fx = lerp(300, W / 2, k) + 10 * math.sin(T * 13); fy = lerp(-200, 690, k) + 8 * math.sin(T * 17)
        glow(ctx, fx, fy, 300, accent, 0.45)
        falcon(ctx, fx, fy, 1.55, math.pi / 2 * 0.82, 0.0, 0.0)
        num_badge(ctx, t, 0.05, 1, accent) if False else None
        ga = ease((t - g0) / 0.3) * (1 - ease((t - bt + 0.3) / 0.3))
        val = 389 * eout((t - g0 - 0.1) / 1.1)
        if ga > 0:
            # gauge pushed to bottom-left of falcon so it doesn't cover the bird
            gauge(ctx, W / 2, 1100, 170, val, 400, accent, ga, over=ease((t - g0 - 0.9) / 0.4))
        label(ctx, t, e[1], "#1 · HALCÓN PEREGRINO · 389 KM/H", col=accent, t1=bt - 0.2)
    else:
        bars(ctx, t - bt, [("Berrendo", 88, (214, 146, 78)), ("Guepardo", 110, (232, 184, 96)), ("Halcón peregrino", 389, accent)], accent, unit_max=400)
        label(ctx, t, bt + 0.1, "VELOCIDAD MÁXIMA · KM/H", col=accent)


def build(EV):
    EB, EG = EV["berrendo"], EV["guepardo"]
    return [
        ("hook", BG((40, 26, 80), (10, 10, 24), (150, 120, 255), 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV)),
        ("berrendo", BG((22, 56, 50), (8, 18, 18), (120, 220, 170), 2),
         lambda ctx, t, T, st: scene_run(ctx, t, T, st, PRONG, 3, EB[1], "#3 · BERRENDO · 88 KM/H", 88, (120, 220, 170), 2.2, 900, gs=EB[2])),
        ("guepardo", BG((84, 44, 18), (20, 12, 8), (255, 180, 90), 3),
         lambda ctx, t, T, st: scene_run(ctx, t, T, st, CHEETAH, 2, EG[1], "#2 · GUEPARDO · 110 KM/H", 110, (255, 180, 90), 2.9, 1300, gs=EG[2],
                                         extra=dict(swap=EG[5] - 0.1, draw=lambda c2, tt, TT: timer_ring(c2, tt, EG[5], (255, 180, 90))))),
        ("halcon", BG((18, 40, 84), (6, 10, 24), (120, 200, 255), 4), lambda ctx, t, T, st: scene_falcon(ctx, t, T, st, EV)),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][-1])),
    ]
