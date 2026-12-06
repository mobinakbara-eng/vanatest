"""VANA "Leerstand Berlin" from the real recording: best takes in loop order, VANA motion graphics, captions.
python3 vana_real.py WORK OUT.mp4 [--preview t1,t2,...]   (WORK has source.mp4, vocals.wav, words.json, faces.json)"""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WORK = os.path.abspath(sys.argv[1])
FONTS = "/home/user/vanatest/immocare-reels/assets/fonts"
LOGO = "/home/user/vanatest/immocare-reels/assets/brand_vana/logo.png"
W, H, FPS = 1080, 1920, 30
CREAM, INK, TEAL, DBLUE, MUTED, WHITE = (247, 246, 242), (23, 32, 46), (6, 93, 83), (6, 60, 93), (110, 118, 128), (255, 255, 255)
words = json.load(open(os.path.join(WORK, "words.json")))

# ---------------------------------------------------------------- edit decision list (word index ranges, final order)
RANGES = [(20.45, 23.90), (37.35, 45.05), (52.70, 60.05), (81.88, 86.05), (96.40, 101.80), (203.25, 207.30),
          (213.55, 215.85), (132.92, 139.40), (139.55, 141.85), (266.45, 270.15), (270.65, 274.05), (289.45, 292.45),
          (318.72, 321.86), (361.35, 366.75), (366.85, 368.15), (17.60, 20.40)]   # source seconds, final (loop) order
SPEED = 1.12                     # faster delivery (pitch kept)
# filler words / stumbles removed (source seconds)
CUTS = [(54.40, 54.68), (55.50, 56.04), (84.80, 86.10), (128.0, 128.37), (133.90, 136.27), (136.55, 136.84),
        (139.50, 140.02), (271.02, 271.31), (273.17, 274.10), (361.30, 361.65)]
def dur(p): return (p["e"] - p["s"]) / SPEED
FIX = {"KW": "KfW", "Wana.": "VANA.", "Wana": "VANA", "Umbro": "Umbau", "Tilgungszuschlag.": "Tilgungszuschuss.", "Tilgungszuschlag": "Tilgungszuschuss", "1150": "1.150", "%": "Prozent"}

# silence padding (EDITOR_PLAYBOOK 3): air kept before a word / after a word when a silence is cut.
# research preset 0.05-0.10 s before, 0.15-0.25 s after; approved v16/v17 use 0.06 / 0.06 (tight).
# raise PAD_AFTER to 0.15 if trailing s / t / ch sound clipped in the listen check.
PAD_BEFORE, PAD_AFTER = 0.06, float(os.environ.get("VANA_PAD_AFTER", 0.06))
def energy_silences(thr=None, min_len=0.22):
    import librosa
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    d = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0] + 1e-6)
    thr = thr if thr is not None else np.percentile(d, 30) + 4
    sil, spans, st = d < thr, [], None
    for i, s in enumerate(sil):
        if s and st is None: st = i
        if (not s or i == len(sil) - 1) and st is not None:
            a_, b_ = st * 0.01 + PAD_AFTER, i * 0.01 - PAD_BEFORE
            if (i - st) * 0.01 >= min_len and b_ - a_ >= 0.04: spans.append((a_, b_))   # padding may eat a short silence: keep it then
            st = None
    return spans

