"""Episode 25: 5 datos increíbles sobre el narval (el colmillo es un diente, boca sin dientes/succión, buceo de 1.500 m,
colmillo sensible + golpe a los peces, cuerno de unicornio). Style neon."""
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
ICE = (150, 220, 255)
CYAN = (120, 220, 255)
CORAL = (255, 120, 100)
GREEN = (120, 220, 150)
RED = (235, 70, 60)
PURPLE = (190, 140, 255)
WHITE = (255, 255, 255)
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

def teaser(ctx, t, T, t0, txt, col=GOLD, y=820):
    a = ap(t, t0)
    if a <= 0: return
    s = pop(t, t0) * (1 + 0.04 * math.sin(T * 3.5))
    ctx.save(); ctx.translate(W / 2, y); ctx.rotate(0.04 * math.sin(T * 2.3)); ctx.scale(s, s)
    glow(ctx, 0, 0, 380, col, 0.45 * a * (0.8 + 0.2 * math.sin(T * 4)))
    ctx.set_source_rgba(0.06, 0.06, 0.1, 0.9 * a); rrect(ctx, -190, -230, 380, 460, 40); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); rrect(ctx, -190, -230, 380, 460, 40); ctx.stroke()
    font(ctx, 200, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(-tw(ctx, txt) / 2, 30); ctx.show_text(txt)
    ctx.set_source_rgba(*rgb(col, a)); rrect(ctx, -60, 90, 120, 90, 16); ctx.fill()
    ctx.set_line_width(14); ctx.new_path(); ctx.arc(0, 90, 40, math.pi, 2 * math.pi); ctx.stroke()
    ctx.restore()

def crossed(ctx, x, y, r, a, col=CORAL):
    if a <= 0: return
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(x - r * 0.7, y + r * 0.7); ctx.line_to(x + r * 0.7, y - r * 0.7); ctx.stroke()

def ring(ctx, x, y, r, T, col, a):
    if a <= 0: return
    glow(ctx, x, y, r * 2.2, col, 0.5 * a)
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(7)
    ctx.new_path(); ctx.arc(x, y, r * (1 + 0.08 * math.sin(T * 6)), 0, 2 * math.pi); ctx.stroke()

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

def sea(ctx, T, top=(10, 50, 90), deep=(2, 8, 20), y0=430, y1=1300, rays=True):
    """Deep-water panel with light rays and drifting specks."""
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *rgb(top, 0.85)); g.add_color_stop_rgba(1, *rgb(deep, 0.0))
    ctx.set_source(g); ctx.rectangle(0, y0, W, y1 - y0); ctx.fill()
    if rays:
        for i in range(5):
            x = 120 + i * 210 + 40 * math.sin(T * 0.4 + i)
            ctx.move_to(x - 30, y0); ctx.line_to(x + 30, y0); ctx.line_to(x + 140, y1); ctx.line_to(x + 20, y1); ctx.close_path()
            ctx.set_source_rgba(0.7, 0.9, 1, 0.05); ctx.fill()
    r = random.Random(5)
    for i in range(40):
        x = r.uniform(0, W); y = (r.uniform(y0, y1) - T * r.uniform(8, 20) - y0) % (y1 - y0) + y0
        ctx.set_source_rgba(0.8, 0.95, 1, 0.25); ctx.arc(x, y, r.uniform(1.5, 3), 0, 2 * math.pi); ctx.fill()

def ice_top(ctx, y, T, a=1.0, gap=None):
    """Sea ice seen from below: white slab above y; gap=(x0, x1) leaves a crack of open water."""
    if a <= 0: return
    ctx.save()
    if gap: ctx.rectangle(0, 0, gap[0], H); ctx.rectangle(gap[1], 0, W - gap[1], H); ctx.clip()
    ice_sheet(ctx, y, T, a=a, h=y - 420 if y > 480 else 70)
    ctx.restore()
    if gap:
        glow(ctx, (gap[0] + gap[1]) / 2, y - 30, 120, (200, 240, 255), 0.6 * a)

def fish_flat(ctx, x, y, s, T, a=1.0, col=(150, 130, 100)):
    """Greenland halibut-like flatfish, side view (thin, wide), facing right."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 4 * math.sin(T * 2)); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 0, 0, 90, 34); ctx.fill()
    ctx.move_to(-80, 0); ctx.line_to(-130, -30 + 8 * math.sin(T * 5)); ctx.line_to(-130, 30 + 8 * math.sin(T * 5)); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.7), a)); ctx.set_line_width(3)
    for k in range(-60, 70, 18): ctx.move_to(k, -32); ctx.line_to(k + 6, -44); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, a); ctx.arc(58, -8, 6, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def shrimp(ctx, x, y, s, T, a=1.0, col=(240, 110, 90)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(6):
        ang = -0.3 - i * 0.42; r = 34
        sx, sy = r * math.cos(ang) - 10, -r * math.sin(ang) * 0.9
        ctx.set_source_rgba(*rgb(mul(col, 1.0 - 0.05 * i), a)); ctx.arc(sx, sy, 20 - i * 2.2, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a)); _ellipse(ctx, 30, -2, 26, 18); ctx.fill()
    ctx.set_source_rgba(*rgb(mul(col, 0.8), a)); ctx.set_line_width(3)
    for k in range(2): ctx.move_to(50, -8); ctx.curve_to(80, -40 - k * 10, 110, -30, 120 + 5 * math.sin(T * 6 + k), -20 - k * 14); ctx.stroke()
    ctx.set_source_rgba(0.05, 0.05, 0.05, a); ctx.arc(40, -8, 4, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def tooth_icon(ctx, x, y, s, a=1.0, col=(246, 240, 226)):
    if a <= 0: return
    glow(ctx, x, y, 160 * s, col, 0.35 * a)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-50, -40); ctx.curve_to(-50, -80, -10, -80, 0, -62); ctx.curve_to(10, -80, 50, -80, 50, -40)
    ctx.curve_to(50, 0, 36, 20, 30, 70); ctx.curve_to(26, 90, 10, 90, 6, 60); ctx.curve_to(4, 40, -4, 40, -6, 60)
    ctx.curve_to(-10, 90, -26, 90, -30, 70); ctx.curve_to(-36, 20, -50, 0, -50, -40); ctx.close_path()
    ctx.set_source_rgba(*rgb(col, a)); ctx.fill()
    ctx.restore()

def skull_xray(ctx, x, y, s, T, a, erupt=1.0):
    """Narwhal head x-ray: skull outline, the right tooth stays inside, the left one grows out through the lip."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb(CYAN, 0.12 * a)); _ellipse(ctx, 0, 0, 300, 190); ctx.fill()
    ctx.set_source_rgba(*rgb(CYAN, 0.9 * a)); ctx.set_line_width(5)
    _ellipse(ctx, 0, 0, 300, 190); ctx.stroke()
    ctx.set_line_width(4)
    ctx.move_to(-220, 60); ctx.curve_to(-120, -150, 150, -140, 260, -20); ctx.curve_to(270, 20, 240, 60, 160, 70); ctx.curve_to(40, 90, -150, 100, -220, 60); ctx.stroke()
    ctx.restore()
    # right tooth: short, stays inside
    narwhal_tusk(ctx, x + 120 * s, y + 20 * s, 110 * s, 0.0, a=0.7 * a, w=20 * s)
    tag(ctx, x - 60 * s, y + 130 * s, "DERECHO", (180, 200, 220), a)
    # left tooth: erupts
    narwhal_tusk(ctx, x + 120 * s, y - 30 * s, (110 + 520 * erupt) * s, -0.02, a=a, w=26 * s)
    glow(ctx, x + 290 * s, y - 34 * s, 80 * s, GOLD, 0.6 * a * erupt)

