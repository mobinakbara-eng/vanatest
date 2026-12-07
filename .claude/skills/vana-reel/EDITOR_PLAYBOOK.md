# Editor playbook: what an experienced short-form editor does, as rules for this pipeline

These rules are distilled from editing courses and guides (sources at the end) and turned into rules for our pipeline. Rules marked **[gate]** are checked automatically by `vana_qc.py`. The others you check by eye on the contact sheets.

**Update 2026-12-06:** rules from the deep research `reports/Short form reel editing curriculum.md` (2025–2026 courses and guides) are added below and marked **(R)**. Most numbers come from tool vendors' blogs, not from Instagram, so they are starting presets. Where they conflict with the user's approved style, **the approved style wins**, and the conflict is written next to the rule.

How to use this file:
- Read it before step 2 (edit) and again before step 5 (camera and captions).
- When the user gives feedback, add it here as a rule, with the date.

## 1. Hook (the first 1–3 seconds decide the view)

- **[gate `pacing`]** The first graphic or key word is on screen by **1.0 s**. Viewers decide in roughly 2–3 seconds.
- The first sentence is the question or the claim, not an introduction. If it takes more than 3 s to reach the point, cut it or start later in the sentence.
- Open with the loop question, so the end runs back into the start (house style).
- Give the hook its own premium motion. Example: the 40.000 odometer with the window facade in Leerstand v17.
- **(R) [gate `pacing`]** The spoken hook line has **at most 8 words** and lasts **at most 3 s** (v17: 7 words, 2.9 s). Instagram now reports a **Skip rate**: the share of viewers who leave in the first 3 s.
- **(R)** Hook families that work: a contrarian claim, a curiosity gap ("Warum stehen …?"), a callout to the viewer ("Wenn du in Berlin mietest …"), the result first, or a pattern interrupt (start mid-movement). Never open with a greeting, a logo or "Also, …".
- **(R) Beat map** for a 45 s reel: hook 0–3 s → promise / why stay 3–7 s → 2–4 value beats, one idea each, with a mini re-hook in the middle → loop / CTA in the last 2–8 s. The last phrase runs into the first word.
- **(R)** Length: Instagram says "no ideal length", and absolute watch time counts. Do not cut strong content just to reach 30 s.

## 2. Pacing and pattern interrupts

- **[gate `pacing`]** Something on screen changes at least every **2 s**:
  - a camera shot change,
  - a jump cut,
  - a key word,
  - a graphic in or out,
  - a photo card or B-roll.

  Over 3 s is a FAIL. Approved v16/v17 have one event every 0.4 s, and the longest stretch is 1.7 s.
- Alternate the framing between close and medium about every 1–2 s. `vana_v10.py` does this per line.
- **Do not over-edit.** Every effect must point at the story: the number, the place, the turn. Constant noise tires viewers. If an effect has no meaning, drop it.
- New *information* (not just new pixels) at least every 10–15 s. Read the transcript and check that each block adds a fact.
- **(R) Pacing curve:** densest in 0–3 s, about every 2 s up to 10 s, then 2–5 s driven by new information, and calmer on the CTA. Vary the shot lengths: equal lengths feel robotic (OpusClip, 13.5M clips).
- **(R) Conflict, flagged:** a 2026 test (reported second-hand) found that *faster* cutting lowered engagement, and Mario Joos says pacing is "the speed of new information, not cut speed". Our approved style has one event every 0.4 s and was approved, so keep it. But if a new video feels hectic, remove decoration events (ticks, extra cards) before removing information.

## 3. Cutting a talking head

- Make jump cuts invisible with **punch-ins**: the next piece starts at a different zoom. The shot camera does this, so never cut twice at the same zoom.
- **(R) [gate `pacing`]** Punch-in size: **aim for ×1.15–1.25** between shots. Below ×1.05 it reads as a mistake, and above ×1.35 the picture goes soft. v17: ×1.06–1.25.
  - The punch-in lands exactly on the stressed word: 2 frames late reads as a glitch.
  - Research says 3–4 punch-ins per 40 s on a fixed single camera. Our shot camera changes framing per line (approved), so this limit does not apply. It does apply to *extra* zoom pops on top of that.
  - With 4K source, up to ×2 stays sharp. Our source is 1072 px wide, so the limit is z ≈ 2.4–2.65 (gate `camera`).
- **J/L cuts:**
  - When the next shot or graphic belongs to the next sentence, let its sound lead by 2–4 frames (J cut).
  - Graphics already enter about 0.04 s before their word, which is the visual version of the same rule.
  - Whooshes sit at the cut − 0.05 s.
- Cut every pause, breath, "ähm" and restart. Use the silence trim (−40 dB, at least 0.10 s left after the margins) and the micro-cut rule: no cut inside a silence shorter than 0.22 s.
- **(R) Silence padding** (`PAD_BEFORE`, `PAD_AFTER` in `vana_real.py`):
  - Research preset: **0.05–0.10 s before** a word (2–3 frames) and **0.15–0.25 s after** (5–8 frames), because trailing s, t and ch fade over 50–150 ms.
  - Approved v16/v17 use 0.06 / 0.06 (tighter, more energy).
  - If the Whisper listen check or the user hears clipped endings, raise `PAD_AFTER` to 0.15.
  - If it "sounds like a machine gun", raise the minimum silence that gets cut.
  - The silence threshold works best at 6–10 dB above the room tone, not at a fixed −40 dB.
- **(R) J cut:** let the sound of the next shot lead by 6–12 frames at 30 fps (tune by ear). In a single-speaker reel this matters mainly for B-roll and full-screen scenes: his voice runs on (L cut) while the picture changes.
- **(R) B-roll and photo cards:**
  - 2–5 s per clip, and cut before it freezes.
  - Use them to cover jump cuts and concrete nouns.
  - No fixed A/B-roll ratio exists for Reels.
  - Stock must match his footage: frame rate first, then exposure, then colour; add a little shared grain.
- Where he looks at his notes, or a take is weak but the words are needed, cover it with a full-screen scene or B-roll. Never show the bad take.

## 4. Numbers and text (finance and real estate)

