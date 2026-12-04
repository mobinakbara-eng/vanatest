"""Virtual camera + face-safe placement.
python3 vana_cam.py WORK RMX        -> WORK/camera.json, updates RMX/public/data.json (x, y, smallY so nothing covers his face)
Camera: slow zoom/pan drift + a push-in on every keyword; the front layer (cards, small words) moves with parallax PAR."""
import sys, os, json, math
import numpy as np

WORK, RMX = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
W, H, FPS, PAR = 1080, 1920, 30, 0.35
D = json.load(open(os.path.join(RMX, "public", "data.json")))
N = D["frames"]; T = np.arange(N) / FPS
masks = np.load(os.path.join(WORK, "out_masks.npy"), mmap_mode="r")      # 360x644 per output frame
fs = [(f["a"], f["b"]) for f in D["fs"]]
in_fs = lambda t: any(a <= t < b for a, b in fs)
HOLD = 1.5                                                               # graphics come and go: never longer than this on screen
for m in D["moments"]:
    if m["type"] not in ("houses", "cross", "card40") and m["t1"] - m["t0"] > HOLD: m["t1"] = round(m["t0"] + HOLD, 3)

# ---------------------------------------------------------------- head box per frame (world coords)
heads = []
for i in range(N):
    if in_fs(T[i]): heads.append(None); continue
    m = np.asarray(masks[min(i, len(masks) - 1)]) > 128
    rows = np.where(m.sum(1) > 12)[0]
    if not len(rows): heads.append(None); continue
    y0 = rows[0]; band = m[y0:y0 + 40]
    xs = np.where(band.any(0))[0]
    hx = xs.mean() * W / 360; hy0 = y0 * H / 644
    heads.append((hx - 150, hy0 - 40, hx + 150, hy0 + 330))            # hair to chin, with margin

# ---------------------------------------------------------------- camera path
def bump(dt, rise=0.12, decay=0.75):
    if dt < 0: return 0.0
    return (1 - (1 - min(dt / rise, 1)) ** 3) if dt < rise else math.exp(-(dt - rise) / decay)

def side_of(m):
    x = m.get("x", 540)
    return -1 if x < 420 else (1 if x > 660 else 0)

FRONT_TYPES = {"tile", "calendar", "calc", "energy", "plan", "coins", "equity", "crossout", "bubble", "queue", "pill"}
z = np.zeros(N); cx = np.zeros(N); cy = np.zeros(N)
for i, t in enumerate(T):
    zz = 1.10 + 0.035 * math.sin(2 * math.pi * t / 6.5)
    for h in D["heads"]: zz += 0.11 * bump(t - h["bigT"])
    s = 0
    for m in D["moments"]:
        if m["type"] in FRONT_TYPES and m["t0"] <= t <= m["t1"]: s = side_of(m) or s
    z[i] = zz
    cx[i] = W / 2 + 60 * s + 25 * math.sin(2 * math.pi * t / 8.3)       # subject slides away from the card's side
    cy[i] = H / 2 - 30 + 22 * math.sin(2 * math.pi * t / 9.1 + 1)

def smooth(a, tau=0.22):                                                 # zero-phase exponential smoothing
    k = 1 - math.exp(-1 / (FPS * tau)); b = a.copy()
    for i in range(1, len(b)): b[i] = b[i - 1] + k * (b[i] - b[i - 1])
    for i in range(len(b) - 2, -1, -1): b[i] = b[i + 1] + k * (b[i] - b[i + 1])
    return b
z, cx, cy = smooth(z, 0.06), smooth(cx, 0.3), smooth(cy, 0.5)
cx = np.clip(cx, W / (2 * z), W - W / (2 * z)); cy = np.clip(cy, H / (2 * z), H - H / (2 * z))
json.dump(dict(z=z.round(5).tolist(), cx=cx.round(2).tolist(), cy=cy.round(2).tolist(), par=PAR), open(os.path.join(WORK, "camera.json"), "w"))

