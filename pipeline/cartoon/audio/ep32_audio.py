# Animalario ep32 (la nutria marina): original score + synthesized SFX timed to words.json and the shot list, mixed under
# voice.wav with the skill's standard (music +3 dB = bed ~-10 LU under the voice, SFX -6 dB, voice unchanged).
# Usage: python3 pipeline/cartoon/audio/<ep>_audio.py episodes/<ep>   (reads voice.wav + words.json, writes mix.wav)
# Copy this file per episode and edit the cue section (W() words, B shot bounds, PL places, SEC music sections).
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage
from dsp import (SR, ns, rng, dbg, lp, hp, bp, pan, st, place, fades, widen, make_ir, convolve_st, read_wav, write_wav,
                 integrated, momentary_max, true_peak, colored, smooth_noise)
import instruments as I
import sfx_gen as G

HERE = os.path.dirname(os.path.abspath(__file__))
EP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "episodes", "capibara")
D = json.load(open(os.path.join(EP, "words.json")))
DUR = D["duration"]
N = ns(DUR)
WORDS = D["words"]


def norm(w):
    return w.lower().strip(".,:;…¿?¡!").replace("í", "i").replace("á", "a").replace("é", "e").replace("ó", "o").replace("ú", "u")


def W(word, nth=0):
    k = 0
    for w in WORDS:
        if norm(w[0]) == word:
            if k == nth:
                return w[1]
            k += 1
    raise KeyError(word)


FPS = 30
B = [0, 103, 181, 262, 345, 487, 615, 718, 870, 1000, 1097, 1215, 1335, 1422, 1561, 1620, 1692, 1826, 1905, 2069, 2182, 2326, 2441,
     2598, 2737, 2830, 2959, 3082, 3204, 3331, 3411, 3526, 3627, 3777, 3872, 4058, 4144, 4270, 4420, round(DUR * FPS)]
PL = ["river"] * 39
DATOS = [W("dato", k) for k in (0, 1, 3, 5)] + [W("dato", 6) - 0.15]   # Dato uno..cuatro, "Y el dato cinco"
FLASH = 181 / FPS

# ======================================================================== music
BPM = 100
Q = 60 / BPM
BAR = 4 * Q
m2f = I.m2f


class Band:
    def __init__(s):
        s.tr, s.send = {}, {}

    def add(s, name, x, t, p=0.0, g=1.0, send=0.18):
        if name not in s.tr:
            s.tr[name] = np.zeros((2, N)); s.send[name] = send
        if 0 <= t < DUR:
            place(s.tr[name], pan(x, p) if np.ndim(x) == 1 else x, t, g)


R = rng(2026)
rr = lambda: rng(int(R.integers(1 << 30)))

# sections: (name, start, end, key root midi, mode, feel)
SEC = [("hook", 0.0, FLASH, 60, "maj", "hook"), ("intro", FLASH, DATOS[0], 60, "maj", "light"),
       ("d1", DATOS[0], DATOS[1], 60, "maj", "bouncy"), ("d2", DATOS[1], DATOS[2], 62, "dor", "water"),
       ("d3", DATOS[2], DATOS[3], 65, "maj", "comic"), ("d4", DATOS[3], DATOS[4], 67, "pent", "japan"),
       ("d5", DATOS[4], W("cual"), 62, "maj", "latin"), ("outro", W("cual"), DUR, 60, "maj", "outro")]
PROG = {"maj": [(0, [0, 4, 7]), (9, [0, 3, 7]), (5, [0, 4, 7]), (7, [0, 4, 7])],
        "dor": [(0, [0, 3, 7]), (5, [0, 4, 7]), (0, [0, 3, 7]), (10, [0, 4, 7])],
        "pent": [(0, [0, 4, 7]), (5, [0, 4, 7, 11]), (9, [0, 3, 7]), (7, [0, 4, 7])]}
