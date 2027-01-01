"""ep31 · El burro (5 datos, single animal) · style vector.
Each timeline scene is cut into shots every ~2-3 s (hard cuts), keyed to caption-chunk indices."""
import math, random
import v2 as _v2
_bq = _v2.big_q
def _safe_bq(ctx, x, y, size, T, a=1.0, col=None):
    if size <= 1 or a <= 0: return
    _bq(ctx, x, y, size, T, a=a, **({"col": col} if col else {}))
import render_lib as L
from render_lib import *
from v2 import *
big_q = _safe_bq

CY = 1340                     # chip line (kept above the TikTok UI)
DX, DY, DS = 540, 1290, 1.1   # hero placement
LIGHT = set()                 # light scenes are decided per shot (is_light below)
_light_now = {}

def face(x=DX, y=DY, s=DS): return x + 268 * s, y - 562 * s
def earpt(x=DX, y=DY, s=DS): return x + 235 * s, y - 680 * s
def muzzle(x=DX, y=DY, s=DS, head=0.0):
    if head > 0.5: return x + 330 * s, y - 250 * s
    return x + 345 * s, y - 460 * s

def ch(ctx, t, t0, text, t1=None, y=CY, size=54, fg=LIME):
    chip2(ctx, t, t0, text, y=y, size=size, t1=t1, fg=fg)

def progress(ctx, t, idx, n=5):
    gap, wseg, x0 = 12, (720 - 12 * (n - 1)) / n, (W - 720) / 2
    for i in range(n):
        x = x0 + i * (wseg + gap)
        ctx.set_source_rgba(0, 0, 0, 0.35); rrect(ctx, x, 196, wseg, 12, 6); ctx.fill()
        f = 1.0 if i < idx else (clamp(t / 2.0) if i == idx else 0.0)
        if f > 0: ctx.set_source_rgba(*rgb(LIME, 0.95)); rrect(ctx, x, 196, max(12, wseg * f), 12, 6); ctx.fill()

# ------------------------------------------------------------------ backdrops
def desert(ctx, T, hot=0.0, sunset=False):
    if sunset: vgrad(ctx, (250, 150, 90), (120, 60, 110), 0, 1300)
    else: vgrad(ctx, lerp_c((120, 190, 240), (255, 190, 110), hot), lerp_c((250, 226, 170), (255, 150, 80), hot), 0, 1300)
    sun_icon(ctx, 820, 620, 90 + 20 * hot, T)
    for i, (yy, col) in enumerate(((1060, (226, 176, 110)), (1150, (214, 160, 96)), (1240, (236, 192, 128)))):
        ctx.set_source_rgb(*rgb(col)[:3]); ctx.move_to(0, yy)
        for x in range(0, W + 60, 60): ctx.line_to(x, yy - 30 * math.sin(x * 0.006 + i * 2))
        ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    if hot > 0:
        ctx.set_source_rgba(0.5, 0.32, 0.18, 0.45 * hot); ctx.set_line_width(4)
        r = random.Random(5)
        for i in range(26):
            x0, y0 = r.uniform(0, W), r.uniform(1300, 1900); ctx.move_to(x0, y0)
            for k in range(3): x0 += r.uniform(-60, 60); y0 += r.uniform(-20, 30); ctx.line_to(x0, y0)
            ctx.stroke()
        for i in range(5):   # heat shimmer
            yy = 900 + i * 60; ctx.set_source_rgba(1, 1, 1, 0.10); ctx.set_line_width(5); ctx.move_to(0, yy)
            for x in range(0, W + 40, 40): ctx.line_to(x, yy + 8 * math.sin(x * 0.03 + T * 6 + i))
            ctx.stroke()
    halftone(ctx, a=0.08, cell=12); vignette(ctx, 0.4)

def lerp_c(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))

def pasture(ctx, T):
    vgrad(ctx, (140, 200, 240), (210, 236, 250), 0, 1050)
    ctx.set_source_rgb(0.42, 0.68, 0.32); ctx.move_to(0, 1050)
    for x in range(0, W + 60, 60): ctx.line_to(x, 1040 - 30 * math.sin(x * 0.005))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0.34, 0.58, 0.26); ctx.rectangle(0, 1250, W, H); ctx.fill()
    halftone(ctx, a=0.08, cell=12); vignette(ctx, 0.35)

def rain_sky(ctx, T, a=1.0, dark=False):
    vgrad(ctx, (70, 80, 100) if not dark else (40, 46, 60), (120, 130, 146), 0, 1300)
    ctx.set_source_rgb(0.36, 0.44, 0.34); ctx.rectangle(0, 1250, W, H); ctx.fill()
    for i in range(6):
        cx = (i * 230 + T * 20) % (W + 300) - 150
        ctx.set_source_rgba(0.5, 0.54, 0.62, 0.9)
        for j in range(4): ctx.arc(cx + j * 70, 470 + (j % 2) * 30 + (i % 2) * 60, 80, 0, 6.283); ctx.fill()
    halftone(ctx, a=0.08, cell=12); vignette(ctx, 0.45)

def rain(ctx, T, a=1.0, n=90):
    ctx.set_source_rgba(0.75, 0.85, 1, 0.55 * a); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        x = (i * 97.3) % W; y = ((i * 211.7) + T * 1400) % (H + 200) - 100
        ctx.move_to(x, y); ctx.line_to(x - 14, y + 60); ctx.stroke()

def roof(ctx, x, y, w, k=1.0):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.set_source_rgb(0.42, 0.28, 0.18)
    for px in (-w / 2 + 20, w / 2 - 40): ctx.rectangle(px, -430, 22, 440); ctx.fill()
    vshade(ctx, lambda c: (c.new_sub_path(), c.move_to(-w / 2 - 60, -400), c.line_to(0, -560), c.line_to(w / 2 + 60, -400), c.close_path()),
           (196, 70, 50), (140, 44, 34), off=10, cell=10)
    ctx.restore()

