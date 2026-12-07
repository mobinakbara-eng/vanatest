# Face Tracking and Virtual-Camera Reframing (auto-reframe systems → Python pipeline)

Scope: how professional auto-reframe and virtual-camera systems track a speaker and move a virtual camera smoothly, and which algorithms and parameter values a Python pipeline can copy. The pipeline takes face boxes per frame and outputs a crop/zoom per frame for a vertical 9:16 talking-head video with jump cuts. Sources are papers, official source code and protos, and docs. Where a number comes from a forum or a rule of thumb, the notes say so.

## How AutoFlip and the L1-optimal camera path method work, their parameters, and whether they can be built with scipy/cvxpy

### Takeaway
AutoFlip splits the video into shots, finds salient regions (faces weighted highest), picks one of three camera modes per shot (stationary, panning, tracking), and fits a smooth low-degree path to the focus points. In the open-source code that path is a quartic polynomial fitted per axis with a robust Cauchy loss, or a kinematic follower with a dead zone and a speed cap. Grundmann et al. instead solve a linear program: minimise w1·|D¹P|₁ + w2·|D²P|₁ + w3·|D³P|₁ subject to the crop staying inside the frame, plus soft "salient point inside crop" constraints. Weights w1=10, w2=1, w3=100 give paths made of static, constant-velocity and ease-in/out segments. For a translation-plus-zoom crop this is a small LP per shot that cvxpy (or scipy.optimize.linprog) can solve directly.

### Cited Findings
**AutoFlip pipeline (Google AI blog)**
- Shot detection: AutoFlip computes a colour histogram per frame and flags a cut when the colour change differs from a sliding window of recent history. It buffers until a scene ends so that framing decisions cover the whole shot, and each scene is reframed on its own with its own mode and path. — [Google Research blog: AutoFlip](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/)
- Salient content comes from face and object detectors (TFLite on CPU). Each type has a weight, and higher weights pull the camera path harder. — [Google Research blog](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/)
- Three modes are picked per scene: **Stationary** (fixed viewport that keeps the important content in view for most of the scene), **Panning** (viewport moves at constant velocity) and **Tracking** (continuously follows the object). — [Google Research blog](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/)
- Raw boxes jitter, so AutoFlip fits "a smooth, low-degree polynomial camera path" by minimising residuals against them. — [Google Research blog](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/)
- If the required regions cannot all fit, it pads the frame using the detected solid background colour, or a blurred copy of the frame. — [Google Research blog](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/)

**AutoFlip source code parameters**
- Example graph (`autoflip_graph.pbtxt`) settings:
  - SceneCroppingCalculator: `max_scene_size: 600` frames, `motion_stabilization_threshold_percent: 0.5`, `salient_point_bound: 0.499`; padding uses `blur_cv_size: 200` and `overlay_opacity: 0.6`.
  - ShotBoundaryCalculator: `min_shot_span 0.2`, `min_motion 0.3`, `window_size 15`, `min_shot_measure 10`, `min_motion_with_shot_measure 0.05`.
  - Signal weights (min/max): FACE_CORE_LANDMARKS 0.85/0.9, FACE_ALL_LANDMARKS 0.8/0.85, FACE_FULL 0.8/0.85, HUMAN 0.75/0.8, PET 0.7/0.75, CAR 0.7/0.75, OBJECT 0.1/0.2.
  - Analysis runs at `target_width 480`, and frames are thinned to one every 200 ms (`period 200000` µs).
  - — [autoflip_graph.pbtxt](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/autoflip_graph.pbtxt)
- `SceneCameraMotionAnalyzerOptions` defaults in `cropping.proto`:
  - `motion_stabilization_threshold_percent = 0.30`: "If there is small motion within the scene keep the camera steady at the center." The example graph raises this to 0.5.
  - `snap_center_max_distance_percent = 0.08`: "Snap to center if there is small motion and already focused close to the center."
  - `salient_point_bound = 0.48`: normalised margin from the border; must be < 0.5.
  - `maximum_salient_point_weight = 100`.
  - `allow_sweeping = true`, `minimum_scene_span_sec_for_sweeping = 1.0`, `minimum_success_rate_for_sweeping = 0.4`: if detection succeeds on fewer than 40% of frames, the camera sweeps.
  - `duration_before_centering_us`: when detections drop out, the camera holds its last position for this long before returning to centre.
  - `PolynomialRegressionPathSolver.prior_frame_buffer_size = 30` frames are carried over to smooth across forced flushes.
  - — [cropping.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/cropping.proto)