- **[gate `pacing`]** **Every spoken number is on screen.** Numbers that are only heard are forgotten; numbers on screen get screenshotted.
- **One number per graphic.** For a calculation with several numbers, use one card that builds row by row on the spoken word (the Leerstand v17 `Ledger`), not several captions.
- Make the strongest number per video a custom motion: the `Months` track, `Co2`, an odometer.
- The video must work **with the sound off**: the captions carry the whole argument.
- Use comparisons as graphics: before/after, Miete vs. Einkauf, with a strike-through on the wrong answer (`strike`).
- Finance content: offer the user a short **disclaimer line** for the post or the end ("Keine Anlage- oder Steuerberatung"). This is their decision; ask once per new topic.
- **(R) [gate `pacing`] Number timing:**
  - A counter rolls **0.6–1.2 s** with a fast start and a slow landing, for example cubic-bezier(0.16, 1, 0.3, 1).
  - The final value then **holds ≥ 1.5 s**. The gate warns below 1.4 s for the whole number motion (v17 Months: 1.42 s).
  - Use tabular digits so the numbers do not jitter.
  - Build chart bars in 0.5–1 s with a 3–5 frame stagger, and show the top 3–5 items only.
- **(R) [gate `pacing`]** Every caption line stays **≥ 0.5 s** on screen (aim for 0.67 s = 20 frames). Captions are 2–5 words, with contrast ≥ 4.5:1.
- **(R) Easing values** (Remotion, 30 fps):
  - word entrance 6–9 frames, decelerate (0.05, 0.7, 0.1, 1);
  - exit 4–6 frames, accelerate (0.3, 0, 0.8, 0.15);
  - title moves 12–15 frames.
  - A Remotion spring with damping 10 bounces. Use damping ≥ 200 for no bounce, which is our style.
- **(R) [gate `layers`] Safe zone:**
  - Meta says keep the top 14 %, bottom 35 % and sides 6 % clear, which leaves a ≈ 950 × 980 px box.
  - Critical text goes above y ≈ 1450, with ≥ 60 px from the side edges.
  - Our captions sit at y 980–1420, which is correct.
- **(R) Compliance (Germany), binding, not style. [gate `pacing` prints a reminder]**
  - Paid or partner content needs a clear **"Werbung"** label from frame 1, and conflicts of interest are disclosed openly (BaFin 2025).
  - A reel advertising a specific property must show the **GEG §87 energy data**: certificate type, energy value, heating source, year of construction and efficiency class. Whether Instagram counts as a "commercial medium" under §87 is still open, and §87 is being amended, so ask the user per listing reel.

## 5. Sound design (layers, not single effects)

- **Recipes:**
  - **Whoosh → impact** for hard cuts into a full-screen scene. The whoosh gives momentum and the impact lands on the first frame of the scene.
  - **Riser → impact** for the big reveal (the hook number, the final message). The riser starts about 0.8–1.2 s before the reveal.
  - **Tick or pop** on key words, at least 0.9 s apart (`vana_events.py`).
- **Layer frequencies:**
  - high (air or whoosh) for clarity,
  - mid (pop or click) for presence,
  - low (sub hit) for weight on the main reveal only.
- Music runs under the whole video at −17 dB with ducking. Calm explaining parts can go 2 dB lower and energetic parts 1–2 dB higher.
- **[gate `voice`]** The music and SFX bed sits −20 to −6 dB under the voice. With many whooshes (over 0.35/s), lower them by 3 dB (`sfx_db`).
- **(R) Loudness:** **−14 LUFS, true peak ≤ −1 dBTP** (gate). Instagram normalises loudness on the phone, so louder gains nothing. The balance between voice, music and SFX matters more than the absolute figure.
  - Conflict, flagged: OpusClip says −12 to −10 LUFS, but gives no evidence. Stay at −14.
- **(R) Ducking:**
  - Music *rests* 8–10 dB under the voice, plus a further 6–12 dB duck while he speaks. The sources say 6–12 vs 14–25 dB, because they measure different things.
  - Duck release is 300–500 ms for jump-cut speech.
  - Our −17 dB plus ducking is inside this range.
- **(R) Voice chain:**
  - high-pass at 80–100 Hz (gate `voice`: low-rumble ratio);
  - cut 300–600 Hz if it sounds boxy;
  - +2–3 dB at 2–5 kHz for presence;
  - compression 3:1–4:1 with light gain reduction;
  - de-esser at 5–8 kHz (gate: sibilance ratio).
- **(R) SFX:**
  - 12–18 dB under the voice.
  - Align each SFX by its peak, not by the start of the file: the impact peak lands on the frame.
  - One SFX per real reveal, not one per word. That is the 2026 direction of fewer, better events.
- **(R) Music:** 90–115 BPM for explainers. Choose the music to the energy of the hook, and keep it the same through the video.

## 6. Look

- Natural warm skin, a slight push-in inside each shot, and motion blur only on zooms (**[gate `grade`]**: ghosting check).
- **(R) [gate `grade`]** Face brightness matches across every cut: a jump over 8 L* is a WARN (about ±5 IRE, half a stop).
- **(R) Skin and correction:**
  - Lighter skin sits at 60–70 IRE, and skin lies on the vectorscope skin line within a couple of degrees.
  - Correction order: technical transform → white balance on neutral areas → exposure and contrast matched to the hero shot → saturation → skin → look.
  - Fix skin with the broadest tool that works.
- **(R) iPhone HDR footage** (Dolby Vision / HLG): convert it to Rec.709 **once**, at the start, with tone mapping. Washed out means HLG was read as SDR; neon skin means no gamut compression. Deliver SDR, because graphics and captions look wrong in HDR.
- **(R) 2026 look:**
  - Natural skin, slight midtone contrast, no crushed blacks (the re-encode makes them band).
  - Heavy teal-orange looks dated.
  - Check the grade on a phone-sized view (the contact sheet).
- **(R) 2026 design direction:**
  - "Imperfect editorial": a serif for numbers (our Ibarra Real Nova fits), one brand accent per line, subtle grain, and a calm settle with no bounce.
  - Dated: the yellow Hormozi highlight, per-word shake, neon pills and emoji captions. This confirms the user's own verdict on pills and emojis.
