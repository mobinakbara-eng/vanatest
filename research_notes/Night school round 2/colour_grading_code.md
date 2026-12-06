# Programmatic colour grading of phone talking-head footage (ffmpeg / OpenCV / LUTs), 2025–2026

Scope note: these notes come from reading web pages only (16 tool calls). Nothing was run. The official ffmpeg filter docs page (~590k chars) could only be partly read, and trac.ffmpeg.org blocked automated access (Anubis bot wall). Where I give parameter values that no source states, they are under **Inferences** and labelled as my own starting points, not tested facts.

---

## 1. iPhone/Android HDR (HLG / Dolby Vision) to Rec.709 SDR in ffmpeg

### Takeaway
Detect HDR by ffprobe `color_transfer` (`arib-std-b67` = HLG, `smpte2084` = PQ). Then either use the CPU zimg chain (`zscale` linearise, then float RGB, then BT.709 primaries, then `tonemap=hable:desat=0`, then BT.709 transfer/matrix with tv range) or the libplacebo chain (`tonemapping=bt.2390`, which also handles Dolby Vision profile 5/8). Washed-out output means the tone map didn't run or the output was mis-tagged. Neon output means the gamut conversion (`primaries=bt709`) was skipped. iPhone HLG through the plain Hable chain is reported to come out dark and red/pink, so a corrective grade is needed afterwards.

### Cited Findings
- Detection: HDR10 reports `color_transfer=smpte2084`, HLG reports `arib-std-b67`, SDR reports `bt709` — [dev.to, "FFmpeg HDR to SDR tone mapping that doesn't look washed out (2026)"](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie)
- CPU chain, verbatim: `zscale=transfer=linear:npl=100,format=gbrpf32le,zscale=primaries=bt709,tonemap=tonemap=hable:desat=0,zscale=transfer=bt709:matrix=bt709:range=tv,format=yuv420p` — [dev.to](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie). The same chain is used as `TONEMAP_CHAIN` in browser-use's "video-use" editor. It is inserted as the **first** video filter, before scaling and grading, whenever `color_transfer` is in {smpte2084, arib-std-b67} — [instagit summary of video-use](https://instagit.com/browser-use/video-use/how-does-video-use-handle-hdr-hlg-pq-source-footage-from-devices-like-iphones/). This is a third-party summary that I did not check against the repo.
- GPU/libplacebo chain: `libplacebo=tonemapping=bt.2390:colorspace=bt709:color_primaries=bt709:color_trc=bt709:format=yuv420p`. `bt.2390` is described as the ITU, broadcast-safe default. `st2094-40` is for HDR10+ — [dev.to](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie)
- Dolby Vision: libplacebo with `apply_dolbyvision=true` handles profile 5 and 8.x (most single-layer phone clips). Profile 7 (dual-layer) is not fully supported, so detect it and route it elsewhere — [dev.to](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie)
- Failure modes listed in the same source:
  - "Washed out/foggy": a plain `-pix_fmt yuv420p` reads PQ/2020 as SDR.
  - "Washed out with wrong tags": the tone map was skipped.
  - "Too dark": `hable` on a dark source; switch to `reinhard` or raise `npl`.
  - "Oversaturated/neon": the gamut was not converted; make sure `zscale=primaries=bt709` is present.

  Source: [dev.to](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie)