- Polynomial path solver (`polynomial_regression_path_solver.cc`):
  - Residual: `out − a·t − b·t² − c·t³ − d·t⁴ − k`, a **quartic in frame index** per axis.
  - Each observation is wrapped in `CauchyLoss(0.5)` (a robust loss) and solved with Ceres `DENSE_QR`.
  - X and Y are solved separately, and only along the axis that is cropped.
  - Output offset `(out − 0.5)·original_dim`, clamped to `±(original_dim − output_dim)/2`.
  - — [polynomial_regression_path_solver.cc](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/polynomial_regression_path_solver.cc)
- Kinematic path solver (`KinematicOptions`, used by the newer MediaPipe content-zooming/face-tracking path):
  - `min_motion_to_reframe` (degrees): **dead zone**; there are also separate `_lower`/`_upper` values.
  - `reframe_window` (default 0): "when motion exceeds min_motion_to_reframe, move within this distance of the camera from the starting direction… reduces total reframe distance". In other words, the camera stops short of re-centring exactly.
  - `max_velocity` (deg/s), or a distance-dependent cap via `max_velocity_scale` × distance-from-centre + `max_velocity_shift`.
  - `update_rate_seconds = 0.20` and `max_update_rate = 0.8`: velocity state blends by `min(dt/0.20, 0.8)`.
  - `filtering_time_window_us` (default 0): median filter over observation history.
  - `mean_period_update_rate = 0.25`.
  - `max_delta_time_sec`: caps dt when updates are sparse.
  - — [kinematic_path_solver.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/kinematic_path_solver.proto)

