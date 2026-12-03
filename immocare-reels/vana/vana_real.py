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
          (213.55, 215.85), (128.05, 139.40), (139.55, 141.85), (264.15, 270.15), (270.65, 274.05), (288.15, 292.45),
          (316.70, 321.86), (361.35, 366.75), (366.85, 368.15), (17.60, 20.40)]   # source seconds, final (loop) order
SPEED = 1.12                     # faster delivery (pitch kept)
# filler words / stumbles removed (source seconds)
CUTS = [(54.40, 54.68), (55.50, 56.04), (84.80, 86.10), (128.0, 128.37), (133.90, 136.27), (136.55, 136.84),
        (139.50, 140.02), (271.02, 271.31), (273.17, 274.10), (361.30, 361.65)]
def dur(p): return (p["e"] - p["s"]) / SPEED
FIX = {"KW": "KfW", "Wana.": "VANA.", "Wana": "VANA", "Umbro": "Umbau", "Tilgungszuschlag.": "Tilgungszuschuss.", "Tilgungszuschlag": "Tilgungszuschuss", "1150": "1.150", "%": "Prozent"}

def energy_silences(thr=None, min_len=0.22):
    import librosa
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    d = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0] + 1e-6)
    thr = thr if thr is not None else np.percentile(d, 30) + 4
    sil, spans, st = d < thr, [], None
    for i, s in enumerate(sil):
        if s and st is None: st = i
        if (not s or i == len(sil) - 1) and st is not None:
            if (i - st) * 0.01 >= min_len: spans.append((st * 0.01 + 0.06, i * 0.01 - 0.06))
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
        for p, q in iv:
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

def pop_in(dst, spr, cx, cy, t, t0, dur=0.22, rise=24):
    p = ease((t - t0) / dur)
    if p > 0: paste(dst, spr, cx, cy, alpha=p, dy=rise * (1 - p))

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

def presenter(src_rgb, p, t):
    fx, fy, fw = face_for(p)
    dt = t - p["o"]
    z = ZOOM_FIX.get(p["r"], ZOOMS[p["r"] % len(ZOOMS)]) * (1 + 0.01 * dt) * (1 + 0.06 * (1 - ease(dt / 0.2)))
    base_w = min(SW, SH * 9 / 16)
    cw, ch = base_w / z, base_w / z * 16 / 9
    cx = min(max(fx, cw / 2), SW - cw / 2)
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
        pop_in(lay, pill("Was kostet der Umbau?", font("Gabarito", 52, "Bold"), INK, WHITE), W / 2, 330, t, wt(2, "umb"))
    if in_range(t, 7):
        pop_in(lay, pill("Beispiel · mit Bankkredit", font("Gabarito", 50, "Bold"), INK, WHITE), W / 2, 330, t, wt(7, "beispiel"))
    if in_range(t, 8):
        pop_in(lay, pill("60 m²", font("Gabarito", 64, "Black"), DBLUE, WHITE), W / 2, 330, t, wt(8, "60"))
    if in_range(t, 12):
        pop_in(lay, text_sprite("+350 €", F_BIGNUM, TEAL), W / 2, 290, t, wt(12, "350"))
        pop_in(lay, text_sprite("Tilgung = dein Vermögen", F_LABEL, INK), W / 2, 420, t, wt(12, "tilgung"))
    if in_range(t, 13) or in_range(t, 14):
        pop_in(lay, pill("Einkauf", F_PILL, INK, WHITE), W / 2 - 170, 140, t, wt(13, "einkauf"))
        pop_in(lay, pill("Sanierung", F_PILL, TEAL, WHITE), W / 2 + 150, 140, t, wt(13, "sanierung"))
        p = ease((t - wt(14, "macht", key="e") + 0.05) / 0.3)
        if p > 0: paste(lay, LOGO_IM, W / 2, 270, alpha=p, scale=0.62 + 0.06 * p)
    if in_range(t, 15):                                  # loop tail
        pop_in(lay, text_sprite("Schreibt's in die Kommentare", F_LABEL, INK), W / 2, 260, t, wt(15, "schreibt"))
        pop_in(lay, text_sprite("WARUM?", font("IbarraRealNova", 220, "Bold"), INK), W / 2, 420, t, wt(15, "warum"), dur=0.18)