def range_words():
    """transcribe each window on its own: whisper's timings over the whole 6-min take drift across pauses"""
    cache = os.path.join(WORK, "vana_range_words.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    import librosa
    from faster_whisper import WhisperModel
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    m = WhisperModel("medium", device="cpu", compute_type="int8")
    out = []
    for a, b in RANGES:
        segs, _ = m.transcribe(y[int(a * sr):int(b * sr)], language="de", word_timestamps=True,
                               initial_prompt="KfW, Effizienzhaus, Tilgungszuschuss, VANA, Kommentare")
        out.append([dict(w=x.word.strip(), s=round(a + x.start, 3), e=round(a + x.end, 3)) for sg in segs for x in sg.words])
    json.dump(out, open(cache, "w"), ensure_ascii=False, indent=0)
    return out
RW = range_words()

def build_pieces():
    cache = os.path.join(WORK, "vana_pieces.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    sil = energy_silences(thr=-40, min_len=0.16) + CUTS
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
        mg = []                                                  # a sliver < 0.15 s split off by a short gap is part of a word ('Da|von'): keep the gap
        for p, q in iv:
            if mg and p - mg[-1][1] < 0.15 and (mg[-1][1] - mg[-1][0] < 0.15 or q - p < 0.15): mg[-1][1] = q
            else: mg.append([p, q])
        for p, q in mg:
            if q - p > 0.08:
                pieces.append(dict(s=p, e=q, r=ri))
    t = 0
    for pc in pieces:
        pc["o"] = t; t += (pc["e"] - pc["s"]) / SPEED
    json.dump(pieces, open(cache, "w"), indent=0)
    return pieces

PIECES = build_pieces()
TOTAL = PIECES[-1]["o"] + dur(PIECES[-1])

def src_out(ri, ts):
    cands = [p for p in PIECES if p["r"] == ri]
    for p in cands:
        if p["s"] - 0.01 <= ts <= p["e"] + 0.01:
            return p["o"] + min(max(ts - p["s"], 0), p["e"] - p["s"]) / SPEED
    after = [p for p in cands if p["s"] >= ts]
    return after[0]["o"] if after else cands[-1]["o"] + dur(cands[-1])

def wt(ri, prefix, nth=0, key="s"):
    """output time of the nth word in range ri that starts with prefix"""
    hits = [w for w in RW[ri] if w["w"].lower().strip(",.:?!%").startswith(prefix.lower())]
    return src_out(ri, hits[nth][key])

def piece_at(t):
    for p in PIECES:
        if p["o"] <= t < p["o"] + dur(p):
            return p
    return PIECES[-1]

def ease(p):
    p = min(max(p, 0), 1); return 1 - (1 - p) ** 3

# ---------------------------------------------------------------- drawing helpers
_fc = {}
def font(name, size, var=None):
    k = (name, size, var)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
        if var: f.set_variation_by_name(var)
        _fc[k] = f
    return _fc[k]

def text_sprite(txt, f, col, shadow=0.0):
    x0, y0, x1, y1 = f.getbbox(txt, anchor="ls")
    pad = 40
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), txt, font=f, fill=col + (255,), anchor="ls")
    if shadow:
        a = im.getchannel("A"); out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * shadow)))
        out.alpha_composite(sh, (0, 4)); out.alpha_composite(im); im = out
    return im

def paste(dst, spr, cx, cy, alpha=1.0, scale=1.0, dy=0):
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * max(alpha, 0))))
    dst.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2 + dy)))

def pop_in(dst, spr, cx, cy, t, t0, dur=0.16, rise=24, t1=None):
    p = ease((t - t0) / dur)
    if t1 is not None:
        q = ease((t - t1) / 0.14)
        if q >= 1: return
        p = p * (1 - q)
    if p > 0: paste(dst, spr, cx, cy, alpha=p, dy=rise * (1 - p), scale=0.85 + 0.15 * p)

def pill(txt, f, bg, fg, padx=34, pady=18):
    x0, y0, x1, y1 = f.getbbox(txt, anchor="ls")
    w, h = x1 - x0 + 2 * padx, y1 - y0 + 2 * pady
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg + (255,))
    d.text((padx - x0, pady - y0), txt, font=f, fill=fg + (255,), anchor="ls")
    return im

def fmt_de(n): return f"{int(round(n)):,}".replace(",", ".")

F_LABEL, F_SMALL, F_PILL = font("Gabarito", 46, "SemiBold"), font("Gabarito", 30, "Medium"), font("Gabarito", 40, "Bold")
F_BIGNUM = font("IbarraRealNova", 200, "Bold")
LOGO_IM = Image.open(LOGO).convert("RGBA"); LOGO_IM = LOGO_IM.resize((560, int(LOGO_IM.height * 560 / LOGO_IM.width)), Image.LANCZOS)

# ---------------------------------------------------------------- presenter video
SW, SH = 1072, 1920
faces = {int(k): v for k, v in json.load(open(os.path.join(WORK, "faces.json"))).items()}
def face_for(p):
    pts = [v for k, v in faces.items() if p["s"] * 30 - 15 <= k <= p["e"] * 30 + 15]
    if not pts: pts = list(faces.values())
    return float(np.median([q[0] for q in pts])), float(np.median([q[1] for q in pts])), float(np.median([q[2] for q in pts]))
