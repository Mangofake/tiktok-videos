# Animalario: how to make and schedule one episode

A Spanish-language TikTok channel **Animalario** ("Datos del reino animal"): short animated animal-fact videos,
1080×1920, 25–40 s, narrated by the ElevenLabs voice "Antonio – Confident Conversational Latino".
The channel owner reads English; write your messages to them in English. Everything on screen and in the caption is in Spanish.

## 0. Set up (fresh session)
1. Attach this repo with push access (add_repo Mangofake/tiktok-videos, access "push"), clone it, `git checkout videos`.
2. `pip install --break-system-packages -q cairocffi` if `python3 -c "import cairocffi"` fails. Fonts used: Poppins.

## 1. Pick the topic
- Read `topics.md`. Never repeat an animal + angle already listed.
- Rotate formats: **Top 3/Top 5** · **¿Sabías que…?** (one surprising fact, 20–30 s) · **Habilidades raras** · **Mitos vs. realidad** · **Comparaciones** (real measured data only, no made-up fights).
- Look up every number and claim with WebSearch before writing it. Settled, well-sourced facts only; round honestly
  ("más de 380 km/h"). No medical, dangerous, gory or political topics.

## 2. Write `episodes/epNN/script.json` (NN = next number)
Format: see `episodes/ep01/script.json` and the docstring of `pipeline/timeline.py`.
- First sentence is the hook (a surprising claim or question). 4–6 scenes, each named (e.g. `hook`, `pulpo`, `outro`).
- Each sentence = a list of caption chunks `[caption, spoken]`, 1–4 words per caption. `*word` bold, `!word` bold + gold box (1 per scene max).
- Spoken text: numbers as words ("ochenta y ocho"); caption: digits ("*88").
- Last scene `outro`: a question to drive comments + "Sígueme para más datos." (never promise a "parte 2").

## 3. Voice (ElevenLabs)
1. `python3 pipeline/timeline.py episodes/epNN --tts-text` gives the text.
2. `account_get_usage`: if `character_limit - character_count` < text length + 200, skip to the fallback (step 3.5).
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
- New animals: draw them with cairo in the same flat-vector style (gradient body, lighter belly, simple shapes, small eye
  highlight, soft glow behind), side view, with a little motion (walk/run cycle, breathing, swimming, flapping).
- Layout (1080×1920): captions are drawn automatically at y≈360; keep the main visual between y≈450 and y≈1250;
  label at y=1340; footer at 1470; keep the bottom 400 px empty (TikTok UI covers it).
- Outro scene: `lambda ctx, t, T, st: scene_outro(ctx, t, T, st["bg"])`.

## 6. Check, render
1. `python3 pipeline/run.py episodes/epNN stills <3-4 busiest global times>` and LOOK at the PNGs (Read tool):
   nothing overlapping, animals recognizable, text readable. Fix and repeat.
2. `python3 pipeline/run.py episodes/epNN render` → `final.mp4` (≈1 min). Look at 2–3 frames from it with ffmpeg.

## 7. Publish the file
`git add episodes/epNN/{script.json,scenes.py,timeline.json,final.mp4}`; commit ("Add episode NN: <topic>"); `git push origin videos`.
Video URL: `https://raw.githubusercontent.com/Mangofake/tiktok-videos/videos/episodes/epNN/final.mp4`

## 8. Schedule on TikTok (Buffer)
- Organization and TikTok channel IDs: given in the scheduled task's instructions (not stored here).
- `upload_asset` with the URL above → asset id (wait with `list_assets` if "processing").
- `create_post`: channelId above, schedulingType `automatic`, mode `customScheduled`, `dueAt` = the slot this run is for
  (10:00 or 16:00 America/Los_Angeles today; take the UTC offset from `get_account` currentTime), assets `[{video:{id}}]`,
  metadata `{"tiktok": {"isAiGenerated": false}}` (the owner's choice; the videos are cartoons, not realistic scenes).
- Caption (Spanish): hook line + emoji + question for comments, then 5–8 hashtags (#animales #datoscuriosos #sabiasque #naturaleza + topic tags + #fyp).
- If the slot time has already passed (the run was delayed), schedule it for the next 10:00 or 16:00 slot instead and tell the owner.

## 9. Log and report
- Append to `topics.md`: `- epNN · YYYY-MM-DD · format · topic · scheduled HH:MM`. Commit and push.
- Send the owner a short message (SendUserMessage): topic, time it will post, and that he can cancel it in Buffer (publish.buffer.com) before then.
- If anything fails, do NOT post. Tell the owner what failed and at which step.
