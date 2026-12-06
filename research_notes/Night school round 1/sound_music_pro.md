# Professional Sound Design & Music Editing for Short-Form Vertical Video (2025–2026)

Scope note: These notes come from about 20 searches and page fetches on 2026-12-06. The licensing findings rely mostly on primary sources: GEMA, ElevenLabs, Pixabay, and the vendors' own pages. The craft findings (SFX, music editing, voice chain) rest mostly on vendor blogs and tutorials: CapCut, Epidemic Sound, Rode, MasteringBOX, Storyblocks and similar. Treat every number in those sections as a starting point to check by ear on a phone speaker, not as a standard. Some project context comes from the user's repository memory notes (vanatest), and each such item is labelled "(memory)". This is not legal advice.

## 1. How pro short-form editors pick and edit music (BPM, on/off-beat cuts, stems, loops, endings)

### Takeaway
Cut the strong visual moments (reveals, punchlines, title slams) on strong beats, and leave most other cuts on the speech rhythm rather than forcing every cut onto a beat. To fit a track to the picture, keep its real ending and move it to the last frame (backtiming). Loops are judged mostly on audio, so the seam should fall on a downbeat with a short crossfade. I found no reliable source that maps BPM to mood or gives a cuts-per-beat rule specifically for Reels.

### Cited Findings
- Map the edit to the music's structure: big moments on strong beats, camera or angle changes on secondary beats, title cards and slower moments on musical breaks — [CapCut, beat-sync for sports highlights](https://www.capcut.com/create/sports-highlight-editing-beat-synced-ai-reels)
- Not every beat needs a cut. The best beat-synced videos balance rhythm against narrative flow, and the content should drive the edit — [Opus Clip, AI beat-sync tools review](https://www.opus.pro/blog/best-ai-beat-sync)
- Timing tolerance is tight: cutting even a second early or late can kill the energy — [Skillshare: Make Music End Perfectly (Edi Liang)](https://www.skillshare.com/en/classes/make-music-end-perfectly-in-your-videos-sound-design-masterclass/825444400)
- Final Cut Pro's Beat Detection can cut a long track down to 30 s while keeping the track's final sting, which is the standard "keep the real ending" move — [Apple Final Cut Pro guide](https://support.apple.com/guide/final-cut-pro/ver65b55a2b7/mac)
- Smooth ending technique: drop a middle section and move the song's natural ending so it lands where the video stops — [PremiumBeat: cap your music tracks](https://www.premiumbeat.com/blog/cap-your-music-tracks-for-a-smooth-ending/)
- Make music fit a length by looping on the downbeat with a short crossfade at the seam — [Mubert blog](https://mubert.com/blog/how-to-make-music-fit-your-video-length-exactly)
- A seamless loop needs the final frame, motion, sound and on-screen context to lead back into frame 1. Audio is usually what gives a loop away — [CapCut, seamless loop techniques](https://www.capcut.com/create/seamless-loop-videos-continuity-techniques)
- End a loop on an emotional resolution point, not on the peak action (the example is cutting where a flame dies down, not where it ignites) — [CapCut, seamless loop techniques](https://www.capcut.com/create/seamless-loop-videos-continuity-techniques)
- Style reference from the user's sample reel: no music for the first ~5 s hook, then the music bed enters on a white flash about 20 dB under the voice. A deep boom on the big title reveal sits about 2 dB under the voice — (memory: project_immocare_editing_style.md)
- Existing house music for ImmoCare: energetic pop-house, ~123 BPM, no vocals, generated with ElevenLabs — (memory: project_immocare_video_editing.md)

### Inferences
- A practical rule set for talking-head reels: (a) cut speech on breath and pause points, not on beats; (b) put the 3–5 "event" moments (hook reveal, number reveal, CTA, logo) on downbeats or bar starts, nudging the music start by a few frames to line up the first event; (c) on a beat, put the visual cut 0–2 frames before the transient, a common editor habit that I could not source.
- Ending on a hit: backtime the music so its final downbeat or sting lands on the end card. If the track has no ending, place a short impact or sting SFX on the last cut and fade the bed out over 100–300 ms under it.
- Seamless loop for a reel that replays: make the last bar of music resolve into bar 1, keep the same harmonic content and energy, crossfade 20–80 ms at a zero crossing, and avoid a reverb tail or impact at the very end that would be cut off on replay.
- Stems: with stems (from a library or from separation), drop the drums or bass under dense speech and bring them back for the hook and CTA. This is more transparent than ducking the full mix.
- Rough BPM-by-mood guidance often used in practice (unsourced here): calm or trust at ~70–95 BPM, upbeat corporate or pop-house at ~110–128 BPM, high-energy or hype at ~128–150+ BPM.

### Gaps
- No authoritative source on BPM-by-mood ranges, or on on-beat versus off-beat cutting for retention. Only vendor blogs turned up.
- No data linking beat-synced cuts to retention metrics.

## 2. SFX layering recipes with numbers, and SFX density in high-retention edits

### Takeaway
Build hero SFX (impacts, whooshes) from 2–4 layers that each own a frequency slot: sub/body, character (~500 Hz–4 kHz), transient/top (4–12 kHz) and air (10 kHz+). Put a whoosh just before the impact. Use transition SFX only on cuts that carry weight (topic shifts, reveals), not on every cut. The sources give only loose level numbers, and none give a reliable "SFX per minute" figure.

### Cited Findings
- Layer blueprint for a hero impact or whoosh: transient/top at 4–12 kHz (attack, the "click"), character at roughly 500 Hz–4 kHz, air/texture at 10 kHz+ (sparkle, width) — [Pixflow, SFX layering](https://pixflow.net/blog/sound-effects-layering)
- A whoosh just before an impact adds movement, and a bass sweetener adds weight to hits — [ADSR Sounds, 10 tips](https://www.adsrsounds.com/mixing-tutorials/10-tips-for-impressive-sound-design/)
- Build whoosh and riser variants from one source: bounce copies at different pitches, reverse one for the riser, then layer them — [MusicRadar, 12 layering tips](https://www.musicradar.com/how-to/12-tips-and-tricks-for-layering-sounds)
- Add bite by layering the transient of a harsher sound (kick, thud) on top, or use a transient shaper on the attack — [MusicRadar](https://www.musicradar.com/how-to/12-tips-and-tricks-for-layering-sounds); [Epidemic Sound, 25 sound design tips](https://www.epidemicsound.com/blog/sound-design-tips-and-tricks/)
- To find a resonance, sweep a narrow bell boost of 12 dB or more, then cut the band that pops out. Carve EQ so layers fit together like puzzle pieces — [mastering.com, 9 fundamentals](https://mastering.com/the-9-fundamentals-of-sound-design/)
- For glue on an SFX or mix bus, about 2–4 dB of gain reduction — [mastering.com](https://mastering.com/the-9-fundamentals-of-sound-design/)
- Fast edits don't need an effect on every cut. Keep whooshes and hits for directional changes such as topic shifts and reveals — [CapCut, fast-cut audio pacing](https://www.capcut.com/create/fast-cut-video-audio-editing-tone-and-pacing); [Sonilo, transition sounds](https://sonilo.com/blog/guides/transition-effect-sound-video-edits)
- Duck the music briefly under a transition sound, then bring it back. Vendor suggestion: 1–2 dB duck at the moment of the cut — [Sonilo](https://sonilo.com/blog/guides/transition-effect-sound-video-edits); [MegaSFX blog](https://megamixai-mvp-backend.onrender.com/blogs/sound-effects-for-tiktok-and-reels-music)
- For phone speakers, high-pass a glitch SFX at ~180 Hz when it lands on a kick — [MegaSFX blog](https://megamixai-mvp-backend.onrender.com/blogs/sound-effects-for-tiktok-and-reels-music)
- Reference levels in the user's sample: impact ~2 dB under the voice and the loudest SFX; whooshes and risers on flashes and cuts; word-pop clicks and ticks "very quiet" — (memory: project_immocare_editing_style.md)

### Inferences
- Practical level ladder relative to the voice peak (my synthesis): hero impact −2 to −6 dB; whoosh/riser −8 to −14 dB; UI pops, ticks and blips on captions −18 to −26 dB, so they are felt rather than heard; music bed −15 to −22 dB under speech.
- Transient alignment: line up the impact's transient peak exactly on the cut frame. End a whoosh's swell 0–2 frames before the cut, or tail it into the impact. Check sample-level alignment between layers so the attacks don't smear (phase).
- Reverb tails: keep impact tails short (≈0.5–1.5 s) and fade them before the next line of speech. Long tails mask consonants on phone speakers.
- Stereo width: keep low layers (<150 Hz) and anything under the voice mono. Width belongs in the air and whoosh layers only. Most phone playback is mono or narrow, so check in mono.
- Density: for a ~25 s talking-head reel, ~4–8 "featured" SFX (hook impact, 2–4 transitions, number reveal, CTA sting) plus quiet caption ticks is consistent with the "only on cuts that matter" advice. This is an estimate, not a sourced figure.

### Gaps
- No credible source on typical SFX-per-minute in high-retention edits.
- Found no measured dB relationships from pro short-form editors. The numbers above are general mix guidance.

## 3. Voice chain for phone audio after AI isolation

### Takeaway
A standard dialogue chain works for isolated phone audio: high-pass (60–100 Hz), de-ess (4–12 kHz band, before the compressor if sibilance triggers it), corrective and presence EQ, 2:1–4:1 compression, an optional leveler, then a true-peak limiter. Deliver around −14 to −16 LUFS integrated with a ceiling of about −1 dBTP. Neither Meta nor TikTok publishes official loudness targets.

### Cited Findings
- High-pass starting range is 60–90 Hz for many adult voices — [MasteringBOX podcast mastering](https://www.masteringbox.com/learn/podcast-mastering). An engineer quoted by Mac Sales usually uses 80–100 Hz — [MacSales podcast mixing](https://eshop.macsales.com/blog/66337-plugins-processing-tips-for-mixing-podcasts/)
- A de-esser is a band compressor whose controls are frequency (tunable 4–12 kHz), amount, threshold and sensitivity. Compression ratio of 2:1–4:1 for spoken voice — [Rode, audio processing for podcasting](https://rode.com/en/about/news-info/a-guide-to-audio-processing-and-fx-for-podcasting)
- De-ess before compression when sibilance triggers the compressor. If a limiter is taking 5–6 dB off every sentence, revisit the mix. Use momentary LUFS to catch jumps — [MasteringBOX](https://www.masteringbox.com/learn/podcast-mastering)
- Chain order examples: de-esser, then EQ, then compressor — [B&H, podcast vocals](https://www.bhphotovideo.com/explora/audio/tips-and-solutions/7-tips-mixing-stellar-podcast-vocals). Or de-esser, then compressor, then dynamic EQ, then auto-leveler — [MacSales](https://eshop.macsales.com/blog/66337-plugins-processing-tips-for-mixing-podcasts/)
- Mix-level ranges: dialogue around −12 to −15 dB, music −18 to −22 dB — [Storyblocks audio tips](https://www.storyblocks.com/resources/tutorials/7-essential-audio-editing-tips)
- Ducking start point: 6–12 dB with 30–80 ms attack and 250–700 ms release. Over-ducking is the most common mistake — [CapCut, audio ducking](https://www.capcut.com/create/audio-ducking-for-clear-dialogue-in-video)
- Loudness: no official Meta or TikTok spec. Secondary sources say −14 LUFS ([OpenClip](https://openclip.app/learn/audio-normalization)) or −16 LUFS with −1 dBTP ([loudness-meter vendor guide](https://d1lex0gkhzvix9.cloudfront.net/tiktok-instagram-reels-loudness)), and one outlier gives −9 to −12 ([Soundplate](https://soundplate.com/why-music-sounds-quiet-on-instagram-reels/)). In 2023 Meta changed Reels and Stories audio encoding to give more volume — [Social Media Today](https://www.socialmediatoday.com/news/meta-updates-audio-encoding-for-reels-and-stories-to-provide-more-volume-co/647414)
- Existing pipeline: Demucs split, then ffmpeg highpass, afftdn, compressor, music −18 dB, loudnorm −14 LUFS. ElevenLabs voice isolator is available — (memory: project_immocare_video_editing.md)

### Inferences
- Suggested chain after AI isolation (ElevenLabs isolator or Demucs vocals), with starting values I synthesized:
  1. De-click / de-crackle, light, only if isolation left "warbles" or clicks. Avoid stacking a second denoiser (afftdn) on already-isolated audio, because double denoising causes the underwater, phasey artifacts.
  2. HPF at 80 Hz, 12–18 dB/oct, or up to 100–120 Hz for thin phone mics with handling rumble.
  3. Corrective EQ: −2 to −4 dB around 200–400 Hz for phone boxiness, a gentle +1.5 to +3 dB presence boost at 2.5–5 kHz, and an optional +1 to +2 dB shelf at 10–12 kHz if isolation dulled the top.
  4. De-ess at 5–8 kHz for most voices, 3–6 dB of reduction on "s" sounds.
  5. Compressor at 3:1, attack 5–15 ms, release 60–150 ms, 3–6 dB gain reduction. Optionally a second fast stage or leveler for consistency.
  6. Saturation: subtle tape or tube, a few percent mix, to add harmonics that help the voice cut through on phone speakers.
  7. Limiter ceiling at −1 dBTP. Aim for about −14 LUFS integrated for the voice-led mix, with no more than 2–3 dB of limiting on peaks.
- Isolated-voice quality limits: AI isolation tends to remove room tone completely. Add a very low room-tone bed (or let the music cover the gaps) so jump cuts don't sound like dropouts.

### Gaps
- No source specific to processing phone audio after AI isolation. The values above are adapted from podcast and dialogue guidance.
- No sourced saturation settings for dialogue.

## 4. Legal sourcing of music and SFX for a German company account

### Takeaway
For a German company, the Instagram or TikTok "general" music library is not cleared for business posts. GEMA says commercial use of it is not permitted, and the 15-second myth does not apply. The safe options are:
- **Meta Sound Collection:** royalty-free and allowed commercially, but only inside Meta products.
- **A business-tier subscription:** for example Epidemic Sound Business, Artlist Business, Uppbeat Business or Musicbed business tiers, with the plan matched to the company's size and turnover.
- **CC0 audio:** Freesound CC0 or the Pixabay Content License, both usable commercially without attribution.
- **AI-generated audio:** ElevenLabs music and SFX, but only on a plan whose eligibility covers an entity.

Note that the ElevenLabs Music terms limit Free through Pro to "individual use only".

### Cited Findings
**GEMA / German law**
- GEMA: the Instagram music library right applies only to music used "exclusively on Instagram and only for personal content". Using it for commercial purposes "is, however, not permitted". GEMA's licence through ICE covers private individuals and non-commercial creators. Other rightsholders (labels, publishers, other collecting societies) may enforce separately. GEMA also says "licence-free music" is a misnomer because that music is still copyrighted — [GEMA: Music on Instagram](https://www.gema.de/en/w/instagram-this-is-allowed)
- GEMA help centre: if you use music in reels or stories as a business, it is not considered private — [GEMA help: social media](https://www.gema.de/en/help/users/use-music/social-media-websites)
- German law-firm and trade-association guidance: businesses should not use the Instagram music library, the 15-second rule applies only to non-commercial use, and "lizenzfrei" music still needs both publishing and master rights covered — [Händlerbund](https://www.haendlerbund.de/de/ratgeber/marketing/musiknutzung-instagram); [WBS Legal](https://www.wbs.legal/medienrecht/wann-duerfen-unternehmen-musik-auf-instagram-und-co-nutzen-65089/); [e-recht24](https://www.e-recht24.de/artikel/urheberrecht/13142-musik-auf-instagram-abmahngefahr-wegen-urheberrechtsverletzung.html)
- GEMA also has a page on private versus commercial TikToks — [GEMA TikTok help](https://www.gema.de/en/hilfe/musiknutzer/musik-nutzen/filme-werbung-internet/tiktoks-privat-und-kommerziell)

**Meta Sound Collection**
- 14,000+ royalty-free tracks and sounds, described as safe for Reels and Stories and usable for commercial purposes such as ads. It is available in Ads Manager — [Music Business Worldwide](https://musicbusinessworldwide.com/meta-offers-royalty-free-music-library-to-instagram-reels-advertisers)
- The licence covers commercial and non-commercial use, but only in content on Meta products, so a track can't be reused on YouTube, TikTok or a website. Business accounts see Sound Collection as their primary option in the music picker — [Lilach Bullock](https://www.lilachbullock.com/meta-sound-collection/); [Third Chair explainer](https://usethirdchair.com/blog/meta-sound-collection-explained-for-brands-and-rights-holders). These are secondary sources, and I could not retrieve Meta's primary terms text.

**Epidemic Sound**
- The Business plan targets SMBs. Brands under US$10M turnover fit Pro or Business, and larger ones need Enterprise. It covers digital ads, social campaigns, podcasts, and influencer use up to 10 per month. It excludes out-of-home advertising, livestreams and radio. Content soundtracked after the subscription lapses is not cleared. Sources disagree on the channel limit: 1 versus 3 monetized channels per platform — [Epidemic Sound business licensing](https://www.epidemicsound.com/how-it-works/business-music-licensing/); [Business plan help](https://help.epidemicsound.com/hc/en-us/articles/33405023521554-Business-Plan)

**Artlist**
- The Social licence is for individual creators and does not cover commercial or client work. Paid media needs Pro. Companies with more than 50 employees, or needing more than 7 seats, must use Max Business or Enterprise. Older documents say 100 employees. Licences are valid forever for content made during the subscription — [Artlist licence](https://artlist.io/help-center/privacy-terms/artlist-license); [Business Terms](https://artlist.io/help-center/privacy-terms/business-terms-of-use)

**Uppbeat**
- Business plan is required for companies with more than 5 employees, or for paid ads and client work. Its blog says any organisation with more than one member, a conflicting threshold. It covers online and open-distribution content including paid ads, but not broadcast advertising, events or film. YouTube channel safelisting is available — [Uppbeat commercial licenses](https://uppbeat.io/commercial-licenses); [Uppbeat Business & Team licence](https://uppbeat.io/uppbeat-business-team-license)

**Musicbed**
- A free "Small Business" subscription for companies with 500 or fewer employees is reported, covering social, podcast and client work. This comes from a Musicbed partner page via a third party. The Personal tier is described as excluding advertising and corporate use. Sources conflict on pricing and on whether the licence survives cancellation — [friends.musicbed.com](https://friends.musicbed.com); [licenseorg Musicbed guide](https://licenseorg.com/guide/music-audio/musicbed)

**Pixabay**
- Content License: free, commercial use allowed, no attribution required, and modification allowed. Prohibited: standalone redistribution or sale, trademark use, and misleading use. The user must check third-party rights. The summary page says nothing on Content ID — [Pixabay license summary](https://pixabay.com/service/license-summary/)

**Freesound**
- Three licences are in use: CC0 (commercial use, no attribution), CC BY (commercial use, attribution required) and CC BY-NC (no commercial use, so not for a company account) — [Freesound FAQ](https://www.freesound.org/help/faq); [Wikipedia: Freesound](https://en.wikipedia.org/wiki/Freesound)

**ElevenLabs Music**
- Current model terms table: Free through Pro are eligible for "Individual Use Only". Scale is open to individuals and entities with fewer than 10 employees. Business is open to entities with fewer than 50 employees. Enterprise has no restriction. All plans permit online and offline commercial use except film, TV, radio and games, and Enterprise Music permits all.
- Attribution ("Eleven Music") is required on Free, which also has no downloads. Building a music library or reselling output is prohibited — [Eleven Music model-specific terms](https://elevenlabs.io/eleven-music-model-specific-terms)
- A help-centre statement says the Free plan has no commercial licence. An older v1 terms page dated before 21 Nov 2025 is archived, so the terms have changed — [ElevenLabs music terms](https://elevenlabs.io/music-terms); [archived v1](https://elevenlabs.io/eleven-music-v1-terms-archived-nov-21-2025)

**ElevenLabs SFX**
- Commercial use is allowed "only where your plan permits commercial use". Rights apply only to output combined with other material. Selling SFX on their own, or putting them into "any sound, sample, effects, or music library", is prohibited — [ElevenLabs Sound Effects terms](https://elevenlabs.io/sound-effects-terms)
- The user's ElevenLabs account shows tier "payg" (pay-as-you-go) as of 2026-12-01. It was Starter earlier — (memory: project_immocare_video_editing.md)

### Inferences
- **Decision rule for a German company account:**
  1. Never use the Instagram or TikTok general music library or trending sounds on company posts.
  2. Meta Sound Collection is acceptable for posts that stay on Instagram and Facebook only. If the same video is cross-posted to TikTok, YouTube or the website, use a direct licence instead.
  3. A direct business subscription gives cross-platform clearance and the least claim friction, so keep a licence certificate per track.
  4. CC0 and Pixabay audio are free fallbacks. Keep a screenshot of the licence or source page at download time, since uploads can be relicensed or removed.
- **ElevenLabs flag for this project:** the music terms limit Free through Pro to individual use. If the reels are made for and published by companies (ImmoCare4U, VANA), the company use probably needs a Scale plan (under 10 employees) or Business plan (under 50 employees). Whether the "payg" tier counts as an entity-eligible plan is not stated in the pages I read. Check the account's plan terms before treating the existing ElevenLabs music library as cleared for business use.
- **AI music:** no human authorship means it is probably not copyrightable for the user, so it is hard to stop others reusing it, but it is still usable under the vendor's licence. Some vendors require AI labelling on streaming platforms ([Eleven Music terms](https://elevenlabs.io/eleven-music-model-specific-terms)).

### Gaps
- Could not retrieve Meta's primary Sound Collection terms text. The Instagram help page returned empty.
- I checked current pricing for none of the services. Musicbed terms conflict across sources.
- Did not find GEMA tariff details for companies licensing music directly for social posts. One guide says the standard tariffs don't cover Reels; that is unverified.
- ElevenLabs "payg" tier eligibility (individual versus entity) is unverified.

## 5. Tools and workflows in 2026: AI SFX generation and stem separation, with quality limits

### Takeaway
Stem separation is good enough for voice/music splits and for pulling stems to restructure a track. Open models (HTDemucs and the newer BS-Roformer family) score roughly 8–9 dB SDR on standard benchmarks, which still leaves audible bleed and artifacts on dense mixes. AI SFX generation (for example ElevenLabs text-to-sound) is cheap and fast but cannot be resold as a library, and output must be combined with other material.

### Cited Findings
- HTDemucs (base) scored mean SDR 8.38 dB on MUSDB in a March 2026 benchmark, with a top tier averaging 9.44 dB and the lowest tier 7.22 dB — [DEV: HTDemucs vs BS-Roformer vs Spleeter 2026](https://dev.to/codesugar_lin_037a57b06a4/htdemucs-vs-bs-roformer-vs-spleeter-a-2026-audio-source-separation-benchmark-2ll8)
- The BS-Roformer family has taken over the separation leaderboards in 2025–2026. MDX-Net is strong on instrumentals — [mixinggpt overview (vendor-style)](https://mixinggpt.com/blog/best-ai-stem-separation-tools-2026); [stemsplitter models page](https://stemsplitter.github.io/demucs-mdxnet-htdemucs-models)
- The original Demucs repo has been read-only since 1 Jan 2025 — [stemsplitter, Spleeter vs HTDemucs](https://stemsplitter.github.io/research/spleeter-vs-htdemucs)
- Vendor benchmarks (Music.AI, StemSplit, DJ.Studio) are self-reported and some are based on as few as 3 tracks — [Music.AI benchmarks](https://music.ai/blog/research/source-separation-benchmarks/); [MusicRadar test of 11 tools](https://www.musicradar.com/music-tech/i-tested-11-of-the-best-stem-separation-tools-and-you-might-already-have-the-winner-in-your-daw)
- Measured ElevenLabs costs for this project: 20 s music (eleven_music_v2_5) ≈ 900 credits ≈ $0.33, one SFX (eleven_text_to_sound_v3) ≈ 17 credits ≈ $0.006. The user already has a reusable ImmoCare music and SFX set — (memory: project_immocare_video_editing.md)
- ElevenLabs SFX licence: output must be combined with other material, and must not be redistributed as a library — [ElevenLabs SFX terms](https://elevenlabs.io/sound-effects-terms)

### Inferences
- Separating a licensed track to get stems is a modification. Check that the licence allows edits: most stock licences do, and Pixabay explicitly allows modification. Never separate commercial chart songs to "clean" them for business use, because the rights problem remains.
- Quality limits to plan around:
  - Separated vocals from music-heavy phone audio can sound smeared or "underwater". Isolated voice loses room tone.
  - Generated SFX can have weak transients or a dull top, so layer a real CC0 transient (click, snap) on top.
  - AI music can have structure drift, so generate with an explicit BPM and pick tracks with clear 4- or 8-bar phrasing to make beat edits and loop points easier.

### Gaps
- No independent quality benchmark found for AI SFX generators (ElevenLabs, Stable Audio, Adobe Firefly SFX and others).
- No RoEx data found.