ZOOMS = [1.45, 1.85, 1.6, 2.05, 1.7]
ZOOM_FIX = {0: 1.4, 12: 1.45, 13: 1.35, 14: 1.35, 15: 1.4}   # ranges with graphics above the head: keep the head lower
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.3 * np.clip(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.42) / (H * 0.7)) ** 2 - 0.25, 0, None), 0.65, 1)[..., None]

def beat_shift(t):
    """while a side card is on screen the shot slides the speaker to the other side (fast snap in, snap back)"""
    for b in BEATS:
        if b["t0"] - 0.05 <= t < b["t1"] + 0.15 and b["side"]:
            k = ease((t - b["t0"] + 0.05) / 0.16) * (1 - ease((t - b["t1"]) / 0.15))
            return -b["side"] * k, k
    return 0.0, 0.0

def presenter(src_rgb, p, t):
    fx, fy, fw = face_for(p)
    dt = t - p["o"]
    sh, k = beat_shift(t)
    z = ZOOM_FIX.get(p["r"], ZOOMS[p["r"] % len(ZOOMS)]) * (1 + 0.01 * dt) * (1 + 0.06 * (1 - ease(dt / 0.2)))
    z = max(z * (1 - 0.12 * k), 1.35 if k > 0 else 1.0)
    base_w = min(SW, SH * 9 / 16)
    cw, ch = base_w / z, base_w / z * 16 / 9
    cx = min(max(fx - sh * 0.30 * cw, cw / 2), SW - cw / 2)
    top = min(max(fy - 0.42 * ch, 0), SH - ch)
    im = Image.fromarray(src_rgb).resize((W, H), Image.LANCZOS, box=(cx - cw / 2, top, cx + cw / 2, top + ch))
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2))
    f = np.asarray(im).astype(np.float32) / 255
    f = 0.5 + (f - 0.5) * 1.07
    f[..., 0] *= 1.02; f[..., 2] *= 0.98
    f = np.clip(f * VIG, 0, 1)
    return Image.fromarray((f * 255).astype(np.uint8)).convert("RGBA")

# ---------------------------------------------------------------- captions
KEY = {"berlin", "leer", "vana", "einkauf", "sanierung", "tilgung", "kfw", "warum", "kommentare", "gewinn", "beispiel",
       "miete", "bankkredit", "umbau", "effizienzhaus", "tilgungszuschuss", "riesenschlange", "prozent", "euro"}
def display_tokens(ri):
    toks = []
    for w in RW[ri]:
        mid = (w["s"] + w["e"]) / 2
        if any(c0 <= mid <= c1 for c0, c1 in CUTS) or w["s"] > RANGES[ri][1] - 0.05 or w["e"] < RANGES[ri][0] + 0.05:
            continue                                   # word was cut from the video
        txt = FIX.get(w["w"], w["w"])
        if txt[:1] in ".,-" and toks and txt[1:2].isdigit():      # "40" ".000" -> "40.000"; "4" "-4" ",5" -> "4-4,5"
            toks[-1][0] += txt; continue
        toks.append([txt, src_out(ri, w["s"])])
    for tk in toks:
        tk[0] = {"1.261": "261"}.get(tk[0], tk[0])
    return toks

def phrases():
    out = []
    for ri in range(len(RANGES)):
        cur = []
        for tok, i in display_tokens(ri):
            cur.append((tok, i))
            if tok[-1] in ".,:?!" or len(cur) >= 4:
                out.append(cur); cur = []
        if cur: out.append(cur)
    return out
PHRASES = phrases()
F_CAP, F_KEY = font("Gabarito", 72, "Bold"), font("IbarraRealNova", 96, "Bold")
def disp(tok):
    t = tok.strip(",.:?!")
    if t.lower() == "prozent": return "%"
    if t.lower() == "euro": return "€"
    return t
def is_key(tok):
    t = tok.strip(",.:?!").lower()
    return t in KEY or any(c.isdigit() for c in t) or t.startswith("effizienzhaus")