def tomb_bg(ctx, T):
    dark_room(ctx, (40, 28, 20), spot=(255, 200, 120), sy=1000, a=0.2)
    ctx.set_source_rgba(0.9, 0.7, 0.4, 0.18)
    for i in range(6):   # hieroglyph-ish marks
        for j in range(8):
            x, y = 90 + i * 180, 520 + j * 70
            ctx.rectangle(x, y, 30 + 20 * ((i + j) % 3), 14); ctx.fill()

def wave_rings(ctx, x, y, T, t0, t, col=(255, 240, 120), a=1.0, n=4, rmax=420, ang=0.0, spread=0.7):
    if t < t0: return
    for k in range(n):
        ph = ((t - t0) * 0.9 + k / n) % 1
        ctx.set_source_rgba(*rgb(col, a * (1 - ph))); ctx.set_line_width(10 * (1 - ph) + 3)
        ctx.arc(x, y, 40 + rmax * ph, ang - spread, ang + spread); ctx.stroke()

def heat_lines(ctx, x, y, T, a=1.0):
    ctx.set_source_rgba(1, 0.55, 0.3, 0.8 * a); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        xx = x + (i - 1) * 50; ph = (T * 0.8 + i * 0.3) % 1; yy = y - ph * 120
        ctx.move_to(xx, yy)
        for k in range(1, 6): ctx.line_to(xx + 14 * math.sin(k * 1.6 + T * 4), yy - k * 18)
        ctx.stroke()

def thought(ctx, x, y, r, a=1.0):
    if a <= 0: return
    ctx.set_source_rgba(1, 1, 1, 0.95 * a)
    for (dx, dy, rr) in ((-r * 0.9, r * 1.2, r * 0.12), (-r * 0.6, r * 0.85, r * 0.2)): ctx.arc(x + dx, y + dy, rr, 0, 6.283); ctx.fill()
    for i in range(7):
        aa = i / 7 * 6.283; ctx.arc(x + r * 0.7 * math.cos(aa), y + r * 0.45 * math.sin(aa), r * 0.45, 0, 6.283); ctx.fill()

def pharaoh_hat(ctx, x, y, s):
    if s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(7):
        ctx.set_source_rgb(*(rgb((40, 60, 160) if i % 2 else (236, 190, 70))[:3]))
        ctx.move_to(-120 + i * 6, -40 + i * 26); ctx.line_to(120 - i * 6, -40 + i * 26); ctx.line_to(140 - i * 4, -14 + i * 26); ctx.line_to(-140 + i * 4, -14 + i * 26); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0.93, 0.75, 0.28); ctx.arc(0, -60, 110, math.pi, 0); ctx.close_path(); ctx.fill()
    ctx.restore()

def sarcophagus(ctx, x, y, s, a=1.0):
    if s <= 1e-3: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    vshade(ctx, lambda c: (c.new_sub_path(), rrect(c, -110, -420, 220, 420, 90)), (226, 176, 80), (170, 120, 50), off=12, cell=10,
           highlights=[(-40, -360, 30, 90, 0.2)])
    ctx.set_source_rgb(0.2, 0.3, 0.6)
    for i in range(5): ctx.rectangle(-90, -200 + i * 36, 180, 14); ctx.fill()
    ctx.set_source_rgb(0.95, 0.85, 0.6); ctx.arc(0, -320, 50, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.arc(-18, -326, 7, 0, 6.283); ctx.fill(); ctx.arc(18, -326, 7, 0, 6.283); ctx.fill()
    ctx.restore()

def big_text(ctx, x, y, text, size, col=LIME, a=1.0, k=1.0):
    if a <= 0 or k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); f_(ctx, CAP_FONT, size)
    w = tw(ctx, text); ctx.set_source_rgba(0, 0, 0, 0.45 * a); ctx.move_to(-w / 2 + 6, 8); ctx.show_text(text)
    ctx.set_source_rgba(*rgb(col, a)); ctx.move_to(-w / 2, 0); ctx.show_text(text); ctx.restore()

def ear_ring(ctx, x, y, T, a):
    if a > 0:
        ctx.save(); ctx.set_dash([18, 12], T * 40); ctx.set_source_rgba(*rgb(HL, a)); ctx.set_line_width(8); ctx.arc(x, y, 120, 0, 6.283); ctx.stroke(); ctx.restore()

def push(e_key, zoom, fx, fy): return (e_key - 0.05, 0.28, zoom, fx, fy)

# ================================================================== HOOK
def hook_1(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    desert(ctx, T, sunset=True)
    x = lerp(-300, DX - 40, eout(min(1, t / 1.6)))
    donkey(ctx, x, DY, 0.85, T, walk=1.0 - ap(t, 1.6, 0.4), pack=1.0)
    ctx.restore()
    counter2(ctx, t, e[1], 0, 7000, CY, dur=0.9, suffix=" AÑOS", size=64)

def hook_2(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1000)])
    dark_room(ctx, (14, 12, 24), spot=(120, 140, 255), sy=1000, a=0.16)
    donkey(ctx, DX, DY, DS, T, pal=dict(DONKEY, base=(50, 50, 64), dark=(30, 30, 42), dots=(24, 24, 34), hi=(80, 80, 96), pale=(70, 70, 84), pale_d=(50, 50, 62), ear_in=(70, 60, 70)))
    ctx.restore()
    big_q(ctx, 540, 760, 260 * pop(t, 0.3), T, a=ap(t, 0.3))
    ch(ctx, t, e[5], "¿DE QUÉ ES CAPAZ?")

