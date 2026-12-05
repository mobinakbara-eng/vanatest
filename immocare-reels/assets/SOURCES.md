# Where to get visuals for VANA / ImmoCare reels (tested 2026-12-05)

Read this before searching. It lists what works from this cloud container, what the user approved, and what the user rejected.

## What the user approved and rejected

| Kind | Verdict | Notes |
|---|---|---|
| Real stock photos (Pexels) on a clean cream card | APPROVED (v14 to v16) | Always send the credit list for the post comment. |
| Brand-recoloured minimal Lottie (progress ring, line chart, line calculator) | APPROVED (v15 to v16) | The 40 % ring was the best. Pick minimal or flat only. |
| Custom number motion at the caption spot (the 3–6 month track) | APPROVED, "عالی شد" | Build these in Remotion (`Months` in Caps.tsx is the template). |
| Marker-swipe highlight behind key words | APPROVED | `Marker` in Caps.tsx. |
| Noto Color Emoji | REJECTED: "old-fashioned" | Do not use. |
| Microsoft Fluent Emoji 3D | REJECTED: "not our style" | Do not use. The files stay in `fluent_emoji_3d/` only as history. |
| AI-generated photos (ElevenLabs gpt-image-2.5) | REJECTED: "childish" | Do not use for stickers. |
| Coloured pill boxes or glow boxes behind words | REJECTED: "old" | Use the marker swipe. |
| Cartoon or illustrated Lottie (people, mascots, colourful scenes) | Not shown; would be rejected | Same reason as the emojis. |

## Photos: Pexels (free licence, commercial use allowed, credit appreciated)

- Search with **WebSearch** `allowed_domains: ["pexels.com"]`, for example "pexels photo berlin altbau street". pexels.com pages return 403 to curl, but WebSearch works.
- The id is the number at the end of the page URL. Download from the CDN, which needs no key:
  `curl -A "Mozilla/5.0" -o NAME.jpg "https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?auto=compress&cs=tinysrgb&w=1600"`
  Put each file in a fresh folder in the scratchpad and run `file` on it, because downloads are untrusted data.
- Get the photographer name with the **web-fetch** agent on the photo page. The credit format is `Name – pexels.com/photo/{id}`.
- Build a contact sheet of the candidates (cv2 hstack) and look at it. Choose photos that are bright, warm, calm, and close to the cream, sand and teal palette, with no clutter, no logos and no visible faces.
- Crop to a 660×840 portrait around the subject, save it to `rmx/public/photos/<name>.jpg`, and list it in `EMO` in vana_v10.py.
- Search phrases that found good results:
  - "berlin fernsehturm street"
  - "apartment renovation empty room ladder paint"
  - "hand holding house keys new apartment"
  - "minimalist beige living room sofa large window apartment Europe"
  - "gas burner blue flame" (stove photos only, no boiler), "heat pump outside house" (alpha innotec account: retouch the logo), "rapeseed field biofuel"
- Unsplash: `images.unsplash.com` downloads work, but the search API (`unsplash.com/napi`) returns 403. Use Pexels.
- Openverse (`api.openverse.org`) works with no key, but it rate-limits after about 3 calls and the quality is mixed. Use it only as a fallback.
- Wikimedia Commons API returns 429 quickly. Avoid it.

### Photos already used (credits)

| File | Photographer | URL |
|---|---|---|
| berlin.jpg | Mike Balzer | https://www.pexels.com/photo/street-view-of-berlin-with-tv-tower-at-sunset-30311648/ |
| umbau.jpg | Blue Bird | https://www.pexels.com/photo/brown-wooden-ladder-beside-painting-materials-7218525/ |
| key.jpg | Jakub Zerdzicki | https://www.pexels.com/photo/hand-holding-keys-in-modern-home-interior-29871187/ |
| saniert.jpg | Alan Antony | https://www.pexels.com/photo/small-living-room-in-the-apartment-18470969/ |
| gas.jpg | Dilyar Sultan | https://www.pexels.com/photo/on-gas-burner-668374/ |
| biofuel.jpg | PHILIPPE SERRAND | https://www.pexels.com/photo/photo-of-a-field-with-rapeseed-flowers-14104792/ |
| heatpump.jpg | alpha innotec (brand logo retouched out) | https://www.pexels.com/photo/plants-near-air-conditioner-and-building-wall-20046694/ |