def cap_layer(t):
    ph = None
    for k, p in enumerate(PHRASES):
        st = p[0][1] - 0.05
        en = p[-1][1] + 0.9
        nxt = PHRASES[k + 1][0][1] - 0.07 if k + 1 < len(PHRASES) else 1e9
        if st <= t < min(en, nxt):
            ph = p; break
    if not ph: return None
    sprs = [text_sprite(disp(tok), F_KEY if is_key(tok) else F_CAP, WHITE, shadow=0.85) for tok, _ in ph]
    space = 18
    total = sum(s.width - 80 for s in sprs) + space * (len(sprs) - 1)
    k = min(1.0, 860 / max(total, 1))
    if k < 1:
        sprs = [s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS) for s in sprs]
        total = sum(s.width - 80 * k for s in sprs) + space * (len(sprs) - 1)
    x = W / 2 - total / 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (tok, i), s in zip(ph, sprs):
        p = ease((t - i + 0.03) / 0.12)
        if p > 0: paste(lay, s, x + (s.width - 80 * k) / 2, 1330, alpha=p, dy=18 * (1 - p), scale=1 + 0.12 * (1 - p))
        x += s.width - 80 * k + space
    return lay

# ---------------------------------------------------------------- overlays on presenter (top, ink on white wall)
def in_range(t, ri):
    ps = [p for p in PIECES if p["r"] == ri]
    return ps[0]["o"] <= t < ps[-1]["o"] + dur(ps[-1])

def overlays(lay, t):
    if in_range(t, 0):                                   # hook
        t0 = wt(0, "40")
        if t > t0 - 0.2:
            paste(lay, text_sprite(fmt_de(40681 * ease((t - t0 + 0.2) / 0.9)), F_BIGNUM, INK), W / 2, 260, alpha=ease((t - t0 + 0.2) / 0.2))
            pop_in(lay, text_sprite("leerstehende Wohnungen in Berlin", F_LABEL, INK), W / 2, 400, t, t0)
            pop_in(lay, text_sprite("Quelle: Zensus 2022", F_SMALL, MUTED), W / 2, 460, t, t0 + 0.15)
        pop_in(lay, pill("11.764 seit über 1 Jahr", F_PILL, TEAL, WHITE), W / 2, 545, t, wt(0, "leer") + 0.2)
    if in_range(t, 2):
        pop_in(lay, pill("Was kostet der Umbau?", font("Gabarito", 52, "Bold"), INK, WHITE), W / 2, 330, t, wt(2, "umb"), t1=wt(2, "umb") + 1.4)
    if in_range(t, 7):
        pop_in(lay, pill("Beispiel · mit Bankkredit", font("Gabarito", 50, "Bold"), INK, WHITE), W / 2, 330, t, wt(7, "beispiel"), t1=wt(7, "beispiel") + 1.3)
    if in_range(t, 8):
        pop_in(lay, pill("60 m²", font("Gabarito", 64, "Black"), DBLUE, WHITE), W / 2, 330, t, wt(8, "60"), t1=wt(8, "60") + 1.2)
    if in_range(t, 12):
        pop_in(lay, text_sprite("+350 €", F_BIGNUM, TEAL), W / 2, 290, t, wt(12, "350"), t1=wt(12, "350") + 1.6)
        pop_in(lay, text_sprite("Tilgung = dein Vermögen", F_LABEL, INK), W / 2, 420, t, wt(12, "tilgung"), t1=wt(12, "350") + 1.6)
    if in_range(t, 13) or in_range(t, 14):
        pop_in(lay, pill("Einkauf", F_PILL, INK, WHITE), W / 2 - 170, 140, t, wt(13, "einkauf"))
        pop_in(lay, pill("Sanierung", F_PILL, TEAL, WHITE), W / 2 + 150, 140, t, wt(13, "sanierung"))
        p = ease((t - wt(14, "macht", key="e") + 0.05) / 0.3)
        if p > 0: paste(lay, LOGO_IM, W / 2, 270, alpha=p, scale=0.62 + 0.06 * p)
    if in_range(t, 15):                                  # loop tail
        pop_in(lay, text_sprite("Schreibt's in die Kommentare", F_LABEL, INK), W / 2, 260, t, wt(15, "schreibt"))
        pop_in(lay, text_sprite("WARUM?", font("IbarraRealNova", 220, "Bold"), INK), W / 2, 420, t, wt(15, "warum"), dur=0.18)