def hero(ctx, t, T, d, e, bray=0.0, keys=None, **kw):
    ctx.save(); cam_moves(ctx, t, keys or [(0, d, 1.05, 540, 1000)])
    sunburst(ctx, T)
    donkey(ctx, DX, DY, DS, T, bray=bray, **kw)
    ctx.restore()

def hook_3(ctx, t, T, d, e):
    fx, fy = face()
    hero(ctx, t, T, d, e, keys=[(0, d, 1.04, 540, 1000), push(e[6], 1.7, fx, fy), (e[7], 0.5, 1.0, 540, 1000)], ear_r=0.3 * math.sin(T * 2))
    ch(ctx, t, e[6], "EL BURRO", t1=e[7])
    ch(ctx, t, e[7], "5 DATOS", t1=e[9])
    ch(ctx, t, e[9], "¿SUPERPODER?")

# ================================================================== DATO 1: orejas
def d1_a(ctx, t, T, d, e):
    ex, ey = earpt()
    hero(ctx, t, T, d, e, keys=[(0, d, 1.04, 540, 1000), push(e[1], 1.9, ex, ey + 40)], ear_l=0.5 * math.sin(T * 3), ear_r=0.5 * math.sin(T * 3 + 2))
    ch(ctx, t, 0.1, "DATO 1", t1=e[1]); ch(ctx, t, e[1], "OREJAS GIGANTES")
    progress(ctx, t, 0)

def d1_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050)])
    paper(ctx, (236, 228, 214))
    horse2(ctx, 760, 1250, 0.62, T, a=1.0)
    donkey(ctx, 300, 1250, 0.62, T, ear_r=0.2)
    ex, ey = earpt(300, 1250, 0.62); ear_ring(ctx, ex, ey, T, ap(t, e[2]))
    ear_ring(ctx, 760 + 270 * 0.62, 1250 - 530 * 0.62, T, ap(t, e[3]) * 0.6)
    ctx.restore()
    ch(ctx, t, e[3], "VS. CABALLO", t1=e[4]); ch(ctx, t, e[4], "NO SON DE ADORNO")
    progress(ctx, t, 0)

def d1_c(ctx, t, T, d, e):
    ex, ey = earpt()
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.6, ex, ey + 120), (0, d, 1.7, ex, ey + 120)])
    dark_room(ctx, (18, 20, 40), spot=(120, 160, 255), sy=ey + 100, a=0.2)
    side = 1 if (t // 1.0) % 2 == 0 else -1
    donkey(ctx, DX, DY, DS, T, ear_l=0.9 * side, ear_r=-0.9 * side)
    ctx.restore()
    wave_rings(ctx, 120, 820, T, e[7], t, ang=0.0); wave_rings(ctx, 960, 820, T, e[8], t, ang=math.pi)
    ch(ctx, t, e[6], "POR SEPARADO", t1=e[8]); ch(ctx, t, e[8], "¿DE DÓNDE VIENE?")
    progress(ctx, t, 0)

def d1_d(ctx, t, T, d, e):
    ex, ey = earpt()
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.5, ex, ey + 150), (0, d, 1.6, ex, ey + 150)])
    xray_grid(ctx)
    donkey(ctx, DX, DY, DS, T, xray=0.7)
    # glowing vessels in the ears
    k = ap(t, e[10] if len(e) > 10 else 0.5)
    ctx.set_source_rgba(1, 0.3, 0.3, 0.85 * k); ctx.set_line_width(5)
    for (bx, by, ang) in ((DX + 255, DY - 585, -0.35), (DX + 230, DY - 590, -0.35)):
        for j in range(3):
            ctx.move_to(bx + j * 8, by); ctx.curve_to(bx + 20 + j * 6 + 40 * math.sin(ang), by - 60, bx - 10 + 70 * math.sin(ang), by - 110, bx + j * 4 + 140 * math.sin(ang), by - 150); ctx.stroke()
    ctx.restore()
    if t > e[12] - 0.2: heat_lines(ctx, 600, 560, T, a=ap(t, e[12] - 0.2))
    ch(ctx, t, e[10] if len(e) > 10 else 0.5, "SANGRE CERCA DE LA PIEL", t1=e[12], size=44); ch(ctx, t, e[12], "SUELTAN CALOR")
    progress(ctx, t, 0)

def d1_e(ctx, t, T, d, e):
    fx, fy = muzzle()
    hero(ctx, t, T, d, e, bray=ap(t, e[13], 0.2), keys=[(0, d, 1.04, 540, 1000), push(e[13], 1.5, fx - 60, fy)])
    if t > e[13]: wave_rings(ctx, fx + 40, fy, T, e[13], t, ang=-0.3, rmax=600)
    ch(ctx, t, e[13], "REBUZNO", t1=e[15])
    counter2(ctx, t, e[15], 0, 3, CY, dur=0.6, suffix=" KM", size=64)
    progress(ctx, t, 0)

def d1_f(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    paper(ctx, (226, 236, 222))
    n = 28; shown = int(clamp((t - e[18] + 0.6) / 1.2) * n) if t > e[18] - 0.6 else 3
    for i in range(n):
        if i >= shown: break
        row, col = divmod(i, 4)
        field_icon(ctx, 190 + col * 235, 560 + row * 92, 220, a=1.0)
    ctx.restore()
    toy_person(ctx, 160, 1320, 0.42, T, shirt=(230, 70, 60), face="o", arm_up=1.0)
    wave_rings(ctx, 230, 1110, T, 0.0, t, ang=-0.5, rmax=260)
    counter2(ctx, t, e[18], 0, 28, CY, dur=1.2, suffix=" CANCHAS", size=58)
    progress(ctx, t, 0)

def d1_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.07, 540, 1050)])
    desert(ctx, T, hot=0.3)
    donkey(ctx, 190, 1230, 0.36, T, bray=0.6 + 0.4 * math.sin(T * 3))
    donkey(ctx, 870, 1130, 0.24, T, flip=True, ear_l=0.8, ear_r=0.8)
    wave_rings(ctx, 320, 1000, T, 0.0, t, ang=-0.1, rmax=520, a=0.9)
    ctx.restore()
    ch(ctx, t, e[22] if len(e) > 22 else 1.0, "DESIERTO")
    progress(ctx, t, 0)

