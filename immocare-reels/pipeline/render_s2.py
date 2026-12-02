"""Style 2 ("warm cinematic") renderer for ImmoCare4U reels.
Same timeline/audio as render.py; different look:
  warm full-colour grade + bloom + red-tinted vignette + grain, light leaks on cuts,
  mixed typography (Poppins / Anton / Caveat script), words on an arc around the head, vertical words,
  highlight box and design-tool bounding box, hand-drawn doodles, B&W moment, face collage,
  torn-paper transitions, AI-image inserts with stamped text, dark end card.

    WORK=... PLAN=... python3 render_s2.py SRC.mp4 OUT.mp4 [--preview t1,t2,...]
Plan extras (per card): layout = stack|arc|vertical|box|bbox, doodles=[dict(kind=spark|exclaim|underline, t=word)],
bw=True (black & white moment), collage=True (face pieces pop on each big word).
Plan extras (global): BROLL = dict(rent="path.png", pin="path.png") AI images for those inserts.
"""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import (W, H, ORANGE, FPS, TL, T_MAIN, T_TOTAL, INS, insert_at, seg_at, crop_box, MASKS, SW, SH,
                    ease_out, back_out, paste_center, wout, words, word_time, src_to_out, src_time, plan, MGT,
                    FONTS, SITE, PILLS, LOGO_BIG, WORK)

WHITE = (255, 255, 255)
DARK = (22, 10, 6)
BROLL = {k: (v if os.path.isabs(v) else os.path.join(os.path.dirname(os.environ["PLAN"]), v))
         for k, v in getattr(plan, "BROLL", {}).items()}

def font(name, size):
    f = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
    if name == "Caveat":
        f.set_variation_by_name("Bold")
    return f

# face size per segment (for collage / doodle placement)
_faces = {int(k): v for k, v in json.load(open(os.path.join(WORK, "faces.json"))).items()}
for seg in TL:
    pts = [v for k, v in _faces.items() if seg["src_s"] * 30 - 10 <= k <= seg["src_e"] * 30 + 10]
    seg["fw"] = float(np.median([p[2] for p in pts])) if pts else SW * 0.25

