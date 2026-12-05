"""VANA edit core (style 4 / v10+): takes -> pieces -> word timings -> plate + matte.  Replaces the old
vana_real.py -> vana_s3.py -> vana_s4.py chain, which carried hard-coded word references of the first video.

python3 vana_edit.py WORK CONFIG.py               -> vana_pieces.json, v10_words.json, vana_real_events.json (+ prints the edit)
python3 vana_edit.py WORK CONFIG.py --plate RMX   -> WORK/plate.mp4 + WORK/matte.mp4 (needs out_masks.npy from vana_masks.py)

CONFIG (one file per video in vana/videos/) defines:
  RANGES  [(s, e), ...]  source seconds, in final (loop) order
  CUTS    [(s, e), ...]  fillers / stumbles inside the ranges (source seconds)
  FIX     {whisper: shown}   spelling fixes for the captions
  KEY     {lowercase words}  words that get the marker swipe (numbers always do)
  FS      [range index, ...] contiguous ranges shown as a full-screen motion scene (he looks at notes), or []
  INSERT  [(range, source s, text)]  words whisper dropped
  KEEP    [(s, e), ...]  quiet words the -40 dB silence trim would remove
  SPEED   1.12   PROMPT  whisper initial prompt   LANG "de" or "en" (the language he speaks)   DING (range index, word prefix) or None
Delete WORK/vana_pieces.json and WORK/vana_range_words.json after changing RANGES or CUTS."""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageFilter

WORK = os.path.abspath(sys.argv[1])
C = {}
exec(compile(open(sys.argv[2]).read(), sys.argv[2], "exec"), C)
RANGES, CUTS, FIX, KEY = C["RANGES"], C.get("CUTS", []), C.get("FIX", {}), set(C.get("KEY", []))
SPEED, FS_R, PROMPT = C.get("SPEED", 1.12), C.get("FS", []), C.get("PROMPT", "VANA, KfW, Berlin. Ähm, äh.")
LANG = C.get("LANG", "de")
W, H, FPS = 1080, 1920, 30
CREAM = (247, 246, 242)
dur = lambda p: (p["e"] - p["s"]) / SPEED

def energy_silences(thr, min_len):
    import librosa
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    d = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0] + 1e-6)
    sil, spans, st = d < thr, [], None
    for i, s in enumerate(sil):
        if s and st is None: st = i
        if (not s or i == len(sil) - 1) and st is not None:
            # only gaps that are still >= 0.10 s after the 0.06 s margins: removing 0.04 s inside a phrase smears words ("in gas" -> "India")
            if (i - st) * 0.01 >= max(min_len, 0.22): spans.append((st * 0.01 + 0.06, i * 0.01 - 0.06))
            st = None
    return spans

def range_words():
    """each range transcribed on its own (timings over a long take drift); cached"""
    cache = os.path.join(WORK, "vana_range_words.json")
    if os.path.exists(cache):
        old = json.load(open(cache))
        if old.get("ranges") == [list(r) for r in RANGES] and old.get("lang") == LANG: return old["words"]
    import librosa
    from faster_whisper import WhisperModel
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    m = WhisperModel(C.get("WHISPER", "large-v3"), device="cpu", compute_type="int8")
    out = []
    for a, b in RANGES:
        segs, _ = m.transcribe(y[int(a * sr):int(b * sr)], language=LANG, word_timestamps=True, initial_prompt=PROMPT,
                               vad_filter=False, condition_on_previous_text=False)
        out.append([dict(w=x.word.strip(), s=round(a + x.start, 3), e=round(a + x.end, 3)) for sg in segs for x in sg.words])
    json.dump(dict(ranges=[list(r) for r in RANGES], lang=LANG, words=out), open(cache, "w"), ensure_ascii=False, indent=0)
    return out
RW = range_words()

