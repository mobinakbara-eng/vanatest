"""v10 (reference 2 style): shot-based virtual camera (close / medium alternating, fast blurred zoom between, slow push-in)
+ word-by-word kinetic caption lines placed on his chest, never on the face.
python3 vana_v10.py WORK RMX [CONFIG.py]     (CONFIG = vana/videos/<video>.py: LINES, NICE, SPECIAL, EMO, LOT, FLASH_LINES, FRAMES;
without it the values below for the first video "Leerstand Berlin" are used)   (needs WORK/v10_words.json from v10_dump.py, WORK/out_masks.npy)
-> WORK/camera10.json, RMX/public/caps.json"""
import sys, os, json, math
import numpy as np

WORK, RMX = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
W, H, FPS = 1080, 1920, 30
D = json.load(open(os.path.join(WORK, "v10_words.json")))
TOTAL = D["total"]; N = int(round(TOTAL * FPS)); T = np.arange(N) / FPS
FS = [(f["a"], f["b"]) for f in D["fs"]]
FS_A, FS_B = (FS[0][0], FS[-1][1]) if FS else (TOTAL + 60, TOTAL + 60)   # no full-screen scene: put it after the end
CFG = {}
if len(sys.argv) > 3: exec(compile(open(sys.argv[3]).read(), sys.argv[3], "exec"), CFG)
toks = [w for ph in D["phrases"] for w in ph]

# ---------------------------------------------------------------- caption lines (hand-made breaks by meaning)
# (first token, last token, key token(s) merged into one, kind of key)
LINES = [(0, 2, (2,)), (3, 6, (4,)), (7, 9, (9,)), (10, 13, (10, 11, 12)), (14, 17, (16,)), (18, 19, (19,)), (20, 23, ()),
         (24, 27, ()), (28, 30, (29,)), (31, 35, (34,)), (36, 40, (38, 39)),
         (56, 59, (59,)), (60, 62, ()), (63, 67, (67,)), (68, 70, (68, 69)), (71, 73, (73,)), (74, 77, (77,)), (78, 82, ()),
         (83, 86, (86,)), (87, 88, (88,)), (89, 91, (91,)), (92, 94, (94,)), (95, 98, (98,)), (99, 101, (100, 101)),
         (102, 105, ()), (106, 107, (106, 107)), (108, 111, (110, 111)), (112, 112, (112,)), (113, 116, (115,)), (117, 119, (119,)),
         (120, 122, (122,)), (123, 126, (126,)), (127, 130, (130,)), (131, 134, ()), (135, 137, (137,)), (138, 138, (138,))]
NICE = CFG.get("NICE") or {"60m²": "60 m²", "240.000": "240.000 €", "60.000": "60.000 €", "VANA": "VANA"}
LINES = CFG.get("LINES", LINES)

def join_key(ids):
    ws = [toks[i]["w"] for i in ids]
    if len(ws) == 3 and ws[1] == "bis": return f"{ws[0]}–{ws[2]}"          # 3 bis 6 -> 3–6
    s = " ".join(ws)
    return s.replace(" %", " %").replace("leer stehenden", "leerstehenden")

lines = []
for li, (a, b, key) in enumerate(LINES):
    words = []
    i = a
    while i <= b:
        if key and i == key[0]:
            txt = NICE.get(join_key(key), join_key(key))
            words.append(dict(w=txt, t=toks[i]["t"], key=True, num=any(c in "0123456789" for c in txt))); i = key[-1] + 1
        else:
            words.append(dict(w=toks[i]["w"], t=toks[i]["t"], key=False)); i += 1
    lines.append(dict(words=words, t0=words[0]["t"] - 0.06))
for li, ln in enumerate(lines):
    nxt = lines[li + 1]["t0"] if li + 1 < len(lines) else TOTAL + 0.5
    if ln["t0"] < FS_A < nxt: nxt = FS_A - 0.17                      # caption fully gone before the full-screen scene
    ln["t1"] = nxt
    kinds = ["box", "glow", "serif", "box", "glow"]
    for w in ln["words"]:
        if w["key"]: w["kind"] = "serif" if w.get("num") else kinds[li % 5 if li % 5 != 2 else 3]
    ln["align"] = ["center", "left", "center", "right"][li % 4]
    ln["streak"] = li % 3 == 1