- Use brand colours only: cream, ink, teal and dark blue. A graphic's accent colour carries meaning: teal = positive or key, dark blue = cost.
- Graphics come in fast (0.3 s), never sit still, and leave fast. A single graphic lasts at most 1.8 s, except a building card whose rows keep arriving.

## 7. Workflow habits of good editors

- Before cutting, write the story in one sentence and mark the 3 beats: hook → problem/numbers → turn → call to action.
- Watch the result once **muted** (are the captions enough?) and once **eyes closed** (is the sound enough?). Here that means the contact sheet plus the Whisper listen-check.
- Keep a reference library: when the user sends reels they like, measure them (cuts per second, caption style, number of SFX, colours) and add the numbers here.
- **(R) Iterate with data:**
  - After posting, read the reel's **retention curve** and **Skip rate**.
    - A cliff in 0–3 s means the hook or frame 1 failed.
    - A steady slide means the value beats are too slow.
    - A dip in the middle needs a re-hook.
    - A bump at the end means the loop worked.
  - Targets for a 45 s reel: Skip rate ≤ 30–35 %, a flat middle, and average watch ≥ 50 %, measured against the account's own median.
- **(R) Trial Reels** (shown to non-followers only, insights after about 24 h): test new hooks by changing **one variable**.
  - Record a new spoken first line and a new frame 1. Do not upload the same file re-trimmed, which risks duplicate detection.
  - Compare Skip rate, average watch time and sends per reach.
  - We can render 2–3 hook variants from one edit by swapping the first piece and its graphic.
- **(R) Upload bitrate:** Instagram re-encodes everything, and research says 6–10 Mbit/s for 1080p. The user's 25 MB limit gives about 4.3 Mbit/s for 45 s. That is acceptable, and the limit wins (gate `export` prints the value).

## 8. Night school 2026-12-07, round 1 (notes in `research_notes/Night school round 1/`)

**Motion curves** (`motion_design_principles.md`, `remotion_advanced_motion.md`):
- After Effects influence → cubic-bezier for keys that start and end at rest: (out-influence, 0, 1 − in-influence, 1).
  - The AE default Easy Ease is ≈ (0.33, 0, 0.67, 1).
  - Trained eyes spot that default, so do not use it unshaped.
- House curves:

  | Name | Curve | Use |
  |---|---|---|
  | smooth | (0.45, 0, 0.2, 1) | default moves |
  | snappy | (0.75, 0, 0.1, 1) | key word, card in |
  | slam | (0.9, 0, 0.05, 1) | big number landing |
  | exit | (0.6, 0, 1, 0.4) | everything leaving, 0.6–0.75 × the entry time |

  These are derived from AE influence values; the sources only give influences.
- **Durations at 30 fps:**
  - entrances 8–18 frames, wipes 10–18 frames, smear frames 1–2;
  - stagger 2–5 frames per item, capped so the whole group arrives within about 0.5 s.
- **Overshoot** (when we want life, e.g. a badge pop): +10–30 % of the travel, then 2 damped swings, each about half the previous.
  - School of Motion "Predki" pop: 0 → 130 % → 85 % (6 frames later) → 100 %.
  - The house style for captions stays no-bounce; overshoot is only for one hero element per video.
- **What moves first:** the container, then the hero number or word, then the label, then decoration.
- **Motion blur only where something really moves fast** (camera zooms, whip exits). Not by default, because it hides the contact frame.
- **Remotion specifics** (4.0.548):
  - Spring presets: smooth `{damping:200}` (≈ 23 frames to rest), snappy `{damping:20, stiffness:200}`, heavy `{damping:15, stiffness:80, mass:2}`.
  - To land a spring exactly on a beat, use `durationInFrames` plus `durationRestThreshold: 0.001`.
  - `@remotion/paths` `evolvePath` for chart lines, plus `getPointAtLength` for the dot that rides the line tip.
  - `<TransitionSeries.Overlay>` puts an effect over a jump cut without shortening the timeline.
  - `random(seed)`, never `Math.random()`.
  - `fitText` with `validateFontIsLoaded: true` for auto-sizing long numbers.
  - `filter: blur()` and text-shadow are expensive without a GPU. Our word blur-in is fine at 1080, but avoid stacking several blur filters per word.
  - Remotion's official counter: `Easing.out(Easing.exp)` over 75 % of the slot, tabular-nums. v18 switched our counters to expo-out.

**Script and structure** (`scripting_storytelling.md`):
- **But/therefore test** (Parker & Stone): if two takes only join with "und dann", cut one or reorder them so they join with "aber" or "deshalb".
- **German word budget:** median German speaking rate is about 130 wpm, so about 95–100 words for 45 s before our ×1.12 speed-up.
  - Sentences ≤ 20 words, about 10–15 on average, active verbs.
- **Open loops:** plant the first one in 0–3 s. Use 2–3 loops in a 30 s reel and 3–4 in a 60 s reel. Close them in reverse order, the hook loop last, in the final ~20 %.
- **Lists:** put the second-best point first and the best point last. Flag one item ("Nummer 3 kennt fast keiner") to create a second loop.
- **One CTA per reel.**
  - A comment question must be answerable in 1–3 words.
  - A "send this to …" line drives reach to non-followers (Mosseri: sends → non-follower reach).
  - No outro after the CTA.
- **Restructure in the edit:**
  - cold open on the strongest number or line;
  - setup under 3 s before the first claim;
  - a pattern break around the middle;
  - check the word budget.

**What works for finance / real estate** (`finance_realestate_creator_patterns.md`; vendor samples, indicative only):
- **Face on camera:** about 1.6–1.8× the engagement of faceless reels.
- **Hook:** a bold claim or curiosity gap within 2–5 s is the strongest predictor. Mortgage creators lead with **negation + a concrete euro figure** ("Ich würde keine 20 % Eigenkapital …").
- **Advice and lending content can win with calm, low-cut takes.** One creator's single-take reels beat his cut-heavy ones about 4:1. Fast cuts suit property tours.
  - For VANA this argues for keeping the cut density but making sure every effect carries meaning. The approved style stays; consider testing one calmer variant as a Trial Reel.