# ---------------------------------------------------------------- motion-graphic cards
def card_bg():
    im = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(236, 234, 228, 255), width=1)
    d.line((180, 230, W / 2, 140), fill=INK + (255,), width=3); d.line((W / 2, 140, W - 180, 230), fill=INK + (255,), width=3)
    return im
def foot(im, txt): paste(im, text_sprite(txt, F_SMALL, MUTED), W / 2, H - 170)

def mg_search(t, t0):
    im = card_bg()
    pop_in(im, text_sprite("WOHNUNGSSUCHE IN BERLIN", font("Gabarito", 44, "Bold"), MUTED), W / 2, 480, t, t0)
    pop_in(im, text_sprite("3–6", font("IbarraRealNova", 340, "Bold"), INK), W / 2, 760, t, wt(1, "3"), dur=0.25)
    pop_in(im, text_sprite("Monate", font("Gabarito", 96, "Bold"), TEAL), W / 2, 960, t, wt(1, "monate"))
    x0, y0, cw = 150, 1130, (W - 300) / 6
    fill = 3 * ease((t - wt(1, "3")) / 0.3) + 3 * ease((t - wt(1, "6")) / 0.3)
    d = ImageDraw.Draw(im)
    for i in range(6):
        x = x0 + i * cw
        d.rounded_rectangle((x + 6, y0, x + cw - 6, y0 + 70), 14, fill=(225, 223, 216, 255))
        f = min(max(fill - i, 0), 1)
        if f > 0: d.rounded_rectangle((x + 6, y0, x + 6 + (cw - 12) * f, y0 + 70), 14, fill=(TEAL if i < 3 else DBLUE) + (255,))
    pop_in(im, pill("… und eine Riesenschlange vor dem Haus", font("Gabarito", 38, "SemiBold"), INK, WHITE), W / 2, 1310, t, wt(1, "riesen"))
    foot(im, "Ø Suchdauer · Portale & Umfragen 2025/26")
    return im

def mg_bank(t, t0):
    im = card_bg()
    pop_in(im, text_sprite("BANKKREDIT · 10 JAHRE ZINSBINDUNG", font("Gabarito", 40, "Bold"), MUTED), W / 2, 480, t, t0)
    tv = wt(3, "4")
    if t > tv - 0.1:
        v = 4.0 * ease((t - tv) / 0.4)
        txt = f"{v:.1f}".replace(".", ",") + " %" if t < wt(3, "gerade") else "4–4,5 %"
        paste(im, text_sprite(txt, font("IbarraRealNova", 250, "Bold"), INK), W / 2, 760)
    pts = [(160 + i * 95, 1350 - 260 * (0.15 + 0.85 * (i / 8) ** 1.6) + 18 * math.sin(i * 1.7)) for i in range(9)]
    p = ease((t - t0 - 0.2) / 1.2); n = max(2, int(len(pts) * p))
    d = ImageDraw.Draw(im)
    d.line((140, 1370, W - 140, 1370), fill=(210, 208, 200, 255), width=3)
    d.line(pts[:n], fill=TEAL + (255,), width=10, joint="curve")
    x, y = pts[n - 1]; d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=TEAL + (255,))
    foot(im, "Effektivzins · Stand Dezember 2026")
    return im

def mg_kfw(t, t0):
    im = card_bg()
    pop_in(im, pill("KfW 261", font("Gabarito", 64, "Black"), DBLUE, WHITE), W / 2, 450, t, t0)
    tb = wt(4, "150")
    if t > tb - 0.1:
        paste(im, text_sprite("bis " + fmt_de(150000 * ease((t - tb) / 1.0)) + " €", font("IbarraRealNova", 150, "Bold"), INK), W / 2, 700)
    pop_in(im, text_sprite("pro Wohnung", font("Gabarito", 64, "Bold"), TEAL), W / 2, 830, t, wt(4, "wohnung"))
    pop_in(im, pill("bei Effizienzhaus-Standard", font("Gabarito", 40, "SemiBold"), INK, WHITE), W / 2, 980, t, wt(5, "effizienz"))
    tz = wt(6, "40")
    if t > tz - 0.2:
        pop_in(im, text_sprite("Tilgungszuschuss", F_LABEL, INK), W / 2, 1120, t, tz - 0.2)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((150, 1180, W - 150, 1260), 40, fill=(225, 223, 216, 255))
        f = 0.4 * ease((t - tz) / 0.6)
        d.rounded_rectangle((150, 1180, 150 + (W - 300) * max(f, 0.08), 1260), 40, fill=TEAL + (255,))
        paste(im, text_sprite(f"bis {int(round(f * 100))} %", font("Gabarito", 48, "Black"), WHITE), 150 + (W - 300) * max(f, 0.08) / 2 + 20, 1220)
    foot(im, "Konditionen am Antragstag prüfen")
    return im

