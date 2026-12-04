import sys, json, subprocess, numpy as np, cv2
WORK, RMX = sys.argv[1], sys.argv[2]; fr = [int(x) for x in sys.argv[3].split(",")]
W, H = 1080, 1920
c = json.load(open(f"{WORK}/camera10.json")); out = []
for i in fr:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{WORK}/plate.mp4", "-vf", f"select=eq(n\\,{i})", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    pl = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
    z, x, y = c["z"][i], c["cx"][i], c["cy"][i]
    f = cv2.warpAffine(pl, np.float32([[z, 0, W/2 - x*z], [0, z, H/2 - y*z]]), (W, H), flags=cv2.INTER_CUBIC) if z > 1.01 else pl
    im = cv2.imread(f"{RMX}/out/c_{i}.png", cv2.IMREAD_UNCHANGED)
    if im is not None:
        a = im[..., 3:4] / 255; f = f * (1 - a) + im[..., 2::-1] * a
    out.append(cv2.resize(f, (360, 640)))
cv2.imwrite(f"{WORK}/v10_prev.jpg", np.clip(np.hstack(out), 0, 255)[..., ::-1].astype(np.uint8))
