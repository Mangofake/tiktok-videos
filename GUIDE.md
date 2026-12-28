# Animalario: how to make and schedule one episode

A Spanish-language TikTok channel **Animalario** ("Datos del reino animal"): short animated animal-fact videos,
1080×1920, **2:30–3:00 long (150–180 s)**, narrated by the ElevenLabs voice "Antonio – Confident Conversational Latino".
The channel owner reads English; write your messages to them in English. Everything on screen and in the caption is in Spanish.

## 0. Set up (fresh session)
1. Attach this repo with push access (add_repo Mangofake/tiktok-videos, access "push"), clone it, `git checkout videos`.
2. `pip install --break-system-packages -q cairocffi` if `python3 -c "import cairocffi"` fails. Fonts used: Poppins.
3. **Is this slot already taken?** Read the "Pre-scheduled slots" section of `topics.md`. If this run's slot (today's date +
   10:00 or 16:00) is listed there, do NOT make an episode: send the owner one short line ("Today's HH:MM slot already has
   epNN scheduled") and stop. Remove the line from topics.md once its date has passed (commit + push).

## 0.5 Pick the visual style (cycle by slot)
The owner retired the 3d and toon3d styles (2026-12-26): never make them again. Three styles remain: cartoon, neon, ilustrado.
Set `"style"` at the top level of script.json and in the topics.md line. The style comes from this run's **slot index**
k = 2 × (days since 2026-12-26) + (0 for the 10:00 slot, 1 for the 16:00 slot):
- **k % 3 == 1 → style "cartoon"** (12-26 16:00, 12-28 10:00, 12-29 16:00, 12-31 10:00, …). Cartoon episodes are NOT made by the
  slot run: a separate scheduled task (the "cartoon builder", see `pipeline/cartoon/CARTOON.md`) builds them in advance on
  the owner's PC and lists the slot under "Pre-scheduled slots" in topics.md, so item 3 of section 0 stops this run. If a
  cartoon slot is NOT pre-scheduled (the builder failed or the PC was off), make a **neon** episode instead and write
  "(cartoon fallback)" in the topics.md line.
- otherwise j = k − floor((k + 1) / 3) and style = ["neon", "ilustrado"][j % 2] (12-27 10:00 ilustrado, 12-27 16:00 neon, …).
**Cartoon episodes are always single-animal** (one animal carries the whole video). Never skip a style.
- **cartoon**: flat 2D cartoon animals and people on cards inside a colourful 3D world with ink lines (Remotion + three.js),
  sticker graphics on every number/country/fact, original score + SFX, Spanish captions. Rendered on the owner's PC.
  Everything is in `pipeline/cartoon/CARTOON.md`. See `episodes/capibara`.
- **neon**: the original look. Dark glowing backgrounds (`BG`), particles, `label`/`tag` pills, gauges. Lowercase word-by-word captions.
- **ilustrado**: storybook illustration. Backdrops: `jungle(ctx, T, "sunset"|"day"|"night"|"dusk")`, `studio(ctx, color)` for
  explainer moments, `underwater(ctx, T)`. Halftone texture is built in. Use `pill()` labels (dark box, yellow border),
  props and small story elements (people, tools, maps, eggs, nests…), and give animals texture (`scales()` inside a clip for
  feathers/scales) and big expressive eyes. Change the backdrop or the "camera" (zoom/pan) every 3–5 s. UPPERCASE captions
  with the highlight color are drawn automatically. Good with **story** episodes too: "Historia real: cómo salvaron al…",
  "El animal que volvió de la extinción…" (a real conservation/science story told in 5 beats). See `episodes/ep14`.
- **3d**: real 3D cartoon rendered in C++ on the CPU (Pixar-like soft look, depth of field, shadows): the animal is a 3D
  character that breathes, blinks, turns its head, smiles, hops, waves, gets scared/angry/sick, in 3D worlds (beach,
  bushland, night, sunset) plus miniature "diorama" scenes for data (islands, maps). Text layer = one word at a time in
  the center + pills with ✓/⚠/ℹ icons + big gold numbers. Best for **single-animal** episodes (one character carries the
  whole video). Workflow in section 5b. See `episodes/ep15` (el quokka).
- **toon3d**: cartoon 3D with ink outlines and hard-edged colour shading (built on the Cartoon Host skill by Wick Makes,
  `pipeline/toon/`). The animal looks and moves like the REAL animal: no standing on two legs, no waving, no human
  expressions, no talking mouth. Narration stays voice-over (third person: "el pulpo…", never "yo"). Show the facts with
  the animal's real behaviour and simple visual devices (x-ray/see-through body, size comparisons, colour change, props in
  the world). Easiest animals: soft or legless bodies (octopus, squid, jellyfish, fish, eel, snake, worm, ray, whale shark)
  or animals you can build from tubes + sculpted bodies; four-legged walkers take longer (build their legs as tubes like the
  octopus arms). Workflow in section 5c. See `pipeline/toon/kit/scenes/example_octopus.js`.