- **Captions on:** in one case the only captioned reel got about 47× that creator's usual engagement. Our captions are always on.
- **Story reels** (a client case) got about 3× the views of tip reels for one broker. Suggest client-case scripts to the user.
- **Lead CTA:** a specific comment keyword ("Schreib KFW") gives 2–3× the engagement of a generic CTA. Show it as on-screen text in the last 2–3 s, and only promise a resource that really exists (DM automation).
- **Disclaimer:** Verbraucherzentrale Hamburg publicly warns about real-estate and finance influencers. Keep a short in-video "Beispielrechnung, keine Beratung" line on calculation cards.

**Sound and music** (`sound_music_pro.md`):
- **SFX layers by frequency band:** transient 4–12 kHz, character 0.5–4 kHz, air above 10 kHz. The whoosh peaks just before the impact. Use SFX only on cuts that matter.
- **Music:**
  - Put strong moments on strong beats, but do not cut on every beat.
  - Make the music's real ending land on the last frame (back-time the track).
  - Loop on a downbeat with a short crossfade.
- **Voice chain** (our chain already matches): HPF 60–100 Hz, de-esser 4–12 kHz *before* the compressor, 2:1–4:1, duck 6–12 dB with attack 30–80 ms and release 250–700 ms. v18 uses −7 dB, 50 ms and 350 ms.
- **⚠ LICENSING, the user decides:**
  - GEMA: the general Instagram music library is **not** licensed for commercial use by companies. Only Meta's Sound Collection (about 14k royalty-free tracks, Meta platforms only) is.
  - Eleven Music terms: Free through Pro plans are individual use only; entities need Scale (under 10 employees) or Business. The account is pay-as-you-go, and whether that counts for a company is unclear.
  - ElevenLabs SFX: commercial use only where the plan permits it.
  - Ask the user to check the plan before treating the generated music as cleared for VANA and ImmoCare posts. Pixabay and Freesound CC0 / CC BY are safe alternatives; CC BY-NC is not.

## 9. Night school 2026-12-07, round 2 (notes in `research_notes/Night school round 2/`)

**Legal checklist per video** (`german_law_company_reels.md`; research, not legal advice; the user decides):
- **⚠ §17 PAngV (credit advertising):**
  - Any concrete interest rate or cost figure for a consumer or real-estate loan triggers the full mandatory data and a "repräsentatives Beispiel".
  - The effective annual rate must be at least as prominent as any other rate.
  - The swipe relief does not apply to real-estate loans.
  - Explainers without rates do not trigger it.
  - **Leerstand shows "4–4,5 % Zinsen pro Jahr" for a Bankkredit.** Ask the user whether this counts as advertising for VANA's financing. Options: remove the figure, label it "Marktbeispiel, kein Angebot", or add the full example.
- **Werbung label:** not needed on the company's own clearly branded account (OLG Hamburg, 21 May 2026, 15 U 99/24, not a blanket exemption). Always needed on partner, collab or influencer posts involving money or benefits.
- **Impressum:** a bio link labelled "Impressum" pointing directly to the page (§5 DDG).
- **Music:** a business account gets Meta's Sound Collection only. Chart or GEMA music risks warning letters (one reported claim was €2,500).
- **Stock:** Pexels allows commercial use without credit. Never imply that the people shown endorse VANA, so stock faces are never presented as "clients".
- **People on camera:** employees give written consent, which survives the end of employment. Tenants and passers-by: avoid identifiable faces and house numbers in buildings.
- **GEG renamed GModG** (29 Jul 2026), §87 unchanged.
  - From 1 Jan 2027, property ads also need the energy certificate's issue date. Fines up to €10,000.
  - It is unclear whether Instagram counts as "commercial media" here, but it very likely does.
- **EmpCo greenwashing rules** (from 27 Sep 2026): no generic "klimafreundlich", "umweltfreundlich" or "nachhaltig" without specific proof. Use concrete statements ("spart X kWh", "Effizienzhaus 55").
- **EU AI Act Art. 50:** realistic AI images or video of places and people (e.g. an AI-rendered renovated flat) need a deepfake label since 2 Aug 2026 (fines up to €15M or 3 % of turnover).
  - Instagram takes unlabelled realistic AI out of recommendations (2 Dec 2026).
  - This confirms the rule: real photos only.
- **Licences:** brokering loans needs §34c or §34i GewO. Not an editing issue, but never put "wir vermitteln Kredite" in captions unless VANA holds the licence.

**Instagram 2026** (`instagram_2026.md`):
- **Recommendation eligibility** (to reach non-followers), from Meta: no watermarks (e.g. a CapCut end card), no borders, not muted, not low-resolution, not mostly text, original. Our exports meet this; never upload a re-edit that carries another tool's watermark.
- **Hashtags:** at most **5 per post** (since 18 Dec 2025). They describe the post and do not boost reach.
- **Keywords in the caption**, not in the comments. Posts from professional accounts can appear in Google search (since July 2025), so write the caption's first line as a searchable phrase, e.g. "KfW 261 Sanierung Berlin: …".
- **Profile grid** crops to 3:4: the cover title must sit in the middle 1080×1440 of the 9:16 frame. Covers can be edited after posting.
- **Cadence:** no magic number. 3–5 per week, Tue–Thu, sustainable. Scheduling does not hurt reach.
- **Insights:** retention graph and skip rate. The Edits app (June 2026) has Compare Reels and Audience Insights. Read the graph for each reel and write what was learned into section 7.

**Data on screen** (`animated_dataviz.md`):
- **Reads in under 2 s:** a big number with count-up, before/after on a shared baseline, 3–5 bars with values written on them, one line drawn left to right, or a two-slice donut.
- **Needs 3–4 s:** a waterfall or calculation card (our Ledger).
- **Fails:** multi-segment stacks, many-slice donuts, multi-line charts, bar races.
- **Build order:** context, then marks grow (0.4–0.7 s, stagger 3–5 frames), then labels, then highlight the key value (6–8 frames, the rest goes grey), then hold ≥ 0.8–1.2 s.
- **Never change the data and the scale at once.** Data marks do not overshoot. A counter lands on the same frame as its bar.
- **One accent colour** for the key value (teal), grey for the rest. Direct labels, no legends. The headline states the finding.
- **Honest charts:** bars start at 0, and before and after stay visible together. A waterfall must add up: our Ledger rows must sum correctly, so check the maths before rendering.
- **German money:** "240.000 €" with a dot for thousands and a space before €. This is our house format; keep it consistent.

