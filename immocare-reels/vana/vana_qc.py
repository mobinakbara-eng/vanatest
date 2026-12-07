"""VANA reel quality gates. Run the gate for a step right after that step, read the report AND look at the contact sheet
it writes, fix every FAIL before going on. WARN = look at it on the sheet and decide.

python3 vana_qc.py source  WORK                 after prepare (download, transcript)
python3 vana_qc.py edit    WORK                 after vana_real.py + v10_dump.py (cuts, takes, false starts)
python3 vana_qc.py voice   WORK MIX.wav         after vana_real_audio.py (voice quality, loudness)
python3 vana_qc.py matte   WORK                 after vana_matte_hd.py
python3 vana_qc.py camera  WORK                 after vana_v10.py (framing, head position, zoom limit)
python3 vana_qc.py layers  WORK RMX             after the Remotion caps + emoji renders (text on face, cut-off numbers, safe zone)
python3 vana_qc.py sfx     WORK RMX             after vana_events.py + audio (SFX on the right moments)
python3 vana_qc.py grade   WORK VIDEO.mp4       after vana_final10.py (light / colour / skin)
python3 vana_qc.py pacing  WORK RMX             after the layers (visual change every 2 s, hook, numbers on screen, punch-ins, holds)
python3 vana_qc.py export  MIX.wav FILE...      after export25.sh (size < 25 MB, 4K + 1080p, duration, audio)
Every gate prints PASS / WARN / FAIL lines and ends with RESULT; sheets go to WORK/qc/<gate>.jpg."""
import sys, os, json, subprocess, re
import numpy as np, cv2
from fractions import Fraction
rate = lambda s: float(Fraction(s)) if s and s != "0/0" else 0.0   # ffprobe "30000/1001" -> 29.97 (no eval)

W, H, FPS = 1080, 1920, 30
GATE = sys.argv[1]
res = {"FAIL": 0, "WARN": 0}

def say(level, msg):
    if level in res: res[level] += 1
    print(f"[{level}] {msg}")

def end():
    r = "FAIL" if res["FAIL"] else ("WARN" if res["WARN"] else "PASS")
    print(f"RESULT {GATE}: {r}  ({res['FAIL']} fail, {res['WARN']} warn)")
    sys.exit(1 if res["FAIL"] else 0)

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], capture_output=True, text=True).stdout
    return json.loads(out or "{}")

def frame_at(path, t, w=W, h=H):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).copy() if len(raw) == w * h * 3 else np.zeros((h, w, 3), np.uint8)

def frames(path, gray=False):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray" if gray else "bgr24", "-"], stdout=subprocess.PIPE)
    n = W * H * (1 if gray else 3)
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        yield np.frombuffer(b, np.uint8).reshape((H, W) if gray else (H, W, 3))