In all styles keep the retention playbook, the mid-video follow line in the first minute (playbook item 7) and the outro line "Sígueme para más datos". neon/ilustrado also use the progress
bar and the Animalario outro scene.

## 1. Pick the topic
- Read `topics.md`. Never repeat an animal + angle already listed.
- Formats (all 2:30+). **Alternate**: if the last episode in topics.md was a multi-animal list, make a single-animal one, and vice versa.
  - **Single animal, deep dive: "5 datos increíbles sobre…"** (about half of all episodes). One animal, 5 facts from good to
    most shocking, `chapter_bar` with 5 segments. Alternate between:
    - famous animals with surprising facts (oso polar, tiburón blanco, elefante, búho, colibrí, jirafa, pingüino emperador…), and
    - **little-known animals** people have never heard of (okapi, pangolín, aye-aye, saiga, dugongo, picozapato, pez gota,
      tapir, quokka, fosa, vaquita marina, babirusa, glaucus atlanticus, narval, ajolote-type surprises…).
      For these, the hook is the animal itself: "Este animal existe de verdad… y casi nadie lo conoce."
  - **Top 5** of a theme (los más rápidos, venenosos, fuertes, raros, longevos…).
  - **5 mitos vs. realidad** · **Comparación por rondas** (real measured data only, never invented fights).
  - **Historia real** (best in ilustrado): a true animal story in 5 beats (rescue, discovery, record, comeback).
- Single-animal episodes: draw that one animal carefully (several poses or states if useful: walking, swimming, eating,
  close-up of the body part the fact is about) and vary the scene around it every 2–4 s (zoom, background change,
  comparison graphics, icons, maps, scale vs. a human or a familiar object).
- Look up every number and claim with WebSearch before writing it. Settled, well-sourced facts only; round honestly
  ("más de 380 km/h"). No medical, dangerous, gory or political topics.

## 2. Write `episodes/epNN/script.json` (NN = next number)
Format: see `episodes/ep01/script.json` and the docstring of `pipeline/timeline.py`. Target **330–400 spoken words**
(≈ 2,100–2,500 characters, 150–180 s). Check: `python3 pipeline/timeline.py episodes/epNN --tts-text | wc -w`.

### Retention playbook (follow all of it)
1. **Hook in the first 2 s**: start with the most surprising claim or a question, never with "Hola" or the channel name.
   e.g. "Este animal puede sobrevivir en el espacio… y mide menos de un milímetro."
2. **Open loop right after the hook**: promise the best part for the end. "…y el número uno casi nadie lo conoce."
   Order items from good to best; the #1 must really be the most impressive.
3. **Each item = its own scene, 22–30 s**, built as: name + big number reveal → the wow fact → a concrete comparison
   people can picture ("como un auto compacto", "más rápido que un tren bala") → one extra detail → a mini-cliffhanger
   bridge into the next item ("Pero eso no es nada comparado con…", "Y espera, que el siguiente es peor…").
4. **Re-hook around 45–60 s and 100–120 s**: a short line that re-sells what's coming ("Y el número dos rompe todas las reglas.").
5. **Something changes on screen every 2–4 s**: new tag, number, comparison graphic, camera zoom, the animal moving.
   Never leave one static picture for more than 4 s.
