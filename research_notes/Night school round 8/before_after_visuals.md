# Before/After Visuals for Renovation and Real-Estate Short-Form Video (2025–2026): Techniques, Coded Reproduction, On-Site Capture, German Law

Scope note: about 18 searches and fetches. Most technique and timing guidance comes from vendor or tool blogs (Tella, Runway, Revid, Kapwing, Morphic, Imagen AI). These are useful practitioner rules of thumb, not measured performance data. I found **no independent study** that compares how different before/after transition types perform.

## Q1. Which before/after transitions are premium and which are cheap; how long to hold before, wipe and hold after

### Takeaway
The safe default is a **linear slider/wipe**: hold the before for 2–3 s, wipe for 1–2 s, hold the after for 3 s or more. Give it a thin white edge line (or feathered edge) and small Before/After labels. All of this only works when the two frames line up exactly. Most sources say alignment matters more than which transition you pick. Hand-swipe and match cuts are popular "creator-native" options. Timelapse is a different format: it shows the process, not just the outcome.

### Cited Findings
- **Slider timing:** a slider reveal of about 2–4 s for a static before/after shot. Too fast and viewers can't take in the change; too slow and it drags. Example structure: before ≈2 s, transition ≈2 s, after ≈3 s. — [Revid blog](https://www.revid.ai/blog/before-after-videos) (summarised in search results; one source's rule of thumb)
- **Tella "before and after comparison" recipe:**
  - Hold on before: 2 s (starter) or 3 s (real-estate example).
  - Wipe: 1.5 s (starter), 2 s with a soft edge (real estate), or 1 s (SaaS overlay).
  - Direction: left to right.
  - Edge: a thin white line or a feathered edge.
  - Labels: small white "Before"/"After", or a caption such as "Newly renovated" bottom-left.
  - Layering: put the after image *under* the before so the wipe reveals it.
  - Variants: radial (clockwise) and gradient (darkest pixels first). The wipe can be tied to a spoken phrase.
  - Easing: not specified; described as linear.
  — [Tella Motion](https://www.tella.com/motion/before-and-after-comparison.md)
- **Wipe options:** linear, circle, gradient and diagonal wipes. A "start position" setting controls how much of the after image shows when the slider settles. — [Maglr before/after slider help](https://help.maglr.com/en/article/beforeafter-slider-1dboicx/) (via search summary)
- **Common transition families:** wipe, dissolve, split screen. A sequential cut from the same angle is a simpler option that is "almost as effective". — search summary of [Runway](https://runway.com/resources/before-after-video-generator) and [Revid](https://www.revid.ai/blog/before-after-videos)
- **Alignment is the precondition:** camera position, angle, distance and lighting must line up between the before and after shot. — [Runway](https://runway.com/resources/before-after-video-generator). Keep room lighting consistent so the change reads as the renovation, not as glare or posture differences. — [Revid](https://www.revid.ai/blog/before-after-videos)
- **Timelapse vs before/after:** a timelapse compresses many photos across weeks or months into a build sequence that shows the process. A before/after uses two photos and a few seconds to show the outcome. — [Runway](https://runway.com/resources/before-after-video-generator)
- **Hand-swipe:**
  - Cover the lens with a hand, then swipe away to reveal the new scene. Trim to smooth the join. — [Kapwing](https://kapwing.com/resources/how-to-do-transitions-on-tiktok)
  - Move in the same direction on both takes so the seam hides. — [Revid](https://www.revid.ai/blog/before-after-videos)
  - The usual mistake: the hand is too far from the lens and never covers the frame. It must fill the width and move fast enough to blur. — [Morphic](https://morphic.com/resources/vfx/hand-transition-effect)
  - Swipe-to-switch is popular with lifestyle and beauty creators for transformations. — [Plannthat](https://www.plannthat.com/top-five-instagram-reels-transitions/)
- **Match cut:** joins two clips through a shared visual element (composition, gesture, movement), which suits before/after. — [Uppbeat](https://uppbeat.io/blog/motion-graphics/video-transitions) (via search summary)
- **2.5D parallax:** splits a photo into depth-ordered planes that move at different speeds, with synthesized fill. This is different from true 3D geometry. The vendor claims AI cuts the work from hours to under a minute per image (vendor claim). — [PixVerse](https://pixverse.ai/en/blog/parallax-photo-animation)
- AI real-estate video vendors separate foreground from window views to build listing videos and claim an 80% cost cut (unverified marketing claim). — [Cloudpano](https://www.cloudpano.com/blog/how-to-cut-mls-real-estate-video-production-costs-by-80-with-ai)

### Inferences
- **Premium vs cheap (my synthesis from the alignment emphasis above, not a cited ranking):**
  - **Premium:** pixel-aligned frames; a slow linear or eased wipe (1.5–2 s) with a thin 2–4 px white divider and optional handle; restrained labels; an after hold long enough to scan the room (3 s or more); a slight synchronised push-in (Ken Burns) on both layers so the slider moves inside a living frame; a whoosh SFX timed to the wipe.
  - **Cheap:** misaligned frames that "jump" at the seam; stock template transitions (spins, glitch, star wipes); different white balance or time of day between shots; over-processed HDR "after" next to a dark phone "before", which also raises UWG risk (see Q4).
- **Suggested coded beat for a 9:16 reel (30 fps):**
  - Hold before 60–90 frames.
  - Wipe 45–60 frames with easeInOut (cubic), or linear if you want the "scan" look.
  - Hold after 90+ frames.
  - Optional "scrub back": the slider returns to about 50% and settles there for 1 s, so both states are visible at once.
  - These numbers come from the Tella/Revid ranges above.
- **Floor-plan animation and cost overlays:** I found no source with timing or style rules. A sensible coded approach:
  - Draw the plan lines on with an SVG stroke-dashoffset over about 1–1.5 s.
  - Cross-fade into the photo of the matching room.
  - Show the cost as a number counter ticking up over about 0.8–1.2 s, with an itemised list sliding in.
  - Treat this as a design choice, not a sourced standard.

### Gaps
- No platform or creator data (retention, watch time) comparing slider vs hand-swipe vs match cut vs timelapse. Nothing citable on which "performs" better.
- No sourced timing or style conventions for floor-plan animations or cost overlay graphics. The searches returned only parallax and freelancer pricing.
- No sourced timing for timelapse/hyperlapse cadence (frames per day, capture interval) specific to renovation.

## Q2. How to align two photos taken at different times for a clean slider, and how to build it in Remotion/ffmpeg

### Takeaway
The standard pipeline:
1. Detect ORB features in both photos.
2. Match them with brute-force Hamming.
3. Keep the best ~20% of matches.
4. Run `findHomography` with RANSAC.
5. Warp with `warpPerspective` onto the reference frame.
6. Crop to the common valid area.

A homography assumes a planar scene, or a pure camera rotation about the same point. In rooms, a moved tripod creates parallax that one homography cannot fix. So on-site repeatability (Q3) matters more than any algorithm. Renovation also changes the surfaces themselves (new tiles, paint), which breaks feature matches. Match on things that don't change: window frames, door frames, ceiling corners.

### Cited Findings
- **PyImageSearch `align_images` pipeline:**
  - Grayscale both images.
  - ORB keypoints and descriptors, defaults maxFeatures=500, keepPercent=0.2.
  - Brute-force Hamming matcher; sort matches by distance and keep the top 20%.
  - `cv2.findHomography(..., RANSAC)`, then `cv2.warpPerspective` to the template size.
  - The result is "not pixel-perfect" (slight double vision) and the method needs enough correspondences.
  — [PyImageSearch](https://pyimagesearch.com/2020/08/31/image-alignment-and-registration-with-opencv/)
- **LearnOpenCV:** detect ORB keypoints in both images. Only 4 correspondences are needed for a homography, but typically hundreds are detected. Use RANSAC with findHomography, then warpPerspective. — [LearnOpenCV feature-based alignment](https://learnopencv.com/feature-based-image-alignment-using-opencv-c-python) (page returned 403; content via search summary)
- The official OpenCV homography tutorial covers the theory and the findHomography/warpPerspective calls, with C++/Python/Java code. — [OpenCV docs](https://docs.opencv.org/3.4/d9/dab/tutorial_homography.html)
- LearnOpenCV also has a newer approach (ALIKED + LightGlue + MAGSAC++) for robust alignment, as an alternative to ORB. — [LearnOpenCV](https://learnopencv.com/?p=80541) (not read in full)
- **ffmpeg `xfade`:**
  - `offset` is when the transition starts relative to the first input.
  - `duration` defaults to 1 s.
  - offset ≤ (duration of first input − transition duration).
  - Chained clips must add up the earlier offsets.
  - Example: `xfade=transition=fade:duration=1:offset=4`.
  - `wipeleft`, `slideleft` and other names are built-in transition constants.
  — [FFmpeg wiki Xfade](https://trac.ffmpeg.org/wiki/Xfade?version=17); [vf_xfade.c source](https://ffmpeg.org/doxygen/8.0/vf__xfade_8c_source.html)
- **Remotion:** `wipe()` presentation, where the entering scene slides over the exiting one, with 8 directions (from-left … from-bottom-left). — [Remotion wipe docs](https://www.remotion.dev/docs/transitions/presentations/wipe). Custom presentations can clip the entering scene with an SVG `clipPath`, which is the basis for a true reveal slider. — [Remotion custom presentations](https://remotion.dev/docs/transitions/presentations/custom)

### Inferences
- **Recommended Python step (offline, before render):**
  - Pick a reference frame: usually the *after*, since it is the hero.
  - Use ORB (5000 features works better than 500 for high-res photos) or SIFT/AKAZE, with Lowe's ratio test, RANSAC reprojection threshold about 3–5 px, and a validity check (inlier count and ratio).
  - Then `warpPerspective`, compute the overlap mask, and crop both to the largest common rectangle at 9:16.
  - Optionally mask out the regions that changed during renovation from feature detection, or use ECC (`findTransformECC`) refinement on edges.
  - If the inlier ratio is low, flag the pair for manual review instead of shipping a "swimming" slider.
- **Remotion slider (no transition package needed):**
  - Stack `<Img after>` under `<Img before>`.
  - On the before layer, set `clipPath: inset(0 ${100-p}% 0 0)`, with p from `interpolate(frame, [hold, hold+wipe], [0,100], {easing: Easing.inOut(Easing.cubic)})`.
  - Draw a 3 px white divider at x=p% with a soft shadow and an optional circular handle.
  - Apply the same `scale` push-in to both layers so they stay registered.
- **ffmpeg-only fallback:** `xfade=transition=wipeleft:duration=1.5:offset=2.5` on two looped stills gives a hard-edged wipe but no divider line. Add the line with an animated `drawbox`/overlay, or render it in Remotion instead.

### Gaps
- No source tested homography quality on renovation pairs specifically, where surfaces change. The masking and ECC advice above is my inference.
- I did not read LearnOpenCV's exact parameter defaults (403 error).

## Q3. How to shoot before/after on site so the edit lines up; real-estate photography rules relevant to reels

### Takeaway
- **Lock the setup:** tape-mark the tripod feet, log the focal length and height, take phone reference stills of doorframe edges, fix white balance, and shoot the after at the same time of day.
- **Back up the before material before demolition**, because it can't be reshot.
- **Follow real-estate conventions:** 16–24 mm full-frame (about 10–16 mm APS-C), camera level for straight verticals, chest height or slightly lower, bracketed HDR plus a separate window-pull exposure.

### Cited Findings
- **Tripod discipline:**
  - Don't reposition the tripod legs between takes, and disable auto white balance.
  - Before demo day, put gaffer tape on the subfloor to mark tripod spots, take phone reference stills of exact doorframe edges, and log the focal length.
  — search summary of [Revid](https://www.revid.ai/blog/before-after-videos) / renovation guides
- Shoot the after from the same angle and position, ideally at the same time of day. — search summary citing [Bob Vila](https://www.bobvila.com/diy/renovation-photos.md) / [Remodelers Advantage](https://remodelersadvantage.com/picture-remodeling-project-photos/)
- Back up the before footage, ideally to two drives, before work starts. — [Revid](https://www.revid.ai/blog/before-after-videos) via search summary
- **Onion-skin overlays** (ghosting the old frame in the viewfinder) exist in stop-motion apps. A 2020 user found that some apps would not onion-skin imported photos, or would not match the original resolution, so test before relying on one. — [MetaFilter thread](https://ask.metafilter.com/346253/App-to-shoot-perfectly-aligned-photos)
- **Lens:** 16–24 mm on full frame is the standard for interiors; others use 16–35 mm; APS-C about 10–16 mm. Tilt-shift is the alternative for verticals; otherwise level the camera and correct in post. — [Imagen AI](https://imagen-ai.com/post/real-estate-photography-tips/) (editing-software vendor), [Photography Life](https://photographylife.com/real-estate-photography-tips)
- **Height:** opinions differ (chest, door-knob or lower). Too high shows too much ceiling; too low lets furniture block the flow of the room. — [Photography Life](https://photographylife.com/real-estate-photography-tips); [Digital Photography School](https://digital-photography-school.com/?p=69037)
- **Window pull:** a dedicated exposure for bright windows, masked over the ambient frame. HDR blends bracketed tripod frames taken at identical angles. — search summary of [Imagen AI](https://imagen-ai.com/post/real-estate-photography-tips/) and [CameraPro](https://www.camerapro.com.au/news-and-reviews/post/interior-real-estate-photography-essential-guide)
- Basic editors (Mac Photos, Microsoft Photos) can straighten verticals and tilt. — renovation-photo guide via search summary
- There is no binding industry rulebook; these are conventions. — overall search finding

### Inferences
- **On-site checklist for the pipeline:**
  1. Same body and lens, same focal length (zooms: tape the ring or use a prime).
  2. Tripod height measured in cm and written down.
  3. Tape marks plus a phone photo of the tripod's position relative to fixed features (radiators move during renovation, so use window and door frames).
  4. Fixed manual WB (e.g. 5000–5500 K) and manual exposure brackets.
  5. Same time of day and similar weather. Shoot both on overcast days, or both at the same sun angle.
  6. For video: a 5–10 s locked-off clip at each mark, so the slider can sit over subtle "live" motion.
  7. Shoot 4K horizontal plus a vertical safe frame, or shoot vertical natively for 9:16.
- **Keep it honest:** grade the before and after the same way (same HDR and preset strength). A dark, wide-angle-distorted before next to a glossy HDR after exaggerates the change and is a UWG risk (Q4).
- **Verticals in reels:** straight verticals matter even more in 9:16 because converging lines are very visible on a tall frame. Correct keystone with a perspective warp before alignment.

### Gaps
- No primary source on standard capture intervals for renovation timelapse (e.g. one photo every N minutes, a fixed GoPro per room).
- No current (2025–2026) review of iOS/Android ghost-overlay camera apps.

## Q4. German law: misleading before/after imagery (UWG §5/§5a), AI-enhanced/virtual staging disclosure, consent of owners/tenants, GDPR for visible personal items

### Takeaway
- **No German judgment** was found that deals specifically with edited before/after photos for craft or renovation work, or with virtual staging disclosure. Existing before/after case law is about cosmetic medicine (HWG), which doesn't apply to renovation.
- The general UWG rule still applies: imagery that gives a false impression of the work or the property can be misleading (§5) or withhold material information (§5a).
- **Since 2 August 2026, EU AI Act Art. 50(4)** requires deployers to clearly label AI-generated or substantially AI-manipulated realistic images and videos ("deepfakes" also cover objects and places). AI-furnished room photos are being treated as covered. Plain colour correction or scaling generally is not. Breaches may also be actionable under §3a UWG.
- **Customer homes:** get written, revocable, purpose-specific consent. Show no people, personal items, artworks, brand logos, house numbers or location hints.

### Cited Findings
- **Before/after case law (medical):** BGH, 31.07.2025 (I ZR 170/24) banned before/after advertising for hyaluronic nose/chin treatments under the Heilmittelwerbegesetz. ZDF's coverage notes consumers cannot tell whether a before/after photo was digitally edited afterwards. — [ZDFheute](https://www.zdfheute.de/politik/bgh-urteil-werbung-fotos-schoenheitsop-100.html); [Verbraucherzentrale NRW](https://www.verbraucherzentrale.nrw/urteile/bgh-verbietet-werbung-mit-vorhernachherbildern-bei-unterspritzungen-100036). Also OLG Frankfurt 06.11.2025 (6 U 40/25), against before/after images for non-indicated procedures (via search summary). *This is medical law and does not apply to renovation; the "consumers can't detect editing" reasoning is the transferable point.*
- **No renovation-specific case found:** LG Kempten 06.03.2025 (1 HKO 1417/24) is about a firm advertising craft work without being entered in the Handwerksrolle. It found the advertising misleading under §5 UWG because customers expect the firm to do the work itself. It says nothing about images. Appeal is at OLG München (29 U 1336/25). — [gesetze-bayern.de](https://www.gesetze-bayern.de/Content/Rtf/Y-300-Z-BECKRS-B-2025-N-41104?all=False)
- A virtual-staging vendor blog cites §5a UWG for transparent advertising. It names "polishing up worn parquet" as the kind of edit that would be misleading. Vendor blog, not legal authority. — [genroom.io](https://genroom.io/de/blog/ai-empty-room-to-furnished-pre-listing)
- A broker guide treats AI virtual staging as permissible and transparent labelling in the exposé as professional practice. That is a recommendation, not a statutory duty under UWG alone. — [uamr.de](https://www.uamr.de/?p=29020) (via search summary)
- **AI Act Art. 50 timing:** transparency duties apply from 2 August 2026. The 2 Dec 2026 grace period applies only to *providers'* machine-readable marking (Art. 50(2)) for systems already on the market, not to deployers' deepfake labelling. — [IHK Halle](https://www.ihk.de/halle/recht/transparenzpflichten-nach-der-ki-verordnung-7172022); [ra-plutte.de](https://www.ra-plutte.de/ki-kennzeichnungspflichten/) (via search summaries)
- **Heuking (28.05.2026) on Art. 50:**
  - Who: Art. 50(4) applies to deployers (any natural or legal person using AI). A company using an agency's AI output may still count as a deployer.
  - What: a deepfake (Art. 3 No. 60) is AI-generated or AI-manipulated image, audio or video that resembles real persons, **objects, places** or events and could falsely appear authentic. The Commission's draft guidelines read this broadly.
  - Not covered as a rule: AI-assisted standard edits (colour correction, background extension, scaling), but case by case. No de minimis threshold. The artistic exception does not cover classic product advertising.
  - Labelling: must be "clear and unambiguous"; German-language labels recommended (e.g. "KI-generiert"); English-only hashtags are riskier.
  - Fines: up to €15 m or 3% of turnover (Art. 99(4)(g)).
  - UWG: Art. 50 is likely a market-conduct rule under §3a UWG, so competitors, associations and consumer bodies could send cease-and-desist claims.
  — [Heuking](https://www.heuking.de/de/news-events/newsletter-fachbeitraege/artikel/kennzeichnungspflicht-fuer-ki-generierte-inhalte-auswirkungen-fuer-werbung-und-marketing.html)
- **Euronews DE (25.09.2026), "housefishing":**
  - The term covers AI-enhanced or AI-generated listing photos that make properties look better (ill-fitting furniture, distorted sockets, rooms that look larger).
  - It reports that an AI-furnished home photo counts as partly AI-altered and needs a visible label directly on the image.
  - It is unclear how small edits such as a changed wall colour are treated.
  — [Euronews](https://de.euronews.com/2026/09/25/stoppt-das-eu-ki-gesetz-housefishing-im-immobilienmarkt) (journalistic summary; the "icon" detail refers to an EU code or icon still being finalised and should be checked against the final Commission guidance)
- The IHK gives a caption under the image as a practical way to label AI images. — [IHK Halle](https://www.ihk.de/halle/recht/transparenzpflichten-nach-der-ki-verordnung-7172022)
- **Customer homes, ZDH (Zentralverband des Deutschen Handwerks) guidance on reference photos:**
  - If people are identifiable, you need consent both for taking and for publishing the photo. Better to show no people at all, since consent can be withdrawn.
  - For photos without people: inform customers in advance and get written consent (the ZDH provides a sample text).
  - In customer homes: show no personal items, pictures or other data, no house numbers outdoors, and no captions that allow conclusions about persons or the location.
  - Avoid third-party artworks (copyright) and logos or brands such as fittings (trademark and design rights).
  - Panoramafreiheit (the copyright exception for buildings seen from public places) does not remove privacy and personality-rights issues.
  — [ZDH](https://www.zdh.de/ueber-uns/fachbereich-organisation-und-recht/praxis-recht/veroeffentlichung-von-referenzfotos-im-internet/); [ZDH PDF 2024](https://www.zdh.de/fileadmin/Oeffentlich/Organisation_und_Recht/Themen/Praxis_Recht/20240219_2_Praxis_Recht_Referenzfotos_Update.pdf)
- A photo of a home can quickly become personal data under GDPR. — [dr-datenschutz.de](https://www.dr-datenschutz.de/fotos-wohnung/)
- **Consent form:** preferably written. It must be voluntary, with no disadvantage for refusing. — [Deutsche Handwerks Zeitung](https://www.deutsche-handwerks-zeitung.de/?p=341132). Inform the person of the right to withdraw (Austrian WKO note, analogous to GDPR Art. 7(3)). — [WKO](https://www.wko.at/oe/gewerbe-handwerk/berufsfotografie/rechtmaessigkeit-stellungnahme.pdf)
- **Related real-estate UWG enforcement:** DUH (Deutsche Umwelthilfe) used §5a(1) UWG against property ads that withheld mandatory energy information (GEG). This shows the material-information standard regulators apply to property ads. — [DUH complaint PDF](https://www.duh.de/fileadmin/user_upload/download/Marktueberwachung/klagen/20245-02-05_Klage_g.pdf) (via search summary)

### Inferences
- **Practical rules for the pipeline:**
  1. **Before and after must be real photos of the same object.** Never use another project's photo or a stock "before". A caption such as "Projekt in Berlin-Neukölln, 2026" helps truthfulness without revealing the address.
  2. **Grade both images equally.** Allowed: exposure, white balance, vertical correction, window pull. Not allowed: removing defects, cracks or stains from the after, or replacing materials. These are §5 risks.
  3. **Label any AI or virtual staging visibly on the frame**, e.g. "Visualisierung – KI-generiert" or "Virtuell eingerichtet", in German, for as long as the image is shown. Label AI-generated "after" renders of planned work as "Visualisierung/Planung", never as the result.
  4. **The OpenCV homography/warp and AI upscaling are standard edits** (geometry and scaling) and probably don't trigger Art. 50. Generative inpainting or outpainting of room content probably does. When in doubt, label.
  5. **Written consent** from the owner, and from tenants where they live there. It should cover filming, social-media publication and duration, and include a withdrawal clause. Remove or blur personal photos, documents, post with names, house numbers, licence plates and recognisable people. Avoid prominent brand logos and artworks.
  6. **Cost overlays:** prices shown must be real and representative (gross/net stated). Stating "ab"/"ca." with what's included avoids misleading-price claims. This is my inference; no source found specifically.
- Note that the medical before/after ban (HWG §11) does **not** extend to construction or renovation. Before/after advertising for renovation is generally allowed as long as it is truthful.

### Gaps
- No German court decision found on (a) edited or retouched before/after photos in craft or renovation advertising, or (b) virtual staging disclosure in property listings. Checking juris or beck-online, or the Wettbewerbszentrale case reports, would be needed.
- The final Commission guidelines and code of practice on Art. 50 labelling (icon format, treatment of minor AI edits) were not read. The sources above refer to drafts.
- Did not verify whether the IVD (Immobilienverband Deutschland) or ImmoScout24/Kleinanzeigen have their own virtual-staging labelling rules for listings.
- The sources on consent rules for tenants vs owners (Hausrecht) were thin; the ZDH page does not address it explicitly.