**Colour and encoding in code** (`colour_grading_code.md`):
- **HDR phone source:** detect with ffprobe (`color_transfer` = `arib-std-b67` for HLG, `smpte2084` for PQ).
  - Tone-map first, before any scale or grade: libplacebo `tonemapping=bt.2390` with `apply_dolbyvision=true`, or the zscale chain with `primaries=bt709` (neon output = primaries missing).
  - **Never use a LUT for HLG→709.** Add an HDR check to `prepare.py` (TODO).
- **Skin line** is 123° on the vectorscope. OpenCV skin masks: YCrCb [0,133,77]–[235,173,127].
- **Cullen Kelly's method:** warm with gain, cool with offset, saturation on S only, and almost never a skin key.
- **Grain** at about 4 Mbit/s costs bits. Use luma-only temporal grain after the final scale, or none (we use none). Banding: render the gradient in float and dither.
- **Denoise and sharpen:** hqdn3d about 1.5/1.5/3/3, then lanczos, then cas 0.3–0.45. Defaults look waxy.
- **25 MB cap:**
  - Video kbps ≈ 200,000 × 0.97 / s − audio kbps. A 60 s reel gets about 3.1 Mbit/s; a 30 s reel about 6.3 Mbit/s.
  - `export25.sh` is already two-pass `-preset slow`. Adding `-tune film` is a candidate to test.
  - For reels over about 15 s, 4K under 25 MB has fewer bits per pixel than 1080p, so **the 1080p file is likely the better upload**. Tell the user.

**AI tools and recording** (`ai_tools_and_recording.md`):
- **Production-grade:** German transcription (proofread names and numbers) and AI voice cleanup.
  - ElevenLabs struggles with bangs and snaps; Adobe Enhance v2 adds bass.
- **Situational:** upscaling (keep face settings conservative) and eye-contact correction (uncanny at side angles).
- **High-risk:** realistic generated B-roll (labelling, trust). Sora 2 was shut down in Sept 2026.
- **Recording brief for the client** (send when useful):
  - 4K at 25 or 30 fps, HDR off, exposure and focus locked, 1× lens.
  - Window light at 30–45° with fill at about half; no mixing of daylight and warm lamps.
  - Lav mic 15–30 cm below the mouth, in a soft room.
  - Prompter right next to the lens.
  - Keep head and hands inside the centre 900×1400 of the frame.
  - Send via AirDrop or Drive original quality, never WhatsApp video.

## 10. Night school 2026-12-07, round 3 (notes in `research_notes/Night school round 3/`)

**Facts to correct in scripts (checked late Nov 2026, re-check before each post)**
- KfW 261: up to 150.000 € per Wohneinheit is still right. Tilgungszuschuss since 21.07.2026: EH 40 EE 10 %, EH 55 EE 5 %, EH 70/85 EE 0 % without bonus. "40 %" only with stacked bonuses, so never say it plainly.
- BAFA envelope 15 %; iSFP +5 % only on costs above 30.000 €. KfW 458 heating: 30 % base, cap 70–80 %.
- GModG (10.07.2026) replaced the GEG heating rule: the 65 % rule is gone, "Bio-Treppe" 10 % from 2029 up to 60 % from 2040. ETS2 from 01.01.2028, CO2 price 55–65 €/t in 2027.
- 10-year mortgage rates about 4,0–4,4 % (Interhyp, late Nov 2026). Any rate on screen needs the §17 PAngV check (section 9).
- Berlin market vacancy 0,3 % (CBRE-empirica, end 2024). Gründerzeit core renovation 1.400–2.500 €/m² (secondary source, say "ab").

**Hook frame and cover**
- Frame 1: motion already running, face mid-sentence, no fade-in, no logo, no greeting. Picture and spoken line say the same thing.
- Hook text 3–5 words (max 8), 60–75 px at 1080 wide (×2 in 4K), on a plate, above or beside the face, inside the safe zone.
- Cover: everything important inside the centred 1080×1440 (grid crop), ideally 1080×1350. 3–4 words.
- Loop: last frame, motion and sentence run back into the opening.

**B-roll and licences**
- Pexels, Pixabay, Unsplash, Coverr, Mixkit (free items): commercial use OK, no credit needed (we credit anyway). No visible brand logos, no implied endorsement by people shown.
- Paid if needed: Envato Elements (cheapest, licence survives cancellation), Storyblocks Small Business.
- Own Berlin footage: §59 UrhG allows buildings from public ground, NOT drones/elevated views, interiors or courtyards. Recognisable people need consent (§22 KUG).
- Photo-to-video or 2.5D AI of real places/people: AI Act Art. 50 label ("KI-generiert") when it could pass as real.

**Kinetic type**
- Two to three emphasis levels: normal, key (one per sentence), hero (2–3 per video). One accent colour family.
- Word-by-word stays the default; line-by-line for calm/emotional parts. Motion: short blur/opacity/position with strong ease-out, masks over bounce.
- Size about 55–75 px at 1080 (≈ 8 % of frame height for subtitle style); ≤ 15 characters per punchy line, ≤ 42 for subtitle lines.
- Trend: away from default Inter/geometric sans toward characterful grotesks and editorial serifs. Our Ibarra Real Nova + Gabarito pairing fits.

