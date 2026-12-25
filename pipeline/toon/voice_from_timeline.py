"""Writes the kit's voice file from our timeline: one line per script scene, word times split from the caption chunks.
  python3 pipeline/toon/voice_from_timeline.py episodes/epNN KIT_DIR
-> KIT_DIR/voice/ep.json + ep.wav (a copy of episodes/epNN/voice.wav). In scene.js: line(2) = start of the 2nd script
scene, word('corazones') = when that word is said (accents are dropped when matching, so word('corazón') works too)."""
import sys, os, json, re, shutil, wave
import numpy as np
ep, kit = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(ep, "timeline.json")))
sc = TL["scenes"]
starts = [s["start"] for s in sc] + [1e9]
lines = [{"who": None, "text": "", "words": []} for _ in sc]
for a, b, text in TL["caps"]:
    ws = [re.sub(r"[*!]", "", w) for w in text.split()]
    n = [max(2, len(w)) for w in ws]; tot = sum(n); t = a
    i = max(k for k in range(len(sc)) if starts[k] <= a + 1e-6)
    for w, k in zip(ws, n):
        d = (b - a) * k / tot
        lines[i]["words"].append([w, round(t, 3), round(t + d * 0.92, 3)]); t += d
for l in lines:
    l["text"] = " ".join(w[0] for w in l["words"])
    l["start"], l["end"] = (l["words"][0][1], l["words"][-1][2]) if l["words"] else (0, 0)
lines = [l for l in lines if l["words"]]
src = os.path.join(ep, "voice.wav"); os.makedirs(os.path.join(kit, "voice"), exist_ok=True)
shutil.copy(src, os.path.join(kit, "voice", "ep.wav"))
with wave.open(src) as w:
    rate, x = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
h = rate / 30; e = [float(np.sqrt(np.mean(x[int(i * h):int((i + 1) * h)] ** 2))) for i in range(int(len(x) / h))]
top = sorted(v for v in e if v > 0.005); ref = top[int(len(top) * 0.92)] if top else 1
json.dump({"audio": "ep.wav", "duration": round(len(x) / rate, 3), "fps": 30, "loud": [round(min(1.3, v / ref), 2) for v in e], "lines": lines},
          open(os.path.join(kit, "voice", "ep.json"), "w"), ensure_ascii=False)
print(f"voice/ep.json: {len(lines)} lines, {sum(len(l['words']) for l in lines)} words, {len(x) / rate:.1f} s")