def sheet(name, tiles, labels, work, cols=6, tw=270):
    os.makedirs(os.path.join(work, "qc"), exist_ok=True)
    th = int(tw * H / W); out = []
    for im, lb in zip(tiles, labels):
        t = cv2.resize(im, (tw, th)); cv2.rectangle(t, (0, 0), (tw, 26), (0, 0, 0), -1)
        cv2.putText(t, str(lb)[:34], (5, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA); out.append(t)
    while len(out) % cols: out.append(np.zeros((th, tw, 3), np.uint8))
    img = np.vstack([np.hstack(out[i:i + cols]) for i in range(0, len(out), cols)])
    p = os.path.join(work, "qc", f"{name}.jpg"); cv2.imwrite(p, img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(f"SHEET {p}  <- open it with Read and look before going on")

def lufs(path):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); LRA = float(re.findall(r"LRA:\s+([\d.]+) LU", e)[-1])
    TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    return I, LRA, TP

def load_mono(path, sr=48000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def heads(work, n):
    """head top (x, y) per output frame in world coords, from the 360x644 person masks"""
    m = np.load(os.path.join(work, "out_masks.npy"), mmap_mode="r")
    hx, hy = np.zeros(n), np.zeros(n)
    for i in range(n):
        a = np.asarray(m[min(i, len(m) - 1)]) > 128; rows = np.where(a.sum(1) > 12)[0]
        if not len(rows): hx[i], hy[i] = (hx[i - 1], hy[i - 1]) if i else (W / 2, H / 3); continue
        y0 = rows[0]; hx[i] = np.where(a[y0:y0 + 40].any(0))[0].mean() * W / 360; hy[i] = y0 * H / 644
    return hx, hy

def face_box_screen(hx, hy, cam, i):
    """face (hair to chin, +-150 px) in screen pixels for frame i"""
    z, cx, cy = cam["z"][i], cam["cx"][i], cam["cy"][i]
    f = lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)
    (x0, y0), (x1, y1) = f(hx - 150, hy - 30), f(hx + 150, hy + 230)
    return x0, y0, x1, y1

def in_fs(t, cam): return cam["fs"][0] <= t < cam["fs"][1]

# =====================================================================================================================
if GATE == "source":
    WORK = sys.argv[2]; src = os.path.join(WORK, "source.mp4")
    pr = probe(src); v = next((s for s in pr.get("streams", []) if s["codec_type"] == "video"), None)
    if not v: say("FAIL", "no video stream in source.mp4 (Drive link not public? file is HTML?)"); end()
    w, h = int(v["width"]), int(v["height"]); rot = int((v.get("side_data_list") or [{}])[0].get("rotation", 0) or 0)
    if abs(rot) == 90: w, h = h, w
    fps = rate(v["avg_frame_rate"]); dur = float(pr["format"]["duration"])
    print(f"source {w}x{h} {fps:.2f} fps {dur:.1f} s codec {v['codec_name']}")
    say("PASS" if h > w else "WARN", "vertical" if h > w else "source is horizontal: crop a 9:16 window")
    say("PASS" if min(w, h) >= 1080 else "WARN", f"short side {min(w, h)} px" + ("" if min(w, h) >= 1080 else " (< 1080: close-ups get soft, keep zoom <= 2.6 and sharpen)"))
    if not any(s["codec_type"] == "audio" for s in pr["streams"]): say("FAIL", "no audio stream")
    wp = os.path.join(WORK, "words.json")
    if os.path.exists(wp):
        words = json.load(open(wp)); ws = words if isinstance(words, list) else words.get("words", [])
        say("PASS" if len(ws) > 20 else "FAIL", f"{len(ws)} transcribed words")
    else: say("FAIL", "words.json missing: run the transcript step")
    a = load_mono(src, 16000)
    if len(a):
        pk = 20 * np.log10(np.max(np.abs(a)) + 1e-9); clip = np.mean(np.abs(a) > 0.99) * 100
        say("WARN" if clip > 0.05 else "PASS", f"recording peak {pk:.1f} dBFS, clipped samples {clip:.3f} %")
    sheet("source", [frame_at(src, t, 540, 960) for t in np.linspace(1, max(dur - 1, 1), 6)], [f"{t:.0f}s" for t in np.linspace(1, max(dur - 1, 1), 6)], WORK)
    end()

# =====================================================================================================================
if GATE == "edit":
    WORK = sys.argv[2]; D = json.load(open(os.path.join(WORK, "v10_words.json")))
    toks = [w for ph in D["phrases"] for w in ph]; low = [re.sub(r"[^\wäöüß%€]", "", w["w"].lower()) for w in toks]
    print(f"edit length {D['total']:.2f} s, {len(D['pieces'])} pieces, {len(toks)} words")
    say("PASS" if 15 <= D["total"] <= 75 else "WARN", f"duration {D['total']:.1f} s")
    for n in (3, 2, 1):                                           # repeated words / phrases = false starts the cut kept
        for i in range(len(low) - 2 * n + 1):
            a, b = low[i:i + n], low[i + n:i + 2 * n]
            if a == b and all(a) and not (n == 1 and a[0] in {"sehr", "ja", "nein"}):
                say("FAIL", f"repeat '{' '.join(a)}' at {toks[i]['t']:.2f}s (false start kept?) -> add a CUT in vana_real.py")
    for i in range(len(toks) - 1):
        d = toks[i + 1]["t"] - toks[i]["t"]
        if d > 1.1: say("WARN", f"{d:.2f}s between '{toks[i]['w']}' and '{toks[i + 1]['w']}' at {toks[i]['t']:.2f}s (pause, hidden filler or 'ähm'?)")
    for k, p in enumerate(D["pieces"]):
        if p["d"] < 0.15: say("WARN", f"piece {k} only {p['d']:.2f}s at {p['o']:.2f}s (choppy jump cut)")
    fill = {"äh", "ähm", "öhm", "hm", "also", "halt", "quasi", "sozusagen"}
    for i, w in enumerate(low):
        if w in fill and w not in ("also",): say("WARN", f"filler '{toks[i]['w']}' at {toks[i]['t']:.2f}s")
    print("TRANSCRIPT (read it: is every sentence complete, in the right order, without stumbles?)")
    for ph in D["phrases"]: print(f"  {ph[0]['t']:6.2f}  " + " ".join(w["w"] for w in ph))
    end()

# =====================================================================================================================
if GATE == "voice":
    WORK, MIX = sys.argv[2], sys.argv[3]
    I, LRA, TP = lufs(MIX)
    say("PASS" if -15 <= I <= -13 else "FAIL", f"mix loudness {I:.1f} LUFS (target -14)")
    say("PASS" if TP <= -0.5 else "FAIL", f"true peak {TP:.1f} dBFS (max -1)")
    vp = os.path.join(WORK, "voice_final.wav")
    if os.path.exists(vp):
        v = load_mono(vp); sr = 48000; hop = int(0.05 * sr)
        r = np.sqrt(np.convolve(v ** 2, np.ones(hop) / hop, mode="valid")[::hop] + 1e-12); rd = 20 * np.log10(r)
        sp = rd[rd > np.percentile(rd, 60)]; noise = np.percentile(rd, 3); speech = np.median(sp)
        say("PASS" if speech - noise >= 18 else ("WARN" if speech - noise >= 12 else "FAIL"), f"voice speech-vs-floor {speech - noise:.0f} dB (approved VANA v16 ~20; < 12 = noisy room, re-run ElevenLabs isolation)")
        ev = json.load(open(os.path.join(WORK, "vana_real_events.json"))); spd = ev.get("speed", 1.0); lv = []
        for p in ev["pieces"]:
            a, b = int(p["o"] * sr), int((p["o"] + (p["e"] - p["s"]) / spd) * sr); x = v[a:b]
            if len(x) > sr * 0.3: lv.append((p["o"], 20 * np.log10(np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9) if np.any(np.abs(x) > 0.01) else -90))
        vals = np.array([l for _, l in lv]); med = np.median(vals)
        for o, l in lv:
            if abs(l - med) > 4: say("WARN", f"piece at {o:.2f}s is {l - med:+.1f} dB vs the others (level jump between takes)")
        say("PASS" if np.ptp(vals) < 12 else "WARN", f"level spread between pieces {np.ptp(vals):.1f} dB")
        hi = v.copy(); X = np.abs(np.fft.rfft(hi[: sr * 20])); f = np.fft.rfftfreq(min(len(hi), sr * 20), 1 / sr)
        sib = X[(f > 5000) & (f < 9000)].mean() / (X[(f > 200) & (f < 3000)].mean() + 1e-9)
        say("PASS" if sib < 0.35 else "WARN", f"sibilance ratio {sib:.2f} (high = harsh 's', add a de-esser)")
        rum = X[(f > 20) & (f < 80)].mean() / (X[(f > 200) & (f < 3000)].mean() + 1e-9)
        say("PASS" if rum < 0.5 else "WARN", f"low rumble ratio {rum:.2f} (< 0.5; high = add a high-pass at 80-100 Hz)")
        mx = load_mono(MIX); n = min(len(mx), len(v))
        mus = mx[:n] - v[:n] * (np.dot(mx[:n], v[:n]) / (np.dot(v[:n], v[:n]) + 1e-9))
        mr = 20 * np.log10(np.sqrt(np.mean(mus ** 2)) + 1e-9) - 20 * np.log10(np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2)) + 1e-9)
        say("PASS" if -20 <= mr <= -6 else "FAIL", f"music+sfx bed {mr:.0f} dB vs the voice (approved v16 measures -9; above -6 = music too loud, below -20 = no energy)")
    else: say("WARN", "voice_final.wav missing: only the mix was checked")
    print("LISTEN CHECK: export a 10 s clip around the first cut and the loudest SFX and listen if the user can; otherwise trust the numbers.")
    end()