# ---------------------------------------------------------------- look
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = ((xx - W / 2) / (W * 0.60)) ** 2 + ((yy - H * 0.45) / (H * 0.60)) ** 2
VIG = np.clip(1.0 - 0.62 * np.clip(rr - 0.22, 0, None), 0.25, 1.0)[..., None]
VIG_TINT = np.array([0.30, 0.04, 0.02], np.float32)
rng = np.random.default_rng(5)
GRAIN = [rng.normal(0, 0.022, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
BG_BLUR = getattr(plan, "BG_BLUR", 1.0)

def look2(rgb_u8, mask_f, bw=False):
    f = rgb_u8.astype(np.float32) / 255.0
    g = (f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114)[..., None]
    subj = g + (f - g) * 1.32
    subj = 0.5 + (subj - 0.5) * 1.10
    small = Image.fromarray(rgb_u8).resize((W // 4, H // 4), Image.BILINEAR)
    if BG_BLUR > 0:
        small = small.filter(ImageFilter.GaussianBlur(BG_BLUR))
    b = np.asarray(small.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
    bg_g = b.mean(axis=2, keepdims=True)
    bg = (bg_g + (b - bg_g) * 0.95) * 0.86
    m = mask_f[..., None]
    out = bg * (1 - m) + subj * m
    out[..., 0] *= 1.06; out[..., 1] *= 0.99; out[..., 2] *= 0.88          # warm
    if bw:
        gg = (out[..., 0] * 0.299 + out[..., 1] * 0.587 + out[..., 2] * 0.114)[..., None]
        out = np.repeat(0.5 + (gg - 0.5) * 1.25, 3, axis=2)
    # bloom
    hi = np.clip(out - 0.72, 0, 1)
    hs = Image.fromarray((np.clip(hi * 3, 0, 1) * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5))
    bloom = np.asarray(hs.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
    out = out + bloom * np.array([0.30, 0.20, 0.12], np.float32)
    out = out * VIG + (1 - VIG) * VIG_TINT * (0 if bw else 1)
    gr = GRAIN[int(rng.integers(0, len(GRAIN)))]
    out = out + np.repeat(np.repeat(gr, 2, axis=0), 2, axis=1)
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def frame2(src_rgb, src_idx, seg, t, bw=False):
    box = crop_box(seg, t)
    im = Image.fromarray(src_rgb).resize((W, H), Image.BILINEAR, box=box)
    rgb = np.asarray(im)
    if MASKS is not None:
        mk = Image.fromarray(np.asarray(MASKS[min(src_idx, len(MASKS) - 1)]))
        sc = mk.width / SW
        mk = mk.resize((W, H), Image.BILINEAR, box=tuple(v * sc for v in box)).filter(ImageFilter.GaussianBlur(4))
        mf = np.asarray(mk).astype(np.float32) / 255.0
    else:
        mf = np.ones((H, W), np.float32)
    sx = W / (box[2] - box[0])
    face = ((seg["fx"] - box[0]) * sx, (seg["fy"] - box[1]) * sx, seg["fw"] * sx)
    return look2(rgb, mf, bw), mf, face

# ---------------------------------------------------------------- text
STYLE2 = {
    "s": dict(font="Poppins-Medium", size=66, color=WHITE, glow=WHITE, maxw=960),
    "B": dict(font="Anton-Regular", size=220, color=ORANGE, glow=None, maxw=980),
    "O": dict(font="Caveat", size=170, color=WHITE, glow=ORANGE, maxw=960),
    "T2": dict(font="Anton-Regular", size=270, color=WHITE, glow=ORANGE, maxw=1000),
}

def sprite(text, style, size=None, color=None):
    st = STYLE2[style]
    f = font(st["font"], size or st["size"])
    x0, y0, x1, y1 = f.getbbox(text, anchor="ls")
    pad = 50
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((pad - x0, pad - y0), text, font=f, fill=(color or st["color"]) + (255,), anchor="ls")
    a = layer.getchannel("A")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.75)))
    out.alpha_composite(sh, (0, 5))
    if st["glow"]:
        gl = Image.new("RGBA", (w, h), st["glow"] + (0,)); gl.putalpha(a.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.55)))
        out.alpha_composite(gl)
    out.alpha_composite(layer)
    return out, (pad - x0, pad - y0), f

def fit(style, texts):
    st = STYLE2[style]
    size = st["size"]
    while size > 40:
        f = font(st["font"], size)
        if sum(f.getlength(t) for t in texts) + f.getlength(" ") * (len(texts) - 1) <= st["maxw"]:
            return size
        size -= 6
    return size

def box_sprite(text):
    """White Anton word on an orange highlight box."""
    spr, _, f = sprite(text, "B", size=fit("B", [text]), color=WHITE)
    w, h = spr.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((36, 40, w - 36, h - 30), 14, fill=ORANGE + (255,))
    out.alpha_composite(spr)
    return out

class Card:
    def __init__(self, c):
        self.c = c
        self.layout = c.get("layout", "stack")
        self.els = []          # dict(spr, x, y (centre), rot, t, style, anchor)
        self.build()
        self.start = min(e["t"] for e in self.els)

    def build(self):
        c = self.c
        lines = []
        for style, ws in c["lines"]:
            texts = [w for w, _ in ws]
            size = fit(style, texts)
            lines.append((style, ws, size))
        # arc layout: small words go on an arc around the head, the rest stacks low
        arc_lines = [l for l in lines if l[0] == "s"] if self.layout == "arc" else []
        stack_lines = [l for l in lines if l not in arc_lines]
        if self.layout == "vertical":
            stack_lines = [l for l in lines if l[0] != "B"]
            for style, ws, size in [l for l in lines if l[0] == "B"]:
                for txt, idx in ws:
                    spr = sprite(txt, "B", size=300)[0].rotate(90, expand=True, resample=Image.BICUBIC)
                    self.els.append(dict(spr=spr, x=150, y=1050, t=wout(idx) - 0.04, style="B", anchor="frame"))
        # stack (centre column, bottom at y=1610)
        metrics = []
        for style, ws, size in stack_lines:
            f = font(STYLE2[style]["font"], size)
            bbs = [f.getbbox(w, anchor="ls") for w, _ in ws]
            metrics.append((style, ws, size, f, -min(b[1] for b in bbs), max(b[3] for b in bbs)))
        gap = 6
        total = sum(a + d for *_, a, d in metrics) + gap * max(0, len(metrics) - 1)
        y = 1610 - total
        for style, ws, size, f, asc, desc in metrics:
            base = y + asc
            texts = [w for w, _ in ws]
            space = f.getlength(" ")
            widths = [f.getlength(t) for t in texts]
            x = W / 2 - (sum(widths) + space * (len(texts) - 1)) / 2
            for (txt, idx), wd in zip(ws, widths):
                if style == "B" and self.layout == "box":
                    spr = box_sprite(txt)
                    off = (50 - f.getbbox(txt, anchor="ls")[0], 50 - f.getbbox(txt, anchor="ls")[1])
                else:
                    spr, off, _ = sprite(txt, style, size=size)
                cx = x - off[0] + spr.width / 2
                cy = base - off[1] + spr.height / 2
                self.els.append(dict(spr=spr, x=cx, y=cy, t=wout(idx) - 0.04, style=style, anchor="frame",
                                     bounds=(x, base - asc, x + wd, base + desc)))
                x += wd + space
            y += asc + desc + gap
        # arc words
        for style, ws, size in arc_lines:
            f = font(STYLE2[style]["font"], 86)
            texts = [w for w, _ in ws]
            widths = [f.getlength(t) for t in texts]
            space = f.getlength("  ")
            r = 330
            span = (sum(widths) + space * (len(texts) - 1)) / r * 0.62   # words sit on a tight arc around the head
            a = -math.pi / 2 - span / 2
            for (txt, idx), wd in zip(ws, widths):
                ang = a + (wd / 2) / r * 0.62
                spr = sprite(txt, "s", size=86)[0].rotate(-math.degrees(ang + math.pi / 2), expand=True, resample=Image.BICUBIC)
                self.els.append(dict(spr=spr, ang=ang, r=r, t=wout(idx) - 0.04, style="s", anchor="face"))
                a += (wd + space) / r * 0.62

    def big_el(self):
        bs = [e for e in self.els if e["style"] in ("B", "T2") and "bounds" in e]
        return bs[-1] if bs else None

def place(e, face):
    if e["anchor"] == "face":
        fx, fy, fw = face
        rad = fw * 0.95                                   # just outside the head outline
        hx, hy = fx, fy - fw * 0.2
        x, y = hx + rad * math.cos(e["ang"]), hy + rad * 1.05 * math.sin(e["ang"])
        return min(max(x, 90), W - 90), max(y, 120)
    return e["x"], e["y"]

def draw_els(canvas, card, t, face):
    for e in card.els:
        dt = t - e["t"]
        if dt < 0:
            continue
        big = e["style"] in ("B", "T2", "O")
        p = ease_out(dt / (0.2 if big else 0.12))
        x, y = place(e, face)
        spr = e["spr"]
        if p < 1:
            s0 = 1.45 if big else 1.15
            sc = s0 - (s0 - 1) * p
            if 9 * (1 - p) > 0.6:
                spr = spr.filter(ImageFilter.GaussianBlur(9 * (1 - p)))
            spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
            spr.putalpha(spr.getchannel("A").point(lambda v: int(v * p)))
        canvas.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
    # design-tool bounding box around the big word
    if card.layout == "bbox":
        e = card.big_el()
        if e:
            q = ease_out((t - e["t"] - 0.12) / 0.2)
            if q > 0:
                x0, y0, x1, y1 = e["bounds"]
                x0, y0, x1, y1 = x0 - 18, y0 - 14, x1 + 18, y1 + 18
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                x0, x1 = cx - (cx - x0) * q, cx + (x1 - cx) * q
                d = ImageDraw.Draw(canvas)
                d.rectangle((x0, y0, x1, y1), outline=ORANGE + (255,), width=4)
                for hx, hy in [(x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)]:
                    d.rectangle((hx - 9, hy - 9, hx + 9, hy + 9), fill=WHITE + (255,), outline=ORANGE + (255,), width=3)

# ---------------------------------------------------------------- doodles
def stroke(d, pts, p, width, col):
    if p <= 0 or len(pts) < 2:
        return
    n = max(2, int(len(pts) * min(p, 1)))
    d.line([tuple(map(float, q)) for q in pts[:n]], fill=col + (255,), width=width, joint="curve")
    d.ellipse((pts[n - 1][0] - width / 2, pts[n - 1][1] - width / 2, pts[n - 1][0] + width / 2, pts[n - 1][1] + width / 2), fill=col + (255,))

def draw_doodle(canvas, dd, t, face, card):
    t0 = wout(dd["t"]) - 0.02
    p = (t - t0) / 0.28
    if p <= 0:
        return
    d = ImageDraw.Draw(canvas)
    fx, fy, fw = face
    if dd["kind"] == "spark":
        ox, oy = min(fx + fw * 0.62, W - 170), max(fy - fw * 0.72, 170)
        for i, a in enumerate((-70, -40, -12)):
            r0, r1 = 25, 150
            ang = math.radians(a)
            pts = [(ox + (r0 + (r1 - r0) * s) * math.cos(ang), oy + (r0 + (r1 - r0) * s) * math.sin(ang)) for s in np.linspace(0, 1, 12)]
            stroke(d, pts, p * 1.4 - i * 0.2, 13, ORANGE)
    elif dd["kind"] == "exclaim":
        ox, oy = min(fx + fw * 0.7, W - 140), max(fy - fw * 0.45, 260)
        for i, dx in enumerate((0, 48)):
            pts = [(ox + dx + 6 * s, oy - 110 + 110 * s) for s in np.linspace(0, 1, 10)]
            stroke(d, pts, p * 1.3 - i * 0.25, 13, ORANGE)
            if p * 1.3 - i * 0.25 > 1:
                d.ellipse((ox + dx + 1, oy + 22, ox + dx + 19, oy + 40), fill=ORANGE + (255,))
    elif dd["kind"] == "underline":
        es = [e for e in card.els if "bounds" in e]
        if not es:
            return
        x0, _, x1, y1 = es[-1]["bounds"]
        pts = [(x0 + (x1 - x0) * s, y1 + 26 + 10 * math.sin(s * math.pi * 3)) for s in np.linspace(0, 1, 40)]
        stroke(d, pts, p, 9, ORANGE)

# ---------------------------------------------------------------- face collage
def collage(canvas, base_rgb, face, times, t):
    fx, fy, fw = face
    rects = [((fx - fw * 0.1, fy - fw * 0.2), (fw * 1.0, fw * 0.4), (210, 330), -4),    # eyes  -> top left
             ((fx, fy + fw * 0.38), (fw * 0.7, fw * 0.34), (870, 350), 5),           # mouth -> top right
             ((fx + fw * 0.2, fy - fw * 0.15), (fw * 0.55, fw * 0.5), (880, 760), -3)]  # eye   -> right
    src = Image.fromarray(base_rgb)
    for (c, sz, pos, rot), t0 in zip(rects, times):
        dt = t - t0
        if dt < 0:
            continue
        q = back_out(dt / 0.22)
        x0, y0 = c[0] - sz[0] / 2, c[1] - sz[1] / 2
        piece = src.crop((int(x0), int(y0), int(x0 + sz[0]), int(y0 + sz[1])))
        k = 360 / max(piece.width, 1)
        piece = piece.resize((max(1, int(piece.width * k)), max(1, int(piece.height * k))), Image.BILINEAR)
        piece = ImageOps.expand(piece, border=8, fill=WHITE).convert("RGBA").rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", piece.size, (0, 0, 0, 0)); sh.putalpha(piece.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.6)))
        s = max(0.05, q)
        for im, off in ((sh, 10), (piece, 0)):
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            canvas.alpha_composite(im2, (int(pos[0] - im2.width / 2 + off), int(pos[1] - im2.height / 2 + off)))

# ---------------------------------------------------------------- light leaks
def leak_sprite():
    g = Image.new("L", (W // 6, H // 6), 0)
    ImageDraw.Draw(g).ellipse((-40, -60, W // 6 * 0.75, H // 6 * 0.45), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(28)).resize((W, H), Image.BILINEAR)
    im = Image.new("RGBA", (W, H), (255, 110, 30, 0)); im.putalpha(g)
    return im
LEAK = leak_sprite()
LEAK_R = LEAK.transpose(Image.FLIP_LEFT_RIGHT)
CUTS = [s["out_s"] for s in TL[1:]]

def leaks(canvas, t):
    for k, c in enumerate(CUTS):
        d = t - c
        if 0 <= d < 0.35:
            a = 0.55 * (1 - d / 0.35)
            L = LEAK if k % 2 else LEAK_R
            l2 = L.copy(); l2.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
            canvas.alpha_composite(l2)

# ---------------------------------------------------------------- inserts (dark / AI b-roll)
def logo_white():
    lg = LOGO_BIG.copy()
    a = np.asarray(lg).astype(np.int16)
    dark = (a[..., 0] < 90) & (a[..., 1] < 90) & (a[..., 2] < 90)
    a[dark, :3] = 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")
LOGO_W = logo_white()

def dark_bg(t, glow=(0.5, 0.42)):
    im = Image.new("RGBA", (W, H), DARK + (255,))
    g = Image.new("L", (W // 8, H // 8), 0)
    cx, cy = W // 8 * glow[0], H // 8 * glow[1]
    r = 70 + 6 * math.sin(t * 3)
    ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), fill=150)
    g = g.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BILINEAR)
    o = Image.new("RGBA", (W, H), (230, 90, 20, 0)); o.putalpha(g)
    im.alpha_composite(o)
    return im

TAG2 = sprite(MGT["tagline"], "s", size=40)[0]
def mg_logo2(t, d):
    im = dark_bg(t)
    t = t * 1.35
    p = ease_out(t / 0.5)
    lg = LOGO_W.copy()
    wipe = Image.new("L", lg.size, 0)
    ImageDraw.Draw(wipe).rectangle((0, 0, max(int((lg.width + 120) * p) - 60, 0), lg.height), fill=255)
    wipe = wipe.filter(ImageFilter.GaussianBlur(18))
    lg.putalpha(Image.fromarray((np.asarray(lg.getchannel("A")).astype(np.float32) * np.asarray(wipe) / 255).astype(np.uint8)))
    sc = 1.12 - 0.12 * ease_out(t / 0.7)
    paste_center(im, lg, W / 2, 860, scale=sc)
    q = ease_out((t - 0.35) / 0.3)
    if q > 0:     # design-tool selection around the logo
        bw_, bh_ = lg.width * sc / 2 + 30, lg.height * sc / 2 + 24
        x0, x1 = W / 2 - bw_ * q, W / 2 + bw_ * q
        y0, y1 = 860 - bh_, 860 + bh_
        dd = ImageDraw.Draw(im)
        dd.rectangle((x0, y0, x1, y1), outline=ORANGE + (255,), width=4)
        for hx, hy in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            dd.rectangle((hx - 10, hy - 10, hx + 10, hy + 10), fill=WHITE + (255,), outline=ORANGE + (255,), width=3)
    q = ease_out((t - 0.6) / 0.35)
    if q > 0:
        paste_center(im, TAG2, W / 2, 1120 + 25 * (1 - q), alpha=q)
    return im

_broll_cache = {}
def broll(name, t, d):
    if name not in _broll_cache:
        p = BROLL.get(name)
        if p and os.path.exists(p):
            im = Image.open(p).convert("RGB")
            s = max(W / im.width, H / im.height) * 1.12
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            _broll_cache[name] = im
        else:
            _broll_cache[name] = None
    src = _broll_cache[name]
    if src is None:
        return dark_bg(t)
    z = 1.0 + 0.08 * min(t / max(d, 0.1), 1)
    cw = src.width / 1.12 / z
    ch = cw * H / W
    x0, y0 = (src.width - cw) / 2, (src.height - ch) / 2
    fr = src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    fr = Image.fromarray(look2(np.asarray(fr), np.ones((H, W), np.float32)))
    return fr.convert("RGBA")

def stamp(im, spr, x, y, t, t0, rot=-4):
    dt = t - t0
    if dt < 0:
        return
    p = ease_out(dt / 0.18)
    s = 1.7 - 0.7 * p
    r = spr.rotate(rot, expand=True, resample=Image.BICUBIC)
    r = r.resize((max(1, int(r.width * s)), max(1, int(r.height * s))), Image.BILINEAR)
    r.putalpha(r.getchannel("A").point(lambda v: int(v * min(1, dt / 0.08))))
    im.alpha_composite(r, (int(x - r.width / 2), int(y - r.height / 2)))

RENT_S = sprite(MGT["rent_small"], "O", size=150)[0]
RENT_B = sprite(MGT["rent_big"], "B", size=fit("B", [MGT["rent_big"]]))[0]
def mg_rent2(t, d):
    im = broll("rent", t, d)
    paste_center(im, RENT_S, W / 2, 360, alpha=ease_out(t / 0.2), scale=1.2 - 0.2 * ease_out(t / 0.2))
    stamp(im, RENT_B, W / 2, 560, t, 0.12)
    xs = [(W / 2 - 250, 1500), (W / 2 + 230, 1500), (W / 2 - 230, 1630), (W / 2 + 250, 1630)]
    for k, (pill, (x, y)) in enumerate(zip(PILLS, xs)):
        pt = 0.45 + 0.1 * k
        pp = back_out((t - pt) / 0.3)
        if pp > 0:
            paste_center(im, pill, x, y, alpha=min(1, (t - pt) / 0.1), scale=max(0.05, pp))
    return im

PIN_B = sprite(MGT["pin_big"], "T2", size=230)[0]
PIN_A = sprite(MGT["pin_accent"], "O", size=170)[0]
def mg_pin2(t, d):
    im = broll("pin", t, d)
    t = t * 1.3
    stamp(im, PIN_B, W / 2, 330, t, 0.0, rot=-3)
    q = ease_out((t - 0.12) / 0.22)
    if q > 0:
        paste_center(im, PIN_A, W / 2 + 40, 520, alpha=q, scale=1.2 - 0.2 * q)
    gx, gy = W / 2, 1180
    dp = min(max((t - 0.1) / 0.4, 0), 1)
    if t > 0.1:
        yoff = -700 * (1 - (dp / 0.6) ** 2) if dp < 0.6 else -60 * math.sin(math.pi * (dp - 0.6) / 0.4) * (1 - (dp - 0.6) / 0.4)
        im.alpha_composite(R.PIN, (int(gx - R.PIN.width / 2), int(gy - R.PIN.height + yoff)))
    lp = back_out((t - 0.55) / 0.3)
    if lp > 0:
        paste_center(im, R.LABEL, gx, gy + 170, alpha=min(1, (t - 0.55) / 0.1), scale=max(0.05, lp))
    return im

MG2 = dict(logo=mg_logo2, rent=mg_rent2, pin=mg_pin2, title=R.mg_title)

def tear(base, top, p, seed=3):
    """Torn-paper reveal: top shows through a horizontal strip that opens from the middle."""
    r = random.Random(seed)
    half = p * H * 0.62
    xs = np.linspace(0, W, 28)
    up = [H / 2 - half + r.uniform(-28, 28) for _ in xs]
    dn = [H / 2 + half + r.uniform(-28, 28) for _ in xs]
    m = Image.new("L", (W, H), 0)
    poly = list(zip(xs, up)) + list(zip(xs[::-1], dn[::-1]))
    ImageDraw.Draw(m).polygon(poly, fill=255)
    edge = Image.new("L", (W, H), 0)
    de = ImageDraw.Draw(edge)
    de.line(list(zip(xs, up)), fill=255, width=16); de.line(list(zip(xs, dn)), fill=255, width=16)
    out = base.copy()
    t2 = top.copy(); t2.putalpha(m)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(edge.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.7)))
    out.alpha_composite(t2)
    out.alpha_composite(sh)
    paper = Image.new("RGBA", (W, H), (246, 240, 230, 0)); paper.putalpha(edge)
    out.alpha_composite(paper)
    return out

# ---------------------------------------------------------------- end card
URL2 = sprite(MGT["url"], "s", size=58)[0]
def end2(t):
    dt = t - T_MAIN
    im = dark_bg(dt)
    p = ease_out(dt / 0.45)
    paste_center(im, LOGO_W, W / 2, 800, alpha=p, scale=0.82 + 0.06 * p, blur=8 * (1 - p))
    q = ease_out((dt - 0.3) / 0.35)
    if q > 0:
        paste_center(im, URL2, W / 2, 1080 + 20 * (1 - q), alpha=q)
    q = ease_out((dt - 0.4) / 0.4)
    if q > 0:
        ImageDraw.Draw(im).rounded_rectangle((W / 2 - 130 * q, 1005, W / 2 + 130 * q, 1013), 4, fill=ORANGE + (255,))
    return im

# ---------------------------------------------------------------- compose
CARDS2 = [Card(c) for c in plan.CARDS]
for i, cd in enumerate(CARDS2):
    last = max(src_to_out(word_time(idx) if isinstance(idx, str) else words[int(idx)]["e"], TL)
               for _, ws in cd.c["lines"] for _, idx in ws)
    nxt = CARDS2[i + 1].start if i + 1 < len(CARDS2) else T_MAIN
    cd.end = min(nxt, last + 0.7)
CARDS2[-1].end = T_MAIN - 0.15

def video_frame(src_rgb, src_idx, t):
    seg = seg_at(t)
    card = next((c for c in CARDS2 if c.start <= t < c.end), None)
    bw = bool(card and card.c.get("bw"))
    base, mf, face = frame2(src_rgb, src_idx, seg, t, bw=bw)
    canvas = Image.fromarray(base).convert("RGBA")
    if t < 0.4:      # opening: white glow on the person fading out
        a = (1 - t / 0.4) ** 1.5
        glow = Image.fromarray((np.clip(mf * 1.4, 0, 1) * 255 * a).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
        wl = Image.new("RGBA", (W, H), (255, 250, 240, 0)); wl.putalpha(glow)
        canvas.alpha_composite(wl)
    leaks(canvas, t)
    if card:
        if card.c.get("collage"):
            times = [e["t"] for e in card.els if e["style"] in ("B", "T2")]
            collage(canvas, base, face, times, t)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_els(layer, card, t, face)
        for dd in card.c.get("doodles", []):
            draw_doodle(layer, dd, t, face, card)
        fo = (card.end - t) / 0.08
        if fo < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * max(fo, 0))))
        canvas.alpha_composite(layer)
    return canvas