MEL = {  # one-bar melodic cells (beat, length, scale-degree semitone) per feel, chosen per bar
    "bouncy": [[(0, .5, 7), (.5, .5, 9), (1, 1, 12), (2.5, .5, 9), (3, 1, 7)], [(0, 1, 4), (1, .5, 7), (1.5, .5, 4), (2, 2, 2)]],
    "water": [[(0, 1.5, 14), (1.5, .5, 12), (2, 2, 10)], [(0, 1, 7), (1, 1, 10), (2, 2, 9)]],
    "comic": [[(0, .5, 0), (.75, .25, 0), (1, .5, 4), (2, .5, 7), (3, .5, 5)], [(0, 1, 9), (1.5, .5, 7), (2, 1, 4), (3, .5, 2)]],
    "japan": [[(0, 1, 12), (1, 1, 9), (2, 1, 7), (3, 1, 4)], [(0, 2, 7), (2, 1, 9), (3, 1, 12)]],
    "latin": [[(0, .5, 7), (.75, .5, 9), (1.5, .5, 11), (2, 1, 12), (3, .5, 9)], [(0, 1, 4), (1, .5, 7), (1.5, 1, 9), (3, 1, 7)]],
    "light": [[(0, 1, 7), (1, 1, 4), (2, 2, 9)]], "outro": [[(0, 1, 12), (1, 1, 7), (2, 2, 4)]],
}