def depth_meter(ctx, x, y0, y1, val, vmax, a, col=CYAN, marks=(0, 500, 1000, 1500)):
    if a <= 0: return
    ctx.set_source_rgba(1, 1, 1, 0.2 * a); rrect(ctx, x - 8, y0, 16, y1 - y0, 8); ctx.fill()
    k = clamp(val / vmax)
    ctx.set_source_rgba(*rgb(col, 0.9 * a)); rrect(ctx, x - 8, y0, 16, max(16, (y1 - y0) * k), 8); ctx.fill()
    font(ctx, 26, True)
    for m in marks:
        yy = y0 + (y1 - y0) * m / vmax
        ctx.set_source_rgba(1, 1, 1, 0.7 * a); ctx.move_to(x + 22, yy + 9); ctx.show_text(f"{m:,} m".replace(",", "."))
        ctx.rectangle(x - 18, yy - 1.5, 10, 3); ctx.fill()

def clock_ring(ctx, x, y, R, k, col, a, txt):
    if a <= 0: return
    glow(ctx, x, y, R * 1.8, col, 0.35 * a)
    ctx.set_source_rgba(1, 1, 1, 0.15 * a); ctx.set_line_width(22); ctx.new_path(); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(k)); ctx.stroke()
    font(ctx, 92, True); ctx.set_source_rgba(1, 1, 1, a); ctx.move_to(x - tw(ctx, txt) / 2, y + 30); ctx.show_text(txt)

def drone(ctx, x, y, s, T, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 8 * math.sin(T * 2)); ctx.scale(s, s)
    ctx.set_source_rgba(0.85, 0.88, 0.92, a); rrect(ctx, -60, -22, 120, 44, 18); ctx.fill()
    ctx.set_line_width(10); ctx.set_source_rgba(0.6, 0.64, 0.7, a)
    for sx in (-1, 1):
        ctx.move_to(sx * 50, -10); ctx.line_to(sx * 130, -40); ctx.stroke()
        w = 70 * abs(math.sin(T * 40 + sx))
        ctx.set_source_rgba(0.9, 0.95, 1, 0.6 * a); _ellipse(ctx, sx * 130, -48, w + 10, 8); ctx.fill(); ctx.set_source_rgba(0.6, 0.64, 0.7, a)
    ctx.set_source_rgba(0.1, 0.1, 0.14, a); ctx.arc(0, 30, 16, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 0.3, 0.3, a * (0.5 + 0.5 * math.sin(T * 8))); ctx.arc(0, 30, 5, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    # camera cone
    ctx.move_to(x, y + 40 * s); ctx.line_to(x - 220 * s, y + 520 * s); ctx.line_to(x + 220 * s, y + 520 * s); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.07 * a); ctx.fill()

def viking_ship(ctx, x, y, s, T, a=1.0, cargo=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y + 6 * math.sin(T * 1.6)); ctx.rotate(0.03 * math.sin(T * 1.3)); ctx.scale(s, s)
    # cargo tusks first (behind the hull)
    for i in range(4):
        narwhal_tusk(ctx, -230 + i * 50, -30 - i * 10, 330 * cargo, -0.3, a=a * clamp(cargo * 3), w=24)
    ctx.set_source_rgba(0.45, 0.28, 0.16, a)
    ctx.move_to(-300, -80); ctx.curve_to(-260, 40, 260, 40, 300, -80); ctx.line_to(280, -40); ctx.curve_to(200, 0, -200, 0, -280, -40); ctx.close_path()
    ctx.move_to(-300, -80); ctx.curve_to(-280, 20, 280, 20, 300, -80); ctx.line_to(250, -20); ctx.line_to(-250, -20); ctx.close_path(); ctx.fill()
    ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-300, -80); ctx.curve_to(-330, -140, -290, -170, -260, -150); ctx.stroke()
    ctx.move_to(300, -80); ctx.curve_to(330, -140, 290, -170, 260, -150); ctx.stroke()
    for i in range(5):
        ctx.set_source_rgba(*rgb((200, 60, 50) if i % 2 else (230, 200, 90), a)); ctx.arc(-160 + i * 80, -40, 26, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.35, 0.22, 0.12, a); ctx.rectangle(-8, -420, 16, 360); ctx.fill()
    ctx.move_to(-170, -400); ctx.curve_to(-150 + 10 * math.sin(T * 2), -260, -160, -170, -170, -130); ctx.line_to(170, -130)
    ctx.curve_to(160, -170, 150 + 10 * math.sin(T * 2), -260, 170, -400); ctx.close_path()
    ctx.set_source_rgba(*rgb((240, 230, 210), a)); ctx.fill_preserve(); ctx.clip()
    ctx.set_source_rgba(*rgb((200, 60, 50), a))
    for i in range(-3, 4, 2): ctx.rectangle(i * 50 - 25, -420, 50, 300); ctx.fill()
    ctx.restore()

