"""v10 compositor: plate -> shot camera (motion-blurred zooms, light sharpen on close-ups, warm grade on the background)
-> white flashes -> full-screen scenes (video shrinks into a rounded card that flies up, cream background) -> caption layer.
python3 vana_final10.py WORK RMX OUT.mp4"""
import sys, os, json, subprocess
import numpy as np, cv2

WORK, RMX, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
W, H, FPS = 1080, 1920, 30
cam = json.load(open(os.path.join(WORK, "camera10.json")))
Z, CX, CY = np.array(cam["z"]), np.array(cam["cx"]), np.array(cam["cy"])
FS_A, FS_B = cam["fs"]; FLASH = cam["flash"]
N = len(Z)
CREAM = np.array([242, 240, 234], np.float32)

def reader(path, gray=False):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield a[..., 0] if gray else a

def png(i, L="caps"):
    im = cv2.imread(os.path.join(RMX, "out", f"seq_{L}", f"element-{i:04d}.png"), cv2.IMREAD_UNCHANGED)
    return im[..., 2::-1].astype(np.float32), im[..., 3:4].astype(np.float32) / 255

M = lambda z, cx, cy: np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
eio = lambda p: (4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2) if 0 < p < 1 else float(p >= 1)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.22 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.4) / (H * 0.75)) ** 2), 0.7, 1)[..., None]
BG_BACK = (CREAM * np.clip(1.04 - 0.1 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.55) / H) ** 2), 0.85, 1.05)[..., None]).astype(np.float32)
RAD = 46

_vw = os.path.join(WORK, "v10_words.json")
PIECE_START = {int(round(p["o"] * FPS)) for p in json.load(open(_vw))["pieces"]} if os.path.exists(_vw) else set()
def camera_frame(world, i):
    j = max(i - 1, 0)
    if FS_A <= i / FPS < FS_B or FS_A <= j / FPS < FS_B or i in PIECE_START: j = i   # never blur across a jump cut (the head jumps)
    mv = abs(Z[i] - Z[j]) * 1000                                       # blur the zooms only, not the head tracking (pans smeared into ghosts)
    ns = 1 if mv < 5 else int(min(9, 3 + mv / 12))                    # real motion blur on the fast zooms
    acc = np.zeros((H, W, 3), np.float32)
    for a in np.linspace(0.35, 1, ns):
        z, x, y = (a * np.array([Z[i], CX[i], CY[i]]) + (1 - a) * np.array([Z[j], CX[j], CY[j]]))
        acc += cv2.warpAffine(world, M(z, x, y), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    f = acc / ns
    if Z[i] > 1.3:                                                       # close-ups are upscaled: light unsharp mask
        b = cv2.GaussianBlur(f, (0, 0), 1.6); f = np.clip(f + 0.55 * (f - b), 0, 255)
    return f

def round_mask(w, h, r):
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for cx_, cy_ in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, (cx_, cy_), r, 1, -1, lineType=cv2.LINE_AA)
    return m[..., None]

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
plates, mattes = reader(os.path.join(WORK, "plate.mp4")), reader(os.path.join(WORK, "matte_hd.mp4" if os.path.exists(os.path.join(WORK, "matte_hd.mp4")) else "matte.mp4"), True)   # HD RVM matte when present
# exposure match between takes (EDITOR_PLAYBOOK 6 (R): same setup within ~half a stop): one gain per source range,
# measured on the face band (5-14 % down the person matte; v18 first used the upper 40 % = shirt + hands: wrong), ranges more than 4 % off the median pulled back (max +-12 %)
D10 = json.load(open(os.path.join(WORK, "v10_words.json"))); RG = np.ones(N, np.float32)
def _grab(path, i):
    c = cv2.VideoCapture(path); c.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = c.read(); c.release(); return f if ok else None
_mp = os.path.join(WORK, "matte_hd.mp4" if os.path.exists(os.path.join(WORK, "matte_hd.mp4")) else "matte.mp4"); lum = {}
for pc in D10["pieces"]:
    for i in (int((pc["o"] + 0.3 * pc["d"]) * FPS), int((pc["o"] + 0.7 * pc["d"]) * FPS)):
        if i >= N or FS_A <= i / FPS < FS_B: continue
        f, m = _grab(os.path.join(WORK, "plate.mp4"), i), _grab(_mp, i)
        if f is None or m is None: continue
        mk = m[..., 0] > 150; ys = np.where(mk.any(1))[0]
        if len(ys) < 50: continue
        h_ = ys[-1] - ys[0]; r0, r1 = ys[0] + int(0.05 * h_), ys[0] + int(0.14 * h_)   # face band of the seated person (below the hair)
        band = mk[r0:r1]; xs = np.where(band.any(0))[0]
        if len(xs) < 20: continue
        c0, c1 = xs[0] + (xs[-1] - xs[0]) // 4, xs[-1] - (xs[-1] - xs[0]) // 4
        lum.setdefault(pc["r"], []).append(float(cv2.cvtColor(f[r0:r1, c0:c1], cv2.COLOR_BGR2GRAY)[band[:, c0:c1]].mean()))
if lum:
    medL = np.median([np.median(v) for v in lum.values()])
    for pc in D10["pieces"]:
        if pc["r"] in lum:
            g = medL / np.median(lum[pc["r"]])
            if abs(g - 1) > 0.04:
                RG[int(pc["o"] * FPS):int((pc["o"] + pc["d"]) * FPS) + 1] = float(np.clip(1 + (g - 1) * 0.6, 0.90, 1.10))
    print("exposure match gains per range:", {r: round(float(medL / np.median(v)), 3) for r, v in sorted(lum.items())})
frozen = None
for i in range(N):
    t = i / FPS
    pl = next(plates).astype(np.float32); mt = next(mattes).astype(np.float32)[..., None] / 255
    if RG[i] != 1: pl = np.clip(pl * RG[i], 0, 255)
    if t < FS_A or t >= FS_B:
        bg = pl * VIG * np.array([1.0, 0.975, 0.94], np.float32) * 0.93   # warmer, a little darker room: white text reads, he pops
        world = bg * (1 - mt) + pl * mt
        frame = camera_frame(world, i)
        ergb, ea = png(i, "emoji")
        if ea.max() > 0:                                                 # emojis sit behind him: under the camera-warped person matte
            mw = cv2.warpAffine(mt, M(Z[i], CX[i], CY[i]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]
            ea = ea * (1 - mw); frame = frame * (1 - ea) + ergb * ea
        if t < FS_A - 0.3: frozen = frame                            # he looks down at his notes just before the scene: keep an eye-contact frame
        elif t < FS_A and frozen is not None: frame = frozen
    else:
        frame = BG_BACK.copy()
        # no card transition any more: the motion graphic comes in directly
    for fl in FLASH:                                                     # white exposure flash
        d = t - fl
        if -0.1 < d < 0.22:
            k = (1 - abs(d + 0.0) / (0.1 if d < 0 else 0.22)) ** 1.5
            frame = frame * (1 - 0.85 * k) + 255 * 0.85 * k
            frame = cv2.GaussianBlur(frame, (0, 0), 1 + 12 * k) if k > 0.15 else frame
    crgb, ca = png(i)
    frame = frame * (1 - ca) + crgb * ca
    enc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    if i % 200 == 0: print("frame", i, flush=True)
enc.stdin.close(); enc.wait()
print("v10 composite done:", N, "frames")