ROWS = [("Kaufpreis", "240.000 €", INK, (9, "240")), ("Sanierung", "60.000 €", INK, (9, "60")),
        ("Miete", "+950 € / Monat", TEAL, (10, "950")), ("Kredit", "−1.150 € / Monat", DBLUE, (11, "1"))]
def mg_calc(t, t0):
    im = card_bg()
    pop_in(im, text_sprite("BEISPIELRECHNUNG · 60 m²", font("Gabarito", 44, "Bold"), MUTED), W / 2, 470, t, t0)
    y = 620
    for lab, val, col, wi in ROWS + [("Cashflow", "≈ −200 € / Monat", INK, None)]:
        tr = (wt(*wi) - 0.1) if wi is not None else span_of([11])[1] - 0.9
        p = ease((t - tr) / 0.25)
        if p > 0:
            row = Image.new("RGBA", (W - 200, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(row)
            hl = wi is None
            d.rounded_rectangle((0, 0, W - 201, 149), 26, fill=((235, 242, 240) if hl else WHITE) + (255,), outline=(226, 224, 218, 255), width=2)
            d.text((44, 98), lab, font=font("Gabarito", 50, "Bold" if hl else "Medium"), fill=(INK if hl else MUTED) + (255,), anchor="ls")
            d.text((W - 244, 98), val, font=font("IbarraRealNova", 62, "Bold"), fill=col + (255,), anchor="rs")
            paste(im, row, W / 2 + 120 * (1 - p), y, alpha=p)
        y += 175
    foot(im, "Beispielrechnung vor Nebenkosten · keine Anlageberatung")
    return im

def span_of(ris):
    ps = [p for p in PIECES if p["r"] in ris]
    return ps[0]["o"], ps[-1]["o"] + dur(ps[-1])
MGS = [(*span_of([1]), mg_search), (*span_of([3]), mg_bank), (*span_of([4, 5, 6]), mg_kfw), (*span_of([9, 10, 11]), mg_calc)]

# ---------------------------------------------------------------- compose
def compose(src_rgb, t):
    p = piece_at(t)
    for a, b, fn in MGS:
        if a <= t < b:
            card = fn(t, a)
            pin, pout = ease((t - a) / 0.22), ease((t - (b - 0.22)) / 0.22)
            if pin < 1 or pout > 0:
                base = presenter(src_rgb, p, t)
                mask = Image.new("L", (W, H), 0)
                ImageDraw.Draw(mask).rectangle((0, H * (1 - pin) if pin < 1 else 0, W, H * (1 - pout) if pout > 0 else H), fill=255)
                base.paste(card, (0, 0), mask); card = base
            return card
    im = presenter(src_rgb, p, t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    overlays(lay, t)
    c = cap_layer(t)
    if c: lay.alpha_composite(c)
    im.alpha_composite(lay)
    return im

def events():
    ev = dict(total=TOTAL, pieces=PIECES, speed=SPEED, mg_in=[a for a, _, _ in MGS], mg_out=[b - 0.22 for _, b, _ in MGS])
    ev["pops"] = [wt(2, "umb"), wt(7, "beispiel"), wt(8, "60"), wt(13, "einkauf"), wt(13, "sanierung"), wt(1, "riesen"),
                  wt(5, "effizienz"), span_of([11])[1] - 0.9, wt(0, "leer") + 0.2] + [wt(*r[3]) for r in ROWS]
    ev["ticks"] = [wt(0, "40"), wt(1, "3"), wt(3, "4"), wt(4, "150"), wt(6, "40")]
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