# =====================================================================================================================
if GATE == "matte":
    WORK = sys.argv[2]; mp = os.path.join(WORK, "matte_hd.mp4"); D = json.load(open(os.path.join(WORK, "v10_words.json")))
    cuts = {int(round(p["o"] * FPS)) for p in D["pieces"]}; fs = [(int(f["a"] * FPS), int(np.ceil(f["b"] * FPS)) + 1) for f in D["fs"]]
    cov, prev, jumps = [], None, []
    for i, m in enumerate(frames(mp, gray=True)):
        s = cv2.resize(m, (270, 480)).astype(np.float32) / 255; cov.append(s.mean())
        if prev is not None and i not in cuts and not any(a <= i < b for a, b in fs):
            d = np.abs(s - prev).mean()
            if d > 0.035: jumps.append((i, d))
        prev = s
    cov = np.array(cov); print(f"matte frames {len(cov)}, coverage median {np.median(cov) * 100:.1f} %")
    infs = lambda i: any(a <= i < b for a, b in fs)
    bad = [i for i, c in enumerate(cov) if c < 0.04 and not infs(i)]
    say("FAIL" if bad else "PASS", f"{len(bad)} frames where the person is (almost) missing" + (f": first at {bad[0] / FPS:.2f}s" if bad else ""))
    say("WARN" if len(jumps) > 5 else "PASS", f"{len(jumps)} flicker jumps inside pieces" + (f" e.g. {jumps[0][0] / FPS:.2f}s" if jumps else ""))
    ts = np.linspace(0.3, len(cov) / FPS - 0.3, 12); tiles = []
    for t in ts:
        pl = frame_at(os.path.join(WORK, "plate.mp4"), t); a = frame_at(mp, t)[..., :1].astype(np.float32) / 255
        tiles.append((pl * a + np.array([60, 160, 240], np.float32) * (1 - a)).astype(np.uint8))
    sheet("matte", tiles, [f"{t:.1f}s" for t in ts], WORK)
    print("LOOK: hair edge clean, hands and arms inside the matte, no holes in the shirt, no wall pieces kept")
    end()

