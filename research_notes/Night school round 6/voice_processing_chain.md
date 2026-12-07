# Professional voice processing chain for a male talking-head voice (phone/lav, untreated room) — implementable in ffmpeg/numpy/scipy

Scope note: 14 web lookups. The sources are trade guides from Rode, iZotope, Apple, Antares, The Podcast Host, Acast and tutsplus, plus the ffmpeg docs, AES/Apple loudness documents (through secondary write-ups), forum threads, and some vendor pages. I found no single "consensus spec" document from a top engineer. Most numbers below are starting points that the sources themselves say to tune by ear.

## 1. Order and starting settings for each stage (consensus and conflicts)

### Takeaway
The settings people broadly agree on are:
- HPF at 80–100 Hz.
- A gentle mud cut somewhere in 100–300 Hz.
- Compression at 2:1–4:1 with fast attack (1–5 ms, some say up to 10 ms), about 3–6 dB of gain reduction, and makeup gain equal to the reduction.
- De-essing for a male voice somewhere in 3–6 kHz, centred around 5–6 kHz.
- A true-peak ceiling of −1 dBTP.

For repair, de-reverb before de-noise, and keep both subtle. Sources disagree on de-esser placement (before or after compression), on compressor release time (10–30 ms vs about 100 ms), and on the loudness target (−14 vs −16 vs −18 LUFS).

