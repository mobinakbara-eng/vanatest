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

## Light (Blender)
- World strength 0, so only your lights count.
- **Key** about 45 deg to the side, strongest. **Fill** opposite, larger and weaker, keeps some shadow.
  **Rim** from behind, separates the subject from the background.
- Larger light is softer. More distance needs more power.
- Shooting from the shadow side looks more cinematic. Even light looks flat.
- **Light linking** keeps the rim off the backdrop or floor. A plane blocking light adds shape; a gradient on an area light
  gives clean reflections on glossy products.
- Alternatives: two side lights plus top/back; or two back lights at 45 deg with a weak soft front light.

## Running it here
`pip install bpy` works without a Blender install; the wheel must match the Python version (5.3.1 needs Python 3.13, 430 MB).
Template: `immocare-reels/blender/house_pop.py OUT [--frames 1,16,48] [--width 540] [--alpha]`.
- Always check stills first, then render the clip in the background. CPU only, so keep 3D inserts to 1-2 s.
- `--alpha` gives transparent PNGs to composite in Remotion or ffmpeg.
- Origin at the bottom centre lets objects grow from the floor.
- `box-shadow`, `text-shadow`, gradients and CSS blur are slow in Remotion without a GPU: bake them into an image where possible.
