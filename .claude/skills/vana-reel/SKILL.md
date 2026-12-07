---
name: vana-reel
description: Edit a raw VANA talking-head recording (German, Berlin real estate / renovation / financing) into the approved VANA reel (style 4, v16) — best takes in loop order, shot-based virtual camera, HD person matte, word-by-word captions low on the chest with marker highlights, real Pexels photo cards and brand-recoloured Lottie tiles behind the speaker, custom number motion, ElevenLabs-isolated voice, music + SFX, 4K and 1080p exports under 25 MB — with a QC gate after every step. Use whenever the user sends a video file or a Drive/Dropbox link for VANA, says "next VANA video", "same as last time", or sends a new VANA script (e.g. the heating-law video).
---

# VANA reel: from link to finished video, with a check after every step

The user writes in **Persian**, so always reply in Persian. The videos are in **German**. The user wants to send a link and get the finished reel back without explaining the style again. Everything here was approved on 2026-12-05 (v16: "عالی شد").

**The rule of this skill:** after every step, run its gate in `vana_qc.py`, read the PASS / WARN / FAIL lines, **and open the contact sheet** at `WORK/qc/<gate>.jpg` with Read.
- Fix every **FAIL** before going on.
- A **WARN** means: look at the sheet, decide, and write one line on why it is acceptable.
- Never send a video while a gate shows FAIL.
- The gates were calibrated so that the approved v16 passes. If a new video fails, the video is the problem, not the threshold.

**Think like an experienced editor:** read `EDITOR_PLAYBOOK.md` (in this folder) before step 2 and again before step 5. It holds the hook, pacing, J/L cut, numbers-on-screen and sound-design rules, and the `pacing` gate checks the measurable ones.

Other places to look:
- `immocare-reels/assets/SOURCES.md`: where to find photos, Lottie animations and other motion, what was approved and what was rejected. Read it before searching, so you do not search from scratch.
- The ImmoCare4U (orange, Poppins) reels use the separate skill `immocare-reel`.

## Pre-flight check before every new video (night school 2026-12-07, do not skip)

The full research is in `EDITOR_PLAYBOOK.md` sections 8–16 and `research_notes/Night school round 1–9/`. Read the playbook sections named below at the step where they apply. These are the points that caught real problems:

**Facts and law in the script (check while reading `transcript.txt`, step 2)**
- Facts go stale fast. Re-check every number against a current source before rendering: KfW 261 Tilgungszuschuss is **10 % (EH 40 EE) / 5 % (EH 55 EE) since 21.07.2026**, "40 %" only with stacked bonuses; 150.000 € per Wohneinheit is still right. GModG replaced the GEG heating rule (65 % rule gone, Bio-Treppe 10 % from 2029 → 60 % from 2040). Rates ~4,3 % (Nov 2026). Playbook section 10 and 13.
- **Credit advertising:** any interest rate, monthly instalment or loan figure on screen triggers the full §17 PAngV details; from 20.11.2026 CCD2 may require "Achtung! Kreditaufnahme kostet Geld". Flag such lines to the user and ask before showing rates. Never write "BaFin-reguliert". Section 9 and 15.
- AI-generated or AI-altered realistic images need "KI-generiert" (AI Act Art. 50). No newspaper screenshots, no KfW logo; re-typeset facts with a source line ("Quelle: …, Stand MM/JJJJ", held ≥ 2–3 s).
- Company posts about own services need no "Werbung" label; paid partner posts do.

**Music**
- ElevenLabs Music: Free/Starter/Creator/Pro are "individual use only"; a company needs Scale or higher. Ask the user which plan before generating new music. Never Instagram's main music library, never Suno/Udio. Safe library: Epidemic Sound Pro. Section 14.

**Type and on-screen text (step 5)**
- German formats: "150.000 €", "40 %", "120 m²", "4–4,5 %" (en dash), number and unit joined with U+00A0. **Never U+202F** (missing in Ibarra Real Nova and Poppins). In all caps write **SS**, not ẞ (Ibarra/Poppins lack it; Gabarito has it).
- Never hyphenate a caption across lines; long compounds go on their own line and shrink. One key word per line, hero moments 2–3 per video. Section 11.
- Captions stay on screen ≥ 0.5 s per line, numbers ≥ 1.4 s, counters with expo-out easing.

