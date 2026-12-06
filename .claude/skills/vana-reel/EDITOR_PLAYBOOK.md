# Editor playbook: what an experienced short-form editor does, as rules for this pipeline

These rules are distilled from editing courses and guides (sources at the end) and turned into rules for our pipeline. Rules marked **[gate]** are checked automatically by `vana_qc.py`. The others you check by eye on the contact sheets.

How to use this file:
- Read it before step 2 (edit) and again before step 5 (camera and captions).
- When the user gives feedback, add it here as a rule, with the date.

## 1. Hook (the first 1–3 seconds decide the view)

- **[gate `pacing`]** The first graphic or key word is on screen by **1.0 s**. Viewers decide in roughly 2–3 seconds.
- The first sentence is the question or the claim, not an introduction. If it takes more than 3 s to reach the point, cut it or start later in the sentence.
- Open with the loop question, so the end runs back into the start (house style).
- Give the hook its own premium motion. Example: the 40.000 odometer with the window facade in Leerstand v17.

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

## 3. Cutting a talking head

- Make jump cuts invisible with **punch-ins**: the next piece starts at a different zoom. The shot camera does this, so never cut twice at the same zoom.
- **J/L cuts:**
  - When the next shot or graphic belongs to the next sentence, let its sound lead by 2–4 frames (J cut).
  - Graphics already enter about 0.04 s before their word, which is the visual version of the same rule.
  - Whooshes sit at the cut − 0.05 s.
- Cut every pause, breath, "ähm" and restart. Use the silence trim (−40 dB, at least 0.10 s left after the margins) and the micro-cut rule: no cut inside a silence shorter than 0.22 s.
- Where he looks at his notes, or a take is weak but the words are needed, cover it with a full-screen scene or B-roll. Never show the bad take.

## 4. Numbers and text (finance and real estate)

- **[gate `pacing`]** **Every spoken number is on screen.** Numbers that are only heard are forgotten; numbers on screen get screenshotted.
- **One number per graphic.** For a calculation with several numbers, use one card that builds row by row on the spoken word (the Leerstand v17 `Ledger`), not several captions.
- Make the strongest number per video a custom motion: the `Months` track, `Co2`, an odometer.
- The video must work **with the sound off**: the captions carry the whole argument.
- Use comparisons as graphics: before/after, Miete vs. Einkauf, with a strike-through on the wrong answer (`strike`).
- Finance content: offer the user a short **disclaimer line** for the post or the end ("Keine Anlage- oder Steuerberatung"). This is their decision; ask once per new topic.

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

## 6. Look

- Natural warm skin, a slight push-in inside each shot, and motion blur only on zooms (**[gate `grade`]**: ghosting check).
- Use brand colours only: cream, ink, teal and dark blue. A graphic's accent colour carries meaning: teal = positive or key, dark blue = cost.
- Graphics come in fast (0.3 s), never sit still, and leave fast. A single graphic lasts at most 1.8 s, except a building card whose rows keep arriving.

## 7. Workflow habits of good editors

- Before cutting, write the story in one sentence and mark the 3 beats: hook → problem/numbers → turn → call to action.
- Watch the result once **muted** (are the captions enough?) and once **eyes closed** (is the sound enough?). Here that means the contact sheet plus the Whisper listen-check.
- Keep a reference library: when the user sends reels they like, measure them (cuts per second, caption style, number of SFX, colours) and add the numbers here.

## Sources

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
