"""Episode 27: 5 datos increíbles sobre el hipopótamo (tamaño y velocidad, no sabe nadar, la boca más grande,
pariente de las ballenas, sudor rojo). Style neon. One shot per spoken sentence, crossfaded."""
import os, json
from render_lib import *
from render_lib import _ellipse

_S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "script.json")))
SENT = {}
for _sc in _S["scenes"]:
    _i, _l = 0, []
    for _se in _sc["sentences"]: _l.append(_i); _i += len(_se)
    SENT[_sc["name"]] = _l

GOLD = (240, 190, 90)
CYAN = (120, 220, 255)
CORAL = (255, 120, 100)
GREEN = (140, 225, 120)
RED = (235, 70, 60)
PURPLE = (190, 150, 255)
PINK = (255, 140, 170)
N = 5

def ap(t, t0, d=0.3): return ease((t - t0) / d)
def win(t, a, b, d=0.3): return ease((t - a) / d) * (1 - ease((t - b) / d))
def pop(t, t0): return 0.6 + 0.4 * eback((t - t0) / 0.45)

def faded(ctx, a, fn):
    if a <= 0: return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(a))

def zoom(ctx, cx, cy, z):
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def big_text(ctx, txt, y, size, col, a, x=W / 2):
    if a <= 0: return
    font(ctx, size, True)
    glow(ctx, x, y - size * 0.3, size * 1.6, col, 0.3 * a)
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y); ctx.show_text(txt)

def crossed(ctx, x, y, r, a, col=CORAL):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(x - r * 0.7, y + r * 0.7); ctx.line_to(x + r * 0.7, y - r * 0.7); ctx.stroke()

def check(ctx, x, y, r, a, col=GREEN):
    if a <= 0: return
    glow(ctx, x, y, r * 2, col, 0.4 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(r * 0.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r * 0.45, y); ctx.line_to(x - r * 0.1, y + r * 0.38); ctx.line_to(x + r * 0.5, y - r * 0.38); ctx.stroke()

def arrow(ctx, x0, y0, x1, y1, col, a, w=8):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.move_to(x1, y1); ctx.line_to(x1 - 30 * math.cos(ang - 0.5), y1 - 30 * math.sin(ang - 0.5))
    ctx.line_to(x1 - 30 * math.cos(ang + 0.5), y1 - 30 * math.sin(ang + 0.5)); ctx.close_path(); ctx.fill()

def follow_pill(ctx, t, t0, t1, T):
    a = win(t, t0, t1)
    if a <= 0: return
    s = pop(t, t0)
    ctx.save(); ctx.translate(W / 2, 540); ctx.scale(s, s)
    font(ctx, 52, True); txt = "+ SÍGUEME"; w = tw(ctx, txt) + 80
    glow(ctx, 0, 0, 300, (236, 60, 110), 0.5 * a * (0.8 + 0.2 * math.sin(T * 6)))
    ctx.set_source_rgba(*rgb((236, 60, 110), a)); rrect(ctx, -w / 2, -50, w, 100, 50); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 18); ctx.show_text(txt)
    ctx.restore()

def teaser(ctx, t, T, t0, txt, col=GOLD, y=820):
    a = ap(t, t0)
    if a <= 0: return
    s = pop(t, t0) * (1 + 0.04 * math.sin(T * 3.5))
    ctx.save(); ctx.translate(W / 2, y); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a)
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 30); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.new_path(); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ backdrops and props
def river_top(ctx, T, y=1000, a=1.0):
    """Water surface from y down (draw OVER the hippo for a half-submerged look)."""
    if a <= 0: return
    ctx.move_to(0, y)
    for i in range(0, W + 21, 20): ctx.line_to(i, y + 8 * math.sin(i * 0.02 + T * 2.2) + 4 * math.sin(i * 0.05 - T * 3))
    ctx.line_to(W, 1320); ctx.line_to(0, 1320); ctx.close_path()
    g = cairo.LinearGradient(0, y, 0, 1320); g.add_color_stop_rgba(0, 0.2, 0.45, 0.5, 0.92 * a); g.add_color_stop_rgba(1, 0.04, 0.12, 0.16, 0.0)
    ctx.set_source(g); ctx.fill()
    ctx.set_source_rgba(0.7, 0.95, 1, 0.5 * a); ctx.set_line_width(3)
    ctx.move_to(0, y)
    for i in range(0, W + 21, 20): ctx.line_to(i, y + 8 * math.sin(i * 0.02 + T * 2.2) + 4 * math.sin(i * 0.05 - T * 3))
    ctx.stroke()

def riverbed(ctx, T, surf=520, bed=1230):
    """Underwater view of a murky river: surface line at the top, sandy bottom, drifting specks."""
    g = cairo.LinearGradient(0, surf, 0, bed); g.add_color_stop_rgba(0, 0.16, 0.42, 0.44, 0.9); g.add_color_stop_rgba(1, 0.04, 0.14, 0.14, 0.9)
    ctx.set_source(g); ctx.rectangle(0, surf, W, bed - surf); ctx.fill()
    ctx.set_source_rgba(0.75, 0.95, 1, 0.6); ctx.set_line_width(4); ctx.move_to(0, surf)
    for i in range(0, W + 21, 20): ctx.line_to(i, surf + 6 * math.sin(i * 0.02 + T * 2))
    ctx.stroke()
    ctx.set_source_rgba(0.5, 0.42, 0.28, 0.9); ctx.move_to(0, bed)
    for i in range(0, W + 41, 40): ctx.line_to(i, bed - 10 * math.sin(i * 0.013 + 1))
    ctx.line_to(W, bed + 70); ctx.line_to(0, bed + 70); ctx.close_path(); ctx.fill()
    r = random.Random(9)
    for i in range(36):
        x = r.uniform(0, W); y = (r.uniform(surf, bed) - T * r.uniform(6, 16) - surf) % (bed - surf) + surf
        ctx.set_source_rgba(0.8, 1, 0.9, 0.22); ctx.arc(x, y, r.uniform(1.5, 3.2), 0, 2 * math.pi); ctx.fill()
    for i in range(5):     # reeds
        bx = 60 + i * 230; ctx.set_source_rgba(0.2, 0.45, 0.25, 0.7); ctx.set_line_width(8)
        ctx.move_to(bx, bed); ctx.curve_to(bx + 10 * math.sin(T + i), bed - 90, bx - 10, bed - 140, bx + 14 * math.sin(T * 1.3 + i), bed - 200); ctx.stroke()

