"""composite Remotion test stills over the real frame: python3 rmx_preview.py WORK RMX f1 f2 ..."""
import sys, os, subprocess
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); RMX = os.path.abspath(sys.argv[2]); frames = [int(x) for x in sys.argv[3:]]
sys.argv = sys.argv[:2] + ["x"]
_s = open(os.path.join(HERE, "vana_s4.py")).read(); exec(compile(_s[:_s.rindex('if __name__ == "__main__":')], "vana_s4.py", "exec"))
outs = []
for f in frames:
    t = f / FPS; p = piece_at(t); st = p["s"] + (t - p["o"]) * SPEED
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", os.path.join(WORK, "source.mp4"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    src = np.frombuffer(raw[:SW * SH * 3], np.uint8).reshape(SH, SW, 3)
    if any(a <= t < b for a, b in FS):
        im = fs_frame.__wrapped__(src, t) if hasattr(fs_frame, "__wrapped__") else None
        bg, pr = base_layers(src, t); bg.alpha_composite(pr)
        from PIL import ImageFilter
        im = bg.filter(ImageFilter.GaussianBlur(28)); a = np.asarray(im).astype(np.float32) * 0.4 + np.array(CREAM + (255,), np.float32) * 0.6
        im = Image.fromarray(a.astype(np.uint8)); pr = None
    else:
        im, pr = base_layers(src, t)
    im.alpha_composite(Image.open(os.path.join(RMX, "out", f"back_{f}.png")).convert("RGBA"))
    if pr is not None: im.alpha_composite(pr)
    im.alpha_composite(Image.open(os.path.join(RMX, "out", f"front_{f}.png")).convert("RGBA"))
    outs.append(im.convert("RGB").resize((240, 427)))
sheet = Image.new("RGB", (240 * min(len(outs), 8), 427 * ((len(outs) + 7) // 8)))
for i, o in enumerate(outs): sheet.paste(o, ((i % 8) * 240, (i // 8) * 427))
sheet.save(os.path.join(WORK, "rmx_prev.jpg")); print("ok")