def build():
    b = Band()
    for name, a, e, root, mode, feel in SEC:
        prog = PROG.get(mode, PROG["maj"])
        if feel == "hook":
            # a curious pizzicato question figure + glock answer, stopping dead at the flash
            for k, (bt, mi) in enumerate([(0, 67), (.5, 71), (1, 74), (2, 72), (2.5, 69), (3, 67), (4, 74), (4.5, 76), (5, 79)]):
                b.add("pluck", I.pluck(m2f(mi - 12), 0.7, rr(), 0.6), 0.2 + bt * Q, p=-0.2)
                if k in (2, 5, 8):
                    b.add("glock", I.glock(m2f(mi + 12), 0.5, rr(), 1.2), 0.2 + bt * Q, p=0.3)
            b.add("tuba", I.brass(m2f(43), 1.2 * Q, 0.6, rr(), "tuba"), 0.2 + 4 * Q)
            continue
        t0 = a + (1.2 if name.startswith("d") else 0.0)   # music re-enters after the "Dato" stinger pause
        nb = int(np.ceil((e - t0) / BAR))
        for k in range(nb):
            tb = t0 + k * BAR
            deg, ch = prog[k % len(prog)]
            r0 = root + deg
            # bass
            if feel in ("bouncy", "comic", "latin", "light"):
                for bt, iv in ([(0, 0), (2, 7)] if feel != "latin" else [(0, 0), (1.5, 7), (2, 7), (3.5, 0)]):
                    b.add("tuba", I.brass(m2f(r0 - 24 + iv), 0.8 * Q, 0.55, rr(), "tuba", rel=0.05), tb + bt * Q)
            else:
                b.add("pad", I.pad([m2f(r0 - 12 + c) for c in ch], BAR * 1.02, 0.45, rr(), att=0.5, rel=0.8), tb)
                b.add("tuba", I.brass(m2f(r0 - 24), 1.8 * Q, 0.4, rr(), "tuba"), tb)
            # chords / comping
            if feel in ("bouncy", "light", "outro"):
                for bt in (1, 3):
                    for c in ch:
                        b.add("pluck", I.pluck(m2f(r0 + c), 0.45, rr(), 0.5, 0.4), tb + bt * Q, p=-0.25)
            elif feel == "comic":
                for bt in (1, 3):
                    for c in ch:
                        b.add("pah", I.brass(m2f(r0 + c - 12), 0.35 * Q, 0.4, rr(), "horn" if False else "tuba", rel=0.04), tb + bt * Q, p=0.2)
            elif feel == "latin":
                for bt in (0, .75, 1.5, 2, 2.75, 3.5):
                    for j, c in enumerate(ch):
                        b.add("pluck", I.pluck(m2f(r0 + c), 0.4, rr(), 0.45, 0.6), tb + bt * Q + j * 0.012, p=-0.3)
            elif feel in ("water", "japan"):
                arp = [ch[0], ch[1], ch[2], 12 + ch[0], ch[2], ch[1]] * 2
                for j, c in enumerate(arp[:8]):
                    fn = I.vibes if feel == "water" else I.musicbox
                    b.add("vibes" if feel == "water" else "musicbox", fn(m2f(r0 + c + 12), 0.4, rr(), 1.2), tb + j * 0.5 * Q, p=0.3 * np.sin(j))
            # percussion
            if feel in ("bouncy", "comic", "latin"):
                for bt in np.arange(0, 4, 0.5):
                    b.add("brush", I.brush(0.35 + 0.2 * (bt % 1 == 0), rr()), tb + bt * Q, p=0.15)
            if feel == "latin" and k % 2 == 1:
                b.add("triangle", I.triangle(0.4, rr()), tb + 3.5 * Q, p=0.4)
            # melody: every other bar, leaving room in the speech
            cells = MEL.get(feel, MEL["light"])
            if k % 2 == 0 or feel in ("japan", "water"):
                for bt, ln, iv in cells[(k // 2) % len(cells)]:
                    f = m2f(root + 12 + iv)
                    inst = {"bouncy": "glock", "comic": "pluck", "latin": "glock", "water": "vibes", "japan": "musicbox"}.get(feel, "glock")
                    x = {"glock": lambda: I.glock(f, 0.5, rr(), 1.0), "pluck": lambda: I.pluck(f, 0.6, rr(), 0.6, 0.6),
                         "vibes": lambda: I.vibes(f, 0.45, rr(), 1.4), "musicbox": lambda: I.musicbox(f, 0.5, rr(), 1.3)}[inst]()
                    b.add("mel_" + inst, x, tb + bt * Q, p=0.25)
        # stinger at every "Dato": timpani + rising glock arpeggio in the pause
        if name.startswith("d"):
            b.add("timpani", I.timpani(m2f(root - 24), 0.7, rr()), a - 0.05)
            for j, iv in enumerate([0, 4, 7, 12]):
                b.add("stab", I.glock(m2f(root + 12 + iv), 0.6, rr(), 1.0), a + 0.08 + j * 0.11, p=-0.3 + 0.2 * j)
    # outro button
    tE = W("animal", 1) + 0.55
    for c in (0, 4, 7, 12):
        b.add("stab", I.pluck(m2f(60 + c), 0.7, rr(), 0.9), tE)
    b.add("timpani", I.timpani(m2f(36), 0.8, rr()), tE)
    b.add("cymbal", I.cymbal(0.4, rr(), 2.0), tE)
    # "romperlas" (dato 5): a hit + cymbal swell
    ts = W("romperlas")
    b.add("cymbal", I.cymbal(0.6, rr(), 2.4), ts)
    b.add("timpani", I.timpani(m2f(43), 0.9, rr()), ts)
    return b


TARGET = {"pluck": -3.0, "tuba": -3.0, "pah": -7.0, "pad": -5.0, "vibes": -3.0, "musicbox": -2.5, "brush": -13.0,
          "triangle": -15.0, "glock": -6.0, "mel_glock": -4.0, "mel_pluck": -3.0, "mel_vibes": -3.0, "mel_musicbox": -2.5,
          "timpani": -5.0, "stab": -3.0, "cymbal": -11.0}


def render_music(b, ref=-20.0):
    hall = make_ir(1.3, 7, pre=0.016, hf=1.4)
    dry, wet = np.zeros((2, N)), np.zeros((2, N))
    for k, x in b.tr.items():
        L = integrated(x)
        if not np.isfinite(L):
            continue
        x = x * dbg(ref + TARGET.get(k, -6) - L)
        dry += x; wet += b.send[k] * x
    return hp(dry + 0.6 * convolve_st(wet.mean(0), hall), 30, 2)


# ======================================================================== sfx
def quack(r):
    n = ns(0.22); t = np.arange(n) / SR
    f = 520 * (1 - 0.25 * t / 0.22)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = bp(saw, 700, 2600, 2) * np.minimum(1, t / 0.01) * np.exp(-t / 0.09)
    return fades(y, 0.002, 0.03)


def growl(r, dur=1.3):
    n = ns(dur); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t + 3 * smooth_noise(n, r, 4)))
    y = lp(colored(n, r, -1.0), 420, 2) * am * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.7
    return fades(y, 0.05, 0.2)