def bubbles(ctx, x, y, T, a=1.0, n=7):
    if a <= 0: return
    for i in range(n):
        q = (T * 0.7 + i / n) % 1
        ctx.set_source_rgba(0.85, 1, 1, 0.7 * a * (1 - q)); ctx.set_line_width(3)
        ctx.new_path(); ctx.arc(x + 18 * math.sin(i * 2.1 + T * 2) * q, y - 320 * q, 6 + 8 * (i % 3), 0, 2 * math.pi); ctx.stroke()

def night_sky(ctx, T, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(0.02, 0.03, 0.08, 0.7 * a); ctx.rectangle(0, 430, W, 900); ctx.fill()
    r = random.Random(4)
    for i in range(60):
        x, y = r.uniform(0, W), r.uniform(450, 950)
        ctx.set_source_rgba(1, 1, 1, a * (0.4 + 0.4 * math.sin(T * 2 + i))); ctx.arc(x, y, r.uniform(1.5, 3), 0, 2 * math.pi); ctx.fill()
    moon_ball(ctx, 860, 600, 60, a)

def rhino(ctx, x, y, s, a=1.0, col=(118, 120, 130)):
    """Simple white-rhino silhouette facing right, feet at (x, y), ~560*s long."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgba(*rgb(col, a))
    for lx in (-180, -120, 110, 170): rrect(ctx, lx - 30, -150, 60, 150, 20); ctx.fill()
    _ellipse(ctx, -20, -230, 230, 120); ctx.fill()
    ctx.move_to(150, -300); ctx.curve_to(260, -300, 330, -200, 340, -130); ctx.line_to(250, -110); ctx.curve_to(200, -150, 160, -170, 140, -170); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb((230, 225, 210), a))
    ctx.move_to(300, -175); ctx.curve_to(330, -240, 340, -280, 345, -320); ctx.curve_to(340, -260, 350, -200, 335, -150); ctx.close_path(); ctx.fill()
    ctx.move_to(255, -215); ctx.line_to(268, -270); ctx.line_to(280, -205); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 160, -300, 16, 28, -0.4); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.05, a); ctx.arc(230, -230, 7, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def podium(ctx, x, y, w, h, num, col, a):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, 0.85 * a)); rrect(ctx, x - w / 2, y, w, h, 14); ctx.fill()
    font(ctx, 70, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, num) / 2, y + 85); ctx.show_text(num)

def grass_pile(ctx, x, y, s, a=1.0, T=0.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    r = random.Random(3)
    for i in range(40):
        bx = r.uniform(-110, 110); hh = r.uniform(60, 150) * (1 - abs(bx) / 160)
        ctx.set_source_rgba(0.35 + r.random() * 0.2, 0.7 + r.random() * 0.2, 0.3, a); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(bx, 0); ctx.curve_to(bx, -hh * 0.5, bx + 8 * math.sin(T * 2 + i), -hh * 0.8, bx + 14 * math.sin(T * 2 + i), -hh); ctx.stroke()
    ctx.restore()

def astronaut(ctx, x, y, s, T, a=1.0):
    """Little astronaut hopping, feet at (x, y)."""
    if a <= 0: return
    hop = abs(math.sin(T * 2.2)) * 60
    ctx.save(); ctx.translate(x, y - hop); ctx.scale(s, s)
    ctx.set_source_rgba(0.93, 0.94, 0.97, a)
    rrect(ctx, -26, -60, 22, 60, 10); ctx.fill(); rrect(ctx, 4, -60, 22, 60, 10); ctx.fill()
    rrect(ctx, -44, -150, 88, 100, 30); ctx.fill()
    rrect(ctx, -62, -140, 20, 70, 10); ctx.fill(); rrect(ctx, 42, -140, 20, 70, 10); ctx.fill()
    ctx.arc(0, -190, 50, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.2, 0.4, 0.7, a); _ellipse(ctx, 10, -192, 34, 26); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.6 * a); _ellipse(ctx, 0, -202, 10, 7); ctx.fill()
    ctx.set_source_rgba(0.75, 0.76, 0.8, a); rrect(ctx, -70, -150, 30, 80, 8); ctx.fill()
    ctx.restore()

def guitar(ctx, x, y, s, a=1.0, ang=0.0):
    """Acoustic guitar centred at (x, y), ~1000*s long (neck pointing up at ang=0)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb((210, 140, 70), a))
    ctx.arc(0, 260, 190, 0, 2 * math.pi); ctx.fill(); ctx.arc(0, 0, 150, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb((90, 50, 30), a)); ctx.arc(0, 90, 60, 0, 2 * math.pi); ctx.fill()
    rrect(ctx, -30, -500, 60, 500, 10); ctx.fill(); rrect(ctx, -45, -600, 90, 110, 16); ctx.fill()
    ctx.set_source_rgba(*rgb((60, 34, 20), a)); rrect(ctx, -70, 300, 140, 26, 8); ctx.fill()
    ctx.set_source_rgba(0.95, 0.95, 0.9, 0.8 * a); ctx.set_line_width(2.5)
    for k in range(-2, 4): ctx.move_to(k * 9 - 4, -560); ctx.line_to(k * 9 - 4, 312); ctx.stroke()
    ctx.restore()