def unicorn_head(ctx, x, y, s, T, a=1.0, col=(246, 244, 250), horn_glow=0.0):
    """Generic storybook unicorn head (horse head in profile, facing right) whose horn is a narwhal tusk."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb((200, 170, 240), a))
    for i in range(5):
        ctx.move_to(-120 + i * 10, -150 + i * 50); ctx.curve_to(-200, -120 + i * 50 + 10 * math.sin(T * 2 + i), -220, -60 + i * 50, -170, -40 + i * 50); ctx.line_to(-110, -100 + i * 50); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rgb(col, a))
    ctx.move_to(-120, 200); ctx.curve_to(-150, 60, -120, -120, -20, -170); ctx.curve_to(60, -180, 100, -120, 180, -40)
    ctx.curve_to(230, 10, 230, 60, 190, 70); ctx.curve_to(140, 80, 80, 50, 30, 40); ctx.curve_to(10, 100, 20, 160, 60, 200); ctx.close_path(); ctx.fill()
    ctx.move_to(-60, -150); ctx.line_to(-40, -230); ctx.line_to(-10, -160); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.15, a); ctx.arc(40, -90, 12, 0, 2 * math.pi); ctx.fill()
    ctx.arc(200, 20, 6, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    if horn_glow > 0: glow(ctx, x + 60 * s, y - 280 * s, 200 * s, GOLD, 0.6 * horn_glow * a)
    narwhal_tusk(ctx, x + 10 * s, y - 165 * s, 260 * s, -1.1, a=a, w=34 * s)

def gold_bar(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-60, 20); ctx.line_to(60, 20); ctx.line_to(44, -20); ctx.line_to(-44, -20); ctx.close_path()
    g = cairo.LinearGradient(0, -20, 0, 20); g.add_color_stop_rgba(0, 1, 0.9, 0.5, a); g.add_color_stop_rgba(1, 0.85, 0.6, 0.15, a)
    ctx.set_source(g); ctx.fill()
    ctx.restore()

def balance(ctx, cx, cy, k, T, a):
    """Scale: left pan = tusk (heavier side), right pan = gold bars. k 0..1 tilt in."""
    if a <= 0: return
    ang = -0.18 * k + 0.02 * math.sin(T * 2)
    ctx.set_source_rgba(0.8, 0.8, 0.86, a); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx, cy); ctx.line_to(cx, cy + 380); ctx.stroke()
    ctx.move_to(cx - 140, cy + 380); ctx.line_to(cx + 140, cy + 380); ctx.stroke()
    L = 320
    lx, ly = cx - L * math.cos(ang), cy - L * math.sin(ang)
    rx, ry = cx + L * math.cos(ang), cy + L * math.sin(ang)
    ctx.move_to(lx, ly); ctx.line_to(rx, ry); ctx.stroke()
    for (px, py) in ((lx, ly), (rx, ry)):
        ctx.set_line_width(4); ctx.move_to(px, py); ctx.line_to(px - 90, py + 160); ctx.move_to(px, py); ctx.line_to(px + 90, py + 160); ctx.stroke()
        ctx.set_line_width(10); ctx.move_to(px - 110, py + 160); ctx.line_to(px + 110, py + 160); ctx.stroke()
    narwhal_tusk(ctx, lx - 120, ly + 145, 240, -0.06, a=a, w=26)
    for i in range(6):
        gold_bar(ctx, rx - 60 + (i % 3) * 60, ry + 140 - (i // 3) * 40, 0.5, a * clamp(k * 6 - i))
    ctx.set_source_rgba(0.9, 0.9, 0.95, a); ctx.arc(cx, cy, 16, 0, 2 * math.pi); ctx.fill()

def crown(ctx, x, y, s, T, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, -40, 220, GOLD, 0.5 * a)
    ctx.move_to(-110, 40); ctx.line_to(-120, -70); ctx.line_to(-60, -20); ctx.line_to(0, -100); ctx.line_to(60, -20); ctx.line_to(120, -70); ctx.line_to(110, 40); ctx.close_path()
    g = cairo.LinearGradient(0, -100, 0, 40); g.add_color_stop_rgba(0, 1, 0.9, 0.5, a); g.add_color_stop_rgba(1, 0.85, 0.55, 0.15, a)
    ctx.set_source(g); ctx.fill()
    for i, c in enumerate(((220, 50, 60), (60, 130, 230), (220, 50, 60))):
        ctx.set_source_rgba(*rgb(c, a)); ctx.arc(-60 + i * 60, 14, 12, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def castle(ctx, x, y, s, a=1.0, col=(150, 150, 170)):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.set_source_rgba(*rgb(col, a))
    ctx.rectangle(-200, -200, 400, 200); ctx.fill()
    for tx in (-200, 120):
        ctx.rectangle(tx, -330, 80, 330); ctx.fill()
        for k in range(3): ctx.rectangle(tx + k * 30, -360, 20, 30); ctx.fill()
        ctx.move_to(tx - 10, -330); ctx.line_to(tx + 40, -420); ctx.line_to(tx + 90, -330); ctx.close_path(); ctx.set_source_rgba(*rgb((200, 70, 70), a)); ctx.fill(); ctx.set_source_rgba(*rgb(col, a))
    for k in range(7): ctx.rectangle(-200 + k * 60, -230, 30, 30); ctx.fill()
    ctx.set_source_rgba(0.1, 0.08, 0.1, a); ctx.move_to(-50, 0); ctx.line_to(-50, -90); ctx.curve_to(-50, -140, 50, -140, 50, -90); ctx.line_to(50, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 0.85, 0.5, a)
    for wx in (-150, 150): ctx.rectangle(wx - 16, -150, 32, 46); ctx.fill()
    ctx.restore()

def throne(ctx, x, y, s, T, a=1.0):
    """Baroque throne whose legs and canopy columns are narwhal tusks."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    glow(ctx, 0, -300, 460, GOLD, 0.35 * a)
    ctx.set_source_rgba(*rgb((120, 30, 50), a)); rrect(ctx, -170, -560, 340, 400, 30); ctx.fill()
    ctx.set_source_rgba(*rgb((150, 40, 64), a)); rrect(ctx, -200, -190, 400, 70, 16); ctx.fill()
    ctx.set_source_rgba(*rgb(GOLD, a)); ctx.set_line_width(10); rrect(ctx, -170, -560, 340, 400, 30); ctx.stroke()
    ctx.move_to(-240, -700); ctx.curve_to(-120, -780, 120, -780, 240, -700); ctx.line_to(240, -660); ctx.line_to(-240, -660); ctx.close_path(); ctx.fill()
    crown(ctx, 0, -770, 0.6, T, a)
    ctx.restore()
    for sx in (-1, 1):     # columns and legs = tusks (drawn upward)
        narwhal_tusk(ctx, x + sx * 230 * s, y, 660 * s, -math.pi / 2, a=a, w=34 * s)
        narwhal_tusk(ctx, x + sx * 150 * s, y, 130 * s, -math.pi / 2, a=a, w=30 * s)
    ctx.set_source_rgba(*rgb(GOLD, a)); ctx.set_line_width(8 * s)
    ctx.move_to(x - 260 * s, y); ctx.line_to(x + 260 * s, y); ctx.stroke()