6. **Short spoken sentences** (≤ 14 words), conversational, second person ("imagínate…", "¿sabías que…?").
7. **Mid-video follow ask (every episode, owner's rule)**: once in the first minute (between 35 and 60 s), right after an
   item/fact ends and before the next one starts, one short line asking to follow, tied to what's coming, e.g.
   "Si te está gustando, sígueme, que lo que viene es todavía más raro." / "Sígueme para no perderte el número uno."
   Max ~12 words, then go straight into the next item. On screen at the same time: a clear follow graphic for ~2.5 s
   (neon/ilustrado/3d/toon3d: a "+ SÍGUEME" pill/tag that pops in near the top; cartoon: the "+ SÍGUEME" sticker from
   Overlay.tsx). This is in addition to the outro follow line, never instead of it.
8. **Payoff then a fast ending**: after #1, at most 2 sentences: a question that invites comments
   ("¿Cuál te sorprendió más? Te leo en los comentarios.") + "Sígueme para más datos." Never promise a "parte 2".
9. Use `chapter_bar(ctx, t, i, N)` in every item scene and `big_number()` for each item's number.

Scene structure: `hook` (5–8 s, ends with the open loop) → one scene per item (for single-animal episodes: one scene per fact,
e.g. `dato1`…`dato5`) → `outro`. Scene names are lowercase, no spaces.
Each sentence = a list of caption chunks `[caption, spoken]`, 1–4 words per caption. `*word` bold, `!word` bold + gold box
(1 per scene max). Spoken text: numbers as words ("ochenta y ocho"); caption: digits ("*88").
Put sentence breaks only where the narrator will clearly pause (end of sentence, "…", ":"); keep comma clauses in one sentence.

## 3. Voice (ElevenLabs)
1. `python3 pipeline/timeline.py episodes/epNN --tts-text` gives the text.
2. `account_get_usage`: if `character_limit - character_count` < text length + 200, skip to the fallback (step 3.5). A long episode uses ≈2,300 credits.
3. `creative_generate_speech`: voice_id given in the scheduled task's instructions, model_id `eleven_v4`, generations_count 1, prompt = that text.
   Call it ONCE (every call is charged). Wait ~20 s, then `creative_get_generations` with the flow_id and generation id.
4. `curl -sS -o episodes/epNN/narration.mp3 "<preview_url>"`.
5. Fallback if ElevenLabs is out of credits or fails: `python3 pipeline/fallback_voice.py episodes/epNN` (setup steps are in that file) → `narration.wav`.
   Tell the owner the episode used the backup voice.

## 4. Timing
`python3 pipeline/timeline.py episodes/epNN episodes/epNN/narration.mp3` → timeline.json + voice.wav.
It should say "aligned by pauses". If it says "proportional", check the stills extra carefully.

## 5. Visuals: `episodes/epNN/scenes.py`
- `build(EV)` returns `[(scene_name, BG(top, bottom, accent, seed), draw_fn(ctx, t, T, st))]` in script order.
  `EV[scene]` = local start times of that scene's caption chunks: time reveals (labels, gauges, bars) to them.
- Use `pipeline/render_lib.py`: BG, ground, speed_lines, label (pill under the animal), gauge, bars, timer_ring, num_badge,
  glow, paw_icon, scene_outro, and the ready animals `quad(PRONG / CHEETAH)` and `falcon`. Study `episodes/ep01/scenes.py`.
- Reuse animals already in render_lib (quad PRONG/CHEETAH, falcon, octopus) when they fit; add every new animal you draw
  to render_lib.py (not only to scenes.py) so later episodes can reuse it.
- New animals: draw them with cairo in the same flat-vector style (gradient body, lighter belly, simple shapes, small eye
  highlight, soft glow behind), side view, with a little motion (walk/run cycle, breathing, swimming, flapping).
- Layout (1080×1920): captions are drawn automatically at y≈360; keep the main visual between y≈450 and y≈1250;
  label at y=1340; footer at 1470; keep the bottom 400 px empty (TikTok UI covers it).
- Outro scene: `lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])`.

## 5b. 3d style: `episodes/epNN/c3d/scenes.hpp` + `episodes/epNN/overlay.json` (instead of scenes.py)
- Engine and library: `pipeline/c3d/` (engine from the 3d-animator skill, MIT; keep the LICENSE files). `world.hpp` holds the
  moods (`MOOD = DAY|GOLD_HR|HOT|DUSK|NIGHT|SUNSET`), sky + shading, the **quokka rig** (`QP` params: pos, face, scale, yaw,
  tilt, nod, smile, open, brow, lid, hop, squash, armUp, claw, sick, glow, joey…), props (hand, phoneBack, cat, tree, ship,
  explorer, fox, bush, succulent, grass), worlds (`beach`, `bushland`, `studio`, `island` diorama, `australia` map) and the
  camera helpers (`Cam`, `shoot`, `kick`). y is up, z points to the camera, units ≈ the quokka is 1.3 tall.
- **New animal**: copy `quokka()` into a new function in `world.hpp` (e.g. `shoebill(d, QP)`) and reshape it: body/head
  ellipsoids (`globe`, `ell`), limbs and tails as `path`/`loft` tubes, fur tufts as short `path`s, big glossy eyes (`EYE` +
  `BRIGHT` highlights), brows/mouth driven by the same QP params so every expression works. Keep it in world.hpp for reuse.
- `scenes.hpp` defines `void qScene(Stage& d)`: find the scene from `GT` (copy the top of `episodes/ep15/c3d/scenes.hpp`),
  then one `if` branch per shot using the caption-chunk times `e[i]`. A new shot every 2–5 s; vary distance (close-up face,
  medium, wide, diorama), mood and camera move (slow push-in/orbit; `kick` on punch words). Light from the camera side
  (`d.sun` direction with positive z) unless you want a silhouette.
- `overlay.json`: pills `[scene, from_chunk, to_chunk|null, "TEXT", "ok"|"warn"|"info"]` and big numbers
  `[scene, from_chunk, to_chunk|null, "TEXT"]` (format in `pipeline/c3d/overlay.py`). One pill per fact; the last one
  `["outro", 0, null, "SÍGUEME PARA MÁS DATOS", "ok"]`.
- Stills: `bash pipeline/c3d/render3d.sh episodes/epNN still <one time per shot>` → `episodes/epNN/c3d/still_<T>.png`
  (≈2 s each). LOOK at every shot: character visible and lit, camera not inside a bush/prop, props readable, no text
  overlapping. Fix and repeat (it recompiles each time).
- Render: `bash pipeline/c3d/render3d.sh episodes/epNN` (≈30–45 min for 2:00–2:30). Start it with Bash `run_in_background`
  and keep checking with `sleep 540` calls until it prints DONE. Never end your turn while it runs (it would be killed).
  Then make a contact sheet of the result (ffmpeg `fps=1/3,scale=150:-2,tile=10x5`) and look at it before publishing.
- Publish/schedule as usual (sections 7–8); `git add` the episode's script.json, timeline.json, overlay.json, c3d/scenes.hpp
  and final.mp4, plus any world.hpp changes. Never add `c3d/render`, stills or tmp files.

## 5c. toon3d style: `episodes/epNN/toon/scene.js`
- Kit: `pipeline/toon/kit/` (three.js; needs Node 22+, Chrome and ffmpeg, all in this environment; `render_toon.sh` runs
  `npm install` by itself). Reusable pieces: `kit/animals/` (e.g. `octopus.js`: `makeOctopus(kit)` → `update(u, { pos, yaw,
  swim, crawl, xray, stop, flash, vel })`), `kit/sets/` (e.g. `sea.js`: `makeSea(kit)` → `update(u)`). Read
  `kit/scenes/example_octopus.js` top to bottom first: it is the template.
- **New animal**: write `kit/animals/<animal>.js` the same way as octopus.js: sculpted body with `mesh()` from
  `engine/sculpt.js` (ellipsoids melted with `smin`), `toon(colour, shadeTint)` materials (tint purple/blue/wine, never grey),
  `ink(mesh, px)` outlines, limbs/tails/fins as tube geometries rewritten every frame (copy `writeTube`), eyes like the real
  animal's. Every behaviour is a number 0..1 passed to update() and every motion is a function of `u` (no random, no
  per-frame accumulation). New world → `kit/sets/<world>.js`. Commit both so later episodes reuse them.