# ---------------------------------------------------------------- side cards ("beats"): snap in beside him, snap out
def ease_back(p):
    p = min(max(p, 0), 1); c = 1.9; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

def card(wd, ht):
    im = Image.new("RGBA", (wd + 60, ht + 60), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((30, 38, wd + 30, ht + 38), 34, fill=110)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rounded_rectangle((30, 30, wd + 30, ht + 30), 34, fill=WHITE + (255,))
    return im

def put(im, spr, cx, cy): im.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

def c_search(t, b):
    im = card(440, 330); d = ImageDraw.Draw(im)
    put(im, text_sprite("WOHNUNGSSUCHE", font("Gabarito", 34, "Bold"), MUTED), 250, 95)
    put(im, text_sprite("3–6", font("IbarraRealNova", 150, "Bold"), INK), 250, 190)
    put(im, text_sprite("Monate", font("Gabarito", 52, "Bold"), TEAL), 250, 275)
    f = 6 * ease((t - b["t0"] - 0.1) / 0.7)
    for i in range(6):
        x = 70 + i * 62
        d.rounded_rectangle((x, 320, x + 52, 350), 10, fill=(228, 226, 220, 255))
        if f - i > 0: d.rounded_rectangle((x, 320, x + 52 * min(f - i, 1), 350), 10, fill=(TEAL if i < 3 else DBLUE) + (255,))
    return im

def c_bank(t, b):
    im = card(440, 330); d = ImageDraw.Draw(im)
    put(im, text_sprite("BANKKREDIT", font("Gabarito", 34, "Bold"), MUTED), 250, 95)
    v = 4.0 * ease((t - b["t0"]) / 0.35)
    txt = f"{v:.1f}".replace(".", ",") + " %" if t < wt(3, "gerade") else "4–4,5 %"
    put(im, text_sprite(txt, font("IbarraRealNova", 120, "Bold"), INK), 250, 200)
    pts = [(80 + i * 42, 345 - 70 * (0.1 + 0.9 * (i / 8) ** 1.6)) for i in range(9)]
    n = max(2, int(9 * ease((t - b["t0"]) / 0.8)))
    d.line(pts[:n], fill=TEAL + (255,), width=7, joint="curve")
    x, y = pts[n - 1]; d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=TEAL + (255,))
    return im

def c_kfw(t, b):
    im = card(460, 330)
    put(im, pill("KfW 261", font("Gabarito", 44, "Black"), DBLUE, WHITE), 260, 110)
    tb = wt(4, "150")
    put(im, text_sprite("bis " + fmt_de(150000 * ease((t - tb + 0.1) / 0.6)) + " €", font("IbarraRealNova", 78, "Bold"), INK), 260, 225)
    put(im, text_sprite("pro Wohnung", font("Gabarito", 44, "Bold"), TEAL), 260, 305)
    return im

def c_zuschuss(t, b):
    im = card(440, 300); d = ImageDraw.Draw(im)
    put(im, text_sprite(f"{int(round(40 * ease((t - b['t0']) / 0.5)))} %", font("IbarraRealNova", 140, "Bold"), TEAL), 250, 150)
    put(im, text_sprite("Tilgungszuschuss", font("Gabarito", 44, "Bold"), INK), 250, 250)
    d.rounded_rectangle((70, 290, 430, 312), 11, fill=(228, 226, 220, 255))
    d.rounded_rectangle((70, 290, 70 + 360 * max(0.4 * ease((t - b["t0"]) / 0.5), 0.06), 312), 11, fill=TEAL + (255,))
    return im

def c_row(lab, val, col):
    def f(t, b):
        im = card(440, 190)
        put(im, text_sprite(lab, font("Gabarito", 40, "Bold"), MUTED), 250, 100)
        put(im, text_sprite(val, font("IbarraRealNova", 50 if len(val) > 14 else 58 if len(val) > 10 else 76, "Bold"), col), 250, 175)
        return im
    return f