def squish(r):
    n = ns(0.35); t = np.arange(n) / SR
    f = 260 * np.exp(-t / 0.12) + 70
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09) + 0.4 * lp(r.standard_normal(n), 900) * np.exp(-t / 0.05)
    return fades(y, 0.002, 0.05)


def plop(r, f0=None):
    n = ns(0.18); t = np.arange(n) / SR
    f0 = f0 or r.uniform(500, 800)
    f = f0 * (1 + 1.5 * (t / 0.18))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035) + 0.3 * hp(r.standard_normal(n), 2000) * np.exp(-t / 0.01)
    return fades(y, 0.001, 0.03)


def crunch(dur, r, rate=5.0):
    y = np.zeros(ns(dur)); tm = 0.0
    while tm < dur - 0.1:
        k = ns(tm); m = ns(0.07)
        seg = bp(r.standard_normal(m), 1200, 5000, 2) * np.exp(-np.arange(m) / SR / 0.018)
        y[k:k + m] += seg[: len(y) - k]
        tm += 1 / rate * r.uniform(0.8, 1.2)
    return y


def hiss(dur, r, lo=2500, hi=9000):
    n = ns(dur)
    return fades(bp(r.standard_normal(n), lo, hi, 2) * (0.6 + 0.4 * smooth_noise(n, r, 3)), 0.15, 0.3)


def peck(r):
    m = ns(0.03)
    return bp(r.standard_normal(m), 2500, 7000, 2) * np.exp(-np.arange(m) / SR / 0.006)


def rustle(r, dur=0.7):
    n = ns(dur)
    return fades(bp(r.standard_normal(n), 1500, 7000, 2) * np.abs(smooth_noise(n, r, 14)) ** 2, 0.02, 0.1)


def thump(r):
    n = ns(0.2); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.05) + 0.3 * lp(r.standard_normal(n), 600) * np.exp(-t / 0.02)