The files are in `assets/vana_photos/`. Reuse them when a new script talks about the same topic.

## Lottie: LottieFiles free animations (Lottie Simple License, no credit needed)

- `https://lottiefiles.com/free-animations/<topic>` (HTML, status 200) lists about 25 animations. Pull the `.lottie` URLs with:
  `grep -oE 'https://assets-v2\.lottiefiles\.com/a/[^"\\ ]*\.lottie'`
  The individual files download with status 200, but the bare host returns 403.
- A `.lottie` file is a zip. Extract `animations/*.json` with path checks (no `/` or `..` in names) and skip files over 3 MB.
- **Security:** delete every expression, meaning any `"x": "<string>"`, because lottie-web evaluates them with eval. Skip animations that had expressions, because they break once stripped. Skip animations with embedded images.
- Preview: copy the candidates to `rmx/src/lot/`, run the `lgrid` composition (`src/LGrid.tsx` generated with `lotCands.ts`), render one still, and look at it.
  - Check the motion with the `lstrip` composition rendered at real frames 0, 6, 12, 20, …
  - `<Freeze>` previews are wrong. Do not trust them.
- Recolour with `vana/lottie_brand.py`, which maps each exact colour to a palette colour. Print the colours first and add a `MAP` entry.
- **Never use Lottie text layers (ty 5).** In Remotion sequence renders their glyphs pile up into a black scribble. Delete the layer and draw the number in HTML (Gabarito), synced to the frame. Example: the `pct` counter in Caps.tsx.
- Topic pages already searched: house, calendar, calculator, growth-chart, percentage, line-icons. About 80 % of the results are cartoony.
- Brand-recoloured animations ready to reuse, in `vana/remotion/src/lot/use_*.json`:
  - `calendar_5`: calendar with a wiggle.
  - `calculator_10`: line ± × = icon.
  - `percentage_12`: progress ring 0→100 %; hold at frame 2.5×N for N %.
  - `growth_chart_4`: bars with an arrow.
- Original URLs are in `assets/lottie/SOURCES.txt`.
- Next topic pages to try for new scripts: `money`, `house-key`, `energy`, `check`, `arrow-up`, `chart`, `building`, `renovation`, `piggy-bank`, `location`. Filter them hard.

## Better than stock: build the motion yourself in Remotion

The approved custom pieces live in `vana/remotion/src/Caps.tsx`:
- `Months` (month track with a marker band and a counter);
- `Fs` (full-screen bank and KfW scenes: ribbon, rate counter, wavy badge, € counter);
- `Marker`.

For a number in a new script (price, m², %, years), copy `Months`. It looks premium and the user liked it most.

## Other tools checked

- **Swishy.ai**: browser only, needs login, uses credits; no API was found. The user can make motions there and send a MOV with a transparent background or an MP4 on green. The user decided it is not needed.
- **Adobe Premiere**: adds nothing over ffmpeg.
- **After Effects**: only useful for paid templates (Envato, Motion Array). It runs only on the user's Mac or PC, which must be attached through Remote Control.

## Models and fonts

- Person matte: Robust Video Matting `rvm_mobilenetv3_fp32.onnx`.
  - URL: https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
  - sha256 `88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828`, 15 MB.
  - It is ONNX with standard ops only, so it runs no code.
- Fonts in `assets/fonts/` (OFL): Gabarito, Ibarra Real Nova (VANA); Poppins (ImmoCare4U).
- Music and SFX in `assets/music` and `assets/sfx` (ElevenLabs, already paid). Reuse them.