def c_pill(txt, bg):
    def f(t, b): return pill(txt, font("Gabarito", 46, "Bold"), bg, WHITE, padx=40, pady=24)
    return f

def span_of(ris):
    ps = [p for p in PIECES if p["r"] in ris]
    return ps[0]["o"], ps[-1]["o"] + dur(ps[-1])

def beat(fn, t0, t1, side, cy=900, mx=1.8):
    return dict(fn=fn, t0=t0, t1=min(t1, t0 + mx), side=side, cy=cy)

BEATS = [
    beat(c_search, wt(1, "3") - 0.08, wt(1, "suchen", key="e"), -1),
    beat(c_pill("Riesenschlange vor dem Haus", INK), wt(1, "riesen") - 0.05, span_of([1])[1], 0, cy=330, mx=1.4),
    beat(c_pill("Effizienzhaus-Standard", TEAL), wt(5, "effizienz") - 0.05, span_of([5])[1], 0, cy=330, mx=1.4),
    beat(c_zuschuss, span_of([6])[0], span_of([6])[1] + 0.2, 1),
    beat(c_row("Kaufpreis", "240.000 €", INK), wt(9, "240") - 0.08, wt(9, "sanierung") - 0.05, -1),
    beat(c_row("Sanierung", "60.000 €", INK), wt(9, "sanierung") - 0.05, span_of([9])[1], 1),
    beat(c_row("Miete", "+950 € / Monat", TEAL), wt(10, "950") - 0.08, span_of([10])[1], -1),
    beat(c_row("Kreditrate", "−1.150 € / Monat", DBLUE), wt(11, "1") - 0.08, span_of([11])[1] - 0.05, 1),
]

