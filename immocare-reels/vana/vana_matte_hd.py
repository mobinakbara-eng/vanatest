"""Full-resolution person matte with Robust Video Matting (ONNX, temporal: clean hair/hand edges, no flicker).
python3 vana_matte_hd.py WORK MODEL.onnx [N]   -> WORK/matte_hd.mp4   (states reset at every jump cut)"""
import sys, os, json, subprocess, time
import numpy as np, onnxruntime as ort
WORK, MODEL = os.path.abspath(sys.argv[1]), sys.argv[2]
LIM = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
W, H, FPS = 1080, 1920, 30
D = json.load(open(os.path.join(WORK, "v10_words.json")))
cuts = {int(round(p["o"] * FPS)) for p in D["pieces"]}
so = ort.SessionOptions(); so.intra_op_num_threads = 4
s = ort.InferenceSession(MODEL, so, providers=["CPUExecutionProvider"])
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", os.path.join(WORK, "plate.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv420p", os.path.join(WORK, "matte_hd.mp4")], stdin=subprocess.PIPE)
z = np.zeros((1, 1, 1, 1), np.float32); rec = [z] * 4; ds = np.array([0.375], np.float32)
i = 0; t0 = time.time()
while i < LIM:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in cuts: rec = [z] * 4                                        # new piece: forget the previous shot
    src = (np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255).transpose(2, 0, 1)[None]
    fgr, pha, *rec = s.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ds})
    enc.stdin.write((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8).tobytes())
    i += 1
    if i % 100 == 0: print("frame", i, round((time.time() - t0) / i, 2), "s/f", flush=True)
enc.stdin.close(); enc.wait(); dec.kill()
print("matte_hd done", i)
