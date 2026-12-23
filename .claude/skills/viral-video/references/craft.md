# Cutting, mixing, colour

## Cuts
- **J-cut** (next sound first): build expectation, open a new scene, start a video on a strong line before the face shows.
- **L-cut** (old sound runs on): show the listener's reaction, lay B-roll over an interview, hold the last feeling at the end.
- Mix both. For talking heads, almost never let picture and sound change on the same frame.
- **Cut on action**: change the angle in the middle of a movement and the cut disappears.
- **Match cut**: same shape, movement, colour or sound on both sides. Before/after rooms from the same camera position are one.
- **Eye trace**: ask where the eye is on the last frame, and put the next important thing there. In 9:16, check it for every
  cut and every on-screen text. Break it on purpose only for a shock.
- After moving sound against picture, check the subtitles again.

## Mix
- Groups: voice, music, effects, ambience. Voice always wins.
- Compress speech gently, at most about 6 dB of reduction. Raise the quiet end of a sentence by hand instead.
- Do not cut 1-4 kHz out of the music for good, it sounds dull in the pauses. Dip that band only while someone speaks:
  `scripts/duck.sh VOICE MUSIC OUT.wav`.
- Limiter on a group: at most about 2 dB. Listen to the whole mix once from start to end before delivery.

## Colour
- Order: balance exposure and white, then contrast, then the look, then skin on its own. Each step feeds the next.
- Black sits a little above 0, highlights stop a little below full (the guide's lesson keeps 5-10 % at the bottom).
- **Colour separation** makes a cold look strong: background and skin in opposite directions. A cold cast over the face tires the viewer,
  so bring back the skin, but only partly or it looks pasted on.
- `scripts/scope.py IMG x0,y0,x1,y1` prints black/white points and the skin angle (line = 123 deg). There is no single correct skin
  value: look for a cast, never push every face onto the line. Too much correction looks like plastic.