def sfx():
    out = np.zeros((2, N))
    R2 = rng(77)
    r = lambda: rng(int(R2.integers(1 << 30)))
    ev = []          # (t, x, naive LU rel voice, pan)
    beds = []        # (t0, t1, x, LU rel voice)
    # ambience per place, crossfaded at the shot cuts
    runs = []
    for i, p in enumerate(PL):
        a, e = B[i] / FPS, B[i + 1] / FPS
        if runs and runs[-1][0] == p:
            runs[-1][2] = e
        else:
            runs.append([p, a, e])
    for p, a, e in runs:
        d = e - a + 0.6
        if p == "river":
            x = 0.6 * G.water_bed(d, r(), 0.5, 0.5) + st(G.breeze(d, r(), 0.6) * 0.5)
            x += pan(G.bird_chirps(d, r(), 0.35, "sparrow") * 0.06, 0.5) + pan(G.bird_chirps(d, r(), 0.2, "blackbird") * 0.05, -0.5)
            beds.append((a, x, -21))
        elif p == "japan":
            x = 0.7 * G.water_bed(d, r(), 0.8, 0.4) + st(hiss(d, r(), 1500, 6000) * 0.25)
            beds.append((a, x, -22))
        elif p == "town":
            x = st(G.breeze(d, r(), 0.5)) + pan(G.babble(d, r(), 150, 1.0, 4.2, 0.6, fmax=3200) * 0.25, -0.3)
            x += pan(G.babble(d, r(), 210, 1.1, 4.5, 0.5, fmax=3200) * 0.2, 0.4)
            beds.append((a, x, -24))
        else:
            x = st(G.breeze(d, r(), 0.7, 0.25, 700)) + pan(G.bird_chirps(d, r(), 0.15, "sparrow") * 0.04, 0.3)
            beds.append((a, x, -24))
    # transitions
    ev.append((FLASH - 0.35, G.whoosh(0.6, r(), 0.4), -9, 0.0))
    for k, sid in enumerate(()):
        ev.append((B[sid - 1] / FPS - 0.3, G.whoosh(0.55, r(), 0.35, 300, 1800), -14, 0.3 * (-1) ** k))
    # hook
    ev.append((W("bolsillo") - 0.05, rustle(r(), 0.5), -14, 0.2))
    ev.append((W("piedra") - 0.05, thump(r()), -11, 0.0))
    ev.append((W("favorita") - 0.05, I.glock(m2f(88), 0.6, r(), 1.0), -13, 0.0))
    # dato 1: fur
    ev.append((W("denso") - 0.05, I.glock(m2f(84), 0.6, r(), 1.0), -12, 0.0))
    for k in range(5): ev.append((W("cincuenta") + k * 0.12, I.pluck(m2f(72 + 2 * k), 0.4, r(), 0.5, 0.8), -15, -0.3 + 0.15 * k))
    ev.append((W("focas") - 0.05, G.whoosh(0.4, r(), 0.3, 400, 1600), -16, -0.3))
    ev.append((W("ballenas") - 0.05, G.whoosh(0.4, r(), 0.3, 300, 1200), -16, 0.3))
    for k in range(5): ev.append((W("aire") + k * 0.15, plop(r(), 1000 + 150 * k), -19, 0.2 * (k % 2)))
    ev.append((W("peinandose") - 0.05, rustle(r(), 1.2), -14, 0.0))
    ev.append((W("sigueme", 0) - 0.3, G.whoosh(0.6, r(), 0.4), -16, 0.0))
    # dato 2: eating
    for k in range(8): ev.append((W("muchisimo") + 0.2 + k * 0.22, crunch(0.18, r(), 11), -16, 0.0))
    ev.append((W("quince") - 0.05, thump(r()), -10, 0.0))
    for k, w in enumerate(["cangrejos", "almejas", "erizos"]): ev.append((W(w) - 0.05, I.pluck(m2f(76 + 3 * k), 0.5, r(), 0.5, 0.8), -13, -0.4 + 0.4 * k))
    ev.append((B[14] / FPS + 0.1, plop(r(), 420), -9, 0.0))
    for k in range(6): ev.append((B[14] / FPS + 0.5 + k * 0.25, plop(r(), 800 + 120 * k), -19, 0.2))
    ev.append((B[15] / FPS + 0.05, G.whoosh(0.4, r(), 0.3, 500, 2500), -14, 0.0))
    for k in range(10): ev.append((W("quema") + k * 0.2, crunch(0.15, r(), 10), -17, 0.0))
    # dato 3: kelp + urchins
    for k in range(10): ev.append((W("comen") + k * 0.17, crunch(0.12, r(), 13), -17, 0.3))
    ev.append((W("multiplican") - 0.05, G.whoosh(0.5, r(), 0.3, 300, 1500), -14, 0.0))
    ev.append((W("desierto") - 0.05, thump(r()), -11, 0.0))
    for k in range(8): ev.append((W("come", 2) + k * 0.2, crunch(0.15, r(), 9), -15, 0.0))
    ev.append((W("crecer") - 0.05, I.glock(m2f(91), 0.6, r(), 1.0), -13, 0.0))
    ev.append((W("mil", 1) - 0.05, thump(r()), -12, 0.0))
    ev.append((W("protegieron") - 0.05, I.glock(m2f(84), 0.6, r(), 1.0), -12, 0.0))
    # dato 4: sleep
    ev.append((W("enrolla") - 0.1, rustle(r(), 0.9), -14, 0.0))
    for k in range(6): ev.append((W("balsas") + k * 0.1, plop(r(), 600 + 90 * k), -17, -0.5 + 0.2 * k))
    ev.append((W("patas", 1) - 0.05, I.glock(m2f(88), 0.6, r(), 1.0), -13, 0.0))
    ev.append((W("corcho") - 0.05, plop(r(), 700), -11, 0.0))
    ev.append((W("esponjoso") - 0.05, squish(r()), -13, 0.0))
    # dato 5: the rock tool
    ev.append((W("bolsillo", 1) - 0.05, rustle(r(), 0.6), -14, 0.0))
    ev.append((W("piedra", 1) - 0.05, thump(r()), -12, 0.0))
    for k in range(4): ev.append((W("golpea") + k * 0.3, thump(r()), -9, 0.0)); 
    for k in range(4): ev.append((W("golpea") + 0.02 + k * 0.3, peck(r()), -12, 0.0))
    ev.append((W("romperlas") + 0.05, crunch(0.35, r(), 14), -10, 0.0))
    ev.append((W("guarda", 2) - 0.05, rustle(r(), 0.5), -14, 0.0))
    # render: events -6 dB under their naive level (momentary max); beds at their integrated level
    v_ref = VREF
    for t0, x, lu in beds:
        x = np.asarray(x); x = st(x) if x.ndim == 1 else x
        x = fades(x, 0.3, 0.3) * dbg(v_ref + lu - integrated(x))
        place(out, x, max(0, t0 - 0.3))
    send = np.zeros(N)
    for t0, x, lu, p in ev:
        x = np.asarray(x, float); x = pan(x, p) if x.ndim == 1 else x
        m = momentary_max(x)
        if np.isfinite(m):
            x = x * dbg(v_ref + lu - 6.0 - m)
        place(out, x, t0)
        G._place_mono(send, 0.12 * x.mean(0), t0)
    out += 0.5 * convolve_st(send, make_ir(0.9, 9, pre=0.01, hf=1.6))
    return hp(out, 25, 2)