- Verification gate: ffprobe the output and require `color_transfer`, `color_primaries` and `color_space` all = `bt709` — [dev.to](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie)
- `zscale` needs ffmpeg built with zimg (`--enable-libzimg`). Check with `ffmpeg -filters | grep zscale` — (search summary of dev.to guide) [dev.to](https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie)
- Real-world complaints on ffmpeg-user (Oct 2023):
  - The Hable chain left phone HDR "too dark and reddish".
  - `tonemap=gamma` was brighter but kept a strong red cast.
  - HLG→709 .cube LUTs via `lut3d` gave red/pink shifts.
  - The poster's file was actually PQ (`smpte2084`) while the LUT was HLG, which is a mismatch to check.

  Source: [ffmpeg-user 057044](https://ffmpeg.org/pipermail/ffmpeg-user/2023-October/057044.html)
- A 2025 Cinelerra/ffmpeg thread notes that Apple HLG may need dedicated handling or a custom LUT, and one poster advises against using LUTs for colour-space conversion — [search summary of cinelerra-gg list](https://lists.cinelerra-gg.org/pipermail/cin/2025-April/009646.html)
- hqdn3d defaults, from the official docs: luma_spatial 4.0, chroma_spatial 3.0·ls/4, luma_tmp 6.0·ls/4, chroma_tmp = luma_tmp·cs/ls — [ffmpeg-filters](https://ffmpeg.org/ffmpeg-filters.html)

### Inferences
- For HLG specifically (not PQ), `zscale` needs to know the input transfer. If the stream is tagged correctly, zscale reads the tags. If not, add `zscale=tin=arib-std-b67:pin=bt2020:min=bt2020nc` on the first zscale. Iphone HLG peaks around 1000 nits, so `npl=100` with Hable gives a darker image. My own starting point: raise `npl` (e.g. 150–203) or use `tonemap=mobius:param=0.3` for brighter mids. This is unverified: test on real clips.
- Prefer libplacebo `bt.2390` (or `spline`) with `apply_dolbyvision=true` for iPhone Dolby Vision 8.4. It uses the DV RPU metadata, which the zimg chain ignores. This is the most likely fix for the "reddish" complaints.
- Always tone-map first, then do every grading step on SDR Rec.709. Tag the output explicitly: `-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv`.
- Simplest robust option when possible: shoot or export SDR on the phone (iPhone Settings → Camera → Formats → turn off "HDR Video"). That avoids the whole problem. This is general knowledge, with no source fetched.

### Gaps
- I could not read the official option tables for `tonemap` (param/desat/peak defaults), `libplacebo` (`peak_detect`, `gamut_mode`, `contrast_recovery`) or `lut3d` because the page was truncated. Check with `ffmpeg -h filter=libplacebo` locally.
- I found no tested side-by-side of hable vs mobius vs bt2390 on iPhone HLG skin.

---

## 2. Skin-tone workflow in code (skin line, qualifiers, protecting skin, target values)

### Takeaway
The skin line is the NTSC "I" axis at about 123° on a vectorscope. Skin of every ethnicity should sit on or just clockwise of it, and it differs mostly in luma and saturation. In code, build a soft skin mask (YCrCb or HSV `inRange`, then feather) and grade the background through the inverted mask. Top colorists, however, mostly avoid skin keys and get skin right with broad primary balance plus subtractive/HSV saturation.

### Cited Findings
- The skin tone line is drawn at **123°** and matches the "I" line of the NTSC vectorscope graticule. Skin shades fall slightly clockwise of it — [Boris FX Vegas 2026 docs](https://cdn.borisfx.com/borisfx/Documentation/vegas/2026/en/content/topics/8-design/video_scope_settings.htm)
- All skin tones should approximately lie on the I line. If they don't, colour-correct — [Kdenlive docs, Vectorscope I and Q lines](https://docs.kdenlive.org/en/tips_and_tricks/scopes/vectorscope_i_and_q_lines.html)
- The line applies to people regardless of skin colour, because it comes from blood flow under the skin — (search summary) [Adobe Premiere "correct skin tones"](https://helpx.adobe.com/si/premiere-pro/how-to/correct-skin-tones.html)
- OpenCV YCrCb skin mask commonly used: lower `[0,133,77]`, upper `[235,173,127]` (Y, Cr, Cb). A tighter variant uses Cr 140–175 and Cb 100–120. HSV variant (OpenCV H 0–180): H 7–20, S 28–255, V 50–255 — [CHEREF-Mehdi/SkinDetection](https://www.Github.com/CHEREF-Mehdi/SkinDetection); [nalinc blog](https://nalinc.github.io/blog/2018/skin-detection-python-opencv). Fixed thresholds need tuning for lighting and skin tone — [arXiv 1708.02694](https://arxiv.org/pdf/1708.02694v1)
- Cullen Kelly (LA senior colorist, Netflix/HBO) has two priorities in the balance node: "make skin tones look great and to max out color separation".
  - Warm with Gain, cool with Offset.
  - Push saturation via an HSV-space node limited to the S channel.
  - Keep the signal mass "straddling at least two quadrants of your vectorscope".
  - "Simplicity beats complexity and broad beats narrow."

  Source: [Frame.io, Cullen Kelly, Oct 2024](https://blog.frame.io/2024/10/21/how-a-pro-colorist-maximizes-color-separation/)
- Kelly is quoted: "In the last five years I have maybe pulled one key for skin" — he prefers primaries over skin qualifiers — (search summary) [daejeonchronicles](https://daejeonchronicles.com/2022/08/28/cullen-kelly-on-correcting-skin-tones). This is a secondary blog quote.
- Hue and saturation are the biggest factors for skin, with contrast and brightness "a distant third" — (search summary) [No Film School](https://nofilmschool.com/color-grading-skin-tone-secrets)
- CIELAB hue angle h_ab = atan2(b*, a*). Larger values are more yellow and smaller are more red. Sun exposure lowers L* and hue angle and raises a* and chroma — (search summary) [Leeds/White Rose skin study](https://eprints.whiterose.ac.uk/187764/8/MTSkinPaperFinalRevision%20VR%2021-222R2.pdf)

### Inferences
- Code recipe (my design, not sourced):
  1. Convert the frame to YCrCb.
  2. Build `mask = inRange(...)`.
  3. Clean it with `morphologyEx` open/close.
  4. Feather with `GaussianBlur` (sigma about 1–2% of frame height), or better, intersect with a face/person segmentation matte, which the vana-reel pipeline already has.
  5. Composite with `out = skin_grade*m + bg_grade*(1-m)` in float32 linear-ish space.
- To measure the skin-line angle, compute the mean (Cb−128, Cr−128) of skin pixels. The vectorscope angle is atan2(Cr, Cb) in degrees (measured from the +Cb axis). Rotate skin hue towards about 123° only if it is off by more than ±5°. That is ±5° by my reckoning; it is not a published tolerance.
- "Warm premium" via Kelly's method in code: a slight warm gain on highlights, a slight cool offset in shadows, then pull skin saturation, not global saturation. Background: drop saturation 10–20% and cool slightly through the inverse mask. That gives separation without orange skin. Values are mine.

### Gaps
- **No reliable published L*a*b* target ranges for "good" skin in graded video were found.** The search found the metric definitions but no tabulated means. Any numbers (e.g. h_ab 40–60°) would be invented, so derive targets from the user's own reference frames instead.
- The Mixing Light Hue-vs-Sat article by Kelly is paywalled.

---

## 3. .cube LUTs, film looks, contrast curves, split-toning

### Takeaway
LUTs work well for *looks* applied to already-Rec.709 footage, but they are unreliable for HDR→SDR colour-space conversion (red/pink shifts reported). Teal/orange split toning is now widely seen as overused or dated. The modern "premium" version is subtle, with protected skin and warm/cool separation built from broad balance moves rather than heavy tints.

### Cited Findings
- Using HLG→709 LUTs in `lut3d` for conversion gave red/pink results — [ffmpeg-user](https://ffmpeg.org/pipermail/ffmpeg-user/2023-October/057044.html). One poster advises against LUTs for colour-space conversion — [cinelerra-gg list](https://lists.cinelerra-gg.org/pipermail/cin/2025-April/009646.html)
- Kelly uses LUTs to push cool tones towards the bottom of the image and warm towards the top, stretching colour along the warm/cool axis. He checks with the vectorscope and overcooks first, then pulls back ("I would rather go too far than not far enough") — [Frame.io](https://blog.frame.io/2024/10/21/how-a-pro-colorist-maximizes-color-separation/)
- Teal/orange: subtle versions are "nearly invisible to viewers"; heavy versions read as a channel identity. Critics call it overused, and one piece says it may look "just as dated as the original Instagram filters". Split toning should be "a subtle hand", and skin should be protected with a qualifier — [webiano](https://webiano.digital/knowledge-base/video/color-grading/teal-and-orange/); [Ceros editorial](https://view.ceros.com/editorial-content/teal-orange-desktop); [Shotkit](https://shotkit.com/teal-orange-look/)
- FranceBB's LUT collection was discussed on ffmpeg-user in May 2025 as a source of broadcast conversion LUTs — [ffmpeg-user 059269](https://ffmpeg.org/pipermail/ffmpeg-user/2025-May/059269.html) (not read in full)

### Inferences
- `lut3d` syntax: `lut3d=file=look.cube:interp=tetrahedral`. Tetrahedral is the usual quality choice over trilinear. Option names are from memory, since the docs section was not readable: verify with `ffmpeg -h filter=lut3d`.
- Building a .cube in numpy:
  1. Create an N=33 or 65 grid of RGB in [0,1].
  2. Pass it through your Python grade function.
  3. Write the header `LUT_3D_SIZE 33`, then rows with R varying fastest.

  This bakes the whole numpy grade so ffmpeg can apply it fast. Mask-based (skin-protect) steps cannot go into a LUT and must stay in numpy.
- Starting values (mine, untested), for a gentle S-curve via `curves`: `curves=master='0/0.02 0.25/0.22 0.5/0.5 0.75/0.78 1/0.98'`. This gives a slight shadow lift and highlight roll-off, which survives compression better than crushed blacks.
- Split tone (mine): shadows hue about 200–210° at very low strength, highlights warm about 35–45° at very low strength. Keep the shift at a few percent. If it is visible on skin, it's too much.

### Gaps
- I did not reach Juan Melara or Darren Mostyn pages for film-print-emulation specifics. I found no source with published numeric S-curve or split-tone values that "read premium".

---

## 4. Grain/texture that survives low-bitrate H.264; debanding

### Takeaway
Grain is expensive in bits, and at about 4 Mbit/s plus Instagram's re-encode, fine temporal grain is largely smeared or causes blocking. Keep any grain luma-only, temporal and subtle. A more reliable fix for banding is higher internal precision (float/10-bit through the chain) plus a real debander or dither (libplacebo), rather than raising noise.

### Cited Findings
- Retaining grain is expensive in bitrate. Adaptive quantisation shifts bits away from flat areas, so without enough bitrate grain thins out unevenly — [VideoHelp](https://forum.videohelp.com/showthread.php?p=2542822)
- Luma-only temporal grain with ffmpeg `noise`: apply only to `c0` (luma) with `c0_flags=t+u` (temporal + uniform), because grain isn't coloured. The author said it "works pretty well" and inflated bitrate less than a stronger aging effect. The exact strength was only in a screenshot — [cinelerra-gg list](https://lists.cinelerra-gg.org/archives/list/cin@lists.cinelerra-gg.org/thread/QOTDIJMGP55QOOWXQLLKBUTYTMR6DBV5)
- `noise=alls=1:allf=t` as a dither reduced banding only slightly. Raising strength traded banding for visible noise, and switching to 10-bit was the reliable fix. libplacebo's deband and dither subfilters were suggested — [VideoHelp thread](https://forum.videohelp.com/showthread.php?p=2764682)
- Banding often appears after denoising because the original noise was masking it. Synthesised grain doesn't fully hide banding, especially in motion — [Norkin, DCC 2026, FGS with debanding](https://norkin.org/pdf/DCC_2026_FGS_with_debanding.pdf) (search summary)

### Inferences
- Order (mine):
  1. Tone-map.
  2. Denoise lightly.
  3. Scale to final resolution.
  4. Grade in float.
  5. Deband (`deband` or `libplacebo:deband=true`).
  6. Add grain **after** scaling at final resolution, so grain size is 1–2 px, not magnified.
  7. Encode.
- Starting value (mine): `noise=c0s=4:c0f=t+u` (luma only, very low). At about 3–4 Mbit/s, consider skipping grain entirely: the source's own phone noise is already there, and Instagram re-encodes again.

### Gaps
- I found no measured data on which grain size or amplitude survives Instagram's transcode.

---

## 5. Sharpening and denoise for upscaled crops

### Takeaway
Unsharp masks halo because they add a scaled difference from a blurred copy, and radius matters as much as amount. CAS is adaptive and generally gives fewer halos. Use mild values and denoise lightly before sharpening to avoid waxy skin.

### Cited Findings
- `cas` strength ranges 0–1, and "0.4–0.6 is usually a good range". For `unsharp`, luma_amount 1.0 is mild and 1.5 strong — [WaveSpeed 2026 guide](https://wavespeed.ai/blog/posts/blog-how-to-upscale-enhance-video-quality-ffmpeg). This is a promotional page, so treat the numbers as rough.
- Unsharp halos come from adding the difference to a blurred copy, and blur radius matters as much as amount — [Emby, Video Sharpening](https://emby.media/learn/articles/video/scaling-image-processing/image-cleanup/Video-Sharpening.html)
- A 2020 trac ticket reported chroma artefacts from `cas` (it may since be fixed) — [ffmpeg trac #8971](https://trac.ffmpeg.org/ticket/8971)
- hqdn3d defaults are 4 / 3 / 6 / 4.5 (luma spatial / chroma spatial / luma temporal / chroma temporal) — [ffmpeg-filters](https://ffmpeg.org/ffmpeg-filters.html)

### Inferences
- For talking-head skin (mine): `hqdn3d=1.5:1.5:3:3` (well below the defaults of 4/3/6/4.5, which are waxy on faces), then `scale=...:flags=lanczos`, then `cas=0.3–0.45`. Or use `unsharp=5:5:0.5:5:5:0` (luma-only, amount 0.5).
- Apply sharpening after the final scale. To avoid an "AI-sharpened" face, sharpen the background and eyes more than skin, using the skin mask from section 2.
- Use `nlmeans` only for very noisy low-light clips (it is slow). I could not get its defaults from the docs.

### Gaps
- No ffmpeg-specific, measured halo comparison exists. I found no authoritative nlmeans values for faces.

---

## 6. Encoding for Instagram at a fixed 25 MB cap

### Takeaway
Instagram re-encodes everything, so the goal is to give it the cleanest possible source. Use 1080×1920, H.264 High, yuv420p, BT.709 tags, faststart, and two-pass ABR sized to the cap. Community guides recommend 8–15 Mbit/s uploads, which a 25 MB cap allows only for clips under about 20–25 s. For longer reels, two-pass at the computed rate with `-preset slow`/`veryslow` is the best use of bits.

### Cited Findings
- No official Instagram spec was found. Community/vendor consensus is 1080×1920, H.264 MP4, 30 fps, VBR 2-pass with a target of about 8–10 Mbit/s (max ~12). Others say 10–15 or 15–20 Mbit/s. Below 5 Mbit/s "gives Instagram's own compression very little to work with", and low CBR (3 Mbit/s) was cited as harmful — [Adobe community](https://community.adobe.com/t5/premiere-pro-discussions/what-are-the-actual-best-video-sequence-amp-export-settings-for-instagram/m-p/15200423); [Hollyland](https://store.hollyland.com/blogs/creator-hub/best-export-settings-for-davinci-resolve-for-instagram-reels); [Kinemaster](https://kinemaster.com/blog/optimize-for-instagram-reels)
- x264 `--tune grain` includes psy-rd 1:0.25 and aq-strength 0.5. psy-rd/psy-trellis are the main grain-retention switches (e.g. `--psy-rd 1.1:0.5`) — [VideoHelp](https://forum.videohelp.com/showthread.php?p=1952351)
- psy optimisations add noise when bitrate is tight. Try lowering them if the stream is starved — [OBS forum](https://obsproject.com/forum/threads/sharing-experience-of-x264-seeking-perfection-suggestions.121717/page-3)
- x265 grain-tune docs warn that overriding grain settings can cause grain strobing with aq-mode/cutree — [x265 docs](https://x265.readthedocs.io/en/3.1/presets.html) (x265, by analogy)

### Inferences
- Bitrate maths (arithmetic): with 25 MB = 25×8×1000 = 200,000 kbit, video_kbps ≈ (200,000 × 0.97 / duration_s) − audio_kbps. The 3% covers mux overhead. Examples:
  - 60 s with 128k AAC: about 3,100 kbps.
  - 30 s: about 6,300 kbps.

  If "25 MB" means MiB, use 209,715 kbit.
- Command (mine; standard x264 flags):
  ```
  ffmpeg -y -i in.mov -c:v libx264 -preset slow -tune film -b:v ${V}k -pass 1 -an -f null /dev/null
  ffmpeg -i in.mov -c:v libx264 -preset slow -tune film -b:v ${V}k -maxrate $((V*2))k -bufsize $((V*2))k -pass 2 \
    -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
    -c:a aac -b:a 128k -movflags +faststart out.mp4
  ```
  `-tune film` is appropriate for clean talking heads. At about 3 Mbit/s, add `-aq-mode 3` (dark-scene bias, which helps shadow banding), or keep the default aq-mode 1 with `aq-strength 0.8–1.0`. Avoid `-tune grain` at these rates, because it spends bits on noise. These are my judgement calls; x264's internal tune tables were not fetched.
- 4K exports are pointless under a 25 MB cap for clips over about 15 s, since bits per pixel collapse. Deliver 1080×1920 at the computed rate. This is relevant to the existing skills' "4K and 1080p exports under 25 MB".

### Gaps
- trac.ffmpeg.org's H.264 encoding guide was bot-blocked, and x264's official tune definitions (film = deblock −1:−1, psy-rd 1.0:0.15, from memory) were not verified from a page.
- I found no official Instagram ingest/transcode specification for 2025–2026.
