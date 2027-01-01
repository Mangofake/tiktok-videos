"""VECTOR STYLE EXAMPLE (approved by the owner 2026-12-31): the axolotl segment of ep03 (13.6-36.6 s).
Copy its ideas into an episode's scenes.py (shots every ~2-3 s inside each timeline scene, cam_moves pushes on key
words, vshade animals, chip2 labels). Standalone: python3 pipeline/vector_example.py stills 1,2 | render PART NPARTS"""
import sys, os, json, math, subprocess
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(REPO, "pipeline"))
import render_lib as L
from render_lib import *
from v2 import *

OFF, END = 13.6, 23.0
TL = json.load(open(os.path.join(REPO, "episodes/ep03/timeline.json")))
CAPS = [(a - OFF, min(b - OFF, END), L.c(*d.split())) for a, b, d in TL["caps"] if OFF - 0.5 <= a < OFF + END]
def A(x): return x - OFF            # absolute ep03 time -> test time

def canal(ctx, T):
    vgrad(ctx, (40, 150, 140), (10, 60, 70))
    for i in range(6):   # light rays
        x = 120 + i * 190 + 30 * math.sin(T * 0.4 + i)
        ctx.set_source_rgba(1, 1, 0.9, 0.06); ctx.move_to(x - 40, 0); ctx.line_to(x + 40, 0); ctx.line_to(x + 160, 1920); ctx.line_to(x + 20, 1920); ctx.fill()
    for i in range(14):  # reeds
        x = i * 85 + 20 * math.sin(i * 3.1); h = 380 + 160 * math.sin(i * 1.7) ** 2
        ctx.set_source_rgb(*rgb((24, 90, 60) if i % 2 else (34, 110, 70))[:3]); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, 1920); ctx.curve_to(x + 10, 1920 - h / 2, x + 30 * math.sin(T + i), 1920 - h, x + 40 * math.sin(T * 0.8 + i), 1920 - h - 60); ctx.stroke()
    ctx.set_source_rgb(0.32, 0.24, 0.16); ctx.rectangle(0, 1700, 1080, 220); ctx.fill()
    halftone(ctx, a=0.10, cell=12); vignette(ctx, 0.5)
    for i in range(10):  # bubbles
        by = 1900 - ((T * 120 + i * 190) % 1900); bx = 100 + i * 97 + 20 * math.sin(T * 2 + i)
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(3); ctx.arc(bx, by, 8 + i % 3 * 4, 0, 6.283); ctx.stroke()

def poof(ctx, x, y, t, t0):
    k = (t - t0) / 0.4
    if 0 <= k < 1:
        for i in range(8):
            a = i * 0.785; r = 30 + 90 * k
            ctx.set_source_rgba(1, 1, 1, 1 - k); ctx.arc(x + r * math.cos(a), y + r * math.sin(a), 18 * (1 - k) + 4, 0, 6.283); ctx.fill()

def dashed_ring(ctx, x, y, r, T, a=1.0, col=(240, 52, 44)):
    if a <= 0: return
    ctx.save(); ctx.set_dash([18, 12], T * 40); ctx.set_source_rgba(*rgb(col, a)); ctx.set_line_width(8); ctx.arc(x, y, r, 0, 6.283); ctx.stroke(); ctx.restore()

AX, AY, AS = 560, 1120, 1.45      # hero placement used by several shots
def leg_pt(s=AS, x=AX, y=AY): return x + 135 * s, y + 48 * s  # near front leg hip

# ---------------------------------------------------------------- shots
def s1(ctx, t, T, d):
    ctx.save()
    cam_moves(ctx, t, [(0, d, 1.05, 540, 960), (A(14.93) - 0.05, 0.28, 1.9, AX + 230 * 1.2, AY - 40)])
    canal(ctx, T)
    x = lerp(-300, AX, eout(min(1, t / 1.2)))
    axolotl2(ctx, x, AY + 10 * math.sin(T * 2), 1.2, T, swim=1.0 - 0.7 * ap(t, 1.0, 0.5))
    ctx.restore()
    chip2(ctx, t, A(13.79), "#5", y=720, size=100, t1=A(14.93))
    chip2(ctx, t, A(14.93), "AJOLOTE")

def s2(ctx, t, T, d):
    t0 = A(16.17); lose, grow = A(16.75) - t0, A(17.25) - t0
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1050)])
    sunburst(ctx, T)
    k = 1.0 if t < lose else (0.0 if t < grow else eout((t - grow) / 0.9))
    axolotl2(ctx, AX, AY, AS, T, leg_k=(k, 1, 1, 1))
    hx, hy = leg_pt(); poof(ctx, hx + 20, hy + 80, t, lose)
    dashed_ring(ctx, hx + 20, hy + 70, 120, T, a=ap(t, lose + 0.1) * (1 - ap(t, grow + 1.0)))
    ctx.restore()
    chip2(ctx, t, lose, "PIERDE UNA PATA", t1=grow)
    chip2(ctx, t, grow, "¡VUELVE A CRECER!")