def poison(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(*rgb((120, 220, 120), 0.9 * a)); ctx.arc(0, 40, 70, 0, 2 * math.pi); ctx.fill()
    ctx.rectangle(-22, -70, 44, 70); ctx.fill()
    ctx.set_source_rgba(*rgb((140, 100, 70), a)); ctx.rectangle(-28, -96, 56, 30); ctx.fill()
    ctx.set_source_rgba(0.05, 0.1, 0.05, a); ctx.arc(-18, 30, 10, 0, 2 * math.pi); ctx.fill(); ctx.arc(18, 30, 10, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(6); ctx.move_to(-20, 62); ctx.line_to(20, 62); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ hook
def scene_hook(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=850)
    aA = win(t, 0, e[2])
    if aA > 0:
        def d():
            sea(ctx, T)
            z = lerp(0.95, 1.1, clamp(t / 4))
            ctx.save(); zoom(ctx, 540, 860, z)
            j = narwhal(ctx, lerp(320, 360, clamp(t / 4)), 860, 0.55, T)
            ctx.restore()
            tx, ty = j["tip"]; tx = 540 + (tx - 540) * z; ty = 860 + (ty - 860) * z
            tag(ctx, 760, 700, "¿CUERNO?", GOLD, ap(t, 0.5))
            big_text(ctx, "3 m", 1150, 150, GOLD, ap(t, e[1]))
        faded(ctx, aA, d)
    aB = win(t, e[2], e[4])
    if aB > 0:
        def d():
            sea(ctx, T, rays=False)
            skull_xray(ctx, 330, 880, 0.9, T, 1.0, erupt=0.75 + 0.25 * ap(t, e[2], 1.5))
            tooth_icon(ctx, 820, 640, 0.9 * pop(t, e[3]), ap(t, e[3]))
            tag(ctx, 820, 1180, "¡ES UN DIENTE!", GOLD, ap(t, e[3]))
        faded(ctx, aB, d)
    aC = ap(t, e[4])
    if aC > 0:
        def d():
            glow(ctx, 540, 900, 500, GOLD, 0.3)
            teaser(ctx, t, T, e[4], "#5", GOLD, y=860)
            crown(ctx, 540, 560, 0.9 * pop(t, e[5]), T, ap(t, e[5]))
            tag(ctx, 540, 1180, "ENGAÑÓ A REYES", GOLD, ap(t, e[5]))
        faded(ctx, aC, d)

# ------------------------------------------------------------------ dato1: el colmillo
def scene_dato1(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 0, N, ICE)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            sea(ctx, T)
            narwhal(ctx, lerp(200, 330, clamp(t / 2.5)), 1050, 0.5, T)
            faded(ctx, 1 - ap(t, 1.4), lambda: big_number(ctx, t, 0.1, "#1", ICE, y=700))
            label(ctx, t, e[1], "EL COLMILLO", col=ICE)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[4])
    if a1 > 0:
        def d():
            sea(ctx, T)
            ice_top(ctx, 560, T)
            for i in range(14): snowflake(ctx, (i * 83 + T * 30) % W, 460 + (i * 37) % 90, 8, a=0.6, rot=T + i)
            narwhal(ctx, lerp(380, 300, clamp((t - e[2]) / 3)), 900, 0.5, T)
            narwhal(ctx, lerp(560, 480, clamp((t - e[2]) / 3)), 1150, 0.34, T + 1.3, pal=dict(NARWHAL, back=(100, 110, 124)))
            tag(ctx, 540, 1300, "BALLENA DEL ÁRTICO", ICE, ap(t, e[3]))
        faded(ctx, a1, d)
    a2 = win(t, e[4], e[7])
    if a2 > 0:
        def d():
            sea(ctx, T, rays=False)
            narwhal(ctx, 560, 930, 0.62, T, tusk=0.0)
            person_icon(ctx, 120, 1110, 1.05, (200, 210, 230), ap(t, e[4]))
            tag(ctx, 120, 1160, "1,7 m", (200, 210, 230), ap(t, e[4]))
            arrow(ctx, 300, 1120, 830, 1120, ICE, ap(t, e[5])); arrow(ctx, 830, 1120, 270, 1120, ICE, ap(t, e[5]))
            big_text(ctx, "5 m", 1210, 70, ICE, ap(t, e[5]), x=560)
            big_text(ctx, "1,5 t", 660, 150, GOLD, ap(t, e[6]))
        faded(ctx, a2, d)
    a3 = win(t, e[7], e[10])
    if a3 > 0:
        def d():
            sea(ctx, T)
            k = ap(t, e[8], 1.6)
            j = narwhal(ctx, 300, 900, 0.52, T, tusk=k)
            if t > e[9]:
                hx = j["head"][0] + 40; tx = j["tip"][0]
                ctx.set_source_rgba(*rgb(GOLD, ap(t, e[9]))); ctx.set_line_width(4)
                ctx.move_to(hx, 1020); ctx.line_to(tx, 1020); ctx.stroke()
                for xx in (hx, tx): ctx.move_to(xx, 1000); ctx.line_to(xx, 1040); ctx.stroke()
            big_text(ctx, "3 m", 1160, 140, GOLD, ap(t, e[9]), x=740)
            tag(ctx, 760, 700, "UNA ESPADA", GOLD, ap(t, e[8]))
        faded(ctx, a3, d)
    a4 = win(t, e[10], e[13])
    if a4 > 0:
        def d():
            sea(ctx, T, rays=False)
            skull_xray(ctx, 300, 900, 0.85, T, 1.0, erupt=0.5 + 0.5 * ap(t, e[11], 1.5))
            tag(ctx, 620, 700, "DIENTE IZQUIERDO", GOLD, ap(t, e[11]))
            ring(ctx, 300 + 120 * 0.85 + 180 * 0.85, 900 - 30 * 0.85, 34, T, CORAL, ap(t, e[12]))
            tag(ctx, 560, 1180, "ATRAVIESA EL LABIO", CORAL, ap(t, e[12]))
        faded(ctx, a4, d)
    a5 = win(t, e[13], e[16])
    if a5 > 0:
        def d():
            sea(ctx, T, rays=False)
            z = lerp(1.0, 1.2, clamp((t - e[13]) / 5))
            ctx.save(); zoom(ctx, 540, 880, z)
            narwhal_tusk(ctx, 80, 880, 900, -0.12, w=70)
            ctx.restore()
            k = ap(t, e[14])
            for i in range(3):     # rotating arrows around the tusk
                ph = (T * 0.8 + i / 3) % 1; xx = 160 + ph * 760
                ctx.set_source_rgba(*rgb(GOLD, k * (1 - abs(ph - 0.5) * 1.6))); ctx.set_line_width(6)
                ctx.new_path(); ctx.arc(xx, 880 - 0.12 * (xx - 80), 70, math.pi * 0.2, math.pi * 1.8); ctx.stroke()
            tag(ctx, 540, 1150, "ESPIRAL", GOLD, k)
            tag(ctx, 540, 1230, "SIEMPRE HACIA EL MISMO LADO", ICE, ap(t, e[15]))
        faded(ctx, a5, d)
    a6 = win(t, e[16], e[18])
    if a6 > 0:
        def d():
            ctx.set_source_rgba(1, 1, 1, 0.3); ctx.set_line_width(3); ctx.move_to(60, 1250); ctx.line_to(1020, 1250); ctx.stroke()
            hoop_icon(ctx, 820, 1250, 720, a=ap(t, e[16]))
            narwhal_tusk(ctx, 330, 1250, 700 * ap(t, e[16], 1.0), -math.pi / 2, w=48)
            tag(ctx, 330, 1310, "COLMILLO 3 m", GOLD, ap(t, e[16]))
            tag(ctx, 760, 1310, "ARO 3,05 m", (240, 140, 80), ap(t, e[17]))
        faded(ctx, a6, d)
    a7 = ap(t, e[18])
    if a7 > 0:
        def d():
            sea(ctx, T)
            narwhal(ctx, 320 + 20 * math.sin(T), 980, 0.52, T)
            follow_pill(ctx, t, e[18] + 0.2, e[18] + 3.0, T)
            tag(ctx, 540, 1230, "LO QUE VIENE ES MÁS RARO", ICE, ap(t, e[20]))
        faded(ctx, a7, d)

# ------------------------------------------------------------------ dato2: boca sin dientes
def scene_dato2(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 1, N, ICE)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            sea(ctx, T)
            narwhal(ctx, lerp(260, 340, clamp(t / 2.5)), 1060, 0.5, T, mouth=0.4)
            faded(ctx, 1 - ap(t, 1.4), lambda: big_number(ctx, t, 0.1, "#2", ICE, y=700))
            label(ctx, t, e[1], "BOCA SIN DIENTES", col=ICE)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[5])
    if a1 > 0:
        def d():
            sea(ctx, T, rays=False)
            ctx.save(); zoom(ctx, 760, 900, 1.9)
            narwhal(ctx, 500, 900, 0.6, T, tusk=0.5, mouth=0.8, swim=0.3)
            ctx.restore()
            tooth_icon(ctx, 300, 640, 0.8, ap(t, e[3]))
            crossed(ctx, 300, 640, 100, ap(t, e[3] + 0.3))
            tag(ctx, 300, 1240, "0 DIENTES EN LA BOCA", CORAL, ap(t, e[4]))
        faded(ctx, a1, d)
    a2 = win(t, e[5], e[7])
    if a2 > 0:
        def d():
            sea(ctx, T)
            narwhal(ctx, 300, 1000, 0.5, T, mouth=0.3)
            big_text(ctx, "¿?", 760, 220, ICE, ap(t, e[5]) * (1 - ap(t, e[6])))
            tag(ctx, 540, 700, "COMO UNA ASPIRADORA", GOLD, ap(t, e[6]))
            k = ap(t, e[6])
            for i in range(6):
                ph = (T * 0.9 + i / 6) % 1
                ctx.set_source_rgba(*rgb(CYAN, 0.7 * k * (1 - ph))); ctx.set_line_width(5)
                ctx.new_path(); ctx.arc(700 + 30 * ph, 1010, 160 * (1 - ph) + 10, 2.2, 4.1); ctx.stroke()
        faded(ctx, a2, d)
    a3 = win(t, e[7], e[10])
    if a3 > 0:
        def d():
            sea(ctx, T, rays=False)
            j = narwhal(ctx, 260, 950, 0.55, T, mouth=0.6 + 0.4 * math.sin(T * 6) ** 2, tusk=0.55)
            mx, my = j["mouth"]
            k = clamp((t - e[8]) / 2.0)
            for i in range(14):   # suction stream
                ph = (T * 1.2 + i / 14) % 1
                ctx.set_source_rgba(0.75, 0.95, 1, 0.6 * (1 - ph) * ap(t, e[7])); ctx.arc(lerp(940, mx + 10, ph), lerp(1000 + 120 * math.sin(i), my, ph), 6, 0, 2 * math.pi); ctx.fill()
            small_fish(ctx, lerp(900, mx + 40, k), lerp(980, my, k), 0.9 * (1 - 0.7 * k), T, a=1 - ap(t, e[8] + 2.0))
            tag(ctx, 540, 640, "VACÍO", CYAN, ap(t, e[7]))
            tag(ctx, 540, 1250, "CHUPA A SU PRESA", GOLD, ap(t, e[9]))
        faded(ctx, a3, d)
    a4 = win(t, e[10], e[14])
    if a4 > 0:
        def d():
            sea(ctx, T)
            items = [(e[10], lambda a: fish_flat(ctx, 300, 700, 1.3, T, a=a), "PECES PLANOS", 300, 820),
                     (e[11], lambda a: small_fish(ctx, 780, 700, 1.6, T, a=a, col=(150, 170, 120)), "BACALAO", 780, 820),
                     (e[12], lambda a: squid(ctx, 300, 1060, 0.6, T, a=a), "CALAMAR", 300, 1200),
                     (e[13], lambda a: shrimp(ctx, 760, 1060, 1.6, T, a=a), "CAMARÓN", 780, 1200)]
            for t0, fn, txt, lx, ly in items:
                a = ap(t, t0)
                if a > 0: fn(a); tag(ctx, lx, ly, txt, GOLD, a)
        faded(ctx, a4, d)
    a5 = ap(t, e[14])
    if a5 > 0:
        def d():
            k = clamp((t - e[14]) / 4)
            sea(ctx, T, top=(6, 30, 60), deep=(0, 0, 4))
            narwhal(ctx, 540, lerp(700, 1050, k), 0.45, T, ang=0.9)
            arrow(ctx, 900, 560, 900, 1200, CYAN, ap(t, e[15]))
            tag(ctx, 540, 1300, "MUY PROFUNDO", CYAN, ap(t, e[16]))
        faded(ctx, a5, d)

