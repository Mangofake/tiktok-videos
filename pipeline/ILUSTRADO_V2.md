# ilustrado v2: notes from the reference short (studied 2026-12-31, test only, not in the rotation yet)

The owner shared a 1:45 Spanish story short to learn from. Never copy its script, characters or branding; only the way it looks and moves.

## What it does (measured)
- **Pacing:** 42 scene changes in 102 s, so a new picture every ~2.4 s (range 1–4 s). Changes are **hard cuts**, with no
  crossfades. Inside a shot: a slow push-in, props popping in, and small idle motion (breathing, blinking, tail). A quick
  punch-zoom (+7% over 3–4 frames) lands on key words.
- **Captions:** top of the screen (y≈300), UPPERCASE heavy sans (Montserrat Black), 1–2 lines and 2–5 words at a time.
  Each word appears on its beat, and the next word is already there ghosted (~30% white). Key words are red.
- **Labels:** a lime digital chip in a dark box (Space Mono Bold, lime text and border) at the bottom (y≈1560) for every
  number, name, place and punchline ("13 VIVAS", "8 DE CADA 10", "COMO TÚ"). It pops in with a 2-frame flicker.
  Numbers count up inside a chip (1 → 4 → 7 → 8 MORDIDAS; years 1879 → 1883 → 1925 → 1971).
- **Art:** flat vector with soft gradients, halftone dots on every background and in the shade side of objects, and
  vignettes. The hero animal is a glossy "vinyl toy": highlight top-left, darker bottom, dots in the shade, a dark rim.
  It is BIG (40–70% of the frame).
- **People:** Playmobil-like toy figures: cylinder legs, trapezoid torso, big round head, dot eyes with a white sparkle,
  simple mouth, blush. Used for scale and for "cada figura = mil personas" crowds with red X's.
- **Backdrops:** sunburst rays (blue), dark room with glowing eyes, x-ray teal grid, cream paper, gradient sunset skies,
  a lab with jars, a globe with a pulsing pin, a cracked desert.
- **Devices:** magnifying glass, thought bubble, timeline slider, balance scale, globe zoom, x-ray body with glowing
  veins, crowds that grey out, big lime "?", red X.
- **Story:** opens on a question ("¿Por qué…?"), has a twist every ~10 s, and ends by cutting back to the opening picture
  so the video loops.

## Code
`pipeline/v2.py` (import after render_lib): `caption2`, `chip2`, `counter2`, `cam2` (creep + punch), `shake`,
`sunburst`, `dark_room`, `xray_grid`, `paper`, `vignette`, `toy()` (gloss pass for ANY render_lib drawer), `toy_person`,
`crowd`, `magnifier`, `glow_eyes`, `big_q`, `red_x`. Fonts: Montserrat Black and Space Mono Bold (OFL; install them in
~/.fonts if missing).
Test: the first 26 s of ep30 redone in this look (kept outside the repo).

## Second pass, frame by frame (2026-12-31)
- **Camera, measured with feature tracking on all 42 shots:** most shots creep in 0.6–2.5 %/s, with almost no pan.
  - **Push:** a smootherstep zoom of about x1.6–2.2 in ~8 frames onto the animal's face, inside the same shot, on the key word.
  - **Dive:** about x1.8 over ~3 s onto a spot (the globe to Australia: it rotates while zooming and the pin pulses).
  - **Pull-back:** about x0.63 over ~6 s at the end, back to the opening wide, so the video loops.
  - Use `cam_moves()` for all of these.
- **The animal (`vshade`):** no black outline.
  - Flat saturated base.
  - A darker crescent on the side away from the light (the same shape, offset toward the light, painted over a dark fill).
  - Halftone dots in a darker tone that grow toward the shadow side, on the lower ~45% only.
  - Pale, semi-transparent elongated highlight ellipses on the top edge.
  - Thin darker lines for details.
  - Tubes (`tube()`) for snake bodies, legs and gills.
  - Eyes: coloured iris with a dark ring, black pupil and a white dot.
- **Animation inside a shot:** mouth opens and closes, tongue, a drop falls, idle breathing, blinks every ~3 s, props pop in
  with a small overshoot, and crowds appear in a staggered wave.
- **Text:** on light backdrops the caption turns dark (`caption2(..., dark=True)`).
- **Test 2:** the axolotl segment of ep03 redone with `axolotl2` and `globe2`.