def d1_h(ctx, t, T, d, e):
    fx, fy = face()
    hero(ctx, t, T, d, e, keys=[(0, d, 1.06, 540, 1000)], look=1.0, ear_r=0.6)
    # follow graphic (~2.5 s)
    ts = e[25] - 0.15
    if ts <= t < ts + 2.6: chip2(ctx, t, ts, "+ SÍGUEME", y=560, size=82)
    if t > e[26]:
        ch(ctx, t, e[26], "¿TERCO?")
        red_x(ctx, 540, CY, 90, ap(t, e[27], 0.25), w=18)
    progress(ctx, t, 0)

# ================================================================== DATO 2: no es terco
def d2_a(ctx, t, T, d, e):
    hero(ctx, t, T, d, e, keys=[(0, d, 1.05, 540, 1000)], ear_l=-0.2, ear_r=0.2)
    ch(ctx, t, 0.1, "DATO 2", t1=e[2]); ch(ctx, t, e[2], "TERCO")
    red_x(ctx, 540, CY, 110, ap(t, e[2] + 0.25, 0.25), w=20)
    progress(ctx, t, 1)

def d2_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050)]); shake(ctx, t, e[4], 10)
    paper(ctx, (236, 228, 214))
    hx = lerp(560, 1500, ease(clamp((t - e[4]) / 1.2))) if t > e[4] else 560
    if t > e[4]: speed_lines(ctx, t, (120, 110, 100), ymin=900, ymax=1250, a=0.5)
    horse2(ctx, hx, 1250, 0.85, T, run=1.0 if t > e[4] else 0.2)
    ctx.restore()
    ch(ctx, t, 0.2, "CABALLO ASUSTADO", t1=e[4]); ch(ctx, t, e[4], "HUYE")
    progress(ctx, t, 1)

def d2_c(ctx, t, T, d, e):
    fx, fy = face()
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[7], 1.6, fx - 40, fy - 20)])
    dark_room(ctx, (30, 24, 44), spot=(255, 220, 150), sy=1000, a=0.2)
    donkey(ctx, DX, DY, DS, T, ear_l=0.8, ear_r=0.8, breathe=0.3)
    ctx.restore()
    thought(ctx, 300, 640, 150, a=ap(t, e[6]))
    if t > e[6]: big_q(ctx, 300, 700, 150, T, a=ap(t, e[6]), col=(40, 40, 60))
    ch(ctx, t, e[6], "QUIETO", t1=e[7]); ch(ctx, t, e[7], "PIENSA")
    progress(ctx, t, 1)

def d2_d(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050)])
    paper(ctx, (232, 226, 240))
    s = 0.75 if int(t * 6) % 2 == 0 or t < e[10] else 0.75
    ctx.save(); shake(ctx, t, e[10], 8, d=0.6)
    toy_person(ctx, 140 + 10 * math.sin(T * 9) * (t > e[10]), 1300, 0.55, T, shirt=(40, 110, 220), face="worried", arm_up=0.35)
    ctx.restore()
    donkey(ctx, 560, 1300, 0.75, T, ear_l=0.7, ear_r=0.7)
    ctx.restore()
    ch(ctx, t, 0.3, "¿PELIGRO?", t1=e[9]); ch(ctx, t, e[9], "NI UN PASO", t1=e[10]); ch(ctx, t, e[10], "AUNQUE LO EMPUJES", size=48)
    progress(ctx, t, 1)

def d2_e(ctx, t, T, d, e):
    fx, fy = face()
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[14], 1.6, fx - 60, fy)])
    dark_room(ctx, (40, 10, 14), spot=(255, 80, 60), sy=1000, a=0.2)
    donkey(ctx, DX - 60, DY, DS, T, ear_l=1.0, ear_r=1.0)
    ctx.restore()
    glow_eyes(ctx, 960, 900, 1.4, T, col=(255, 210, 60), a=ap(t, 0.3))
    ch(ctx, t, e[13] if len(e) > 13 else 0.8, "NO HUYE", t1=e[14]); ch(ctx, t, e[14], "SE ENFRENTA")
    progress(ctx, t, 1)

def d2_f(ctx, t, T, d, e):
    dark_room(ctx, (10, 12, 30), spot=(80, 120, 255), sy=960, a=0.15)
    for i in range(60):
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(T * 2 + i)); ctx.arc((i * 137) % 1080, (i * 263) % 1920, 1.6, 0, 6.283); ctx.fill()
    k = eout(min(1, t / max(d, 0.1)))
    pin = (-100, 53) if t < e[17] else (-100, 38)
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.0, 540, 900), (0.2, d - 0.2, 1.6, 540, 900)])
    globe2(ctx, 540, 900, 400, T, lon0=lerp(-30, -100, k), lat0=lerp(10, 45, k), pin=pin if t > e[16] else None, pin_t=e[16])
    ctx.restore()
    ch(ctx, t, e[16], "CANADÁ", t1=e[17]); ch(ctx, t, e[17], "ESTADOS UNIDOS")
    progress(ctx, t, 1)