# =====================================================================================================================
if GATE == "camera":
    WORK = sys.argv[2]; cam = json.load(open(os.path.join(WORK, "camera10.json"))); n = len(cam["z"])
    hx, hy = heads(WORK, n); badT, badX, cut = [], [], []
    for i in range(n):
        t = i / FPS
        if in_fs(t, cam): continue
        x0, y0, x1, y1 = face_box_screen(hx[i], hy[i], cam, i)
        if not (0.05 * H <= y0 <= 0.30 * H): badT.append((t, y0 / H))
        if not (0.15 * W <= (x0 + x1) / 2 <= 0.85 * W): badX.append((t, (x0 + x1) / 2 / W))
        if y0 < 0 or x0 < 0 or x1 > W: cut.append(t)
    zmax = max(cam["z"])
    say("PASS" if zmax <= 2.65 else "FAIL", f"max zoom {zmax:.2f} (source limit ~2.6 for a 1072 px wide source)")
    def runs(lst):
        out, start, last = [], None, None
        for t, *_ in lst:
            if start is None or t - last > 0.1: out.append([t, t]); start = t
            out[-1][1] = t; last = t
        return [r for r in out if r[1] - r[0] >= 0.25]
    for a, b in runs(badT): say("FAIL", f"head top outside 5-30 % of the height {a:.2f}-{b:.2f}s (too much wall or head cut) -> FRAMES top / zoom in vana_v10.py")
    for a, b in runs(badX): say("WARN", f"head off-centre {a:.2f}-{b:.2f}s")
    for a, b in runs([(t,) for t in cut]): say("FAIL", f"head cut by the frame edge {a:.2f}-{b:.2f}s")
    say("PASS" if not runs(badT) else "FAIL", "head height in every shot")
    ts = [s + 0.25 for s in cam["cuts"]][:18]; tiles = []
    for t in ts:
        i = min(int(t * FPS), n - 1); z, cx, cy = cam["z"][i], cam["cx"][i], cam["cy"][i]
        pl = frame_at(os.path.join(WORK, "plate.mp4"), t); M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
        f = cv2.warpAffine(pl, M, (W, H), borderMode=cv2.BORDER_REFLECT); x0, y0, x1, y1 = map(int, face_box_screen(hx[i], hy[i], cam, i))
        cv2.rectangle(f, (x0, y0), (x1, y1), (0, 0, 255), 4); cv2.line(f, (0, int(0.30 * H)), (W, int(0.30 * H)), (0, 255, 255), 2)
        tiles.append(f)
    sheet("camera", tiles, [f"shot {t:.1f}s z{cam['z'][min(int(t * FPS), n - 1)]:.2f}" for t in ts], WORK)
    print("LOOK: red = face box, yellow = 30 % line; head top just under the top edge, not floating mid-frame with empty wall")
    end()

