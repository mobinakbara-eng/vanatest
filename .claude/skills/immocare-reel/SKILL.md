---
name: immocare-reel
description: Edit a raw ImmoCare4U talking-head video (phone clip, German) into a finished vertical reel in the approved house style — tight jump cuts, colour subject on a soft background, kinetic Poppins captions with orange accents, motion-graphic inserts, ElevenLabs music + SFX, 4K and 1080p exports under 25 MB. Use whenever the user sends a video file or a Drive/Dropbox link for ImmoCare / immocare4u.com and wants it edited, or says "make the reel" / "edit like last time".
---

# ImmoCare4U reel: from link to finished video

The user (owner of ImmoCare4U, Berlin; writes in **Persian**, videos are in **German**) wants to send a link and
get the finished reel back **without explaining the style again**. Everything below is already approved.
Reply to the user in Persian.

Everything lives in `immocare-reels/`:

| Path | What |
|---|---|
| `pipeline/setup.sh` | one-time toolchain install (torch CPU, demucs, faster-whisper, rembg, opencv<5, …) |
| `pipeline/prepare.py SOURCE WORK` | download link → source.mp4, voice/music split, word-timed transcript, face track, person masks |
| `plans/*.py` | one plan per video: caption cards, motion-graphic inserts, manual cut fixes |
| `pipeline/build.sh WORK PLAN NAME` | render + audio + export `NAME_4K.mp4` and `NAME_1080.mp4` (both < 25 MB) |
| `pipeline/render.py` | renderer (also `--preview t1,t2,…` → stills for checking) |
| `pipeline/audio.py` | voice clean-up, music bed, SFX placement, loudness |
| `assets/` | Poppins fonts (OFL), logo + platform logos, ElevenLabs music & SFX set |

## Shared editor knowledge (night school 2026-12-07): read before every ImmoCare video