**Retention masters**
- Pace = how fast new, goal-advancing information arrives, not cut speed (Joos). Every line moves the story or goes.
- Repetition of any kind (same framing, same SFX, same graphic) is the main attention killer: audit for variety as a fresh viewer.
- Show, don't announce ("Stop telling people what they will watch", MrBeast memo). End abruptly right after the payoff; never signal the end.
- Stay on the face for hook, opinion, emotion and CTA; cut away only on concrete words for 2–4 s. About 40 % cover beat 0 % and 70 % in one vendor test. CTA on camera, not over B-roll.
- One deliberate restraint per video: music dip or held beat on the key line. Remove dead air everywhere else.
- Every SFX needs a reason; bad sounds are worse than none (Hillier-Smith).
- Jenny Hoyos: best shorts about 34 s; trimming 1 s raised end retention 83→88 %; hook at 5th-grade reading level and works muted; "but/therefore" causality.
- Pass order: radio edit (story) → pacing → B-roll/graphics → sound → mix/colour → QC. Our pipeline already follows this.

## 11. Night school 2026-12-07, round 4 (notes in `research_notes/Night school round 4/`)

**German on-screen type**
- Never hyphenate across a caption line break (Netflix DE). Put a long compound (Tilgungszuschuss, Mietpreisbremse) on its own line and shrink it if needed. Only in headline graphics, split at a word-part boundary with a visible hyphen: Tilgungs-|zuschuss.
- Keep meaning units together; the longer line goes at the bottom (pyramid); no lone one- or two-word top line.
- Reading speed: ARD/ZDF 13–15 characters/s, Netflix DE 17. A caption line stays ≥ 1 s (our 0.5 s gate is for word-by-word lines only).
- Number formats: "150.000 €", "40 %", "120 m²", "4–4,5 %" (en dash, no spaces, Duden), "8:30 Uhr". Number and unit joined with U+00A0. **U+202F is missing in Ibarra Real Nova and Poppins, so don't use it.**
- ß in caps: write SS. Gabarito and Anton have ẞ; Ibarra Real Nova and Poppins do not (checked with fontTools).
- Emphasis: colour or weight on one key word per line, German quotes „…".

**Analytics and testing (small account)**
- Log per reel: views, reach, reels_skip_rate (API, "estimated"), avg watch time, total watch time, saves, shares, sends per reach. Follows, profile visits and DMs by hand from the app (not in the API). Data lags up to 48 h.
- Compare against the rolling median of the last 10 reels with P25/P75 bands, never the mean.
- About 384 initial views per variant to see a 10-point skip-rate change; sends/follows per reel are noise, so pool 5–10 reels. Adopt a change only after 3+ tests agree. Don't stop tests early.
- Trial Reels (non-followers first, metrics after ~24 h) are a hint, not a randomised A/B. YouTube Test & Compare does not work for Shorts.
- Variants must differ in real frames (especially the opening): Instagram swaps identical reposts and stops recommending accounts with 10+ unoriginal posts in 30 days.
- One comment keyword per reel (ManyChat DM) so leads trace back to the reel.
- Retention graph → fix: drop at 0–1 s = first frame/hook; 2–5 s = promise paid off too slowly; cliff at one second = pause/repeat/slow hold there; steady slide = too long; drop before CTA = viewer senses the end.

**Maps and document visuals**
- Berlin Bezirke boundaries: ALKIS Berlin Bezirke (gdi.berlin.de), dl-de/zero-2.0, no credit required. Natural Earth is public domain. OSM maps need "© OpenStreetMap contributors" readable on the map plus in the caption. Avoid Mapbox styles (video use not licensed in public terms).
- Code path: D3 geo + SVG in Remotion for district zoom/highlight/pins (deterministic); MapLibre only via Remotion's guide (interactive:false, fadeDuration:0, wait for idle, --gl=angle --concurrency=1).
- Law text (§5 UrhG) is free: re-typeset and highlight it. Do not show newspaper screenshots/mastheads or the KfW logo in ads; re-typeset facts in our design with a source line.
- Collage style, if used: one paper stock, one grain layer, brand accent only on the subject, crisp type, real cut-out photos, CC0 or own textures.

## 12. Night school 2026-12-07, round 5 (notes in `research_notes/Night school round 5/`)

**Recording brief for the presenter (send before each shoot)**
- German speaks slower than English (YouTube median 130 vs 168 wpm). Raw delivery 130–160 words per minute; our ×1.12 speed-up and jump cuts take the final to about 2.9–3.1 words/s (v18: 2.93, approved).
- Energy about 20 % above normal conversation (the lens flattens it). Record a key line at three energy levels and keep the most natural strong one.
- One sentence per take, 1–2 s silence before and after, 2–3 repeats with different emphasis, restart from the start of the sentence, falling pitch at the end. Snap fingers once after a mistake (twice for a repeat mistake).
- Look into the lens; with a teleprompter, text close to the lens in a narrow column, sit farther back. One take read, one from memory.
- Hands inside a box from chest to waist, framed wide enough that hands never leave the frame. Germany: shutter 1/50 (50 Hz lights), 4K 30 fps, lock exposure, focus and white balance.
- Stool: sit on the front edge, feet flat, lean ~15° forward, return to the same home position before each take (helps jump cuts match).
- Light: window at ~45° to the face, never behind. Clip-on mic 15–20 cm below the mouth.
- Hook: start speaking on frame 1 at full energy. One rounded number per sentence ("rund 250.000 Euro").

**Remotion techniques to try**
- `@remotion/transitions`: `TransitionSeries.Overlay` puts an effect on a cut without shortening the timeline; custom presentation = component with `presentationProgress`.
- `CameraMotionBlur` (shutterAngle 180, samples 5–10) costs × samples; animated content must be a child component. `Trail` for streaks.
- `@remotion/layout-utils` `fitText` / `measureText` (browser only, after font load) to auto-fit long German words in a box; no hyphenation.
- Springs: smooth `{damping: 200}` (~23 frames), snappy `{damping: 20, stiffness: 200}`, heavy `{damping: 15, stiffness: 80, mass: 2}`; `durationInFrames` to fit a beat.
- `ThreeCanvas` needs `--gl=angle` (swangle on CPU, slow) and `useCurrentFrame`, never `useFrame`.
- Transparent layers: PNG sequence (what we use) or ProRes 4444 `yuva444p10le`. Replace CSS blur/shadow with pre-rendered images when renders are slow.