def d2_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1100)])
    pasture(ctx, T)
    for i, (sx, sy, ss) in enumerate(((160, 1150, 0.5), (330, 1180, 0.55), (780, 1160, 0.5), (940, 1200, 0.55), (250, 1330, 0.6), (850, 1340, 0.6))):
        sheep2(ctx, sx, sy, ss * pop(t, 0.1 * i), T, phase=i, flip=i % 2 == 1)
    donkey(ctx, 540, 1350, 0.62, T, ear_l=0.6, ear_r=0.6)
    ctx.restore()
    ch(ctx, t, e[18] if len(e) > 18 else 0.5, "GUARDIÁN DE OVEJAS")
    progress(ctx, t, 1)

def d2_h(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1100)])
    pasture(ctx, T)
    flee = ap(t, e[20], 0.3)
    cx = lerp(880, 1500, ease(clamp((t - e[20]) / 1.6))) if t > e[20] else 880
    coyote2(ctx, cx, 1330, 0.6, T, run=1.0 if t > e[20] else 0.0, flee=flee, flip=t > e[20])
    dxp = lerp(300, 520, ease(clamp((t - e[20]) / 1.6)))
    donkey(ctx, dxp, 1330, 0.6, T, bray=1.0 - ap(t, e[20] + 0.8, 0.3), walk=1.0 if t > e[20] else 0.0)
    mx, my = muzzle(dxp, 1330, 0.6)
    if t < e[20] + 0.8: wave_rings(ctx, mx + 30, my, T, 0.0, t, ang=-0.2, rmax=380)
    ctx.restore()
    ch(ctx, t, 0.1, "REBUZNA", t1=e[20]); ch(ctx, t, e[20], "COYOTE")
    progress(ctx, t, 1)

def d2_i(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)]); shake(ctx, t, e[24] if len(e) > 24 else 1.0, 16, 0.3)
    sunburst(ctx, T, c1=(200, 60, 60), c2=(150, 30, 40))
    coyote2(ctx, 900, 1330, 0.5, T, flip=True, flee=1.0, run=0.2)
    donkey(ctx, 460, 1300, 0.78, T, rear=ap(t, 0.2, 0.4), ear_l=1.0, ear_r=1.0)
    ctx.restore()
    ch(ctx, t, e[23] if len(e) > 23 else 0.5, "EN DOS PATAS", t1=e[25] if len(e) > 25 else None)
    if len(e) > 25: ch(ctx, t, e[25], "PATAS DELANTERAS")
    progress(ctx, t, 1)

# ================================================================== DATO 3: lluvia
def d3_a(ctx, t, T, d, e):
    fx, fy = face()
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000), push(e[2], 1.6, fx - 60, fy + 20)])
    rain_sky(ctx, T)
    donkey(ctx, DX, DY, DS, T, wet=ap(t, e[2], 0.6), ear_l=-0.9, ear_r=-0.9)
    rain(ctx, T)
    ctx.restore()
    ch(ctx, t, 0.1, "DATO 3", t1=e[2]); ch(ctx, t, e[2], "ODIA LA LLUVIA")
    progress(ctx, t, 2)

def d3_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050)])
    paper(ctx, (236, 228, 214))
    horse2(ctx, 790, 1250, 0.5, T)
    donkey(ctx, 330, 1250, 0.62, T)
    ctx.restore()
    magnifier(ctx, 330, 1060, 130, a=ap(t, 0.3), ang=0.9)
    # oil drops: horse has more
    for i in range(4):
        drop(ctx, 700 + i * 60, 700 + 20 * (i % 2), 0.9, (240, 190, 60), a=ap(t, e[4] + 0.1 * i) if len(e) > 4 else 1)
    drop(ctx, 300, 720, 0.9, (240, 190, 60), a=ap(t, e[4]) if len(e) > 4 else 1)
    ch(ctx, t, e[4] if len(e) > 4 else 0.4, "MENOS GRASA")
    progress(ctx, t, 2)

def d3_c(ctx, t, T, d, e):
    hero(ctx, t, T, d, e, keys=[(0, d, 1.06, 540, 1000)], breathe=2.0)
    ch(ctx, t, 0.1, "SUAVE Y ESPONJOSO", t1=e[8], size=50); ch(ctx, t, e[8], "IMPERMEABLE")
    red_x(ctx, 540, CY, 100, ap(t, e[8] + 0.2, 0.25), w=18)
    progress(ctx, t, 2)

def d3_d(ctx, t, T, d, e):
    xray_grid(ctx)
    # skin cross-section: hair on top, skin band, drops soaking through
    ctx.set_source_rgb(0.86, 0.62, 0.58); ctx.rectangle(0, 1080, W, 220); ctx.fill()
    ctx.set_source_rgb(0.7, 0.45, 0.42); ctx.rectangle(0, 1080, W, 26); ctx.fill()
    ctx.set_source_rgba(0.75, 0.72, 0.78, 1); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(34):
        x = 20 + i * 31; ctx.move_to(x, 1080); ctx.curve_to(x + 10, 1000, x - 10 + 20 * math.sin(T * 2 + i), 920, x + 24 * math.sin(i), 840); ctx.stroke()
    for i in range(8):
        ph = ((t * 0.55 + i * 0.13) % 1.0); x = 80 + i * 130
        y = lerp(560, 1130, ph)
        drop(ctx, x, y, 1.1, (120, 190, 255), a=1.0)
    ch(ctx, t, e[11] if len(e) > 11 else 1.0, "HASTA LA PIEL")
    progress(ctx, t, 2)

