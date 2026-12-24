# Motion graphics and 3D

## Design first
Judge a still frame before animating: hierarchy, balance or deliberate tension, contrast (light/dark, saturation),
negative space, repetition (same fonts, colours, easing all through).

## Animation
1. **Block** key poses with hold frames and fix the timing before any easing. Uneven shot lengths tell the story.
2. **Easing**: steep curve is fast, shallow is slow. Nothing with weight moves linearly.
3. **Anticipation**: a few frames the opposite way.
4. **Follow-through**: overshoot, then settle; attached parts arrive later.
5. **Secondary action**: dust, light, shadow, a wobble caused by the main move.

Working values at 30 fps (own starting points, not from a source): entrance 6-10 frames, exit 4-7, stagger 2-4,
overshoot 3-8 % for a serious brand and 10-15 % for a playful one.

Curves from IBM Carbon (cubic-bezier, usable in Remotion `Easing.bezier`):
| Use | Productive | Expressive |
|---|---|---|
| Move on screen | 0.2, 0, 0.38, 0.9 | 0.4, 0.14, 0.3, 1 |
| Enter | 0, 0, 0.38, 0.9 | 0, 0, 0.3, 1 |
| Exit | 0.2, 0, 1, 0.9 | 0.4, 0.14, 1, 1 |

Longer travel or bigger scale change needs more time. Something leaving for good speeds up on its way out.

Value graph (School of Motion): height is position, steepness is speed. Speed graph: height is speed. Animate x and y separately.
Bounce: accelerate into the ground with **no** ease at contact, ease only at the top. Each bounce has half the height and roughly half the
frames of the one before (16 down, 8 up, 8 down, 4 up ...).

Remotion `spring()`: defaults mass 1, damping 10, stiffness 100 bounce visibly. Raise damping (docs use 100) for no bounce;
`durationInFrames` stretches it to a beat; `delay` staggers. Three.js scenes go in `<ThreeCanvas>`, driven by
`useCurrentFrame()`; use `<Sequence layout="none">` inside it.

## Type in motion
- Decide the one thing to read first. Squint: if it is not clear, fix the still before animating. Hierarchy from size, weight, colour,
  place **or** motion, not all five.
- One type family. Break lines by meaning and read them aloud. Crowded? Move other things or cut words before shrinking the type.
- Animate whole lines or words for a serious brand; letters only for playful or rhythmic text. One property at a time.
- Enter on the beat or the spoken word. If a phone viewer cannot read it at normal speed, hold it longer or say less.

## Geometry Nodes
- Model one part, **instance** it, and drive all copies with one formula from scene time and a per-point `delay`. That gives a clean
  build-up without a single key frame per part, and little memory. Example: `immocare-reels/blender/altbau_build.py` (Berlin house).
- A field is recalculated at every node it reaches. Store a value first (Capture / Store Named Attribute) if the geometry changes after it.
- Every instance looks the same unless a stored attribute varies it: read it in the shader with an Attribute node set to *Instancer*
  (used there for windows that light up one after the other).
- Realize instances only when each copy must be edited.
- Looks like a toy when: corners have open seams, lit windows are one flat colour (add curtain folds), or the sky fill is too strong.

## 3D into Remotion
- Transparent export: ProRes 4444 with `yuva444p10le` for editors, VP9 WebM with `yuva420p` for browsers. Render WebM in one pass, alpha can flicker
  between chunks. Use `<Video>` from `@remotion/media`, no `transparent` prop needed; `<OffthreadVideo>` needs it.
- `useVideoTexture()` is deprecated. For local Three.js renders set the OpenGL renderer to `angle`.

## Light (Blender)
- World strength 0, so only your lights count.
- **Key** about 45 deg to the side, strongest. **Fill** opposite, larger and weaker, keeps some shadow.
  **Rim** from behind, separates the subject from the background.
- Larger light is softer. More distance needs more power.
- Shooting from the shadow side looks more cinematic. Even light looks flat.
- **Light linking** keeps the rim off the backdrop or floor. A plane blocking light adds shape; a gradient on an area light
  gives clean reflections on glossy products.
- Alternatives: two side lights plus top/back; or two back lights at 45 deg with a weak soft front light.

## Realistic people and ice (own film "Der Riss", 2026-12; code in `immocare-reels/vana/riss/film3d`)
- **Skin**: subsurface weight about .55 with a scale in millimetres (.0028 m), two gloss layers, wrinkles as a map that
  follows the expression, small colour faults (spots, red nose and ears in the cold). Orange skin: lower saturation, not exposure.
- **Hair** on a head: several clump levels (1300, 300, 80 clumps), a few long loose strands, and hair colour painted on the scalp below.
  A light base colour blows out in backlight, so start at mid grey. The denoiser smears hair at small sizes: judge at final resolution.
- **Sweat**: tiny, dense beads that only change gloss. Large dark beads look like a skin disease.
- **Cloth**: simulate it, cache the vertices, then render from the cache. Snow lies only on faces that look up.
- **Ice**: IOR 1.309, broken-up roughness, cracks at two depths, never white above about .8, blue only where light travels far.
  Straight, even layers in the wall look like CG: warp them.