### Cited Findings
**High-pass**
- Several sources recommend an HPF between 80 and 100 Hz to cut rumble. Another source says 80–130 Hz. One source recommends a 48 dB/oct slope at 100–200 Hz, which is aggressive and conflicts with the others. — [search summary of podcast EQ guides incl. Rode/B&H/macsales](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting); [Finchley EQ guide](https://www.finchley.co.uk/finchley-learning/visual-podcast/audio-engineering-in-a-professional-podcast-post-production-tools-equalizers)
- Rode gives these speech bands: fundamental/body 85–250 Hz, vowels 350 Hz–2 kHz, consonants 1.5–4 kHz, sibilance 4–7 kHz. Rode gives no dB values and no HPF frequency. — [Rode guide](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting)

**Subtractive EQ (mud/boxiness)**
- To reduce boominess, adjust the 100–250 Hz range; "especially with male voices, a slight cut here could be helpful". No source I found gave 250 Hz specifically as a fixed setting. — [B&H podcast mixing tips](https://www.bhphotovideo.com/explora/node/121956)
- An iZotope podcast tutorial uses dynamics to tame resonances around 200–300 Hz. — [iZotope, 8 common podcast issues](https://www.izotope.com/en/learn/how-to-fix-8-common-podcast-audio-issues)
- Rode's Logic preset cuts around 20–250 Hz with slight boosts from 1 to 20 kHz. Rode gives no dB values. — [Rode](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting)
- No source I fetched gave numeric settings for the "nasal ~1 kHz" cut or for a presence/air boost (dB, Q). → see Gaps.

**De-noise / de-reverb (repair)**
- iZotope says to apply "a subtle amount of Dialogue De-reverb first, then … a subtle amount of Voice De-noise". Addressing reverb before noise "helps you avoid unseemly artifacts". — [iZotope](https://www.izotope.com/en/learn/how-to-fix-8-common-podcast-audio-issues)
- iZotope over-processing checks:
  - If you hear voice in "Output noise only" mode, you are removing too much.
  - Don't de-noise too much, because later compression and EQ will expose noise.
  - Audition the de-noise on a temp bus with a compressor and limiter before committing.
  — [iZotope](https://www.izotope.com/en/learn/how-to-fix-8-common-podcast-audio-issues)
- RX Dialogue De-reverb has two controls: Reduction (how much gain is applied to the separated reverb) and Sensitivity (how much of the signal is classed as reverb). It needs no learned profile. — [RX8 Dialogue De-reverb docs](https://s3.amazonaws.com/izotopedownloads/docs/rx8/en/dialogue-de-reverb/index.html)

**Compressor**
- Scott Burton's voiceover guide gives:
  - Threshold 6–12 dB below the average level, which is usually −20 to −30 dB (reference −26 dB).
  - Ratio 2:1–4:1 (reference 3:1).
  - Attack 1–5 ms (reference 1 ms; 10 ms as a setup starting point).
  - Release 10–15 ms, up to about 30 ms.
  - Gain reduction 3–10 dB, aiming for about 6 dB. Makeup gain equal to the gain reduction.
  - Recording level about −18 dBFS average, with peaks at −6 to −12 dBFS.
  - If every word sounds squashed, raise the threshold. A too-fast attack flattens the voice.
  — [Burton gist](https://gist.github.com/scottburton11/3222152)
- Other guides say release "around 100 ms is usual" (conflicts with Burton's 10–15 ms). They advise shortening the release until pumping stops and lengthening it if the voice sounds spiky. 4:1 is "often the most reasonable". — [tutsplus voice compression guide](https://music.tutsplus.com/a-master-guide-to-voice-compression-how-to--compress-voice-recordings--cms-25105t); [The Podcast Host](https://www.thepodcasthost.com/equipment/how-to-use-compression/)
- Rode recommends a ratio of 2:1–4:1, a "quite fast" attack, a soft knee, and a gate example threshold of −40 dB. — [Rode](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting)

**Serial compression**
- Stage 1 is fast, with a high ratio (about 12:1), fast attack and fast release. Set its threshold so it does only 2–3 dB of gain reduction on the loudest peaks. Stage 2 has a slow attack and a medium ratio (4:1–8:1), set by ear. The classic pairing is a fast FET (1176) into a slow opto (LA-2A). — [MusicRadar](https://www.musicradar.com/how-to/how-to-chain-multiple-compressors-on-a-vocal-track); [Nail The Mix](https://www.nailthemix.com/?p=15223); [Waves](https://www.waves.com/how-and-why-to-use-serial-compression)
- Caveat: these are music-vocal sources. The ratios for the slow stage vary between sources (2:1 to 8:1).

**De-esser placement (conflict)**
- One engineer's chain runs channel strip → de-esser → compressor → dynamic EQ. Other guides put the de-esser after the compressor, or last, because compression raises sibilance. — [macsales podcast processing tips](https://eshop.macsales.com/blog/66337-plugins-processing-tips-for-mixing-podcasts/); [Rode](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting)

**Limiter / loudness** → see section 4.

### Inferences
- A defensible chain for an implementation is:
  1. **HPF**: 80 Hz, 12–18 dB/oct. Go up to 100 Hz if the voice is deep and boomy.
  2. **Repair**, only if needed:
     - de-reverb, subtle
     - then de-noise, subtle (afftdn nr 6–12 dB, or an AI isolation blend; see section 3)
  3. **Subtractive EQ**, cut only:
     - −2 to −4 dB around 200–350 Hz, Q about 1–1.5
     - optionally −1 to −3 dB around 500–800 Hz for boxiness, or around 1 kHz for nasality, but only if measured excessive
  4. **Compressor 1** (peaks): about 6–10:1, attack about 1–3 ms, release about 30–60 ms, 2–3 dB of gain reduction on peaks.
  5. **Compressor 2** (levelling): 2–3:1, attack about 10–20 ms, release about 100–200 ms, 2–4 dB average gain reduction, soft knee.
  6. **De-esser**: 5–7 kHz band, 3–6 dB of reduction on "s".
  7. **Additive EQ**:
     - presence +1 to +3 dB, wide, around 3–5 kHz
     - air shelf +1 to +2 dB at about 10–12 kHz, only if the de-noise dulled the top
  8. **Limiter / loudness**: true peak −1 dBTP, integrated −14 to −16 LUFS.

  The cut/boost dB values in steps 3 and 7 are my synthesis of common practice. No fetched source states them.
- Putting the de-esser after compression and after the presence boost lets one stage handle sibilance that the earlier stages made worse.

### Gaps
- I found no authoritative numeric values for the nasal (~1 kHz) cut, the boxiness band (400–800 Hz), or the presence/air boost amounts. Only qualitative descriptions were available.
- I found no published per-stage settings from a named top podcast or broadcast engineer, only trade guides.

## 2. German voice specifics: sibilants (s / sch / z / ch) and plosives

### Takeaway
I found no German-specific engineering data. Acoustic phonetics gives the lowest spectral peaks of /s/ at 3.5–5 kHz, with most energy above 4 kHz. Engineering guides put male sibilance at 3–6 kHz (Apple, Wikipedia), centred around 5–6 kHz (Antares). German /x/ (the "ach" sound) has a broad peak that reaches about 6–7 kHz.

### Cited Findings
- Logic DeEsser 2 docs say: "sibilance in female voices occurs between 5–8 kHz and in male voices between 3–6 kHz". Find the actual peak with an analyzer. — [Apple support 102006](https://support.apple.com/en-in/102006)
- Wikipedia gives male sibilance at 3–6 kHz and female at 6–8 kHz. — [Wikipedia: De-essing](https://en.wikipedia.org/wiki/De-essing)
- Antares says to sweep 4–10 kHz on a passage with many "s" sounds. Male voices typically centre around 5–6 kHz and female around 7–8 kHz. The peak varies with the voice and the mic. — [Antares](https://www.antarestech.com/blog/what-is-a-de-esser-how-it-works-and-how-to-use-one-on-vocals)
- Rode puts sibilance at 4–7 kHz. Its example de-esser cutoff is tunable from 4 to 12 kHz. — [Rode](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting)
- Adult /s/ has its lowest spectral peaks at 3.5–5 kHz, with most energy above 4 kHz. Alveolar sibilants have a primary peak around 4–5 kHz. This is not German-specific. — [search summary of phonetics literature; PMC4457315](https://pmc.ncbi.nlm.nih.gov/articles/PMC4457315)
- One table lists a male /s/ peak frequency of 6360 Hz. The language of the speakers is unclear. — [PMC7242990 table](https://pmc.ncbi.nlm.nih.gov/articles/PMC7242990/table/T2)
- German [x]: the spectrum extends up to 1 kHz for males, followed by a broad high-amplitude peak extending up to 6–7 kHz. — [ICPhS 1995 German fricatives](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_1/p13.1_066.pdf)
- A German /s/ vs /ʃ/ spectral-moments study exists (cochlear-implant speakers vs normal-hearing speakers), but its values were not in the snippet. — [Neumeyer, Schiel & Hoole, ICPhS 2015](https://www.bas.uni-muenchen.de/forschung/publikationen/NeumeyerSchielHoole-ICPhS15.pdf)

### Inferences
- The following is general phonetics knowledge, not verified in a source this round. German "sch" /ʃ/ sits lower than /s/, typically with peak energy around 2.5–4.5 kHz. "z" in German is the affricate /ts/, so its sibilant part behaves like /s/, with a plosive /t/ onset. "ch" covers two sounds: /ç/ (ich), which is high and hissy, and /x/ (ach), which is lower. A single-band de-esser tuned to /s/ at about 5–7 kHz will under-treat a harsh "sch". If "sch" sounds harsh, use a second, gentler band at about 3–4.5 kHz, or a broadband (split-band) de-esser.
- German has frequent aspirated /p t k/ and word-initial /pf/. Plosive pops show up as low-frequency bursts below about 150 Hz. The HPF at 80–100 Hz plus a fast peak compressor handles most of them. A remaining pop can be fixed with a short, local, steep HPF (about 150–200 Hz) on that burst. That fix is an inference; I found no source for it this round.

### Gaps
- I found no source with German male /s/, /ʃ/, /ts/ or /ç/ peak frequencies in kHz. The ICPhS 2015 full text might have them.
- I found no German-specific plosive guidance.

## 3. Restoring naturalness after AI voice isolation (ElevenLabs / Adobe Enhance)

### Takeaway
All the sources point the same way. Lower the isolation strength, or blend the original back in, until the "underwater", metallic or swirly artifacts disappear, and keep some real room tone. I found no published, dialogue-specific blend percentage. The only numbers are a music parallel-processing rule of 15–30% and Adobe's own advice not to run at 100%.

### Cited Findings
- Adobe: the v2 Strength slider (Sound Lift model) "allows you to balance speech clarity with ambient noise. Keeping Enhance Speech at 100% can make the recording sound unnaturally perfect." — [Adobe Podcast guide](https://podcast.adobe.com/en/guides/how-enhance-speech-can-improve-your-recording-sound-quality)
- Adobe forum posts:
  - Users report "jumps of metallic or weak sound in the middle of the recording". The moderator's answer is to adjust the strength %.
  - Others report "compression artifacts and … swirly dynamics" on over-denoised sources, and voices "mangled" badly enough that they reverted to the original.
  - One thread reports the slider jumps hugely between 0% and 1%. This is anecdotal.
  — [Adobe community](https://community.adobe.com/t5/adobe-podcast-discussions/enhance-speech-v2-is-here/m-p/15010319); [Adobe community 2](https://community.adobe.com/t5/adobe-podcast-discussions/adobe-podcast-enhance-got-worse/m-p/14151104)
- "Underwater" sounds are a typical side effect of aggressive separation. Prefer balanced models over maximum isolation. — [studyraid](https://app.studyraid.com/en/read/110272/5017331/set-realistic-separation-expectations)
- Hollow or underwater artifacts mean the cleanup is too strong. Dropping one notch (Strong → Medium) often restores the voice, and a little audible room tone sounds better than a lifeless voice. This is a competitor's help page (Mubert Cast), so weigh it accordingly. — [Mubert Cast docs](https://mubert.com/tools/cast/docs/sounds-robotic.md)
- Duke DDMC test of ElevenLabs Voice Isolator:
  - A close mic gave no audible artifacts and sounded "natural and unchanged".
  - A phone about 1–1.5 ft away gave an "Elmer Fudd-like" tonal colouration, artifacts and some unintelligible passages.
  - The author's conclusion is that it "would work great with a lav mic".
  — [Duke DDMC review, Feb 2026](https://sites.duke.edu/ddmc/2026/02/20/elevenlabs-vocal-isolation-real-world-test-review/)
- Music parallel-processing rule: start a parallel signal at about 20% and adjust within 15–30%. This is not a dialogue recipe. — [Sonarworks](https://www.sonarworks.com/blog/?p=12839)
- iZotope: match ambience/room tone before de-noising, otherwise de-noised clips sound too different from each other. — [iZotope](https://www.izotope.com/en/learn/how-to-fix-8-common-podcast-audio-issues)

### Inferences
- Practical numpy recipe, which is my synthesis and not sourced:
  - Time-align the isolated and original tracks. AI tools can add latency, so cross-correlate the two.
  - Mix out = isolated + g·original, with g starting at about −12 to −18 dB (roughly 12–25% amplitude). Raise it until the swirly or metallic quality is masked. Stop when the room noise becomes distracting.
  - Alternatively, blend only the high band. Isolation tends to dull or smear content above about 6–8 kHz. Mix in the original's band above about 4–6 kHz at about −10 dB, or apply a +1 to +3 dB high shelf at 8–10 kHz to the isolated track.
  - Fill dead-silent gaps with a constant bed of room tone taken from a quiet section of the original, at about −55 to −65 dBFS. That stops the "vacuum" effect between words, where isolation gates to digital silence.
- Isolation artifacts are worst on distant phone audio. Better mic placement helps more than any post-processing.

### Gaps
- I found no professional-engineer source that gives a dialogue-specific dry/wet blend percentage or a room-tone level in dBFS.
- I found no published objective metric for detecting "underwater" or metallic isolation artifacts.

## 4. Objective quality measurement: loudness, LRA, spectral balance, crest factor, sibilance

### Takeaway
Loudness targets:
- **Instagram / TikTok**: no official target exists. The common recommendation is −14 LUFS integrated at −1 dBTP. One vendor preset uses −16.
- **YouTube**: about −14 LUFS. YouTube turns loud uploads down and does not boost quiet ones.
- **Apple Podcasts**: −16 ±1 LUFS (official).
- **AES TD1004/TD1008**: −18 LUFS for speech.

I found no speech LRA target beyond loudnorm's default of 7 LU and EBU R128's 20 LU broadcast limit. The only spectral reference I found is the IEC 60268-16 speech curve at −6 dB/oct.

### Cited Findings
- Per-platform targets:
  - Spotify: −14 LUFS, −1 dBTP (−2 dBTP if the master is louder than −14). Official.
  - Apple Podcasts: −16 ±1 LUFS, −1 dBTP. Official. Mono sources read about −19 LUFS.
  - YouTube: about −14 LUFS. Observed, not published.
  - Instagram/Facebook: no fixed target. Meta uses adaptive loudness (xHE-AAC). Observed behaviour clusters near −14.
  - TikTok: the same, unofficial.
  - Default advice for social deliverables: −14 LUFS / −1 dBTP.
  — [Forasoft LUFS targets 2026](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026); [Spotify](https://support.spotify.com/au/artists/article/loudness-normalization/)
- A vendor's Reels preset uses −16 LUFS / −1 dBTP, which conflicts with −14. — [vendor page](https://d1lex0gkhzvix9.cloudfront.net/tiktok-instagram-reels-loudness)
- AES TD1004 (2015) set a window of −16 to −20 LUFS and recommended −18 LUFS for speech. TD1008 (2021) gives speech −18 and music −16 where they are normalized separately. It also says to normalize speech 2–3 LU quieter than music, because BS.1770 reads speech as louder. — [Production Advice TD1008](https://productionadvice.co.uk/td1008/); [Telos](https://docs.telosalliance.com/docs/understanding-loudness-for-streaming-audio); [Forasoft](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026)
- iZotope suggests −18 LUFS integrated for podcasts, or −16 for a louder podcast. — [iZotope](https://www.izotope.com/en/learn/how-to-fix-8-common-podcast-audio-issues)
- EBU R128 s4: the loudness-to-dialogue ratio should be no more than 5 LU (cinematic mixes). R128's LRA limit of 20 LU is a broadcast reference. — [Forasoft](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026)
- Byrne et al. 1994 (JASA 96:2108–2120) measured the long-term average speech spectrum (LTASS) across 12 languages and found it similar across languages, which supports a "universal" LTASS. Level falls progressively above about 0.5 kHz. The IEC 60268-16 speech curve uses −6 dB/oct. The exact Byrne slope was not retrieved. — [Byrne et al. 1994](https://researchers.mq.edu.au/en/publications/an-international-comparison-of-long-term-average-speech-spectra/); [PMC2688776](https://pmc.ncbi.nlm.nih.gov/articles/PMC2688776)
- ffmpeg `astats` reports a Crest_factor (peak/RMS, as a ratio, not dB) and has a window `length` option (default 0.05 s). — [ffmpeg filters](https://ffmpeg.org/ffmpeg-filters.html)

### Inferences
- **Suggested QC metrics** (my synthesis; thresholds are heuristics, not sourced):
  1. **Loudness**: integrated LUFS within ±1 of target, true peak ≤ −1 dBTP. Measure with `ebur128=peak=true` or a loudnorm pass-1 JSON.
  2. **LRA**:
     - Processed talking-head speech for social typically lands at about 3–8 LU.
     - Above about 10 LU means it is under-compressed.
     - Below about 3 LU usually means it is over-squashed or the noise floor has been raised.
  3. **Crest factor** (peak/RMS over speech-only segments):
     - Raw speech is often about 15–20 dB.
     - Well-compressed speech is about 10–14 dB.
     - Below about 8–9 dB suggests over-limiting.
  4. **Spectral tilt**:
     - Fit a line to the 1/3-octave LTASS from about 500 Hz to 8 kHz. Compare it with the IEC −6 dB/oct reference or the LTASS shape.
     - Much flatter than about −4 dB/oct means harsh or over-bright.
     - Much steeper than about −8 dB/oct means dull, which is typical after AI isolation.
     - Also check that the 200–400 Hz band energy is not more than a few dB above the 1–2 kHz band (mud).
  5. **Sibilance ratio**:
     - Energy in 4.5–9 kHz divided by 0.5–4 kHz, computed on the frames with the highest high-band energy (the "s" frames) vs vowel frames.
     - Compare before and after de-essing. Aim to cut "s" peaks by about 3–6 dB without lowering the high band in non-sibilant frames.
     - Also compare short-term high-band peaks with the median.
  6. **Artifact checks for AI isolation**:
     - Spectral flux or "swirl" in the noise-floor sections: residual noise should be steady, not warbling. Measure the variance of the band energies in pauses.
     - Missing breaths, and pauses at digital silence (below −80 dBFS), mean the gating is too hard.
     - The high band (above 8 kHz) should not be suddenly lower than in the original.
- Measure on speech-only, gated segments. Pauses distort crest factor and LRA.

### Gaps
- I found no authoritative LRA target for short-form speech, and no published crest-factor or sibilance-ratio targets.
- I did not retrieve the exact Byrne LTASS slope (dB/oct) values.

## 5. ffmpeg filter equivalents and their pitfalls

### Takeaway
ffmpeg has every stage. Several filters do not work the way the analogue or plug-in equivalent does:
- `deesser` has no frequency or threshold parameter.
- `acompressor` threshold is linear, not in dB.
- `alimiter` auto-levels to 0 dB by default.
- `loudnorm` silently falls back to dynamic mode and upsamples to 192 kHz.
- `arnndn` needs an external model file.

### Cited Findings (all from [ffmpeg filters documentation](https://ffmpeg.org/ffmpeg-filters.html) unless noted)

**highpass / lowpass**
- `f`; `p` (poles, default 2); `t`/`w` (default 0.707q Butterworth).
- Slope is 6 dB/oct per pole, so the maximum is 12 dB/oct.
- Cascade several instances for steeper slopes.
- The highpass default is f=3000, so always set f.

**equalizer**
- `f`, `t` (h/q/o/s/k), `w`, `g` (dB), `mix`.
- The docs warn that positive gain can clip.

**highshelf / treble** (and lowshelf / bass)
- `g`, `f` (default 3000 Hz), `t`/`w`, `p`, `mix`.
- The docs say "Beware of clipping when using a positive gain."

**afftdn**
- `nr` 0.01–97 dB (default 12).
- `nf` −80 to −20 dB (default −50).
- `nt` noise type: white (default) / vinyl / shellac / custom.
- `bn`: custom 15-band profile.
- `tn`: track noise, off by default.
- `om` output mode: i / o / n. Use `n` to audition what is removed, the same check as iZotope's "output noise only".
- Also `rf` (residual floor, default −38 dB).

**anlmdn** (non-local means denoiser)
- `s` strength (default 0.00001), `p` patch (2 ms), `r` research (6 ms), `o` i/o/n, `m` smooth 11.

**arnndn** (RNNoise)
- `m` model is required. You must supply a model file.
- `mix` −1 to 1 (default 1). Use mix < 1 for a built-in dry blend. −1 lets you hear only the removed noise.

**agate**
- Defaults: threshold 0.125 linear, ratio 2, range 0.06125, attack 20 ms, release 250 ms.
- Signals shorter than the attack time pass untouched.

**acompressor**
- `threshold` is linear, 0.00097563–1 (default 0.125 ≈ −18 dBFS).
  - Convert from dB: thr = 10^(dB/20), e.g. −24 dB ≈ 0.063. You can also write values in dB inside the filter string, e.g. `threshold=-24dB`. That syntax is not in the fetched docs and needs verifying.
- `ratio` 1–20 (default 2).
- `attack` 0.01–2000 ms (default 20).
- `release` 0.01–9000 ms (default 250).
- `makeup` 1–64, a linear multiplier.
- `knee` 1–8 (default 2.83).
- `detection` rms/peak (default rms).
- `mix` 0–1, for parallel compression.

**adynamicequalizer**
- Can act as a frequency-specific de-esser or a dynamic mud control.
- Options:
  - `dfrequency`/`dqfactor`: detection band.
  - `tfrequency`/`tqfactor`/`tftype` (bell/lowshelf/highshelf): target band.
  - `threshold` 0–100; `ratio` 0–30; `attack` default 20 ms; `release` default 200 ms; `range` default 50.
  - `mode` cutbelow (default) / cutabove / boostbelow / boostabove.
  - `auto` disabled/off/on/adaptive.

**deesser**
- Only `i` (intensity 0–1, default 0, so it does nothing by default), `m` (treble ducking 0–1, default 0.5), `f` (amount of original frequency kept 0–1, default 0.5), and `s` (output mode i/o/e; e outputs the sibilance alone).
- There is no centre-frequency or threshold control. You cannot tune it to a German "s" or "sch" band. For tuned de-essing, use `adynamicequalizer` with mode=cutabove, dfrequency/tfrequency around 5500–6500 Hz, or a sidechain chain in numpy.

**alimiter**
- `limit` default 1 (linear).
- `attack` default 5 ms, which is also the lookahead delay.
- `release` default 50 ms.
- `asc`.
- `level` auto-leveling is ON by default and normalizes output to 0 dB. Set `level=disabled`, or it will push the output to full scale.
- `latency` compensates for the lookahead delay.
- The docs recommend 2x/4x upsampling (aresample) first for better peak handling.
- It is a sample-peak limiter, not a true-peak limiter.

**loudnorm**
- `I` −70 to −5 (default −24); `LRA` 1–50 (default 7); `TP` −9 to 0 (default −2).
- `measured_I`/`measured_LRA`/`measured_TP`/`measured_thresh`, plus `offset`.
- `linear` (default true) only applies if all measured_* values are given, the target LRA is ≥ the source LRA, and the gain would not push true peak above TP. "If any of these conditions aren't met, normalization mode will revert to dynamic."
- In dynamic mode the audio is upsampled to 192 kHz, so set `-ar`/`aresample` explicitly on output.
- `print_format=json` gives pass-1 stats.

**speechnorm** (speech-specific half-cycle normalizer)
- `p` (0.95), `e` (expansion 2), `c` (compression 2), `t` (threshold), `r`/`f` (raise/fall 0.001).
- The docs warn that raise set too high leads to distortion.

**dynaudnorm**
- `f` framelen (500 ms), `g` gausssize (31, odd), `p` peak (0.95), `m` maxgain (10), `s` compress (values < 3 may distort).

**dialoguenhance**
- Needs stereo input and outputs 3.0. It does not suit mono voice.

**astats**
- Reports Crest_factor (ratio), with a window `length` option.

**loudnorm in practice**
- Single-pass loudnorm pumps. Use two passes with `linear=true`, and check `normalization_type` in the pass-2 JSON, because it often falls back to dynamic silently. One user reports the fallback happened on all six TTS takes.
- In dynamic mode, pauses get louder and hiss becomes audible.
- Peak or plain gain normalization is always linear.
- [dev.to two-pass guide](https://dev.to/masonwritescode/two-pass-loudness-normalization-with-ffmpeg-loudnorm-the-right-way-1nm3); [ffmpeg-normalize docs](https://slhck.info/ffmpeg-normalize/usage/normalization-options/); [ffmpeg-user thread](https://ffmpeg.org/pipermail/ffmpeg-user/2022-March/054421.html)

### Inferences
- Robust final stage, so loudnorm never runs in dynamic mode:
  1. Do the dynamics yourself (compressors, then a limiter with `level=disabled`, with the ceiling set about 1.5 dB below 0 at 4x oversampling).
  2. Measure integrated LUFS (ebur128 or loudnorm pass 1).
  3. Apply a single static `volume=XdB` gain to reach −14 LUFS.
  4. Verify that true peak is ≤ −1 dBTP. If it is above, lower the limiter ceiling and repeat.

  Once the voice is compressed, the target LRA (e.g. 7–11) will exceed the source LRA, so linear mode works too.
- Example skeleton, unverified (not run, per constraints):
  `highpass=f=80:p=2,highpass=f=80:p=2, afftdn=nr=10:nf=-45, equalizer=f=280:t=q:w=1.2:g=-3, acompressor=threshold=0.1:ratio=8:attack=2:release=50:knee=2, acompressor=threshold=0.06:ratio=2.5:attack=15:release=150:knee=4:makeup=2, adynamicequalizer=dfrequency=6000:dqfactor=2:tfrequency=6000:tqfactor=2:tftype=bell:mode=cutabove:threshold=…:ratio=3:range=6, equalizer=f=4000:t=q:w=0.8:g=2, highshelf=f=10000:g=1.5, aresample=192000, alimiter=limit=0.84:attack=5:release=50:level=disabled, aresample=48000, volume=…dB`
  - The adynamicequalizer threshold units (0–100) are not explained in the docs excerpt, so it must be calibrated empirically.
  - The acompressor thresholds are linear (0.1 ≈ −20 dBFS, 0.06 ≈ −24.4 dBFS).

### Gaps
- I found no sources on arnndn/RNNoise artifact behaviour, or on which model file suits speech in a reverberant room.
- The ebur128 options and the adynamicequalizer threshold scale were not fully captured in the fetched excerpts.
- I did not verify whether acompressor accepts dB-suffixed values.