def d3_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1050)])
    rain_sky(ctx, T, dark=True)
    roof(ctx, 560, 1320, 620, pop(t, 0.2))
    donkey(ctx, 560, 1300, 0.68, T, ear_l=0.3, ear_r=0.3)
    ctx.save(); ctx.rectangle(0, 0, 160, H); ctx.rectangle(960, 0, 120, H); ctx.rectangle(0, 0, W, 740); ctx.clip(); rain(ctx, T); ctx.restore()
    ctx.restore()
    ch(ctx, t, e[14] if len(e) > 14 else 0.8, "BUSCA UN TECHO")
    progress(ctx, t, 2)

def d3_f(ctx, t, T, d, e):
    dark_room(ctx, (10, 12, 30), spot=(80, 120, 255), sy=960, a=0.15)
    for i in range(60):
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(T * 2 + i)); ctx.arc((i * 137) % 1080, (i * 263) % 1920, 1.6, 0, 6.283); ctx.fill()
    k = eout(min(1, t / max(d, 0.1)))
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.0, 540, 900), (0.2, d - 0.2, 1.8, 540, 900)])
    globe2(ctx, 540, 900, 400, T, lon0=lerp(-20, 38, k), lat0=lerp(0, 15, k), pin=(38, 15) if t > e[17] else None, pin_t=e[17])
    ctx.restore()
    ch(ctx, t, e[17], "LUGARES SECOS", t1=e[18]); ch(ctx, t, e[18], "ÁFRICA")
    progress(ctx, t, 2)

def d3_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.1, 540, 1000)])
    dark_room(ctx, (20, 18, 30), spot=(255, 210, 120), sy=1050, a=0.22)
    toy_person(ctx, 250, 1300, 0.5, T, shirt=(220, 60, 60), face="o")
    donkey(ctx, 640, 1300, 0.62, T, pack=ap(t, 0.5, 0.3))
    ctx.restore()
    big_q(ctx, 540, 720, 220 * pop(t, 0.3), T, a=1.0)
    ch(ctx, t, e[21] if len(e) > 21 else 1.0, "LO CAMBIÓ TODO")
    progress(ctx, t, 2)

# ================================================================== DATO 4: historia
def d4_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    sunburst(ctx, T, c1=(236, 150, 50), c2=(200, 110, 30))
    donkey(ctx, DX, DY, DS, T, pack=ap(t, e[3] - 0.2, 0.35), walk=0.6)
    ctx.restore()
    ch(ctx, t, 0.1, "DATO 4", t1=e[3]); ch(ctx, t, e[3], "CAMIONES DE LA HISTORIA", size=44)
    progress(ctx, t, 3)

def d4_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 900)])
    xray_grid(ctx)
    dna_icon(ctx, 540, 880, 620, T, a=ap(t, 0.0, 0.3))
    ctx.restore()
    ch(ctx, t, 0.0, "ADN", t1=e[5]); ch(ctx, t, e[5], "ESTUDIO 2022")
    progress(ctx, t, 3)

def d4_c(ctx, t, T, d, e):
    dark_room(ctx, (10, 12, 30), spot=(80, 120, 255), sy=960, a=0.15)
    for i in range(60):
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(T * 2 + i)); ctx.arc((i * 137) % 1080, (i * 263) % 1920, 1.6, 0, 6.283); ctx.fill()
    k = eout(min(1, t / max(d, 0.1)))
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.0, 540, 900), (0.2, d - 0.2, 1.8, 540, 900)])
    globe2(ctx, 540, 900, 400, T, lon0=lerp(0, 40, k), lat0=lerp(20, 3, k), pin=(40, 3) if t > e[10] else None, pin_t=e[10])
    ctx.restore()
    counter2(ctx, t, e[8], 0, 7000, 560, dur=0.9, suffix=" AÑOS", size=70)
    ch(ctx, t, e[10], "ESTE DE ÁFRICA")
    progress(ctx, t, 3)

def d4_d(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1050)])
    desert(ctx, T, sunset=True)
    pyramid_icon(ctx, 330, 1100, 1.6, a=1.0); pyramid_icon(ctx, 720, 1120, 1.1, a=1.0)
    ctx.restore()
    ch(ctx, t, 0.0, "ABYDOS", t1=e[12]); ch(ctx, t, e[12], "EGIPTO")
    progress(ctx, t, 3)

def d4_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1000)])
    tomb_bg(ctx, T)
    sarcophagus(ctx, 540, 1280, 1.3 * pop(t, 0.1))
    ctx.restore()
    ch(ctx, t, e[15] if len(e) > 15 else 0.6, "PRIMEROS FARAONES")
    progress(ctx, t, 3)

def d4_f(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    paper(ctx, (232, 222, 200))
    for i in range(10):
        row, col = divmod(i, 5); ti = e[17] - 0.3 + 0.08 * i
        donkey(ctx, 130 + col * 205 + (60 if row else 0), 900 + row * 300, 0.26 * pop(t, ti), T + i * 0.7, a=1.0 if t >= ti else 0.0)
    ctx.restore()
    counter2(ctx, t, e[17], 0, 10, CY, dur=0.8, suffix=" BURROS", size=64)
    progress(ctx, t, 3)

def d4_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    tomb_bg(ctx, T)
    donkey(ctx, DX, DY, DS, T, xray=0.9, pal=dict(DONKEY, ear_in=(60, 140, 200)))
    ctx.restore()
    counter2(ctx, t, e[19] if len(e) > 19 else 0.3, 0, 5000, CY, dur=0.9, suffix=" AÑOS", size=64)
    progress(ctx, t, 3)

def d4_h(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.1, 540, 950)])
    xray_grid(ctx)
    donkey(ctx, DX, DY, DS, T, xray=1.0, pack=1.0)
    for (jx, jy) in ((DX + 165, DY - 60), (DX - 140, DY - 55), (DX + 160, DY - 180), (DX - 150, DY - 170), (DX + 60, DY - 425), (DX - 40, DY - 430)):
        k = ap(t, e[21] if len(e) > 21 else 0.5) * (0.6 + 0.4 * math.sin(T * 6 + jx))
        g = cairo.RadialGradient(jx, jy, 0, jx, jy, 55); g.add_color_stop_rgba(0, 1, 0.25, 0.2, 0.9 * k); g.add_color_stop_rgba(1, 1, 0.25, 0.2, 0)
        ctx.set_source(g); ctx.arc(jx, jy, 55, 0, 6.283); ctx.fill()
    ctx.restore()
    ch(ctx, t, e[21] if len(e) > 21 else 0.5, "DESGASTE", t1=e[22] if len(e) > 22 else None)
    if len(e) > 22: ch(ctx, t, e[22], "DE CARGAR PESO")
    progress(ctx, t, 3)

