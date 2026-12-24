"""Writes EP/c3d/tl.hpp (scene starts, durations, caption-chunk times) from EP/timeline.json.
  python3 pipeline/c3d/make_tl.py episodes/epNN"""
import sys, os, json
ep = sys.argv[1]
S = json.load(open(os.path.join(ep, "timeline.json")))
sc = S["scenes"]
L = ["// generated from timeline.json by make_tl.py", "const int NS=%d;" % len(sc),
     "const float SC_START[]={%s};" % ",".join("%.3ff" % s["start"] for s in sc),
     "const float SC_DUR[]={%s};" % ",".join("%.3ff" % s["dur"] for s in sc),
     "const float EVT[][40]={%s};" % ",".join("{" + ",".join("%.3ff" % c for c in s["chunks"]) + "}" for s in sc),
     "const float TOTAL=%.3ff;" % S["total"],
     "enum {%s};" % ",".join("S_" + s["name"].upper() for s in sc)]
os.makedirs(os.path.join(ep, "c3d"), exist_ok=True)
open(os.path.join(ep, "c3d", "tl.hpp"), "w").write("\n".join(L) + "\n")
print("wrote", os.path.join(ep, "c3d", "tl.hpp"))