**From reel to enquiry (Germany)**
- CTA: say it and show it: "Kommentiere SANIERUNG" → one automated DM via Meta's API (ManyChat). Meta: one automatic reply per comment within 7 days, then only within 24 h of each user reply; say the chat is automated.
- DM design (vendor data): short first message < 120 characters, link in the second message, one button.
- DSGVO: data processing agreement with ManyChat and name it in the Datenschutzerklärung. Newsletter for a checklist only with clear consent and double opt-in. No promotional DMs without consent (§7 UWG); following is not consent.
- Credit: any rate or monthly instalment in a reel triggers the full §17 PAngV details. Keep rates out of reels unless the lawyer/IHK confirms the wording. §34i GewO details in the Impressum.
- Booking tool with German hosting (e.g. Zeeg, meetergo; check their terms). Stress independence and transparency (Verbraucherzentrale warns about real-estate influencers).

## 13. Night school 2026-12-07, round 6 (notes in `research_notes/Night school round 6/`)

**Voice chain (checked against our `vana_real_audio.py`)**
- Our chain already matches the consensus: high-pass 80 Hz, small mud cut, presence lift, compressor 3:1 / attack 5 ms / ~6 dB reduction, one static gain to −14 LUFS, true peak ≤ −1 dBTP. Keep it.
- ffmpeg traps: `deesser` has no frequency control (default does nothing) → use `adynamicequalizer` if sibilance ever fails (male "s" 3.5–6 kHz, German "sch" lower ~2.5–4.5 kHz). `alimiter` needs `level=disabled` and limits sample peaks only. `loudnorm` silently goes dynamic and pumps → never use it on the final mix. `highpass` defaults to 3000 Hz.
- After AI isolation, if the voice sounds metallic/"underwater": blend the original back at −12 to −18 dB (high band only) and fill gaps with room tone. Repair order: de-reverb before de-noise.
- Instagram publishes no loudness target; −14 LUFS / −1 dBTP stays our standard.

**Post caption (German)**
- Max 5 hashtags (Instagram since Dec 2025), 3–5 specific German tags in the caption, none in comments. Hashtags only classify, they don't add reach.
- Hook line ≤ 60 characters with the keyword in the first 3–5 words (Reels truncate early); say and show the same keyword in the first 3 s.
- 300–800 characters total, 0–3 emojis as bullets only, never in the hook. Location: Berlin or the district.
- Pinned comment: CTA + "Bildnachweis: Name – pexels.com/photo/id" + music credit.
- du in reels and captions (premium, factual); Sie in formal follow-up. Never mix in one post.
- Own-service posts by the company need no "Werbung" label; paid partner posts need "Werbung"/"Anzeige" at the start.
- Turn on Settings → Privacy → "public photos and videos in search engine results" (Google indexes business posts since 10.07.2025).

**Content idea bank**
- 30 ranked Berlin topics with German hooks and dated facts: `research_notes/Night school round 6/berlin_question_bank.md`. Top: gas heating allowed again with a catch (GModG, Bio-Treppe), 4,28 % bank rate vs 0,53 % KfW "Jung kauft Alt" (class F–H only), lead pipes banned since 12.01.2026, Berlin prices by district (LBS Q1 2026: 5.512 €/m², Spandau 3.945 → Mitte 6.538), Mietspiegel 2026 median 7,71 €/m².
- Check every fact again before recording (rates move monthly; some items marked unconfirmed in the notes). Rates in a reel → §17 PAngV check.

## 14. Night school 2026-12-07, round 7 (notes in `research_notes/Night school round 7/`)

**Music licence (important)**
- ElevenLabs Eleven Music (terms 09.10.2026): Free/Starter/Creator/Pro = "For Individual Use Only". A company needs **Scale (< 10 employees) or Business (< 50)**. Paid plans: no attribution; you own the output. Check which plan VANA/ImmoCare use before the next music generation.
- Suno: avoid for brand content (GEMA won against Suno, LG München, 31.07.2026, not final). Udio: downloads off.
- Safest library: Epidemic Sound Pro/Business (ads allowed, officially GEMA-free). Meta Sound Collection: free, commercial OK, but only on Facebook/Instagram. Instagram's main music library is not for business accounts in Germany.
- Music under speech: instrumental, 90–115 BPM, steady dynamics, a wide 2–4 dB dip around 2–4 kHz, about 18–25 dB under the voice (by ear), ducking.

**Upscaling and delivery**
- Instagram's own creators blog (2026): export Reels at **1440×2560**, playback is prioritised up to that. With our 25 MB cap, 4K gets very little bitrate per pixel; a 1440p file is the candidate for upload (exported alongside since v18 for testing).
- Punch-in rule: 1080-wide source to 2160 = 2× already; ×P punch-in → 2·P total. Lanczos + light sharpening holds to about 2–2.5×. Crop and scale in one resample.
- ffmpeg: `scale=...:flags=lanczos+accurate_rnd+full_chroma_int`, `unsharp=5:5:0.6:5:5:0.0` (no threshold parameter → light `hqdn3d` before), optional fine grain `noise=alls=3:allf=t`.
- Per-frame AI upscaling flickers. **No face restoration**: CodeFormer is non-commercial (S-Lab licence), GFPGAN/CodeFormer shift identity. Real-ESRGAN (BSD-3) only if tested for flicker.

**Virtual camera / face tracking**
- Reset all smoothing at every cut (we do). Shots under ~1 s stay static.
- Smoothing options: critically damped spring (no overshoot), One Euro filter (min_cutoff 0.3–1 Hz position, 0.1–0.3 Hz zoom, tune beta), or the L1-optimal path (Grundmann: minimise 10·|v| + 1·|a| + 100·|jerk|, crop inside the frame, face in a soft sub-window) solvable with `scipy.optimize.linprog(method="highs")` per shot → exactly still segments instead of floaty drift. Candidate upgrade for `vana_v10.py`.
- AutoFlip: stay still while the subject moves < 30 % of the frame; dead zone before reacting; speed cap.
- Eyes on the upper third (~33 % from top); 28 % already reads as short headroom. Intentional pan ≤ ~5 px/frame on a 1080-wide crop at 30 fps.

## 15. Night school 2026-12-07, round 8 (notes in `research_notes/Night school round 8/`)