def d4_i(ctx, t, T, d, e):
    fx, fy = face()
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    sunburst(ctx, T, c1=(236, 190, 70), c2=(196, 140, 40))
    donkey(ctx, DX, DY, DS, T, pack=1.0, walk=0.5)
    pharaoh_hat(ctx, fx - 20, fy - 110, 0.7 * pop(t, e[26] - 0.1 if len(e) > 26 else 0.5))
    ctx.restore()
    ch(ctx, t, e[25] if len(e) > 25 else 0.3, "LOS CAMIONES DEL FARAÓN", size=44)
    progress(ctx, t, 3)

def d4_j(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.15, 540, 900)])
    dark_room(ctx, (14, 12, 24), spot=(226, 255, 58), sy=900, a=0.12)
    ctx.restore()
    big_text(ctx, 540, 1000, "#5", 380, k=pop(t, 0.05))
    ch(ctx, t, e[29] if len(e) > 29 else 1.0, "¿SUPERPODER?")
    progress(ctx, t, 3)

# ================================================================== DATO 5: agua
def d5_a(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1000)])
    desert(ctx, T, hot=1.0)
    donkey(ctx, lerp(-200, DX, eout(min(1, t / 1.4))), DY, DS, T, walk=1.0 - ap(t, 1.4, 0.4))
    ctx.restore()
    ch(ctx, t, 0.1, "DATO 5", t1=e[3]); ch(ctx, t, e[3], "CAMPEÓN DEL DESIERTO", size=48)
    progress(ctx, t, 4)

def water_tank(ctx, x, y, w, h, level, T):
    ctx.set_source_rgba(0, 0, 0, 0.35); rrect(ctx, x, y, w, h, 20); ctx.fill()
    lv = h * level
    ctx.save(); rrect(ctx, x, y, w, h, 20); ctx.clip()
    ctx.set_source_rgba(0.3, 0.65, 1, 0.9); ctx.move_to(x, y + h - lv)
    for k in range(0, int(w) + 20, 20): ctx.line_to(x + k, y + h - lv + 6 * math.sin(k * 0.05 + T * 5))
    ctx.line_to(x + w, y + h); ctx.line_to(x, y + h); ctx.close_path(); ctx.fill(); ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(6); rrect(ctx, x, y, w, h, 20); ctx.stroke()

def d5_b(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1000)])
    xray_grid(ctx)
    donkey(ctx, DX - 80, DY, 0.85, T, xray=1.0)
    ctx.restore()
    lvl = 1.0 - 0.3 * ease(clamp((t - e[5]) / 1.0)) if t > e[5] else 1.0
    water_tank(ctx, 880, 560, 120, 420, lvl, T)
    counter2(ctx, t, e[5], 0, 30, CY, dur=1.0, suffix=" %", size=72)
    ch(ctx, t, e[6] if len(e) > 6 else 1.5, "DE SU PESO EN AGUA", y=CY - 110, size=44)
    progress(ctx, t, 4)

def d5_c(ctx, t, T, d, e):
    hero(ctx, t, T, d, e, keys=[(0, d, 1.05, 540, 1000)], ear_l=0.5, ear_r=0.5)
    ch(ctx, t, e[9] if len(e) > 9 else 0.3, "Y SE RECUPERA")
    progress(ctx, t, 4)

def d5_d(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1050)])
    paper(ctx, (240, 222, 216))
    toy_person(ctx, 420, 1320, 0.8, T, shirt=(40, 110, 220), face="worried")
    thermometer(ctx, 800, 1000, 420, 0.9, a=1.0)
    ctx.restore()
    ch(ctx, t, e[13] if len(e) > 13 else 1.0, "¡EMERGENCIA!", fg=(255, 90, 70))
    progress(ctx, t, 4)

def trough(ctx, x, y, s, T):
    """Water trough whose rim sits at the lowered donkey's muzzle; (x, y) = donkey placement."""
    cx, top = x + 340 * s, y - 250 * s; w, h = 330 * s, 250 * s
    ctx.set_source_rgb(0.25, 0.6, 0.9); ell(ctx, cx, top + 6 * s, w / 2 - 10 * s, 22 * s); ctx.fill()
    for i in range(3):
        ph = (T * 0.8 + i / 3) % 1; ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - ph)); ctx.set_line_width(3)
        ell(ctx, cx - 40 * s, top + 6 * s, 20 * s + 90 * s * ph, 5 * s + 12 * s * ph); ctx.stroke()
    vshade(ctx, lambda c: (c.new_sub_path(), rrect(c, cx - w / 2, top + 18 * s, w, h - 18 * s, 14 * s)), (150, 104, 66), (104, 70, 44), off=8, cell=9)
    ctx.set_source_rgb(0.42, 0.28, 0.18)
    for i in range(3): ctx.rectangle(cx - w / 2, top + 18 * s + i * 75 * s, w, 8 * s); ctx.fill()

