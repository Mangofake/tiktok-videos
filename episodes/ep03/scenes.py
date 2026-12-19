"""Episode 3: Top 5 animales con superpoderes reales (ajolote, pulpo, camarón mantis, tardígrado, medusa inmortal)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
N_ITEMS = 5

def sea_bg(ctx, T, st, rays_on=True):
    st["bg"].draw(ctx, T, glow_y=950)
    if rays_on:
        for i in range(5):
            x = 150 + i * 200 + 40 * math.sin(T * 0.3 + i)
            g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.08); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
            ctx.set_source(g); ctx.move_to(x - 30, 0); ctx.line_to(x + 30, 0); ctx.line_to(x + 160, 1300); ctx.line_to(x - 60, 1300); ctx.close_path(); ctx.fill()

def item_intro(ctx, t, n, col):
    num_badge(ctx, t, 0.05, n, col)

def appear(t, t0, d=0.3): return ease((t - t0) / d)

def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def punch_curve(t, hits):
    """1 at each hit time, quick retract."""
    v = 0.0
    for h in hits:
        k = t - h
        if 0 <= k < 0.08: v = max(v, k / 0.08)
        elif 0.08 <= k < 0.6: v = max(v, 1 - (k - 0.08) / 0.52)
    return v

def pin(ctx, x, y, s, col, a):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 60); ctx.curve_to(-45, 0, -45, -55, 0, -55); ctx.curve_to(45, -55, 45, 0, 0, 60); ctx.close_path()
    ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.arc(0, -18, 16, 0, 2 * math.pi); ctx.fill(); ctx.restore()

def sand(ctx, a):
    g = cairo.LinearGradient(0, 1240, 0, 1520); g.add_color_stop_rgba(0, 0.85, 0.75, 0.6, a); g.add_color_stop_rgba(1, 0.85, 0.75, 0.6, 0)
    ctx.set_source(g); ctx.rectangle(0, 1240, W, 280); ctx.fill()

def fish(ctx, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgba(0.95, 0.6, 0.25, a)
    ctx.save(); ctx.scale(1.0, 0.55); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.move_to(-50, 0); ctx.line_to(-95, -30); ctx.line_to(-95, 30); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, a); ctx.arc(30, -6, 5, 0, 2 * math.pi); ctx.fill(); ctx.restore()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    sea_bg(ctx, T, st)
    show_row = appear(t, e[5])
    jl = (0.25 + 0.75 * appear(t, e[2], 0.6)) * (1 - 0.75 * show_row)
    glow(ctx, W / 2, 760, 300, (255, 120, 160), 0.35 * jl)
    jellyfish(ctx, W / 2, 760, 1.6, T, a=jl)
    if t > e[1] and show_row < 1:
        font(ctx, 120, True)
        for k, (qx, qy) in enumerate(((260, 640), (820, 700), (300, 1060), (800, 1110))):
            qa = appear(t, e[1] + 0.2 * k) * (1 - show_row) * (0.5 + 0.3 * math.sin(T * 3 + k))
            ctx.set_source_rgba(1, 1, 1, qa); ctx.move_to(qx, qy); ctx.show_text("?")
    if show_row > 0:
        xs = [150, 345, 540, 735, 930]
        for k in range(5):
            a = appear(t, e[6] + 0.2 * k) * (1 - 0.6 * appear(t, e[8]) * (k < 4))
            if a <= 0: continue
            cx, cy = xs[k], 1000
            glow(ctx, cx, cy - 30, 110, GOLD if k == 4 else (120, 200, 255), 0.35 * a)
            ctx.save(); ctx.push_group()
            if k == 0: axolotl(ctx, cx + 10, cy, 0.38, T)
            elif k == 1: octopus(ctx, cx, cy + 10, 0.3, T)
            elif k == 2: mantis_shrimp(ctx, cx + 5, cy - 10, 0.33, T)
            elif k == 3: tardigrade(ctx, cx - 5, cy - 20, 0.4, T)
            else: jellyfish(ctx, cx, cy - 60, 0.45, T)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
            font(ctx, 40, True); s = f"#{5 - k}"; ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(cx - tw(ctx, s) / 2, 1180); ctx.show_text(s)
            if k < 4:
                ctx.set_source_rgba(0.02, 0.04, 0.08, 0.55 * a * (1 - appear(t, e[6] + 0.2 * k + 0.6))); ctx.arc(cx, cy - 30, 90, 0, 2 * math.pi); ctx.fill()
    if t > e[11] - 0.3:
        infinity(ctx, W / 2, 640, 1.3, GOLD, a=appear(t, e[11] - 0.3), prog=eout((t - e[11] + 0.3) / 1.0), width=18)
        glow(ctx, W / 2, 640, 220, GOLD, 0.3 * appear(t, e[11]))
    label(ctx, t, 0.4, "TOP 5 · SUPERPODERES REALES", col=GOLD)

# ------------------------------------------------------------------ #5 ajolote
def scene_ajolote(ctx, t, T, st, e):
    sea_bg(ctx, T, st)
    chapter_bar(ctx, t, 0, N_ITEMS, col=(255, 150, 190))
    organs = appear(t, e[11])
    place = appear(t, e[18])
    ax_y = lerp(1060, 1160, organs) ; ax_s = lerp(1.25, 1.0, organs)
    leg = 1.0
    if t > e[2]: leg = 0.0 if t < e[3] else eout((t - e[3]) / 2.6)
    ax_in = eout((t - 0.3) / 0.8)
    axolotl(ctx, lerp(-300, W / 2 - 40, ax_in), ax_y, ax_s, T, leg_grow=leg)
    if e[3] < t < e[3] + 3.2:
        lx = lerp(-300, W / 2 - 40, ax_in) + 75 * ax_s; ly = ax_y + 60 * ax_s
        for k in range(8):
            ang = T * 3 + k * 0.8; rr = 50 + 20 * math.sin(T * 5 + k)
            glow(ctx, lx + rr * math.cos(ang), ly + rr * math.sin(ang) * 0.6, 18, (255, 230, 150), 0.8 * (1 - (t - e[3]) / 3.2))
    if e[2] <= t < e[3]:
        tag(ctx, W / 2 + 40, 860, "¡PATA PERDIDA!", (255, 120, 120), appear(t, e[2]))
    chips = [("HUESOS", 5), ("MÚSCULOS", 6), ("NERVIOS", 7), ("DEDOS", 8)]
    for k, (txt, ci) in enumerate(chips):
        a = appear(t, e[ci]) * (1 - organs)
        tag(ctx, W / 2 + (-180 if k % 2 == 0 else 180), 560 + (k // 2) * 80, txt, (255, 170, 200), a)
    if organs > 0:
        for k, (ci, fn, txt) in enumerate(((12, "heart", "CORAZÓN"), (13, "spine", "MÉDULA"), (15, "brain", "CEREBRO"))):
            a = appear(t, e[ci]) * (1 - place); cx = 240 + k * 300
            if a <= 0: continue
            glow(ctx, cx, 640, 120, (255, 130, 170), 0.4 * a)
            if fn == "heart": heart(ctx, cx, 650, 1.5 * pop(t, e[ci]), (220, 50, 70), a)
            elif fn == "spine": spine_icon(ctx, cx, 655, 1.0 * pop(t, e[ci]), (255, 225, 210), a)
            else: brain_icon(ctx, cx, 645, 1.1 * pop(t, e[ci]), (255, 170, 195), a)
            tag(ctx, cx, 770, txt, (255, 170, 200), a)
    tag(ctx, W / 2, 870, "✓ SIN CICATRIZ".replace("✓ ", ""), (120, 230, 160), appear(t, e[17]) * (1 - place))
    if place > 0:
        pin(ctx, W / 2, 640, 1.4 * pop(t, e[18]), (230, 70, 90), place * (1 - appear(t, e[22])))
        tag(ctx, W / 2, 760, "XOCHIMILCO · CDMX", (255, 170, 200), appear(t, e[20]) * (1 - appear(t, e[22])))
    item_intro(ctx, t, 5, (255, 150, 190))
    label(ctx, t, e[1], "#5 · AJOLOTE · REGENERACIÓN", col=(255, 150, 190))

# ------------------------------------------------------------------ #4 pulpo
PALS = [OCTO,
        dict(top=(150, 120, 80), body=(196, 168, 120), belly=(230, 210, 170), sucker=(240, 225, 195)),
        dict(top=(70, 100, 70), body=(110, 140, 95), belly=(170, 190, 150), sucker=(200, 215, 185)),
        dict(top=(110, 60, 130), body=(160, 100, 180), belly=(210, 170, 220), sucker=(230, 205, 235))]
BGS = [(232, 112, 84), (196, 168, 120), (110, 140, 95), (160, 100, 180)]

def mix_pal(p, q, k):
    return {key: tuple(int(lerp(p[key][i], q[key][i], k)) for i in range(3)) for key in p}

def scene_pulpo(ctx, t, T, st, e):
    sea_bg(ctx, T, st)
    chapter_bar(ctx, t, 1, N_ITEMS, col=(90, 200, 255))
    camo = t >= e[6]
    pal = OCTO
    if camo:
        ph = (t - e[6]) / 1.1; i = int(ph) % 4; k = ease((ph % 1) / 0.25)
        pal = mix_pal(PALS[i], PALS[(i + 1) % 4], k)
        bgc = tuple(int(lerp(BGS[i][j], BGS[(i + 1) % 4][j], k)) for j in range(3))
        r = random.Random(3)
        for q in range(26):
            px, py, rr = r.uniform(80, 1000), r.uniform(900, 1400), r.uniform(40, 120)
            ctx.set_source_rgba(*rgb(mul(bgc, r.uniform(0.6, 1.0)), 0.55 * appear(t, e[6], 0.6))); _ellipse(ctx, px, py, rr, rr * 0.6); ctx.fill()
    blend = appear(t, e[19], 0.8) * 0.55
    octopus(ctx, W / 2, 1100, 1.0, T, palette=pal, alpha=1 - blend)
    for k in range(3):
        a = appear(t, e[2] + 0.15 * k) * (1 - appear(t, e[4]))
        if a > 0: heart(ctx, W / 2 - 150 + k * 150, 640, 1.1 * pop(t, e[2] + 0.15 * k), (220, 50, 70), a)
    da = appear(t, e[3]) * (1 - appear(t, e[4]))
    if da > 0: drop(ctx, W / 2 + 330, 640, 0.8, (60, 150, 255), da)
    ta = appear(t, e[9]) * (1 - appear(t, e[13]))
    if ta > 0:
        big_number(ctx, t, e[9], "0,2 s", (90, 200, 255), y=600, size=150)
        if t > e[11]:
            op = 1.0 if ((t - e[11]) % 0.9) > 0.18 else 0.1
            eye_icon(ctx, W / 2, 760, 0.9, op, appear(t, e[11]))
    if appear(t, e[15]) > 0:
        a = appear(t, e[15]) * (1 - appear(t, e[18]))
        eye_icon(ctx, W / 2, 640, 1.1, 1.0, a)
        ctx.set_source_rgba(1, 0.35, 0.35, a); ctx.set_line_width(10); ctx.move_to(W / 2 - 90, 560); ctx.line_to(W / 2 + 90, 720); ctx.stroke()
        tag(ctx, W / 2, 780, "NO VE LOS COLORES", (255, 140, 140), appear(t, e[17]) * (1 - appear(t, e[18])))
    tag(ctx, W / 2, 640, "CAMUFLADO", (120, 230, 160), appear(t, e[20]) * (1 - appear(t, e[22])))
    item_intro(ctx, t, 4, (90, 200, 255))
    label(ctx, t, e[1], "#4 · PULPO · CAMUFLAJE", col=(90, 200, 255))

# ------------------------------------------------------------------ #3 camarón mantis
def scene_mantis(ctx, t, T, st, e):
    sea_bg(ctx, T, st)
    chapter_bar(ctx, t, 2, N_ITEMS, col=(120, 230, 160))
    hits = [e[4] + 0.2, e[7] + 0.1, e[12], e[16], e[18] + 0.2, e[22]]
    p = punch_curve(t, hits)
    mx, my = 430, 1070
    cx, cy = mantis_shrimp(ctx, mx, my, 1.35, T, punch=p)
    for h in hits:
        k = t - h
        if 0.06 < k < 0.9:
            ka = 1 - k / 0.9
            ctx.set_source_rgba(1, 1, 1, 0.8 * ka); ctx.set_line_width(5)
            ctx.arc(cx, cy, 30 + 220 * k, 0, 2 * math.pi); ctx.stroke()
            if t > e[18]: glow(ctx, cx, cy, 160, (255, 255, 220), 1.0 * ka)
            r = random.Random(int(h * 100))
            for q in range(14):
                bx, by = cx + r.uniform(-60, 80), cy + r.uniform(-50, 50) - 160 * k
                ctx.set_source_rgba(0.8, 0.95, 1, 0.7 * ka); ctx.set_line_width(2.5); ctx.arc(bx, by, r.uniform(5, 14), 0, 2 * math.pi); ctx.stroke()
    ra = appear(t, e[2]) * (1 - appear(t, e[7]))
    if ra > 0:
        ctx.set_source_rgba(*rgb(GOLD, ra)); ctx.set_line_width(5)
        ctx.move_to(170, 1230); ctx.line_to(640, 1230); ctx.stroke()
        for x in (170, 640): ctx.move_to(x, 1210); ctx.line_to(x, 1250); ctx.stroke()
        tag(ctx, 405, 1180, "≈ 10 CM", GOLD, ra)
    ga = appear(t, e[8]) * (1 - appear(t, e[12]))
    if ga > 0: gauge(ctx, W / 2, 680, 170, 80 * eout((t - e[8]) / 1.0), 100, (120, 230, 160), ga)
    tag(ctx, W / 2, 870, "< 0,003 SEGUNDOS", (120, 230, 160), appear(t, e[10]) * (1 - appear(t, e[12])))
    tag(ctx, W / 2, 620, "EL AGUA HIERVE", (255, 180, 120), appear(t, e[13]) * (1 - appear(t, e[16])))
    tag(ctx, W / 2, 620, "BURBUJAS + LUZ", (255, 240, 180), appear(t, e[16]) * (1 - appear(t, e[20])))
    if t > e[20]:
        ca = appear(t, e[20]) * (1 - appear(t, e[24]))
        crack(ctx, 880, 1000, 0.7, eout((t - e[22]) / 0.4) if t > e[22] else 0, a=ca)
        tag(ctx, 760, 820, "VIDRIO DEL ACUARIO", (180, 220, 255), ca)
    item_intro(ctx, t, 3, (120, 230, 160))
    label(ctx, t, e[1], "#3 · CAMARÓN MANTIS · GOLPE", col=(120, 230, 160))

# ------------------------------------------------------------------ #2 tardígrado
def scene_tardigrado(ctx, t, T, st, e):
    space = appear(t, e[7], 0.8) * (1 - appear(t, e[13], 0.8))
    st["bg"].draw(ctx, T, glow_y=950)
    ctx.set_source_rgba(0.02, 0.02, 0.05, space); ctx.paint()
    if space > 0:
        ctx.push_group(); stars(ctx, T); ctx.pop_group_to_source(); ctx.paint_with_alpha(space)
        g = cairo.RadialGradient(W / 2, 2500, 900, W / 2, 2500, 1250)
        g.add_color_stop_rgba(0, 0.2, 0.5, 0.9, space); g.add_color_stop_rgba(0.92, 0.3, 0.6, 1, space); g.add_color_stop_rgba(1, 0.5, 0.8, 1, 0)
        ctx.set_source(g); ctx.arc(W / 2, 2500, 1250, 0, 2 * math.pi); ctx.fill()
        if t > e[12]:
            ra = appear(t, e[12]) * space
            for k in range(7):
                ang = 2.4 + k * 0.08
                ctx.set_source_rgba(1, 0.9, 0.3, 0.35 * ra); ctx.set_line_width(6)
                ctx.move_to(W, 300); ctx.line_to(W + 1400 * math.cos(ang), 300 + 1400 * math.sin(ang)); ctx.stroke()
            glow(ctx, W, 300, 260, (255, 230, 120), 0.8 * ra)
    ground_a = 1 - space
    if ground_a > 0:
        gg = cairo.LinearGradient(0, 1170, 0, 1520); gg.add_color_stop_rgba(0, 0.18, 0.4, 0.2, 0.9 * ground_a); gg.add_color_stop_rgba(1, 0.18, 0.4, 0.2, 0)
        ctx.set_source(gg); ctx.rectangle(0, 1170, W, 350); ctx.fill()
        for k in range(30):
            x = (k * 41) % W; ctx.set_source_rgba(0.3, 0.6, 0.3, 0.8 * ground_a); _ellipse(ctx, x, 1170, 30, 18); ctx.fill()
    chapter_bar(ctx, t, 3, N_ITEMS, col=(200, 180, 150))
    ty = lerp(1080, 820, space); rot = 0.4 * math.sin(T * 0.8) * space
    tardigrade(ctx, W / 2 + (0 if space else 40 * math.sin(T * 0.6)), ty, 1.25, T, rot=rot)
    tag(ctx, W / 2, 620, "< 1,5 MM", (200, 180, 150), appear(t, e[4]) * (1 - appear(t, e[7])))
    tag(ctx, W / 2, 560, "2007 · MISIÓN FOTON-M3", (200, 180, 150), appear(t, e[5]) * (1 - appear(t, e[8])))
    for k, (ci, txt) in enumerate(((9, "10 DÍAS"), (10, "VACÍO"), (12, "RADIACIÓN"))):
        tag(ctx, 250 + k * 290, 600, txt, (255, 220, 120), appear(t, e[ci]) * (1 - appear(t, e[13])))
    if e[13] < t < e[19]:
        k = (t - e[15]) / 0.7
        if 0 < k < 1: drop(ctx, W / 2 + 60, lerp(400, 950, k ** 2), 0.4, (80, 170, 255), 1.0)
        if t > e[17]:
            for q in range(3):
                tardigrade(ctx, 300 + q * 240, 1150, 0.35, T + q, rot=0)
        tag(ctx, W / 2, 620, "¡REVIVIERON!", (120, 230, 160), appear(t, e[14]) * (1 - appear(t, e[19])))
    if t > e[19]:
        a = appear(t, e[20]) * (1 - appear(t, e[23]))
        tag(ctx, W / 2 - 200, 620, "-200 °C", (120, 190, 255), a)
        tag(ctx, W / 2 + 200, 620, "+150 °C", (255, 120, 90), appear(t, e[21]) * (1 - appear(t, e[23])))
        if t > e[24]: big_number(ctx, t, e[24], "6000×", (200, 180, 150), y=640, size=150)
    if t > e[28]:
        ja = appear(t, e[28]) * 0.6
        jellyfish(ctx, W - 180, 560, 0.5, T, a=ja)
    item_intro(ctx, t, 2, (200, 180, 150))
    label(ctx, t, e[1], "#2 · TARDÍGRADO · INDESTRUCTIBLE", col=(200, 180, 150))

# ------------------------------------------------------------------ #1 medusa
def scene_medusa(ctx, t, T, st, e):
    sea_bg(ctx, T, st)
    chapter_bar(ctx, t, 4, N_ITEMS, col=GOLD)
    sick = appear(t, e[5]) * (1 - appear(t, e[9]))
    shrink = eout((t - e[9]) / 1.0) if t > e[9] else 0
    sink = eout((t - e[10]) / 1.0) if t > e[10] else 0
    to_polyp = appear(t, e[11], 0.6)
    loop = t > e[15]
    jy = lerp(800, 1150, sink)
    if not loop:
        ja = (1 - to_polyp) * (1 - 0.5 * sick)
        glow(ctx, W / 2, jy, 260, (255, 120, 160), 0.35 * ja)
        jellyfish(ctx, W / 2, jy, 1.4, T, a=ja, shrink=shrink)
        if to_polyp > 0:
            sand(ctx, 0.5 * to_polyp)
            polyp(ctx, W / 2, 1250, 1.6 * to_polyp, T, a=to_polyp)
            if t > e[13]:
                tag(ctx, W / 2, 620, "PÓLIPO = ETAPA BEBÉ", GOLD, appear(t, e[13]))
    else:
        cyc = ((t - e[15]) / 1.6) % 1.0
        k = 1 - abs(cyc * 2 - 1)
        sand(ctx, 0.5)
        polyp(ctx, W / 2, 1250, 1.6 * k, T, a=k)
        jellyfish(ctx, W / 2, 900, 1.2, T, a=1 - k)
        ctx.set_source_rgba(*rgb(GOLD, 0.8)); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(W / 2, 1000, 330, T * 2, T * 2 + 4.6); ctx.stroke()
        ia = appear(t, e[19])
        if ia > 0:
            glow(ctx, W / 2, 620, 240, GOLD, 0.4 * ia)
            infinity(ctx, W / 2, 620, 1.4, GOLD, a=ia, prog=eout((t - e[19]) / 1.0), width=20)
        if t > e[21]:
            fx = lerp(-200, W + 200, clamp((t - e[21]) / 3.5))
            fish(ctx, fx, 860, 1.1, appear(t, e[21]))
    sz = appear(t, e[2]) * (1 - appear(t, e[5]))
    if sz > 0:
        tag(ctx, W / 2, 600, "≈ 4,5 MM", GOLD, sz)
    for k, (ci, txt) in enumerate(((5, "HERIDA"), (6, "ENFERMA"), (7, "VIEJA"))):
        tag(ctx, 250 + k * 290, 600, txt, (255, 140, 140), appear(t, e[ci]) * (1 - appear(t, e[9])))
    item_intro(ctx, t, 1, GOLD)
    label(ctx, t, e[1], "#1 · MEDUSA INMORTAL", col=GOLD)

def build(EV):
    return [
        ("hook", BG((14, 40, 72), (4, 10, 22), (120, 160, 255), 31), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("ajolote", BG((60, 28, 52), (14, 8, 18), (255, 150, 190), 32), lambda ctx, t, T, st: scene_ajolote(ctx, t, T, st, EV["ajolote"])),
        ("pulpo", BG((12, 44, 74), (4, 12, 24), (90, 200, 255), 33), lambda ctx, t, T, st: scene_pulpo(ctx, t, T, st, EV["pulpo"])),
        ("mantis", BG((10, 52, 48), (4, 14, 14), (120, 230, 160), 34), lambda ctx, t, T, st: scene_mantis(ctx, t, T, st, EV["mantis"])),
        ("tardigrado", BG((40, 36, 28), (10, 9, 8), (200, 180, 150), 35), lambda ctx, t, T, st: scene_tardigrado(ctx, t, T, st, EV["tardigrado"])),
        ("medusa", BG((40, 22, 50), (8, 6, 16), (240, 190, 90), 36), lambda ctx, t, T, st: scene_medusa(ctx, t, T, st, EV["medusa"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), (240, 190, 90), 5), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])),
    ]
