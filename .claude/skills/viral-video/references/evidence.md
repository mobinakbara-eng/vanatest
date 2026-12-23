# What measured data says (studied 2026-12-23)

## Zappi 2026: 3,303 social video ads, US and UK, YouTube/Facebook/Instagram/TikTok
Survey scores ("Creative Power", 1-6.9), category held constant, features tagged by AI. It measures **ads**, not organic views,
and shows correlation, not proof. Zappi sells ad testing.

| Feature | Creative Power | Chance of top 20 % | What it mainly lifts |
|---|---|---|---|
| Positive, resolved ending | **+0.46** | 1.5x | resonance +0.54, distinctiveness +0.60 |
| Twist (expectation built, then broken) | +0.45 | 1.8x | standing out |
| One memorable image (visual hook) | +0.40 | **2.4x** | distinctiveness +1.30 |
| Product shown **with visible result** | +0.40 | 1.6x | persuasion +0.52 (highest) |
| Full arc: problem, tension, release on screen | +0.40 | 1.5x | |
| Surprise of any kind | +0.35 | 1.7x | distinctiveness +1.65; persuasion -0.09 |
| Humour | +0.33 (absurd +0.46, plain joke +0.01) | 1.7x | distinctiveness +1.33; persuasion -0.22 |
| 3+ brand assets | +0.30 | 1.3x | brand connection +0.70 (only real lever) |
| Tension opened, never resolved | +0.06 | 1.1x | nothing |
| No story: montage or feature list | -0.19 | 0.8x | |
| Product used, no result shown | -0.01 | 1.0x | nothing |

Also: brand colours lift brand connection (+0.74) far more than a pack shot (+0.15). About 1 brand-made ad in 8 held viewers
for 3 seconds (nearly 4,000 in-market ads). Creator-style content stands out (+0.46 vs -0.53) but loses the brand (-0.67 vs +0.60).

**How to use it**
- Reach: visual hook plus twist or absurd premise, resolved ending.
- Leads: visual hook plus visible result plus CTA. Jokes do not sell.
- Always: brand colour and one constant element all through, not a logo at the end. If the twist is the product or result,
  the brand is remembered with it.
- Visual-hook test: could a viewer describe one image from it tomorrow?

## Meta/Toluna (Reels ads, reported by Social Media Today, Dec 2025)
More likely to be in the top 20 % for purchase intent: extra context such as USPs 5.3x; brand visible but at most 25 % of the time 4.8x;
product shown more than once 2.7x; speech and music together 2.1x; CTA 1.9x; brand shown more than once 1.8x;
brand and message within 5 s 1.7x; hook in picture and sound 1.5x; everyday scenes with people 1.5x. Meta sells these ads.

## Google ABCD (YouTube ads)
Attention (start inside the story, tight framing), Branding (early, often, also spoken), Connection (people, one simple message),
Direction (specific CTA, shown and spoken). Google sells these ads.

## Safe zone, 1080x1920
Reported Meta margins for Reels ads: top 14 % (270 px), bottom 35 % (672 px), sides 6 % (65 px). Third-party guides agree;
Meta's own page not seen. No published figures for organic Reels.
- For **ads**: key text between y 270 and y 1248.
- Our captions end at y 1600 (`pipeline/render.py`, `render_s2.py`). That is the approved organic look; **do not reuse it for paid ads
  without moving the captions up**, and check organic posts in the app preview.
- Overlay: `ffmpeg -i in.mp4 -vf "drawbox=65:270:950:978:red@0.6:4" -frames:v 1 check.png`

## Reading speed
Old guidelines say 12-17 characters per second. An eye-tracking study (74 viewers, 12/16/20 cps, film clips) found that most viewers
kept up even at 20 cps; slow subtitles in English clips caused re-reading and frustration.
Working rule: captions that repeat speech up to 20 cps, never held artificially long. Key text that is **not** spoken about 12-15 cps
(own estimate), because the viewer must read and listen at once.

## Emotion and sharing (search summaries read 2026-12-23, papers not read in full)
- Berger/McDuff (facial coding, hundreds of video ads): high arousal raises sharing, **sadness and confusion lower it**.
  A sad scene needs a turn into relief, awe or warmth.
- Akpinar/Berger 2017 "Valuable Virality": emotional ads get shared; they only help the brand when the brand is **part of the plot**.
- Tannenbaum et al. 2015 (127 articles): fear appeals work on average (d = .29), weaker without a way out. No backfire found.
- Robalino/Hershfield 2023 (about 50,000 savers, Mexico): seeing one's older self raised one-time payments only modestly. Good story device, no proof of sales.
- DocMorris "Take Care" (old man trains, reason shown last): **give a struggling character a goal and hold back why.**
- Ground text is unreadable on a fast low camera run: stand the words up in the path (tested in `vana/riss/film3d/probe.py`).
- Cut a rough timing version from existing footage before any long render; it exposes reading time and story gaps cheaply.
