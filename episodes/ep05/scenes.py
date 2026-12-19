"""Episode 5: Top 5 animales que más años viven (tortuga Jonathan, ballena de Groenlandia, tiburón de Groenlandia,
almeja Ming, esponja de vidrio)."""
from render_lib import *
from render_lib import _ellipse

GOLD = (240, 190, 90)
N = 5
GREEN = (150, 220, 140)
ICE = (150, 205, 255)
SHARK = (130, 170, 230)
TEAL = (110, 220, 200)
CYAN = (160, 235, 255)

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

def sea(ctx, T, st, rays=0.08, glow_y=900):
    st["bg"].draw(ctx, T, glow_y=glow_y)
    if rays > 0:
        for i in range(5):
            x = 150 + i * 200 + 40 * math.sin(T * 0.3 + i)
            g = cairo.LinearGradient(0, 0, 0, 1300); g.add_color_stop_rgba(0, 0.6, 0.85, 1, rays); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
            ctx.set_source(g); ctx.move_to(x - 30, 0); ctx.line_to(x + 30, 0); ctx.line_to(x + 160, 1300); ctx.line_to(x - 60, 1300); ctx.close_path(); ctx.fill()

def seafloor(ctx, y, col=(0.55, 0.5, 0.42), a=0.8):
    g = cairo.LinearGradient(0, y, 0, y + 300); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g); ctx.move_to(0, y)
    for x in range(0, W + 41, 40): ctx.line_to(x, y + 10 * math.sin(x * 0.01))
    ctx.line_to(W, y + 300); ctx.line_to(0, y + 300); ctx.close_path(); ctx.fill()

def bubbles(ctx, T, n=14, a=0.5, seed=5):
    r = random.Random(seed)
    for i in range(n):
        x0, sp, rr, off = r.uniform(80, W - 80), r.uniform(40, 90), r.uniform(4, 10), r.uniform(0, 1400)
        y = 1300 - (off + T * sp) % 900
        ctx.set_source_rgba(1, 1, 1, a * 0.5); ctx.set_line_width(2); ctx.arc(x0 + 10 * math.sin(T + i), y, rr, 0, 2 * math.pi); ctx.stroke()

def sparkle(ctx, T, a, n=60, seed=8):
    if a <= 0: return
    r = random.Random(seed)
    for i in range(n):
        x, y, ph = r.uniform(80, W - 80), r.uniform(480, 1250), r.uniform(0, 6)
        col = GOLD if i % 2 else (255, 255, 255)
        ctx.set_source_rgba(*rgb(col, a * (0.4 + 0.4 * math.sin(T * 5 + ph)))); ctx.arc(x, y - (T * 40 % 80), 4, 0, 2 * math.pi); ctx.fill()