**Grundmann, Kwatra, Essa, "Auto-Directed Video Stabilization with Robust L1 Optimal Camera Paths" (CVPR 2011)**
- Cinematographic premise: the most pleasant footage is a static camera or a pan/dolly, with changes between them made by a cut or by jerk-free transitions. The path is built from three segment types:
  - constant (DP=0, static camera)
  - constant velocity (D²P=0, pan)
  - constant acceleration (D³P=0, ease-in/out between static and pan)
  - — [Grundmann et al. 2011, p.226](https://research.google.com/pubs/archive/37041.pdf)
- Why L1 rather than L2: L1 gives a sparse solution, so the derivatives are exactly zero on most segments. L2 satisfies the properties only "on average", which leaves small non-zero motion (residual drift or shake), while the L1 path consists only of static, linear and parabolic pieces. — [Grundmann et al. 2011, p.226](https://research.google.com/pubs/archive/37041.pdf)
- Objective: O(P) = w1·|D(P)|₁ + w2·|D²(P)|₁ + w3·|D³(P)|₁, subject to three kinds of constraint:
  - **inclusion**: the crop window must stay inside the frame (hard constraint)
  - **proximity**: limits on how far the update transform can deviate (e.g. 0.9 ≤ a_t,d_t ≤ 1.1, −0.1 ≤ b_t,c_t ≤ 0.1, −0.05 ≤ b_t+c_t ≤ 0.05, −0.1 ≤ a_t−d_t ≤ 0.1)
  - **saliency**
  - Each |·| term becomes an LP with positive slack variables (−e ≤ residual ≤ e, minimise cᵀe). Affine parameters are weighted 100:1 against translation.
  - — [Grundmann et al. 2011, pp.227–228](https://research.google.com/pubs/archive/37041.pdf)
- Weights: using a single derivative term gives poor paths:
  - w1 only: piecewise constant with jumps
  - w2 only: linear segments with jerks
  - w3 only: always-moving parabolas
  - Combining all three is best: "eliminating jerks [is] most important, which is achieved when w3 is chosen to be an order of magnitude larger than both w1 and w2". Figure 8(d) uses **w1=10, w2=1, w3=100**.
  - — [Grundmann et al. 2011, p.230](https://research.google.com/pubs/archive/37041.pdf)
- Saliency/face constraint: salient points (e.g. a face-detector box) must lie at least (b_x, b_y) from the crop's top-left (and likewise from the bottom-right). Choosing b_x > c_x pushes the point towards the centre of the crop. The constraints are **soft**, with slack ε_x, ε_y ≥ 0 added to the objective. A hard constraint conflicts with inclusion and hurts smoothness. The authors "used a retargeting weight of 10". — [Grundmann et al. 2011, p.229](https://research.google.com/pubs/archive/37041.pdf)
- The example in Fig. 4 uses a crop window **75% of the original frame**. Fig. 1 shows a face-directed path that is "essentially static in y" and made of linear and parabolic segments in x. — [Grundmann et al. 2011, p.228](https://research.google.com/pubs/archive/37041.pdf)
- Solver: the freely available COIN CLP simplex solver. — [Grundmann et al. 2011, p.230 fn.4](https://research.google.com/pubs/archive/37041.pdf)

**Follow-on virtual cinematography**
- Gandhi, Ronfard and Gleicher (CVMP 2014), "Multi-Clip Video Editing from a Single Viewpoint", simulates pan-tilt-zoom moves inside one static camera's frame. They compute each sub-clip's framing with an L1-norm optimisation that encodes cinematographic practice as a single convex cost. — [HAL record](https://hal.archives-ouvertes.fr/hal-01067093); lineage noted by [Gleicher re-cinematography page](https://gleicher.sites.cs.wisc.edu/pages/graveyard/re-cinematography)

### Inferences
- **cvxpy implementation** (the crop is translation plus a scale, with no rotation or skew, so the problem is linear):
  - Variables per shot: cx[t], cy[t], and optionally s[t] (crop height).
  - Objective: Σ w1|Δx| + w2|Δ²x| + w3|Δ³x| (and the same for y and s), plus λ·Σ slack for face-outside-target-zone, plus a small data term |x − face_target|.
  - Hard constraints: crop inside the frame (linear in cx and s, since crop width = s·9/16), and s_min ≤ s ≤ s_max.
  - Start with w1=10, w2=1, w3=100 and λ≈10 as in the paper. Scale the weights to your units (pixels vs normalised coordinates), because the paper's slack weights are in its own parametrisation.
  - A 10-second shot at 30 fps is about 300 variables per axis, which ECOS, CLARABEL or HiGHS solve in well under a second. `scipy.optimize.linprog(method="highs")` also works with manually built slack variables.
- The "face inside a sub-window" soft constraint is in effect a dead zone built into the optimiser. With a zone of, say, ±8% of the crop width, a slightly moving head gives a perfectly static path (w1 drives |Δx| to zero), and real moves come out as eased pans. This is the non-floaty "locked-off tripod" look.
- If you want AutoFlip-like behaviour without an LP:
  1. If the face-centre range within a shot is below about 30–50% of the frame (AutoFlip default 0.30, example graph 0.5), use one static crop for the whole shot (e.g. the median face position), snapping to centre if within 8%.
  2. Otherwise fit a robust low-order polynomial (quartic with Cauchy loss; `scipy.optimize.least_squares(loss="cauchy", f_scale=…)` mirrors Ceres CauchyLoss).
- For jump cuts specifically: since each shot is solved independently and a cut is a free discontinuity, the camera never pans across a cut. The cut itself absorbs the reposition, which is what editors do by hand.

### Gaps
- The Grundmann paper's numbers are tied to its own parametrisation (affine plus translation in pixels). The paper gives no guidance on converting w1/w2/w3 or the retargeting weight to normalised units.
- I could not open the full Gandhi/Ronfard/Gleicher 2014 paper (HAL and CORE blocked the fetch), so its specific weights and apparent-motion or velocity constraints are not recorded here.
- Opus Clip publishes no algorithmic details. I found no primary technical source for its tracking or smoothing.
- The AutoFlip example graph uses 0.5 for `motion_stabilization_threshold_percent` while the proto default is 0.30. The units ("percent" but given as a fraction of the frame) are inferred from the comments, not stated outright.

## Recommended One Euro filter parameters (and alternatives: Kalman, critically damped spring, Savitzky–Golay) for face tracking at 30 fps

### Takeaway
No authoritative source gives face-specific One Euro values. The authors' procedure is: start with min_cutoff ≈ 1 Hz and beta = 0, lower min_cutoff until the subject is still and jitter-free, then raise beta (searching in powers of 10) until fast moves don't lag. Beta depends on units: about 0.001–0.0001 for pixel units, and larger for normalised coordinates. For offline reframing, zero-lag offline smoothers or the L1 path beat any causal filter. A critically damped spring is the standard "camera follow" primitive: smoothTime equals the steady lag, and the spring never overshoots.

### Cited Findings
- One Euro tuning, from the original authors: "First beta is set to 0 and fcmin (mincutoff) to a reasonable middle-ground value such as 1 Hz". Then hold the subject still and adjust fcmin to remove jitter ("decreasing fcmin reduces jitter but increases lag, fcmin must be > 0"). Next move quickly while increasing beta to minimise lag, multiplying or dividing by 10 to find the order of magnitude; "values like 0.001 or 0.0001" are suggested starting points. "If high speed lag is a problem, increase beta; if slow speed jitter is a problem, decrease fcmin." — [Casiez, 1€ filter page](https://gery.casiez.net/1euro)
- Library defaults vary:
  - The Needle Tools facefilter uses min_cutoff 1, beta 0 (typical beta range 0–1). — [Needle facefilter utils](https://unpkg.com/@needle-tools/facefilter@1.0.0/src/utils.filter.ts)
  - The npm `1eurofilter` example uses min_cutoff 1.0 Hz with beta 0.1. — [npm 1eurofilter](https://www.npmjs.com/package/1eurofilter)
  - The DFKI docs suggest starting beta at 0.001 or 0.0001, because the right value depends on the data's units. — [DFKI multisensor-pipeline docs](https://dfki-interactive-machine-learning.github.io/multisensor-pipeline/Documentation/modules/signal/filtering)
- Critically damped smoothing: smoothing time is "the time by which the output lags the input when critically damped, when the input is changing at a constant rate". The approximation holds while dt < 0.5·smoothingTime. — [Unreal FMath::CriticallyDampedSmoothing](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Core/FMath/CriticallyDampedSmoothing)
- Unity's SmoothDamp is based on Game Programming Gems 4, ch. 1.10, and "will never overshoot". — [Unity SmoothDamp docs](https://docs.unity.com/en-us/engine/7000.0/script-reference/unityengine/mathf/smoothdamp.md)
- AutoFlip's kinematic solver blends velocity by min(dt/0.20 s, 0.8) and can median-filter observations over a time window. This amounts to a first-order velocity filter with roughly a 200 ms time constant. — [kinematic_path_solver.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/kinematic_path_solver.proto)
- L2 smoothing (Savitzky–Golay, Gaussian, Kalman/RTS) leaves "small but non-zero gradients", i.e. constant tiny drift, whereas L1 gives exact static segments. — [Grundmann et al. 2011](https://research.google.com/pubs/archive/37041.pdf)

### Inferences
- Suggested starting values for a 30 fps causal pass, with face centre in **normalised [0,1] coordinates** (my tuning suggestion, not from a source):
  - min_cutoff ≈ 0.3–1.0 Hz for position
  - min_cutoff ≈ 0.1–0.3 Hz for face size/zoom (head size changes slowly, and zoom pumping is very noticeable)
  - beta ≈ 0.5–5 for normalised units, ≈ 0.001–0.01 for pixel units on 1080-wide frames
  - d_cutoff = 1 Hz (the common default)
  - Then tune following Casiez's procedure.
- For an **offline** pipeline (the whole clip is known), use a stack rather than One Euro alone:
  1. Reject outliers and fill gaps in the raw boxes (median filter over about 5–9 frames, or Hampel).
  2. Apply a per-shot dead-zone/hold rule or the L1 LP.
  3. Optionally run a final zero-phase low-pass (`scipy.signal.filtfilt` or a Gaussian with σ ≈ 3–6 frames) on the resulting path, only where the camera is moving.
  - Savitzky–Golay (e.g. window 15–31 frames, order 2–3) is a good zero-lag denoiser for raw boxes. Used as the camera path itself, it keeps tiny drift, which reads as "floaty".
- A critically damped spring with smoothTime ≈ 0.25–0.5 s gives a natural "operator" follow with no overshoot. Pair it with a dead zone so that it only gets a new target when the face leaves the zone. Without the dead zone, a spring that is always chasing feels floaty.

### Gaps
- I found no published, validated One Euro values specifically for face-box smoothing at 30 fps. The values above are inferences.
- I did not find a primary source giving Kalman noise parameters for face-box reframing.

## Face/head detection robustness (MediaPipe, YuNet, RetinaFace)

### Takeaway
RetinaFace is the most accurate (WIDER FACE val Easy/Med/Hard 96.9/96.1/91.8) but heavy. YuNet is tiny and fast but much weaker on hard faces. MediaPipe BlazeFace is fast and has no standard WIDER FACE AP. AutoFlip drops below a 40% per-shot detection success rate before falling back, which suggests gap-filling is normal and expected.

### Cited Findings
- RetinaFace: 96.9% (Easy), 96.1% (Medium) and 91.8% (Hard) on the WIDER FACE validation set. — [RetinaFace arXiv 1905.00641](https://arxiv.org/pdf/1905.00641)
- YuNet, from the OpenCV model card: AP 0.8844 / 0.8656 / 0.7503 (Easy/Med/Hard). The authors' paper cites 81.1% on Hard single-scale, so the two sources conflict (probably different versions or settings). — [OpenCV YuNet model card](https://huggingface.co/opencv/face_detection_yunet/blob/main/README.md); [YuNet paper, Springer MIR 2023](https://link.springer.com/content/pdf/10.1007/s11633-023-1423-y.pdf)
- YuNet has about 75,856 parameters versus about 27.3M for RetinaFace (blog comparison). — [Medium: What's the best face detector?](https://medium.com/pythons-gurus/what-is-the-best-face-detector-ab650d8c1225)
- A 2025 CPU benchmark on WIDER FACE found that RetinaFace detected the most faces but was slow, YuNet was fastest (about 0.03 s per face) and MediaPipe was about 0.04 s with fewer detections. — [TEC benchmark](https://orion.tec.ac.cr/en/publications/benchmark-face-detection-using-deep-learning-models-andframeworks/)
- AutoFlip weights face-landmark signals (0.85–0.9) above full-face boxes (0.8–0.85) and human/body (0.75–0.8). It falls back to sweeping when success in a scene is below 40%, and holds its last position for `duration_before_centering_us` when detections stop. — [autoflip_graph.pbtxt](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/autoflip_graph.pbtxt); [cropping.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/cropping.proto)

### Inferences
- For a single close talking head, detection is easy. The real problems are missed frames during head turns or blinks with a hand in front, and box-size jitter. Steps that help:
  - Track the eye/nose landmarks or a head box (face plus a margin) rather than the raw face box, as AutoFlip prefers core landmarks.
  - When there are several detections, pick the one closest to the previous track (or the largest).
  - Hold the last position through short gaps (≤ 0.5–1 s), and interpolate longer gaps within a shot.
  - Run a second detector (e.g. RetinaFace on the frames where MediaPipe misses) only on the failures.
- Drive zoom from a temporally robust size (the median face height per shot), not the per-frame box height. Per-frame box height is the main source of "breathing" zoom.

### Gaps
- No standard WIDER FACE AP for MediaPipe BlazeFace was found. I found no head-to-head study on profile or occluded talking-head footage specifically.

## Composition rules: eye line, headroom and look-room for vertical 9:16

### Takeaway
The near-universal broadcast rule is to put the eyes on the upper third line (about 33% from the top) in close, medium and wide shots. As the shot gets tighter, headroom shrinks: in extreme close-ups the top of the head is cropped while the eyes stay on the third line. Eyes at about 28% from the top already read as slightly lacking headroom. I found no source giving fixed headroom percentages per shot size, and none specific to 9:16.

### Cited Findings
- Eyes about one-third down from the top of the frame. Keeping the eyes on the top third line "will insure proper headroom in close, medium and wide shots". — [Headroom (Wikipedia)](https://wikipedia.com/wiki/Headroom_(photographic_framing)); [LibreTexts Video Composition](https://human.libretexts.org/Courses/City_College_of_San_Francisco/Video_Production_Handbook_I/08%3A_Video_Aesthetics/8.05%3A_Video_Composition)
- The closer the subject, the less headroom is needed. In extreme close-ups the top of the head leaves the frame "while the rule still applies", i.e. the eyes stay on the third line. — [ASU video basics: headroom](https://www.asu.edu/alti/ltlab/tutorials/video/basics/comp1_hdrm.htm); [Nikon composition rules](https://www.nikonusa.com/en/learn-and-explore/a/tips-and-techniques/video-composition-rules-establishing-medium-and-close-up-shots.html)
- Wikipedia contrasts eyes "only 28% of the way down from the top, not 33%" (a subtle lack of headroom) with eyes one-third down (good composition). — [Headroom (Wikipedia)](https://wikipedia.com/wiki/Headroom_(photographic_framing))
- Medium shot: crop just above the knees (Nikon). Too little headroom feels cramped, and deliberately removing headroom makes a moment intimate or uncomfortable. — [Nikon](https://www.nikonusa.com/en/learn-and-explore/a/tips-and-techniques/video-composition-rules-establishing-medium-and-close-up-shots.html); [CineD on headroom](https://www.cined.com/the-art-of-imbalance-exploring-the-impact-of-headroom-in-storytelling/)
- AutoFlip and Grundmann centre the salient region (Grundmann: "Our path centers the object of interest… in the middle of the crop window"), with the face kept inside a bounded sub-window via one-sided constraints. — [Grundmann et al. 2011, Fig. 1 & p.229](https://research.google.com/pubs/archive/37041.pdf)

### Inferences
- A practical rule for a 9:16 talking head:
  - Set the crop's vertical position so the eye line sits at y ≈ 0.30–0.38 of crop height (target 0.33).
  - Horizontally, centre the face (a talking head looks into the lens, so look-room is not needed). If the speaker is turned in profile, shift the face about 5–10% of the crop width away from the direction they are looking.
- Zoom levels as a fraction of crop height, a heuristic chosen so that eyes at 1/3 leave sensible headroom:
  - Close-up ("punch-in"): face height ≈ 30–40% of crop height, headroom (top of head to frame top) ≈ 5–10%.
  - Medium close-up: face height ≈ 18–25%, headroom ≈ 10–15%.
- Vertical-specific caution: in 9:16 social video, the lower 20–30% and the right edge are covered by captions and UI. This pushes the face up and favours eyes at about 0.30–0.35 rather than lower. (Platform safe zones were not researched here; this is an inference.)

### Gaps
- No primary or standards source was found with headroom percentages per shot size, or rules specific to vertical 9:16 framing.

## Dead zones, max camera speed/acceleration, perceptual thresholds, cut handling, and avoiding floaty/jittery feel

### Takeaway
The production systems combine four things:
- a dead zone (AutoFlip `min_motion_to_reframe`, the stationary mode below 30–50% motion, snap-to-centre within 8%)
- a velocity cap (AutoFlip `max_velocity`, optionally scaled by distance from centre)
- jerk minimisation (L1 on the third derivative weighted 10× higher)
- a per-shot reset at every cut

The cinematography guideline for maximum pan speed is about one frame width per 7–8 s (24 fps, 180° shutter) to avoid judder. Apple Center Stage and Resolve Smart Reframe publish behaviour but no parameters.

### Cited Findings
- Dead-zone semantics in AutoFlip:
  - `min_motion_to_reframe` (minimum motion before the camera reacts, with separate lower and upper bounds) and `reframe_window` (on reacting, move only to within this distance of the target, which shortens moves). — [kinematic_path_solver.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/kinematic_path_solver.proto)
  - Per-scene stationary decision `motion_stabilization_threshold_percent` (0.30 default / 0.5 example graph) and `snap_center_max_distance_percent` 0.08. — [cropping.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/cropping.proto)
- Speed cap: `max_velocity` (deg/s), or `max_velocity_scale·distance + max_velocity_shift`, so that the camera moves faster when the subject is far off-centre. — [kinematic_path_solver.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/kinematic_path_solver.proto)
- Jerk is the main enemy: w3 should be an order of magnitude larger than w1 and w2, and transitions should be "jerk-free" or replaced by cuts. — [Grundmann et al. 2011](https://research.google.com/pubs/archive/37041.pdf)
- Pan-speed rule of thumb: RED says pan no faster than a full image width every 7 s (based on 24 fps with a 180° shutter), and calls this a soft limit. Higher frame rates reduce judder. — [RED: Panning Speed Best Practices](https://www.red.com/red-101/camera-panning-speed). Sony recommends at least 7 s per side-to-side pan; PremiumBeat says at least 8 s. — [Sony support](https://www.sony.ca/en/electronics/support/e-mount-body-ilce-7-series/articles/00342875); [PremiumBeat](https://www.premiumbeat.com/blog/cinematography-tip-capture-smooth-panning-shots-at-24fps)
- Cut handling: AutoFlip detects shots by colour-histogram change and processes each scene independently. It buffers up to `max_scene_size` 600 frames and carries `prior_frame_buffer_size` 30 frames across forced flushes (not across real cuts). — [Google Research blog](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/); [cropping.proto](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/examples/desktop/autoflip/quality/cropping.proto)
- Premiere Auto Reframe offers motion presets (Slower Motion / Default / Faster Motion). The Adobe help page returned 403 during this research, so I could not verify these details from the primary source.
- Resolve Smart Reframe (Studio): Object of Interest is "Auto" (Neural Engine picks the most representative object) or "Reference Point" (the user draws a box). It then "locks onto and, if necessary, tracks your subject… automatically panning and scanning". Users report occasional wobble that needs manual fixing. — [Resolve 18.6 manual mirror](https://www.steakunderwater.com/VFXPedia/__man/Resolve18-6/DaVinciResolve18_Manual_files/part1253.htm); [Blackmagic forum](https://forum.blackmagicdesign.com/viewtopic.php?p=1155829)
- Apple Center Stage uses ML on an ultra-wide front camera (12 MP, 120° FoV on the 2021 iPad Pro) to crop in real time, panning to keep the subject centred and zooming out when a second person joins. Apple publishes no smoothing parameters. — [Apple Support](https://support.apple.com/111102); [MacRumors](https://www.macrumors.com/2021/04/20/m1-ipad-pro-center-stage-selfie-camera/)

### Inferences
- Converting the 7-second rule to a 9:16 crop at 30 fps: one crop width per 7 s ≈ 14% of the crop width per second ≈ 0.5% of the crop width per frame. For a 1080-px-wide crop that is about 5 px/frame as a comfortable "intentional pan" ceiling. Slow reframes can be slower (≈ 1–3 px/frame). These numbers are derived from the rule of thumb, not measured.
- Jitter: frame-to-frame motion of only 1–2 px that reverses direction reads as shake. The fix is exact zero velocity when "holding" (dead zone or L1), not lower-amplitude smoothing.
- Floaty feel comes from a camera that is always moving slowly (L2 or low-pass chasing every small head movement) and from overshoot. The fix:
  - hold still inside a dead zone (e.g. face centre within ±6–10% of crop width and ±5–8% of height of the target)
  - when leaving the zone, ease in and out (spring or D³-minimised path) and stop slightly short of exact centre (AutoFlip `reframe_window`)
  - cap velocity and acceleration
- Cuts: reset all filter state at every shot boundary. Compute each shot's framing from that shot's data (look-ahead), never carrying the spring or One Euro state across. For jump-cut talking heads, also consider:
  - alternating zoom levels between consecutive shots (e.g. 1.0× / 1.15–1.3× punch-in) so jump cuts read as intentional
  - minimum shot length for any intra-shot camera move (AutoFlip uses 1.0 s minimum span for sweeping); shots under about 1 s should be static

### Gaps
- No peer-reviewed perceptual threshold (deg/s or %frame/s) for "intentional vs jitter" virtual-camera motion was found. The available guidance is manufacturer rules of thumb for judder.
- Premiere Auto Reframe preset internals, Opus Clip's tracker, and Center Stage's smoothing are not publicly documented in sources I could access.