# =====================================================================================================================
if GATE == "layers":
    WORK, RMX = sys.argv[2], sys.argv[3]; cam = json.load(open(os.path.join(WORK, "camera10.json"))); n = len(cam["z"])
    caps = json.load(open(os.path.join(RMX, "public", "caps.json"))); hx, hy = heads(WORK, n)
    png = lambda L, i: cv2.imread(os.path.join(RMX, "out", f"seq_{L}", f"element-{i:04d}.png"), cv2.IMREAD_UNCHANGED)
    if png("caps", 0) is None: say("FAIL", "no caps PNG sequence: render it first"); end()
    face_hits, edge, safe, emo_edge, side = [], [], [], [], []
    for i in range(0, n, 2):
        t = i / FPS; c = png("caps", i)
        if c is None: say("FAIL", f"missing caps frame {i}"); break
        a = c[..., 3] > 40
        if a.any():
            ys, xs = np.where(a); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max(), ys.max()
            # cut-off text touches the edge over a tall run of rows; the full-screen ribbon crosses the edge as a thin band (< 110 rows)
            touch = max(a[:, :8].any(1).sum(), a[:, -8:].any(1).sum(), a[:8].any(0).sum() * 0.6, a[-8:].any(0).sum() * 0.6)
            if touch > (110 if in_fs(t, cam) else 0): edge.append(t)
            if not in_fs(t, cam):
                x0, y0, x1, y1 = map(int, face_box_screen(hx[i], hy[i], cam, i))
                sub = a[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)]
                if sub.size and sub.mean() > 0.004: face_hits.append(t)
                if by1 > 1660 or (bx1 > 1010 and by1 > 1150): safe.append(t)   # IG caption bar / like-comment-share column
                if bx0 < 60 or bx1 > W - 60: side.append(t)                       # research: >= 60 px edge clearance (Meta 6 %)
        e = png("emoji", i) if os.path.isdir(os.path.join(RMX, "out", "seq_emoji")) else None
        if e is not None and (e[..., 3] > 40).any():
            ys, xs = np.where(e[..., 3] > 40)
            if xs.min() < 4 or xs.max() > W - 5 or ys.min() < 4: emo_edge.append(t)
    def spans(ts):
        out = []
        for t in ts:
            if out and t - out[-1][1] <= 0.1: out[-1][1] = t
            else: out.append([t, t])
        return out
    for a, b in spans(face_hits): say("FAIL", f"text on the face {a:.2f}-{b:.2f}s -> caption y (chin + 330) or line split in vana_v10.py")
    for a, b in spans(edge): say("FAIL", f"text / number cut by the frame edge {a:.2f}-{b:.2f}s -> smaller fontSize or shorter line")
    for a, b in [r for r in spans(safe) if r[1] - r[0] >= 0.2]: say("WARN", f"text in the Instagram UI zone (bottom caption / right buttons) {a:.2f}-{b:.2f}s")
    for a, b in spans(emo_edge): say("WARN", f"photo / Lottie card touches the frame edge {a:.2f}-{b:.2f}s")
    for a, b in [r for r in spans(side) if r[1] - r[0] >= 0.2]: say("WARN", f"caption closer than 60 px to the side edge {a:.2f}-{b:.2f}s (safe zone: sides 6 %)")
    say("PASS" if not face_hits else "FAIL", "captions never on the face")
    say("PASS" if not edge else "FAIL", "every word and number fully inside the frame")
    pl = os.path.join(WORK, "plate.mp4"); tiles, labels = [], []
    pick = [max(ln["t0"] + 0.1, ln["t1"] - 0.22) for ln in caps["lines"]] + [e["t"] + 0.5 for e in caps.get("emoji", [])] + [l["t"] + 0.5 for l in caps.get("lot", [])]
    for t in sorted(pick)[:42]:
        i = min(int(t * FPS), n - 1); z, cx, cy = cam["z"][i], cam["cx"][i], cam["cy"][i]
        f = cv2.warpAffine(frame_at(pl, t), np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        if in_fs(t, cam): f[:] = (234, 240, 242)
        for L in ("emoji", "caps"):
            p = png(L, i)
            if p is not None: al = p[..., 3:4].astype(np.float32) / 255; f = f * (1 - al) + p[..., :3] * al
        tiles.append(f.astype(np.uint8)); labels.append(f"{t:.1f}s")
    sheet("layers", tiles, labels, WORK)
    print("LOOK (the gate cannot judge taste): spelling of every caption, numbers formatted (240.000 €), key word style, photos fit the words")
    end()

# =====================================================================================================================
if GATE == "sfx":
    WORK, RMX = sys.argv[2], sys.argv[3]; ev = json.load(open(os.path.join(WORK, "vana_real_events.json")))
    cam = json.load(open(os.path.join(WORK, "camera10.json"))); caps = json.load(open(os.path.join(RMX, "public", "caps.json")))
    keys = [w["t"] for ln in caps["lines"] for w in ln["words"] if w["key"]]
    for c in cam["cuts"][1:]:
        if not any(abs((t + 0.05) - c) < 0.1 for t in ev["mg_in"]): say("FAIL", f"shot change at {c:.2f}s has no whoosh -> run vana_events.py")
    for k in keys:
        # vana_events.py thins ticks (>= 0.9 s apart, none next to a whoosh): only a key word with no SFX at all nearby is worth a look
        if not any(abs(t - k) < 0.9 for t in ev["ticks"] + [m + 0.05 for m in ev["mg_in"]]): say("WARN", f"key word at {k:.2f}s has no SFX within 0.9 s")
    allt = sorted([(t - 0.2, "whoosh") for t in ev["mg_in"]] + [(t, "tick") for t in ev["ticks"]] + [(t, "pop") for t in ev.get("pops", [])])
    for (a, na), (b, nb) in zip(allt, allt[1:]):
        if b - a < 0.08 and na == nb: say("WARN", f"two {na}s {b - a:.2f}s apart at {a:.2f}s (pile-up)")
    for t, nme in allt:
        if t < 0 or t > ev["total"]: say("FAIL", f"{nme} outside the video at {t:.2f}s")
    if ev.get("ding") and abs(ev["ding"] - ev["total"]) > 4: say("WARN", f"ding at {ev['ding']:.2f}s, video ends {ev['total']:.2f}s")
    say("PASS", f"{len(ev['mg_in'])} whooshes, {len(ev['ticks'])} ticks, {len(ev.get('pops', []))} pops checked against {len(cam['cuts'])} shots and {len(keys)} key words")
    end()

# =====================================================================================================================
if GATE == "grade":
    WORK, VID = sys.argv[2], sys.argv[3]; cam = json.load(open(os.path.join(WORK, "camera10.json"))); n = len(cam["z"])
    hx, hy = heads(WORK, n); dur = n / FPS; ts = np.linspace(0.5, dur - 0.5, 14); tiles, L, S, clipv = [], [], [], []
    for t in ts:
        f = frame_at(VID, t); i = min(int(t * FPS), n - 1); tiles.append(f)
        if in_fs(t, cam): continue
        x0, y0, x1, y1 = map(int, face_box_screen(hx[i], hy[i], cam, i)); yy0, yy1 = y0 + (y1 - y0) // 4, y0 + 3 * (y1 - y0) // 4
        face = f[max(yy0, 0):max(yy1, 1), max(x0 + 40, 0):max(x1 - 40, 1)]
        if face.size < 300: continue
        hsv = cv2.cvtColor(face, cv2.COLOR_BGR2HSV); lab = cv2.cvtColor(face, cv2.COLOR_BGR2LAB)
        L.append(lab[..., 0].mean() * 100 / 255); S.append(hsv[..., 1].mean() / 255 * 100)
        clipv.append(np.mean(f.max(2) >= 252) * 100)
    L, S = np.array(L), np.array(S)
    say("PASS" if 45 <= np.median(L) <= 75 else "FAIL", f"face brightness L* {np.median(L):.0f} (45-75 good; dark face = raise exposure, flat = add contrast)")
    say("PASS" if np.ptp(L) < 18 else "WARN", f"face brightness changes {np.ptp(L):.0f} L* between shots (> 18 = visible jump: match the takes)")
    say("PASS" if 18 <= np.median(S) <= 50 else "WARN", f"skin saturation {np.median(S):.0f} % (< 18 grey, > 50 orange)")
    say("PASS" if max(clipv) < 3 else "WARN", f"blown highlights max {max(clipv):.1f} % of the frame")
    # exposure match across cuts (research: same setup within +-3-5 IRE, ~ half a stop)
    def faceL(t):
        i = min(int(t * FPS), n - 1)
        if in_fs(t, cam): return None
        x0, y0, x1, y1 = map(int, face_box_screen(hx[i], hy[i], cam, i)); yy0, yy1 = y0 + (y1 - y0) // 4, y0 + 3 * (y1 - y0) // 4
        fc = frame_at(VID, t)[max(yy0, 0):max(yy1, 1), max(x0 + 40, 0):max(x1 - 40, 1)]
        return None if fc.size < 300 else cv2.cvtColor(fc, cv2.COLOR_BGR2LAB)[..., 0].mean() * 100 / 255
    jumps = []
    for c in cam["cuts"][1:]:
        a_, b_ = faceL(c - 0.3), faceL(c + 0.3)
        if a_ is not None and b_ is not None and abs(a_ - b_) > 8: jumps.append((c, b_ - a_))
    for c, d in jumps: say("WARN", f"face brightness jumps {d:+.0f} L* across the cut at {c:.2f}s (> 8 = visible; match the takes)")
    if not jumps: say("PASS", "face brightness matches across every cut (<= 8 L*)")
    # ghosting / smear: sharpness of every frame vs its neighbours; zoom frames (|dz|) may be soft by design, nothing else may
    Z = np.array(cam["z"]); sharp = []
    for g in frames(VID, gray=True):
        sm = cv2.resize(g, (270, 480)); sharp.append(cv2.Laplacian(sm, cv2.CV_32F).var())
    sharp = np.array(sharp[:n]); bad = []
    for i in range(len(sharp)):
        if in_fs(i / FPS, cam) or any(abs(Z[min(k, n - 1)] - Z[max(k - 1, 0)]) > 0.002 for k in range(i - 1, i + 2)): continue
        if any(-0.12 < i / FPS - fl < 0.26 for fl in cam.get("flash", [])): continue     # white flashes are blurred on purpose
        ref = np.median(sharp[max(0, i - 15):i + 16])
        if sharp[i] < 0.5 * ref: bad.append(i)
    runs_ = []
    for i in bad:
        if runs_ and i - runs_[-1][1] <= 2: runs_[-1][1] = i
        else: runs_.append([i, i])
    for a_, b_ in runs_: say("FAIL", f"smeared / ghosted frames {a_ / FPS:.2f}-{b_ / FPS:.2f}s (motion blur where the camera does not zoom: jump cut or pan) -> vana_final10.py camera_frame")
    say("PASS" if not runs_ else "FAIL", "no ghosting outside the zooms")
    for a_, b_ in runs_[:3]: tiles.append(frame_at(VID, (a_ + b_) / 2 / FPS)); ts = list(ts) + [(a_ + b_) / 2 / FPS]
    sheet("grade", tiles, [f"{t:.1f}s" for t in ts], WORK, cols=7)
    print("LOOK: skin natural (not orange, not grey), background a bit darker than him, white text readable, no colour jump between takes")
    end()

# =====================================================================================================================
if GATE == "pacing":
    # editor rules (EDITOR_PLAYBOOK.md): something on screen changes at least every ~2 s, the hook shows a graphic in the first second,
    # every spoken number is on screen
    WORK, RMX = sys.argv[2], sys.argv[3]
    cam = json.load(open(os.path.join(WORK, "camera10.json"))); caps = json.load(open(os.path.join(RMX, "public", "caps.json")))
    D = json.load(open(os.path.join(WORK, "v10_words.json"))); total = D["total"]
    ev = []
    ev += [c / 30 if c > 400 else c for c in cam.get("cuts", [])]
    ev += [x for x in (cam.get("fs") or [])] + list(cam.get("flash", []))
    ev += [p["o"] for p in D["pieces"]]
    for ln in caps["lines"]:
        if ln.get("special") == "skip": continue
        ev.append(ln["t0"]); ev += [w["t"] for w in ln["words"] if w.get("key")]
        ev += [r["t"] for r in ln.get("rows", [])]
    ev += [m["t"] for m in caps.get("emoji", [])] + [m["t"] for m in caps.get("lot", [])]
    dj = os.path.join(RMX, "public", "data.json")                          # beats inside the full-screen scene (word-timed elements)
    if os.path.exists(dj): ev += [v for f in json.load(open(dj)).get("fs", []) for v in f.values() if isinstance(v, (int, float))]
    ev = sorted(set(round(e, 2) for e in ev if 0 <= e <= total)) + [total]
    gaps = [(b - a, a) for a, b in zip([0.0] + ev, ev)]
    big = [(g, a) for g, a in gaps if g > 2.0]
    for g, a in big:
        say("FAIL" if g > 3.0 else "WARN", f"{g:.1f} s without any visual change from {a:.2f}s (add a punch-in, graphic or B-roll)")
    if not big: say("PASS", f"longest stretch without visual change {max(g for g, a in gaps):.1f} s (rule: <= 2 s)")
    first_gfx = min([w["t"] for ln in caps["lines"] for w in ln["words"] if w.get("key")] + [m["t"] for m in caps.get("emoji", [])] + [99])
    say("PASS" if first_gfx <= 1.0 else "WARN", f"hook: first graphic / key word at {first_gfx:.2f}s (rule: <= 1.0 s)")
    shown = " ".join(w["w"] for ln in caps["lines"] for w in ln["words"]) + " " + " ".join(r["v"] for ln in caps["lines"] for r in ln.get("rows", []))
    fsw = [(f["a"], f["b"]) for f in D.get("fs", [])]                      # numbers inside a full-screen scene are drawn by that scene
    spoken = [w["w"] for ph in D["phrases"] for w in ph if any(c in "0123456789" for c in w["w"]) and not any(a <= w["t"] < b for a, b in fsw)]
    flat = shown.replace(" ", "")
    miss = [x for x in spoken if x.strip(".,").replace(" ", "") not in flat]
    say("PASS" if not miss else "WARN", "every spoken number on screen" if not miss else f"numbers spoken but not on screen: {miss}")
    say("INFO", f"{len(ev) - 1} visual events in {total:.1f} s = one every {total / max(len(ev) - 1, 1):.2f} s")
    # punch-in size between shots: +15-25 % reads as intentional, < 8 % looks like a mistake, > 35 % gets soft (research report)
    Z = cam["z"]; nz = len(Z); bad_p = []
    for c in cam.get("cuts", [])[1:]:
        c = c / 30 if c > 400 else c
        if any(f["a"] - 0.1 <= c <= f["b"] + 0.1 for f in D.get("fs", [])): continue
        za, zb = Z[max(int(c * FPS) - 3, 0)], Z[min(int(c * FPS) + 8, nz - 1)]
        r = max(za, zb) / max(min(za, zb), 1e-6)
        if not 1.05 <= r <= 1.35: bad_p.append((c, r))
    for c, r in bad_p: say("WARN", f"shot change at {c:.2f}s changes zoom only x{r:.2f} (aim x1.15-1.25; < 1.05 reads as a mistake, > 1.35 soft; approved v17 smallest x1.06)")
    if not bad_p: say("PASS", "every shot change is a clear punch-in / punch-out (x1.05-1.35)")
    # caption hold: a caption line must stay readable (research: >= 20 frames; approved v17 shortest 0.54 s)
    short = [(ln["t0"], ln["t1"] - ln["t0"]) for ln in caps["lines"] if ln.get("special") not in ("skip",) and ln["t1"] - ln["t0"] < 0.5]
    for t0, d in short: say("WARN", f"caption line at {t0:.2f}s only {d:.2f}s on screen (min 0.5 s, aim 0.67 s = 20 frames)")
    if not short: say("PASS", "every caption line >= 0.5 s on screen")
    # number motion: the final value needs a hold to be read / screenshotted (research: roll 0.6-1.2 s + hold >= 1.5 s)
    for ln in caps["lines"]:
        if ln.get("special") in ("months", "count40k", "co2", "odo"):
            d = ln["t1"] - ln["t0"]
            say("PASS" if d >= 1.4 else "WARN", f"number motion '{ln['special']}' at {ln['t0']:.2f}s lasts {d:.2f}s (>= 1.4 s; aim roll <= 1.2 s then hold 1.5 s)")
    # hook: first spoken sentence <= 8 words (research: hook < 8 words, lands within 1.5 s)
    toks_ = [w for ph in D["phrases"] for w in ph]
    p0 = D["pieces"][0]; hook = [w for w in toks_ if w["t"] < p0["o"] + p0["d"]]           # first take piece = the spoken hook line
    say("PASS" if len(hook) <= 8 and p0["d"] <= 3.0 else "WARN", f"hook line '{' '.join(w['w'] for w in hook)}' = {len(hook)} words in {p0['d']:.1f}s (rule <= 8 words, within 3 s)")
    say("INFO", f"speech rate {len(toks_) / total:.2f} words/s (scripts 2.5-3 w/s; ours x1.12 speed-up, approved v17 3.1)")
    say("INFO", "COMPLIANCE: paid / partner content needs a visible 'Werbung' label from frame 1; listing reels need GEG §87 energy data (type, value, source, year, class); finance tips: offer 'Keine Anlage- oder Steuerberatung'")
    end()

if GATE == "export":
    MIX, files = sys.argv[2], sys.argv[3:]; md = float(probe(MIX)["format"]["duration"]); seen = set()
    for fp in files:
        pr = probe(fp); v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = [s for s in pr["streams"] if s["codec_type"] == "audio"]
        sz = os.path.getsize(fp) / 1e6; d = float(pr["format"]["duration"]); fps = rate(v["avg_frame_rate"]); res_ = f"{v['width']}x{v['height']}"
        seen.add(res_)
        say("PASS" if sz < 25 else "FAIL", f"{os.path.basename(fp)}: {sz:.1f} MB (< 25)")
        say("PASS" if a else "FAIL", f"{os.path.basename(fp)}: audio stream {'present' if a else 'MISSING'}")
        say("PASS" if abs(d - md) < 0.15 else "FAIL", f"{os.path.basename(fp)}: {d:.2f}s vs mix {md:.2f}s")
        say("PASS" if abs(fps - 30) < 0.01 else "WARN", f"{os.path.basename(fp)}: {fps:.2f} fps, {res_}, {v['codec_name']} {v.get('pix_fmt')}")
        say("INFO", f"{os.path.basename(fp)}: {sz * 8 / d:.1f} Mbit/s (research: IG re-encodes, 6-10 for 1080p is ideal; the 25 MB limit wins)")
    say("PASS" if {"2160x3840", "1080x1920"} <= seen else "FAIL", f"both 4K and 1080p delivered ({', '.join(sorted(seen))})")
    say("PASS" if "1440x2560" in seen else "WARN", "1440p delivered (Instagram's own 2026 advice: upload Reels at 1440x2560; with the 25 MB cap it usually beats 4K)")
    end()

print(__doc__); sys.exit(2)