def person_grid(ctx, t, t0, n, col, cols=8, x0=200, y0=640, dx=97, dy=150, s=0.5):
    for i in range(n):
        a = ap(t, t0 + i * 0.045, 0.2)
        if a <= 0: continue
        person_icon(ctx, x0 + (i % cols) * dx, y0 + (i // cols) * dy, s * (0.7 + 0.3 * eback(clamp((t - t0 - i * 0.045) / 0.3))), col, a)

def timeline_bar(ctx, t, t0, y, items, col, a):
    """items: [(x, year_txt, note, color)] markers along a line that draws from left to right."""
    if a <= 0: return
    p = eout((t - t0) / 0.8)
    ctx.set_source_rgba(1, 1, 1, 0.3 * a); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(110, y); ctx.line_to(110 + (W - 220) * p, y); ctx.stroke()
    for k, (x, yr, note, c) in enumerate(items):
        ka = ap(t, t0 + 0.3 + k * 0.5) * a
        if ka <= 0: continue
        glow(ctx, x, y, 70, c, 0.5 * ka)
        ctx.set_source_rgba(*rgb(c, ka)); ctx.arc(x, y, 16, 0, 2 * math.pi); ctx.fill()
        font(ctx, 64, True); ctx.set_source_rgba(1, 1, 1, ka); ctx.move_to(x - tw(ctx, yr) / 2, y - 50); ctx.show_text(yr)
        font(ctx, 30, True); w = spaced_w(ctx, note, 3); ctx.set_source_rgba(*rgb(c, ka)); spaced(ctx, note, x - w / 2, y + 70, 3)

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    sea(ctx, T, st, rays=0.05)
    seafloor(ctx, 1230, (0.3, 0.32, 0.4), 0.7)
    row = ap(t, e[6])
    # mysterious glowing sponge (the #1) on the right, pyramid on the left
    sp_a = (0.35 + 0.65 * ap(t, e[1], 0.6)) * (1 - 0.8 * row)
    zoom = lerp(0.9, 1.05, clamp(t / 6))
    glass_sponge(ctx, lerp(W / 2, 760, ap(t, e[2], 0.6)), 1230, zoom * 1.0, T, a=sp_a, grow=eout(t / 1.6))
    pa = win(t, e[2], e[6])
    if pa > 0:
        pyramid_icon(ctx, 300, 1230 - 200 * (1 - eout((t - e[2]) / 0.6)) * 0 , 1.1 * pop(t, e[2]), a=pa)
        glow(ctx, 300, 1130, 260, (232, 190, 110), 0.25 * pa)
        small_text(ctx, "PIRÁMIDES", 1300, 36, (232, 190, 110), pa, x=300)
    qmarks(ctx, T, win(t, e[4], e[6]), [(150, 620), (880, 660), (520, 560)])
    if row > 0:
        xs = [160, 350, 540, 730, 920]
        for k in range(5):
            a = ap(t, e[6] + 0.18 * k)
            last = k == 4
            dim = 1 - 0.55 * ap(t, e[8]) * (not last)
            cx, cy = xs[k], 760
            col = GOLD if last else CYAN
            gl = 1 + (0.8 * ap(t, e[8]) * (0.8 + 0.2 * math.sin(T * 5)) if last else 0)
            glow(ctx, cx, cy, 120 * gl, col, 0.35 * a * dim)
            ctx.set_source_rgba(0.05, 0.07, 0.12, 0.85 * a); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(*rgb(col, a * dim)); ctx.set_line_width(6); ctx.arc(cx, cy, 72, 0, 2 * math.pi); ctx.stroke()
            font(ctx, 70, True); s_ = "?" if (last and t > e[8]) else str(5 - k)
            ctx.set_source_rgba(1, 1, 1, a * dim); ctx.move_to(cx - tw(ctx, s_) / 2, cy + 25); ctx.show_text(s_)
        # hourglass-ish line under the row
        small_text(ctx, "AÑOS DE VIDA", 920, 40, CYAN, ap(t, e[7]))
    label(ctx, t, 0.5, "TOP 5 · LOS QUE MÁS AÑOS VIVEN", col=CYAN)

# ------------------------------------------------------------------ #5 tortuga
def island_map(ctx, t, T, a):
    if a <= 0: return
    cx, cy = W / 2, 800
    ctx.save()
    ctx.set_source_rgba(0.1, 0.35, 0.6, 0.9 * a); ctx.arc(cx, cy, 330, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.12 * a); ctx.set_line_width(2)
    for k in range(1, 4): ctx.arc(cx, cy, 330 * k / 4, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(cx - 330, cy); ctx.line_to(cx + 330, cy); ctx.move_to(cx, cy - 330); ctx.line_to(cx, cy + 330); ctx.stroke()
    # continents hint
    ctx.set_source_rgba(0.45, 0.65, 0.4, 0.8 * a)
    _ellipse(ctx, cx - 250, cy - 40, 90, 200, 0.3); ctx.fill()     # South America-ish
    _ellipse(ctx, cx + 260, cy - 80, 90, 210, -0.2); ctx.fill()    # Africa-ish
    # island pulse
    k = (T * 1.2) % 1
    ring(ctx, cx + 40, cy + 40, 20 + 70 * k, (255, 230, 140), a * (1 - k), 4)
    ctx.set_source_rgba(1, 0.85, 0.4, a); ctx.arc(cx + 40, cy + 40, 13, 0, 2 * math.pi); ctx.fill()
    ring(ctx, cx, cy, 330, CYAN, 0.6 * a, 5)
    ctx.restore()
    tag(ctx, cx + 40, cy - 30, "SANTA ELENA", GOLD, ap(t, 0) * a)

def old_photo(ctx, t, T, a, t0):
    if a <= 0: return
    ctx.save(); ctx.translate(W / 2, 800); ctx.rotate(-0.05 + 0.02 * math.sin(T)); s = pop(t, t0); ctx.scale(s, s)
    ctx.set_source_rgba(0.96, 0.93, 0.85, a); rrect(ctx, -330, -300, 660, 600, 10); ctx.fill()
    ctx.set_source_rgba(0.62, 0.5, 0.36, a); ctx.rectangle(-300, -270, 600, 480); ctx.fill()
    ctx.save(); ctx.rectangle(-300, -270, 600, 480); ctx.clip()
    ctx.set_source_rgba(0.5, 0.4, 0.28, a); ctx.rectangle(-300, 80, 600, 140); ctx.fill()
    ctx.push_group()
    tortoise(ctx, -20, 140, 0.75, T, p=0, walk=0, shell=(110, 90, 66), skin=(130, 115, 92))
    person_icon(ctx, 220, 140, 1.3, (70, 55, 40))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()
    font(ctx, 54, True); ctx.set_source_rgba(0.3, 0.22, 0.15, a); ctx.move_to(-tw(ctx, "1886") / 2, 275); ctx.show_text("1886")
    ctx.restore()

def scene_tortuga(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=1000)
    ground(ctx, 1240, T, 0, GREEN)
    chapter_bar(ctx, t, 0, N, col=GREEN)
    mapa = win(t, e[3], e[6] - 0.1)
    photo = win(t, e[13], e[16] - 0.1)
    gov = win(t, e[16], e[20] - 0.1)
    hide = max(mapa, photo, gov)
    walk_in = eout((t - 0.1) / 2.5)
    tx = lerp(-300, W / 2 - 40, walk_in)
    zoom = lerp(1.0, 1.25, ap(t, e[10], 0.8)) * (1 - 0.2 * ap(t, e[13]))
    tortoise(ctx, tx, 1240, zoom, T, p=T * 0.45, walk=1 - ap(t, 2.4, 0.6) + ap(t, e[20], 0.6), alpha=1 - hide)
    num_badge(ctx, t, 0.05, 5, GREEN)
    tag(ctx, W / 2 + 120, 760, "JONATHAN", GREEN, win(t, e[2], e[3]))
    island_map(ctx, t, T, mapa)
    stat(ctx, t, e[7], e[8] - 0.1, "1832", "AÑO DE NACIMIENTO (APROX.)", GREEN, y=700, size=190)
    stat(ctx, t, e[9], e[10] - 0.1, "194", "AÑOS · DICIEMBRE 2026", GOLD, y=700)
    if t > e[9]: sparkle(ctx, T, win(t, e[9], e[10]))
    crown(ctx, W / 2, 640, pop(t, e[10]), win(t, e[10] + 0.2, e[13]))
    small_text(ctx, "#1 EN TIERRA", 800, 48, GOLD, win(t, e[11], e[13]))
    old_photo(ctx, t, T, photo, e[13])
    if gov > 0:
        faded(ctx, gov, lambda: (person_grid(ctx, t, e[16] + 0.2, 31, (200, 230, 190), cols=8, x0=200, y0=700, dx=97, dy=150, s=0.55),
                                 big_text(ctx, "+30", 1290, 110, GREEN, ap(t, e[17]))))
    if t > e[20]:
        water(ctx, lerp(H + 50, 1150, eout((t - e[20]) / 1.5)), T, a=0.9)
    label(ctx, t, e[1], "#5 · TORTUGA GIGANTE · 194 AÑOS", col=GREEN, t1=e[3])
    label(ctx, t, e[3] + 0.3, "OCÉANO ATLÁNTICO SUR", col=CYAN, t1=e[6])
    label(ctx, t, e[16] + 0.2, "GOBERNADORES DE SANTA ELENA", col=GREEN, t1=e[20])

# ------------------------------------------------------------------ #4 ballena
def ice_surface(ctx, T, y=500):
    ctx.set_source_rgba(0.75, 0.88, 1, 0.12); ctx.rectangle(0, 0, W, y); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3); ctx.move_to(0, y)
    for x in range(0, W + 21, 20): ctx.line_to(x, y + 6 * math.sin(x * 0.02 + T * 2))
    ctx.stroke()
    for (x, w, h) in ((120, 220, 50), (480, 300, 64), (860, 240, 54)):
        xx = (x + T * 12) % (W + 300) - 150
        ctx.set_source_rgba(0.92, 0.97, 1, 0.9); rrect(ctx, xx - w / 2, y - h * 0.4, w, h, 14); ctx.fill()
        ctx.set_source_rgba(0.7, 0.85, 0.95, 0.5); rrect(ctx, xx - w / 2 + 10, y + h * 0.4, w - 20, h * 0.8, 14); ctx.fill()

def scene_ballena(ctx, t, T, st, e):
    sea(ctx, T, st, rays=0.06)
    ice_surface(ctx, T, 500)
    chapter_bar(ctx, t, 1, N, col=ICE)
    eye = win(t, e[4], e[6] - 0.1)
    cmp_ = win(t, e[8], e[11] - 0.1)
    harp = win(t, e[15], e[18] - 0.1)
    tl = win(t, e[18], e[21] - 0.1)
    tz = ap(t, e[21])
    hide = max(cmp_, tl, 0.7 * eye, harp * 0.6, 0.45 * win(t, e[7], e[8] - 0.1))
    swim = eout((t - 0.05) / 2.5)
    wx = lerp(-500, W / 2 + 30, swim) + 30 * math.sin(T * 0.4) + lerp(0, 900, ease((t - e[22]) / 2.0))
    zoom = lerp(0.95, 1.05, clamp(t / 10)) * (1 + 0.3 * ap(t, e[13], 0.8) * (1 - ap(t, e[18])))
    bowhead(ctx, wx, 900, 0.85 * zoom, T, a=1 - hide, harpoon=ap(t, e[16]) * (1 - ap(t, e[21])))
    num_badge(ctx, t, 0.05, 4, ICE)
    if t > e[2] and t < e[4]:
        r = random.Random(3)
        for i in range(18): snowflake(ctx, r.uniform(50, W - 50), (r.uniform(0, 500) + T * 60) % 480, r.uniform(8, 16), 0.6 * win(t, e[2], e[4]), T * 0.5 + i)
    if eye > 0:
        faded(ctx, eye, lambda: (glow(ctx, W / 2, 780, 300, ICE, 0.35), eye_icon(ctx, W / 2, 780, 2.3 * pop(t, e[4]), 1.0), ring(ctx, W / 2, 780, 230, ICE, 0.8, 6)))
    stat(ctx, t, e[7], e[8] - 0.1, "211", "AÑOS", GOLD, y=720)
    if cmp_ > 0:
        faded(ctx, cmp_, lambda: bars(ctx, t - e[8], [("Tortuga Jonathan", 194, GREEN), ("Ballena de Groenlandia", 211, ICE)], ICE, unit_max=230, y0=700))
    qmarks(ctx, T, win(t, e[11], e[13]), [(170, 680), (840, 720), (500, 1130)])
    small_text(ctx, "PRUEBA", 700, 70, GOLD, win(t, e[12], e[13]))
    tag(ctx, W / 2, 620, "2007 · ALASKA", ICE, win(t, e[13], e[15]))
    if harp > 0:
        faded(ctx, harp, lambda: (glow(ctx, W / 2 + 120, 760, 260, GOLD, 0.35),
                                  harpoon_icon(ctx, W / 2 + 260, 760 + 6 * math.sin(T * 2), 1.6 * pop(t, e[15]), 1.0, -0.15)))
        stat(ctx, t, e[17], e[18] - 0.1, "1890", "PUNTA DE ARPÓN", GOLD, y=1080, size=150)
    if tl > 0:
        timeline_bar(ctx, t, e[18], 800, [(250, "1890", "ARPÓN", GOLD), (830, "2007", "HALLAZGO", ICE)], ICE, tl)
        arrow_h(ctx, 290, 790, 1010, GOLD, ap(t, e[20]) * tl, "+100 AÑOS")
    teaser(ctx, t, T, e[22], "#3", col=SHARK)
    label(ctx, t, e[1], "#4 · BALLENA DE GROENLANDIA · 211 AÑOS", col=ICE, t1=e[13])
    label(ctx, t, e[13] + 0.2, "UN ARPÓN DE HACE MÁS DE UN SIGLO", col=GOLD, t1=e[21])

# ------------------------------------------------------------------ #3 tiburón
def lens_layers(ctx, t, T, t0, a):
    if a <= 0: return
    cx, cy = W / 2, 780
    glow(ctx, cx, cy, 320, SHARK, 0.35 * a)
    n = 9
    for i in range(n):
        k = ap(t, t0 + i * 0.12, 0.25)
        r = 250 - i * 26
        ctx.set_source_rgba(*rgb(mix((70, 110, 170), (200, 230, 255), i / n), 0.9 * a * k)); ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.fill()
    core = ap(t, t0 + 1.4)
    glow(ctx, cx, cy, 90, GOLD, 0.9 * a * core)
    ctx.set_source_rgba(*rgb(GOLD, a * core)); ctx.arc(cx, cy, 24, 0, 2 * math.pi); ctx.fill()
    tag(ctx, cx, cy + 320, "NÚCLEO DEL CRISTALINO", GOLD, a * core)

def ruler(ctx, t, T, t0, a):
    if a <= 0: return
    x0, y = 190, 820; w = 700
    ctx.set_source_rgba(0.95, 0.85, 0.5, 0.9 * a); rrect(ctx, x0, y, w, 90, 10); ctx.fill()
    ctx.set_source_rgba(0.2, 0.15, 0.05, a); ctx.set_line_width(3)
    for i in range(0, 11):
        xx = x0 + 30 + i * 64
        ctx.move_to(xx, y); ctx.line_to(xx, y + (45 if i % 5 == 0 else 28)); ctx.stroke()
    p = clamp((t - t0) / 1.6)
    ctx.set_source_rgba(*rgb(SHARK, a)); rrect(ctx, x0 + 30, y - 60, max(10, 64 * p), 36, 8); ctx.fill()
    arrow_h(ctx, x0 + 30, x0 + 94, y - 100, GOLD, a * ap(t, t0 + 0.6), None)
    big_text(ctx, "1 CM / AÑO", 1150, 100, SHARK, a * ap(t, t0 + 0.3))

def scene_tiburon(ctx, t, T, st, e):
    sea(ctx, T, st, rays=0.03, glow_y=850)
    bubbles(ctx, T, 10, 0.4)
    chapter_bar(ctx, t, 2, N, col=SHARK)
    lens = win(t, e[2], e[6] - 0.1)
    size = win(t, e[6], e[9] - 0.1)
    rul = win(t, e[12], e[15] - 0.1)
    hide = max(0.8 * lens, rul * 0.8, 0.6 * win(t, e[9], e[12] - 0.1), 0.6 * win(t, e[15], e[18] - 0.1))
    swim = eout((t - 0.05) / 3.0)
    sx = lerp(W + 500, W / 2, swim) + 20 * math.sin(T * 0.35)
    zoom = lerp(0.85, 1.1, clamp(t / 14)) * (1 - 0.25 * size)
    gl_shark(ctx, sx, 860 - 60 * size, zoom, T, a=1 - hide, flip=True)
    num_badge(ctx, t, 0.05, 3, SHARK)
    lens_layers(ctx, t, T, e[3], lens)
    if size > 0:
        L = 760 * 0.85 * 0.85
        arrow_h(ctx, W / 2 - L / 2, W / 2 + L / 2, 640, SHARK, size * ap(t, e[7]), "5 METROS")
        person_icon(ctx, W / 2 + L / 2 + 60, 1110, 1.5 * 0.85 * 0.85 * 0.9, (220, 230, 245), size * ap(t, e[7]))
    stat(ctx, t, e[9], e[10] - 0.1, "~400", "AÑOS", GOLD, y=720)
    stat(ctx, t, e[10] + 0.4, e[12] - 0.1, "272", "AÑOS COMO MÍNIMO", SHARK, y=720, size=190)
    ruler(ctx, t, T, e[13], rul)
    stat(ctx, t, e[17], e[18] - 0.1, "150", "AÑOS · SUS PRIMERAS CRÍAS", SHARK, y=720)
    if win(t, e[15], e[17]) > 0:
        faded(ctx, win(t, e[15], e[17]), lambda: (heart(ctx, W / 2, 740, 2.4 * pop(t, e[15]), (255, 120, 140)),))
    crown(ctx, W / 2, 620, pop(t, e[18]), win(t, e[18], e[21]))
    small_text(ctx, "VERTEBRADO MÁS LONGEVO", 780, 46, GOLD, win(t, e[18] + 0.3, e[21]))
    teaser(ctx, t, T, e[21], "#2", col=TEAL)
    qmarks(ctx, T, ap(t, e[24]), [(150, 600), (860, 640), (170, 1120), (850, 1100)])
    label(ctx, t, e[1], "#3 · TIBURÓN DE GROENLANDIA · ~400 AÑOS", col=SHARK, t1=e[21])

# ------------------------------------------------------------------ #2 almeja
def tree_rings(ctx, x, y, s, a, prog=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.75, 0.55, 0.32, a); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.45, 0.3, 0.16, a); ctx.set_line_width(3)
    for i in range(1, int(11 * prog) + 1): ctx.arc(2 * math.sin(i), 0, i * 10, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_width(6); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.stroke()
    ctx.restore()

def scene_almeja(ctx, t, T, st, e):
    sea(ctx, T, st, rays=0.07)
    seafloor(ctx, 1180)
    bubbles(ctx, T, 10, 0.4, seed=11)
    chapter_bar(ctx, t, 3, N, col=TEAL)
    mapa = win(t, e[3], e[5] - 0.1)
    tl = win(t, e[11], e[15] - 0.1)
    ming = win(t, e[15], e[18] - 0.1)
    sad = ap(t, e[18], 0.8) * (1 - ap(t, e[23]))
    hide = max(tl, mapa * 0.8)
    zoom = (1.0 + 0.5 * ap(t, e[5], 0.8) * (1 - ap(t, e[11]))) * pop(t, e[1])
    shake = 12 * math.sin(T * 40) * win(t, e[2], e[2] + 0.6, 0.1)
    col = mix((120, 92, 70), (110, 110, 115), sad)
    big = win(t, e[10], e[11] - 0.1)
    clam(ctx, W / 2 + shake, 900 + 170 * ming + 150 * big, 1.6 * zoom * (1 - 0.45 * ming) * (1 - 0.35 * big), T, a=(1 - hide) * ap(t, e[1] - 0.3),
         rings=ap(t, e[5], 1.8), glow_rings=ap(t, e[10]) * (1 - sad), col=col)
    num_badge(ctx, t, 0.05, 2, TEAL)
    if mapa > 0:
        faded(ctx, mapa, lambda: (big_text(ctx, "ISLANDIA", 760, 120, ICE, 1.0), small_text(ctx, "2006 · NORTE DEL ATLÁNTICO", 860, 40, ICE, 1.0),
                                  snowflake(ctx, 200, 600, 40, 0.8, T * 0.4), snowflake(ctx, 880, 620, 34, 0.7, -T * 0.4)))
    tree_rings(ctx, 860, 1110, 1.0 * pop(t, e[8]), win(t, e[8], e[10]))
    stat(ctx, t, e[10], e[11] - 0.1, "507", "AÑOS", GOLD, y=600, size=190)
    if t > e[10]: sparkle(ctx, T, win(t, e[10], e[11]))
    if tl > 0:
        timeline_bar(ctx, t, e[11], 800, [(270, "1492", "COLÓN", ICE), (810, "1499", "NACE LA ALMEJA", GOLD)], TEAL, tl)
    if ming > 0:
        def mg():
            ctx.save(); ctx.translate(W / 2, 640); s = pop(t, e[15]); ctx.scale(s, s)
            glow(ctx, 0, -30, 260, (230, 60, 60), 0.4)
            ctx.set_source_rgba(0.75, 0.12, 0.12, 0.9); rrect(ctx, -230, -120, 460, 180, 24); ctx.fill()
            ctx.set_source_rgba(*rgb(GOLD)); ctx.set_line_width(6); rrect(ctx, -230, -120, 460, 180, 24); ctx.stroke()
            font(ctx, 130, True); ctx.set_source_rgba(1, 0.92, 0.7, 1); ctx.move_to(-tw(ctx, "MING") / 2, 20); ctx.show_text("MING")
            ctx.restore()
        faded(ctx, ming, mg)
        small_text(ctx, "DINASTÍA MING · CHINA", 800, 38, GOLD, ming * ap(t, e[16]))
    tag(ctx, W / 2, 620, "2006", (200, 200, 210), win(t, e[19], e[23]))
    teaser(ctx, t, T, e[23], "#1", col=GOLD)
    label(ctx, t, e[1], "#2 · ALMEJA ISLANDESA · 507 AÑOS", col=TEAL, t1=e[23])

# ------------------------------------------------------------------ #1 esponja
def depth_gauge(ctx, t, t0, a):
    if a <= 0: return
    x = 150; y0, y1 = 520, 1180
    p = eout((t - t0) / 1.2)
    ctx.set_source_rgba(1, 1, 1, 0.15 * a); rrect(ctx, x - 10, y0, 20, y1 - y0, 10); ctx.fill()
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *rgb(ICE, a)); g.add_color_stop_rgba(1, *rgb((40, 40, 120), a))
    ctx.set_source(g); rrect(ctx, x - 10, y0, 20, max(20, (y1 - y0) * p), 10); ctx.fill()
    font(ctx, 30, True); ctx.set_source_rgba(1, 1, 1, 0.8 * a)
    for k, txt in enumerate(("0 m", "500 m", "1.000 m")):
        yy = y0 + (y1 - y0) * k / 2
        ctx.move_to(x + 30, yy + 10); ctx.show_text(txt)
        ctx.set_source_rgba(1, 1, 1, 0.4 * a); ctx.set_line_width(3); ctx.move_to(x - 22, yy); ctx.line_to(x + 22, yy); ctx.stroke(); ctx.set_source_rgba(1, 1, 1, 0.8 * a)
    glow(ctx, x, y0 + (y1 - y0) * p, 60, CYAN, 0.6 * a)

def scene_esponja(ctx, t, T, st, e):
    sea(ctx, T, st, rays=0.0, glow_y=1000)
    stars(ctx, T, n=50, seed=33)
    seafloor(ctx, 1240, (0.35, 0.33, 0.45), 0.8)
    chapter_bar(ctx, t, 4, N, col=GOLD)
    cmp_ = win(t, e[11], e[13] - 0.1)
    yrs = ap(t, e[16], 0.3) * (1 - ap(t, e[18] - 0.1))
    hist = ap(t, e[18] - 0.1)
    hide = max(0.85 * yrs, hist)
    sx = W / 2 + lerp(0, 120, ap(t, e[4], 0.6)) * (1 - ap(t, e[13], 0.6)) - 0 * cmp_
    zoom = lerp(0.95, 1.08, clamp(t / 12)) * (1 - 0.15 * cmp_)
    glass_sponge(ctx, sx, 1240, zoom, T, a=1 - hide, grow=eout((t - 0.05) / 2.2), layers=ap(t, e[13], 1.2) * (1 - ap(t, e[16])))
    num_badge(ctx, t, 0.05, 1, GOLD)
    tag(ctx, W / 2 + 230, 900, "ES UN ANIMAL", CYAN, win(t, e[2], e[4]))
    depth_gauge(ctx, t, e[6], win(t, e[4], e[11] - 0.1))
    tag(ctx, W / 2 + 120, 640, "MAR DE CHINA ORIENTAL", CYAN, win(t, e[4] + 0.3, e[6]))
    tag(ctx, W / 2 + 120, 640, "ESQUELETO", GOLD, win(t, e[9], e[11]))
    if cmp_ > 0:
        arrow_v(ctx, sx - 170, 1240 - 720 * zoom, 1240, GOLD, cmp_ * ap(t, e[12]), "2 M", right=False)
        person_icon(ctx, sx + 250, 1240, 1.4, (220, 230, 245), cmp_)
        small_text(ctx, "TÚ", 1290, 34, (220, 230, 245), cmp_, x=sx + 250)
    tree_rings(ctx, 860, 1100, 0.9 * pop(t, e[14]), win(t, e[14], e[16]))
    if yrs > 0:
        faded(ctx, yrs, lambda: (big_number(ctx, t, e[16], "11.000", GOLD, y=760, size=200), small_text(ctx, "AÑOS", 900, 54, GOLD, ap(t, e[16] + 0.2))))
        sparkle(ctx, T, yrs, n=90)
    if hist > 0:
        faded(ctx, hist, lambda: bars(ctx, t - e[18] + 0.1, [("Pirámides de Egipto", 4500, (232, 190, 110)), ("Escritura", 5200, ICE), ("Esponja de vidrio", 11000, GOLD)], GOLD, unit_max=11500, y0=660))
        small_text(ctx, "AÑOS ATRÁS (APROX.)", 1260, 36, GOLD, hist)
    label(ctx, t, e[1], "#1 · ESPONJA DE VIDRIO · ~11.000 AÑOS", col=GOLD)


def build(EV):
    return [
        ("hook", BG((20, 40, 70), (6, 10, 22), CYAN, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("tortuga", BG((40, 90, 80), (10, 24, 20), GREEN, 2), lambda ctx, t, T, st: scene_tortuga(ctx, t, T, st, EV["tortuga"])),
        ("ballena", BG((30, 70, 120), (6, 16, 34), ICE, 3), lambda ctx, t, T, st: scene_ballena(ctx, t, T, st, EV["ballena"])),
        ("tiburon", BG((16, 30, 64), (4, 6, 16), SHARK, 4), lambda ctx, t, T, st: scene_tiburon(ctx, t, T, st, EV["tiburon"])),
        ("almeja", BG((20, 80, 90), (6, 22, 26), TEAL, 5), lambda ctx, t, T, st: scene_almeja(ctx, t, T, st, EV["almeja"])),
        ("esponja", BG((30, 20, 70), (4, 4, 14), GOLD, 6), lambda ctx, t, T, st: scene_esponja(ctx, t, T, st, EV["esponja"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][4])),
    ]