The research behind VANA applies to ImmoCare too. Before editing, read the **"Pre-flight check before every new video"** section in `.claude/skills/vana-reel/SKILL.md` and the relevant sections of `.claude/skills/vana-reel/EDITOR_PLAYBOOK.md` (8–16). The points that matter most for ImmoCare:
- **Facts and law:** re-check KfW/BAFA/GModG numbers and dates; no interest rates or instalments on screen without the §17 PAngV details (CCD2 warning from 20.11.2026 still to confirm); "KI-generiert" on AI-altered realistic images; no newspaper screenshots or KfW logo.
- **Music:** ElevenLabs Music needs a company plan (Scale or higher) for business use; never Instagram's main music library, Suno or Udio.
- **Poppins has no ẞ and no U+202F:** write SS in all caps; join number and unit with U+00A0 ("150.000 €", "40 %").
- **Exports:** also export `1440:2560` with `export25.sh` and recommend that file for upload (Instagram's 2026 advice).
- **Delivery:** add a German post caption (≤ 60-character hook, max 5 hashtags, pinned comment with CTA and Bildnachweis) and list any legal/fact flags.
- **Retention:** hook ≤ 8 words in the first 3 s with motion from frame 1; stay on the face for hook/opinion/CTA; end right after the payoff.

## Workflow

1. **Setup** (once per container, ~4 min): `bash immocare-reels/pipeline/setup.sh`
2. **Prepare**: put WORK in the scratchpad, e.g. `WORK=<scratchpad>/work_<date>`
   `python3 -W ignore immocare-reels/pipeline/prepare.py "<link or file>" $WORK`
   - Drive links need "Anyone with the link". If the download is an HTML page, tell the user to change sharing.
   - Masks take ~1 s/frame on CPU (25 s clip ≈ 12–15 min): run it in the background.
   - It prints the transcript, a **word index** list and "LOUD BUT NOT IN ANY WORD" spans.
3. **Write the plan**: copy `plans/2026-12-01_cafe_einstein.py` to `plans/<date>_<topic>.py` and rewrite
   `CARDS`, `INSERTS`, `MG_TEXT`, `FORCED` from the new word index (rules below). Fix Whisper mistakes in
   the caption *text* (the plan's text is what is shown; indices only give timing).
   Brand spelling is always **ImmoCare4U**.
4. **Preview** before the full render:
   `cd immocare-reels/pipeline && WORK=$WORK PLAN=../plans/<plan>.py python3 -W ignore render.py $WORK/source.mp4 $WORK/prev --preview 1,3,5,...`
   then tile the stills (`ffmpeg -pattern_type glob -i '$WORK/prev/p_*.jpg' -vf scale=240:-1,tile=8x1 sheet.jpg`)
   and look at them: captions readable, nothing covering the face, inserts timed right.
5. **Build**: `./build.sh $WORK ../plans/<plan>.py ImmoCare4U_<topic>` (≈5 min for 20 s).
   Check the contact sheet once more, then send **both** files with SendUserFile (4K for Instagram/TikTok,
   1080p for quick sharing). Every file must be **< 25 MB** (user's upload limit) — build.sh checks it.
6. Commit the new plan file to the repo so the next session has it.

## The approved style (do not change without the user asking)

- **Pacing**: every pause cut (energy + word timing), speech sped up 7 %, a zoom change on every cut
  (zoom cycle 1.0 / 1.38 / 1.15 / 1.55 / 1.05 / 1.3, slight push-in, punch on each cut), max ~1.6 s per shot.
  Repeated words ("sehr, sehr, sehr") get a forced cut + bigger zoom each time (`FORCED`).
- **Look**: the person in **full, slightly boosted colour**; background desaturated and only **mildly**
  blurred (`BG_BLUR = 1.3`; the user said the stronger blur was too much), plus vignette.
- **Captions**: word-by-word pop with blur-in. Small filler words (`s`, Poppins SemiBold white) above one big
  keyword (`B`, Poppins Black white, CAPS). Accent words in **orange #ff8a04 Poppins BlackItalic** (`O`),
  e.g. the "& Vermietern" / "Pflege" / "verwaltung" part. Lower third by default. 1 idea per card,
  2–3 lines max. Do not put captions inside motion-graphic inserts (they are hidden there automatically).
- **Motion-graphic inserts** (full screen, light #f4f4f5 dotted background with orange glow, voice keeps
  playing): 2–4 per 20 s, 0.8–1.5 s each. Available kinds:
  - `logo`: logo wipe-in + orange line + tagline. Use when the company name is said.
  - `rent`: "kurze VERMIETUNGEN" + calendar filling orange + Airbnb/Booking/Expedia/FeWo pills. Use for rentals / bookings.
  - `pin`: map, orange pin drop, label card (`pin_label`, `pin_sub`). Use for a place / "kommt vorbei".
  - `title`: generic big black word + orange italic accent; per insert: `dict(kind="title", start=…, dur=1.2, big="FESTE MIETE", accent="jeden Monat")`.
  New kinds go in `render.py` (`MG` dict). Keep the same palette and fonts.
- **End card** (2 s): light background, colour logo, orange line, immocare4u.com.
- **Audio**: voice cleaned (Demucs vocals → EQ/compressor), music from the **first second**
  (`assets/music/pophouse_123bpm_20s.mp3`, ElevenLabs, loops automatically) ~15 dB under the voice, ducked
  under speech, short drop-out right before the logo boom. SFX from `assets/sfx`: riser + boom on the logo,
  whoosh in/out of each insert, quiet whoosh on cuts, thump on punch-ins, pops on pills, blips on the
  calendar, thud on the pin, tick on big words, ding on the end card. Master −14 LUFS.

## Style 2: "warm cinematic" (`pipeline/render_s2.py`)

Added 2026-12-02 from the user's second sample (dark-red editor showcase). Same timeline, cuts and audio as
style 1; only the picture changes. Render with `render_s2.py` instead of `render.py` (build.sh runs style 1;
for style 2 run render_s2.py → audio.py → export25.sh ×2 by hand). Example plan: `plans/2026-12-02_cafe_einstein_style2.py`.

- **Look**: full warm colour on the whole frame (person boosted), very light background blur (`BG_BLUR = 1.0`),
  bloom on highlights, red-tinted dark vignette, film grain, orange light leaks on every cut,
  white glow on the person in the first 0.4 s.
- **Typography**: `s` Poppins Medium white with glow · `B` **Anton** orange, huge · `O` **Caveat** script white
  with orange glow · `T2` Anton white with orange glow.
- **Card layouts** (`layout=`): `stack` · `arc` (small words curve over the head, follows the face) ·
  `vertical` (big word turned 90° on the left) · `box` (white word on an orange box) · `bbox` (orange
  design-tool selection box with handles around the big word).
- **Per-card extras**: `bw=True` black-and-white moment · `collage=True` face pieces (eyes/mouth) pop in
  white frames on each big word (use for repeated words) · `doodles=[dict(kind="spark"|"exclaim"|"underline", t=word)]`.
- **Inserts**: dark warm background; `logo` in white with a selection box; `rent` and `pin` use **AI images**
  (`BROLL = dict(rent=..., pin=...)`, ElevenLabs gpt-image-2.5 ≈ 190 credits each; it returns 16:9, so crop a
  405×720 vertical slice and upscale with `esr.py` 60/40 blend → `assets/broll/*_9x16.jpg`) with stamped Anton text.
  Torn-paper reveal into `rent`/`pin`, orange flash into `logo`. Dark end card with white logo.

Ask which style the user wants if they don't say; style 1 is the default.

## Swapping the speaker's voice (ElevenLabs voice changer)

Asked for on 2026-12-02: keep his performance but use a stock ElevenLabs voice. Use **speech-to-speech**,
never TTS: it keeps his exact timing and intonation, so the lips stay in sync (measured offset ≤ 10 ms).

1. The MCP connector cannot upload local files, so this uses the REST API through the environment's
   saved key for `api.elevenlabs.io` (header `xi-api-key`; ask with request_credential if missing).
2. Clean the input with ElevenLabs first (much better than Demucs for this):
   `curl -X POST https://api.elevenlabs.io/v1/audio-isolation -F audio=@orig_mono.wav -o isolated.mp3`
3. `curl -X POST "https://api.elevenlabs.io/v1/speech-to-speech/<voice_id>?output_format=mp3_44100_128"
   -F audio=@isolated.wav --form-string model_id=eleven_multilingual_sts_v2 --form-string remove_background_noise=false
   --form-string 'voice_settings={"stability":0.6,"similarity_boost":0.8,"style":0,"use_speaker_boost":true}'`
   (192 kbps output needs the Creator plan.)
4. Copy WORK to a new dir, replace `vocals.wav` with the result (44.1 kHz stereo), keep `keep.json`/`events.json`,
   run `audio.py`, mux with the existing video (no re-render), export25.sh ×2.
- Voice in use: **Leon – Friendly German Creator** (`KJGvwDt0zADAAvDmMQEN`, added to the account as
  "Leon - ImmoCare Reels"). Library voices must be added to the account first (`/v1/voices/add/<owner>/<id>`).
- Words he mumbles stay mumbled in the new voice; check with Whisper and rely on the captions there.
- Never imitate a real, identifiable person's voice without their consent; stock library voices only.

## ElevenLabs

Reuse `assets/music` and `assets/sfx` instead of generating again. The account is pay-as-you-go
(10,000 credits/month; 20 s music ≈ 900 credits ≈ $0.33, one SFX ≈ 17 credits). Estimate (`estimate_only`)
and tell the user before any new generation.

## Pitfalls already solved

- `opencv-python-headless` 5.x has no `CascadeClassifier` → pin `<5`.
- faster-whisper's own decoder fails with new PyAV → pass a numpy array (prepare.py does).
- Whisper may place the **first word** late → timeline.py never cuts before the first voice onset.
  Other mis-timed words: add `KEEP_EXTRA=[(s,e)]` / `CUT_EXTRA=[(s,e)]` (source seconds) to the plan.
- Whisper zero-length words (e.g. the third "sehr") → give an absolute time in the card: `("SEHR", "@15.64")`.
- Text placed behind the head disappears on zoomed shots → keep `behind=True` for wide shots only.
- Objects held in the hand (cup) are outside the person mask → they get the soft background look.
- `spandrel` breaks torchvision → `esr.py` defines Real-ESRGAN (SRVGGNet) itself. A pure AI upscale looks waxy;
  blend 50/50 with Lanczos. The user stopped it as too slow (~7 s/frame); build.sh uses Lanczos + unsharp.
- Sources of any size/fps work: everything is normalised to 30 fps, and the wide shot is the largest 9:16 window.

## Shooting tips to give the user if footage is weak

4K 30 fps (HEVC is fine), face toward the light, no café music near the mic (clip-on mic ideal), phone steady.
Send via Drive/Dropbox link, never via WhatsApp/Telegram (they compress).

## VANA real-footage reels (`immocare-reels/vana/`)

> **For a new VANA video use the `vana-reel` skill** (`.claude/skills/vana-reel/SKILL.md`): the full current workflow with a QC gate after every step. The sections below are the history of how the style got there.

VANA brand: cream #f7f6f2, ink #17202e, teal #065d53, dark blue #063c5d, Ibarra Real Nova + Gabarito, logo in
`assets/brand_vana/`. Scripts are loops: the video starts on the closing question and the end runs into the start.
- `vana_real.py WORK OUT.mp4 [--preview t,...]`: RANGES (source seconds in loop order), SPEED 1.12 (user wanted a faster tempo),
  CUTS for stumbles and fillers, per-window Whisper re-transcription, motion-graphic cards and overlays. ZOOM_FIX per range keeps
  overlays off his head. Check every overlay in the preview against the zoomed shots.
- `vana_real_audio.py WORK OUT.wav`: ElevenLabs audio-isolation on the kept pieces (much better than Demucs; user said the voice
  sounded bad before), EQ/compressor, atempo=SPEED, looped music, SFX, fixed gain to -14 LUFS.
- Feedback 2026-12-04 (v4): no full-screen cards that sit for seconds. Graphics snap in beside him (side cards, overshoot
  slide ~0.2 s), stay ≤1.8 s, snap out; top pills/numbers also leave after ~1.3 s. Check every kept piece for false starts
  ("den Kaufpreis, den Kaufpreis", "Davon sind dreihundert… Davon sind 350"): re-transcribe windows with
  `initial_prompt="Ähm, äh."`, `vad_filter=False`, and cut long "words" (>1 s) that hide repeats. Where he looks down at his
  notes, never show him: blurred frame + cream wash behind quick full-screen number swaps (`FS` in vana_real.py).
- vana_real_audio.py reuses already-isolated pieces (`iso_pieces.json`) and only sends new pieces to ElevenLabs.

## Style 3 "text behind the speaker" (`immocare-reels/vana/vana_s3.py`), current VANA default (2026-12-04)

From the user's third reference (editor before/after showcase). The user said the zoomed edit showed too little of the
picture and asked for this look:
- **Static camera**: the full wide frame, no zoom, no punch-ins, no camera moves. Only the graphics move.
- Every phrase is a kinetic headline: small words (Gabarito Bold, ink) word-by-word with blur-in above, one huge word or
  number (Ibarra Real Nova Bold, teal for numbers, ink/teal/dark blue cycling) whose lower edge runs **behind his head**
  (person mask layer on top). It scales down from 1.35 with blur, keeps drifting slowly, and blurs out.
- Number cards travel across: fast in from one side, a slow hold beside him, then they accelerate **behind him** and out
  the other side, with motion blur and a slight tilt.
- Masks: `vana_masks.py WORK` → `out_masks.npy` (rembg u2net_human_seg at 360×644 for every output frame, ~0.4 s/frame).
- Order: `vana_real.py` (edit, events) → `vana_masks.py` → `vana_s3.py WORK video.mp4` → `vana_real_audio.py` → export25.sh ×2.

## Style 3b with Remotion: current VANA default (2026-12-04, v7)

User feedback on v5: "not all text behind him, only the main keywords; much of the time icons and stats instead of
text, so it isn't boring". The user approved building it with Remotion and Lucide.
- Only about 9 keywords go big behind him (numbers, BERLIN, UMBAU, GEWINN, VANA logo, WARUM). Every other phrase is an
  icon or stat moment: Lucide line icons drawn stroke by stroke in white 3D-tilted cards, counters, energy scale, floor
  plan, coin stack, a house filling with colour, ✓/✗, people queue and magnifier passing behind him.
- Pipeline: `vana_real.py` (edit) → `vana_masks.py` → `vana_plate.py WORK RMX` (plate.mp4 + matte.mp4 + data.json with all
  moment times) → `rmx_build.sh WORK RMX NAME` (Remotion back/front PNG sequences → ffmpeg: plate + back + person
  (alphamerge matte) + front → audio → 2× export). `LAYERS=back` re-renders one layer only. Stills: `remotion/still.sh
  still build front out/x.png --frame=N`, then `rmx_preview.py`.
- Setup: `cd remotion && npm install --ignore-scripts`; copy fonts and logo into `public/`. **Security** (user rule):
  review packages before running them; render via `still.sh` = `env -i` (no tokens) + no network + the pre-installed
  headless shell. Remotion licence: free for companies with up to 3 people.
- Big words: caps size 1200/len chars, other words 1650/len, max 290 px; the drift is capped so they never leave the frame.

## v8 feedback: camera + face safety (2026-12-04), now part of the VANA default
User: "graphics land on his face a lot / the camera must move relative to the text".
- After `vana_plate.py` (data.json), run `vana_cam.py WORK RMX`. It does three things:
  - Takes a head box per frame from `out_masks.npy`.
  - Builds a virtual camera (`camera.json`): zoom 1.07–1.25, slow drift plus a 0.085 push-in on every keyword, and a sideways pan away from the active card.
  - Moves every front card or icon (`m.x`/`m.y`) and the small headline line (`smallY`) so that, after the camera and parallax transform, it never overlaps his face during its whole on-screen time.
- Motion.tsx front components always read `m.x ?? default` / `m.y ?? default`; never hard-code a position again.
- Render the Remotion layers as before, then run `vana_final.py WORK RMX video_cam.mp4` (it replaces the ffmpeg composite):
  - world = plate + back + person → camera transform;
  - front layer → parallax 0.35 of the camera, so text and cards move relative to the picture.
- Then export with export25 using `mix_rmx.wav`. The audio is unchanged because the camera does not change timing.
- PNG sequences start at `element-0000`.

## v9 feedback: graphics must move (2026-12-04), now part of the VANA default
User: "the images come and stay; they should come and leave fast, they're too plain, they need more motion, like the reference".
Reference analysis (`ref3/ref.mp4`):
- Elements fly in from the edge on an arc, with motion blur and a trail.
- While on screen they keep drifting, rotating and slowly zooming.
- They leave with a whip.
- Keywords land with glitch pixel squares and a glow.
- Cards are layered and tilted.
Implemented in `Motion.tsx`:
- `pose()` + `Pop`: a spring fly-in from the nearest edge (centre elements fly vertically), 2 ghost copies plus a blur proportional to speed, and a landing burst (ring + 8 pixel squares).
- Drift and rotation for the whole time on screen; the whip exit lasts 0.22 s.
- `Card`: white border plus a rotated teal backing card. Tiles with an `accent` become dark teal or blue cards with white content.
- Keywords: 18 flickering brand-colour pixels for 0.5 s, a teal glow, a sideways slide, and an exit that whips up with a vertical stretch.
`vana_cam.py`:
- HOLD = 1.5 s maximum per element (except houses, cross, card40).
- Sharper zoom punch on every keyword (rise 0.12 s, +0.11).
`vana_final.py`:
- Sub-frame motion blur when the camera moves fast.
Next idea if they still look "too plain": real photo stickers (Berlin buildings, renovation) like the reference; this needs image generation (costs ElevenLabs credits), so ask first.

## Style 4 (v10, 2026-12-04): "reference 2" caption style, now the VANA default
User sent a second reference (a dental reel, "BENI MEDIA" style) and asked: "learn the camera, how motion and text come in, the smoothness, and make it like that". Frame-by-frame analysis:
- **Camera:** the framing changes on almost every line, alternating close-up (head and chest) and medium. The change is a fast eased zoom of about 0.2 s with motion blur, followed by a slow push-in inside each shot. White exposure flashes mark section changes.
- **Text:** word-by-word captions on the chest, never on the face. Each word eases in (blur 12→0, small slide, scale 1.12→1) with no spring or bounce. Small light words mix with one big key word that sits in a coloured box (wipe), in a glow box, or in big serif with a shimmer. Sometimes a light streak runs under the line. The line exits with blur upward.
- **Scenes:** the video shrinks into a rounded card that flies up, on a light background. A thick coloured ribbon sweeps across. A wavy badge draws itself on around the key text.
Pipeline:
- `v10_dump.py WORK` writes word timings to `v10_words.json`.
- `vana_v10.py WORK RMX`:
  - hand-made line breaks (`LINES`: first token, last token, key tokens);
  - shots at line starts at least 1.7 s apart;
  - frames: medium z 1.9 / close z 2.4 for this wide, seated source;
  - caption y = below the chin over the whole line;
  - outputs `camera10.json` and `caps.json`.
- Remotion composition `caps` (`Caps.tsx`): screen-space captions plus the two full-screen scenes (bank: ribbon and rate counter; KfW: wavy badge and 150.000 € counter).
- `vana_final10.py`:
  - plate → camera, with sub-frame motion blur, an unsharp mask on close-ups, and a slightly warmer and darker background so white text reads;
  - white flashes;
  - the card transition, which freezes an eye-contact frame 0.3 s before the scene because he looks at his notes there;
  - the caption layer on top.
- Events: whoosh on every shot change and the scene in/out; tick on every key word.
Preview stills: `v10_prev.py WORK RMX frames` (needs `out/c_N.png`). The source is 1072 px wide, so a zoom of 2.4 is about the useful limit.
Plugins found for the user (not installed yet; needs the user's click): Remotion (official), IT Reelsmaker, Motion Reel. Review their code before running it (user's security rule).

## v11 feedback (2026-12-04): "much better", with these rules now part of style 4
- Captions sit LOW, around his hands: y = chin + 330 (clamped 980–1420), never at face or chin height.
- No video-shrinks-into-card transition (it was too slow). Cut straight to the full-screen motion graphic; its text arrives within 0.1 s.
- Head tracking per frame, smoothed only inside each jump-cut piece (never across a cut). Otherwise the camera slides between the standing and sitting shots, smears, and cuts the head off.
- Motion blur is for zooms only (|dz|), not for head-tracking pans.
- 3–4 emojis (Noto Color Emoji, `public/NotoColorEmoji.ttf`) pop up beside his head on their word and sit behind him: composition `emoji`, composited under the camera-warped matte. Each lasts about 1 s, with an overshoot pop, a wiggle and a blur exit. Used here: 🏙️ Berlin, 🔨 Umbau, 💰 Gewinn, 💬 Kommentare.
- The caption line before a full-screen scene ends 0.17 s early, so it never shows on top of the scene.
- v12: the user found Noto emojis "too old-fashioned". Use **Microsoft Fluent Emoji 3D** PNGs (MIT) instead: `immocare-reels/assets/fluent_emoji_3d/` (see its README for where to get more). They render through `<Img>` with a squash-and-stretch pop, a soft white glow behind, and a drop shadow.

## v13 — photo stickers instead of emojis (VANA)
The user rejected emojis twice (Noto = old-fashioned, Fluent 3D = "not our style"). Use **generated editorial photos** in the brand palette instead:
- ElevenLabs `gpt-image-2.5-sunburst`, 2 variations per subject, pick the best; prompt pattern in `immocare-reels/assets/vana_photos/README.md`.
- Crop to portrait around the subject, put in `rmx/public/photos/`, list in `EMO` of `vana_v10.py` (token index, path, side).
- `Emo` in Caps.tsx = rounded photo card with cream border and soft shadow, tilted, 0.32 s blur-in, ~1.25 s hold with slow zoom, 0.2 s fly-up out; composited behind the person (under the matte).
- Download note: signed ElevenLabs URLs only work with the full query string (incl. response-content-disposition).

## v14 — real stock photos (Pexels) instead of generated ones
User rejected AI-generated stickers too. Use real photos from Pexels (free license), always deliver a credit list for the post comment. Card style: almost straight (±2.5°), 4px cream border, radius 26, 380x484. Workflow + credits in `immocare-reels/assets/vana_photos/README.md`.

## v15 — HD matte + Lottie tiles
- Person matte: `vana/vana_matte_hd.py` = Robust Video Matting ONNX (rvm_mobilenetv3_fp32.onnx, GitHub release v1.0.0, sha256 88d45312…2828) at full 1080x1920, recurrent state reset at every jump cut, ~0.25 s/frame on 4 CPUs -> WORK/matte_hd.mp4 (compositor uses it when present). Much cleaner hair than rembg 360p.
- Lottie: `@remotion/lottie@4.0.548` + `lottie-web@5.12.2` (installed with --ignore-scripts). Cream tile 330px, same in/out as photo cards; playbackRate to fit the line; `hold` truncates op. See assets/lottie/README.md.

## v16 — marker highlights + custom number motion
- Key-word "box"/"glow" pills looked old: replaced by a hand-drawn marker swipe (`Marker` in Caps.tsx: ragged brush path, -2° tilt, turbulence-displaced edges, dry-brush streaks, clip-reveal left→right). Teal or dark blue, cream text.
- A caption line can be swapped for a custom motion at the caption spot (`special` in vana_v10.py). "3–6 Monate" = month track 1..6, marker band sweeps 3→6, counter "3 → 3–6" in Ibarra + "Monate" on its word.