- **Camera**: one move at a time with motion blur, shorter shutter on very fast runs or the picture turns to mush.
- **Test order**: a separate quick scene for the one faulty part (hair, face) from three angles, then 3 film frames, then the full render,
  every 4th frame first so a preview exists early. Keep the render resumable.
- **Interpolating frames** (optical flow) is fine for slow pushes and rises. When the camera circles a figure it leaves ghost edges on thin
  shapes (chair back, hair): render every frame there. Check frames that were filled in, not only the rendered ones.
- **Sound**: recordings, not synthesis, for breath, wood and ice. Slowing a recording to .4-.6 makes it bigger. Frozen lakes "twang":
  high tones arrive before low ones. Drop to near silence just before the key moment.

## A building in close-up and in full (own film "Dieses Haus wollte keiner", 2026-12; code in `immocare-reels/vana/haus/film3d`)
- **Content rule**: a VANA film shows VANA's work on a building (buy, renovate, create value). A touching family story without it was rejected.
- **One model, two scales**: build the facade as height and colour maps (7 px/mm at 1:40) from real scanned plaster and brick. The same wall
  then holds a 15 cm close-up and the full house, so the pull-back needs no cut.
- **Before/after in one take**: one mesh with old and new heights; switch the vertices at a moving line that a real object (roller) covers.
  Split the mesh into strips and update only the strip under the line. That cut render overhead by more than half.
- **Lit windows by day look white**: keep walls and curtains deep orange, dim the sun, let the shadow of the opposite roofs climb the lower floors.
- **Surprise order**: blind wall, first window with a waving person, half old and half new house, whole house. Wide shots at f/22, or it looks like a toy.
- **Heavy trees**: keep 10 % of the leaves at 2.3 times the size.
- **Sound**: one note per window from the same timing list as the picture. `loudnorm` in dynamic mode flattened the build-up; use fixed gain plus limiter.
- **Ending inside the scene**: the claim and the logo are lit signs on the roof of the same house, not a pasted end card. Letters rise unlit,
  one beat of silence, then they switch on with two short flickers. The owner's reaction to this film was very good.
- **Sign letters from a font**: tell holes from outlines by contour direction, not by containment. Overlapping contours otherwise break "f" and "t".
- **Dusk**: a facade at night needs its own wash lights and a slightly higher exposure, or it sinks into black. Claim thinner than the logo, so the logo leads.
- **Extending a finished render**: start every new effect (tint, exposure, camera) exactly at the join frame. Then compare join difference with the one before it.
- **Small falling debris**: draw it as a 2D layer over the plates (`krumen.py`). In Cycles it was invisible or cost 60 s per frame.
- **Memory (15 GB, 4 cores)**: four Blender processes, never a fifth beside them; it was killed. Frames as PNG, so an aborted run resumes.
- **Render time**: about 130 s per frame and process at 720x1280, so 180 frames take about 1.6 h. Background jobs stop after 2 h.

### Destruction in slow motion (film "Alle wollten es abreißen")
- **Break a wall**: variable Voronoi cells (5 mm at the hit, 30 mm far away), jagged by noise, extruded with plaster in front and brick behind.
  Two clocks: film time and debris time. Every piece has a loosening time in debris time, so speed ramps need no simulation.
- **Keep the view free**: draw each launch speed again until the path misses the lens and the line to the lit window. Long planks need a bigger radius.
- **Dust**: a real volume in post beats sprites. Puffs into a voxel grid with noise, light marched through the grid, then marched to the Cycles
  depth. 1 s per frame with numba. Shadows inside the cloud make it look real; too much density only looks like fog. Soften the edge at fast pieces.
- **Speed on the first frame**: the ball sweeps past the lens and pulls ahead, camera tilted and diving from above. A long lens that widens on the
  approach cancels the growth of the house and feels slow. Check the readable text in the first frame: keep ball and chain beside it.
- **Hit**: one third of a second in real time, then almost still. Sound sinks like a stopped tape, then only a heartbeat.
- **Memory**: 3.4 million triangles of debris cost 3.7 to 4.5 GB per process, so two processes for the collapse. Drop the pieces in stages where they are not seen.

## Running it here
`pip install bpy` works without a Blender install; the wheel must match the Python version (5.3.1 needs Python 3.13, 430 MB).
Templates: `altbau_build.py` (better, same options) and `immocare-reels/blender/house_pop.py OUT [--frames 1,16,48] [--width 540] [--alpha]`.
- Always check stills first, then render the clip in the background. CPU only, so keep 3D inserts to 1-2 s.
- `--alpha` gives transparent PNGs to composite in Remotion or ffmpeg.
- Origin at the bottom centre lets objects grow from the floor.
- `box-shadow`, `text-shadow`, gradients and CSS blur are slow in Remotion without a GPU: bake them into an image where possible.
