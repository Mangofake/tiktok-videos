# Captions for cartoon episodes, v2 (2027-01): UPPERCASE Montserrat Black, 2-4 words per card, white with a dark outline.
# The next word shows GHOSTED (30 %) just before it is said, then turns solid on its beat (the owner's favourite look);
# numbers are drawn red. Usage: captions_es.py words.json out.ass [--y 1380]
# ffmpeg needs the font: add pipeline/fonts to fontsdir, e.g. ass=captions.ass:fontsdir=pipeline/fonts
import json, sys, re
V = json.load(open(sys.argv[1])); out = sys.argv[2]
Y = int(sys.argv[sys.argv.index('--y') + 1]) if '--y' in sys.argv else 1380
ts = lambda t: f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
words = V['words']
groups, g = [], []
for i, w in enumerate(words):
    g.append(w); txt = ' '.join(x[0] for x in g)
    end_punct = w[0][-1] in '.,?!…:'
    nxt = words[i + 1] if i + 1 < len(words) else None
    if end_punct or len(g) == 4 or len(txt) > 20 or (nxt and nxt[1] - w[2] > 0.35):
        groups.append(g); g = []
if g: groups.append(g)
NUM = re.compile(r"\d|^(uno|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|quince|veinte|treinta|cuarenta|cincuenta|cien|ciento|mil|millones?)$")
clean = lambda s: s.strip('.,!…:;¿¡?"')
lines = []
for k, g in enumerate(groups):
    a = g[0][1]; b = groups[k + 1][0][1] if k + 1 < len(groups) else g[-1][2] + 0.6
    b = min(b, g[-1][2] + 0.7)
    parts = []
    for j, w in enumerate(g):
        t = int(round((w[1] - a) * 1000)); pre = max(0, t - 160)
        col = r"\1c&H2C34F0&" if NUM.search(clean(w[0]).lower()) else ""
        if j == 0: tag = "{" + col + r"\alpha&H00&}"
        else: tag = "{" + col + r"\alpha&HFF&" + rf"\t({pre},{pre + 1},\alpha&HB4&)\t({max(pre + 1, t - 40)},{t},\alpha&H00&)" + "}"
        parts.append(tag + clean(w[0]).upper())
    lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\pos(540,{Y})\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}" + " ".join(parts))
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat Black,76,&H00FFFFFF,&H00FFFFFF,&H00180E14,&H78000000,0,0,0,0,100,100,1,0,1,8,5,5,70,70,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, 'w').write(hdr + '\n'.join(lines) + '\n')
print(len(lines), 'captions')
