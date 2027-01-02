# Blender style ("peli animada"): Pixar-like 3D with real fur, rendered in Blender on the owner's PC

The owner approved this look on 2027-01-01 (the meerkat test, `example/`) and put it in the rotation: one Blender
episode **every 3 days at 16:00** (GUIDE 0.5: slot index k % 6 == 5, first slot 2027-01-03 16:00).
Blender episodes are **single-animal**, Spanish narration (Antonio), Spanish captions, 150–178 s.

## Files
- `sdf.py`: sculpt the animal in the container (numpy) → `animal.npz`. `example/meerkat_model.py` is the template.
- `kit.py`: everything Blender-side that repeats: materials, vertex colours (`paint`), **fur** (`add_fur`), rig
  (`armature`, `skin_to`, `band`, `pose_head`), big glossy `eyes`, families (`static_copies` + `instance`), sky + light
  presets (`sky`, `lights`: sunset / day / night / jungle), terrain and props (`ground`, `sand_mat`, `grass_mat`, `rock`,
  `tree`, `hole`), cameras (`shot`, one camera per cut, with markers), `render_setup`, `render` (resumable frames +
  mp4 via Blender's sequencer: the PC has no ffmpeg), `timeline()`.
- `example/episode.py`: the approved 10 s test written on the kit. Copy it for every episode; its four `EPISODE`
  blocks are what you rewrite.

## The look (keep all of it, it is what the owner approved)
- **Fur is real** particle hair (~2.4 cm at the meerkat's scale), coloured from the body's vertex colours, bare on eyes,
  nose and snout tip, shorter on the face. Don't change `add_fur`'s numbers unless a still shows a problem: longer fur
  looked like a wet muppet, shorter looked like velvet.
- **Head turns are twists** (`pose_head`): yaw is split over chest 15 % / neck 35 % / head 50 % around each bone's own
  axis. Never rotate the head bone's local Z for a turn (it tilts the head into the body). Rigs always have a neck bone.
  Weights are soft bands across every joint (`band(z, a, b)`), never hard 0/1.
- **Light**: sun low and behind the animal (natural rim) + warm key + cool fill + warm rim (`lights`). **No world
  volume / fog**: 0.01 density turned the whole picture brown and made the animal a ghost in the sky shot.
- **Camera**: hard cuts, one `shot` per cut, every shot moves (creep in 5–15 %, drift, crane). Close-ups 85 mm f/2.0–2.2
  with `back=1.7`; mediums 50 mm f/3.5; wides 28–35 mm f/4–8 from high up. A new shot every 2–4 s (40–60 shots for 2:30).
- **Animation** (Pixar principles): anticipation squash before every jump, stretch in the air, squash on landing, a
  breathing cycle always (`sz *= 1 + 0.012 sin(5t)`), blinks every ~2.7 s, eyes widen ×1.18 on surprises, tail/ears
  always moving, reactions land 0–3 frames before their word.
- **Post** (ffmpeg, in the container): soft glow + vignette, then captions + music:
  `format=gbrp,split[a][b];[b]gblur=sigma=28,curves=all='0/0 0.6/0.05 1/0.5'[g];[a][g]blend=all_mode=screen:all_opacity=0.5,vignette=angle=0.5`
  (the `format=gbrp` is required: blending in YUV turned everything pink).

## Writing an episode (the builder run does this; see "The Blender builder run" below)
1. Topic, facts (WebSearch every fact), `script.json` exactly as GUIDE 1–2 (5 datos, single animal, the follow line in the
   first minute, outro "Sígueme para más datos"). Voice as GUIDE 3, timing as GUIDE 4 → `timeline.json`, `voice.wav`;
   words for captions: `python3 pipeline/cartoon/tools/voice_prep.py ...` (see its docstring) → `words.json`.
   Don't repeat an animal already in topics.md. The meerkat (suricata) has a ready model: use it for the first episode.
2. `episodes/epNN/blender/model.py` (copy `example/meerkat_model.py`) → `python3 model.py episodes/epNN/blender/animal.npz`.
   Pixar proportions: head 30–40 % of the height, big eyes set wide, round shapes, short limbs, a readable silhouette.
3. `episodes/epNN/blender/episode.py` (copy `example/episode.py`):
   - `SECONDS = kit.timeline(os.path.join(HERE, "timeline.json"))["total"]`, and time every beat and cut from its scenes/chunks.
   - Colours (`paint`) true to the real animal; fur density/length maps; rig + weights; eyes.
   - Sets: build 2–3 areas in the same scene file (e.g. burrow field, lookout rock, night sky for a night fact) placed far
     apart and cut between them; change `lights` preset only by building a second sun/rim set and toggling
     `hide_render` keyframes at the cut. Props for the facts (a scorpion, an eagle silhouette, a sun…) are simple
     primitives or small SDF meshes. One visual idea per fact, readable without the captions.
   - `hero_pose(t)` with a clear block per beat, families/herds with `instance`, `shot(...)` list.
4. Stills in the container (Cycles on CPU, slow: keep it to 6–10 frames at 25 %):
   `cd episodes/epNN/blender && python3 episode.py -- /tmp/stills stills 30,200,900,1500,2400,3300 25`
   (the pip `bpy` module is installed; `pip install --break-system-packages bpy==5.3.* scikit-image` if missing).
   LOOK at them: animal readable and big, head not deformed, fur neither spiky nor flat, no camera inside rocks/ground,
   colours not muddy. Fix and repeat. Have an Opus verifier agent check a contact sheet before the PC render.
5. Send to the PC (GUIDE / CARTOON.md "PC render queue" rules: stage under /mnt/user-data/outputs, `device_commit_files`
   with force): `<engine>\blender\epNN\` ← `kit.py`, `episode.py`, `animal.npz`, `timeline.json`; then last
   `<engine>\queue\epNN.job.json` = `{"type": "blender", "folder": "blender\\epNN", "script": "episode.py", "output": "epNN.mp4"}`.
   The queue renders frames into `blender\epNN\frames` (EEVEE, ~3.7 s/frame, resumable) and writes
   `<renders>\epNN.mp4` (silent). `epNN.running` / `.done` / `.failed` + `.log` as for cartoon jobs.
6. Finish (in the container): stage `<renders>\epNN.mp4`, then
   - music/SFX: `python3 pipeline/audio.py episodes/epNN` → `_mix.wav` (needs timeline.json);
   - captions: `python3 pipeline/cartoon/tools/captions_es.py episodes/epNN/words.json episodes/epNN/captions.ass --y 1380`;
   - `ffmpeg -i epNN.mp4 -i _mix.wav -filter_complex "[0:v]<post chain>,ass=episodes/epNN/captions.ass:fontsdir=pipeline/fonts,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -crf 18 -preset veryfast -c:a aac -b:a 192k -shortest -movflags +faststart episodes/epNN/final.mp4`
   - QA: `python3 pipeline/cartoon/scripts/short_qa.py episodes/epNN/final.mp4 /tmp/qa` and a contact sheet; look at it.
7. Publish/schedule/log as GUIDE 7–9 (16:00 slot → YouTube through Buffer, with the 24 h check of GUIDE 8b).
   `git add` the episode's script.json, timeline.json, words.json, captions.ass, blender/model.py, blender/episode.py
   and final.mp4. Never add frames, .blend files or animal.npz.

## The Blender builder run (scheduled task, needs the owner's PC)
Runs twice a day (about 08:15 and 20:15 Pacific). Each run does at most one of these, in order:
1. Set up as GUIDE 0. Find the next Blender slot (k % 6 == 5, later than now).
2. **Finish phase** (the morning run of the slot day): if topics.md has `- <slot> · epNN (blender, rendering)` under
   "Pre-scheduled slots", check the PC queue. `.done` → steps 6–7 above, then change that line to `- <slot> · epNN (blender)`,
   commit, push, tell the owner. Anything else (`.running`, `.failed`, PC off) → this run is the last chance before the
   slot: delete the pre-scheduled line (so the afternoon run makes a vector fallback), commit, push, and tell the owner
   what happened (with the log's last lines if it failed). A still-running render keeps going: finish it later by hand
   for another slot if the owner wants.
3. **Build phase**: if the next Blender slot is 18–40 h away and not pre-scheduled: steps 1–5 above, then add
   `- <slot> · epNN (blender, rendering)` under "Pre-scheduled slots" plus the log line
   `- epNN · date · 5 datos (single animal) · style blender · topic · scheduled <slot>`, commit, push, and tell the owner
   the animal and that his PC will render it tonight (it needs to stay on).
4. Otherwise stop quietly. If the PC can't be reached (retry once after 2 min), tell the owner and stop; the slot falls
   back to vector on its own because it is not pre-scheduled.