def compose2(src_rgb, src_idx, t):
    if t >= T_MAIN:
        im = end2(t)
        fl = 1 - (t - T_MAIN) / 0.2
        if fl > 0:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 140, 60, int(200 * fl))))
        return np.asarray(im.convert("RGB"))
    ins = insert_at(t)
    R._CUR_T[0] = t
    if ins:
        lt = t - ins["s"]
        im = MG2[ins["kind"]](lt, ins["e"] - ins["s"])
        if ins["kind"] in ("rent", "pin") and lt < 0.32:
            prev_ins = next((j for j in INS if abs(j["e"] - ins["s"]) < 0.02), None)
            under = MG2[prev_ins["kind"]](t - prev_ins["s"], prev_ins["e"] - prev_ins["s"]) if prev_ins else video_frame(src_rgb, src_idx, t)
            im = tear(under, im, ease_out(lt / 0.32))
        elif lt < 0.18:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 120, 40, int(170 * (1 - lt / 0.18)))))
        return np.asarray(im.convert("RGB"))
    canvas = video_frame(src_rgb, src_idx, t)
    d = t - T_MAIN
    if -0.1 <= d < 0:
        canvas.alpha_composite(Image.new("RGBA", (W, H), (255, 140, 60, int(200 * (d + 0.1) / 0.1))))
    return np.asarray(canvas.convert("RGB"))

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    json.dump(R.events(), open(os.path.join(WORK, "events.json"), "w"), indent=1)
    if len(sys.argv) > 3 and sys.argv[3] == "--preview":
        ts = [float(x) for x in sys.argv[4].split(",")]
        os.makedirs(out, exist_ok=True)
        for t in ts:
            st = src_time(t)
            if st is None:
                rgb, idx = np.zeros((SH, SW, 3), np.uint8), 0
            else:
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", src, "-frames:v", "1", "-vf", "fps=30",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                rgb, idx = np.frombuffer(raw[:SW * SH * 3], np.uint8).reshape(SH, SW, 3), int(round(st * FPS))
            Image.fromarray(compose2(rgb, idx, t)).resize((360, 640)).save(os.path.join(out, f"p_{t:05.2f}.jpg"))
        print("preview done; main", round(T_MAIN, 2), "inserts", [(i["kind"], round(i["s"], 2), round(i["e"], 2)) for i in INS])
        sys.exit()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fsize = SW * SH * 3
    cur_idx, cur = -1, np.zeros((SH, SW, 3), np.uint8)
    n = int(round(T_TOTAL * FPS))
    for i in range(n):
        t = i / FPS
        st = src_time(t)
        if st is not None:
            want = int(round(st * FPS))
            while cur_idx < want:
                buf = dec.stdout.read(fsize)
                if len(buf) < fsize:
                    break
                cur = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
                cur_idx += 1
        enc.stdin.write(compose2(cur, max(cur_idx, 0), t).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{n}", flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()
    print("done", out)