**Edit and retention (steps 2 and 5)**
- Hook: frame 1 already moving and speaking, ≤ 8 words / ≤ 3 s, picture and words say the same thing. Loop end into start.
- Pace = new information per second, not cut speed. Remove anything repeated (framing, SFX, graphic). Stay on the face for hook, opinion, emotion and CTA; cut away only on concrete words for 2–4 s. One deliberate held beat or music dip on the key line. End right after the payoff.
- Punch-ins ×1.15–1.25 between shots; padding 0.06 s before / 0.15 s after words (`VANA_PAD_AFTER`), merge slivers < 0.15 s.

**Recording brief**
- When the user plans a new shoot, offer the presenter brief (playbook section 12): one sentence per take, 1–2 s silence around it, 2–3 repeats, snap after a mistake, eyes in the lens, 4K 30 fps with shutter 1/50, locked WB/exposure, window light at 45°, clip-on mic.

**After posting**
- Offer the analytics routine (section 11): compare each reel with the median of the last 10, change one variable at a time, adopt only after 3+ tests agree. Variants must differ in real frames.

**Ideas**
- For "what should the next video be": `research_notes/Night school round 6/berlin_question_bank.md` (30 ranked Berlin topics with German hooks; re-check dates).

## Brand and output

- **VANA colours:** cream #f7f6f2, ink #17202e, teal #065d53, dark blue #063c5d.
- **Fonts:** Ibarra Real Nova (big serif numbers) and Gabarito (captions), both in `assets/fonts/`. The logo is in `assets/brand_vana/`.
- **Exports:** `NAME_4K.mp4` (2160×3840) and `NAME_1080.mp4`, **each under 25 MB** (the user's upload limit). Send both with SendUserFile.
- **Credits:** with every delivery, send the photo credits as `Name – pexels.com/photo/{id}`, ready to paste into the post comment.
- Scripts are **loops**: the video starts on the closing question, and the end runs into the start.

## Security (the user's standing rule: «اول کل کدشو برسی کن»)

- Review every downloaded package, script or animation before using it.
- Install npm packages only with `npm install --ignore-scripts`.
- Render only through `remotion/still.sh`. It runs with `env -i`, so the renderer has no tokens and no network.
- Put every download in its own new folder in the scratchpad, run `file` on it, and read it with `python3 -I`.
- Lottie files: delete every expression (`"x": "<string>"`), skip animations that had expressions or embedded images, and extract zips with path checks.
- Check the RVM model's sha256 (below) before loading it.
- Never ask the user for passwords or API keys. Credentials come through the proxy or the environment's secret form.

## Files

The scripts live in `immocare-reels/vana/`; `pipeline/` is shared with ImmoCare.

| Step | Script | Writes |
|---|---|---|
| prepare | `../pipeline/prepare.py LINK WORK` | source.mp4, orig.wav, vocals.wav, words.json, transcript.txt, faces.json |
| edit | `vana_edit.py WORK videos/<video>.py` (**one config file per video**: LANG, RANGES, CUTS, KEEP, INSERT, FIX, KEY, FS, plus the vana_v10 values) | vana_pieces_list.json, v10_words.json, vana_real_events.json |
| masks | `vana_masks.py WORK` | out_masks.npy (360×644, used for head tracking) |
| plate | `vana_edit.py WORK videos/<video>.py --plate RMX` | plate.mp4, matte.mp4 |
| HD matte | `vana_matte_hd.py WORK rvm.onnx` | matte_hd.mp4 (the compositor prefers it) |
| camera + captions | `vana_v10.py WORK RMX videos/<video>.py` (LINES, NICE, SPECIAL, EMO, LOT, FLASH_LINES, FRAMES from the config) | camera10.json, RMX/public/caps.json |
| layers | Remotion `caps` + `emoji` compositions (`remotion/src/Caps.tsx`; full-screen scenes `Fs` are **per-video**) | RMX/out/seq_caps, seq_emoji |
| composite | `vana_final10.py WORK RMX video.mp4` | video.mp4 (no audio) |
| SFX cues | `vana_events.py WORK RMX` | vana_real_events.json (whoosh, ticks) |
| audio | `vana_real_audio.py WORK mix.wav` | mix.wav (voice isolation, EQ, music, SFX, −14 LUFS) |
| export | `../pipeline/export25.sh video.mp4 mix.wav OUT.mp4 2160:3840` (and `1080:1920`) | the 2 deliverables |
| QC | `vana_qc.py <gate> ...` | report + WORK/qc/<gate>.jpg |

Other tools:
- `lottie_brand.py RMX`: recolour Lottie animations to the palette.
- `v10_prev.py WORK RMX f1,f2`: preview stills with the camera applied.
- `rmx_setup.sh RMX`: fresh Remotion project.

## Workflow

Set these first:

```bash
V=/home/user/vanatest/immocare-reels/vana
S=<scratchpad>
WORK=$S/work_<topic>
RMX=$S/rmx
```

### 0. Setup (fresh container, about 5 minutes)

1. Run `bash immocare-reels/pipeline/setup.sh` (Python toolchain), and `pip install onnxruntime` if it is missing.
2. Run `bash $V/rmx_setup.sh $RMX`. It copies `src`, fonts, photos, logo and `still.sh`, then runs `npm install --ignore-scripts`. Remotion 4.0.548, @remotion/lottie 4.0.548, lottie-web 5.12.2.
3. Download the RVM model into its own folder:
   ```bash
   mkdir -p $S/models
   curl -L -o $S/models/rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
   sha256sum $S/models/rvm.onnx   # must be 88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828
   ```
4. The ElevenLabs key is injected by the proxy, which audio isolation needs. If it is missing, use `request_credential` for api.elevenlabs.io.

### 1. Prepare

Run:

```bash
python3 -W ignore immocare-reels/pipeline/prepare.py "<link>" $WORK
```

- Drive links need "Anyone with the link". If the download is an HTML page, ask the user to change the sharing setting.

**▶ Gate `source`:** `python3 $V/vana_qc.py source $WORK`
- Checks: a video stream exists (an HTML file means the Drive link is not public), vertical or horizontal, short side ≥ 1080, an audio stream, more than 20 transcribed words, and clipping in the recording.
- v16 had a WARN for 1072 px wide. That is fine, but then zoom must stay ≤ 2.4.
- If no video, no audio or no words, tell the user before going on. A clipped recording cannot be repaired; warn the user.

### 2. Edit (choose the takes)

**Check the language first.** The heating-law video (2026-12-05) was in **English**. Whisper forced to German "translated" it into nonsense ("Ölheizungsgesetz"). Listen to the first sentence, or run Whisper without `language`, and set `LANG` in the config. Captions use the spoken language.

**Transcribe with `large-v3`.** Use `vad_filter=False` and `condition_on_previous_text=False`, and transcribe doubtful windows of 2–4 s on their own. Medium mis-timed whole sentences, and large-v3 over the full file still merges restarts ("Since July 20… since July 29th"). A word that lasts more than 1 s almost always hides a restart or a pause: transcribe that window alone.

Start from `vana/videos/heizung_2026-12.py` as the template:
- `RANGES`: one per sentence, best take, in loop order.
- `CUTS`: fillers and stutters.
- `KEEP`: quiet words that the −40 dB silence trim would eat (the soft "in" of "it's in").
- `INSERT`: words Whisper dropped, as (range, source second, text), so they still show in the captions.
- `FIX`: spelling fixes. They match the word with or without punctuation.

The silence trim only removes gaps that stay ≥ 0.10 s after the margins. Removing 0.04 s inside a phrase smears words ("in gas" → "India").

Look at the energy curve (librosa RMS) at every range boundary: a short burst right at the start of a range is usually the tail of the abandoned take ("from…").

The steps below written for the old `vana_real.py` chain apply to the Leerstand video only. New videos use `vana_edit.py`.

- Read `transcript.txt` completely. The user records many takes. Pick the **best take of each sentence**, in script order, and put the closing question first (loop).
- Copy the current `vana_real.py` and rewrite `RANGES` (source seconds, in final order), `CUTS` (fillers and stumbles) and `FIX` (Whisper spelling: KfW, VANA, Tilgungszuschuss, number formats). Keep `SPEED = 1.12`.
- Re-transcribe doubtful windows with `initial_prompt="Ähm, äh."` and `vad_filter=False`. Cut any "word" longer than 1 s, because it hides a repeat ("den Kaufpreis, den Kaufpreis").
- Where he looks down at his notes, use a full-screen scene (FS) instead of showing him.
- Then run `python3 $V/vana_real.py $WORK x.mp4 --preview 1` (it writes the events and pieces) and `python3 $V/v10_dump.py $WORK`.

**▶ Gate `edit`:** `python3 $V/vana_qc.py edit $WORK`
- It prints the final transcript. **Read it aloud in your head:** every sentence must be complete, nothing doubled, and the loop must make sense.
- Repeated n-grams (false starts) are a FAIL.
- Gaps over 1.1 s and pieces under 0.15 s are WARN; check them.

### 3. Voice (do it early: if the voice is bad, everything else is wasted)

- `vana_real_audio.py` needs the events file. Run `python3 $V/vana_events.py $WORK $RMX` once caps.json exists; for an early voice check you may run the audio with the events from step 2.
- ElevenLabs audio isolation runs only on new pieces; `iso_pieces.json` is reused.

**▶ Gate `voice`:** `python3 $V/vana_qc.py voice $WORK $WORK/mix.wav`
- Speech-to-noise ≥ 18 dB is PASS (v16: 24).
- Level spread between pieces must be < 12 dB.
- Music + SFX bed must sit −20 to −6 dB under the voice (v16: −9).
- Loudness −14 ± 1 LUFS, true peak ≤ −0.5 dBTP, sibilance ratio < 0.35 (otherwise add a de-esser).
- **Also listen**: transcribe `voice_final.wav` with large-v3 (whole file, then 3–4 s windows wherever it reads oddly) and compare it with the script. This caught smeared micro-cuts and a hidden "Next, next year" stutter that no number shows.
- If the bed measures above −6 dB, the cause is usually SFX, not music. With many shot changes, `vana_events.py` sets `sfx_db = -3`, and ticks are thinned (≥ 0.9 s apart, none next to a whoosh).

### 4. Masks, plate and HD matte (long; run in the background)

```bash
python3 $V/vana_masks.py $WORK
python3 $V/vana_plate.py $WORK $RMX
python3 $V/vana_matte_hd.py $WORK $S/models/rvm.onnx
```

- The HD matte takes about 0.25 s per frame, and its recurrent state resets at every jump cut.

**▶ Gate `matte`:** `python3 $V/vana_qc.py matte $WORK`
- Frames where the person is (almost) missing outside the FS scenes are FAIL; more than 5 flicker jumps inside pieces is a WARN.
- On the sheet: hair and hands must be clean, with no halo.

### 5. Camera and captions

Edit `vana_v10.py`:
- **`LINES`** = (first token, last token, key tokens): 2–5 words per line, broken at meaning.
  - Key words are numbers, places, and the one word that carries the sentence. They get the marker swipe.
- **`EMO`** = (token, photo, side): 3–4 real photos, about 1.25 s each, on nouns that can be pictured.
  - Look in `assets/vana_photos/` first, then Pexels (see SOURCES.md).
- **`LOT`** = (token, name, side, rate, hold): at most 2–3 Lottie tiles, minimal line style only.
- **`lines[i]["special"] = "months"`**: a custom number motion instead of the caption.
  - Use one per video for the strongest number. Copy `Months` in Caps.tsx for new numbers (price, m², %, years).
- **Full-screen scenes**: edit `Fs` in Caps.tsx (ribbon, counters, wavy badge) for the new script's numbers.

Then run `python3 $V/vana_v10.py $WORK $RMX`.

**▶ Gate `camera`:** `python3 $V/vana_qc.py camera $WORK`
- The head top must sit at 5–30 % of the frame height (never cut off), and zoom must stay ≤ 2.65 (sharpness).
- The head cut by the frame edge is a FAIL; head off-centre is a WARN.
- On the sheet: shots alternate close and medium (the gate does not check this, so you must).

**▶ Gate `pacing`:** `python3 $V/vana_qc.py pacing $WORK $RMX`
- Checks:
  - something on screen changes at least every 2 s (over 3 s is a FAIL);
  - the first key word or graphic appears by 1.0 s;
  - every spoken number is on screen (numbers inside a full-screen scene count);
  - the hook line has at most 8 words in at most 3 s;
  - every shot change is a clear punch-in (×1.05–1.35; aim for ×1.15–1.25);
  - every caption line stays at least 0.5 s;
  - number motions last at least 1.4 s, so the final value can be read.
- It also prints the speech rate and the **compliance reminder**. Before delivery, ask the user about the "Werbung" label if the post is paid or with a partner, and about the GEG §87 energy data if it is a listing reel.
- Approved Leerstand v17 passes every check: one visual event every 0.39 s, and the longest gap is 1.7 s.
- The `layers`, `voice`, `grade` and `export` gates gained research checks on 2026-12-06: 60 px side margin, low rumble, brightness jump across a cut, and bitrate (INFO only). See EDITOR_PLAYBOOK.md, rules marked (R).

### 6. Render the motion layers

Run the commands from `$RMX`:

```bash
./still.sh bundle src/index.ts --out-dir build
for L in caps emoji; do
  ./still.sh render build $L out/seq_$L --sequence --image-format=png --concurrency=3
done
```

- To check single frames: `./still.sh still build caps out/x.png --frame=N`.

**▶ Gate `layers`:** `python3 $V/vana_qc.py layers $WORK $RMX`
- **Text on the face:** caption pixels inside the face box, after the camera transform, are a FAIL. Move the line lower; captions sit at about chin + 330, near his hands.
- **Numbers or words cut off at the frame edge:** a FAIL. Shorten the line or make the font smaller.
- **Instagram UI zone** (bottom 260 px, right column): only spans ≥ 0.2 s warn.
- On the sheet, check every line and every photo or Lottie tile: readable, on brand, not covering the face.

### 7. Composite

Run `python3 $V/vana_final10.py $WORK $RMX $WORK/video.mp4`.

**▶ Gate `grade`:** `python3 $V/vana_qc.py grade $WORK $WORK/video.mp4`
- Face lightness L* 45–75, spread < 18 (v16: 21, WARN, accepted).
- Saturation 18–50 %, blown highlights < 3 %.
- On the sheet: skin natural and warm, white text readable on the background, no dark or flat shots.
- If the source is dim, lift it in `vana_final10.py` (gamma or curves on the plate), not in the export.
- **Ghosting:** the gate now measures every frame's sharpness against its neighbours, excluding zooms and flashes. Smeared frames are a FAIL. They came from motion blur triggered by the head jump at jump cuts; `camera_frame` now blurs zooms only and never across a piece start.

### 8. SFX and final mix

```bash
python3 $V/vana_events.py $WORK $RMX
python3 $V/vana_real_audio.py $WORK $WORK/mix.wav
```

- Whoosh on every shot cut (cut − 0.05) and into the FS scene, a softer whoosh out, and a tick on every key word.

**▶ Gate `sfx`:** `python3 $V/vana_qc.py sfx $WORK $RMX`
- A shot change without a whoosh is a FAIL; a key word without a tick is a WARN.
- Two equal SFX closer than 0.08 s (pile-up) are a WARN; any SFX outside the video is a FAIL; the closing ding must be within 4 s of the end.
- Listen to 2–3 spots in the mix around the full-screen scene: the whoosh must not hide a word.
- Re-run the `voice` gate after this, because the mix changed.

### 9. Export

```bash
bash immocare-reels/pipeline/export25.sh $WORK/video.mp4 $WORK/mix.wav $WORK/VANA_<Topic>_vN_4K.mp4 2160:3840
bash immocare-reels/pipeline/export25.sh $WORK/video.mp4 $WORK/mix.wav $WORK/VANA_<Topic>_vN_1080.mp4 1080:1920
```

bash immocare-reels/pipeline/export25.sh $WORK/video.mp4 $WORK/mix.wav $WORK/VANA_<Topic>_vN_1440.mp4 1440:2560
```

- Run the three exports in the background, one after another; they take several minutes.
- **1440p is the recommended upload** (Instagram creators blog 2026: export Reels at 1440×2560; with the 25 MB cap, 4K gets too little bitrate per pixel). Say so in the delivery message.

**▶ Gate `export`:** `python3 $V/vana_qc.py export $WORK/mix.wav $WORK/VANA_*_vN_*.mp4`
- Each file under 25 MB, 4K and 1080p delivered (1440p missing = WARN), audio present, duration within 0.15 s of the mix, 30 fps.
- **Listen check:** cut 3 × 3 s from the 1080p file and transcribe them with faster-whisper (pass the audio as a numpy array via soundfile; passing a file path fails with the installed PyAV). The words must match the transcript.

### 10. Deliver

1. Send the three files with SendUserFile (4K, 1440p, 1080p).
2. In Persian, write 3–5 lines on what changed, followed by the **photo credit list** for the comment (credits for the default photos are in `assets/SOURCES.md`).
3. Also give a ready-to-paste **German post caption** (EDITOR_PLAYBOOK section 13): hook ≤ 60 characters with the keyword in the first words, 300–800 characters, max 5 German hashtags, 0–3 emojis as bullets only, "du", and a pinned comment with CTA keyword + "Bildnachweis".
4. List any **legal/fact flags** from the pre-flight check (below) that the user must decide before posting.
5. Commit the per-video scripts (vana_real.py, vana_v10.py, Caps.tsx) and any new photos or Lottie files to the repo.
6. If the user gives new feedback, add it to "Approved style" below.

### 11. Optional: swap the speaker's voice (asked for the heating-law video, 2026-12-05)

Use this when the user wants another voice that sounds like him ("یه وایس دیگه شبیه همین صدا"). Use speech-to-speech so the lip sync stays; the video itself is not re-rendered.

1. **Choose the voice.** Only stock voices from the shared library, never a clone of a real, identifiable person.
   - Search `GET /v1/shared-voices?gender=male&accent=german&language=en` (for German videos use `language=de`).
   - Download the `preview_url` files into their own folder and run `file` on them.
   - Rank the voices against `WORK/voice_cut.wav` by median F0 (his is about 186 Hz) and by the distance between MFCC means.
   - For the heating-law video, the closest were **Ivano** `ZBjEfck3GpofRpP7YduB` and Klaus `Jvf6TAXwMUVTSR20U0f9`. Ivano was used.
2. **Add the voice to the account:** `POST /v1/voices/add/<public_owner_id>/<voice_id>` with body `{"new_name": ...}`.
3. **Convert the speech:**
   - Convert `voice_cut.wav` (the isolated, cut voice before tempo) to 44.1 kHz 16-bit WAV.
   - `POST /v1/speech-to-speech/<id>?output_format=mp3_44100_128` with `model_id=eleven_multilingual_sts_v2`, `voice_settings` stability 0.6 and similarity 0.85.
   - Use 128 kbps: on the PAYG tier, 192 kbps returns 403 and nothing is charged.
   - Cost is about 17 credits per second.
4. **Check the result:**
   - Cross-correlate the envelopes with the input. The drift was ≤ 10 ms, so the lips stay in sync.
   - Transcribe the result in windows, and compare it with the same windows of the original.
   - Words he mumbles stay unclear in any voice ("landlords pay"). The captions carry the correct text, so this is acceptable. Trying a second voice does not help.
5. **Remix:**
   - Run `VOICE_SWAP=<sts 48 kHz wav> python3 $V/vana_real_audio.py $WORK $WORK/mix_v2.wav`. It applies the same EQ, compression, tempo, music and SFX.
   - Run the `voice` gate, then export as vN+1 and run the `export` gate.

## Approved style (v10 → v16, do not change without the user asking)

**Camera**
- Shot-based camera: the framing changes on almost every line, alternating close-up (z about 2.4) and medium (z about 1.9).
- A 0.2 s eased zoom between shots, with motion blur on zooms only, and a slow push-in inside each shot.
- Head tracking per frame, smoothed only inside each jump-cut piece, never across a cut.

**Captions**
- Word by word in Gabarito, each word blurring in (blur 12→0, scale 1.12→1), with no bounce.
- They sit LOW: y = chin + 330, clamped to 980–1420. Never on the face.
- The line exits with a blur upward. The line before an FS scene ends 0.17 s early.

**Key words**
- A **marker swipe** (`Marker`): a ragged brush stroke tilted −2°, teal or dark blue with cream text, revealed left to right.
- Never coloured pills or glow boxes ("old").

**Photo cards**
- Real Pexels photos only, never AI images ("childish") and never emojis ("old-fashioned", "not our style").
- 380×484, 4 px cream border, radius 26, rotated ±2.5°. Blur-in 0.32 s, hold about 1.25 s, fly up and out.
- They sit behind the speaker (under the matte), beside his head.

**Lottie tiles**
- A cream 330 px tile with a brand-recoloured minimal animation.
- Never use Lottie text layers; draw numbers in HTML instead.

**Custom number motion**
- The `Months` track at the caption spot, the user's favourite. Use one per video.

**Full-screen scenes**
- A hard cut straight to the motion graphic, with its text arriving within 0.1 s. No shrink-to-card transition ("too slow").
- Use them where he looks at his notes.

**Pacing and audio**
- Graphics come in fast, never sit still (drift and zoom), and leave fast. Each lasts 1.8 s at most.
- Audio: ElevenLabs isolation, which the user preferred over Demucs. Then EQ and compressor, `atempo` 1.12, music at −17 dB under the voice with ducking, fixed gain to −14 LUFS.

## Known pitfalls

- **v18 lessons (2026-12-07):**
  - Silence spans can invert when PAD_AFTER is larger than the silence; `vana_real.py` now drops spans shorter than 0.04 s.
  - Exposure match must measure the **face band** (5–14 % down the person matte, centre half), not the whole matte: shirt and hands made the spread worse.
  - Isolation reuse is interval-based (`iso_pieces.json` + `voice_isolated.wav`); only uncovered stretches are sent to ElevenLabs. Pad short returns.
  - The `grade` gate's ghosting FAIL on fast hand moves and card exits is a known false positive; its whole-video L* spread includes the cream FS cards. Judge both on the sheet.
  - Background waiters with `pgrep -f name` match themselves; check the log file for a DONE marker instead.
  - The usage limit can stop long background research; save notes as you go and commit often.

- The source is 1072 px wide, so zoom above about 2.4 gets soft. Use an unsharp mask on close-ups.
- **Lottie:**
  - The shown frame is the Remotion frame × playbackRate, clamped at op−1. To freeze on a frame, truncate op with `hold`.
  - `<Freeze>` previews are wrong. Check the motion with the `lstrip` composition at real frames.
  - Text layers (ty 5) turn into a black scribble in sequence renders. Delete them and draw the text in HTML.
- **ElevenLabs:** signed download URLs need the full query string. Never repeat a generation to retry, because it charges twice.
- **Blocked sites:** the Pexels and Unsplash APIs return 401/403, so use WebSearch plus the Pexels CDN. Openverse and Wikimedia rate-limit (details in SOURCES.md).
- **Background jobs:** long renders and exports time out in the foreground. Run the HD matte, the exports and the full Remotion render in the background.
- **Matte edges:** the boundary frame of an FS scene has no person by design (the gate uses ceil). The HD matte must reset at every cut, or the hair trails.
- **Whisper:** it puts some words late and writes brand names wrong (KW→KfW, Wana→VANA, Umbro→Umbau). Fix them in `FIX`.
- **Remotion layer frames** are named `element-0000.png`, and the compositor expects `RMX/out/seq_<layer>/`.
- **Number style:** Python's `isdigit()` is true for "₂". Number detection uses ASCII digits only, so "CO₂" gets the marker, not the faded serif.
- **Full-screen scene:** the old bank/KfW `Fs` scene only renders when `caps.fsKind == 'leerstand'`. A video where he never reads notes uses `FS = []`.
- **Custom number motion:** `Co2` in Caps.tsx (a price track with years, a marker band and a counter) is a second template next to `Months`. Set it with `SPECIAL = {line: "co2"}`.
- **Standing, knee-length framing:** use `FRAMES` medium 1.6/1.72 and close 2.05/2.15 (the seated video used 1.9/2.4).
- **Logos in photos:** remove brand logos (Pexels uploads from manufacturers) with `cv2.inpaint` on a mask of the dark logo pixels, and check the result zoomed in.