for _li, _sp in CFG.get("SPECIAL", {3: "months"}).items(): lines[_li]["special"] = _sp                                         # "3–6 Monate": custom month-track motion instead of the caption

if "LEDGER" in CFG:                                                     # live calculation card instead of several number captions
    _L = CFG["LEDGER"]; _a, _b = _L["first"], _L["last"]
    lines[_a]["special"] = "ledger"; lines[_a]["t1"] = lines[_b]["t1"]
    lines[_a]["rows"] = [dict(t=toks[i]["t"], l=l, v=v, tone=tn) for i, l, v, tn in _L["rows"]]
    for _k in range(_a + 1, _b + 1): lines[_k]["special"] = "skip"

# ---------------------------------------------------------------- head per frame (world coords)
masks = np.load(os.path.join(WORK, "out_masks.npy"), mmap_mode="r")
hx = np.zeros(N); hy = np.zeros(N)
for i in range(N):
    m = np.asarray(masks[min(i, len(masks) - 1)]) > 128
    rows = np.where(m.sum(1) > 12)[0]
    if not len(rows): hx[i], hy[i] = hx[i - 1], hy[i - 1]; continue
    y0 = rows[0]; hx[i] = np.where(m[y0:y0 + 40].any(0))[0].mean() * W / 360; hy[i] = y0 * H / 644

# ---------------------------------------------------------------- shots
# punch-in rule (EDITOR_PLAYBOOK 3 (R)): every shot change x1.15-1.35 INCLUDING the slow push-in drift (~6 % per shot).
# v17 had 2.00 -> 2.25 (x1.06 after drift); now both closes ~2.4 (z values must differ: top/dx are looked up by z)
FRAMES = CFG.get("FRAMES", [("medium", 1.90, 0.14, 0), ("close", 2.40, 0.13, 0), ("medium", 1.95, 0.14, -30), ("close", 2.39, 0.12, 25)])
cuts = [0.0]
for ln in lines:
    t = ln["t0"]
    if FS_A - 0.3 < t < FS_B + 0.3: continue
    if t - cuts[-1] >= 1.7: cuts.append(t)
if FS: cuts.append(FS_A); cuts.append(FS_B)
cuts = sorted(set(cuts))
shots = []
k = 0
for j, c in enumerate(cuts):
    e = cuts[j + 1] if j + 1 < len(cuts) else TOTAL
    if FS_A <= c < FS_B: continue
    name, z, top, dx = FRAMES[k % len(FRAMES)]; k += 1
    fr = (T >= c) & (T < e)
    x, y = float(np.median(hx[fr])), float(np.median(hy[fr]))
    cx = x + dx / z; cy = y - (top * H - H / 2) / z
    shots.append(dict(a=c, b=e, z=z, cx=cx, cy=cy, kind=name))

# head followed frame by frame (smoothed), so the head stays at the same screen height even when he leans in or stands up
def _sm(a, tau):
    k = 1 - math.exp(-1 / (FPS * tau)); b = a.copy()
    for i in range(1, len(b)): b[i] = b[i - 1] + k * (b[i] - b[i - 1])
    for i in range(len(b) - 2, -1, -1): b[i] = b[i + 1] + k * (b[i] - b[i + 1])
    return b
SHX, SHY = hx.copy(), hy.copy()                                       # smooth inside each jump-cut piece only: never across a cut
_b = sorted(set([0] + [int(round(p["o"] * FPS)) for p in D["pieces"]] + [N]))
for a_, b_ in zip(_b[:-1], _b[1:]):
    if b_ - a_ > 1: SHX[a_:b_] = _sm(hx[a_:b_], 0.6); SHY[a_:b_] = _sm(hy[a_:b_], 0.3)