# ------------------------------------------------------------------ dato3: buzo extremo
def scene_dato3(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 2, N, CYAN)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            sea(ctx, T, top=(8, 40, 80))
            narwhal(ctx, 540, 1060, 0.42, T, ang=0.7)
            faded(ctx, 1 - ap(t, 1.4), lambda: big_number(ctx, t, 0.1, "#3", CYAN, y=700))
            label(ctx, t, e[1], "BUZO EXTREMO", col=CYAN)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[4])
    if a1 > 0:
        def d():
            k = ap(t, e[2], max(1.0, e[3] - e[2] + 0.8))
            g = cairo.LinearGradient(0, 430, 0, 1300); g.add_color_stop_rgba(0, 0.1, 0.4, 0.7, 0.6); g.add_color_stop_rgba(1, 0, 0, 0.02, 0.9)
            ctx.set_source(g); ctx.rectangle(0, 430, W, 870); ctx.fill()
            depth_meter(ctx, 130, 480, 1250, 1500 * k, 1500, 1.0)
            narwhal(ctx, 400, lerp(560, 1120, k), 0.36, T, ang=1.3)
            v = int(1500 * k / 10) * 10
            big_text(ctx, f"{v:,} m".replace(",", "."), 800, 120, CYAN, ap(t, e[2]), x=780)
        faded(ctx, a1, d)
    a2 = win(t, e[4], e[6])
    if a2 > 0:
        def d():
            # three stacked Empire States hanging down from the surface, 1500 m line below
            ctx.set_source_rgba(0.6, 0.85, 1, 0.8); ctx.set_line_width(4); ctx.move_to(0, 470); ctx.line_to(W, 470); ctx.stroke()
            hgt = 760 * 443 / 1500
            for i in range(3):
                ctx.save(); ctx.translate(380, 0); ctx.scale(2.2, 1); ctx.translate(-380, 0)
                empire_state(ctx, 380, 1230 - hgt * i, hgt, a=ap(t, e[4] + 0.6 * i))
                ctx.restore()
            ctx.set_source_rgba(*rgb(CYAN, ap(t, e[4]))); ctx.set_line_width(5); ctx.set_dash([16, 10])
            ctx.move_to(60, 1230); ctx.line_to(1020, 1230); ctx.stroke(); ctx.set_dash([])
            narwhal(ctx, 790, 1180, 0.26, T)
            tag(ctx, 790, 1290, "1.500 m", CYAN, ap(t, e[4]))
            big_text(ctx, "× 3", 900, 120, GOLD, ap(t, e[5]), x=780)
        faded(ctx, a2, d)
    a3 = win(t, e[6], e[9])
    if a3 > 0:
        def d():
            sea(ctx, T, top=(8, 40, 80))
            k = clamp((t - e[6]) / 5)
            clock_ring(ctx, 540, 760, 190, clamp((t - e[7]) / 2.2), CYAN, ap(t, e[7]), "25'")
            # U-shaped dive path
            ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(4); ctx.set_dash([12, 10])
            ctx.move_to(140, 1040); ctx.curve_to(220, 1300, 860, 1300, 940, 1040); ctx.stroke(); ctx.set_dash([])
            u = k
            px = lerp(140, 940, u); py = 1040 + 4 * u * (1 - u) * 200
            narwhal(ctx, px, py, 0.2, T, ang=math.atan2(800 * (1 - 2 * u), 800))
            tag(ctx, 540, 1320, "IDA Y VUELTA", GOLD, ap(t, e[8]))
        faded(ctx, a3, d)
    a4 = win(t, e[9], e[13])
    if a4 > 0:
        def d():
            sea(ctx, T, top=(20, 40, 70))
            for i in range(30):
                sx = (i * 61 + 40 * math.sin(T + i)) % W; sy = 440 + ((i * 97 + T * 60) % 820)
                snowflake(ctx, sx, sy, 7 + i % 4, a=0.6, rot=T + i)
            tag(ctx, 540, 520, "INVIERNO", ICE, ap(t, e[9]))
            narwhal(ctx, 540, lerp(900, 1000, clamp((t - e[9]) / 2)), 0.3, T, ang=0.9, a=1 - ap(t, e[11]))
            big_text(ctx, "800 m", 700, 110, CYAN, ap(t, e[10]))
            n = int(clamp((t - e[11]) / 2.5) * 25)
            for i in range(25):
                cx = 150 + (i % 5) * 195; cy = 820 + (i // 5) * 80
                ctx.set_source_rgba(*rgb(CYAN if i < n else (60, 80, 100), 0.9 * ap(t, e[11]))); ctx.set_line_width(6)
                ctx.new_path(); ctx.arc(cx, cy - 10, 34, 0.2, math.pi - 0.2); ctx.stroke()
            big_text(ctx, f"{max(n, 0)}× AL DÍA", 1290, 80, GOLD, ap(t, e[11]))
        faded(ctx, a4, d)
    a5 = win(t, e[13], e[17])
    if a5 > 0:
        def d():
            sea(ctx, T)
            gap = (470, 610)
            ice_top(ctx, 700, T, gap=gap)
            ctx.set_source_rgba(0.6, 0.85, 1, 0.5); ctx.rectangle(gap[0], 430, gap[1] - gap[0], 270); ctx.fill()
            k = clamp((t - e[15]) / 2)
            narwhal(ctx, 540, lerp(1000, 820, k), 0.42, T, ang=lerp(0.0, -1.35, k), tusk=0.8)
            if t > e[16]:
                for i in range(10):
                    ph = (T * 1.5 + i / 10) % 1
                    ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); ctx.arc(540 + 40 * math.sin(i * 2.3) * ph, 640 - 200 * ph, 8, 0, 2 * math.pi); ctx.fill()
            big_text(ctx, "3 %", 1250, 130, ICE, ap(t, e[14]), x=820)
            tag(ctx, 280, 1220, "AGUA ABIERTA", ICE, ap(t, e[14]))
        faded(ctx, a5, d)
    a6 = ap(t, e[17])
    if a6 > 0:
        def d():
            glow(ctx, 540, 900, 500, CYAN, 0.25)
            teaser(ctx, t, T, e[17], "#4", CYAN, y=800)
            narwhal_tusk(ctx, 240, 1180, 600, -0.05, w=40, nerves=ap(t, e[19]), T=T)
        faded(ctx, a6, d)

