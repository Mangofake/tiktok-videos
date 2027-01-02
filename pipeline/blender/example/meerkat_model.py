"""Example animal for the Blender kit: the Pixar-style meerkat the owner approved (2027-01-01).
    python3 pipeline/blender/example/meerkat_model.py out/meerkat.npz
Copy this file for a new animal and rewrite body(); keep the conventions in pipeline/blender/sdf.py."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from sdf import ell, cap, smin, build

def body(p):
    d = ell(p, (0, 0.01, 0.40), (0.150, 0.135, 0.27))             # long upright torso
    d = smin(d, ell(p, (0, 0.03, 0.20), (0.175, 0.16, 0.16)), 0.06)  # pear-shaped hips
    d = smin(d, ell(p, (0, 0.00, 0.66), (0.095, 0.09, 0.10)), 0.05)  # neck
    d = smin(d, ell(p, (0, -0.01, 0.82), (0.150, 0.135, 0.13)), 0.05)   # big round head
    d = smin(d, ell(p, (0, -0.13, 0.79), (0.072, 0.115, 0.066)), 0.045)  # tapered snout
    for s in (1, -1):
        d = smin(d, ell(p, (0.125 * s, 0.035, 0.86), (0.036, 0.022, 0.036)), 0.02)        # small round ears
        d = smin(d, ell(p, (0.06 * s, -0.08, 0.79), (0.055, 0.04, 0.045)), 0.03)         # cheeks
        d = smin(d, cap(p, (0.095 * s, -0.06, 0.56), (0.07 * s, -0.135, 0.44), 0.028), 0.03)   # arms held in front
        d = smin(d, ell(p, (0.066 * s, -0.145, 0.425), (0.03, 0.028, 0.026)), 0.02)      # paws
        d = smin(d, ell(p, (0.10 * s, 0.00, 0.13), (0.075, 0.10, 0.10)), 0.04)           # haunches
        d = smin(d, ell(p, (0.085 * s, -0.07, 0.022), (0.048, 0.085, 0.024)), 0.03)      # long feet
    # tail: from the rump down to the ground and back along it
    d = smin(d, cap(p, (0, 0.14, 0.13), (0, 0.27, 0.04), 0.034), 0.04)
    d = smin(d, cap(p, (0, 0.27, 0.04), (0, 0.52, 0.025), 0.022), 0.02)
    return d


if __name__ == "__main__":
    build(body, (-0.25, 0.25), (-0.30, 0.58), (-0.01, 1.00), sys.argv[1] if len(sys.argv) > 1 else "meerkat.npz")
