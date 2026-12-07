# Remotion v4.x Advanced Effects for Premium Short-Form Motion Graphics

Scope: @remotion/transitions, @remotion/motion-blur, @remotion/three, @remotion/paths, @remotion/shapes, @remotion/noise, @remotion/layout-utils, spring configs, and render performance / transparent output. Sources: remotion.dev docs and GitHub pages, read December 2026. Unless noted otherwise, version numbers come from the docs pages.

## Exact API names, signatures and known pitfalls per package

### Takeaway
All the packages are stable in v4.0.5xx. There are four big pitfalls. Three.js must render with `--gl=angle` (or `angle-egl` on a Linux GPU, `swangle` on Lambda). Inside `ThreeCanvas`, animation must come from `useCurrentFrame()`, never `useFrame()`. `Sequence` inside `ThreeCanvas` needs `layout="none"`. Motion-blur wrappers only work if `useCurrentFrame()` is called in a child component inside the wrapper.

### Cited Findings

**@remotion/transitions: TransitionSeries**
- `<TransitionSeries>` behaves like `<Series>` and accepts only `.Sequence`, `.Transition` and `.Overlay` children. Since v4.0.533 it has an optional `durationInFrames` that limits how long the wrapper renders. `layout="none"` is deprecated and throws from Remotion 5.0, so scenes must stay absolutely positioned. — [TransitionSeries docs](https://www.remotion.dev/docs/transitions/transitionseries)
- `<TransitionSeries.Transition timing={...} presentation={...} />`: `timing` is required, `presentation` defaults to `slide()`. **New in v4.0.545:** a `motionBlur` prop `{shutterAngle?: 180, samples?: 16}`. It requires an "HTML-in-canvas-based presentation". — [TransitionSeries docs](https://www.remotion.dev/docs/transitions/transitionseries)
- `<TransitionSeries.Overlay durationInFrames offset?>` (v4.0.415+) renders on top of the cut point without shortening the timeline, for flashes, light leaks or SFX-synced sparks. It is centered on the cut by default. Its children get no progress value and must animate themselves. — [TransitionSeries docs](https://www.remotion.dev/docs/transitions/transitionseries)
- `TransitionSeries.Sequence` gets `offset`, `premountFor`/`postmountFor`, and `trimBefore` (v4.0.497). — [TransitionSeries docs](https://www.remotion.dev/docs/transitions/transitionseries)
- Duration rule: total = sum of sequences − sum of transitions (overlays don't subtract). Example: 40+60+90−30−45 = 115. Constraints: a transition can't be longer than either neighbouring sequence. No two transitions, two overlays, or a transition and an overlay can be adjacent. — [TransitionSeries docs](https://www.remotion.dev/docs/transitions/transitionseries)
- Timings: `springTiming({config: {damping: 200}})` and `linearTiming({durationInFrames: 30})` (linear takes an optional Easing). `timing.getDurationInFrames({fps})` returns the length; `springTiming({config:{damping:200}}).getDurationInFrames({fps:30})` gives 23. Custom timings are supported. — [Timings docs](https://www.remotion.dev/docs/transitions/timings)
- Built-in presentation source files in the repo (main branch): blur-slide, book-flip, clock-wipe, cross-zoom, crosswarp, cube, dissolve, dreamy-zoom, fade, film-burn, flip, iris, linear-blur, none, push-cut, ripple, slide, swap, wipe, zoom-blur, zoom-in-out. Two more files, three-dimensional-scene.ts and upload-element-image.ts, look like helpers. — [GitHub presentations dir](https://github.com/remotion-dev/remotion/tree/main/packages/transitions/src/presentations)
- Custom presentation: a factory returns `TransitionPresentation<Props>` = `{component, props}`. The component gets `TransitionPresentationComponentProps<Props>`: `children`, `presentationDirection` (`"entering"|"exiting"`), `presentationProgress` (0–1), `presentationDurationInFrames` (v4.0.153+) and `passedProps`. The docs example builds a star `clipPath` with `makeStar` (@remotion/shapes) plus `getBoundingBox`/`translatePath` (@remotion/paths), and skips the clip when exiting. — [Custom presentations](https://www.remotion.dev/docs/transitions/presentations/custom)

**@remotion/motion-blur**
- `<CameraMotionBlur shutterAngle={180} samples={10}>` (defaults: 180 and 10). It renders `samples` time-offset copies of its children and averages them. Docs recommend 5–10 samples, note that higher values raise render time, and warn the technique "is destructive to colors". Children must be absolutely positioned (use `<AbsoluteFill>`). Blur also depends on fps: higher fps gives less blur. — [CameraMotionBlur](https://www.remotion.dev/docs/motion-blur/camera-motion-blur)
- `<Trail layers lagInFrames trailOpacity>` (formerly `<MotionBlur>`, and `trailOpacity` was formerly `blurOpacity`) stacks delayed copies, for example `layers={50} lagInFrames={0.1} trailOpacity={1}`. — [Trail](https://www.remotion.dev/docs/motion-blur/trail)
- Since v4.0.545, inside both components, `<Video>`/`<Gif>`/`<AnimatedImage>` share the current media frame across samples or layers, so there is no extra decode per sample. Transforms still use per-sample time. — [CameraMotionBlur](https://www.remotion.dev/docs/motion-blur/camera-motion-blur); [Trail](https://www.remotion.dev/docs/motion-blur/trail)
- Common mistake: calling `useCurrentFrame()` in the parent that wraps `<CameraMotionBlur>`/`<Trail>` breaks the blur, because the wrappers "manipulate the React context that holds the current time". Fix: put the animated content in a child component that calls `useCurrentFrame()` itself. — [Common mistake](https://www.remotion.dev/docs/motion-blur/common-mistake)

**@remotion/three**
- `<ThreeCanvas width height>`: both are required, because of a Studio scale-transform layout bug. Since v4.0.528 it inherits Sequence props (`from`, `durationInFrames`, `premountFor`, …). `frameloop` is forced to `'never'` during render. For async texture updates, call `advance(performance.now())` rather than `invalidate()`. — [ThreeCanvas](https://www.remotion.dev/docs/three-canvas)
- Animate declaratively with `useCurrentFrame()` in JSX props (rotation, position, scale), not with R3F's `useFrame()`. A `<Sequence>` inside the canvas needs `layout="none"`. `<ThreeWebGPUCanvas>` exists for WebGPURenderer/TSL. `useVideoTexture`/`useOffthreadVideoTexture` are deprecated; use `@remotion/media`. — [@remotion/three](https://www.remotion.dev/docs/three)
- Rendering needs `Config.setChromiumOpenGlRenderer('angle')` for the CLI, or `chromiumOptions: {gl: "angle"}` for `renderMedia()`/`renderMediaOnLambda()` etc. The config file does NOT apply to SSR APIs. — [@remotion/three](https://www.remotion.dev/docs/three)

**@remotion/paths and @remotion/shapes**
- `evolvePath(progress, path)` → `{strokeDasharray, strokeDashoffset}`, which goes on the `<path>` element. This is the line-draw primitive. Values >1 make the start devolve; values <0 evolve from the end. `reversePath()` flips the direction. — [evolvePath](https://www.remotion.dev/docs/paths/evolve-path)
- `interpolatePath(value, firstPath, secondPath)` morphs between two SVG paths (based on d3-interpolate-path). Values aren't clamped. For multiple keyframes, easing or posterization, use `interpolatePaths()`. — [interpolatePath](https://www.remotion.dev/docs/paths/interpolate-path)
- `getBoundingBox`, `translatePath` and `makeStar` are used together for clip masks. — [Custom presentations](https://www.remotion.dev/docs/transitions/presentations/custom)

**@remotion/noise**
- `noise2D(seed, x, y)` returns a value in −1…1 and is deterministic for the same seed and coordinates. `noise3D` and `noise4D` also exist. — [noise2D](https://www.remotion.dev/docs/noise/noise-2d)

### Inferences
- Organic drift pattern (my own code, not from the docs): `const dx = noise2D('drift-x', i, frame * 0.01) * 12;` with a slow time multiplier (≈0.005–0.02) and amplitude in px. Seed per layer for parallax depth.
- For premium "whip" cuts, the cheapest win is now `TransitionSeries.Transition motionBlur` on an HTML-in-canvas presentation. It avoids wrapping whole scenes in CameraMotionBlur. Which presentations count as "HTML-in-canvas" is not stated (see Gaps).
- 2.5D number cards: with R3F, drive `rotation`/`position.z` from `spring()` and set `camera={{fov, position}}`. For simple parallax, CSS `perspective` plus `translateZ` is cheaper than WebGL, because Lambda/CPU renders use `swangle` (software), which is slow.

### Gaps
- No docs page found listing the options of each built-in presentation (e.g. `slide({direction})`, `wipe({direction})`, `flip({perspective})`, `clockWipe({width,height})`), or which ones are "HTML-in-canvas". The overview page fetched empty. The option names in brackets come from memory, not verified.
- No @remotion/shapes component/prop list could be extracted (the docs index page was empty when fetched).
- Behaviour of `interpolatePath` when the two paths have different point counts is undocumented.
- No published benchmark numbers for CameraMotionBlur render cost. Logically the cost is roughly ×`samples` for the wrapped subtree (it renders N copies), but this is inferred, not stated.

## Auto-fitting text to a box and measuring text for caption line breaking

### Takeaway
`@remotion/layout-utils` provides `fitText` (returns a single-line fontSize for a width), `measureText` (returns `{width,height}`, cached) and `fillTextBox` (incremental word-wrap with `maxLines`). All three run browser-only and require the font to be loaded first. They do not handle hyphenation, so long German compounds need custom handling.

### Cited Findings
- `fitText({text, withinWidth, fontFamily, fontWeight?, letterSpacing?, fontVariantNumeric?, textTransform? (4.0.140), validateFontIsLoaded? (4.0.136), additionalStyles? (4.0.140)})` → `{fontSize}`. Apply the same fontFamily, fontWeight and textTransform to the element. Call it only after the font has loaded (with `@remotion/google-fonts`, after `waitUntilDone()`). Borders shrink the box under `border-box`, so subtract them or use `outline`. — [fitText](https://www.remotion.dev/docs/layout-utils/fit-text)
- `measureText({text, fontFamily, fontSize, fontWeight?, letterSpacing?, fontVariantNumeric?, textTransform?, validateFontIsLoaded?, additionalStyles?})` → `{width, height}`. Results are cached per argument set. It "only works in the browser, not in Node.js or Bun". `validateFontIsLoaded` re-measures with the fallback font and throws if the two match. It becomes the default in Remotion 5.0. — [measureText](https://www.remotion.dev/docs/layout-utils/measure-text)
- `fillTextBox({maxBoxWidth, maxLines})` returns a box. `box.add({text, fontFamily, fontSize, ...})` → `{exceedsBox, newLine}`. Available from 4.0.57. Nothing is said about long words or hyphenation. — [fillTextBox](https://www.remotion.dev/docs/layout-utils/fill-text-box)
- `createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds, breakOnSilenceAfterMilliseconds? (4.0.514)})` → `{pages}`. Each page has `text`, `startMs`, `durationMs` and `tokens[{text, fromMs, toMs, pageBreakAfter?}]`. Tokens need leading spaces for correct page splitting. — [createTikTokStyleCaptions](https://www.remotion.dev/docs/captions/create-tiktok-style-captions)

### Inferences
- A German caption pipeline built from these APIs:
  1. Group words into pages with `createTikTokStyleCaptions`.
  2. Wrap each page into 1–2 lines with `fillTextBox({maxBoxWidth: safeWidth, maxLines: 2})`.
  3. Check each word with `measureText`. If a single word (e.g. "Gebäudeenergiegesetz") is wider than the box, take `fitText({text: word, withinWidth: safeWidth, ...}).fontSize` and use `Math.min(baseSize, fitted)` for that page. Otherwise, insert a soft hyphen or split at a known compound boundary.
- Precompute layout in `useMemo` keyed on page text to avoid re-measuring every frame (measureText caches anyway).

### Gaps
- Remotion has no built-in hyphenation or German compound splitting. CSS `hyphens: auto` with `lang="de"` is a possible fallback, but `measureText` won't predict where it breaks. This was not verified in the docs.

## Recommended spring configs (premium vs bouncy), measureSpring and Easing.bezier

### Takeaway
The default spring (mass 1, damping 10, stiffness 100) bounces. For "premium", near-critically-damped motion, the community standard is `{damping: 200}`, which settles in 23 frames at 30 fps. Use `{damping: 20, stiffness: 200}` for snappy, `{damping: 8}` for bouncy, and `{damping: 15, stiffness: 80, mass: 2}` for heavy. Use `durationInFrames` to pin a spring to an exact beat length.

### Cited Findings
- `spring({frame, fps, from=0, to=1, reverse=false, config: {mass=1, damping=10, stiffness=100, overshootClamping=false}, durationInFrames?, durationRestThreshold?, delay?})`. The order of operations is stretch (durationInFrames), then reverse, then delay. Lower mass is faster. `overshootClamping` caps the value at `to`. To remove bounce, "increase the damping". — [spring()](https://www.remotion.dev/docs/spring)
- `measureSpring({fps, config, threshold=0.005})` returns the settle duration in frames. Example: `{fps:30, config:{damping:200}}` gives 23. `from`/`to` are deprecated and will be removed in 5.0. — [measureSpring](https://www.remotion.dev/docs/measure-spring)
- Presets from the Remotion agent-skill timing rules (mirror): Smooth `{damping: 200}` (no bounce, subtle reveals). Snappy `{damping: 20, stiffness: 200}` (UI, minimal bounce). Bouncy `{damping: 8}`. Heavy `{damping: 15, stiffness: 80, mass: 2}`. Easing curves run from least to most curved: quad, sin, exp, circle. They are combined like `Easing.inOut(Easing.quad)`, and `Easing.bezier(x1,y1,x2,y2)` defines custom curves. Clamp `interpolate` with `extrapolateLeft/Right: 'clamp'`. — [Skill timing.md mirror](https://cdn.jsdelivr.net/npm/claude-code-skills@0.5.0/data/skills/remotion/references/timing.md); search summary of [creem mirror](https://docs.creem.io/.cursor/skills/remotion-best-practices/rules/timing.md). These are mirrors, not the official remotion-dev/skills repo (that URL returned 404).

### Inferences
- Premium recipe: entrances use `{damping: 200}` or `{damping: 20, stiffness: 200}` with `durationInFrames` matched to the beat. Exits use `interpolate` with `Easing.bezier(0.7, 0, 0.84, 0)` (ease-in), and entrances that aren't springs use `Easing.bezier(0.16, 1, 0.3, 1)` (expo-out). These bezier values are common CSS "easeOutExpo/easeInQuart" curves from general motion-design practice, not from Remotion docs.
- Use `overshootClamping: true` on opacity and clip springs, so values never exceed 1 while scale keeps its overshoot.
- Use `measureSpring` to size `TransitionSeries` slots and audio offsets.

### Gaps
- No official Remotion page publishes named "premium" presets. The values above come from the skill rule mirrors.

## Rendering performance, --gl options and transparent layer output

### Takeaway
Tune `--concurrency` with `npx remotion benchmark`. Use JPEG frames when alpha isn't needed. Replace GPU-heavy CSS (blur, shadows, gradients) with pre-rendered images on CPU machines. Pick `--gl` by content. For alpha, use ProRes 4444 (`yuva444p10le`) for NLEs and Lambda, and VP8/VP9 WebM (`yuva420p`) for browsers. Transparency forces PNG frames, which are slower than JPEG.

### Cited Findings
- Concurrency: "Use the npx remotion benchmark command to find the optimal concurrency". More isn't always faster. — [Performance](https://www.remotion.dev/docs/performance)
- GPU-accelerated CSS (`box-shadow`, `text-shadow`, gradients, `filter: blur()`/`drop-shadow()`), WebGL and Canvas bottleneck on cloud instances without a GPU. The docs say to "Consider replacing those effects with a precomputed image". — [Performance](https://www.remotion.dev/docs/performance)
- "If you set the image format png, it is slower than jpeg." Use `<Video>` from `@remotion/media`, since `<Html5Video>`/`<OffthreadVideo>` "are not optimized". Use `useMemo`/`useCallback`, `--log=verbose` to list the slowest frames, and `--scale` to downscale. — [Performance](https://www.remotion.dev/docs/performance)
- `--gl` values: `null`, `angle`, `egl`, `swiftshader`, `vulkan` (4.0.41+), `angle-egl` (4.0.52+), `swangle`. Defaults: local v4 uses `null`; local v5 uses `angle`; Lambda and Cloud Run use `swangle`. For WebGL/Three.js: `angle` on desktop, `angle-egl` on a GPU cloud or Linux GPU, `swangle` on Lambda or with no GPU (slow). `angle` has memory leaks, so split long renders. GitHub Actions fails with `angle` because it has no GPU. — [GL options](https://www.remotion.dev/docs/gl-options)
- ProRes 4444 alpha: `--image-format=png --pixel-format=yuva444p10le --codec=prores --prores-profile=4444` (or `4444-xq`). Supported in Final Cut, Premiere and Resolve. Config equivalents are `Config.setCodec("prores")`, `setProResProfile("4444")`, etc. — [Transparent videos](https://www.remotion.dev/docs/transparent-videos)
- WebM alpha: `--image-format=png --pixel-format=yuva420p --codec=vp8` (or vp9). It plays in Chrome and Firefox; render an opaque fallback for other browsers. On Lambda, WebM alpha can flicker at chunk boundaries, so use ProRes or render WebM in one pass or with a higher `framesPerLambda`. — [Transparent videos](https://www.remotion.dev/docs/transparent-videos)
- Don't set a background on the composition, or the output won't be transparent. `<OffthreadVideo transparent>` costs some performance, while `<Video>` from `@remotion/media` needs no prop. — [Transparent videos](https://www.remotion.dev/docs/transparent-videos)

### Inferences
- Trade-off for an ffmpeg/NLE compositing pipeline. ProRes 4444 is a single, very large file (10-bit 4:4:4 + alpha) that decodes fast in NLEs and ffmpeg. A PNG sequence (`npx remotion render --sequence --image-format=png`, from general CLI knowledge, not verified here) is lossless and can be re-rendered per frame, but has huge file counts and slower I/O. VP9 alpha is the smallest but slow to encode, and many tools decode its alpha only with libvpx. For an ffmpeg overlay pipeline (as in the VANA/ImmoCare reels), ProRes 4444 or a PNG sequence is safer than WebM.
- Render cost multiplies: CameraMotionBlur at samples=8 on a full-frame scene is roughly an 8× render of that subtree. Restrict blur to the moving element, or use the transition-level `motionBlur` only during cuts.

### Gaps
- The docs give no quantitative size or speed figures for ProRes 4444 vs PNG sequence vs WebM.
- The `--sequence` flag was not confirmed on a fetched page.

## Showcase examples and open-source templates

### Takeaway
The main official reference is `remotion-dev/template-tiktok`: Whisper.cpp word-level captions plus `createTikTokStyleCaptions`, animated per word. The Remotion resources page lists community caption components. No premium "reel" template with documented spring and blur techniques was verified.

### Cited Findings
- `remotion-dev/template-tiktok` captions a video locally with animated word-by-word captions and installs Whisper.cpp automatically. About 171 stars per a search snippet; last pushed July 2025. — [template-tiktok](https://github.com/remotion-dev/template-tiktok); [Template page](https://remotion.dev/templates/tiktok)
- The resources list includes a "TikTok Text Box" component, and the third-party `remotion-subtitle` package offers animated subtitles. — [Resources](https://www.remotion.dev/docs/resources); [remotion-subtitle (npm)](https://www.npmjs.com/package/remotion-subtitle)
- Remotion requires a company license for some entities. — [template-tiktok](https://github.com/remotion-dev/template-tiktok)

### Inferences
- The techniques these templates appear to use are word tokens with `fromMs`/`toMs`, scaling or recolouring the active word with a spring, and pages from `createTikTokStyleCaptions`. These map directly onto the existing VANA/ImmoCare caption styles.

### Gaps
- I did not open the template source code, so its exact animation code and spring values are unverified.
- No high-end showcase reels with published code (e.g. Remotion Showcase entries) were found within the tool budget.