for s_ in shots: s_["top"] = next(f[2] for f in FRAMES if f[1] == s_["z"]); s_["dx"] = next(f[3] for f in FRAMES if f[1] == s_["z"])
def shot_cam(s, t):
    i = min(int(round(t * FPS)), N - 1)
    u = max(t - s["a"], 0); zz = s["z"] * (1 + 0.028 * u)              # slow push-in inside every shot
    return zz, SHX[i] + s["dx"] / zz, SHY[i] - (s["top"] * H - H / 2) / zz
z = np.ones(N); cx = np.full(N, W / 2); cy = np.full(N, H / 2)
TR = 0.20                                                                # fast eased zoom between shots (blurred in the compositor)
ez = lambda p: 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2
for i, t in enumerate(T):
    if FS_A <= t < FS_B: continue
    cur = next((s for s in shots if s["a"] <= t < s["b"]), shots[-1])
    zc, xc, yc = shot_cam(cur, t)
    j = shots.index(cur)
    if j > 0 and 0 <= t - cur["a"] < TR and shots[j - 1]["b"] == cur["a"] and cur["a"] != FS_B:
        p = ez((t - cur["a"]) / TR + 0.0)
        zp, xp, yp = shot_cam(shots[j - 1], t)
        zc, xc, yc = zp + (zc - zp) * p, xp + (xc - xp) * p, yp + (yc - yp) * p
    z[i], cx[i], cy[i] = zc, xc, yc
cx = np.clip(cx, W / (2 * z), W - W / (2 * z)); cy = np.clip(cy, H / (2 * z), H - H / (2 * z))
flash = sorted(([FS_B] if FS else []) + [lines[i]["t0"] for i in CFG.get("FLASH_LINES", (7, 15, 32))])
json.dump(dict(z=z.round(5).tolist(), cx=cx.round(2).tolist(), cy=cy.round(2).tolist(), fs=[FS_A, FS_B], flash=flash,
               cuts=[s["a"] for s in shots]), open(os.path.join(WORK, "camera10.json"), "w"))

# ---------------------------------------------------------------- caption y: below his chin for the whole line
for ln in lines:
    fr = [i for i in range(N) if ln["t0"] <= T[i] < min(ln["t1"], TOTAL)]
    chin = max((hy[i] + 200 - cy[i]) * z[i] + H / 2 for i in fr) if fr else 900
    ln["y"] = int(min(max(chin + 330, 980), 1420))          # low, around his hands, never on the face

EMO = CFG.get("EMO") or [(2, "photos/berlin.jpg", 1), (34, "photos/umbau.jpg", -1), (86, "photos/key.jpg", 1), (126, "photos/saniert.jpg", -1)]   # (token index, photo, side) real Pexels photos, credits in assets/SOURCES.md
emoji = [dict(img=e, t=toks[i]["t"] - 0.04, side=sd) for i, e, sd in EMO]
# brand-recoloured LottieFiles animations on a cream tile: (caption line, animation, side, playback rate, hold-at frame)
LOT = CFG.get("LOT") if "LOT" in CFG else [(8, "calc", 1, 2.0, None), (14, "pct", 1, 4.6, 100), (28, "grow", -1, 1.6, None)]
lot = [dict(a=a, t=lines[l]["t0"] + 0.02, d=max(1.0, min(1.6, lines[l]["t1"] - lines[l]["t0"] + 0.25)), side=sd, rate=r, hold=h) for l, a, sd, r, h in LOT]
json.dump(dict(fps=FPS, frames=N, total=TOTAL, lines=lines, fs=D["fs"], fsKind=CFG.get("FS_KIND", "leerstand"), fsT=CFG.get("FS_T", {}), fsA=FS_A, fsB=FS_B, flash=flash, emoji=emoji, lot=lot),
          open(os.path.join(RMX, "public", "caps.json"), "w"), ensure_ascii=False, indent=1)
print(len(lines), "lines,", len(shots), "shots, zoom", round(z.min(), 2), "-", round(z.max(), 2))
for ln in lines[:8]: print(round(ln["t0"], 2), ln["y"], " | ".join(w["w"] + ("*" if w["key"] else "") for w in ln["words"]))