- `scene.js`: `voice: 'ep'`; `build(kit)` makes the set + animals and returns `{ cast: {}, update(u) }`; `direct({ line,
  word, length })` fills the cue times and returns `{ shots, acts: {} }`. `line(n)` = start of the n-th scene of script.json,
  `word('corazones')` = when that word is said. Shots: `{ at, from, look, fov, to: { from, look }, shake }`; a new shot every
  2–5 s, camera always on the animal, light it from the camera side. Vertical frame: keep the animal in the middle 60%.
- Stills: after `pipeline/timeline.py` (and `pipeline/audio.py`), `bash pipeline/toon/render_toon.sh episodes/epNN still`
  → `episodes/epNN/toon/ep_sheet.jpg` (12 moments); add times to look closer (`... still 3.2 7.5`). LOOK at them: animal
  visible and readable, not clipping into the ground or the camera, colours not muddy, the fact readable from the picture.
- Render: `bash pipeline/toon/render_toon.sh episodes/epNN` (≈30–40 min for 2:30) with Bash `run_in_background`, then keep
  checking with `sleep 540` until it prints DONE (never end the turn while it runs). It writes `final.mp4` with our music mix,
  UPPERCASE captions (highlights in yellow) and the Animalario footer. Contact sheet → look → publish as usual.
- `git add` the episode's script.json, timeline.json, toon/scene.js, final.mp4 and any new `kit/animals`/`kit/sets` files.
  Never add `toon/*.jpg`.
- If the kit cannot run (Chrome or Node missing, repeated errors), make the episode in **ilustrado** instead, write
  "toon3d failed: <reason>" in the topics.md line and tell the owner.