def s3(ctx, t, T, d):
    t0 = A(19.19); hx, hy = leg_pt()
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 2.2, hx + 40, hy + 80), (0, d, 2.35, hx + 40, hy + 85)])
    xray_grid(ctx)
    axolotl2(ctx, AX, AY, AS, T, xray=1.0, leg_k=(1, 1, 1, 1))
    # bones / muscles / nerves inside the near front leg
    ctx.save(); ctx.translate(hx, hy); ctx.scale(AS, AS); ctx.translate(-hx, -hy)
    bx, by = hx, hy
    ang = 0.35 + 0.05 * math.sin(T * 4 + 135)
    KX, KY = hx + 95 * 0.55 * math.sin(ang), hy + 95 * 0.55
    FX, FY = hx + 95 * math.sin(ang) + 10, hy + 88
    kb, km, kn = ap(t, 0.0, 0.2), ap(t, A(19.72) - t0, 0.2), ap(t, A(20.4) - t0, 0.2)
    if km > 0:
        ctx.set_source_rgba(0.95, 0.3, 0.35, 0.8 * km)
        for i in range(7): ctx.set_line_width(7); ctx.move_to(bx - 24 + i * 8, by + 10); ctx.curve_to(bx - 20 + i * 8, by + 45, bx - 10 + i * 8, by + 70, bx + i * 6, by + 90); ctx.stroke()
    if kb > 0:
        ctx.set_source_rgba(1, 1, 1, kb); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(bx, by); ctx.line_to(KX, KY); ctx.line_to(FX, FY); ctx.stroke()
        for (px, py) in ((bx, by), (KX, KY), (FX, FY)): ctx.arc(px, py, 10, 0, 6.283); ctx.fill()
    if kn > 0:
        ctx.set_source_rgba(1, 0.9, 0.2, kn); ctx.set_line_width(4)
        for j in range(3): ctx.move_to(bx - 10 + j * 10, by - 10); ctx.curve_to(bx + 30 - j * 10, by + 35, bx - 10 + j * 14, by + 70, bx + 24 + j * 8, by + 100); ctx.stroke()
    ctx.restore(); ctx.restore()
    chip2(ctx, t, 0.0, "HUESOS", t1=A(19.72) - t0)
    chip2(ctx, t, A(19.72) - t0, "MÚSCULOS", t1=A(20.4) - t0)
    chip2(ctx, t, A(20.4) - t0, "NERVIOS")

def s4(ctx, t, T, d):
    t0 = A(21.16); hx, hy = leg_pt()
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 3.2, AX + AS * 185, AY + AS * 135), (0, d, 3.35, AX + AS * 185, AY + AS * 138)])
    paper(ctx, (236, 228, 214))
    axolotl2(ctx, AX, AY, AS, T)
    fxl, fyl = 135 + 95 * math.sin(0.35) + 14, 48 + 95
    for i in range(4):
        aa = -0.9 + i * 0.5; k = ap(t, 0.25 + 0.22 * i, 0.15)
        if k > 0:
            ctx.set_source_rgba(*rgb(LIME, k)); ctx.set_line_width(5)
            px, py = AX + AS * (fxl + 24 * math.cos(aa)), AY + AS * (fyl + 6 + 16 * math.sin(aa) * 0.4)
            ctx.arc(px, py, 13 * pop(t, 0.25 + 0.22 * i), 0, 6.283); ctx.stroke()
    ctx.restore()
    n = sum(1 for i in range(4) if t > 0.25 + 0.22 * i)
    if n: chip2(ctx, t, 0.25, f"{n} DEDOS" if n > 1 else "1 DEDO")

def s5(ctx, t, T, d):
    t0 = A(23.07)
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050), (A(25.39) - t0 - 0.05, 0.28, 1.7, AX + 95 * AS, AY + 30 * AS)])
    dark_room(ctx, (16, 14, 26), spot=(255, 90, 110), sy=AY, a=0.14)
    axolotl2(ctx, AX, AY, AS, T, xray=ap(t, A(24.19) - t0, 0.5), glow_heart=ap(t, A(25.39) - t0, 0.2))
    ctx.restore()
    chip2(ctx, t, A(24.19) - t0, "REGENERA", t1=A(25.39) - t0)
    chip2(ctx, t, A(25.39) - t0, "CORAZÓN")