**Credit advertising (binding for VANA financing reels)**
- §17 PAngV: credit advertising must be honest, clear, not misleading. Naming a rate or monthly instalment triggers the full mandatory details + representative example.
- CCD2 (Directive 2023/2225 Art. 8) applies from **20.11.2026**: clear warning "Achtung! Kreditaufnahme kostet Geld"; no suggestion that a loan improves finances or replaces savings. German implementation text still to confirm (does it cover Grundschuld-secured property loans?). Until a lawyer/IHK confirms: no rates on screen, and ask before using loan numbers like "Kredit −1.150 €".
- BaFin/ESMA finfluencer rules (factsheet 09.01.2026, five points 19.08.2026) target investment products; use them as tone standard: fact apart from opinion, fair about risk, no FOMO. "keine Anlageberatung" protects nothing. Don't say "BaFin-reguliert" (§34i is IHK/Gewerbeamt).

**Trust signals**
- Source lower-third: "Quelle: KfW Merkblatt 261, Stand 11/2026", held ≥ 2–3 s, link repeated in the caption.
- Testimonials: written consent (§22 KUG/DSGVO), genuine, incentives and employee status disclosed; showing reviews requires saying how they are checked (§5b(3) UWG). "Meisterbetrieb" only if true.
- Calm expert tone; show real projects; no guarantees.

**Before/after visuals**
- Timing: before 2–3 s, wipe 1–2 s (soft edge, thin cream divider, small labels), after ≥ 3 s.
- Alignment beats transition choice: tripod feet taped, same focal length, same time of day, WB locked; back up the before material before demolition. OpenCV ORB + RANSAC homography fixes small offsets only (flat scenes).
- Remotion `wipe()` or a `clipPath` slider; ffmpeg `xfade=wipeleft`.
- Law: AI-staged or AI-altered realistic images need a visible "KI-generiert" label (AI Act Art. 50(4), since 02.08.2026). Customer homes: written, revocable consent; no people, personal items, house numbers, logos or location hints.

**Cross-platform**
- One safe box for all platforms on 1080×1920: x 120–890, y 290–1250 (TikTok right rail and bottom are the strictest). Our caption band (y up to 1420) is inside Instagram's bottom 35 % — approved style, but for TikTok/Shorts uploads move captions above y 1250.
- Keep reels with licensed music under 60 s (YouTube blocks claimed Shorts over 1 min). Post our clean master everywhere (no other app's watermark).
- Carousel from a reel: 1080×1350, 7–10 slides, one idea and ≤ 30–40 words per slide, body text ≥ 28–36 px.

## 16. Night school 2026-12-07, round 9 (notes in `research_notes/Night school round 9/`; stopped early by the usage limit)

**Series and brand devices**
- Usable now: Instagram linked Reels ("next part" button, link from caption/menu) and YouTube Shorts "Related video" link. Meta "Series" tab and YouTube Shorts seasons are tests / partner-only.
- Keep the frame identical every episode (opener sound, accent colour, type, numbered cover badge) and make the substance new (footage, topic, hook). Never re-upload the same reel.
- Sound in the first 2 s gave the biggest brand lift in TikTok ads (System1, 887 ads); logo overlays reduced it. Sonic logo 0.5–1.5 s under the hook, optional 2–3 s version at the loop point.
- One repeatable format on a fixed weekday; test "would I binge this?".

**German speech-to-text (partial notes)**
- Open models are close on German read speech (~4–5 % WER): Parakeet-TDT-0.6B-v3, Canary-1B-v2, Whisper large-v3.
- Whisper's word timestamps are too loose for frame-exact cuts → forced alignment (WhisperX) or native-timestamp models.
- **Licence trap:** WhisperX's default German aligner (torchaudio VOXPOPULI_ASR_BASE_10K_DE) is CC BY-NC 4.0 (non-commercial). Use `jonatasgrosman/wav2vec2-large-xlsr-53-german` (Apache-2.0) via `--align_model` if we add WhisperX.
- Keyterm lists (KfW, BAFA, GModG, VANA): ElevenLabs Scribe (up to 1000, extra charge), Deepgram Nova-3, AssemblyAI keyterms_prompt.

**Still open:** CCD2 German implementation (credit-ad warning from 20.11.2026) — research stopped by the limit; check with lawyer/IHK.

## Sources

- **(R) Full report with every source link and the table of conflicts:** `reports/Short form reel editing curriculum.md`. Notes are in `research_notes/Short form reel editing curriculum/`.

- Hooks in the first 3 seconds:
  - https://www.capcut.com/create/short-form-video-hooks-first-3-second-patterns
  - https://dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9
- Pattern interrupts: https://www.capcut.com/create/pattern-interrupt-technique-short-form-video
- Shot alternation every 1–2 s: https://medium.com/@techwithlandon/want-over-70-retention-on-your-short-form-videos-heres-how-to-do-it-5ce7bae94a43
- J/L cuts:
  - https://www.adobe.com/creativecloud/video/discover/j-cut-and-l-cut
  - https://www.techsmith.com/blog/how-to-edit-videos-l-cuts-and-j-cuts/
- Punch-ins hide jump cuts: https://www.ssw.com.au/rules/video-editing-terms
- B-roll over weak moments: https://www.premiumbeat.com/blog/12-video-editing-tips-cutting-documentary/
- Sound recipes and layering:
  - https://jackrighteous.com/en-gb/blogs/ai-art-visuals-creatives/cinematic-hits-and-transitions-suno-sounds-guide
  - https://www.soundstripe.com/blogs/what-are-cinematic-riser-sound-effects
- Retention editing, new information every 10–15 s, don't over-edit:
  - https://vidpros.com/retention-editing-what-you-can-learn-from-mario-joos/
  - https://air.io/en/youtube-glossary/what-is-retention-editing
- Numbers on screen, one statistic per graphic, readable without sound:
  - https://fluxnote.io/guides/instagram-reels-personal-finance-strategy
  - https://dreamina.capcut.com/resource/motion-graphics-for-social-media
- Hormozi-style captions (reference only, not our style): https://www.choppity.com/tools/recreate-video-editing-style/alex-hormozi/
