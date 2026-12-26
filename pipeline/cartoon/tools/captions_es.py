# 1-3 word captions (study: white heavy font, black outline + soft shadow, fixed at ~70 % height, lowercase)
import json, sys
V = json.load(open(sys.argv[1])); out = sys.argv[2]
ts = lambda t: f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
words = V['words']
groups, g = [], []
for i, w in enumerate(words):
    g.append(w); txt = ' '.join(x[0] for x in g)
    end_punct = w[0][-1] in '.,?!…:'
    nxt = words[i + 1] if i + 1 < len(words) else None
    if end_punct or len(g) == 3 or len(txt) > 13 or (len(g) == 2 and nxt and len(nxt[0]) > 5) or (nxt and nxt[1] - w[2] > 0.35):
        groups.append(g); g = []
if g: groups.append(g)
clean = lambda s: s.lower().strip('.,!…:;¿¡?')
lines = []
for k, g in enumerate(groups):
    a = g[0][1]; b = groups[k + 1][0][1] if k + 1 < len(groups) else g[-1][2] + 0.6
    b = min(b, g[-1][2] + 0.6)
    lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{' '.join(clean(x[0]) for x in g)}")
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,4,2,60,60,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, 'w').write(hdr + '\n'.join(lines) + '\n')
print(len(lines), 'captions')