FS = [span_of([3]), span_of([4])]          # he looks down at his notes here: blurred background + graphics
def fs_bg(im):
    sm = im.convert("RGB").resize((W // 12, H // 12), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    a = np.asarray(sm).astype(np.float32) * 0.45 + np.array(CREAM, np.float32) * 0.55
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")

def swap(dst, spr, cx, cy, t, t0, t1, big=1.0):
    """snap in (overshoot), hold, swipe out up"""
    if t < t0 or t >= t1 + 0.12: return
    pin = ease_back((t - t0) / 0.2); pout = ease((t - t1) / 0.12)
    paste(dst, spr, cx, cy - 160 * pout, alpha=min(1, (t - t0) / 0.06) * (1 - pout), scale=big * (0.6 + 0.4 * pin))

def fs_layer(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a3, b3 = FS[0]; a4, b4 = FS[1]
    if a3 <= t < b3:
        tg = wt(3, "gerade")
        swap(lay, pill("BANKKREDIT", font("Gabarito", 58, "Black"), INK, WHITE), W / 2, 560, t, a3, b3 - 0.1)
        v = 4.0 * ease((t - a3 - 0.05) / 0.35)
        txt = f"{v:.1f}".replace(".", ",") + " %" if t < tg else "4–4,5 %"
        swap(lay, text_sprite(txt, font("IbarraRealNova", 260, "Bold"), INK), W / 2, 860, t, a3 + 0.05, b3 - 0.1)
        swap(lay, text_sprite("Zinsen pro Jahr", font("Gabarito", 64, "Bold"), TEAL), W / 2, 1080, t, tg - 0.1, b3 - 0.1)
    if a4 <= t < b4:
        tb, tw = wt(4, "150"), wt(4, "wohnung")
        swap(lay, pill("KfW 261", font("Gabarito", 120, "Black"), DBLUE, WHITE), W / 2, 820, t, a4, tb - 0.12, big=1.0)
        swap(lay, pill("KfW 261", font("Gabarito", 58, "Black"), DBLUE, WHITE), W / 2, 560, t, tb - 0.05, b4 - 0.1)
        swap(lay, text_sprite("bis " + fmt_de(150000 * ease((t - tb + 0.05) / 0.5)) + " €", font("IbarraRealNova", 150, "Bold"), INK), W / 2, 830, t, tb - 0.05, b4 - 0.1)
        swap(lay, text_sprite("pro Wohnung", font("Gabarito", 72, "Bold"), TEAL), W / 2, 1010, t, tw - 0.1, b4 - 0.1)
    return lay

def draw_beats(lay, t):
    for b in BEATS:
        if not (b["t0"] <= t < b["t1"] + 0.14): continue
        spr = b["fn"](t, b)
        pin = ease_back((t - b["t0"]) / 0.2); pout = ease((t - b["t1"]) / 0.14)
        if b["side"]:
            spr = spr.resize((int(spr.width * 1.22), int(spr.height * 1.22)), Image.LANCZOS)
            tx = W / 2 + b["side"] * (W / 2 - spr.width / 2 + 6)
            off = W / 2 + spr.width / 2 + 40
            x = tx + b["side"] * off * (1 - pin) + b["side"] * off * pout
            paste(lay, spr, x, b["cy"], scale=1.0)
        else:
            a = min(pin, 1) * (1 - pout)
            if a > 0: paste(lay, spr, W / 2, b["cy"], alpha=a, scale=0.7 + 0.3 * pin - 0.2 * pout)

# ---------------------------------------------------------------- compose
def compose(src_rgb, t):
    p = piece_at(t)
    im = presenter(src_rgb, p, t)
    for a, b in FS:
        if a <= t < b:
            im = fs_bg(im); im.alpha_composite(fs_layer(t))
            return im
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    overlays(lay, t)
    draw_beats(lay, t)
    c = cap_layer(t)
    if c: lay.alpha_composite(c)
    im.alpha_composite(lay)
    return im

def events():
    ev = dict(total=TOTAL, pieces=PIECES, speed=SPEED, mg_in=[b["t0"] + 0.15 for b in BEATS] + [a + 0.15 for a, _ in FS], mg_out=[b["t1"] + 0.05 for b in BEATS] + [b - 0.05 for _, b in FS])
    ev["pops"] = [wt(2, "umb"), wt(7, "beispiel"), wt(8, "60"), wt(13, "einkauf"), wt(13, "sanierung"), wt(0, "leer") + 0.2]
    ev["ticks"] = [wt(0, "40"), wt(1, "3"), wt(3, "4"), wt(3, "gerade"), wt(4, "150"), wt(4, "wohnung"), wt(6, "40")]
    ev["ding"] = wt(14, "macht", key="e")
    return ev

def frames_for_piece(p):
    """decode the source at 30 fps for one piece"""
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{p['s']:.3f}", "-i", os.path.join(WORK, "source.mp4"),
                            "-t", f"{p['e'] - p['s'] + 0.1:.3f}", "-vf", f"setpts=PTS/{SPEED},fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = dec.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        yield np.frombuffer(b, np.uint8).reshape(SH, SW, 3)

if __name__ == "__main__":
    out = sys.argv[2]
    json.dump(events(), open(os.path.join(WORK, "vana_real_events.json"), "w"), indent=0)
    if len(sys.argv) > 3 and sys.argv[3] == "--preview":
        os.makedirs(out, exist_ok=True)
        for t in [float(x) for x in sys.argv[4].split(",")]:
            p = piece_at(t); st = p["s"] + (t - p["o"]) * SPEED
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", os.path.join(WORK, "source.mp4"), "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            src = np.frombuffer(raw[:SW * SH * 3], np.uint8).reshape(SH, SW, 3)
            compose(src, t).convert("RGB").resize((360, 640)).save(os.path.join(out, f"p_{t:05.2f}.jpg"))
        print("preview done; total", round(TOTAL, 2), "pieces", len(PIECES)); sys.exit()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n_total = int(round(TOTAL * FPS)); i = 0
    for p in PIECES:
        n_p = int(round((p["o"] + dur(p)) * FPS)) - int(round(p["o"] * FPS))
        last = None
        gen = frames_for_piece(p)
        for k in range(n_p):
            fr = next(gen, None)
            last = fr if fr is not None else last
            enc.stdin.write(np.asarray(compose(last, (int(round(p["o"] * FPS)) + k) / FPS).convert("RGB")).tobytes())
            i += 1
        if i % 300 < n_p: print(f"frame {i}/{n_total}", flush=True)
    enc.stdin.close(); enc.wait(); print("done", out)
