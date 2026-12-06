# Colour Grading and Image Finishing of Phone Talking-Head Footage for Short-Form Reels (2025–2026)

Research note scope: these notes come from about 16 searches and fetches done in December 2026. YouTube was not opened. Searches for transcripts on recapio, sozai, gist.ly and glasp returned nothing usable, so no 2025–2026 tutorial by Cullen Kelly, Darren Mostyn or Casey Faris could be confirmed. The only Cullen Kelly material found is a Frame.io article from 2020 (updated 2023). The newest sources are a DaVinci Resolve Club guide (updated November 2026), an Imagen article (October–November 2026), Instagram's creator page (copyright 2026) and Meta engineering (2023). Older advice is marked **[OLDER]**.

## 1. Face exposure target and skin hue on the vectorscope; acceptable variation between shots

### Takeaway
There is no standard IRE value for faces. Current guides give 55–70 IRE for average or lighter skin and roughly 40–52 IRE for darker skin. A forum report says modern films and music videos often sit faces lower, at about 40–60 IRE, while 70–75 IRE was the older broadcast habit. For hue, skin should sit on or within a couple of degrees of the vectorscope skin line (about 11 o'clock, between R and Y), whatever the skin colour. No source gives a numeric saturation target.

### Cited Findings
- Average human skin falls between 55 and 70 IRE. Lighter skin is about 60–70 IRE. Darker skin often reads best at 40–52 IRE, and some sources say brown skin looks best at 48–52 IRE. The sources disagree on the darker band (40–52 vs 48–52) — [StudioBinder false color](https://www.studiobinder.com/blog/how-to-use-false-color-exposure/); [PremiumBeat](https://www.premiumbeat.com/blog/how-to-use-false-color-nail-skin-tone-exposure); [4K Shooters, dark skin and false color, 2022 [OLDER]](https://4kshooters.net/2022/12/11/how-to-get-optimal-exposure-for-dark-skin-tones-using-false-color); [Pixflow false color](https://pixflow.net/blog/false-color-video-exposure/)
- One source puts the "flesh line" at 55–60 IRE on the waveform. False colour usually shows 18% grey as green at about IRE 41–48 — [Videomaker false color](https://www.videomaker.com/how-to/shooting/how-to-use-false-color-in-your-next-project/); [RED false color](https://www.red.com/red-101/exposure-false-color-zebra-tools)
- Rule of thumb: about 10 IRE equals one stop, and 5 IRE is about half a stop. This is useful for setting a tolerance between matched shots — [Pixflow](https://pixflow.net/blog/false-color-video-exposure/)
- **Conflict:** a Creative Cow thread says many recent films and music videos put skin at 40–60 IRE, compared with the older 70–75 IRE convention. An Adobe community answer gives 40–70 IRE and calls it "very scene dependent" — [Creative Cow](https://creativecow.net/forums/thread/white-skin-not-at-70-75-ire-but-looks-fine/); [Adobe Community](https://community.adobe.com/questions-729/lumetri-basic-questions-1336877)
- Exposed skin of all ethnicities forms a line along the –I axis (the skin tone line) on the YUV vectorscope. You can isolate the face with a crop or mask to read it — [Adobe Premiere tutorial](https://www.adobe.com/learn/premiere-pro/web/correct-skin-tones)
- The skin line sits at about 11 o'clock, between the R and Y targets — [Videomaker vectorscopes](https://www.videomaker.com/how-to/editing/color-correction/what-are-vectorscopes-and-why-are-they-important/)
- Tolerance: for natural skin, keep it within a couple of degrees of the line (Larry Jordan, quoted in an Apple forum thread **[OLDER]**). In FCP's Color Board reference frame, the indicator is about 15° from red toward yellow, where red is 0° and yellow is 60°. That frame differs between apps, so this number cannot be compared with angles from other scopes — [Apple Discussions](https://discussions.apple.com/thread/5080826)
- Skin is a spread, not a point. Aim to cluster it around the line, use the scope as a guide, and accept that stylised looks may sit off the line — [No Film School](https://nofilmschool.com/color-grading-skin-tone-secrets)
- Cullen Kelly: skin that is too saturated or too red looks blotchy, and skin that is too desaturated or too yellow looks pale or unwell. His Hue vs Hue tweaks move the orange-yellow patch about 7–8° up and the orange patch about 5–6° down, compressing hues toward the skin line. Neutral skin should sit on the indicator — [Frame.io, Cullen Kelly, 2020, updated 2023 [OLDER]](https://blog.frame.io/2020/10/05/skin-tones-in-davinci-resolve/)
- Hue and saturation matter most for skin. Contrast and brightness come a "distant third" — [No Film School](https://nofilmschool.com/color-grading-skin-tone-secrets)

### Inferences
- A practical house rule from the sources: put the speaker's forehead and cheek highlight at about 60–70 IRE for light skin and 45–55 IRE for darker skin, and keep the skin cluster within about ±2–3° of the skin line. Between cuts of the same setup, keep face exposure within about ±3–5 IRE, which is under half a stop. This tolerance is my derivation from the 10 IRE ≈ 1 stop rule, not a published standard.
- Because the vectorscope angle is defined differently in each app, a course should teach "on the line, within a couple of degrees" rather than an absolute number of degrees.

### Gaps
- No source gave a numeric skin saturation target, such as vectorscope radius in percent, or CIELAB L*/a*/b* targets for video faces.
- I could not confirm the commonly quoted "123°" skin-line angle.
- I found no 2025–2026 transcript from Cullen Kelly, Darren Mostyn or Casey Faris.

## 2. Converting iPhone HDR (HLG / Dolby Vision) or Apple Log to Rec.709 SDR for Instagram

### Takeaway
Work out the source format first. iPhone "HDR" is Dolby Vision 8.4 on an HLG base. Apple Log and Log 2 need different inputs. Do the scene-to-display conversion once, using either Resolve Color Management or a CST, with DaVinci tone mapping and saturation-compression gamut mapping, to a Rec.709 output. Washed-out results almost always mean HLG is being read as SDR. Over-saturated results mean no gamut compression. Fix both at the transform, not with curves. Sources disagree on whether to deliver to Instagram in HDR or SDR.

### Cited Findings
- iPhone 12 and later record Dolby Vision 8.4, which is based on HLG with Dolby Vision metadata. This means the HLG transform is the right starting point — [Apple FCP HDR/WideColor white paper](https://www.apple.com/final-cut-pro/docs/HDR_WideColor.pdf)
- From the Resolve Club guide (updated November 2026):
  - Identify the source (HLG/DV, Apple Log, Apple Log 2, Rec.709) from its primaries, transfer and metadata. Social or messaging downloads can strip metadata.
  - Give one tool ownership of the transform. Never stack an input LUT, RCM and a CST.
  - RCM: DaVinci Wide Gamut/Intermediate timeline, SDR 100 working luminance, Rec.709 Gamma 2.4 output, Output DRT set to DaVinci.
  - CST (HLG): input Rec.2020 with the verified HLG gamma, output Rec.709 / Gamma 2.4, Tone Mapping set to DaVinci, Gamut Mapping set to Saturation Compression, adjusting Saturation Knee and Max.
  - Don't reuse HLG settings for Apple Log.
  - Washed out means HDR transfer read as SDR, or a double transform. Fix the input interpretation, not the contrast curve.
  - Oversaturation means wide gamut pushed into Rec.709 without gamut compression. Use gamut mapping before lowering global saturation, which dulls skin.
  - Gamma shift: QuickTime, browsers and macOS display differently from Resolve, so test on the target player.
  - [DaVinci Resolve Club](https://davinciresolveclub.com/iphone-hdr-to-sdr-davinci-resolve/)
- Community CST variant: Rec.2100 HLG input, DaVinci tone mapping, Rec.709 output, "Apply Forward OOTF" on. This is a personal setup, not official — [ACES Central [OLDER]](https://community.acescentral.com/t/aces-idt-for-iphone-13-hdr-rec-2100-hlg-dolby-vision/4712?page=2)
- Premiere users recommend Wide Gamut (Tone Mapped) settings, or auto log detection with auto tonemapping on a Rec.709 sequence, for iPhone 17 Pro Apple Log 2. This is forum advice — [Adobe Community](https://community.adobe.com/questions-729/newbie-with-apple-log-2-hevc-and-luts-in-premiere-26-0-2-windows-11-1554352); [Adobe Community iPhone Rec.709 vs 2020](https://community.adobe.com/t5/premiere-pro-discussions/rec-709-vs-rec-2020-workflow-for-iphone-footage/td-p/15018546)
- Apple Log LUTs: Apple's own Apple Log to Rec.709 LUT was built for iPhone 15 Pro. Users report it looks off on 16 Pro and later footage. There are third-party Log 2 LUTs (CINECOLOR, Stalman) and the LogGate Pro app ($19.99) — [Apple Discussions](https://discussions.apple.com/thread/256044678); [No Film School Log2 LUT](https://nofilmschool.com/apple-log2-lut); [CineD LogGate Pro](https://www.cined.com/loggate-pro-released-native-apple-log-2-conversion-for-mac-and-iphone-at-19-99/)
- Apple Log 2, the wider gamut on iPhone 17 Pro, records in ProRes or HEVC. Resolve 20.2 added ProRes RAW support for iPhone 17 Pro, with RAW decode to HLG, Apple Log or Log 2 — [Apple Newsroom, Sept 2025](https://www.apple.com/newsroom/2025/09/apple-announces-final-cut-camera-2-0/); [PetaPixel, Sept 2025](https://petapixel.com/2025/09/09/davinci-resolves-new-prores-raw-support-makes-it-the-best-color-grading-software/); [Digital Production, Sept 2025](https://digitalproduction.com/2025/09/26/prores-raw-resolve/)
- Meta accepts HLG and PQ HDR, including HDR10, HDR10+ and Dolby Vision metadata, for Reels. It keeps the HDR original and generates its own SDR rendition with a tuned Hable tone-mapper. Non-HDR devices get only the SDR version, which is "an automated approximation". On iOS, SDR content looks dimmer next to HDR — [Meta Engineering, July 2023 [OLDER]](https://engineering.fb.com/2023/07/17/video-engineering/hdr-video-reels-meta/)
- **Conflict on HDR delivery:**
  - Instagram's creator page recommends exporting "at 2K, HDR, and 60 fps" from the Edits app — [Instagram Creators](https://creators.instagram.com/blog/best-camera-settings-instagram-reels)
  - Third-party guides say to stay SDR because Instagram handles HDR badly — [InfluencerMarketingHub](https://influencermarketinghub.com/instagram-video-size/); [Lilach Bullock](https://www.lilachbullock.com/instagram-reels-too-bright-fix/)
  - Forum users report HDR playback reverting to washed-out SDR, and only HLG (not PQ) working for Reels — [Adobe Community [OLDER]](https://community.adobe.com/t5/premiere-pro-discussions/instagram-reels-how-to-upload-hdr/m-p/13544657); [MacRumors [OLDER]](https://forums.macrumors.com/threads/uploading-hdr-videos-to-facebook-instagram-washes-the-picture-out.2263312)

### Inferences
- For an edited reel with captions and graphics, SDR Rec.709 (Gamma 2.4 grade, tagged BT.709) gives predictable results. You control the tone mapping instead of Meta's automatic Hable SDR rendition. The SDR export also avoids the iOS effect where SDR captions and graphics look dim next to HDR video. HDR delivery suits ungraded camera-roll clips posted through Edits.
- For ffmpeg-based pipelines, the same rule applies: tone-map HLG to BT.709 once, with gamut compression and not a plain matrix conversion, then grade.

### Gaps
- I found no official Blackmagic document for the exact menu settings for iPhone HLG or Apple Log 2 in Resolve 20.x.
- I found no current (2025–2026) official Instagram statement on HDR edge cases (PQ vs HLG).

## 3. Typical correction order for phone footage

### Takeaway
The sources broadly agree on this order:
1. Technical transform (CST, RCM or LUT)
2. Balance: white balance and neutral greys
3. Exposure and contrast, matched to a hero shot
4. Local exposure fixes
5. Saturation, then skin secondaries
6. Creative look
7. Final global tweak or LUT on its own node

Kelly adds a rule: use the broadest tool that fixes skin, in the order primaries, curves, Hue vs Hue, then HSL key.

### Cited Findings
- Kroll's order:
  1. Technical LUT, before everything else
  2. Neutralise and match white balance, exposure and contrast to a hero shot
  3. Fix exposure problems with windows
  4. Fix colour and skin with qualifiers
  5. Apply the look
  6. Final tweaks and creative LUT on a separate node

  Reason given: a look applied over problems exaggerates them ("red skin even redder") — [Noam Kroll, circa 2015 [OLDER]](https://noamkroll.com/the-best-order-of-operations-for-color-grading-why-it-makes-all-the-difference/)
- Kelly:
  - Grade in a colour-managed workflow, with the scope-reading node after the output transform.
  - Fix skin with the broadest tool first: primaries (for example green gain for a magenta bias), then custom curves, then Hue vs Hue, then an HSL qualifier with the fewest parameters, set manually rather than with the eyedropper.
  - Split-tone with ungang YRGB curves at Lum Mix 0.
  - [Frame.io / Cullen Kelly [OLDER]](https://blog.frame.io/2020/10/05/skin-tones-in-davinci-resolve/)
- Skin adjustment should come last in correction, after white balance and saturation work. Pull global saturation down slightly before adding contrast to avoid over-saturated skin — [No Film School](https://nofilmschool.com/color-grading-skin-tone-secrets)
- B&H walkthrough order for log footage: exposure, then white balance and saturation, then contrast. This conflicts slightly with balance-first orders — [B&H Explora](https://www.bhphotovideo.com/explora/node/111646)
- Social-specific (2026):
  - Match white balance, exposure and contrast across phone, camera and screen-recording sources before any look.
  - Make neutrals neutral before adding warmth, because mixed indoor light is a common trigger.
  - Use one signature look and don't rotate trendy LUTs.
  - Treat skin as a constraint: pull back saturation in the skin range after strong looks.
  - [Imagen, Oct 2026](https://imagen-ai.com/valuable-tips/common-video-color-grading-mistakes-for-social-clips/)

### Inferences
- Suggested phone-footage node tree: (1) CST or input transform → (2) WB/tint on neutrals → (3) exposure so skin hits its IRE band → (4) contrast with a soft S-curve → (5) saturation → (6) skin secondary or Hue vs Hue → (7) look → (8) output transform / sharpen / NR.
- Indoor phone white balance: there were no numeric Kelvin targets. Sources only say to neutralise whites and greys first, especially under mixed light.

### Gaps
- I found no 2025–2026 course that publishes a phone-specific node order with numbers.
- I found no source with numeric contrast targets for phone footage, such as black point in IRE or highlight ceiling.

## 4. Sharpening and noise reduction for 1.5–2.5x digital punch-ins

### Takeaway
I found no source with numeric sharpening or NR amounts for punch-ins. The guidance is qualitative: a 4K source cropped about 2x into a 1080 timeline is close to 1:1 pixels and needs little or no sharpening. Beyond that, use light sharpening and light NR (UltraNR in Resolve Studio for noisy shots), and judge at 100% on a phone. Too much sharpening causes edge halos, and too much NR makes skin and hair waxy.

### Cited Findings
- A 4K source can be punched in up to pixel-to-pixel (about 2x on a UHD-to-HD timeline) without resampling loss — [DPReview forum](https://www.dpreview.com/forums/threads/digital-zoom-with-resolve-vs-incamera.4808961)
- Super Scale (2x/3x/4x with Sharpness and NR controls) is for upscaling. Too much sharpness creates halos on high-contrast edges, and too much NR smears hair and fine detail — [DaVinci Resolve Club Super Scale](https://davinciresolveclub.com/davinci-resolve-super-scale-1080p-to-4k/); [Color Culture](https://colorculture.org/super-scale-in-davinci-resolve/)
- Resolve 19 added UltraNR, an AI noise reduction mode (Studio only), which aims to balance noise removal against softening — [Blackmagic Resolve 19 New Features Guide](https://documents.blackmagicdesign.com/SupportNotes/DaVinci_Resolve_19_New_Features_Guide.pdf)
- NR "can be very destructive if set too strong" — [Creative Cow sharpening zoom](https://creativecow.net/forums/thread/sharpening-zoom-video/)

### Inferences
- These rules are inferred and not sourced:
  - With a 4K source in a 1080 timeline, punch-ins up to 2x need no sharpening. At 2.5x the image upscales by about 1.25x, so add only light sharpening.
  - With a 1080 source, any punch-in over about 1.2x will visibly soften. Consider Super Scale, or avoid punch-ins beyond 1.5x.
  - Apply NR before sharpening, and keep skin texture visible.
  - Instagram re-encoding also removes fine grain and noise, so heavy NR is rarely needed.

### Gaps
- I found no numeric sharpening values (Resolve sharpen radius, Premiere Lumetri Sharpen, ffmpeg unsharp) in any 2025–2026 source.

## 5. Instagram upload and compression practices that affect grading

### Takeaway
Upload at 1080x1920 (or 2K/4K from Edits), H.264 or HEVC, at a moderate-to-high bitrate. Third-party bitrate advice ranges from 3.5 to 20 Mbps, and Instagram re-encodes anyway. Grade with compression in mind: avoid detail that relies on deep shadows, add a little midtone contrast, check on a phone after a private test upload, and remember that Meta's HDR pipeline needs 10-bit.

### Cited Findings
- Instagram official: export from Edits "at 2K, HDR, and 60 fps". Direct Edits sharing gets "priority processing". Playback adapts to device and connection — [Instagram Creators](https://creators.instagram.com/blog/best-camera-settings-instagram-reels)
- Third-party bitrate advice conflicts:
  - 6–10 Mbps (1080p) / 10–20 Mbps (4K)
  - 8–12 Mbps, about 10 Mbps for SDR
  - about 3.5 Mbps in a SocialPilot table
  - A low-bitrate 4K file can look worse than a high-bitrate 1080p one after processing

  Sources: [CapCut](https://www.capcut.com/resource/best-bitrate-for-instagram-reels); [Visnalize](https://visnalize.com/blog/instagram-media-specs-compression-guide); [SocialPilot 2026](https://www.socialpilot.co/blog/instagram-video-size); [Adobe Community export settings](https://community.adobe.com/questions-729/what-are-the-actual-best-video-sequence-export-settings-for-instagram-1413202)
- HDR needs 10 bits per component and is typically HEVC, VP9 or AV1. Meta generates both HDR and SDR renditions — [Meta Engineering [OLDER]](https://engineering.fb.com/2023/07/17/video-engineering/hdr-video-reels-meta/)
- Platforms re-encode aggressively and can crush or band "fine gradations in shadows and subtle color separations". Mitigations: test-upload privately and check on a phone over mobile data, add a slight midtone contrast boost, and avoid very deep shadow detail. Judge grading on about a 5-inch display — [Imagen, Oct 2026](https://imagen-ai.com/valuable-tips/common-video-color-grading-mistakes-for-social-clips/)

### Inferences
- To reduce banding in 8-bit SDR deliveries (flat walls, soft backgrounds, vignettes), grade in a 10-bit or higher pipeline. Also add a little grain or dither before the 8-bit export, and avoid heavy smooth vignettes. These are standard practices, but I found no Instagram-specific source for them.

### Gaps
- Instagram's official help page (Reels resolution) did not render, so I found no official bitrate or bit-depth spec for SDR uploads.
- I found no source specifically on banding in Instagram's re-encode.

## 6. Trendy vs dated looks for corporate/finance creators (2025–2026)

### Takeaway
The evidence is weak, mostly marketing blogs. They agree on a move toward natural, true-to-life grading with accurate skin and restrained saturation. Heavy teal-and-orange, crushed or over-processed looks, and rotating trendy LUTs read as dated. A softened teal-orange, with less teal in the shadows and natural orange in the skin, is still common. I found no source specific to finance or business creators.

### Cited Findings
- 2025–2026 trend: a backlash against over-processed edits from the late 2010s and early 2020s, and a move to natural grading. Teal-and-orange continues in a softer form, with less aggressive teal and more natural skin — [ExpertPhotography](https://expertphotography.com/?p=135901); [Beverly Boy, 2025](https://beverlyboy.com/film-technology/color-grading-trends-in-2025-bold-moody-and-realistic-looks/)
- Heavy teal makes skin unnatural. An unsourced claim that teal-orange ads get "17% higher engagement" should be treated as unverified — [Influencers-Time](https://www.influencers-time.com/teal-and-orange-master-cinematic-ads-with-color-grading/); [Pixflow](https://pixflow.net/blog/teal-and-orange-color-grading/)
- For social: grade with restraint, because heavy pushes make skin sunburned. Build one consistent signature look rather than rotating trendy LUTs — [Imagen, Oct 2026](https://imagen-ai.com/valuable-tips/common-video-color-grading-mistakes-for-social-clips/)
- Social creators often favour fast LUT or mobile grades for energy and mood over accuracy — [Podcastle 2025](https://podcastle.ai/blog/what-is-color-grading)

### Inferences
- For business and finance talking heads, the safe modern look is:
  - Clean neutral white balance, or slightly warm skin
  - Skin on the line
  - Moderate contrast with lifted but not milky blacks
  - Saturation slightly below camera default outside skin
  - Optionally brand-coloured accents or backgrounds
- This fits the repository's existing house style (colour subject on a soft background, per the immocare-reel skill description and saved user feedback), but I found no external source confirming it as a 2026 finance trend.
- Looks that read as dated in these sources: strong teal-orange, crushed or faded "film" blacks, over-saturation, HDR-tone-mapped "grunge", and per-clip trendy LUTs.

### Gaps
- I found no data-backed study on which grades perform best for finance or corporate Reels.
- I found no 2025–2026 colourist course content on "corporate creator looks".
