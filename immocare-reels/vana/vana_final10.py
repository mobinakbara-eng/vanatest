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

def png(i):
    im = cv2.imread(os.path.join(RMX, "out", "seq_caps", f"element-{i:04d}.png"), cv2.IMREAD_UNCHANGED)
    return im[..., 2::-1].astype(np.float32), im[..., 3:4].astype(np.float32) / 255

M = lambda z, cx, cy: np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
eio = lambda p: (4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2) if 0 < p < 1 else float(p >= 1)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.22 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.4) / (H * 0.75)) ** 2), 0.7, 1)[..., None]
BG_BACK = (CREAM * np.clip(1.04 - 0.1 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.55) / H) ** 2), 0.85, 1.05)[..., None]).astype(np.float32)
RAD = 46

def camera_frame(world, i):
    j = max(i - 1, 0)
    if FS_A <= i / FPS < FS_B or FS_A <= j / FPS < FS_B: j = i
    mv = abs(Z[i] - Z[j]) * 1000 + abs(CX[i] - CX[j]) + abs(CY[i] - CY[j])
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
plates, mattes = reader(os.path.join(WORK, "plate.mp4")), reader(os.path.join(WORK, "matte.mp4"), True)
frozen = None
for i in range(N):
    t = i / FPS
    pl = next(plates).astype(np.float32); mt = next(mattes).astype(np.float32)[..., None] / 255
    if t < FS_A or t >= FS_B:
        bg = pl * VIG * np.array([1.0, 0.975, 0.94], np.float32) * 0.93   # warmer, a little darker room: white text reads, he pops
        world = bg * (1 - mt) + pl * mt
        frame = camera_frame(world, i)
        if t < FS_A - 0.3: frozen = frame                            # he looks down at his notes just before the scene: keep an eye-contact frame
        elif t < FS_A and frozen is not None: frame = frozen
    else:
        frame = BG_BACK.copy()
        u = t - FS_A
        if u < 1.15 and frozen is not None:                              # the shot shrinks into a card, holds, then flies up
            s = 1 - 0.56 * eio(u / 0.45)
            fy = eio((u - 0.8) / 0.32)
            cyc = H / 2 + (0.25 * H - H / 2) * eio(u / 0.45) - 1.4 * H * fy * fy
            w, h = int(W * s), int(H * s)
            card = cv2.resize(frozen, (w, h), interpolation=cv2.INTER_AREA)
            r = int(RAD + (1 - s) * 40)
            mk = round_mask(w, h, r) if s < 0.995 else np.ones((h, w, 1), np.float32)
            if fy > 0.05:                                                # vertical motion blur while it flies away
                k = int(10 + 120 * fy); ker = np.zeros((k, 1), np.float32); ker[:] = 1 / k
                card = cv2.filter2D(card, -1, ker); mk = cv2.filter2D(mk[..., 0], -1, ker)[..., None]
            x0, y0 = int(W / 2 - w / 2), int(cyc - h / 2)
            sh = np.zeros((H, W), np.float32)                            # soft shadow
            ys, ye, xs, xe = max(y0 + 30, 0), min(y0 + 30 + h, H), max(x0, 0), min(x0 + w, W)
            if ye > ys: sh[ys:ye, xs:xe] = 0.28 * (1 - fy)
            sh = cv2.GaussianBlur(sh, (0, 0), 30)[..., None]
            frame = frame * (1 - sh)
            ys, ye = max(y0, 0), min(y0 + h, H)
            if ye > ys:
                cs = card[ys - y0:ye - y0, xs - x0:xe - x0]; ms = mk[ys - y0:ye - y0, xs - x0:xe - x0]
                frame[ys:ye, xs:xe] = frame[ys:ye, xs:xe] * (1 - ms) + cs * ms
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