def s6(ctx, t, T, d):
    t0 = A(26.49)
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.05, 540, 1050), (A(28.47) - t0 - 0.05, 0.28, 2.0, AX + 190 * AS, AY - 50 * AS)])
    xray_grid(ctx)
    axolotl2(ctx, AX, AY, AS, T, xray=1.0, glow_spine=ap(t, 0.0, 0.4) * (0.6 + 0.4 * math.sin(T * 6)), glow_brain=ap(t, A(28.47) - t0, 0.2))
    ctx.restore()
    chip2(ctx, t, 0.1, "MÉDULA ESPINAL", t1=A(28.47) - t0)
    chip2(ctx, t, A(28.47) - t0, "¡CEREBRO!")

def s7(ctx, t, T, d):
    t0 = A(29.68)
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.06, 540, 1150)])
    paper(ctx, (226, 232, 240))
    toy_person(ctx, 220, 1560, 0.62, T, shirt=(250, 250, 250), pants=(60, 70, 100), coat=True, glasses=True, face="o", skin=SKINS[1], hair=(40, 30, 26))
    axolotl2(ctx, 700, 1330, 0.95, T)
    magnifier(ctx, 800, 1330, 120, a=ap(t, 0.3), ang=0.9)
    ctx.restore()
    big_q(ctx, 330, 900, 200 * pop(t, 0.5), T, a=ap(t, 0.5))
    chip2(ctx, t, A(30.26) - t0, "0 CICATRICES")

def s8(ctx, t, T, d):
    t0 = A(32.02)
    dark_room(ctx, (10, 12, 30), spot=(80, 120, 255), sy=960, a=0.15)
    for i in range(60):   # stars
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(T * 2 + i)); ctx.arc((i * 137) % 1080, (i * 263) % 1920, 1.6, 0, 6.283); ctx.fill()
    k = eout(min(1, t / d))
    ctx.save(); cam_moves(ctx, t, [(0, 0.001, 1.0, 540, 1000), (0.3, d - 0.3, 1.85, 540, 1000)])
    globe2(ctx, 540, 1000, 420, T, lon0=lerp(-40, -99.1, k), lat0=lerp(5, 19.3, k), pin=(-99.1, 19.3) if t > A(33.53) - t0 else None, pin_t=A(33.53) - t0)
    ctx.restore()
    chip2(ctx, t, A(33.53) - t0, "XOCHIMILCO", y=650, t1=A(34.14) - t0)
    chip2(ctx, t, A(34.14) - t0, "CIUDAD DE MÉXICO", y=650)
    chip2(ctx, t, A(32.5) - t0, "SOLO AQUÍ")

def s9(ctx, t, T, d):
    ctx.save(); cam_moves(ctx, t, [(0, d, 1.08, 540, 1100)])
    sunburst(ctx, T, c1=(200, 60, 60), c2=(150, 30, 40))
    axolotl2(ctx, 560, 1250, 1.0, T, smile=-0.6)
    ctx.restore()
    big_q(ctx, 540, 880, 300 * pop(t, 0.1), T, a=1.0)

SHOTS = [(0.0, s1), (A(16.17), s2), (A(19.19), s3), (A(21.16), s4), (A(23.07), s5), (A(26.49), s6), (A(29.68), s7), (A(32.02), s8), (A(35.64), s9)]

def frame(ctx, T):
    i = max(k for k, (s, _) in enumerate(SHOTS) if s <= T)
    s0, fn = SHOTS[i]; s1_ = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
    ctx.save(); fn(ctx, T - s0, T, s1_ - s0); ctx.restore()
    caption2(ctx, T, CAPS, dark=fn in (s4, s7))

if __name__ == "__main__":
    out = os.path.join(REPO, "episodes", "_vector_example_out"); os.makedirs(out, exist_ok=True)
    surf = L.cairo.ImageSurface(L.cairo.FORMAT_ARGB32, W, H)
    if sys.argv[1] == "stills":
        for T in map(float, sys.argv[2].split(",")):
            ctx = L.cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, T); surf.write_to_png(f"{out}/s_{T:05.2f}.png")
    else:
        part, nparts = int(sys.argv[2]), int(sys.argv[3])
        n = int(END * 30); lo, hi = part * n // nparts, (part + 1) * n // nparts
        tmp = f"{out}/part{part}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(lo, hi):
            ctx = L.cairo.Context(surf); ctx.set_source_rgb(0, 0, 0); ctx.paint(); frame(ctx, f / 30); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); p.wait(); os.replace(tmp, f"{out}/part{part}.mp4")