def d5_e(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1050)])
    desert(ctx, T, hot=0.4)
    donkey(ctx, 380, 1300, 0.75, T, head=ap(t, 0.6, 0.6))
    trough(ctx, 380, 1300, 0.75, T)
    ctx.restore()
    ch(ctx, t, 0.3, "ENCUENTRA AGUA")
    progress(ctx, t, 4)

def d5_f(ctx, t, T, d, e):
    mx, my = muzzle(DX - 120, DY, DS, head=1.0)
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.3, mx, my - 100), (0, d, 1.42, mx, my - 100)])
    desert(ctx, T, hot=0.4)
    donkey(ctx, DX - 120, DY, DS, T, head=1.0)
    trough(ctx, DX - 120, DY, DS, T)
    ctx.restore()
    ch(ctx, t, e[17], "24–30 LITROS", t1=e[19], size=60)
    ch(ctx, t, e[19], "2–5 MINUTOS", size=60)
    progress(ctx, t, 4)

def d5_g(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050)])
    paper(ctx, (222, 232, 240))
    for i in range(3):
        ti = e[21] - 0.3 + 0.2 * i
        if t >= ti: bucket(ctx, 220 + i * 320, 1100, 1.2 * pop(t, ti), a=1.0, holes=False)
    ctx.restore()
    ch(ctx, t, e[21], "3 CUBETAS", t1=e[23] if len(e) > 23 else None)
    if len(e) > 23: ch(ctx, t, e[23], "¡DE GOLPE!")
    progress(ctx, t, 4)

def d5_h(ctx, t, T, d, e):
    fx, fy = face()
    hero(ctx, t, T, d, e, keys=[(0, d, 1.04, 540, 1000), push(e[25] if len(e) > 25 else 0.8, 1.5, fx, fy)], ear_l=0.6, ear_r=0.6)
    ch(ctx, t, e[25] if len(e) > 25 else 0.8, "SIN PROBLEMA")
    progress(ctx, t, 4)

def d5_i(ctx, t, T, d, e):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1000)])
    dark_room(ctx, (24, 20, 34), spot=(255, 240, 200), sy=1050, a=0.25)
    donkey(ctx, DX, DY, DS, T, look=1.0)
    ctx.restore()
    ch(ctx, t, e[28] if len(e) > 28 else 1.0, "¿TONTO?")
    red_x(ctx, 540, CY, 100, ap(t, (e[28] if len(e) > 28 else 1.0) + 0.3, 0.25), w=18)
    progress(ctx, t, 4)

# ================================================================== OUTRO: pull-back to the opening picture, then the brand badge
def outro_a(ctx, t, T, d, e):
    fx, fy = face()
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.6, fx, fy), (0.1, min(3.4, d), 1.04, 540, 1000)])
    sunburst(ctx, T)
    donkey(ctx, DX, DY, DS, T, ear_l=0.4 * math.sin(T * 2), ear_r=0.4 * math.sin(T * 2 + 1))
    ctx.restore()
    ch(ctx, t, e[3] if len(e) > 3 else 1.5, "COMENTA")

_OUTRO_BG = BG((30, 40, 120), (12, 14, 40), (240, 190, 90), 7)
def outro_b(ctx, t, T, d, e):
    scene_outro(ctx, t, T, _OUTRO_BG)
    chip2(ctx, t, 0.0, "+ SÍGUEME", y=CY, size=70)

PLAN = {
    "hook":  [(0, hook_1), (3, hook_2), (6, hook_3)],
    "dato1": [(0, d1_a), (2, d1_b), (5, d1_c), (9, d1_d), (13, d1_e), (16, d1_f), (20, d1_g), (24, d1_h)],
    "dato2": [(0, d2_a), (3, d2_b), (5, d2_c), (8, d2_d), (11, d2_e), (15, d2_f), (18, d2_g), (19, d2_h), (21, d2_i)],
    "dato3": [(0, d3_a), (3, d3_b), (6, d3_c), (9, d3_d), (12, d3_e), (15, d3_f), (19, d3_g)],
    "dato4": [(0, d4_a), (4, d4_b), (7, d4_c), (11, d4_d), (14, d4_e), (16, d4_f), (18, d4_g), (20, d4_h), (24, d4_i), (27, d4_j)],
    "dato5": [(0, d5_a), (4, d5_b), (8, d5_c), (10, d5_d), (14, d5_e), (16, d5_f), (20, d5_g), (24, d5_h), (26, d5_i)],
    "outro": [(0, outro_a), (5, outro_b)],
}
LIGHT_SHOTS = {d1_b, d1_f, d2_b, d2_d, d3_b, d4_f, d5_d, d5_g}
_state = {"light": False}

def is_light(name, t):
    return _state["light"]

def build(EV):
    out = []
    for name, shots in PLAN.items():
        ev = EV[name]
        starts = [(0.0 if ci == 0 else max(0.0, ev[ci] - 0.08), fn) for ci, fn in shots]
        def draw(ctx, t, T, st, starts=starts, ev=ev):
            i = max(k for k, (s0, _) in enumerate(starts) if s0 <= t)
            s0, fn = starts[i]
            d = (starts[i + 1][0] - s0) if i + 1 < len(starts) else 6.0
            e = [x - s0 for x in ev]          # chunk times of the whole scene, relative to this shot's start
            _state["light"] = fn in LIGHT_SHOTS
            ctx.save(); fn(ctx, t - s0, T, d, e); ctx.restore()
        out.append((name, _OUTRO_BG, draw))
    return out