# ------------------------------------------------------------------ dato4: el colmillo siente
def scene_dato4(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 3, N, PURPLE)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            sea(ctx, T)
            narwhal(ctx, 320, 1060, 0.5, T, nerves=ap(t, e[1]))
            faded(ctx, 1 - ap(t, 1.4), lambda: big_number(ctx, t, 0.1, "#4", PURPLE, y=700))
            label(ctx, t, e[1], "EL COLMILLO SIENTE", col=PURPLE)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[5])
    if a1 > 0:
        def d():
            z = lerp(1.0, 1.15, clamp((t - e[2]) / 5))
            ctx.save(); zoom(ctx, 540, 1000, z)
            narwhal_tusk(ctx, 60, 1040, 960, -0.08, w=90, nerves=1.0, T=T)
            ctx.restore()
            big_text(ctx, "10.000.000", 720, 130, PURPLE, ap(t, e[3]))
            tag(ctx, 540, 1250, "TERMINACIONES NERVIOSAS", CYAN, ap(t, e[4]))
        faded(ctx, a1, d)
    a2 = win(t, e[5], e[9])
    if a2 > 0:
        def d():
            ctx.set_source_rgba(0.1, 0.35, 0.6, 0.7); ctx.rectangle(0, 860, W / 2, 420); ctx.fill()
            ctx.set_source_rgba(0.2, 0.55, 0.5, 0.7); ctx.rectangle(W / 2, 860, W / 2, 420); ctx.fill()
            big_text(ctx, "2014", 700, 130, PURPLE, ap(t, e[5]))
            tag(ctx, 270, 1200, "SALADA", CYAN, ap(t, e[8]))
            tag(ctx, 810, 1200, "DULCE", GREEN, ap(t, e[8]))
            px = 540 + 260 * math.sin(T * 1.2)
            narwhal(ctx, px - 340 * 0.42, 1000, 0.42, T, nerves=ap(t, e[7]), tusk=0.75)
            for i in range(5):
                glow(ctx, 160 + i * 40, 940 + 50 * math.sin(T * 2 + i), 12, WHITE, 0.6 * ap(t, e[8]))
        faded(ctx, a2, d)
    a3 = win(t, e[9], e[13])
    if a3 > 0:
        def d():
            # top-down sea with narwhal silhouettes, drone overhead
            ctx.set_source_rgba(0.06, 0.25, 0.45, 0.8); ctx.rectangle(0, 900, W, 400); ctx.fill()
            for i in range(3):
                x = (200 + i * 300 + T * 40) % (W + 200) - 100
                narwhal(ctx, x, 1060 + 70 * (i % 2), 0.22, T + i, a=0.75)
            drone(ctx, 540, 560, 1.0, T, a=ap(t, e[10]))
            big_text(ctx, "2017", 780, 110, PURPLE, ap(t, e[9]), x=840)
            tag(ctx, 220, 760, "CANADÁ", ICE, ap(t, e[11]))
            ctx.set_source_rgba(1, 0.25, 0.25, ap(t, e[12]) * (0.5 + 0.5 * math.sin(T * 6))); ctx.arc(110, 1240, 14, 0, 2 * math.pi); ctx.fill()
            font(ctx, 30, True); ctx.move_to(135, 1251); ctx.set_source_rgba(1, 1, 1, ap(t, e[12])); ctx.show_text("REC")
        faded(ctx, a3, d)
    a4 = win(t, e[13], e[16])
    if a4 > 0:
        def d():
            sea(ctx, T)
            hit = (t - e[14]) % 1.4 if t > e[14] else 1.4
            sw = 0.35 * math.exp(-hit * 4) * math.sin(hit * 18) if t > e[14] else 0.0
            narwhal(ctx, 260, 980, 0.48, T, tusk_ang=sw - 0.05)
            for i in range(3):
                small_fish(ctx, 860 + 40 * i, 900 + 90 * i, 0.9, T + i, dazed=ap(t, e[15]), col=(150, 170, 120))
            if 0 < hit < 0.25: glow(ctx, 820, 960, 140, WHITE, 0.8 * (1 - hit / 0.25))
            tag(ctx, 540, 660, "¡GOLPE!", CORAL, ap(t, e[14]))
            tag(ctx, 540, 1250, "PECES ATURDIDOS", GOLD, ap(t, e[15]))
        faded(ctx, a4, d)
    a5 = win(t, e[16], e[19])
    if a5 > 0:
        def d():
            sea(ctx, T, rays=False)
            ctx.save(); zoom(ctx, 640, 950, 1.5)
            j = narwhal(ctx, 420, 950, 0.5, T, mouth=ap(t, e[17]), tusk=0.6, swim=0.4)
            ctx.restore()
            k = clamp((t - e[18]) / 0.8)
            mx = 640 + (j["mouth"][0] - 640) * 1.5; my = 950 + (j["mouth"][1] - 950) * 1.5
            small_fish(ctx, lerp(960, mx + 20, k), lerp(1000, my, k), 1.0 * (1 - 0.8 * k), T, dazed=1.0, col=(150, 170, 120), a=1 - ap(t, e[18] + 0.8))
            tag(ctx, 540, 660, "¡SORBO!", GOLD, ap(t, e[18]))
        faded(ctx, a5, d)
    a6 = ap(t, e[19])
    if a6 > 0:
        def d():
            for i in range(5):
                person_icon(ctx, 180 + i * 180, 1250, 1.2 + 0.1 * (i % 2), (200, 200, 220), ap(t, e[21] + 0.1 * i))
            teaser(ctx, t, T, e[19], "#5", GOLD, y=760)
        faded(ctx, a6, d)

