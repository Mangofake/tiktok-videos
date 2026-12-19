"""Soundtrack: ambient pad + soft beat + whooshes/dings on scene changes, ducked under the narration.
  python3 pipeline/audio.py EPISODE_DIR   (run.py calls this) -> EPISODE_DIR/_mix.wav"""
import sys, os, json
import numpy as np, soundfile as sf
from scipy.signal import lfilter, resample_poly

ep = sys.argv[1]
TL = json.load(open(os.path.join(ep, "timeline.json")))
SC = TL["scenes"]; SR = 44100; D = TL["total"]; N = int(SR * D); t = np.arange(N) / SR
rng = np.random.default_rng(1)
lp = lambda x, a: lfilter([a], [1, a - 1], x)
out = np.zeros(N)
CH = [[110, 130.81, 164.81, 220], [87.31, 130.81, 174.61, 220], [98, 146.83, 196, 246.94], [110, 130.81, 164.81, 261.63]]
pad = np.zeros(N)
for i, s in enumerate(SC):
    a, b = s["start"], s["start"] + s["dur"]
    env = np.clip((t - a) / 0.4, 0, 1) * np.clip((b + 0.4 - t) / 0.4, 0, 1)
    for f in CH[i % len(CH)]:
        for det in (-0.6, 0.6):
            ph = 2 * np.pi * (f + det) * t; pad += env * (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph))
pad = lp(pad, 0.08) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * t)); out += pad / np.max(np.abs(pad)) * 0.22

def put(at, y):
    i = int(at * SR); e = min(N, i + len(y))
    if 0 <= i < N: out[i:e] += y[:e - i]
def kick(at, g):
    tt = np.arange(int(0.35 * SR)) / SR; put(at, np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * g)
def whoosh(at, dur, g, up=True):
    L = int(dur * SR); n = rng.standard_normal(L); a = np.linspace(0.02, 0.35, L)[:: 1 if up else -1]
    y = np.zeros(L); s = 0
    for j in range(L): s += a[j] * (n[j] - s); y[j] = s
    put(at, y * np.sin(np.pi * np.linspace(0, 1, L)) ** 2 * g)
def ding(at, f, g):
    tt = np.arange(int(1.2 * SR)) / SR; put(at, (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5) * g)
def boom(at, g):
    tt = np.arange(int(1.6 * SR)) / SR
    put(at, (np.sin(2 * np.pi * (38 + 60 * np.exp(-tt * 6)) * tt) + lp(rng.standard_normal(len(tt)), 0.05) * 0.8) * np.exp(-tt * 2.5) * g)

beat = 0.6; x = SC[1]["start"] if len(SC) > 2 else 0
while x < SC[-1]["start"]: kick(x, 0.35); x += beat
for i, s in enumerate(SC[1:], 1):
    whoosh(s["start"] - 0.25, 0.5, 0.9)
    if i < len(SC) - 1: ding(s["start"] + 0.05, [659.25, 739.99, 880, 987.77][(i - 1) % 4], 0.12)
    if len(s["chunks"]) > 1: whoosh(s["start"] + s["chunks"][1], 0.35, 0.5, up=False)
if len(SC) > 2:  # build-up into the last content scene
    climax = SC[-2]["start"]; whoosh(climax - 2.0, 2.1, 1.1); boom(climax, 0.7)
out = out / np.max(np.abs(out)) * 0.32 * np.clip((D - t) / 1.2, 0, 1) * np.clip(t / 0.15, 0, 1)
v, vsr = sf.read(os.path.join(ep, "voice.wav"))
v = resample_poly(v, SR, vsr) if vsr != SR else v
v = np.pad(v, (0, max(0, N - len(v))))[:N]
env = np.convolve(np.abs(v), np.ones(4410) / 4410, "same")
mix = out * (1 - 0.45 * np.clip(env / 0.05, 0, 1)) + v * 0.92
mix = mix / np.max(np.abs(mix)) * 0.95
sf.write(os.path.join(ep, "_mix.wav"), np.stack([mix, mix], 1), SR)
