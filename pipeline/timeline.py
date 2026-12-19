"""Align captions to the narration.
  python3 pipeline/timeline.py EPISODE_DIR NARRATION_AUDIO
Reads EPISODE_DIR/script.json, finds the pauses between sentences in the audio, and writes
EPISODE_DIR/timeline.json and EPISODE_DIR/voice.wav (narration padded to the video length).

script.json = {"scenes": [{"name": "hook", "sentences": [[["El animal más !rápido", "El animal más rápido"], ...chunks], ...]}, ...]}
Each chunk = [caption text, the words actually spoken]. Caption markup: *word bold, !word bold + gold box.
Write numbers as words in the spoken text ("ochenta y ocho") and as digits in the caption ("*88").
Print `python3 pipeline/timeline.py EPISODE_DIR --tts-text` to get the text to send to the voice."""
import sys, os, json, subprocess
import numpy as np, soundfile as sf

ep = sys.argv[1]
S = json.load(open(os.path.join(ep, "script.json")))
if sys.argv[2] == "--tts-text":
    print("\n\n".join(" ".join(" ".join(sp for _, sp in sent) for sent in sc["sentences"]) for sc in S["scenes"])); sys.exit()

OFF, TAIL, SR = 0.3, 0.7, 24000
wav = os.path.join(ep, "_narr.wav")
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[2], "-ac", "1", "-ar", str(SR), wav])
x, _ = sf.read(wav); os.remove(wav)
hop = SR // 100
e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
sp = e > e.max() * 0.03
segs, inside = [], False
for i, v in enumerate(sp):
    if v and not inside: s0, inside = i, True
    if not v and inside: segs.append((s0, i)); inside = False
if inside: segs.append((s0, len(sp)))
segs = [(a / 100, b / 100) for a, b in segs]
start, end = segs[0][0], segs[-1][1]

sents = [(si, sent) for si, sc in enumerate(S["scenes"]) for sent in sc["sentences"]]
n = len(sents)
gaps = sorted(((segs[k + 1][0] - segs[k][1], segs[k][1], segs[k + 1][0]) for k in range(len(segs) - 1)), reverse=True)
cuts = sorted((g[1], g[2]) for g in gaps[:n - 1] if g[0] >= 0.12)
if len(cuts) == n - 1:
    spans = [(start if i == 0 else cuts[i - 1][1], end if i == n - 1 else cuts[i][0]) for i in range(n)]
    method = "pauses"
else:  # fallback: split by character count
    lens = [sum(len(s) for _, s in sent) for _, sent in sents]; tot = sum(lens); acc = 0; spans = []
    for l in lens: spans.append((start + (end - start) * acc / tot, start + (end - start) * (acc + l) / tot)); acc += l
    method = "proportional (pauses did not line up; check the stills)"

caps, per_sent = [], []
for (si, sent), (a, b) in zip(sents, spans):
    L = sum(len(s) for _, s in sent); acc = 0
    for disp, spk in sent:
        cs = a + (b - a) * acc / L; acc += len(spk); ce = a + (b - a) * acc / L
        caps.append([cs + OFF, ce + OFF, disp, si])
for i in range(len(caps) - 1):
    caps[i][1] = min(caps[i + 1][0] - 0.02, caps[i][1] + 0.6)
caps[-1][1] += 0.6
total = end + OFF + TAIL

first_span = {}; last_span = {}
for (si, _), sp_ in zip(sents, spans):
    first_span.setdefault(si, sp_); last_span[si] = sp_
bounds = [0.0] + [(last_span[i][1] + first_span[i + 1][0]) / 2 + OFF for i in range(len(S["scenes"]) - 1)] + [total]
scenes = []
for i, sc in enumerate(S["scenes"]):
    scenes.append(dict(name=sc["name"], start=bounds[i], dur=bounds[i + 1] - bounds[i],
                       chunks=[c[0] - bounds[i] for c in caps if c[3] == i]))
json.dump(dict(total=total, scenes=scenes, caps=[c[:3] for c in caps], align=method), open(os.path.join(ep, "timeline.json"), "w"), indent=1, ensure_ascii=False)
v = np.concatenate([np.zeros(int(OFF * SR)), x]); v = np.pad(v, (0, max(0, int(total * SR) - len(v))))[:int(total * SR)]
sf.write(os.path.join(ep, "voice.wav"), v / np.max(np.abs(v)) * 0.95, SR)
print(f"aligned by {method}; {total:.1f}s")
for s in scenes: print(f"  {s['name']:<12} start {s['start']:5.2f}  dur {s['dur']:5.2f}  chunks {[round(c, 2) for c in s['chunks']]}")