# ------------------------------------------------------------------ dato5: el cuerno de unicornio
def scene_dato5(ctx, t, T, st, e):
    st["bg"].draw(ctx, T, glow_y=900)
    chapter_bar(ctx, t, 4, N, GOLD)
    a0 = win(t, 0, e[2])
    if a0 > 0:
        def d():
            unicorn_head(ctx, 540, 1080, 1.1, T, horn_glow=ap(t, e[1]))
            for i in range(12):
                ph = (T * 0.5 + i / 12) % 1
                glow(ctx, 540 + 300 * math.cos(i * 2.1), 900 - 300 * ph, 14, GOLD, 0.8 * (1 - ph))
            faded(ctx, 1 - ap(t, 1.4), lambda: big_number(ctx, t, 0.1, "#5", GOLD, y=640))
            label(ctx, t, e[1], "¿CUERNO DE UNICORNIO?", col=GOLD)
        faded(ctx, a0, d)
    a1 = win(t, e[2], e[6])
    if a1 > 0:
        def d():
            water(ctx, 1080, T, col=(30, 70, 110))
            viking_ship(ctx, lerp(300, 620, clamp((t - e[2]) / 6)), 1080, 0.95, T, cargo=ap(t, e[4]))
            water(ctx, 1110, T + 1, a=0.5, col=(30, 70, 110))
            tag(ctx, 540, 520, "EDAD MEDIA", (200, 200, 220), ap(t, e[2]))
            tag(ctx, 540, 1300, "VIKINGOS", CORAL, ap(t, e[3]))
            tag(ctx, 830, 600, "HACIA EUROPA", GOLD, ap(t, e[5]))
        faded(ctx, a1, d)
    a2 = win(t, e[6], e[8])
    if a2 > 0:
        def d():
            water(ctx, 1080, T, col=(30, 70, 110))
            viking_ship(ctx, 540, 1080, 0.95, T)
            for i in range(3):
                big_text(ctx, "?", 640 + 30 * math.sin(T * 2 + i), 120 + 20 * i, GOLD, ap(t, e[6] + 0.25 * i), x=300 + i * 240)
            tag(ctx, 540, 1300, "¿DE DÓNDE VENÍAN?", GOLD, ap(t, e[7]))
        faded(ctx, a2, d)
    a3 = win(t, e[8], e[12])
    if a3 > 0:
        def d():
            unicorn_head(ctx, 380, 1150, 0.9, T, horn_glow=ap(t, e[10]))
            tag(ctx, 540, 540, "LA GENTE CREÍA...", (220, 220, 235), ap(t, e[8]))
            tag(ctx, 380, 1260, "UNICORNIO", PURPLE, ap(t, e[10]))
            a = ap(t, e[11])
            poison(ctx, 820, 900, 1.2, a)
            crossed(ctx, 820, 900, 120, a, col=GREEN)
            tag(ctx, 820, 1100, "¿CURA VENENOS?", GREEN, a)
        faded(ctx, a3, d)
    a4 = win(t, e[12], e[15])
    if a4 > 0:
        def d():
            balance(ctx, 540, 640, ap(t, e[13], 1.5), T, 1.0)
            for i in range(14):
                ph = (T * 0.4 + i / 14) % 1
                glow(ctx, 80 + (i * 73) % 920, 440 + ph * 860, 10, GOLD, 0.7 * (1 - ph) * ap(t, e[14]))
            tag(ctx, 540, 1300, "MÁS QUE SU PESO EN ORO", GOLD, ap(t, e[14]))
        faded(ctx, a4, d)
    a5 = win(t, e[15], e[21])
    if a5 > 0:
        def d():
            crown(ctx, 540, 560, 1.0 * pop(t, e[15]), T, ap(t, e[15]))
            tag(ctx, 540, 700, "ISABEL I · INGLATERRA", GOLD, ap(t, e[17]))
            big_text(ctx, "£10.000", 900, 150, GOLD, ap(t, e[18]))
            castle(ctx, 540, 1250, 0.75 * pop(t, e[20]), ap(t, e[20]))
            tag(ctx, 540, 1310, "= UN CASTILLO", ICE, ap(t, e[20]))
        faded(ctx, a5, d)
    a6 = ap(t, e[21])
    if a6 > 0:
        def d():
            z = lerp(1.0, 1.08, clamp((t - e[21]) / 6))
            ctx.save(); zoom(ctx, 540, 1000, z)
            throne(ctx, 540, 1200, 0.82, T, a=1.0)
            ctx.restore()
            tag(ctx, 540, 1270, "TRONO DE DINAMARCA", GOLD, ap(t, e[22]))
            ring(ctx, 540 - 189, 950, 60, T, CYAN, ap(t, e[23]))
            ring(ctx, 540 + 189, 950, 60, T, CYAN, ap(t, e[23]))
            tag(ctx, 540, 1350, "COLMILLOS DE NARVAL", CYAN, ap(t, e[24]))
        faded(ctx, a6, d)

