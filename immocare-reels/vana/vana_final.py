"""Final composite with the virtual camera.
python3 vana_final.py WORK RMX OUT.mp4
world = plate + back layer + person (plate x matte)  -> camera (zoom z, centre cx/cy)
front layer -> same camera with parallax (zf = 1 + (z-1)*par), so the text/cards move relative to the picture."""
import sys, os, json, subprocess
import numpy as np, cv2

WORK, RMX, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
W, H, FPS = 1080, 1920, 30
cam = json.load(open(os.path.join(WORK, "camera.json")))
Z, CX, CY, PAR = np.array(cam["z"]), np.array(cam["cx"]), np.array(cam["cy"]), cam["par"]
N = len(Z)

def reader(path, gray=False):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield a[..., 0] if gray else a

def png(L, i):
    im = cv2.imread(os.path.join(RMX, "out", f"seq_{L}", f"element-{i:04d}.png"), cv2.IMREAD_UNCHANGED)
    rgb = im[..., 2::-1].astype(np.float32); a = im[..., 3:4].astype(np.float32) / 255
    return rgb, a

def over(dst, rgb, a): return dst * (1 - a) + rgb * a

def M(z, cx, cy): return np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
plates, mattes = reader(os.path.join(WORK, "plate.mp4")), reader(os.path.join(WORK, "matte.mp4"), True)
for i in range(N):
    pl = next(plates).astype(np.float32); mt = next(mattes).astype(np.float32)[..., None] / 255
    brgb, ba = png("back", i)
    world = over(pl, brgb, ba)
    world = over(world, pl, mt)                                          # person back on top of the back layer
    z, cx, cy = Z[i], CX[i], CY[i]
    j = max(i - 1, 0); dz = abs(Z[i] - Z[j]) * 900 + abs(CX[i] - CX[j]) + abs(CY[i] - CY[j])
    ns = 1 if dz < 6 else (3 if dz < 18 else 5)                         # real motion blur on fast camera moves
    frame = sum(cv2.warpAffine(world, M(*(a * np.array([Z[i], CX[i], CY[i]]) + (1 - a) * np.array([Z[j], CX[j], CY[j]]))), (W, H), flags=cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_REFLECT) for a in np.linspace(0.5, 1, ns)) / ns
    frgb, fa = png("front", i)
    zf = 1 + (z - 1) * PAR
    mf = M(zf, W / 2 + (cx - W / 2) * PAR, H / 2 + (cy - H / 2) * PAR)
    f4 = cv2.warpAffine(np.dstack([frgb * fa, fa]), mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    frame = frame * (1 - f4[..., 3:4]) + f4[..., :3]                    # premultiplied, so edges stay clean
    enc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    if i % 200 == 0: print("frame", i, flush=True)
enc.stdin.close(); enc.wait()
print("final composite done:", N, "frames")