# ======================================================================== mix
def duck_curve(depth=-3.0):
    spans = []
    for w in WORDS:
        if spans and w[1] - spans[-1][1] < 0.3:
            spans[-1][1] = w[2]
        else:
            spans.append([w[1], w[2]])
    ctrl = 1000; nc = int(DUR * ctrl) + 2
    va = np.zeros(nc)
    for s, e in spans:
        va[max(0, int((s - 0.08) * ctrl)): int((e + 0.12) * ctrl)] = 1
    env = ndimage.uniform_filter1d(va, 120)
    return np.interp(np.arange(N) / SR, np.arange(nc) / ctrl, depth * env)


x, sr = read_wav(os.path.join(EP, "voice.wav"))
assert sr == SR
v = np.zeros(N); vv = x.mean(0); v[: min(N, len(vv))] = vv[:N]
v = st(v)
VREF = integrated(v)
print("voice", round(VREF, 2), "LUFS")

b = build()
m = render_music(b)
m = m * dbg(duck_curve())[None, :]
# music bed per section: -10 LU under the voice (user standard: music +3 dB vs the old -13)
curve = np.zeros(N)
for name, a, e, *_ in SEC:
    seg = slice(ns(a), ns(e))
    Lm, Lv = integrated(m[:, seg]), integrated(v[:, seg])
    tgt = -10.0 if name not in ("hook", "outro") else -9.0
    curve[seg] = (Lv + tgt - Lm) if np.isfinite(Lm) and np.isfinite(Lv) else 0.0
curve = ndimage.uniform_filter1d(curve, ns(0.3), mode="nearest")
m = m * dbg(curve)[None, :]
s = sfx()
mix = v + m + s
TARGET_LUFS = -14.0
G0 = TARGET_LUFS - integrated(mix)
y = mix * dbg(G0)
pk = np.abs(y).max()
if pk > dbg(-1.2):
    # simple soft limiter
    c = dbg(-1.2)
    y = np.where(np.abs(y) > c * 0.8, np.sign(y) * (c * 0.8 + (c * 0.2) * np.tanh((np.abs(y) - c * 0.8) / (c * 0.2))), y)
y = fades(y, 0.0, 0.05)
write_wav(os.path.join(EP, "mix.wav"), y)
write_wav(os.path.join(EP, "stem_music.wav"), m * dbg(G0))
write_wav(os.path.join(EP, "stem_sfx.wav"), s * dbg(G0))
print("mix", round(integrated(y), 2), "LUFS  TP", round(true_peak(y), 2), "len", y.shape[1] / SR,
      "music rel voice", round(integrated(m) - VREF, 1), "sfx rel voice", round(integrated(s) - VREF, 1))
