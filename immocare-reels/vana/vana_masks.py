"""person masks for every OUTPUT frame of the edit (pieces from vana_pieces.json).  python3 vana_masks.py WORK"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image
from rembg import remove, new_session
WORK = os.path.abspath(sys.argv[1]); SPEED = 1.12; FPS = 30
SW, SH, MW, MH = 1072, 1920, 360, 644
_pl = os.path.join(WORK, "vana_pieces_list.json")      # written by vana_edit.py (old vana_real.py wrote a list to vana_pieces.json)
pieces = json.load(open(_pl if os.path.exists(_pl) else os.path.join(WORK, "vana_pieces.json")))
sess = new_session("u2net_human_seg")
out = []
for p in pieces:
    n_p = int(round((p["o"] + (p["e"] - p["s"]) / SPEED) * FPS)) - int(round(p["o"] * FPS))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{p['s']:.3f}", "-i", os.path.join(WORK, "source.mp4"), "-t", f"{p['e'] - p['s'] + 0.1:.3f}",
                            "-vf", f"setpts=PTS/{SPEED},fps=30,scale={MW}:{MH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for k in range(n_p):
        b = dec.stdout.read(MW * MH * 3)
        if len(b) == MW * MH * 3:
            last = np.asarray(remove(Image.fromarray(np.frombuffer(b, np.uint8).reshape(MH, MW, 3)), session=sess, only_mask=True))
        out.append(last)
    dec.kill()
    print("masks", len(out), flush=True)
np.save(os.path.join(WORK, "out_masks.npy"), np.stack(out))
print("done", len(out))
