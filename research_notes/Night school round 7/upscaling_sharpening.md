# Upscaling and sharpening ~1080 px phone talking-head footage to a 2160×3840 vertical deliverable (with Instagram re-encode)

Scope note: research was limited to web pages. Nothing was downloaded, benchmarked or run. Many web sources on this topic are vendor or blog content with no stated method. Where that matters, the bullet says so.

## Practical max punch-in before visible softness, and how pros handle it

### Takeaway
No source gives a hard crop-percentage threshold. The geometry matters more: a 1080-wide source on a 2160-wide canvas is already a 2× upscale before any punch-in, so every punch-in adds to that factor. Pros keep digital punch-ins modest, judge a real frame at the final output size, and use neural upscaling when a crop (typically "200% on 1080p interviews") looks visibly soft.

### Cited Findings
- 200% digital punch-ins on 1080p interviews are named as the typical case where the clip visibly lacks detail and neural upscaling helps. — [ChatCut blog](https://chatcut.io/blog/how-to-upscale-video-to-4k)
- A plain rescale in an editor "just makes the same pixels bigger". Footage that is soft but in focus upscales well; footage that is truly out of focus does not. — [ChatCut blog](https://chatcut.io/blog/how-to-upscale-video-to-4k) (vendor source)
- Adobe community: the framed part of a punched-in comp "is still a 1080 crop". Exporting at 2160 does not add real detail from the source. — [Adobe community thread](https://community.adobe.com/questions-729/punched-in-footage-on-2160p-timeline-exports-blurry-to-1080p-1402244)
- A reviewer of a 1080p→4K upscaler reports that eyelashes and hair strands get clearer after AI upscaling. — [Sony Alpha Rumors, 5 tools tested](https://www.sonyalpharumors.com/?p=145580) (not fetched in full; snippet only)
- Envato covers the Premiere/After Effects upscale workflow for 1080→4K. — [Envato Elements](https://elements.envato.com/learn/upscale-1080-video-to-4k-premiere-pro) (not fetched in full)

### Inferences
- Effective upscale factor = (2160 / source crop width). Examples for a 1080-wide source:
  - No punch-in: 2.0×.
  - 1.15× punch-in (crop about 939 px wide): about 2.3×.
  - 1.3× punch-in (about 831 px): about 2.6×.
  - 1.5× punch-in (720 px): 3.0×.
  - 2× punch-in (540 px): 4.0×.
- Classical resamplers (Lanczos and similar) usually look acceptable up to about 2–2.5× with light sharpening. Beyond that, AI SR (Real-ESRGAN class) is what tools and vendors reach for. This rule of thumb is synthesised from the sources above, not measured.
- Phone footage is often already heavily processed (denoise and sharpening in the phone's pipeline) and compressed at a low bitrate. That reduces real detail below what "1080" suggests, so the safe punch-in is lower than it would be for camera-original 1080.
- If Instagram is the only destination, the real viewing resolution is about 1080–1440 wide (see the Instagram section). A 1.3× punch-in then means an upscale of only about 1.1–1.4× relative to what viewers see. On IG, punch-ins are far less risky than the 4K numbers suggest.

### Gaps
- No controlled source gives a perceptual threshold, such as "beyond X% crop viewers notice softness on a phone screen". Testing on our own footage is needed.

## ffmpeg / OpenCV resampling filters and filter chains

### Takeaway
For live-action upscaling, Lanczos (3 taps, ffmpeg's default for `flags=lanczos`) is the consensus default. Spline and bicubic ring less but look softer, and higher-tap Lanczos is sharper but rings more. The Academy Software Foundation's encoding guidelines recommend `lanczos+accurate_rnd` for resizing and `spline+full_chroma_int+accurate_rnd` for chroma or format conversions. They also recommend `zscale` for colour matrix and range conversion.

### Cited Findings
- ASWF Encoding Guidelines recommendations:
  - Resizing with `scale`: `-sws_flags lanczos+accurate_rnd`.
  - 4:2:x to RGB or other Y'CbCr: `spline+full_chroma_int+accurate_rnd`.
  - "Enable everywhere (rarely harmful)": `spline+full_chroma_int+accurate_rnd+full_chroma_inp`.
  - `accurate_rnd` reportedly makes no visible difference in FFmpeg 5 and later.
  - Example (labelled an example, not a recommendation): `scale=flags=lanczos+accurate_rnd+full_chroma_int:sws_dither=none:param0=5`, where param0 sets the Lanczos filter size to 5 taps instead of the default 3.
  - [ASWF EncodeSwsScale](https://academysoftwarefoundation.github.io/EncodingGuidelines/EncodeSwsScale.html)
- ASWF on zscale:
  - Use `zscale` for range and matrix conversion. libswscale's full-to-limited conversion makes white too bright from 10-bit sources.
  - zscale is "slightly softer than libswscale in places", and which looks better depends on the material.
  - Example: `zscale=matrix=709:range=limited:filter=lanczos`.
  - zscale needs `--enable-libzimg`.
  - [ASWF EncodeSwsScale](https://academysoftwarefoundation.github.io/EncodingGuidelines/EncodeSwsScale.html)
- ASWF: for live action "the consensus is typically the lanczos filter". Animation and motion graphics may suffer from Lanczos ringing. — [ASWF EncodeSwsScale](https://academysoftwarefoundation.github.io/EncodingGuidelines/EncodeSwsScale.html)
- ffmpeg scaler docs:
  - Lanczos defaults to 3 taps (param0 changes the width).
  - Bicubic params default to B=0, C=0.6 (param0/param1).
  - spline is an "unwindowed natural bicubic spline".
  - [ffmpeg-scaler docs](https://ffmpeg.org/ffmpeg-scaler.html), as summarised via search
- Doom9 forum views:
  - Lanczos-4 is sharper than Lanczos-3 but rings more.
  - High-tap Lanczos and sinc are rated "bad". Low-tap Lanczos, cubic and spline are rated acceptable.
  - One user prefers spline for live-action sharpness.
  - [Doom9 thread](https://forum.doom9.org/archive/index.php/t-160593.html); [Doom9 Lanczos4](https://forum.doom9.org/archive/index.php/t-161263.html)
- ffmpeg `unsharp` parameters (from the docs):
  - Matrix sizes (`lx`, `ly`, `cx`, `cy`) must be odd integers from 3 to 23. Default is 5.
  - Amount: reasonable values are -1.5 to 1.5. Positive sharpens, negative blurs.
  - Defaults: `luma_amount=1.0`, `chroma_amount=0.0`, i.e. `unsharp=5:5:1.0:5:5:0.0`.
  - The docs' "strong" example is `unsharp=7:7:2.5`.
  - ffmpeg `unsharp` has NO threshold parameter, unlike Photoshop or Resolve unsharp mask.
  - [ffmpeg filters docs mirror: unsharp](https://ayosec.github.io/ffmpeg-filters-docs/7.1/Filters/Video/unsharp.html)
- A guide gives `unsharp=3:3:0.5:3:3:0.0` as a "light" sharpening preset. — [Apidog/dev.to guide](https://dev.to/apilover/how-to-upscale-and-enhance-video-quality-with-ffmpeg-scaling-denoising-stabilization-67p) (secondary blog)
- The same guide recommends the order denoise → scale → stabilise, so noise isn't enlarged. — [dev.to guide](https://dev.to/apilover/how-to-upscale-and-enhance-video-quality-with-ffmpeg-scaling-denoising-stabilization-67p)
- OpenCV `resize` has the equivalent interpolation choices (INTER_CUBIC, INTER_LANCZOS4). No page fetched benchmarked them against ffmpeg.

### Inferences
- Suggested conservative chain for a 1080×1920 phone clip → 2160×3840 (synthesised from the docs above, untested):
  `hqdn3d=1.5:1.5:3:3, scale=2160:3840:flags=lanczos+accurate_rnd+full_chroma_int, unsharp=5:5:0.6:5:5:0.0, noise=alls=3:allf=t`
  - Sharpen AFTER scaling: the radius is then relative to output pixels, and 5×5 at 4K is a fine radius.
  - Keep amount ≤ about 0.8 to avoid halos on edges and skin. `unsharp=5:5:0.8` is at the strong end for faces.
  - Use chroma amount 0. Chroma sharpening adds colour fringing.
- Because ffmpeg `unsharp` lacks a threshold, light pre-denoise (hqdn3d) plays the role of the threshold: it keeps the sharpener from amplifying sensor noise and compression blocks.
- For a punch-in, do crop and scale in ONE resample: `crop=w:h:x:y,scale=2160:3840:flags=lanczos`. Cascading two resizes (e.g. the editor scales to 1080 and then the export scales to 4K) softens the image further.

### Gaps
- The exact defaults of hqdn3d (believed to be 4:3:6:4.5) and nlmeans (believed to be s=1, p=7, r=15) were not verified from a fetched page. The full ffmpeg-filters page was too large to read. Check against [ffmpeg-filters](https://ffmpeg.org/ffmpeg-filters.html) or the [denoise wiki](https://trac.ffmpeg.org/wiki/denoise).
- No source gave a measured side-by-side of Lanczos, spline and bicubic on talking-head upscales.

## Denoise before sharpening, and adding grain

### Takeaway
Denoise lightly before scaling and sharpening, so noise and compression blocks aren't magnified. Use hqdn3d at low strength. nlmeans is reported to help low-res or noisy sources but can make clean 1080p+ footage look blocky. Adding a little fine grain after sharpening is used in practice (for example on Topaz community upscales), but no source validates it specifically as a way to hide upscaling.

### Cited Findings
- hqdn3d: higher values remove more noise but blur fine detail. nlmeans helped low-res, very noisy footage but made 1080p+ or low-noise footage look worse and blockier. — [Shotcut forum](https://forum.shotcut.org/t/reduce-noise-replace-smartblur-with-hqdn3d-or-nlmeans/8631/12); [ffmpeg denoise wiki](https://trac.ffmpeg.org/wiki/denoise) (wiki not fetched)
- A Topaz community upscale adds grain back with ffmpeg's `noise` filter after upscaling and encodes libx265 at CRF 14 with `-tune grain`. — [Topaz community post](https://community.topazlabs.com/t/britney-spears-4k-upscale-including-download/105616.md)
- Real-ESRGAN's realesr-general-x4v3 has a `-dn` denoise-strength option to balance noise against over-smoothing. — [Real-ESRGAN GitHub](https://github.com/xinntao/Real-ESRGAN)

### Inferences
- Grain is fragile on Instagram. Its encoder spends bits on grain or removes it, and fine grain at 4K is mostly averaged away when Instagram downscales to about 1080. If grain is used, apply it at the delivery resolution, keep it subtle (e.g. `noise=alls=2..4:allf=t`), and make it temporal (`allf=t`) so it doesn't look like a static overlay. Heavy grain can make IG's re-encode blockier. (Inference; not tested.)
- AI-SR output often has a "waxy" or over-smooth skin look. Light grain is the usual creative fix, and it also masks per-frame SR flicker in flat areas.

### Gaps
- No tested evidence on how grain survives Instagram's transcoder.

## AI super-resolution on CPU (speed, quality, licences)

### Takeaway
- Fastest CPU options: OpenCV dnn_superres FSRCNN and ESPCN (milliseconds per small image), but they add little real detail.
- Real-ESRGAN realesr-general-x4v3 is the practical "real detail" model: tiny, BSD-3. No published CPU-only timing was found, and it must run in fp32 on CPU.
- EDSR and SwinIR are seconds per image on CPU, which is impractical for 4K video.
- Per-frame SR (Real-ESRGAN, GFPGAN, CodeFormer) causes temporal flicker. BasicVSR++ is temporally stable but softer and heavy.

### Cited Findings
- OpenCV dnn_superres benchmarks on an Intel i7-9700K CPU (4.x docs):
  - ESPCN: about 0.0055 s (3×) and 0.0043 s (4×).
  - FSRCNN: about 0.0088 s (3×) and 0.0053 s (4×).
  - LapSRN: about 0.28 s and 0.12 s.
  - EDSR: about 2.46 s (3×) and 1.61 s (4×), on small Set5-type images.
  - On a 768×512 image at 4×: ESPCN about 0.012 s, FSRCNN about 0.013 s, LapSRN about 0.28 s, EDSR about 3.27 s.
  - [OpenCV dnn_superres benchmark](https://docs.opencv.org/4.x/dc/d69/tutorial_dnn_superres_benchmark.html); [opencv_contrib README](https://github.com/opencv/opencv_contrib/blob/master/modules/dnn_superres/README.md)
  - The 5.x docs show different numbers (EDSR about 5.9 s), so treat them as order-of-magnitude. — [OpenCV 5.x doc](https://docs.opencv.org/5.x/dc/d69/tutorial_dnn_superres_benchmark.html)
- Real-ESRGAN:
  - Licence is BSD-3-Clause.
  - realesr-general-x4v3 is a "tiny small model for general scenes" and supports `-dn` denoise strength.
  - `--face_enhance` uses GFPGAN and is off by default.
  - `--tile` exists, and tiling "may cause block inconsistency".
  - The default is fp16, and `--fp32` is available.
  - A video script exists (`inference_realesrgan_video.py`).
  - [Real-ESRGAN GitHub](https://github.com/xinntao/Real-ESRGAN)
- Running Real-ESRGAN on CPU with the default half precision errors out, so fp32 is required on CPU. — [Real-ESRGAN docs FAQ (mintlify mirror)](https://mintlify.com/xinntao/Real-ESRGAN/resources/faq)
- realesr-general-x4v3 has 32 conv layers and 64 features. The project notes tiny models "may be more robust" but "performance may be limited". GPU reference: about 30 ms per 512×512 frame in fp16 on an RTX 5060 Ti. — [Real-ESRGAN Compact (HF fastforks)](https://huggingface.co/fastforks/compact)
- Optimised video inference went from 0.8 to 4.6 fps on an R9-5900HX plus RTX 3080 Laptop (GPU fp16), not CPU. — [Real-ESRGAN PR #650](https://www.github.com/xinntao/Real-ESRGAN/pull/650)
- An OpenVINO build of Real-ESRGAN exists, the relevant route for faster Intel CPU inference. — [HF Real-ESRGAN-OpenVINO](https://huggingface.co/ibrhr/Real-ESRGAN-OpenVINO) (not fetched)
- SwinIR-Light: 756 ms GPU / 6.3 s CPU total inference in one paper. The CPU model and image size are not given in the snippet. — [LIPT paper, arXiv 2404.06075](https://arxiv.org/pdf/2404.06075v1)
- Per-frame SR flicker:
  - "SISR methods like Real-ESRGAN produce photo-realistic images but struggle with temporal consistency in video... flickering or inconsistent textures across frames." — [arXiv 2505.10589](https://arxiv.org/pdf/2505.10589)
  - BasicVSR++ is temporally smooth but "suffers from lack of details". Per-frame GAN SR is sharper but flickers and aliases. — [VideoGigaGAN, CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Xu_VideoGigaGAN_Towards_Detail-rich_Video_Super-Resolution_CVPR_2025_paper.pdf); [BasicVSR++ paper](https://arxiv.org/pdf/2104.13371)
- BasicVSR++ ships via OpenMMLab MMagic/MMEditing, listed as Apache-2.0. No separate weights licence was found. — [MMagic BasicVSR++ README](https://cdn.jsdelivr.net/gh/open-mmlab/mmagic@main/configs/basicvsr_pp/README.md); [MMagic model zoo](https://mmagic.readthedocs.io/en/latest/model_zoo/video_super_resolution.html)

### Face restoration (GFPGAN, CodeFormer): identity and flicker risk, licences
- GFPGAN is Apache-2.0. v1.3 is "more natural" but has "a slight change on identity". v1.4 gives "slightly more details and better identity than V1.3". It builds on a StyleGAN2 prior, and the third-party licence for that component is not stated on the README. — [GFPGAN GitHub](https://github.com/TencentARC/GFPGAN)
- CodeFormer uses the S-Lab License 1.0:
  - Redistribution and use are allowed for non-commercial purposes.
  - Commercial use requires contacting the contributors.
  - "Non-commercial" is not defined.
  - The Replicate API of CodeFormer "cannot be used commercially".
  - [CodeFormer LICENSE](https://github.com/sczhou/CodeFormer/blob/master/LICENSE); [Replicate CodeFormer](https://replicate.com/sczhou/codeformer)
- Identity drift and flicker on video:
  - GFPGAN and CodeFormer show visible discontinuities around eyes and wrinkles across frames.
  - CodeFormer's per-frame identity score swung from 0.4552 to 0.6392 over a few frames.
  - Another paper says CodeFormer "fails to retain key identity details".
  - Cause: no temporal constraints when applied frame by frame.
  - [arXiv 2410.11828](https://arxiv.org/html/2410.11828v1); [arXiv 2408.05205 (KEEP)](https://arxiv.org/pdf/2408.05205); [arXiv 2507.10293 (IP-FVR)](https://arxiv.org/pdf/2507.10293); [arXiv 2404.19500](https://arxiv.org/pdf/2404.19500)

### Inferences
- For a client talking-head reel, the identity risk plus the flicker makes per-frame face restoration (GFPGAN, CodeFormer) a poor default. The face is the focal point, and small changes to eyes, teeth or skin read as "not them" or as AI. CodeFormer is also licence-blocked for commercial client work without permission. GFPGAN (Apache-2.0) is legally OK, but keep `--face_enhance` OFF, or blend it at low opacity if used at all.
- CPU budget estimate, unverified: realesr-general-x4v3 at 4× on 1080×1920 input is a 4320×7680 output, then downscaled to 2160×3840. Using GPU ratios as a guide, expect roughly a second or more per frame on a modern desktop CPU in fp32. A 60 s, 30 fps clip (1800 frames) could take on the order of an hour or more. This is a guess extrapolated from GPU numbers; benchmark locally before relying on it. A cheaper path: run SR at 2× effective scale, or only on punched-in shots.
- Licence summary for commercial use:
  - Real-ESRGAN: BSD-3, OK.
  - GFPGAN: Apache-2.0, OK, but check the StyleGAN2-derived parts.
  - OpenCV dnn_superres: OpenCV is Apache-2.0. Model weights come from the original papers' repos and their terms were not checked.
  - BasicVSR++ / MMagic: Apache-2.0 per metadata. Weights terms not confirmed.
  - SwinIR: licence not verified in this research.
  - CodeFormer: NON-commercial (S-Lab 1.0). Avoid for client work without permission.
- Mitigating flicker from per-frame SR: blend the SR output with a Lanczos upscale (e.g. 50–70% SR), add light temporal denoise after SR (hqdn3d with a temporal component), and add fine temporal grain. These are common practitioner tactics, not sourced here.

### Gaps
- No measured CPU-only per-frame timing for realesr-general-x4v3, RealESRGAN_x4plus, SwinIR (full) or BasicVSR++ at 1080p input was found.
- SwinIR's licence and the BasicVSR++ weights licence were not confirmed from primary pages.
- No primary source on what "commercial" means under the S-Lab licence.

## Instagram: upload 4K vs 1080p (2025–2026), bitrate, sharpness after re-encode

### Takeaway
No independent, controlled 4K-vs-1080p Reels test was found. Most secondary sources say IG plays back at about 1080p and that 4K uploads give no visible gain, or can look worse. However, Instagram's own Edits guidance (2026) recommends exporting at **2K, HDR, 60 fps** for Instagram, which implies IG serves above 1080 on capable devices. IG also adjusts encode quality by popularity: less-watched videos get cheaper encodes.

### Cited Findings
- Instagram's official creators blog (Edits PM Gaurav Savla, © 2026): Edits records and exports up to 4K/60. For Instagram it recommends "export at 2K, HDR, and 60 fps". Instagram "will prioritize playback up to those settings" and "optimizes playback for mobile viewing, depending on your device and connectivity". Sharing directly from Edits gives "priority processing". — [Instagram Creators blog](https://creators.instagram.com/blog/best-camera-settings-instagram-reels)
- Mosseri (October 2024): IG biases to higher quality, meaning "more CPU intensive encoding and more expensive storage", for creators who drive more views. Less-watched videos move to lower quality "on an aggregate level". — [TechCrunch](https://techcrunch.com/2024/10/27/instagram-is-lowering-video-quality-for-unpopular-videos); [Tech Times](https://www.techtimes.com/articles/308041/20241028/instagram-mosseri-admits-decreasing-video-quality-uploads-that-arent-popular-why.htm)
- VideoProc (software vendor, no method published) ranks:
  1. 4K shot, then downscaled to 1080p by the user: "High".
  2. Native 1080p: "Good".
  3. 1080p upscaled to 4K: "Slightly pixelated".
  4. 4K compressed by IG directly: "Bad".
  - [VideoProc](https://www.videoproc.com/edit-4k-video/upload-4k-videos-to-instagram.htm)
- Claims that IG caps playback at 1080p for feed, Reels and Stories "as of 2026" and that 4K exports "mostly just increase your file size and upload time" come from a creator blog with no test data. — [Lilach Bullock](https://www.lilachbullock.com/what-resolution-export-instagram-reels/)
- KineMaster: "it's possible your 4K video will look worse than a 1080p version". — [KineMaster blog](https://kinemaster.com/blog/optimize-for-instagram-reels)
- Conversely, Finchley recommends shooting and editing in 4K and then exporting to IG specs. — [Finchley](https://www.finchley.co.uk/finchley-learning/4k-video-editing-for-instagram-how-to-maintain-quality)
- Bitrate suggestions vary: about 8–12 Mbps for native 1080p, and up to 20 Mbps when the 1080p export is downscaled from 4K. — [ManyChat](https://manychat.com/blog/the-right-instagram-reel-size/)
- A low-bitrate 4K file is said to look worse after processing than a high-bitrate 1080p file. — [summary of creator guides via search](https://www.lilachbullock.com/instagram-reels-blurry-after-uploading/)
- Enable "Upload at highest quality" in IG settings. It is reportedly off by default. — [KineMaster](https://kinemaster.com/blog/optimize-for-instagram-reels); [Later](https://later.com/resources/videos/how-to-upload-high-quality-reels-on-instagram/)
- No official 2025 Instagram or Mosseri announcement of "4K Reels" was found. — search result, no source

### Inferences
- The strongest evidence is the official one: IG's own team recommends **2K** (1440×2560) for Reels. A 2160×3840 master is fine to keep as the deliverable, but uploading 1440×2560 (or 2160×3840 at a high bitrate) is likely to give the IG encoder a cleaner input than 1080×1920. The upscale-and-sharpen work done on a 1080 source mainly benefits non-IG uses of the 4K file, plus a modest IG gain at 2K.
- Downscaling our sharpened 4K master to 1440 or 1080 for upload *itself* acts as a supersample. Halos and AI artifacts shrink, so a slightly stronger sharpen at 4K can look right after downscaling. Judge sharpness at the upload resolution on a phone, not at 100% on a 4K monitor.
- Avoid over-sharpening and heavy grain for IG. Both cost bits in IG's encoder, which at low bitrates shows up as blocking or smearing.
- Keep the upload bitrate high and give IG a high-quality input: H.264 High or HEVC, about 20–35 Mbps at 1440p, or about 40–60 Mbps at 2160p. These figures are an inference from general guidance; no IG-specific test supports exact numbers.
- Under 25 MB file targets (the house rule for exports) at 4K would force very low bitrates on clips longer than a few seconds (25 MB over 60 s ≈ 3.3 Mbps). That would look worse than a well-encoded 1440p/1080p file. This is the most important practical trade-off to flag. (Inference.)

### Gaps
- No independent, methodical 2025–2026 A/B test (same clip uploaded at 1080/1440/2160, then downloaded and measured, e.g. with VMAF) was found.
- Instagram does not publish its transcoding ladder or the max bitrate served for Reels.