# ---------------------------------------------------------------- face-safe placement of front elements
def head_screen(i):
    hb = heads[i]
    if hb is None: return None
    x0, y0, x1, y1 = hb
    f = lambda x, y: ((x - cx[i]) * z[i] + W / 2, (y - cy[i]) * z[i] + H / 2)
    a, b = f(x0, y0), f(x1, y1)
    return (a[0], a[1], b[0], b[1])

def front_rect(i, x, y, w, h):
    zf = 1 + (z[i] - 1) * PAR; cxf = W / 2 + (cx[i] - W / 2) * PAR; cyf = H / 2 + (cy[i] - H / 2) * PAR
    X, Y = (x - cxf) * zf + W / 2, (y - cyf) * zf + H / 2
    hw, hh = w * zf / 2 + 18, h * zf / 2 + 22
    return (X - hw, Y - hh, X + hw, Y + hh)

def hits(r, hb): return hb is not None and not (r[2] < hb[0] or r[0] > hb[2] or r[3] < hb[1] or r[1] > hb[3])

def safe_pos(x, y, w, h, t0, t1):
    fr = [i for i in range(N) if t0 - 0.05 <= T[i] <= t1 + 0.2]
    def ok(px, py):
        if px - w / 2 < 6 or px + w / 2 > W - 6 or py - h / 2 < 60 or py + h / 2 > H - 60: return False
        return not any(hits(front_rect(i, px, py, w, h), head_screen(i)) for i in fr)
    if ok(x, y): return x, y
    dirx = -1 if x < W / 2 else 1
    cands = []
    for dx in range(0, 700, 20):
        for dy in range(0, 900, 30):
            for sy in (-1, 1):
                for sx in ((dirx,) if x != W / 2 else (-1, 1)):
                    cands.append((dx + dy * 0.8, x + sx * dx, y + sy * dy))
    for _, px, py in sorted(cands):
        if ok(px, py): return px, py
    return x, y

DEF = {"calendar": (260, 480), "queue": (W - 240, 440), "calc": (540, 440), "energy": (540, 380), "plan": (540, 470), "coins": (240, 540),
       "equity": (W - 230, 1000), "crossout": (W - 230, 1000), "bubble": (220, 1000), "pill": (540, 330)}
def size(m):
    lab = m.get("label") or ""
    base = {"tile": (300, 360 if lab else 300), "calendar": (300, 360), "queue": (300, 360), "calc": (780, 290), "energy": (650, 470), "plan": (620, 500),
            "coins": (330, 440), "equity": (300, 360), "crossout": (300, 360), "bubble": (300, 360), "pill": (420, 110)}[m["type"]]
    if m["type"] == "tile" and m.get("bare"): base = (300, 300)
    return max(base[0], 26 * len(lab) + 90), base[1]

moved = 0
for m in D["moments"]:
    if m["type"] not in FRONT_TYPES: continue
    x0, y0 = (m.get("x"), m.get("y")) if m["type"] == "tile" else DEF[m["type"]]
    if m["type"] == "pill": y0 = m.get("y", 330)
    w, h = size(m)
    x, y = safe_pos(x0, y0, w, h, m["t0"], m["t1"])
    if (x, y) != (x0, y0): moved += 1
    m["x"], m["y"] = round(x), round(y)

for hd in D["heads"]:                         # small words above the keyword: keep them clear of his face
    fr = [i for i in range(N) if hd["t0"] <= T[i] <= hd["t1"] + 0.2]
    sy = 280
    while sy > 70 and any(hits(front_rect(i, 540, sy + 35, 900, 80), head_screen(i)) for i in fr): sy -= 20
    hd["smallY"] = sy

json.dump(D, open(os.path.join(RMX, "public", "data.json"), "w"), ensure_ascii=False, indent=1)
print("camera ok; zoom", round(z.min(), 3), "-", round(z.max(), 3), "| moved", moved, "front elements away from his face;",
      "small lines raised:", sum(1 for h in D["heads"] if h["smallY"] < 280))
