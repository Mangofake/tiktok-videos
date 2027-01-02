# Cartoon style (5th style): Remotion + three.js, rendered on the owner's PC

This is the workflow for **style "cartoon"** episodes: flat 2D cartoon animals and people on camera-facing cards inside a
colourful 3D world with ink lines, gliding cameras, depth of field, on-screen sticker graphics, synthesized score + SFX.
Reference episode: the capybara (`pipeline/cartoon/engine/src/videos/capibara/`, `episodes/capibara/`). The skill
**cartoon-3d-short** (if loaded in the session) has the deep look notes; everything needed is also here.

## Files
- `engine/` Remotion project (npm ci once per session; Chrome at /usr/bin/google-chrome). `engine/src/videos/<ep>/` holds one
  episode: story.ts (words, places, SHOTS, cameras, DOF), cast.ts (who stands where per shot), animals.ts (Pen drawings),
  world.ts / build.ts / lights.ts (3D world), Overlay.tsx (sticker graphics), Capibara.tsx (composition), index.ts
  (`export { XShort as Short, X_FRAMES as FRAMES }`), words.json (copy of the episode's words.json).
- `engine/scripts/stills.mjs`: `cd engine && REMOTION_TMP=/tmp/rtmp BROWSER_PATH=/usr/bin/google-chrome REMOTION_GL=swangle COMP=<Comp> node scripts/stills.mjs out/x_ 100,400 0.5`
- `tools/voice_prep.py` (align + 1.2 s pauses before each "Dato N" + 1 s tail → voice.wav, words.json),
  `tools/captions_es.py words.json captions.ass`, `tools/make_root.py <folder> <Comp>` (Root.tsx for the render).
- `audio/capibara_audio.py`: copy to `audio/<ep>_audio.py`, edit the cue section, run `python3 audio/<ep>_audio.py episodes/<ep>`.
- `windows/`: the PC render queue (already installed on the owner's PC as the scheduled task "Animalario Render").
- `scripts/short_qa.py`, `scripts/sbs_sheet.py`: QA and side-by-side sheets.

## Build steps (one episode)
1. Topic + facts with sources (GUIDE section 1; single animal, 5 datos). Write `episodes/epNN/SCRIPT.md` and
   `episodes/epNN/voice_text.txt` (one sentence group per paragraph, blank line between; this exact text goes to ElevenLabs).
2. Voice: ElevenLabs Antonio, one take (GUIDE section 3), save `episodes/epNN/voice.mp3`, then
   `python3 pipeline/cartoon/tools/voice_prep.py episodes/epNN/voice.mp3 episodes/epNN/voice_text.txt episodes/epNN`.
   Need ≥ 150 s after the pauses, else lengthen the script and regenerate.
3. `cp -r engine/src/videos/ep29 engine/src/videos/epNN` (ep29 is the reference with the cinematography kit wired in); copy words.json in; rename the composition export; rewrite
   story.ts (SHOTS 30–36 shots, B boundaries from word frames, CAMS), cast.ts, animals.ts (draw the new animal with the Pen
   API in the same style: a side view per mode plus close-ups the facts need), world.ts places (river / japan / town / rome
   exist; add new ones the same way), Overlay.tsx items (rules below). `npx tsc --noEmit`.
4. Stills of every shot's midpoint + every overlay word → contact sheets → LOOK at them; fix; then an Opus verifier agent
   (Agent tool, model opus) scores the sheets and lists fixes; fix and re-check.
5. Audio: `audio/epNN_audio.py` → `episodes/epNN/mix.wav` (exact length of voice.wav). Captions: captions_es.py → captions.ass.
6. Render on the PC (section "PC render queue"), mux, QA, publish (GUIDE 7–9, file `episodes/epNN/final.mp4`).

## PC render queue
The owner's PC has the engine at `<Videos>\animalario-render\animalario-render\` (path given in the task
instructions; never write the user folder name anywhere public) with node_modules installed, and a Windows task that every
5 minutes renders `queue\*.job.json`.
1. `python3 pipeline/cartoon/tools/make_root.py epNN EpNNShort`.
2. Copy to `/mnt/user-data/outputs/epNN/` and `device_commit_files` into the engine folder (≤ 50 files a call, force true):
   `src/Root.tsx`, every file of `src/videos/epNN/`, and any new `public/` asset.
3. Last, commit `queue/epNN.job.json` = `{"composition": "EpNNShort", "output": "epNN.mp4"}`.
4. Poll `device_list_dir` on `<engine>\queue` every ~2 min (foreground `sleep 110`): `epNN.running` → rendering;
   `epNN.done` → finished; `epNN.failed` → read `epNN.log` with device_stage_files, fix, re-queue. A 2:30 episode takes ~5–10 min.
   No change after 20 min → the PC is off or asleep: stop, tell the owner, the slot falls back (see GUIDE 0.5).
5. `device_stage_files` `<engine>\..\renders\epNN.mp4` → check frame count = round(duration × 30). Then one encode:
   `ffmpeg -i <staged mp4> -i episodes/epNN/mix.wav -map 0:v:0 -map 1:a:0 -vf "ass=captions.ass:fontsdir=pipeline/fonts" -af volume=-1.5dB -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart episodes/epNN/final.mp4`
   (keep final.mp4 under ~95 MB for GitHub: raise crf if needed). QA: blackdetect, ebur128 (~-15 LUFS, peak ≤ -1 dB), look at 3 frames.

## Rules (learned from the owner; apply all of them)
This skill sits on top of **cartoon-3d-short**. Load that skill too: it covers the Remotion + three.js pipeline, look values, camera grammar and audio scripts. This file adds the Animalario format and the rules the owner has already asked for, so he does not have to repeat them. Apply all of them by default.

The reference episode is the capybara (Dec 2026). Its project was `/home/claude/animalario-3d`, composition `CapibaraShort`, files in `src/videos/capibara/`. If that workspace is gone, start from `templates/` here plus cartoon-3d-short's `templates/bridge/`.

## Format
- A fact episode about one animal, with **5 datos**. Never an invented story.
- **Voice:** Spanish, the ElevenLabs voice "Antonio" (look up the voice_id with the voices tool; never commit it to the public repo). One take per call, because every call is charged.
- **Length:** 2:30 or longer.
- **Script shape:**
  1. Hook: the craziest fact in one line.
  2. "Hoy te cuento cinco datos del X, y el último es el más loco de todos."
  3. Dato uno … Dato cinco, with a teaser line before datos 3 and 4 ("Ahora viene el dato que nadie quiere escuchar", "Pero espera…").
  4. Closing line on the twist.
  4b. **A follow ask in the first minute** (35–60 s), between two datos (usually right after Dato 1 or 2 ends, before the
      next "Dato" pause): "Si te está gustando, sígueme, que lo que viene es todavía más raro." (or similar, ≤ 12 words).
      Overlay: the pulsing "+ SÍGUEME" pill on that line (~2.5 s, y ≈ 560, nothing else on screen with it).
  5. "¿Cuál dato te sorprendió más? Te leo en los comentarios. Sígueme para más datos del reino animal."
- **Sources:** facts with sources go at the top of SCRIPT.md. Paraphrase the sources, never copy them.
- **Pauses:** insert 1.2 s of silence before every "Dato" word, and shift words.json to match. The DATO card fills that pause.
- **Captions:** Spanish, burned in with ffmpeg (`templates/captions_es.py` makes the ASS file: 1–3 words, Poppins 74, MarginV 560).

## The scene must act out the narration
- Whatever the voice says happens on screen, in 3D, at that moment.
  - "Se juntan hasta cien": more animals pop in one after another until the field is full. In cast.ts this is `gathering()`: it starts with a small group near the camera target, then the rest spawn in sorted order, each with a 6-frame pop.
  - A predator appears: show it on the bank, and keep it visible while the animal flees or dives.
  - A size comparison: put the compared animal or person beside it at true scale.
- Each fact needs a shot where the subject does that thing: swim, dive, sleep with the nose out, chew, lie down while birds perch on it, and so on.

## On-screen graphics (`templates/Overlay.tsx`)
An SVG overlay layer above the 3D canvas, in flat cartoon stickers: plum ink #241726, Luckiest Guy font (`public/animalario/fonts/`), a spring pop-in on the word, and a 6-frame pop-out. Time every item from the word, `W(word, nth)` with 1-based nth, starting 2–4 frames before it.

Required every episode:
- **Every "Dato N":** the DATO card with the number in a circle, from W−34 frames, lasting about 62 frames.
- **Every country or place named:** its waving flag with the name under it. Draw the flag correctly; check the design if unsure.
- **Every measurement:**
  - Length: a ruler that unrolls with the value.
  - Weight: a kettlebell with "NN KG".
  - Time: a stopwatch with a spinning hand and "N MIN".
  - Year: the big number.
  - Count: the number ("10 – 20", then "¡100!"), and the scene shows it too.
- **Comparisons:** "×2", "= LABRADOR", "¡COMO UN PATO!".
- **Body parts and objects:** use **drawn icons, not words**. Eye, ear and nose are drawings (blinking eye, wiggling ear, sniffing nose) that pop in one by one on each word. Text is only for numbers, exclamations and short comparisons.
- **Claude's own extra picks,** about 25 per episode, with no need to ask:
  - a trophy for "#1 / el más grande del mundo"
  - a water drop for "acuático"
  - floating Z's for sleeping
  - a cute poop for droppings
  - a sun for "mañanas", a snowflake for "invierno", an hourglass for "hace siglos"
  - a chair, a crossed-out bug, hearts for "bonito"
  - ♨ for hot springs, a fruit icon with its name
  - a checklist that ticks item by item when the voice lists reasons
  - a calendar, a red ✓ / ban sign, a shield for "regulado"
  - a comment bubble and a pulsing "+ SÍGUEME" pill in the outro, plus 1–5 chips on "¿Cuál dato…?"
- **Layout:**
  - Items live in the band y 400–880 (1080×1920 coordinates).
  - Never cover the captions (around y 1360) or the TikTok right-side buttons.
  - Never cover a character's face: move the graphic up when a close-up face is in frame.
  - Avoid two items at the same time in the same spot; shift starts so they don't overlap.

## Look and framing checks (learned from the verifier)
- **Golden light:** the sun's elevation must be ≥ 19°. At 7° every prop casts giant stripe shadows that read as garbage.
- **Wide shots:**
  - Keep the elevation ≤ about 15° and frame so the world's edge, or the river slab, never shows.
  - Keep the ground plane confined so no grey or purple slab appears.
- **Subjects:**
  - Never cut off at the frame edge in a portrait frame. The portrait width is only about 1.2 m at 3 m.
  - Full-body shots need 5–8 m.
  - Head close-ups target the head, not the body centre.
- **Table and family shots:** low camera (el ~11°) so faces show behind the table, not a white tablecloth.
- **Before the final render:**
  - Make a contact sheet of every shot's midpoint plus key word frames.
  - Have an Opus verifier score it and list fixes, then fix them.
  - Check flags, graphics and the herd growth on stills.

## Rendering on the owner's PC (fast path)
The cloud workspace (2 cores, no GPU) needs about 4 h for a 2:30 episode. the owner's Windows PC takes about 5 min. So:
1. Iterate here only with stills (`scripts/bridge-stills.mjs`, scale 0.5).
2. Send changed files with `device_commit_files` into the project on his PC, then ask him to double-click `render.bat`.
   - The project currently sits at `Videos\animalario-render\animalario-render\`, a nested unzip.
   - `render.bat` writes `..\capibara_video.mp4` (the outer folder). For a new episode, change the composition id and output name in the .bat.
   - On a fresh PC setup: zip src/, public/, package.json, package-lock.json, tsconfig.json and render.bat, and commit the zip.
   - Large files: device_commit_files reads at most 25 MB per staged file, so send source, not videos.
3. When he says "listo":
   - Stage the mp4 with `device_stage_files` and confirm it has 4,532 frames (or the right count).
   - Mux and burn captions in one pass: `ffmpeg -i video -i mix.wav -map 0:v:0 -map 1:a:0 -vf ass=captions.ass:fontsdir=... -af volume=-1.5dB -c:v libx264 -crf 17 -c:a aac -b:a 192k -shortest`.
   - QA: blackdetect, ebur128 (about -15 LUFS, peak ≤ -1 dB), a few frames by eye.
   - Send the file with SendUserFile.
4. Skip 2K: TikTok shows 1080, so 1080 is final. `render-2k.bat` exists if he asks for 2K.

## Audio (`templates/episode_audio.py`)
- An original score with one section per dato:
  - bouncy pluck and tuba
  - water vibes
  - comic oompah
  - Japanese-style music box
  - Latin pluck and triangle
- Hits: a timpani and glock sting in each pre-Dato pause, and a cymbal hit on the punchline.
- Synthesized SFX on the words (quacks, growl, splash and bubbles, squish, chewing, pecks, plops, rustle), plus ambience beds per place.
- Mix: music bed about -10 LU under the voice, ducked -3 dB while he speaks; events 6 dB under their naive level; master -14 LUFS.
- Edit the `W()` cues and the `SEC` list for each episode. The picture timing must be locked first.

## Posting
- A new style or a first episode is a test: don't upload or add it to the rotation until the owner approves.
- Once approved, post through Buffer to TikTok with `isAiGenerated: false`, at 10:00 or 16:00 Pacific, or the queue,
  and as a YouTube Short (GUIDE.md 8b: a 10:00 cartoon is marked "YouTube pending (Windsor)" for the morning run; a 16:00 one goes on Buffer). Keep episodes under 3:00 (150–178 s) so they count as Shorts.
- Never commit account IDs, the voice id, personal names or signed URLs to the public repo. Scan with grep before every commit.
- Private items (like the dogo video) are never uploaded.

## The cartoon builder run (scheduled task, needs the owner's PC)
1. Set up as GUIDE section 0 (repo, `videos` branch, `cd pipeline/cartoon/engine && npm ci`).
2. Find the next cartoon slot: slot index k = 2 × (days since 2026-12-26) + (0 at 10:00, 1 at 16:00); cartoon slots are
   k % 3 == 1. Take the first cartoon slot later than now that is not already under "Pre-scheduled slots" in topics.md.
   If it is more than 40 h away, there is nothing to do: stop without a message.
3. Check the PC: `device_list_dir` on the engine folder. If it cannot be reached, retry once after 2 min; still nothing →
   tell the owner the PC looks off/asleep and that the slot will fall back to vector, and stop.
4. Build the episode (steps above; number = next free epNN in topics.md), render on the PC, mux, QA.
5. Publish (GUIDE 7), schedule in Buffer for that slot (GUIDE 8), then add to topics.md both the log line
   `- epNN · date · 5 datos (single animal) · style cartoon · topic · scheduled YYYY-MM-DD HH:MM` and, under
   "Pre-scheduled slots", `- YYYY-MM-DD HH:MM · epNN (cartoon)`. Commit, push, tell the owner (GUIDE 9).
6. Never post anything that failed a check; never commit voice ids, account ids, the owner's name or his folder path.


## Cinematic quality (owner's request, 2027-01-01): every cartoon episode must use ALL of this
The owner said the cartoon lacked animation, effects, cinematics and cameras. The shared kit is in
`engine/src/kit/cine.ts` (camera moves applied on top of story.ts cameras through `MOVES`) and `engine/src/kit/CineFX.tsx`
(overlay effects); ep29 shows the wiring (story.ts `MOVES`, `whipAt`, `IMPACTS`, `BARS`; Capibara.tsx whip blur + `<CineFX>`).
- **Camera language. Every shot gets a move; never a plain static hold.**
  - Open with a `crane` drone establisher (2.0–2.4), and use a crane at every new place.
  - Use `sweep` orbits of 20–35° on wide and medium shots. Alternate the direction.
  - Put a `low` hero angle on 4–6 medium shots.
  - Use a `vertigo` dolly zoom (1.4–1.6) on the 3–4 most shocking facts.
  - Add `shake` of 0.3–0.6° on tension beats (a predator, danger, a record).
  - Add `roll` of 3–4° on punch lines.
  - Use 3–4 `whipOut`/`whipIn` pairs (same direction on both sides of the cut) between beats of one dato.
  - Keep the fast pushes on key words from story.ts.
  - **Variety:** never repeat the same move on two shots in a row. Shots last 2–4 s (30–45 shots for 2:30).
- **Light.** Use golden hour for the hook, at least one dato and the outro, and day elsewhere. Crossfade (`XFADE`, 10–12 f) where the light changes.
  - Use `night`/`deep` only if world.ts has their clouds and water.
  - Check the river colour in golden light on stills.
- **Effects (CineFX).**
  - Letterbox `bars` for the hook and around every "Dato N" card.
  - `impacts` (speed-line burst + flash) on every KICK word.
  - Light `leak` on golden shots, drifting dust `motes` always, streaks + motion blur on whip pans, and a vignette.
- **Places.** Use at least 3 distinct areas of the world (river bank, water, nest, the zoo/town places, or a new one).
  Never keep the same field and the same angle for more than 2 shots in a row. Frame so the animal is ≥ 30 % of the frame
  height, except in establishers.
- **Animation.**
  - Every actor breathes and blinks.
  - Pops in with a 6-frame squash & stretch.
  - Reacts on its fact words (hop, turn, shake).
  - Walks with a bob.
  - Secondary motion (ears, tail, grass) never stops.
- **Captions v2** (`tools/captions_es.py`): UPPERCASE Montserrat Black 76 at y = 1380, 2–4 words, next word ghosted,
  numbers in red. Mux with `fontsdir=pipeline/fonts`.
- **Check:**
  - Stills of the start, middle and end of every shot with a move; a whip frame; a bars frame.
  - The Opus verifier also scores camera variety and cinematics.
