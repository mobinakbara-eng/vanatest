"""Remotion pipeline, step 1: the clean video plate + person matte + timing data for the motion layers.
python3 vana_plate.py WORK RMX_DIR      -> WORK/plate.mp4, WORK/matte.mp4, RMX_DIR/public/data.json"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
RMX = os.path.abspath(sys.argv[2]); sys.argv = sys.argv[:2] + ["x"]
_s = open(os.path.join(HERE, "vana_s4.py")).read()
exec(compile(_s[:_s.rindex('if __name__ == "__main__":')], "vana_s4.py", "exec"))

R = lambda ri: span_of([ri])
N = int(round(TOTAL * FPS))

def data():
    heads = []
    for h in HEADS:
        w, ts = h["big"]
        heads.append(dict(t0=h["t0"], t1=h["t1"], big=w, bigT=ts, small=h["small"], kind="logo" if w.upper().startswith("VANA") else
                          ("num" if any(c.isdigit() for c in w) else "word"), n=h["n"]))
    m = []
    add = lambda **k: m.append(k)
    add(type="houses", t0=wt(0, "40") + 0.1, t1=R(0)[1])
    add(type="calendar", t0=wt(1, "3") - 0.15, t1=wt(1, "suchen", key="e") + 0.1, label="3–6 Monate")
    add(type="cross", icon="search", t0=wt(1, "wohnung") - 0.1, t1=wt(1, "wohnung") + 1.3, y=820)
    add(type="queue", t0=wt(1, "riesen") - 0.15, t1=R(1)[1] + 0.1, label="Riesenschlange")
    add(type="tile", icon="lightbulb", t0=R(2)[0], t1=wt(2, "rechnen") - 0.1, x=540, y=430, bare=True, glow=True)
    add(type="calc", t0=wt(2, "rechnen") - 0.05, t1=wt(2, "was") - 0.05)
    add(type="tile", icon="hammer", t0=wt(2, "umb"), t1=R(2)[1], x=200, y=980, label="Umbau")
    add(type="tile", icon="circle-help", t0=wt(2, "umb") + 0.15, t1=R(2)[1], x=880, y=980, bare=True)
    add(type="energy", t0=R(5)[0], t1=wt(5, "kriegen") - 0.05)
    add(type="tile", icon="leaf", t0=wt(5, "kriegen") - 0.05, t1=R(5)[1] + 0.05, x=540, y=430, label="KfW-Förderung")
    add(type="card40", t0=R(6)[0], t1=R(6)[1] + 0.6)
    add(type="pill", text="BEISPIEL", t0=wt(7, "beispiel") - 0.05, t1=wt(7, "nehmen") - 0.05, y=330)
    add(type="tile", icon="landmark", t0=wt(7, "bank") - 0.15, t1=R(7)[1], x=540, y=440, label="Bankkredit")
    add(type="plan", t0=wt(8, "wohnung") - 0.1, t1=R(8)[1], t60=wt(8, "60"))
    add(type="tile", icon="key-round", t0=wt(9, "kauf") - 0.1, t1=R(9)[1], x=210, y=1000, label="Kaufpreis")
    add(type="tile", icon="hammer", t0=wt(9, "sanierung") - 0.05, t1=R(9)[1], x=870, y=1000, label="+60.000 €", accent=True)
    add(type="coins", t0=wt(10, "miete") - 0.1, t1=R(10)[1], label="+950 € Miete")
    add(type="tile", icon="landmark", t0=R(11)[0] + 0.05, t1=R(11)[1], x=860, y=520, label="−1.150 € Kredit", accent="blue")
    add(type="equity", t0=wt(12, "350") - 0.1, tf=wt(12, "tilgung") - 0.1, t1=R(12)[1] + 0.1, label="dein Vermögen")
    add(type="crossout", t0=wt(13, "miete") - 0.1, t1=wt(13, "einkauf") - 0.2, label="Miete")
    add(type="tile", icon="key-round", t0=wt(13, "einkauf") - 0.1, t1=R(13)[1], x=200, y=1000, label="Einkauf", check=True)
    add(type="tile", icon="hammer", t0=wt(13, "sanierung") - 0.1, t1=R(13)[1], x=880, y=1000, label="Sanierung", check=True)
    add(type="bubble", t0=wt(15, "kommentare") - 0.15, t1=TOTAL + 1)
    fs = [dict(kind="bank", a=FS[0][0], b=FS[0][1], tg=wt(3, "gerade")), dict(kind="kfw", a=FS[1][0], b=FS[1][1], tb=wt(4, "150"), tw=wt(4, "wohnung"))]
    return dict(fps=FPS, frames=N, total=TOTAL, heads=heads, moments=m, fs=fs)

if __name__ == "__main__":
    os.makedirs(os.path.join(RMX, "public"), exist_ok=True)
    D = data()
    json.dump(D, open(os.path.join(RMX, "public", "data.json"), "w"), ensure_ascii=False, indent=1)
    print("data.json written:", len(D["heads"]), "heads,", len(D["moments"]), "moments,", N, "frames")
    if "--data-only" in sys.argv[3:] or (len(sys.argv) > 3 and sys.argv[3] == "--data-only"): sys.exit()
    enc = lambda path, extra: subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                                 "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p"] + extra + [path], stdin=subprocess.PIPE)
    ep, em = enc(os.path.join(WORK, "plate.mp4"), []), enc(os.path.join(WORK, "matte.mp4"), [])
    i = 0
    for p in PIECES:
        n_p = int(round((p["o"] + dur(p)) * FPS)) - int(round(p["o"] * FPS))
        gen = frames_for_piece(p); last = None
        for k in range(n_p):
            fr = next(gen, None); last = fr if fr is not None else last
            t = (int(round(p["o"] * FPS)) + k) / FPS
            if any(a <= t < b for a, b in FS):
                bg, pr = base_layers(last, t); bg.alpha_composite(pr)
                im = bg.filter(ImageFilter.GaussianBlur(28))
                a = np.asarray(im).astype(np.float32) * 0.4 + np.array(CREAM + (255,), np.float32) * 0.6
                plate = a[..., :3].astype(np.uint8); matte = np.zeros((H, W), np.uint8)
            else:
                bg, pr = base_layers(last, t)
                matte = np.asarray(pr.getchannel("A")); bg.alpha_composite(pr)
                plate = np.asarray(bg.convert("RGB"))
            ep.stdin.write(plate.tobytes()); em.stdin.write(np.repeat(matte[..., None], 3, 2).tobytes())
            i += 1
        print("frame", i, flush=True)
    for e in (ep, em): e.stdin.close(); e.wait()
    print("plate + matte done")
