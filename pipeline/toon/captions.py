"""Animalario captions for toon3d as an .ass file: UPPERCASE chunks, highlighted words (*word, !word) in yellow,
low in the frame, plus the small "Animalario" footer.   python3 pipeline/toon/captions.py episodes/epNN out.ass"""
import sys, os, json, re
ep, out = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(ep, "timeline.json")))
S = json.load(open(os.path.join(ep, "script.json")))
ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def txt(s):
    return " ".join(("{\\c&H33D6FF&}" + w[1:].upper() + "{\\c&HFFFFFF&}") if w[:1] in "*!" else w.upper() for w in s.split())
L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: Cap,Poppins,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,80,80,430,1",
     "Style: Foot,Poppins,34,&H55FFFFFF,&H55FFFFFF,&H64000000,&H00000000,1,0,0,0,100,100,1,0,1,2,0,2,40,40,120,1",
     "Style: Pill,Poppins,58,&H00FFFFFF,&H00FFFFFF,&H00E0457B,&H00000000,1,0,0,0,100,100,2,0,3,18,0,8,80,80,250,1",
     "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for a, b, t in TL["caps"]:
    L.append(f"Dialogue: 0,{ts(a)},{ts(b + 0.05)},Cap,,0,0,0,,{{\\fad(60,40)\\t(0,120,\\fscx108\\fscy108)\\t(120,220,\\fscx100\\fscy100)}}{txt(t)}")
for a, b, t in S.get("pills", []):  # optional pills near the top: [start, end, "TEXT"] (e.g. the mid-video "+ SÍGUEME")
    L.append(f"Dialogue: 1,{ts(a)},{ts(b)},Pill,,0,0,0,,{{\\fad(80,120)\\t(0,150,\\fscx112\\fscy112)\\t(150,260,\\fscx100\\fscy100)}}{t}")
if S.get("brand", True): L.append(f"Dialogue: 0,{ts(0)},{ts(TL['total'])},Foot,,0,0,0,,Animalario")
open(out, "w").write("\n".join(L) + "\n"); print("wrote", out)