def tusk_closeup(ctx, x, y, h, a=1.0):
    """One lower hippo canine standing up from (x, y), height h."""
    if a <= 0: return
    glow(ctx, x, y - h / 2, h * 0.6, (255, 240, 210), 0.25 * a)
    ctx.set_source_rgba(*rgb((250, 244, 228), a))
    ctx.move_to(x - h * 0.16, y); ctx.curve_to(x - h * 0.2, y - h * 0.5, x - h * 0.05, y - h * 0.9, x + h * 0.12, y - h)
    ctx.curve_to(x + h * 0.08, y - h * 0.55, x + h * 0.16, y - h * 0.2, x + h * 0.16, y); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb((214, 92, 112), a)); rrect(ctx, x - h * 0.35, y - 10, h * 0.7, 50, 25); ctx.fill()

def text_card(ctx, x, y, txt, col, a, size=60):
    if a <= 0: return
    font(ctx, size, True); w = tw(ctx, txt) + 70
    ctx.set_source_rgba(0.05, 0.06, 0.1, 0.85 * a); rrect(ctx, x - w / 2, y - size, w, size * 1.6, 24); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(5); rrect(ctx, x - w / 2, y - size, w, size * 1.6, 24); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y + size * 0.3); ctx.show_text(txt)

def dolphin(ctx, x, y, s, T, a=1.0, col=(120, 150, 190)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 10 * math.sin(T * 2)); ctx.scale(s, s); ctx.set_source_rgba(*rgb(col, a))
    ctx.move_to(-200, 0); ctx.curve_to(-120, -70, 80, -80, 170, -20); ctx.line_to(250, -5); ctx.line_to(170, 10)
    ctx.curve_to(80, 40, -100, 40, -200, 0); ctx.close_path(); ctx.fill()
    ctx.move_to(-20, -60); ctx.line_to(-60, -130); ctx.line_to(30, -66); ctx.close_path(); ctx.fill()
    ctx.move_to(-190, 0); ctx.line_to(-260, -50 + 10 * math.sin(T * 4)); ctx.line_to(-240, 0); ctx.line_to(-260, 50 + 10 * math.sin(T * 4)); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb((220, 230, 240), a)); _ellipse(ctx, 40, 15, 110, 16); ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.1, a); ctx.arc(140, -20, 7, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def bacteria(ctx, x, y, s, T, a=1.0, col=(150, 220, 100)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.3 * math.sin(T + x)); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, -26, 120, 52, 26); ctx.fill()
    ctx.set_line_width(4)
    for k in range(5): ctx.move_to(-60 + k * 30, 26); ctx.curve_to(-60 + k * 30, 50, -50 + k * 30 + 8 * math.sin(T * 5 + k), 60, -56 + k * 30, 76); ctx.stroke()
    ctx.set_source_rgba(*rgb(mul(col, 0.6), a)); ctx.arc(-20, -4, 9, 0, 2 * math.pi); ctx.fill(); ctx.arc(22, 6, 7, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def milk_glass(ctx, x, y, s, a=1.0, col=(250, 250, 245)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(1, 1, 1, 0.25 * a); ctx.move_to(-80, -200); ctx.line_to(80, -200); ctx.line_to(64, 0); ctx.line_to(-64, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(-74, -150); ctx.line_to(74, -150); ctx.line_to(64, 0); ctx.line_to(-64, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.7 * a); ctx.set_line_width(5); ctx.move_to(-80, -200); ctx.line_to(-64, 0); ctx.line_to(64, 0); ctx.line_to(80, -200); ctx.stroke()
    ctx.restore()

def drop(ctx, x, y, r, col, a=1.0):
    if a <= 0: return
    glow(ctx, x, y, r * 2.2, col, 0.35 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(x, y - r * 1.7)
    ctx.curve_to(x + r * 0.6, y - r * 0.8, x + r, y - r * 0.3, x + r, y + r * 0.2)
    ctx.curve_to(x + r, y + r * 0.8, x + r * 0.5, y + r, x, y + r); ctx.curve_to(x - r * 0.5, y + r, x - r, y + r * 0.8, x - r, y + r * 0.2)
    ctx.curve_to(x - r, y - r * 0.3, x - r * 0.6, y - r * 0.8, x, y - r * 1.7); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5 * a); _ellipse(ctx, x - r * 0.35, y - r * 0.1, r * 0.15, r * 0.3, 0.3); ctx.fill()

# ------------------------------------------------------------------ shot machinery
def run_shots(ctx, t, T, e, sents, shots, last_hold=99.0):
    """shots[i] draws during sentence i (crossfaded). Each fn(t_local_from_sentence_start, t0) where t0 = scene-local start."""
    starts = [e[k] for k in sents] + [last_hold]
    for i, fn in enumerate(shots):
        if fn is None: continue
        a0 = 0 if i == 0 else starts[i] - 0.15
        a1 = starts[i + 1] - 0.15 if i + 1 < len(shots) else 1e9
        a = win(t, a0, a1, 0.3) if i else (1 - ease((t - a1) / 0.3))
        if a > 0: faded(ctx, a, lambda fn=fn, s0=starts[i]: fn(t - s0, s0))

def hdr(ctx, t, T, st, e, idx, col, num, title):
    """Shot 0 of every dato: hippo + big #N + label."""
    def f(u, s0):
        savanna(ctx, T, y=1180)
        hippo(ctx, lerp(300, 430, clamp(u / 3)), 1180, 0.85, T, walk=0.6)
        faded(ctx, 1 - ap(u, 1.4), lambda: big_number(ctx, u, 0.1, num, col, y=700))
        label(ctx, t, e[1], title, col=col)
    return f

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    sn = SENT["hook"]
    def s0(u, _):
        riverbed(ctx, T)
        k = clamp(u / 4)
        hippo(ctx, lerp(260, 420, k), 1230, 0.8, T, walk=1.0)
        bubbles(ctx, 720, 980, T)
        tag(ctx, 760, 640, "¿NADAR?", GOLD, ap(u, 0.6))
        crossed(ctx, 300, 700, 90, ap(u, e[1] - e[sn[0]]))
    def s1(u, _):
        savanna(ctx, T, y=1000)
        hippo(ctx, 480, 1110, 0.95, T)
        river_top(ctx, T, y=1010)
        tag(ctx, 540, 1250, "16 h AL DÍA EN EL AGUA", CYAN, 0) if False else None
    def s2(u, _):
        glow(ctx, 540, 880, 520, GOLD, 0.25)
        z = lerp(1.0, 1.08, clamp(u / 3))
        ctx.save(); zoom(ctx, 540, 1000, z); hippo(ctx, 470, 1180, 1.0, T, gape=0.25 + 0.25 * math.sin(T * 1.5) ** 2); ctx.restore()
        big_text(ctx, "5 DATOS", 700, 130, GOLD, ap(u, 0.2))
    def s3(u, _):
        glow(ctx, 540, 900, 500, GOLD, 0.3)
        teaser(ctx, u, T, 0.0, "#5", GOLD, y=860)
    def s4(u, _):
        glow(ctx, 540, 900, 500, CORAL, 0.3)
        teaser(ctx, u + 1, T, 0.0, "#5", CORAL, y=860)
        hippo(ctx, 420, 1300, 0.5, T, sweat=ap(u, 0.3, 1.2))
    run_shots(ctx, t, T, e, sn, [s0, s1, s2, s3, s4])

# ------------------------------------------------------------------ dato1: tamaño y velocidad
def scene_dato1(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 0, N, GOLD)
    sn = SENT["dato1"]
    def s1(u, _):
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(3); ctx.move_to(40, 1240); ctx.line_to(1040, 1240); ctx.stroke()
        podium(ctx, 540, 1100, 300, 140, "1", (200, 160, 80), ap(u, 0.1))
        podium(ctx, 200, 1150, 300, 90, "2", (150, 160, 180), ap(u, 0.1))
        podium(ctx, 880, 1180, 300, 60, "3", (180, 120, 90), ap(u, 0.1))
        tm = e[sn[1] + 3] - e[sn[1]]; tr = e[sn[1] + 4] - e[sn[1]]
        hippo(ctx, 870, 1180, 0.42, T, a=ap(u, 0.2))
        tag(ctx, 880, 1290, "HIPOPÓTAMO", GOLD, ap(u, 0.4))
        elephant(ctx, 520, 1100, 0.5, T, a=ap(u, tm))
        tag(ctx, 540, 1290, "ELEFANTE", (200, 200, 210), ap(u, tm))
        rhino(ctx, 200, 1150, 0.45, a=ap(u, tr))
        tag(ctx, 200, 1290, "RINOCERONTE", (200, 200, 210), ap(u, tr))
    def s2(u, _):
        hippo(ctx, 480, 1150, 0.95, T)
        big_text(ctx, "1.500 kg", 700, 150, GOLD, ap(u, 0.3))
    def s3(u, _):
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(3); ctx.move_to(40, 1200); ctx.line_to(1040, 1200); ctx.stroke()
        hippo(ctx, 330, 1200, 0.6, T)
        car_icon(ctx, 820, 1200, 360, a=ap(u, 0.2))
        big_text(ctx, "=", 960, 140, GOLD, ap(u, 0.3), x=600)
        tag(ctx, 820, 1280, "AUTO PEQUEÑO", CORAL, ap(u, 0.3))
    def s4(u, _):
        z = lerp(1.0, 1.25, clamp(u / 3))
        ctx.save(); zoom(ctx, 540, 1200, z); hippo(ctx, 470, 1200, 1.0, T, gape=0.15); ctx.restore()
        big_text(ctx, "2,5 t", 720, 190, GOLD, ap(u, e[sn[4] + 2] - e[sn[4]]))
    def s5(u, _):
        hippo(ctx, 470, 1150, 0.95, T, gape=clamp(u / 0.6) * 0.45)
        tag(ctx, 540, 640, "¡NO TE CONFÍES!", CORAL, ap(u, 0.1))
    def s6(u, _):
        ground(ctx, 1240, T, 1, GOLD); speed_lines(ctx, T, 1.0) if False else None
        for i in range(8):
            yy = 800 + i * 50; xx = (W - (T * 900 + i * 170) % (W + 300))
            ctx.set_source_rgba(1, 1, 1, 0.18); ctx.set_line_width(5); ctx.move_to(xx, yy); ctx.line_to(xx + 180, yy); ctx.stroke()
        hippo(ctx, 520, 1240, 0.7, T * 2.2, walk=1.0)
        gauge(ctx, 540, 720, 170, 30 * ap(u, 0.6, 1.4), 60, GOLD, ap(u, 0.3))
    def s7(u, _):
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(3); ctx.move_to(40, 1220); ctx.line_to(1040, 1220); ctx.stroke()
        hippo(ctx, lerp(260, 420, clamp(u / 3)), 1220, 0.55, T * 2.2, walk=1.0)
        person_icon(ctx, lerp(820, 860, clamp(u / 3)), 1220, 1.1, (200, 210, 230), ap(u, 0.2))
        tag(ctx, 540, 700, "30 km/h > LA MAYORÍA DE LAS PERSONAS", GOLD, ap(u, 0.3))
    def s8(u, _):
        night_sky(ctx, T)
        ctx.set_source_rgba(0.1, 0.16, 0.1, 0.9); ctx.rectangle(0, 1150, W, 170); ctx.fill()
        k = clamp(u / (e[sn[8] + 4] - e[sn[8]] + 0.5))
        ctx.set_source_rgba(*rgb(GOLD, 0.8)); ctx.set_line_width(6); ctx.set_dash([18, 14])
        ctx.move_to(120, 1150); ctx.line_to(lerp(120, 960, k), 1150); ctx.stroke(); ctx.set_dash([])
        hippo(ctx, lerp(150, 700, k), 1160, 0.4, T, walk=1.0)
        t5 = e[sn[8] + 3] - e[sn[8]]; t40 = e[sn[8] + 5] - e[sn[8]]
        big_text(ctx, "5 km", 900, 120, GOLD, ap(u, t5), x=360)
        grass_pile(ctx, 900, 1150, 1.0, ap(u, t40), T)
        tag(ctx, 900, 1260, "40 kg DE PASTO", GREEN, ap(u, t40))
    def s9(u, s0):
        savanna(ctx, T, y=1180)
        hippo(ctx, 430 + 20 * math.sin(T), 1180, 0.8, T)
        follow_pill(ctx, u, 0.2, 3.0, T)
        tag(ctx, 540, 1290, "LO QUE VIENE ES MÁS RARO", GOLD, ap(u, 1.5))
    run_shots(ctx, t, T, e, sn, [hdr(ctx, t, T, st, e, 0, GOLD, "#1", "SU TAMAÑO"), s1, s2, s3, s4, s5, s6, s7, s8, s9])

# ------------------------------------------------------------------ dato2: no sabe nadar
def scene_dato2(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 1, N, CYAN)
    sn = SENT["dato2"]
    def s1(u, _):
        riverbed(ctx, T)
        k = ease(clamp(u / 1.6))
        hippo(ctx, 480, lerp(800, 1230, k), 0.7, T)
        arrow(ctx, 920, 700, 920, 1150, CYAN, ap(u, 0.3))
        tag(ctx, 540, 640, "MUY DENSO: NO FLOTA", CYAN, ap(u, 0.6))
    def s2(u, _):
        riverbed(ctx, T)
        hippo(ctx, lerp(220, 560, clamp(u / 4)), 1230, 0.7, T, walk=0.7)
        bubbles(ctx, lerp(380, 720, clamp(u / 4)), 960, T)
        tag(ctx, 540, 640, "CAMINA POR EL FONDO", CYAN, ap(u, 0.2))
    def s3(u, _):
        riverbed(ctx, T)
        ph = (u * 0.8) % 1; hop = math.sin(ph * math.pi) * 180
        x = 200 + u * 120
        hippo(ctx, x, 1230 - hop, 0.6, T, walk=0.3)
        if ph < 0.15 or ph > 0.9:
            for k in range(6):
                ctx.set_source_rgba(0.7, 0.6, 0.4, 0.5); ctx.arc(x - 60 + k * 30, 1225 - 10 * k % 3, 18, 0, 2 * math.pi); ctx.fill()
        tag(ctx, 540, 640, "SALTITOS", GOLD, ap(u, 0.3))
        tag(ctx, 540, 720, "CON LA PUNTA DE LOS DEDOS", CYAN, ap(u, 1.2))
    def s4(u, _):
        ctx.set_source_rgba(0.04, 0.04, 0.08, 0.7); ctx.rectangle(0, 430, W, 900); ctx.fill()
        r = random.Random(2)
        for i in range(50): ctx.set_source_rgba(1, 1, 1, 0.6); ctx.arc(r.uniform(0, W), r.uniform(450, 900), r.uniform(1.5, 3), 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(0.6, 0.6, 0.66, 1); _ellipse(ctx, 540, 1350, 800, 200); ctx.fill()
        for cx, cy in ((300, 1220), (700, 1250), (520, 1190)):
            ctx.set_source_rgba(0.45, 0.45, 0.5, 1); _ellipse(ctx, cx, cy, 60, 14); ctx.fill()
        astronaut(ctx, 330, 1200, 1.1, T)
        hippo(ctx, 720, 1210 - abs(math.sin(T * 2.2 + 1)) * 80, 0.45, T)
        tag(ctx, 540, 640, "COMO EN LA LUNA", GOLD, ap(u, 0.3))
    def s5(u, _):
        riverbed(ctx, T)
        hippo(ctx, 330, 1230, 0.55, T)
        k = clamp(u / 2.5)
        ctx.set_source_rgba(1, 1, 1, 0.15); ctx.set_line_width(24); ctx.new_path(); ctx.arc(760, 800, 150, 0, 2 * math.pi); ctx.stroke()
        ctx.set_source_rgba(*rgb(CYAN)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.arc(760, 800, 150, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k); ctx.stroke()
        font(ctx, 90, True); txt = f"{int(5 * k)} min"; ctx.set_source_rgba(1, 1, 1, 1); ctx.move_to(760 - tw(ctx, txt) / 2, 830); ctx.show_text(txt)
        tag(ctx, 760, 1010, "SIN RESPIRAR", CYAN, ap(u, 0.5))
    def s6(u, _):
        riverbed(ctx, T)
        hippo(ctx, 480, 1230, 0.7, T, sleep=1.0, breathe=0.3)
        zzz(ctx, 760, 880, T, a=ap(u, 0.3), s=1.4)
        tag(ctx, 540, 640, "DUERME BAJO EL AGUA", PURPLE, ap(u, 0.6))
    def s7(u, _):
        riverbed(ctx, T)
        c = 0.5 - 0.5 * math.cos(u * 1.6)
        hippo(ctx, 480, lerp(1230, 860, c), 0.6, T, sleep=1.0)
        if c > 0.85:
            for i in range(5): ctx.set_source_rgba(1, 1, 1, 0.7); ctx.arc(640 + i * 14, 500 - i * 12, 7, 0, 2 * math.pi); ctx.fill()
        arrow(ctx, 900, 1150, 900, 650, CYAN, ap(u, 0.2) * (1 if math.sin(u * 1.6) > 0 else 0.3))
        arrow(ctx, 980, 650, 980, 1150, CYAN, ap(u, 0.2) * (1 if math.sin(u * 1.6) <= 0 else 0.3))
        zzz(ctx, 700, 900, T, a=0.8, s=1.0)
    def s8(u, _):
        riverbed(ctx, T)
        hippo(ctx, 480, 1230, 0.7, T, sleep=1.0)
        zzz(ctx, 760, 880, T, a=1, s=1.4)
        text_card(ctx, 540, 720, "¡SIN DESPERTARSE!", PURPLE, ap(u, 0.1))
    def s9(u, _):
        glow(ctx, 540, 900, 500, CORAL, 0.25)
        teaser(ctx, u, T, 0.0, "#3", CORAL, y=820)
        hippo(ctx, 420, 1320, 0.45, T, gape=ap(u, 0.6, 1.0))
    run_shots(ctx, t, T, e, sn, [hdr(ctx, t, T, st, e, 1, CYAN, "#2", "NO SABE NADAR"), s1, s2, s3, s4, s5, s6, s7, s8, s9])

# ------------------------------------------------------------------ dato3: la boca
def scene_dato3(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 2, N, CORAL)
    sn = SENT["dato3"]
    def s0(u, _):
        savanna(ctx, T, y=1180)
        hippo(ctx, 400, 1180, 0.85, T, gape=ap(u, 0.8, 1.2))
        faded(ctx, 1 - ap(u, 1.4), lambda: big_number(ctx, u, 0.1, "#3", CORAL, y=700))
        label(ctx, t, e[1], "LA BOCA MÁS GRANDE", col=CORAL)
    def s1(u, _):
        z = lerp(1.0, 1.15, clamp(u / 4))
        ctx.save(); zoom(ctx, 700, 900, z); hippo(ctx, 300, 1230, 0.95, T, gape=1.0); ctx.restore()
        trophy_icon(ctx, 240, 700, 1.2 * pop(u, 0.4), ap(u, 0.4))
        tag(ctx, 240, 820, "RÉCORD GUINNESS", GOLD, ap(u, 0.6))
    def s2(u, _):
        hippo(ctx, 260, 1240, 0.95, T, gape=1.0)
        k = ap(u, 0.3, 1.0)
        ctx.set_source_rgba(*rgb(GOLD, k)); ctx.set_line_width(6)
        ctx.move_to(800, 1030); ctx.line_to(800, lerp(1030, 640, k)); ctx.stroke()
        for yy in (1030, lerp(1030, 640, k)): ctx.move_to(770, yy); ctx.line_to(830, yy); ctx.stroke()
        big_text(ctx, "1,2 m", 600, 110, GOLD, ap(u, 0.8), x=800)
    def s3(u, _):
        hippo(ctx, 230, 1240, 0.95, T, gape=1.0)
        guitar(ctx, 860, 860, 0.42, a=ap(u, 0.2))
        tag(ctx, 860, 1180, "1 GUITARRA ≈ 1 m", GOLD, ap(u, 0.5))
    def s4(u, _):
        h = 460 * ap(u, 0.2, 1.0)
        tusk_closeup(ctx, 420, 1150, max(h, 1), a=ap(u, 0.1))
        ctx.save(); ctx.translate(640, 1150); ctx.rotate(-math.pi / 2)
        ruler(ctx, 0, 0, 50, 9.2, ap(u, 0.4))
        ctx.restore()
        big_text(ctx, "50 cm", 620, 120, GOLD, ap(u, e[sn[4] + 3] - e[sn[4]]), x=540)
    def s5(u, _):
        savanna(ctx, T, y=1180)
        grass_pile(ctx, 820, 1180, 1.3, 1.0, T)
        hippo(ctx, 360 + 20 * math.sin(T), 1220, 0.8, T, gape=0.12 + 0.1 * math.sin(T * 5) ** 2)
        tag(ctx, 540, 640, "COME PASTO CON LOS LABIOS", GREEN, ap(u, e[sn[5] + 2] - e[sn[5]]))
        crossed(ctx, 260, 760, 70, ap(u, 0.6))
        tusk_closeup(ctx, 250, 800, 110, ap(u, 0.6))
    def s6(u, _):
        riverbed(ctx, T, surf=430, bed=1250) if False else None
        river_top(ctx, T, y=1150)
        hippo(ctx, 270, 1240, 0.62, T, gape=0.8 + 0.2 * math.sin(T * 3))
        hippo(ctx, 810, 1240, 0.62, T + 1, gape=0.8 + 0.2 * math.sin(T * 3 + 1), flip=True)
        river_top(ctx, T, y=1160, a=0.8)
        tag(ctx, 540, 640, "PELEAS POR TERRITORIO", CORAL, ap(u, 0.3))
    def s7(u, _):
        savanna(ctx, T, y=1180)
        hippo(ctx, 450, 1200, 0.85, T, gape=0.7)
        glow(ctx, 540, 700, 300, RED, 0.35 * (0.7 + 0.3 * math.sin(T * 5)))
        text_card(ctx, 540, 700, "¡PELIGROSO!", RED, ap(u, 0.2), size=70)
        tag(ctx, 540, 1290, "UNO DE LOS MÁS PELIGROSOS DE ÁFRICA", CORAL, ap(u, 1.0))
    def s8(u, _):
        glow(ctx, 540, 900, 500, CYAN, 0.25)
        teaser(ctx, u, T, 0.0, "#4", CYAN, y=820)
        blue_whale(ctx, 540, 1250, 0.45, T, a=ap(u, 0.8))
    run_shots(ctx, t, T, e, sn, [s0, s1, s2, s3, s4, s5, s6, s7, s8])

# ------------------------------------------------------------------ dato4: familia secreta
def scene_dato4(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 3, N, CYAN)
    sn = SENT["dato4"]
    def s1(u, _):
        hippo(ctx, 470, 1240, 0.7, T)
        font(ctx, 54, True)
        text_card(ctx, 540, 640, "HIPPOS = CABALLO", GOLD, ap(u, 0.3), size=54)
        text_card(ctx, 540, 790, "POTAMOS = RÍO", CYAN, ap(u, 0.9), size=54)
    def s2(u, _):
        hippo(ctx, 470, 1240, 0.7, T)
        t1 = e[sn[2] + 1] - e[sn[2]]; t2 = e[sn[2] + 2] - e[sn[2]]
        text_card(ctx, 300, 700, "CABALLO", (200, 200, 210), ap(u, t1), size=54)
        crossed(ctx, 300, 690, 120, ap(u, t1 + 0.4))
        text_card(ctx, 780, 700, "CERDO", (200, 200, 210), ap(u, t2), size=54)
        crossed(ctx, 780, 690, 120, ap(u, t2 + 0.4))
    def s3(u, _):
        hippo(ctx, 470, 1240, 0.75, T)
        big_text(ctx, "¿?", 800, 220, GOLD, ap(u, 0.3))
    def s4(u, _):
        g = cairo.LinearGradient(0, 430, 0, 1300); g.add_color_stop_rgba(0, 0.05, 0.25, 0.45, 0.7); g.add_color_stop_rgba(1, 0.0, 0.03, 0.08, 0.6)
        ctx.set_source(g); ctx.rectangle(0, 430, W, 870); ctx.fill()
        humpback(ctx, lerp(560, 500, clamp(u / 3)), 760, 0.6, T, a=ap(u, 0.1))
        dolphin(ctx, 600, 1070, 0.9, T, a=ap(u, e[sn[4] + 1] - e[sn[4]]))
        tag(ctx, 540, 1250, "BALLENAS Y DELFINES", CYAN, ap(u, 0.3))
    def s5(u, _):
        dna_icon(ctx, 540, 850, 600, T, a=ap(u, 0.1), col=CYAN)
        hippo(ctx, 220, 1270, 0.35, T, a=ap(u, 0.3))
        dolphin(ctx, 860, 1180, 0.6, T, a=ap(u, 0.3))
        tag(ctx, 540, 1250, "CONFIRMADO POR EL ADN", GREEN, ap(u, 0.6))
    def tree(u, k_sea, k_river, ann=0.0):
        ctx.set_source_rgba(*rgb(GOLD)); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(540, 1260); ctx.line_to(540, 1000); ctx.stroke()
        if k_sea > 0: ctx.set_source_rgba(*rgb(CYAN)); ctx.move_to(540, 1000); ctx.line_to(lerp(540, 300, k_sea), lerp(1000, 760, k_sea)); ctx.stroke()
        if k_river > 0: ctx.set_source_rgba(*rgb(GREEN)); ctx.move_to(540, 1000); ctx.line_to(lerp(540, 780, k_river), lerp(1000, 760, k_river)); ctx.stroke()
        ctx.set_source_rgba(1, 1, 1, 1); ctx.arc(540, 1000, 22, 0, 2 * math.pi); ctx.fill()
    def s6(u, _):
        tree(u, 0, 0)
        tag(ctx, 540, 1060, "ANCESTRO COMÚN", GOLD, ap(u, 0.2))
        big_text(ctx, "55 MILLONES", 720, 100, GOLD, ap(u, e[sn[6] + 3] - e[sn[6]]))
        big_text(ctx, "DE AÑOS", 830, 70, GOLD, ap(u, e[sn[6] + 3] - e[sn[6]]))
    def s7(u, _):
        k = ap(u, 0.1, 1.2)
        tree(u, k, 0)
        dolphin(ctx, 300, 680, 0.55, T, a=ap(u, 0.9))
        tag(ctx, 300, 840, "AL MAR", CYAN, ap(u, 0.9))
    def s8(u, _):
        tree(u, 1, ap(u, 0.1, 1.2))
        dolphin(ctx, 300, 680, 0.55, T)
        tag(ctx, 300, 840, "AL MAR", CYAN, 1)
        hippo(ctx, 760, 760, 0.38, T, a=ap(u, 0.8))
        tag(ctx, 780, 840, "A LOS RÍOS", GREEN, ap(u, 0.8))
    def s9(u, _):
        glow(ctx, 540, 900, 500, RED, 0.28)
        teaser(ctx, u, T, 0.0, "#5", RED, y=820)
    run_shots(ctx, t, T, e, sn, [hdr(ctx, t, T, st, e, 3, CYAN, "#4", "SU FAMILIA SECRETA"), s1, s2, s3, s4, s5, s6, s7, s8, s9])

# ------------------------------------------------------------------ dato5: sudor rojo
def scene_dato5(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 4, N, RED)
    sn = SENT["dato5"]
    def s0(u, _):
        savanna(ctx, T, y=1180)
        hippo(ctx, 450, 1180, 0.85, T, sweat=ap(u, 1.0, 1.5))
        faded(ctx, 1 - ap(u, 1.4), lambda: big_number(ctx, u, 0.1, "#5", RED, y=700))
        label(ctx, t, e[1], "SUDA ROJO", col=RED)
    def s1(u, _):
        z = 1.2
        ctx.save(); zoom(ctx, 540, 900, z); hippo(ctx, 440, 1200, 0.8, T); ctx.restore()
        drop(ctx, 820, 640, 60, (220, 240, 255), ap(u, 0.2))
        tag(ctx, 820, 760, "TRANSPARENTE", (220, 240, 255), ap(u, 0.4))
    def s2(u, _):
        k = ap(u, 0.3, 2.2)
        ctx.save(); zoom(ctx, 540, 900, 1.2); hippo(ctx, 440, 1200, 0.8, T, sweat=k); ctx.restore()
        c = (int(lerp(220, 240, k)), int(lerp(240, 80, k)), int(lerp(255, 40, k)))
        drop(ctx, 820, 640, 60, c, 1.0)
        tag(ctx, 820, 760, "ROJO Y NARANJA", CORAL, ap(u, e[sn[2] + 1] - e[sn[2]]))
    def s3(u, _):
        hippo(ctx, 450, 1200, 0.85, T, sweat=1.0)
        text_card(ctx, 540, 700, "¿SUDA SANGRE?", RED, ap(u, 0.2), size=66)
    def s4(u, _):
        hippo(ctx, 450, 1200, 0.85, T, sweat=1.0)
        text_card(ctx, 330, 700, "SANGRE", (220, 220, 230), ap(u, 0.1), size=54)
        crossed(ctx, 330, 690, 120, ap(u, 0.5))
        tt = e[sn[4] + 1] - e[sn[4]]
        text_card(ctx, 760, 700, "SUDOR", (220, 220, 230), ap(u, tt), size=54)
        crossed(ctx, 760, 690, 120, ap(u, tt + 0.4))
    def s5(u, _):
        sun_icon(ctx, 820, 600, 80, T, a=1.0)
        hippo(ctx, 400, 1220, 0.75, T, sweat=1.0)
        k = ap(u, 0.6)
        for i in range(4):
            q = (T * 0.8 + i / 4) % 1
            x0, y0 = 760 - i * 40, 680 + i * 30
            x1, y1 = lerp(x0, 520, q), lerp(y0, 930, q)
            ctx.set_source_rgba(0.75, 0.5, 1, 0.9 * k); ctx.set_line_width(6); ctx.set_dash([14, 10])
            ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke(); ctx.set_dash([])
        tag(ctx, 540, 1300, "ABSORBE LA LUZ ULTRAVIOLETA", PURPLE, ap(u, 0.8))
    def s6(u, _):
        hippo(ctx, 450, 1220, 0.85, T, sweat=1.0)
        sun_icon(ctx, 840, 580, 60, T)
        s = pop(u, 0.4)
        ctx.save(); ctx.translate(540, 720); ctx.scale(s, s)
        text_card(ctx, 0, 0, "PROTECTOR SOLAR", GOLD, ap(u, 0.4), size=62)
        ctx.restore()
    def s7(u, _):
        hippo(ctx, 450, 1220, 0.8, T, sweat=1.0)
        for i, (bx, by) in enumerate(((240, 660), (520, 600), (820, 680), (300, 860), (800, 900))):
            a = ap(u, 0.1 + 0.1 * i)
            bacteria(ctx, bx, by, 0.8, T, a=a * (1 - 0.6 * ap(u, 1.4)))
            crossed(ctx, bx, by + 10, 80, ap(u, 1.2 + 0.1 * i))
        tag(ctx, 540, 1300, "FRENA LAS BACTERIAS", GREEN, ap(u, 0.6))
    def s8(u, _):
        milk_glass(ctx, 540, 1100, 1.6, a=1.0, col=(255, 160, 190))
        text_card(ctx, 540, 640, "¿LECHE ROSADA?", PINK, ap(u, 0.2), size=60)
        crossed(ctx, 540, 960, 200, ap(u, e[sn[8] + 1] - e[sn[8]] + 0.3))
        tag(ctx, 540, 1250, "MITO", CORAL, ap(u, e[sn[8] + 2] - e[sn[8]]))
    def s9(u, _):
        k = ap(u, 0.1, 0.8)
        c = (int(lerp(255, 250, k)), int(lerp(160, 250, k)), int(lerp(190, 245, k)))
        milk_glass(ctx, 540, 1100, 1.6, a=1.0, col=c)
        check(ctx, 790, 760, 70, ap(u, 0.5))
        tag(ctx, 540, 1250, "ES BLANCA", (240, 240, 240), ap(u, 0.3))
    run_shots(ctx, t, T, e, sn, [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9])

def build(EV):
    return [
        ("hook", BG((24, 44, 56), (4, 10, 16), CYAN, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((50, 40, 26), (12, 10, 8), GOLD, 2), lambda ctx, t, T, st: scene_dato1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((14, 46, 60), (2, 10, 18), CYAN, 3), lambda ctx, t, T, st: scene_dato2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((60, 24, 34), (14, 6, 10), CORAL, 4), lambda ctx, t, T, st: scene_dato3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((16, 34, 70), (4, 6, 20), CYAN, 5), lambda ctx, t, T, st: scene_dato4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((66, 22, 20), (16, 6, 6), RED, 6), lambda ctx, t, T, st: scene_dato5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][SENT["outro"][1]])),
    ]
