"""Free fallback narration (only when ElevenLabs is out of credits or fails): Kokoro "em_alex", Latin American Spanish.
  python3 pipeline/fallback_voice.py EPISODE_DIR   -> EPISODE_DIR/narration.wav
Setup once per session:
  pip install --break-system-packages -q kokoro-onnx soundfile
  mkdir -p ~/kokoro && cd ~/kokoro && curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx \
     && curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"""
import sys, os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
ep = sys.argv[1]; home = os.path.expanduser("~/kokoro")
text = subprocess.check_output([sys.executable, os.path.join(os.path.dirname(__file__), "timeline.py"), ep, "--tts-text"], text=True)
k = Kokoro(f"{home}/kokoro-v1.0.onnx", f"{home}/voices-v1.0.bin")
parts = []
for para in text.strip().split("\n\n"):
    for sent in [s for s in para.replace("? ", "?|").replace(". ", ".|").replace("! ", "!|").split("|") if s.strip()]:
        a, sr = k.create(sent, voice="em_alex", speed=1.05, lang="es-419")
        idx = np.where(np.abs(a) > 0.01)[0]; parts.append(a[idx[0]:idx[-1]]); parts.append(np.zeros(int(0.32 * sr)))
    parts.append(np.zeros(int(0.2 * sr)))
sf.write(os.path.join(ep, "narration.wav"), np.concatenate(parts), sr)
print("wrote", os.path.join(ep, "narration.wav"))