def build(EV):
    return [
        ("hook", BG((14, 40, 70), (2, 10, 20), CYAN, 1), lambda ctx, t, T, st: scene_hook(ctx, t, T, st, EV["hook"])),
        ("dato1", BG((16, 44, 76), (2, 10, 22), ICE, 2), lambda ctx, t, T, st: scene_dato1(ctx, t, T, st, EV["dato1"])),
        ("dato2", BG((12, 50, 70), (2, 12, 20), ICE, 3), lambda ctx, t, T, st: scene_dato2(ctx, t, T, st, EV["dato2"])),
        ("dato3", BG((8, 30, 66), (0, 4, 14), CYAN, 4), lambda ctx, t, T, st: scene_dato3(ctx, t, T, st, EV["dato3"])),
        ("dato4", BG((34, 24, 70), (6, 6, 20), PURPLE, 5), lambda ctx, t, T, st: scene_dato4(ctx, t, T, st, EV["dato4"])),
        ("dato5", BG((60, 40, 20), (14, 8, 6), GOLD, 6), lambda ctx, t, T, st: scene_dato5(ctx, t, T, st, EV["dato5"])),
        ("outro", BG((44, 30, 20), (10, 9, 12), GOLD, 7), lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"], EV["outro"][SENT["outro"][1]])),
    ]