def build_pieces():
    cache = os.path.join(WORK, "vana_pieces.json")
    key = dict(ranges=[list(r) for r in RANGES], cuts=[list(c) for c in CUTS], keep=[list(c) for c in C.get("KEEP", [])], speed=SPEED, sil="v2-min0.22")
    if os.path.exists(cache):
        old = json.load(open(cache))
        if isinstance(old, dict) and old.get("key") == key: return old["pieces"]
    sil = []
    for x0, x1 in energy_silences(-40, 0.16):          # quiet words listed in KEEP survive the silence trim
        parts = [(x0, x1)]
        for k0, k1 in C.get("KEEP", []):
            parts = [q for a_, b_ in parts for q in ([(a_, b_)] if b_ <= k0 or a_ >= k1 else [(a_, k0), (k1, b_)]) if q[1] - q[0] > 0.02]
        sil += parts
    sil += [tuple(c) for c in CUTS]
    pieces = []
    for ri, (s, e) in enumerate(RANGES):
        iv = [[s, e]]
        for x0, x1 in sil:
            new = []
            for p, q in iv:
                if q <= x0 or p >= x1: new.append([p, q])
                else:
                    if p < x0: new.append([p, x0])
                    if q > x1: new.append([x1, q])
            iv = new
        pieces += [dict(s=p, e=q, r=ri) for p, q in iv if q - p > 0.08]
    t = 0
    for pc in pieces:
        pc["o"] = t; t += dur(pc)
    json.dump(dict(key=key, pieces=pieces), open(cache, "w"), indent=0)
    # vana_masks.py reads a plain list
    json.dump(pieces, open(os.path.join(WORK, "vana_pieces_list.json"), "w"), indent=0)
    return pieces
PIECES = build_pieces()
json.dump(PIECES, open(os.path.join(WORK, "vana_pieces_list.json"), "w"), indent=0)
TOTAL = PIECES[-1]["o"] + dur(PIECES[-1])

def src_out(ri, ts):
    cands = [p for p in PIECES if p["r"] == ri]
    for p in cands:
        if p["s"] - 0.01 <= ts <= p["e"] + 0.01:
            return p["o"] + min(max(ts - p["s"], 0), p["e"] - p["s"]) / SPEED
    after = [p for p in cands if p["s"] >= ts]
    return after[0]["o"] if after else cands[-1]["o"] + dur(cands[-1])

def span_of(ris):
    ps = [p for p in PIECES if p["r"] in ris]
    return ps[0]["o"], ps[-1]["o"] + dur(ps[-1])

def wt(ri, prefix, nth=0, key="s"):
    hits = [w for w in RW[ri] if w["w"].lower().strip(",.:?!%").startswith(prefix.lower())]
    return src_out(ri, hits[nth][key])

def display_tokens(ri):
    toks = []
    for w in RW[ri]:
        mid = (w["s"] + w["e"]) / 2
        if any(c0 <= mid <= c1 for c0, c1 in CUTS) or w["s"] > RANGES[ri][1] - 0.05 or w["e"] < RANGES[ri][0] + 0.05:
            continue
        txt = FIX.get(w["w"], FIX.get(w["w"].strip(",.:?!"), w["w"]))
        if txt[:1] in ".,-" and toks and txt[1:2].isdigit():      # "40" ".000" -> "40.000"
            toks[-1][0] += txt; continue
        toks.append([txt, src_out(ri, w["s"])])
    for r_, ts_, txt_ in C.get("INSERT", []):          # words whisper dropped: (range, source second, text)
        if r_ == ri: toks.append([txt_, src_out(ri, ts_) - 1e-4])   # wins a tie with a whisper word at the same time
    return sorted(toks, key=lambda x: x[1])

def disp(tok):
    t = tok.strip(",.:?!")
    return {"prozent": "%", "euro": "€"}.get(t.lower(), t)
def is_key(tok):
    t = tok.strip(",.:?!").lower()
    return t in KEY or any(c.isdigit() for c in t)

