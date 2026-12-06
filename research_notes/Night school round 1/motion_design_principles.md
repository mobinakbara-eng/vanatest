# Motion Design Principles → Measurable Rules for Coded Animation (social video, 30 fps)

Scope note: the named teachers (School of Motion, Ben Marriott, Jake Bartlett, Motion Design School, Domestika, Mt. Mograph, ECAbrams) publish most of their numbers in **video**, not text. I could find almost no text transcripts. Ben Marriott and ECAbrams returned nothing citable, and Jake Bartlett returned only course descriptions. The numbers below come from the few text sources that do publish values (School of Motion articles and transcripts, Mt. Mograph's blog, Adobe Community threads, practitioner guides). Where I converted craft into code values myself (for example influence % → cubic-bezier, seconds → frames), it is under **Inferences** and labelled as derived. Conversion used throughout: **30 fps → 1 frame = 33.3 ms; 1 s = 30 f.**

## 1. The 12 animation principles applied to motion graphics: what values do instructors give?

### Takeaway
Everyone agrees on the principles (Disney's 12, adapted to graphics), but text sources rarely give numbers. The clearest published numbers are School of Motion's "Predki" overshoot recipe (scale 0 → 130% → 85% → 100% over ~1.5 s, swings ~6 frames apart, letters staggered by 2 to 6 frames) and Mt. Mograph's inertial-bounce defaults (frequency 3, decay 5, overshoot as an absolute keyframe past the target).

### Cited Findings
- The 12 principles come from Disney animators Ollie Johnston and Frank Thomas, *The Illusion of Life* (1981). — [Adobe](https://www.adobe.com/creativecloud/animation/discover/principles-of-animation.html?mv2=cch)
- The principles were built for character animation, but they apply to graphic forms when reinterpreted. — [IBM Design Language](https://www.ibm.com/design/language/animation/classic-principles); Morningstar's design system also notes they have been "amended" for motion graphics — [Morningstar](https://design.morningstar.com/foundations/motion)
- Squash and stretch gives a sense of weight and flexibility. — [Wikipedia](https://en.wikipedia.com/wiki/Timing_(animation))
- **School of Motion "Predki" trick (overshoot + secondary rotation + stagger):** total ~**1.5 s**. Scale starts and ends at 0%, overshoots to **130%**, then undershoots to **85% about six frames later**, "with each swing smaller than the last". Rotation runs 0° → ~**45°** → ~**−76.7°** → 0°, pivoting on an off-centre anchor so it swings like a pendulum on a spring. A farther anchor gives a bigger, goofier arc. Easing starts as Easy Ease (F9), then the handles are adjusted in the value graph. Flat handles at the peaks make the motion pause before it reverses. Rotation's speed profile can differ from scale's. Letters are offset by a few frames, and the transcript mentions **2-frame and 6-frame** offsets. — [School of Motion: Predki trick](https://www.schoolofmotion.com/blog/after-effects-animation-trick)
- **Follow-through and overlap (School of Motion):** motion passes down a chain (arm → hand → drumstick). Trailing parts start later and keep moving after the lead stops, then settle. The medium changes the settle: hair on land stops faster than hair underwater. No numbers are given. — [School of Motion: Follow Through](https://www.schoolofmotion.com/blog/follow-through-tutorial)
- Animation Mentor's version of overlap: offset each child's keys **"by a couple of frames"** to make a smooth wave through the chain. — via search summary of [Animation Mentor](https://www.animationmentor.com/?p=87279) (not fetched directly)
- An Adobe forum answer, pointing to a School of Motion video, says follow-through "can not be done with two keyframes properly". It needs extra keys or an expression. — [Adobe Community](https://community.adobe.com/t5/after-effects-discussions/animating-anticipation-follow-through-using-position-keyframes/m-p/12116415)
- **Mt. Mograph overshoot and bounce (Scale 50 → 100):** overshoot key at **150**, rebound key at **75**, then settle at 100. For realism, repeat the oscillations with **shorter durations and smaller amplitudes** each time. The inertial-bounce expression uses **frequency = 3 Hz** and **decay = 5**: a sine wave damped exponentially, with amplitude taken from the property's velocity at the last keyframe. Use **linear** keys for the base move under the expression, because Easy Ease "confuses" the velocity. — [Mt. Mograph: Bounce & Overshoot](https://mtmograph.com/blogs/tools/the-bounce-and-overshoot-animation-trick-every-motion-designer-should-know)
- Mt. Mograph's "Excite" tool models overshoot with three parameters: Overshoot (magnitude), Bounce (frequency) and Friction (decay; 0 means endless). "Jump" uses Stretch, Gravity (high gives short fast bounces, low gives floaty ones) and Max Jumps. — [same](https://mtmograph.com/blogs/tools/the-bounce-and-overshoot-animation-trick-every-motion-designer-should-know)
- Anticipation is a wind-up before large movements that prepares the viewer. — via search summary of [Alight Creative tips](https://alightcreative.com/blog/top-animation-techniques)
- **Timing and motion blur (School of Motion):** blur on everything by default is a common habit to avoid. In a ball bounce it hid the subtler bounces and delayed the contact frame, which weakened the sense of weight. Use real motion blur for realistic or composited work, and smears or motion trails for a stylized look. — [School of Motion: Motion Blur](https://www.schoolofmotion.com/blog/motion-blur-after-effects)

### Inferences
- **Overshoot rule (derived from Predki and Mt. Mograph):** first overshoot **+10% to +30%** of the travel for "pro/snappy" UI-style graphics. Predki's 130% is a deliberately playful/goofy extreme, and Mt. Mograph's 150 on a 50→100 move is a demo value (+100% of the travel). Each subsequent swing is about **35–50%** of the previous one (Predki: +30 → −15 is 50%; Mt. Mograph: +50 → −25 is 50%). Settle in 2 swings for clean graphics, 3+ for cartoony.
- **Swing period:** Predki's overshoot-to-undershoot of ~6 f, with frequency 3 Hz (period 10 f at 30 fps, so ~5 f per half-swing), points to **5–6 frames per half-oscillation**.
- **Damped spring formula for code** (matches the Mt. Mograph expression): `v(t) = target + A·sin(2π·f·t)/exp(d·t)`, with f=3, d=5, A = velocity at landing × some factor. In Remotion, `spring({damping≈10–15, stiffness≈100–200, mass=1})` gives a comparable 1–2 visible overshoots. This mapping is my inference and is not from a source.
- **Anticipation:** no source gave a number. A craft-consistent default is a counter-move of **5–10% of the travel** over **3–6 f** before the main move, used only on hero elements.
- **Overlap/follow-through:** offset child elements by **2–4 f** from their parent, and let them settle **2–6 f** after the parent lands.
- **Squash and stretch for graphics:** preserve area (scaleX·scaleY ≈ 1), e.g. 110/90 at peak velocity and 90/110 on impact. This is a craft standard, not sourced here.
- **Arcs:** move position on a curved path, or offset the X and Y eases (e.g. X ease-out, Y ease-in), rather than in straight lines for organic objects. Rotation pivots off-centre, as in Predki.

### Gaps
- No text transcripts from Ben Marriott, Jake Bartlett or ECAbrams giving specific overshoot %, anticipation frames or squash ratios were found. YouTube was not used, and the transcript sites did not surface these.
- No School of Motion text gives a frame-offset number for overlap. The 2–6 f values come only from the Predki transcript.

## 2. Graph editor mastery: speed vs value graph, influence %, snappy vs smooth, cubic-bezier

### Takeaway
The pro consensus is "don't stop at F9 Easy Ease". Shape curves in the graph editor. Default Easy Ease = **33.33% influence, 0 speed**, which is almost exactly `cubic-bezier(0.33, 0, 0.67, 1)`. Pros push influence higher (one instructor cites **75%**) for a "snappy" feel: fast start, long soft landing.

### Cited Findings
- School of Motion lists "relying on Easy Ease (F9)" among things motion designers must stop doing: "easy to spot to a trained eye". Shape the handles in the curve editor instead. — [School of Motion: Things to stop doing](https://www.schoolofmotion.com/blog/things-motion-designers-need-to-stop-doing)
- Speed graph: speed of the movement over time. Value graph: the property value itself. Default easy-ease keyframes "are often not what you need". The graph editor can make "a burst of speed followed by an immediate stop" and "text that overshoots its position before slamming into place". — [School of Motion: Graph Editor](https://www.schoolofmotion.com/blog/graph-editor-after-effects)
- Rive's docs (the same model as AE): adjust acceleration in the speed graph and values in the value graph. Influence sets how quickly the curve reaches the keyframe speed. — [Rive: Speed graph](https://rive.app/docs/editor/animate-mode/speed-graph)
- An AE user verified that the `ease()` expression equals a cubic-bezier of **(0.33, 0, 0.66, 1)**. 33% keyframe influence is very close but not exact (33% vs 33.333%). — [Adobe Community: ease vs eased keyframes](https://community.adobe.com/t5/after-effects-discussions/ease-vs-eased-keyframes/td-p/7493370)
- Default easy ease = speed 0, influence 33 (33.33). — [Adobe Community: scripting easy ease](https://community.adobe.com/t5/after-effects/easy-ease-keyframe-temporal-interpolation-in-ae-scripting/m-p/10096539); [Creative COW](https://creativecow.net/?p=2401740)
- One After Effects instructor: Easy Ease "changes the influence from 0 to 33.3%", and they "like to crank it up to **75**". — via search summary of [Bring Your Own Laptop](https://bringyourownlaptop.com/courses/animated-infographic-avideo-and-data-visualisation/how-to-ease-animation-in-after-effects-to-make-them-look-slick)
- Jake Bartlett's Skillshare course "Animating With Ease" is built around customising curves in the graph editor. The course page gives no numbers. — [Skillshare](https://www.skillshare.com/classes/Animating-With-Ease-in-After-Effects/1372682458)
- Mt. Mograph's Motion tool names cubic-bezier presets by their (x1, y1, x2, y2) values and treats influence and speed as separate sliders. — [Mt. Mograph Easing](https://mtmograph.com/products/motion/tools/easing)
- Brand tone: playful brands use sharper easing and bigger scale shifts, straightforward brands use softer curves. — via search summary of [Figma: Principles in motion](https://www.figma.com/blog/principles-in-motion/)

### Inferences (derived conversion: AE influence → CSS cubic-bezier)
For a move between two keyframes with 0 speed at both ends: **x1 = outgoing influence of key A**, **y1 = 0**, **x2 = 1 − incoming influence of key B**, **y2 = 1**. This mapping holds for 0-speed keys only; non-zero speeds change y1 and y2.

| Name (craft term) | AE setting (out of A / in to B) | cubic-bezier | Use |
|---|---|---|---|
| Easy Ease (default, "amateur tell" if used everywhere) | 33 / 33 | `(0.33, 0, 0.67, 1)` | neutral, rarely final |
| Smooth / "pro ease-in-out" | 60–70 / 60–70 | `(0.65, 0, 0.35, 1)` | camera moves, position transfers |
| Snappy entrance (fast out, long settle) | 0–10 / 80–90 | `(0.05, 0, 0.15, 1)` (≈ `(0.16, 1, 0.3, 1)` expo-out family) | text and cards landing |
| Very snappy "slam" | 0 / 95–100 | `(0, 0, 0.05, 1)` | punchy kinetic type |
| Exit / accelerate away | 75–90 / 0–10 | `(0.8, 0, 0.95, 0.4)` or `(0.7, 0, 0.84, 0)` | elements leaving frame |

- Rule: if you keep the speed graph's peak **early** (in the first 20–30% of the duration), the move reads as "snappy". A centred peak reads as "smooth/floaty". A flat line is linear and reads as robotic.
- Rule: **hold** keyframes are for discrete properties (text swaps, colour flips). Linear is acceptable only for continuous loops (rotation spins, scrolling tickers) or as the base for an expression bounce (Mt. Mograph).

### Gaps
- No primary instructor text confirms a specific "80%" influence preset. The 75% figure is from a single instructor and was seen only in a search snippet.
- I did not find a published, sourced table of AE influence → cubic-bezier for non-zero speeds.

## 3. Staggering, hierarchy of motion, anticipation frames, hold times, exits vs entrances

### Takeaway
Staggers are small: **0.05–0.15 s ≈ 2–5 frames at 30 fps**, and School of Motion's Predki uses 2–6 f. Cap the total stagger so a list doesn't drag. Hierarchy and exits-faster-than-entrances are widely taught, but I found no motion-graphics text that gives exact values for them.

### Cited Findings
- Typical stagger delay **0.05–0.15 s**. Short staggers feel sharp, long ones relaxed. Cap the total: "10 items at 50 ms already adds up to 500 ms". — via search summaries of [Alight Creative](https://alightcreative.com/blog/top-animation-techniques) and [Webflow University: sequencing & timing](https://university.webflow.com/course-lesson/interactions-animations-sequencing-timing) (exact attribution between the two is unclear from the snippet)
- Predki letter stagger: offsets of a few frames (2 f and 6 f mentioned). — [School of Motion](https://www.schoolofmotion.com/blog/after-effects-animation-trick)
- Follow-through hierarchy: the lead element moves first and secondary parts follow and settle later. — [School of Motion](https://www.schoolofmotion.com/blog/follow-through-tutorial)
- Too short an animation becomes imperceptible, and too long an animation becomes an obstacle. — via search summary of [Morningstar motion](https://design.morningstar.com/foundations/motion)

### Inferences (code rules, 30 fps)
- **Stagger:** words or letters **1–2 f** (letters) / **2–4 f** (words) / **4–6 f** (cards or list items). Cap the total stagger at **≤ 15 f (0.5 s)**. If there are more items, compress the offset.
- **Hierarchy order:** container/background → headline → key number/visual → supporting text → CTA/decoration. Start each tier after the previous tier has passed ~50–70% of its move. Don't wait for it to finish, because overlap keeps energy up.
- **Entrance durations (graphics, not UI):** small text pop **8–12 f**, headline/card **12–18 f**, full-frame shape wipe **15–24 f**.
- **Exits:** **~60–75% of the entrance duration** (e.g. 12 f in → 8 f out), with ease-in/accelerate curves. This is consistent with common UI motion guidance (Material Design), but I could not fetch Material's page to cite it.
- **Hold/read time for social text:** no motion-design source gave a number. A practical rule is ≥ **0.3 s per word, minimum ~1.0 s (30 f)** for a short line once it is fully on. This is unsourced and needs a reading-speed source.
- **Anticipation frames:** 3–6 f (unsourced; see §1).

### Gaps
- The Material Design easing/duration token pages (m3.material.io, m2.material.io) returned no content, so I could not cite exact enter/exit ratios or the standard-curve values.
- No sourced number for on-screen hold time in social video.

## 4. Transitions: match cuts, shape wipes, masks, smear frames; durations

### Takeaway
Text sources describe the techniques (smears via Echo/CC Smear/Cartoon Moblur, stylized trails instead of default blur) but give almost no durations. Smears are by nature 1–3 frame events at peak velocity.

### Cited Findings
- Smear frames (one drawing that suggests motion) and multiples (repeated drawings) come from hand-drawn animation. Motion designers rebuild them in AE. For a stylized look use trails or smears, for realistic work use motion blur, and sometimes use no blur at all. Suggested tools: Cartoon Moblur, Super Lines, Speed Lines; RSMB for realistic work. — [School of Motion: Motion Blur](https://www.schoolofmotion.com/blog/motion-blur-after-effects)
- Echo effect smear: a higher echo count gives a denser trail. — [Motion Design School: Smears with Echo](https://motiondesign.school/blog/smears-with-echo-effect/)
- CC Smear: the "Smear Amount" setting controls strength. — [Motion Design School: CC Smear](https://motiondesign.school/blog/cc-smear-effect)
- Cartoon Moblur extends echo with shutter angle, colour and sample controls. — [aescripts](https://aescripts.com/learn/create-quick-custom-smears-or-motion-trails-in-after-effects)
- Smear frames stretch or multiply an object between key poses. — [RebusFarm](https://rebusfarm.net/blog/smear-frames-in-animation-how-animators-create-fast-and-dynamic-motion)
- Feather masks so composited layers blend. Animate strokes with Trim Paths on shape layers, not the Stroke effect. — [PremiumBeat](https://www.premiumbeat.com/blog/10-after-effects-mistakes-avoid)

### Inferences (code rules)
- **Smear:** apply only on frames where speed > ~40% of max. Stretch along the motion vector by 1.5–3× for **1–2 f** and snap back on landing. Alternatively draw 3–5 echo copies at decreasing opacity (e.g. 0.6/0.4/0.2).
- **Shape/mask wipe:** **10–18 f** with a snappy or smooth ease. Lead with a coloured shape, and reveal the new content **2–4 f** behind the wipe edge (overlap).
- **Match cut / shape morph:** hold the shared shape 2–4 f, then morph over 8–15 f with ease-in-out. Keep the morphing object in the same screen position across the cut.
- **Motion blur in code:** use a shutter of ~180° (blur length = 50% of the per-frame displacement) as the film-standard default. Disable it on bounces and contact frames, following School of Motion's critique. The 180° value is a cinema convention and is not sourced here.

### Gaps
- No instructor-published durations for match cuts, wipes or smear frame counts were found.

## 5. Design fundamentals for motion: contrast, grid, negative space, colour, typography in motion

### Takeaway
I found very little numeric, motion-specific design guidance in text from the named schools. Most sources treat design fundamentals qualitatively, and this area needs a dedicated design-research pass.

### Cited Findings
- Kinetic typography means animated text that needs high readability, used for titles, social content and lyric videos. — via search summary of [Alight Creative](https://alightcreative.com/blog/top-animation-techniques)
- Animate text with the text Animate menu (per-character control), not Transform. — [PremiumBeat](https://www.premiumbeat.com/blog/10-after-effects-mistakes-avoid)
- Brand personality maps to motion: playful brands get sharp easing and big scale shifts, sober brands get softer curves. — via search summary of [Figma blog](https://www.figma.com/blog/principles-in-motion/)

### Inferences
- **One focal motion at a time:** only one element should be doing a primary move in any 6–10 f window. Everything else is either settled or doing small secondary motion (≤ 10% scale or ≤ 5° rotation).
- **Grid:** animate along grid axes and keep consistent travel distances, e.g. all entrances travel the same 40–80 px at 1080 wide. Consistent distance plus consistent duration reads as "designed".
- **Colour in motion:** use accent colour on the element that is moving or emphasised at that moment, and keep it to ~10% of the frame (60-30-10 rule).
- These are craft conventions and not sourced from the named teachers.

### Gaps
- No School of Motion "Design Bootcamp" or Motion Design School text with concrete grid, contrast or type-size numbers was retrieved.

## 6. What separates "amateur" from "pro" motion (common critiques)

### Takeaway
The recurring critiques: linear or default-only easing, unthinking motion blur everywhere, two-keyframe moves with no overshoot or follow-through, everything moving at once with identical timing, and over-keyframing. The fix is curve-shaped, offset, hierarchical motion.

### Cited Findings
- Over-relying on F9 Easy Ease is visible to trained eyes. Shape curves instead. — [School of Motion](https://www.schoolofmotion.com/blog/things-motion-designers-need-to-stop-doing)
- Linear interpolation means constant speed, which real-world motion rarely has. — via search summary of [School of Motion: common mistakes](https://schoolofmotion.com/blog/new-to-2d-character-animation-here-are-the-most-common-mistakes-and-how-to-avoid-them)
- Using linear instead of eased keys is a top AE mistake, though linear has its uses. Missing motion blur makes work look less polished. — [PremiumBeat](https://www.premiumbeat.com/blog/10-after-effects-mistakes-avoid)
- Motion blur on everything by default hides weight and contact frames. — [School of Motion](https://www.schoolofmotion.com/blog/motion-blur-after-effects) (note: this partly contradicts PremiumBeat's "always add motion blur")
- The constant-speed "robot glide" from default or linear easing looks unpolished. — via search summary of [HogoNext](https://hogonext.com/?p=461283)
- Keying every frame makes motion hard to control. More keys does not mean better animation. — via search summary of [Animation Apprentice](https://www.animationapprentice.org/blog/five-common-mistakes-made-by-junior-animators-and-how-to-fix-them-5-nov-2025.html)
- Beginners use F9 as a catch-all, which is not enough. — via search summary (low-quality source, [library.peoplespharmacy.com](https://library.peoplespharmacy.com/animate-effects)); treat as weak
- Follow-through needs more than two keyframes. — [Adobe Community](https://community.adobe.com/t5/after-effects-discussions/animating-anticipation-follow-through-using-position-keyframes/m-p/12116415)

### Inferences: a lint checklist for coded animation
1. No `linear` on any spatial/scale/opacity entrance or exit (allowed: continuous loops, expression bases).
2. No pure `cubic-bezier(0.33,0,0.67,1)` / generic `ease-in-out` as the only curve in a piece. Use at least 2 distinct curves: entrance (snappy out) and exit (accelerate in).
3. Every hero entrance has either an overshoot (+10–30%, damped in ≤ 2 swings) or a long ease-out settle (≥ 80% influence).
4. No two sibling elements start on the same frame. Stagger them by ≥ 1–2 f.
5. Exits are shorter than entrances (~0.6–0.75×).
6. Children settle 2–6 f after parents (overlap).
7. Motion blur is never applied blindly. It is off on bounce contact frames, and smears are used for stylized speed.
8. One primary motion per 6–10 f window. Everything else is settled or secondary.

### Gaps
- No Ben Marriott, Jake Bartlett or ECAbrams critique lists were retrievable in text. Their "pro vs amateur" content is video-only as far as these searches show.
