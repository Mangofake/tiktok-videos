"""Cartoon-episode voice prep: align the known script to the narration (pipeline/timeline.py pause aligner, one chunk
per word), insert PAUSE s of silence before every "Dato" that starts a fact, add a 1 s tail, and write
  <ep>/voice.wav (48 kHz mono) and <ep>/words.json {duration, words: [[w, start, end], ...]}.
  python3 pipeline/cartoon/tools/voice_prep.py episodes/epNN/voice.mp3 episodes/epNN/voice_text.txt episodes/epNN
voice_text.txt: the narration exactly as sent to ElevenLabs, one sentence group per paragraph (blank line between)."""
import sys, os, json, re, subprocess, tempfile, shutil
import numpy as np

audio, script, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
PAUSE, TAIL, SR = 1.2, 1.0, 48000
HERE = os.path.dirname(os.path.abspath(__file__))
TIMELINE = os.path.join(HERE, "..", "..", "timeline.py")

lines = [" ".join(b.split()) for b in open(script, encoding="utf-8").read().split("\n\n") if b.strip()]
tmp = tempfile.mkdtemp()
scenes = [{"name": f"l{i}", "sentences": [[[w, w] for w in ln.split()]]} for i, ln in enumerate(lines)]
json.dump({"style": "neon", "scenes": scenes}, open(os.path.join(tmp, "script.json"), "w"), ensure_ascii=False)
subprocess.run(["python3", TIMELINE, tmp, os.path.abspath(audio)], check=True, stdout=subprocess.DEVNULL)
TL = json.load(open(os.path.join(tmp, "timeline.json")))
OFF = 0.3  # timeline.py pads the voice by 0.3 s
caps = iter(TL["caps"])
words = []
for ln in lines:
    for w in ln.split():
        a, b, _ = next(caps)
        words.append([w, max(0.0, a - OFF), max(a - OFF + 0.08, b - OFF)])
shutil.rmtree(tmp)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768

# a fact starts at "Dato <número>:" (also "el dato cinco"), not at "el dato que nadie..." / "siguiente dato"
NUM = {"uno", "dos", "tres", "cuatro", "cinco", "seis", "siete"}
clean = lambda s: re.sub(r"[^a-záéíóúñ]", "", s.lower())
cuts = []
for i, w in enumerate(words[:-1]):
    if clean(w[0]) == "dato" and clean(words[i + 1][0]) in NUM:
        j = i - 2 if i >= 2 and clean(words[i - 1][0]) == "el" and clean(words[i - 2][0]) == "y" else i
        cuts.append(max(0.0, words[j][1] - 0.04))
segs, shift, last, new = [], 0.0, 0, []
cut_iter = sorted(cuts)
for c in cut_iter:
    k = int(c * SR)
    segs += [x[last:k], np.zeros(int(PAUSE * SR), np.float32)]
    last = k
segs += [x[last:], np.zeros(int(TAIL * SR), np.float32)]
y = np.concatenate(segs)
for w in words:
    d = sum(PAUSE for c in cut_iter if c <= w[1])
    new.append([w[0], round(w[1] + d, 3), round(w[2] + d, 3)])
dur = round(len(y) / SR, 3)
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(out_dir, "voice.wav")],
               input=pcm, check=True)
json.dump({"duration": dur, "words": new}, open(os.path.join(out_dir, "words.json"), "w"), ensure_ascii=False)
print(f"{len(new)} words, {len(cuts)} pauses, {dur:.2f} s ({round(dur * 30)} frames)")