PHRASES = []
for ri in range(len(RANGES)):
    cur = []
    for tok, ti in display_tokens(ri):
        cur.append((tok, ti))
        if tok[-1] in ".,:?!" or len(cur) >= 4: PHRASES.append(cur); cur = []
    if cur: PHRASES.append(cur)
FS = [span_of(FS_R)] if FS_R else []

if __name__ == "__main__" and "--plate" not in sys.argv:
    out = dict(total=TOTAL, pieces=[dict(o=p["o"], d=dur(p), r=p["r"]) for p in PIECES],
               phrases=[[dict(w=disp(tok), raw=tok, t=t, key=is_key(tok)) for tok, t in ph] for ph in PHRASES],
               fs=[dict(a=a, b=b) for a, b in FS])
    json.dump(out, open(os.path.join(WORK, "v10_words.json"), "w"), ensure_ascii=False, indent=1)
    dg = C.get("DING")
    ev = dict(total=TOTAL, pieces=PIECES, speed=SPEED, mg_in=[], mg_out=[], pops=[], ticks=[],
              ding=wt(dg[0], dg[1], key="e") if dg else None)
    p_ev = os.path.join(WORK, "vana_real_events.json")
    json.dump(ev, open(p_ev, "w"), indent=0)
    print(f"{len(PIECES)} pieces, total {TOTAL:.2f} s, FS {FS}")
    k = 0
    for ph in out["phrases"]:
        print(f"{ph[0]['t']:6.2f}  " + " ".join(f"[{k + j}]" + (("*" + w["w"] + "*") if w["key"] else w["w"]) for j, w in enumerate(ph)))
        k += len(ph)
    sys.exit()

# ---------------------------------------------------------------- plate + matte (style 4: the camera and grade come later)
MASKS = np.load(os.path.join(WORK, "out_masks.npy"), mmap_mode="r")
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
GRAD = (1 - 0.10 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.30) / (H * 0.8)) ** 2, 0, 1))[..., None]

def base_layers(src, i):
    f = src.astype(np.float32) / 255
    m = np.asarray(Image.fromarray(np.ascontiguousarray(MASKS[min(i, len(MASKS) - 1)])).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255
    g = f.mean(2, keepdims=True)
    per = np.clip(0.5 + (g + (f - g) * 1.15 - 0.5) * 1.07, 0, 1)
    b = np.asarray(Image.fromarray(src).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255
    bg_g = b.mean(2, keepdims=True)
    b = np.clip(((bg_g + (b - bg_g) * 0.55) * 1.06 + 0.03) * GRAD, 0, 1)
    a = np.clip(m * 1.15 - 0.08, 0, 1)
    return b * (1 - a) + per * a, (a[..., 0] * 255).astype(np.uint8)

def frames_for_piece(p):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{p['s']:.3f}", "-i", os.path.join(WORK, "source.mp4"), "-t", f"{p['e'] - p['s'] + 0.1:.3f}",
                            "-vf", f"setpts=PTS/{SPEED},fps=30,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

enc = lambda path: subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                     "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
ep, em = enc(os.path.join(WORK, "plate.mp4")), enc(os.path.join(WORK, "matte.mp4"))
i = 0
for p in PIECES:
    n_p = int(round((p["o"] + dur(p)) * FPS)) - int(round(p["o"] * FPS))
    gen = frames_for_piece(p); last = None
    for k in range(n_p):
        fr = next(gen, None); last = fr if fr is not None else last
        t = i / FPS
        img, mt = base_layers(last, i)
        if any(a <= t < b for a, b in FS):
            im = Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))
            plate = (np.asarray(im).astype(np.float32) * 0.4 + np.array(CREAM, np.float32) * 0.6).astype(np.uint8); mt = np.zeros((H, W), np.uint8)
        else:
            plate = (img * 255).astype(np.uint8)
        ep.stdin.write(plate.tobytes()); em.stdin.write(np.repeat(mt[..., None], 3, 2).tobytes())
        i += 1
    print("frame", i, flush=True)
for e in (ep, em): e.stdin.close(); e.wait()
print("plate + matte done", i, "frames")
