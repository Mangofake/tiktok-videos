# raw 16 kHz mono sound on stdin -> [[word, start, end], ...] as JSON. The model downloads once (about 500 MB), then everything runs on this computer.
import json, sys
import numpy as np
from faster_whisper import WhisperModel
sound = np.frombuffer(sys.stdin.buffer.read(), np.float32)
segments, _ = WhisperModel(sys.argv[1], device="cpu", compute_type="int8").transcribe(sound, word_timestamps=True, condition_on_previous_text=False)
print(json.dumps([[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segments for w in s.words]))