## 6. Check, render (neon / ilustrado)
1. `python3 pipeline/run.py episodes/epNN stills <3-4 busiest global times>` and LOOK at the PNGs (Read tool):
   nothing overlapping, animals recognizable, text readable. Fix and repeat.
2. `python3 pipeline/run.py episodes/epNN render` → `final.mp4` (≈5–7 min for 2:30). Check the duration is ≥ 150 s. Look at 2–3 frames from it with ffmpeg.

## 7. Publish the file
`git add episodes/epNN/{script.json,scenes.py,timeline.json,final.mp4}`; commit ("Add episode NN: <topic>"); `git push origin videos`.
Video URL: `https://raw.githubusercontent.com/Mangofake/tiktok-videos/videos/episodes/epNN/final.mp4`

## 8. Schedule on TikTok (Buffer), then YouTube (8b)
- Organization and TikTok channel IDs: given in the scheduled task's instructions (not stored here).
- `upload_asset` with the URL above → asset id (wait with `list_assets` if "processing").
- `create_post`: channelId above, schedulingType `automatic`, mode `customScheduled`, `dueAt` = the slot this run is for
  (10:00 or 16:00 America/Los_Angeles today; take the UTC offset from `get_account` currentTime), assets `[{video:{id}}]`,
  metadata `{"tiktok": {"isAiGenerated": false}}` (the owner's choice; the videos are cartoons, not realistic scenes).
- Caption (Spanish): hook line + emoji + question for comments, then 5–8 hashtags (#animales #datoscuriosos #sabiasque #naturaleza + topic tags + #fyp).
- If the slot time has already passed (the run was delayed), schedule it for the next 10:00 or 16:00 slot instead and tell the owner.

## 8b. Also post it as a YouTube Short
Two free limits decide how each Short goes up:
- Buffer (free plan) posts at most ONE YouTube Short per 24 hours.
- Windsor.ai shares one YouTube API quota between all its users; it resets at midnight Pacific and is usually used up
  by the afternoon. So Windsor uploads happen only in the early-morning run.

The split:
- **10:00 slot → Windsor.ai**, uploaded by the morning run (it starts ~05:45, right after the quota resets):
  `youtube_upload_video` with the account id from the scheduled task, video_url = raw GitHub URL of the pushed
  final.mp4, title = short hook title ending " #shorts", description = caption with #fyp → #shorts, 5–8 plain tags,
  category_id "15", made_for_kids false, privacy_status "private", publish_at = 10:00 Pacific today (ISO 8601 with offset).
  If the 10:00 episode was made earlier (a pre-scheduled cartoon), the morning run makes nothing new but still uploads it.
- **16:00 slot → Buffer** (as below), same dueAt as TikTok. Before scheduling, check the YouTube channel's most recent
  Buffer post (list_posts on the YouTube channel, sort dueAt desc): if it is due less than 24 h before today 16:00,
  do NOT schedule it on Buffer; mark it pending instead.
- **Pending:** any episode whose YouTube upload could not happen ends its topics.md log line with
  `· YouTube pending (Windsor)`. The next morning run uploads every pending episode with Windsor as well, with
  publish_at 13:00 Pacific (then 14:00, … if several), and changes the line to `· YouTube <video id>`.
- If a Windsor upload fails (quota), keep the line pending and tell the owner; the next morning tries again.

Buffer (16:00 slot):
- YouTube channel ID: given in the scheduled task's instructions (not stored here). Reuse the same asset id from step 8.
- `create_post` on the YouTube channel, schedulingType `automatic`, mode `customScheduled`, the **same `dueAt`** as the TikTok post.
- metadata `{"youtube": {"type": "short", "title": "<short hook title, max ~70 chars> #shorts", "categoryId": "15",
  "madeForKids": false, "isAiGenerated": false, "privacy": "public", "notifySubscribers": true}}`.
- Text: the TikTok caption, with `#fyp` replaced by `#shorts` and at most 5 hashtags.
- A Short must be **under 3:00**: keep every final.mp4 between 150 and 178 s. If it is longer, post TikTok only and tell the owner.
- If the YouTube post fails, keep the TikTok post and tell the owner.

## 9. Log and report
- Append to `topics.md`: `- epNN · YYYY-MM-DD · format · topic · scheduled HH:MM`. Commit and push.
- Send the owner a short message (SendUserMessage): topic, time it will post, and that he can cancel it in Buffer (publish.buffer.com) before then.
- If anything fails, do NOT post. Tell the owner what failed and at which step.
