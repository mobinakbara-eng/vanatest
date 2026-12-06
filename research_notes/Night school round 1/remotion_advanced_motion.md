# Advanced Motion Design in Remotion (for 4.0.548 vertical reel pipeline)

Scope: 1080x1920, 30 fps finance/real-estate talking-head reels with number motions, captions, cards. All facts below come from documentation and web pages only (nothing installed or run). Researched 2026-12-06. Version markers (vX.Y.Z) are taken from the docs. All are at or below 4.0.548 unless noted otherwise.

## 1. Spring physics: config values for UI pops vs smooth settles; measureSpring

### Takeaway
The default spring (mass 1 / damping 10 / stiffness 100) bounces visibly. Remotion's own agent-skill rules recommend `{damping: 200}` for a settle with no bounce, `{damping: 20, stiffness: 200}` for snappy UI pops and `{damping: 8}` for playful bounce. Use `durationInFrames` plus `durationRestThreshold: 0.001` to fit a spring to an exact beat. `measureSpring({fps:30, config:{damping:200}})` returns 23 frames (about 0.77 s).

### Cited Findings
- Full `spring()` signature: `frame`, `fps` (always from `useVideoConfig()`), `from` (default 0), `to` (default 1), `reverse` (v3.3.92+), `config.mass` (default 1, lower is faster), `config.damping` (default 10, higher means less bounce), `config.stiffness` (default 100), `config.overshootClamping` (default false; true stops the value at `to`), `durationInFrames` (v3.0.27+, stretches the curve to exactly N frames), `durationRestThreshold` (counts as "done" at this distance, used only with durationInFrames; for example 0.001 with 30 frames means 99.9% of the distance is reached at frame 30), `delay` (v3.3.90+; frames before the start return `from`). Order of operations: durationInFrames, then reverse, then delay. — [Remotion spring()](https://www.remotion.dev/docs/spring)
- Preset table from Remotion's best-practices "timing" rule, read from a copy republished on npm:
  - Smooth, no bounce (subtle reveals): `{damping: 200}`
  - Snappy, minimal bounce (UI elements): `{damping: 20, stiffness: 200}`
  - Bouncy (playful entrances): `{damping: 8}`
  - Heavy, slow, small bounce: `{damping: 15, stiffness: 80, mass: 2}`
  - Springs are plain numbers you can combine. An in-spring minus an out-spring gives a scale that rises and then falls (an enter plus exit envelope).
  - — [timing.md copy of the remotion-best-practices skill (jsdelivr)](https://cdn.jsdelivr.net/npm/ecc-universal@2.0.0/skills/remotion-video-creation/rules/timing.md). Mirrors confirm `{damping: 200}` as the official recommendation for no bounce: [docs.creem.io copy](https://docs.creem.io/.cursor/skills/remotion-best-practices/rules/timing), [mcpservers.org listing](https://mcpservers.org/agent-skills/remotion/remotion-best-practices)
- Community skills suggest damping of about 20 to 80 for a visible but quick bounce and 200 for none. This is secondary and not official. — [WebSearch summary of community skills, e.g. skills.sh remotion-animation](https://skills.sh/ncklrs/startup-os-skills/remotion-animation)
- `measureSpring({fps, threshold?, config?})` returns the duration in frames. `threshold` defaults to **0.005** (lower gives longer durations). `from`/`to` are deprecated and do not affect the result. Example: `measureSpring({fps: 30, config: {damping: 200}}) // => 23`. — [Remotion measureSpring()](https://www.remotion.dev/docs/measure-spring)
- `springTiming()` (for transitions) has `durationRestThreshold` default 0.005. The docs recommend **0.001**, because 0.005 can visibly cut off the end of a transition. — [springTiming()](https://www.remotion.dev/docs/transitions/timings/springtiming)
- Easing via `interpolate(..., {easing})`: `Easing.in/out/inOut` combined with a curve (`quad < sin < exp < circle`, from least to most curved), and `Easing.bezier(x1,y1,x2,y2)`. `interpolate` does NOT clamp by default; add `extrapolateLeft/Right: 'clamp'`. — [timing.md copy](https://cdn.jsdelivr.net/npm/ecc-universal@2.0.0/skills/remotion-video-creation/rules/timing.md)

### Inferences
- Suggested house presets for the reel pipeline (derived from the presets above, not tested):
  ```ts
  export const SPRING = {
    pop:    {damping: 20, stiffness: 200},              // caption word / chip / card pop
    settle: {damping: 200},                             // camera push, card slide, lower-thirds
    punch:  {damping: 12, stiffness: 180, mass: 0.8},   // number hit (small overshoot). Unverified, tune by eye
    heavy:  {damping: 15, stiffness: 80, mass: 2},      // big hero card drop
  } as const;
  // Scale pop that overshoots slightly. Clamp opacity, not scale:
  const s = spring({frame, fps, delay: wordStart, config: SPRING.pop});
  const scale = interpolate(s, [0, 1], [0.6, 1]);
  const opacity = interpolate(s, [0, 0.4], [0, 1], {extrapolateRight: 'clamp'});
  // Enter + exit envelope:
  const env = spring({frame, fps, config: SPRING.settle})
            - spring({frame, fps, delay: dur - 12, config: SPRING.settle});
  ```
- To make a spring land exactly on a voice beat, use `durationInFrames: N, durationRestThreshold: 0.001` rather than guessing the physics. Use `measureSpring` to compute Sequence lengths or premount windows from config.
- For transitions and pops where overshoot would expose edges (a card sliding off frame), set `overshootClamping: true`.

### Gaps
- No official published table of "pro creator" spring values beyond the skill presets. The `punch` preset above is my extrapolation.
- `measureSpring` outputs for the other presets were not documented. Compute them in-project.

## 2. Remotion packages: transitions, motion-blur, noise, paths, shapes, three, layout-utils

### Takeaway
At 4.0.548 the pipeline can use: `<TransitionSeries>` with built-in transition motion blur and `<TransitionSeries.Overlay>` (for example `lightLeak()` from `@remotion/effects`, which needs v4.0.500+); `<CameraMotionBlur>` (shutterAngle 180, samples 5 to 10); `<Trail>`; `noise2D` for organic drift and handheld shake; `evolvePath` and `interpolatePath` for line and chart draws; `fitText` and `measureText` for auto-sizing captions; and `<ThreeCanvas>` for real 3D cards.

### Cited Findings
**@remotion/transitions** (v4.0.53+)
- `<TransitionSeries>` accepts `.Sequence` (durationInFrames, optional `offset`), `.Transition` (`timing` required, `presentation` optional with default `slide()`, and `motionBlur` {shutterAngle default 180, samples default 16}, which requires an HTML-in-canvas presentation) and `.Overlay` (durationInFrames and offset; centred on the cut; gets no progress value, so children animate themselves; does not change the total duration). — [TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- Duration math: total = sum of sequences minus transitions (for example 40+60−30 = 70). Rules: a transition can't be longer than its neighbours; transitions can't be adjacent to each other; overlays can't be adjacent to each other or to transitions. — [TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- The overlay example uses `lightLeak()` from `@remotion/effects` (v4.0.500+). — [TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- Other APIs in the package: `useTransitionProgress()` (read transition progress inside a scene), `makeHtmlInCanvasPresentation()` (a shader-based presentation) and audio transitions (an SFX on a transition). — [Transitions overview](https://www.remotion.dev/docs/transitions)
- `springTiming({config, durationInFrames, durationRestThreshold=0.005, reverse})`, `linearTiming({durationInFrames, easing?})`, and `timing.getDurationInFrames({fps})`. — [springTiming](https://www.remotion.dev/docs/transitions/timings/springtiming); [TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- Import pattern: `import {slide} from '@remotion/transitions/slide'` (one subpath per presentation). — [springTiming page example](https://www.remotion.dev/docs/transitions/timings/springtiming)

**@remotion/motion-blur**
- `<CameraMotionBlur shutterAngle={180} samples={10}>`: defaults are 180 and 10. The docs recommend 5 to 10 samples and give 180 or 90 degrees as film-typical values. Each sample is a full re-render, so render time scales with `samples`. The docs warn it is "destructive to colors", so keep samples low. Children must be absolutely positioned (`<AbsoluteFill>`). From v4.0.545, `<Video>`/`<Gif>`/`<AnimatedImage>` share one decoded media frame across samples while transforms still sample sub-frame time. This makes blurring a container that holds talking-head footage much cheaper on 4.0.548. — [CameraMotionBlur](https://www.remotion.dev/docs/motion-blur/camera-motion-blur)
- `<Trail layers={50} lagInFrames={0.1} trailOpacity={1}>` (formerly `<MotionBlur>`; `trailOpacity` was formerly `blurOpacity`). `layers` is an integer, `lagInFrames` can be a float, and `trailOpacity` is the maximum layer opacity. The media frame-sharing from v4.0.545 applies here too. — [Trail](https://www.remotion.dev/docs/motion-blur/trail)
- Common mistake: calling `useCurrentFrame()` in the PARENT that renders `<CameraMotionBlur>`/`<Trail>` kills the blur. Animated logic must live in a child component rendered inside the wrapper. — [Common mistake](https://www.remotion.dev/docs/motion-blur/common-mistake)

**@remotion/noise**
- `noise2D(seed, x, y)` (plus `noise3D` and `noise4D`) returns −1..1 and is smooth and deterministic per seed. It is built on simplex-noise. — [noise2D](https://www.remotion.dev/docs/noise/noise-2d)

**@remotion/paths** (21 functions)
- `getLength`, `cutPath`, `getInstructionIndexAtLength`, `getPointAtLength`, `getTangentAtLength`, `reversePath`, `normalizePath`, `interpolatePath`, `interpolatePaths` (multi-keyframe, easing, posterize), `evolvePath`, `centerPath`, `translatePath`, `warpPath`, `scalePath`, `getBoundingBox`, `resetPath`, `extendViewBox`, `getSubpaths`, `parsePath`, `serializeInstructions`, `reduceInstructions`. — [@remotion/paths](https://www.remotion.dev/docs/paths)
- `evolvePath(progress, d)` returns `{strokeDasharray, strokeDashoffset}`. Values above 1 erase the line from its start; values below 0 draw it from the end. — [evolvePath](https://www.remotion.dev/docs/paths/evolve-path)
- `interpolatePath(value, a, b)` morphs between two paths and is based on d3-interpolate-path. Example: `interpolatePath(0.5,'M 0 0 L 100 0','M 100 0 L 0 0') // "M 50 0 L 50 0"`. — [interpolatePath](https://www.remotion.dev/docs/paths/interpolate-path)

**@remotion/layout-utils**
- `fitText({text, withinWidth, fontFamily, fontWeight?, letterSpacing?, fontVariantNumeric?, textTransform?, validateFontIsLoaded?, additionalStyles?}) → {fontSize}` (v4.0.88+). The font must be loaded first. Subtract borders (border-box), apply the identical font props to the element, and cap the result (`Math.min(80, fontSize)`). — [fitText](https://www.remotion.dev/docs/layout-utils/fit-text)
- `measureText({text, fontFamily, fontSize, fontWeight?, letterSpacing?, fontVariantNumeric?, textTransform?, validateFontIsLoaded?, additionalStyles?}) → {width, height}`. It works in the browser only and caches identical calls. `validateFontIsLoaded` re-measures with the fallback font and throws if the results match (default false in v4, true in v5). — [measureText](https://www.remotion.dev/docs/layout-utils/measure-text)

**@remotion/three**
- `<ThreeCanvas width height>` (both required) wraps R3F `<Canvas>` and keeps Remotion contexts. Animate with `useCurrentFrame()`, not `useFrame()`. `frameloop` is forced to `'never'`; after an async texture update call `advance(performance.now())`, not `invalidate()`. A `<Sequence>` inside it needs `layout="none"`. It accepts Sequence props (from, durationInFrames, premountFor). — [ThreeCanvas](https://www.remotion.dev/docs/three-canvas)

**@remotion/media**
- The performance docs now say to use `<Video>` from `@remotion/media` for the best render performance. `<Html5Video>` and `<OffthreadVideo>` are "not optimized", so migrate. — [Performance](https://www.remotion.dev/docs/performance)

### Inferences
- Transition kit for reels: `slide({direction:'from-bottom'})` with `springTiming({config:{damping:200}, durationInFrames:12, durationRestThreshold:0.001})` for card swaps. A 6 to 10 frame `Overlay` with `lightLeak()` or a flash on hard jump cuts adds energy without shortening the timeline. Overlays don't eat duration, which suits a jump-cut talking head where the cut timing is fixed by speech.
- Use `<CameraMotionBlur samples={6} shutterAngle={180}>` only around fast-moving cards and number slams, not the whole frame (render cost and colour degradation). Put the animated child component inside it.
- Handheld or "alive" camera drift on the virtual camera: `x = noise2D('cam-x', frame*0.02, 0)*6; y = noise2D('cam-y', frame*0.02, 0)*6; rot = noise2D('cam-r', frame*0.015, 0)*0.3` (deg). Seeds keep it deterministic. Amplitudes are my suggestion.
- Chart draw-on: build the line `d`, then `evolvePath(spring({frame,fps,config:{damping:200},durationInFrames:40}), d)`. Use `getPointAtLength(d, getLength(d)*p)` to ride a glowing dot or price tag along the line tip. Use `interpolatePath` to morph bar shapes or arrows (for example a "before" chart into an "after" chart).
- For 2.5D cards, plain CSS `perspective` and `rotateY/rotateX` driven by springs is cheaper than `<ThreeCanvas>` (WebGL is slow on GPU-less render machines; see section 5). Reserve ThreeCanvas for true 3D (a rotating coin or house model).
- @remotion/shapes (not fetched this round) provides SVG primitives (rect, circle, pie, star, triangle, polygon). `<Pie progress>`-style shapes are useful for percentage rings. Verify the API before use.

### Gaps
- Could not retrieve the presentations page (404). From prior knowledge only, not verified this round: built-ins are `fade`, `slide` (direction), `wipe` (direction), `flip`, `clockWipe`, `iris`, `none`, and a `cube` presentation that may be paid. Check https://www.remotion.dev/docs/transitions/presentations before use.
- Trail default prop values are not documented on the page.
- @remotion/shapes and the @remotion/three video-texture APIs (useVideoTexture / useOffthreadVideoTexture) were not verified. The ThreeCanvas page did not list render GL flags (it points to the R3F setup page).
- The `@remotion/effects` package (lightLeak and others) was only seen in an example. Its full list of effects is unknown.

## 3. Premium kinetic typography in React

### Takeaway
The standard pattern is a per-unit (character or word) frame offset: `spring({frame: frame - i*STAGGER})` or `delay: i*STAGGER`, mapped to translateY, scale and opacity. For typewriters, the official skill rules say to slice the string rather than animate per-character opacity. There is little official documentation for masks, variable fonts or text-on-path, so those patterns are built with standard CSS and SVG plus `interpolate`.

### Cited Findings
- Staggered spring pattern: `spring({frame: frame - index*STAGGER_DELAY, fps, config})`, with stagger delays kept as constants. — [startup-os remotion-animation skill (via search)](https://skills.sh/ncklrs/startup-os-skills/remotion-animation)
- "Spring trail" (mimics react-spring `useTrail`): each element enters after a frame delay. — [notedit spring-animation skill](https://skills.sh/notedit/happy-skills/spring-animation)
- Remotion text-animation rule (seen as a search snippet; the file itself returned 404): "always use string slicing for typewriter effects. Never use per-character opacity." — [docs.creem.io mirror of remotion-best-practices text-animations (search snippet)](https://docs.creem.io/.cursor/skills/remotion-best-practices/rules/text-animations.md)
- Community examples: staggered word reveals with spring physics plus exit animations at 30 fps. — [StealThis remotion-kinetic-text](https://stealthis-www.pages.dev/r/remotion-kinetic-text); [Wireflow kinetic_text_intro](https://www.wireflow.ai/catalog/blocks/kinetic_text_intro)
- SVG stroke draw: `evolvePath` returns dasharray/dashoffset for any path. This includes text converted to outline paths (for example a signature or handwriting underline). — [evolvePath](https://www.remotion.dev/docs/paths/evolve-path)
- `fitText`/`measureText` accept `letterSpacing`, `textTransform` and `fontVariantNumeric`, so caption lines can be sized to exactly fill a 1080 − 2×gutter width. — [fitText](https://www.remotion.dev/docs/layout-utils/fit-text)
- Fonts in SVG `<text>`/`<textPath>` live in a different document context under `@remotion/web-renderer`. From v4.0.525, `@remotion/fonts` and `@remotion/google-fonts` use an internal font registry to mitigate this. Relevant if captions are moved to text-on-path. — [Fonts](https://www.remotion.dev/docs/fonts)

### Inferences (code patterns; standard CSS, not Remotion-specific docs)
```tsx
// Per-word pop caption (word timings from transcript, in frames)
{words.map((w, i) => {
  const s = spring({frame, fps, delay: w.startF, config: {damping: 20, stiffness: 200}});
  return <span key={i} style={{
    display: 'inline-block',
    transform: `translateY(${interpolate(s,[0,1],[40,0])}px) scale(${interpolate(s,[0,1],[0.85,1])})`,
    opacity: interpolate(s, [0, 0.3], [0, 1], {extrapolateRight: 'clamp'}),
  }}>{w.text}&nbsp;</span>;
})}

// Mask / clip reveal (wipe up from baseline): wrapper overflow hidden + inner translate
<span style={{display:'inline-block', overflow:'hidden', verticalAlign:'bottom'}}>
  <span style={{display:'inline-block', transform:`translateY(${(1-s)*110}%)`}}>{word}</span>
</span>
// or clip-path:
style={{clipPath: `inset(0 ${100 - p*100}% 0 0)`}}   // left-to-right reveal

// Marker highlight behind keyword: absolutely positioned bar, scaleX from 0 to 1, transformOrigin 'left'

// Variable font weight animation (needs a variable font file loaded via @remotion/fonts):
style={{fontVariationSettings: `'wght' ${interpolate(s,[0,1],[300,900])}`}}

// Text on path:
<svg><path id="arc" d={d}/><text><textPath href="#arc" startOffset={`${p*100}%`}>…</textPath></text></svg>
```
- Per-character stagger: split with `Array.from(str)` (safe for umlauts and emoji), use 1 to 2 frames per character at 30 fps and 3 to 5 per word. These are craft heuristics, not sourced.
- Animate `transform`/`opacity`/`clip-path` rather than `text-shadow`/`filter: blur` per glyph, because blur and shadows are GPU-heavy (section 5). For glow, pre-render or use a single shadow on the line container.

### Gaps
- No authoritative 2025–2026 Remotion tutorial on per-character staggers, variable-font animation or textPath was found; findings come from community skills.
- The official remotion-dev skills repo files (text-animations.md, transitions.md, timing.md) returned 404 at the guessed raw GitHub paths. Only mirrors were read.
- No YouTube transcript summaries were gathered (no time budget left).

## 4. Number / data animation

### Takeaway
Remotion's official Number Counter element uses `interpolate` over 75% of the duration with `Easing.out(Easing.exp)`, `Math.round`, `toLocaleString` and `fontVariantNumeric: 'tabular-nums'` (Inter 800, letterSpacing −0.03em). An odometer effect needs one digit column per position, translated by its own offset. No Remotion-native rolling-digit source was found.

### Cited Findings
- Official Remotion Elements "Number Counter" code (abridged):
  ```tsx
  loadFont('normal', {subsets: ['latin'], weights: ['800']}); // @remotion/google-fonts/Inter
  const progress = interpolate(frame, [0, durationInFrames * 0.75], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.exp),
  });
  const current = Math.round(progress * 24813);
  // style: fontFamily 'Inter', fontSize 150, fontWeight 800, fontVariantNumeric 'tabular-nums',
  //        letterSpacing '-0.03em', lineHeight 1
  {current.toLocaleString('en-US')}
  ```
  The element wraps itself in `Interactive.create` / `Interactive.Div`, which is a newer Remotion "Interactive" API, and is installed via `npx remotion elements use`. — [Remotion Elements: Number Counter](https://www.remotion.dev/elements/data/number-counter.md); [element page](https://www.remotion.dev/elements/data/number-counter/)
- Community counters use the same ease-out count-up plus tabular-nums, optionally with prefix and suffix. — [StealThis remotion-counter](https://stealthis-www.pages.dev/r/remotion-counter); [Wireflow animated_stat_counter](https://www.wireflow.ai/catalog/blocks/animated_stat_counter)
- Odometer pattern (Framer components): each digit is its own vertical strip of intermediate digits that scrolls and locks into the final value. — [21st.dev Odometer Rows](https://21st.dev/@21st/components/odometer-rows); [Framer odometer components](https://marketplace.framer.com/marketplace/components/odometer-number)
- `fitText`/`measureText` accept `fontVariantNumeric`, so a counter's final width can be pre-measured to avoid layout jitter. — [measureText](https://www.remotion.dev/docs/layout-utils/measure-text)

### Inferences
```tsx
// German formatting for VANA/ImmoCare: '1.250.000 €'
const fmt = new Intl.NumberFormat('de-DE', {maximumFractionDigits: 0});
// Create the formatter once (module scope or useMemo), not every frame.

// Odometer: one column per digit of the FINAL string
const Digit = ({target, p}: {target: number; p: number}) => {
  // roll through 1 full cycle + target. Translate in em units
  const pos = interpolate(p, [0, 1], [0, 10 + target]);
  return <span style={{display:'inline-block', height:'1em', overflow:'hidden', lineHeight:1}}>
    <span style={{display:'block', transform:`translateY(${-pos}em)`}}>
      {Array.from({length: 20}, (_, k) => <span key={k} style={{display:'block'}}>{k % 10}</span>)}
    </span>
  </span>;
};
// Stagger: rightmost digit rolls longest (or give each digit its own spring delay) for a mechanical feel.
// Wrap in <CameraMotionBlur samples={5}> (child component!) for a vertical smear on the rolling digits.
```
- Land the final value with a spring "punch" on scale (1 → 1.12 → 1) at the moment the counter completes, timed to the spoken number. Pair it with an SFX hit.
- Always use `tabular-nums` (or a monospaced-digit font) for count-ups. Otherwise the width changes every frame and centred layouts jitter. Use `Math.round`/`Math.floor` deterministically; never derive numbers from `Date` or random.
- Chart draw-ons: bars use `scaleY` from a bottom `transformOrigin`, driven by staggered springs (`delay: i*4`). Lines use `evolvePath` plus a tip dot via `getPointAtLength`. Gridlines fade in first (damping 200), then the data, then labels counting up.

### Gaps
- Odometer Rows source is behind a login; no verified Remotion odometer source was read.
- No performance benchmarks specific to counters were found.

## 5. Rendering performance and determinism pitfalls

### Takeaway
Never use `Math.random()`; use `random(seed)`. Load fonts before measuring or rendering (`@remotion/google-fonts` `loadFont` with explicit weights and subsets, `@remotion/fonts` for local files, or `delayRender`/`continueRender`). Avoid GPU-heavy CSS (box-shadow, text-shadow, gradients, filter blur, drop-shadow) on cloud and GPU-less renders. Use `<Video>` from `@remotion/media`, and tune `--concurrency` with `npx remotion benchmark`.

### Cited Findings
- `Math.random()` breaks rendering because frames render in parallel across multiple page instances. Use `random(seed)` (number or string seed, for example ``random(`x-${i}`)``). `random(null)` gives true randomness without the lint warning. True randomness is OK inside `calculateMetadata()`, which runs once. — [Using randomness](https://www.remotion.dev/docs/using-randomness)
- Fonts: `loadFont('normal', {weights: ['400'], subsets: ['latin']})` from `@remotion/google-fonts/<Font>` (v3.2.40+). Local: `loadFont({family, url: staticFile('x.woff2'), weight})` from `@remotion/fonts` (v4.0.164+). Manual: `const h = delayRender(); new FontFace(...).load().then(f => {document.fonts.add(f); continueRender(h);})`. Load multiple fonts in one shared module. Google Fonts loaded via CSS are waited for automatically (since v2.2). — [Fonts](https://www.remotion.dev/docs/fonts)
- `fitText` requires the font to be loaded first; with google-fonts, wait for `waitUntilDone()`. `validateFontIsLoaded: true` throws if the fallback font was measured. — [fitText](https://www.remotion.dev/docs/layout-utils/fit-text); [measureText](https://www.remotion.dev/docs/layout-utils/measure-text)
- Performance: use `<Video>` from `@remotion/media` (Html5Video and OffthreadVideo are "not optimized"). WebGL, 2D canvas, `box-shadow`, `text-shadow`, linear and radial gradients, `filter: blur()` and `filter: drop-shadow()` can bottleneck, especially on cloud machines without a GPU; replace them with precomputed images. JPEG frames are faster than PNG (PNG is needed only for alpha). Use `useMemo`/`useCallback` for expensive computations. VP8/VP9 encoding is very slow. Use `--scale` for lower-resolution drafts. Use `--log=verbose` to find the slowest frames, and `npx remotion benchmark` for concurrency. — [Performance](https://www.remotion.dev/docs/performance)
- Motion blur multiplies render cost by `samples` and degrades colour. From v4.0.545 it reuses media frames across samples. — [CameraMotionBlur](https://www.remotion.dev/docs/motion-blur/camera-motion-blur)
- In `<ThreeCanvas>`, async texture updates must call `advance(performance.now())`, or the captured frame may be stale. — [ThreeCanvas](https://www.remotion.dev/docs/three-canvas)
- Motion-blur wrappers change the time context. `useCurrentFrame()` in the parent breaks the effect. — [Common mistake](https://www.remotion.dev/docs/motion-blur/common-mistake)

### Inferences
- Pipeline checklist for 4.0.548:
  1. Fonts: load Poppins and Inter in a single `fonts.ts` imported by Root, with explicit `weights` and `subsets: ['latin','latin-ext']`. German umlauts are covered by latin, but check that ß and € render. Set `validateFontIsLoaded: true` in every fitText/measureText call.
  2. Determinism: grep for `Math.random` and `Date.now` in src/. Seed every particle, jitter and noise value with a stable string (`noise2D('cam-x', ...)`, ``random(`spark-${i}`)``).
  3. Replace large `box-shadow`/`filter: blur` card shadows and background blurs with pre-rendered PNG shadows, or a static pre-blurred background image of the frame. Soft-background plus colour-subject looks are exactly the GPU-heavy case.
  4. Migrate `<OffthreadVideo>` to `@remotion/media` `<Video>`, and check its API and props on 4.0.548 first.
  5. Draft renders with `--scale=0.5`; final at full resolution (1080x1920) or 4K via scale 2.
  6. Precompute word timing and number formatting in `calculateMetadata` or `useMemo`, not per frame.
  7. Scope motion blur to small subtrees, with samples of 5 to 6 for drafts and 8 to 10 for finals.

### Gaps
- No numeric speed benchmarks are published (the docs say to benchmark your own project).
- Not verified: the exact props of `<Video>` from `@remotion/media` versus OffthreadVideo (for example trimBefore, volume, transparent), and its behaviour with person-matte overlays.

## 6. Showcase / learning sources (for further reading)

### Takeaway
The most useful current first-party sources are remotion.dev/docs (API), remotion.dev/elements (copy-paste animated components such as the Number Counter, installed via `npx remotion elements use`) and Remotion's official agent-skill rules ("remotion-best-practices"), which carry the spring presets. Community skill catalogues (skills.sh, StealThis, Wireflow, 21st.dev) contain kinetic-text and counter examples.

### Cited Findings
- Remotion Elements catalogue (data/number-counter, and others). — [remotion.dev/elements Number Counter](https://www.remotion.dev/elements/data/number-counter/)
- Remotion best-practices agent skill (official, by Remotion). — [mcpservers.org listing](https://mcpservers.org/agent-skills/remotion/remotion-best-practices); [Smithery](https://smithery.ai/skills/remotion-dev/remotion-best-practices); [tessl registry: remotion-dev/remotion skills](https://tessl.io/registry/skills/github/remotion-dev/remotion/remotion-markup)
- Remotion Learn (official tutorial project). — [remotion.dev/learn](https://remotion.dev/learn)
- Community kinetic text and counters. — [StealThis kinetic text](https://stealthis-www.pages.dev/r/remotion-kinetic-text); [StealThis counter](https://stealthis-www.pages.dev/r/remotion-counter); [Wireflow kinetic text intro](https://www.wireflow.ai/catalog/blocks/kinetic_text_intro); [21st.dev Odometer Rows](https://21st.dev/@21st/components/odometer-rows)

### Inferences
- remotion.dev/elements and the `Interactive` API look like the newest first-party direction (2025–2026). Worth browsing the whole catalogue for caption, card and chart pieces to adapt into the house style.

### Gaps
- The remotion.dev/showcase page, the official templates (for example TikTok captions and audiogram) and YouTube creator transcripts were not reviewed this round because of the tool-call budget.
- No 2025–2026 creator blog posts with exact parameters were found beyond the community skill pages.
