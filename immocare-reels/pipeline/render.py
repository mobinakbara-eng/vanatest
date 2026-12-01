"""ImmoCare4U reel renderer.  WORK=... PLAN=... python3 render.py SRC.mp4 OUT.mp4 [--preview t1,t2,...]"""
import sys, os, json, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import *

FONTS = os.path.join(ASSETS, "fonts")
SITE = os.path.join(ASSETS, "brand")
BG_BLUR = getattr(plan, "BG_BLUR", 1.3)
MGT = dict(rent_small="kurze", rent_big="VERMIETUNGEN", pin_big="KOMMT", pin_accent="vorbei!",
           pin_label="Einstein Kaffee", pin_sub="Berlin", title_big="", title_accent="",
           tagline="Kurzzeitvermietung · Verwaltung · Berlin", url="immocare4u.com")
MGT.update(getattr(plan, "MG_TEXT", {}))
def _src_size():
    src = next((a for a in sys.argv[1:] if a.endswith((".mp4", ".mov", ".MOV", ".m4v"))), os.path.join(WORK, "source.mp4"))
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                        "-of", "json", src], capture_output=True, text=True).stdout
    st = json.loads(o)["streams"][0]
    w, h = st["width"], st["height"]
    rot = abs(int(next((d.get("rotation", 0) for d in st.get("side_data_list", []) if "rotation" in d), 0)))
    return (h, w) if rot in (90, 270) else (w, h)
SW, SH = _src_size()
# largest 9:16 window that fits the source = the "wide" shot (zoom 1.0)
BASE_W = min(SW, SH * 9 / 16)
BASE_H = BASE_W * 16 / 9
INK = (10, 10, 10)
MIST = (244, 244, 245)
import datetime
MONTH = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September",
         "Oktober", "November", "Dezember"][datetime.date.today().month - 1]

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)

def ease_out(p):
    p = min(max(p, 0), 1)
    return 1 - (1 - p) ** 3

def back_out(p, c=1.9):
    p = min(max(p, 0), 1)
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

# ---------------------------------------------------------------- timeline
TL, T_MAIN = build_timeline()
T_TOTAL = T_MAIN + END_CARD
faces = {int(k): v for k, v in json.load(open(os.path.join(WORK, "faces.json"))).items()}
for seg in TL:
    pts = [v for k, v in faces.items() if seg["src_s"] * 30 - 10 <= k <= seg["src_e"] * 30 + 10]
    seg["fx"] = float(np.median([p[0] for p in pts])) if pts else SW / 2
    seg["fy"] = float(np.median([p[1] for p in pts])) if pts else SH * 0.42

def seg_at(t):
    for s in TL:
        if s["out_s"] <= t < s["out_e"]:
            return s
    return TL[-1]

def wout(i):
    return src_to_out(word_time(i), TL)

INS = []
for ins in INSERTS:
    st = wout(ins["start"]) - 0.05
    en = st + ins["dur"] if "dur" in ins else wout(ins["until"]) - 0.05
    INS.append(dict(kind=ins["kind"], s=st, e=en, params=ins))

def insert_at(t):
    for i in INS:
        if i["s"] <= t < i["e"]:
            return i
    return None

MASKS = np.load(os.path.join(WORK, "masks_src.npy"), mmap_mode="r") if os.path.exists(os.path.join(WORK, "masks_src.npy")) else None

# ---------------------------------------------------------------- look: colour subject, faded + blurred background
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2
VIGNETTE = np.clip(1.0 - 0.5 * np.clip(rr - 0.25, 0, None), 0.4, 1.0)[..., None]

def crop_box(seg, t):
    dt = t - seg["out_s"]
    dur = seg["out_e"] - seg["out_s"]
    z = seg["z0"] + (seg["z1"] - seg["z0"]) * (dt / dur)
    z *= 1 + 0.07 * (1 - ease_out(dt / 0.2))            # impact punch on every cut
    for i in INS:                                         # punch when returning from an insert
        d = t - i["e"]
        if 0 <= d < 0.25:
            z *= 1 + 0.10 * (1 - ease_out(d / 0.25))
    cw, ch = BASE_W / z, BASE_H / z
    cx = min(max(seg["fx"], cw / 2), SW - cw / 2)
    top = min(max(seg["fy"] - 0.40 * ch, 0), SH - ch)
    return (cx - cw / 2, top, cx + cw / 2, top + ch)

def look(rgb_u8, mask_f):
    f = rgb_u8.astype(np.float32) / 255.0
    g = (f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114)[..., None]
    subj = g + (f - g) * 1.45                              # richer colour on him
    subj = 0.5 + (subj - 0.5) * 1.10
    subj[..., 0] *= 1.03; subj[..., 2] *= 0.97              # a touch warm
    small = Image.fromarray(rgb_u8).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(BG_BLUR))
    b = np.asarray(small.resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
    bg = b.mean(axis=2, keepdims=True)
    bg = bg + (b - bg) * 0.30                              # mostly faded background
    bg = bg * 0.78 + 0.03
    m = mask_f[..., None]
    out = bg * (1 - m) + subj * m
    out = np.clip(out * VIGNETTE, 0, 1)
    return (out * 255).astype(np.uint8)

def frame_for(src_rgb, src_idx, seg, t):
    box = crop_box(seg, t)
    im = Image.fromarray(src_rgb).resize((W, H), Image.BILINEAR, box=box)
    rgb = np.asarray(im)
    if MASKS is not None:
        mi = min(src_idx, len(MASKS) - 1)
        mk = Image.fromarray(np.asarray(MASKS[mi]))
        sc = mk.width / SW
        mk = mk.resize((W, H), Image.BILINEAR, box=tuple(v * sc for v in box)).filter(ImageFilter.GaussianBlur(4))
        mf = np.asarray(mk).astype(np.float32) / 255.0
    else:
        mf = np.ones((H, W), np.float32)
    return look(rgb, mf), mf

# ---------------------------------------------------------------- text sprites (as v1)
STYLE = {
    "s": dict(font="Poppins-SemiBold", size=60, color=(255, 255, 255), maxw=980),
    "B": dict(font="Poppins-Black", size=165, color=(255, 255, 255), maxw=980),
    "O": dict(font="Poppins-BlackItalic", size=130, color=ORANGE, maxw=980),
    "T": dict(font="Poppins-Black", size=230, color=(255, 255, 255), maxw=1010),
    "T2": dict(font="Poppins-Black", size=210, color=(255, 255, 255), maxw=1000),
}

def text_sprite(text, f, color, shadow=True):
    x0, y0, x1, y1 = f.getbbox(text, anchor="ls")
    pad = 40
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    org = (pad - x0, pad - y0)
    if isinstance(color, list):
        x = org[0]
        for run, col in color:
            d.text((x, org[1]), run, font=f, fill=col + (255,), anchor="ls")
            x += f.getlength(run)
    else:
        d.text(org, text, font=f, fill=color + (255,), anchor="ls")
    if shadow:
        a = layer.getchannel("A").filter(ImageFilter.GaussianBlur(14))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(min(255, v * 0.8))))
        sh2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh2.alpha_composite(sh, (0, 4))
        sh2.alpha_composite(layer)
        layer = sh2
    return layer, (pad - x0, pad - y0), x1 - x0

def fit_font(style, texts):
    st = STYLE[style]
    size = st["size"]
    while size > 30:
        f = font(st["font"], size)
        if sum(f.getlength(t) for t in texts) + f.getlength(" ") * (len(texts) - 1) <= st["maxw"]:
            return f
        size -= 4
    return font(st["font"], size)

def card_word_items(card):
    lines = []
    for style, ws in card["lines"]:
        texts = [w for w, _ in ws]
        f = fit_font(style, texts)
        bb = [f.getbbox(t, anchor="ls") for t in texts]
        lines.append((style, ws, f, -min(b[1] for b in bb), max(b[3] for b in bb)))
    gap = 18
    total_h = sum(top + bot for *_, top, bot in lines) + gap * (len(lines) - 1)
    y = 1600 - total_h if card["pos"] == "low" else card.get("top_y", 250)
    items = []
    for style, ws, f, top, bot in lines:
        base = y + top
        texts = [w for w, _ in ws]
        space = f.getlength(" ")
        widths = [f.getlength(t) for t in texts]
        x = W / 2 - (sum(widths) + space * (len(texts) - 1)) / 2
        for (txt, idx), wdt in zip(ws, widths):
            spr, (ox, oy), _ = text_sprite(txt, f, STYLE[style]["color"])
            items.append(dict(sprite=spr, x=x - ox, y=base - oy, t=wout(idx) - 0.04, style=style))
            x += wdt + space
        y += top + bot + gap
    return items

CARD_ITEMS = []
for c in CARDS:
    items = card_word_items(c)
    CARD_ITEMS.append(dict(card=c, items=items, start=min(it["t"] for it in items)))
for i, ci in enumerate(CARD_ITEMS):
    if ci["card"].get("same_time"):
        continue
    last_end = max(src_to_out(word_time(idx) if isinstance(idx, str) else words[int(idx)]["e"], TL)
                   for _, ws in ci["card"]["lines"] for _, idx in ws)
    nxts = [c["start"] for c in CARD_ITEMS[i + 1:] if not c["card"].get("same_time")]
    nxt = nxts[0] if nxts else T_MAIN
    ci["end"] = min(nxt, last_end + 0.7)
main_cards = [c for c in CARD_ITEMS if not c["card"].get("same_time")]
main_cards[-1]["end"] = T_MAIN - 0.15
for i, ci in enumerate(CARD_ITEMS):
    if ci["card"].get("same_time"):
        ci["end"] = CARD_ITEMS[i - 1]["end"]

def draw_items(canvas, items, t):
    for it in items:
        dt = t - it["t"]
        if dt < 0:
            continue
        big = it["style"] in ("B", "O", "T", "T2")
        p = ease_out(dt / (0.16 if big else 0.1))
        spr = it["sprite"]
        if p >= 1:
            canvas.alpha_composite(spr, (int(it["x"]), int(it["y"])))
            continue
        s0 = 1.3 if big else 1.12
        sc = s0 - (s0 - 1) * p
        r = 9 * (1 - p)
        if r > 0.6:
            spr = spr.filter(ImageFilter.GaussianBlur(r))
        nw, nh = max(1, int(spr.width * sc)), max(1, int(spr.height * sc))
        spr = spr.resize((nw, nh), Image.BILINEAR)
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * p)))
        cx = it["x"] + it["sprite"].width / 2
        cy = it["y"] + it["sprite"].height / 2
        canvas.alpha_composite(spr, (int(cx - nw / 2), int(cy - nh / 2)))

# ---------------------------------------------------------------- motion graphics
def mg_background(t, glow=(0.5, 0.42)):
    im = Image.new("RGBA", (W, H), MIST + (255,))
    d = ImageDraw.Draw(im)
    off = (t * 60) % 60
    for y in range(-60, H + 60, 60):
        for x in range(-60, W + 60, 60):
            d.ellipse((x + off - 3, y + off * 0.5 - 3, x + off + 3, y + off * 0.5 + 3), fill=(214, 214, 218, 255))
    g = Image.new("L", (W // 8, H // 8), 0)
    ImageDraw.Draw(g).ellipse((W // 8 * glow[0] - 60, H // 8 * glow[1] - 60, W // 8 * glow[0] + 60, H // 8 * glow[1] + 60), fill=70)
    g = g.filter(ImageFilter.GaussianBlur(25)).resize((W, H), Image.BILINEAR)
    o = Image.new("RGBA", (W, H), ORANGE + (0,))
    o.putalpha(g)
    im.alpha_composite(o)
    return im

LOGO_BIG = Image.open(os.path.join(SITE, "logo.png")).convert("RGBA")
LOGO_BIG = LOGO_BIG.resize((900, int(LOGO_BIG.height * 900 / LOGO_BIG.width)), Image.LANCZOS)

def paste_center(dst, spr, cx, cy, alpha=1.0, scale=1.0, blur=0):
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    else:
        spr = spr.copy()
    if blur > 0.5:
        spr = spr.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1:
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * max(alpha, 0))))
    dst.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

TAG = text_sprite(MGT["tagline"], font("Poppins-Medium", 40), (90, 92, 98), shadow=False)[0]

def mg_logo(t, d):
    im = mg_background(t)
    t = t * 1.35
    p = ease_out(t / 0.5)
    lg = LOGO_BIG.copy()
    # left-to-right wipe with soft edge
    wipe = Image.new("L", lg.size, 0)
    edge = int((lg.width + 120) * p) - 60
    dr = ImageDraw.Draw(wipe)
    dr.rectangle((0, 0, max(edge, 0), lg.height), fill=255)
    wipe = wipe.filter(ImageFilter.GaussianBlur(18))
    a = Image.fromarray((np.asarray(lg.getchannel("A")).astype(np.float32) * np.asarray(wipe) / 255).astype(np.uint8))
    lg.putalpha(a)
    paste_center(im, lg, W / 2, 820, scale=1.12 - 0.12 * ease_out(t / 0.7))
    q = ease_out((t - 0.45) / 0.35)
    if q > 0:
        ImageDraw.Draw(im).rounded_rectangle((W / 2 - 170 * q, 1040, W / 2 + 170 * q, 1050), 5, fill=ORANGE + (255,))
    q = ease_out((t - 0.6) / 0.35)
    if q > 0:
        paste_center(im, TAG, W / 2, 1120 + 25 * (1 - q), alpha=q)
    return im

def logo_pills():
    out = []
    lh = 64
    for n in ["airbnb", "booking", "expedia", "fewo"]:
        lg = Image.open(os.path.join(SITE, n + ".webp")).convert("RGBA")
        lg = lg.resize((int(lg.width * lh / lg.height), lh), Image.LANCZOS)
        pw, ph = lg.width + 56, lh + 40
        card = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
        sh = Image.new("L", card.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + pw, 26 + ph), 24, fill=60)
        card.putalpha(sh.filter(ImageFilter.GaussianBlur(12)))
        body = Image.new("RGBA", card.size, (0, 0, 0, 0))
        ImageDraw.Draw(body).rounded_rectangle((20, 20, 20 + pw, 20 + ph), 24, fill=(255, 255, 255, 255))
        card.alpha_composite(body)
        card.alpha_composite(lg, (20 + 28, 20 + 20))
        out.append(card)
    return out
PILLS = logo_pills()
T_KURZE = text_sprite(MGT["rent_small"], font("Poppins-BlackItalic", 120), ORANGE, shadow=False)[0]
T_VERM = text_sprite(MGT["rent_big"], font("Poppins-Black", 128), INK, shadow=False)[0]
F_CAL = font("Poppins-SemiBold", 34)
random.seed(4)
CAL_ORDER = list(range(35)); random.shuffle(CAL_ORDER)
CAL_FREE = set(CAL_ORDER[-5:])

def mg_rent(t, d):
    im = mg_background(t, glow=(0.5, 0.55))
    q = ease_out(t / 0.25)
    paste_center(im, T_KURZE, W / 2, 330, alpha=q, scale=1.2 - 0.2 * q, blur=8 * (1 - q))
    q2 = ease_out((t - 0.12) / 0.25)
    if q2 > 0:
        paste_center(im, T_VERM, W / 2, 470, alpha=q2, scale=1.2 - 0.2 * q2, blur=8 * (1 - q2))
    # calendar card
    cp = back_out((t - 0.1) / 0.35)
    if cp > 0:
        cw, chh = 820, 700
        card = Image.new("RGBA", (cw + 60, chh + 60), (0, 0, 0, 0))
        sh = Image.new("L", card.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + cw, 40 + chh), 40, fill=70)
        card.putalpha(sh.filter(ImageFilter.GaussianBlur(18)))
        dr = ImageDraw.Draw(card)
        dr.rounded_rectangle((30, 30, 30 + cw, 30 + chh), 40, fill=(255, 255, 255, 255))
        dr.text((80, 70), MONTH, font=font("Poppins-Bold", 46), fill=INK + (255,))
        for k, dn in enumerate(["M", "D", "M", "D", "F", "S", "S"]):
            dr.text((80 + k * 106 + 30, 160), dn, font=F_CAL, fill=(150, 150, 155, 255), anchor="mm")
        for idx in range(31):
            r, c = divmod(idx, 7)
            x0, y0 = 80 + c * 106, 200 + r * 102
            order = CAL_ORDER.index(idx)
            ft = 0.35 + order * 0.025
            fill_p = back_out((t - ft) / 0.18) if idx not in CAL_FREE else 0
            dr.rounded_rectangle((x0, y0, x0 + 90, y0 + 86), 18, fill=(240, 240, 242, 255))
            if fill_p > 0:
                s = 45 * fill_p
                cx, cy = x0 + 45, y0 + 43
                dr.rounded_rectangle((cx - s, cy - s * 0.955, cx + s, cy + s * 0.955), 18, fill=ORANGE + (255,))
            dr.text((x0 + 45, y0 + 43), str(idx + 1) if idx < 31 else "", font=F_CAL,
                    fill=((255, 255, 255, 255) if fill_p > 0.5 else (120, 120, 125, 255)), anchor="mm")
        paste_center(im, card, W / 2, 1050, alpha=min(1, (t - 0.1) / 0.12), scale=max(0.05, cp))
    # platform pills
    xs = [(W / 2 - 250, 1530), (W / 2 + 230, 1530), (W / 2 - 230, 1660), (W / 2 + 250, 1660)]
    for k, (pill, (x, y)) in enumerate(zip(PILLS, xs)):
        pt = 0.55 + 0.12 * k
        pp = back_out((t - pt) / 0.3)
        if pp > 0:
            paste_center(im, pill, x, y, alpha=min(1, (t - pt) / 0.1), scale=max(0.05, pp))
    return im

# map for the pin insert
def build_map():
    random.seed(11)
    m = Image.new("RGBA", (W + 300, H + 300), MIST + (255,))
    d = ImageDraw.Draw(m)
    for _ in range(9):
        y = random.randint(0, H + 300); d.line((0, y, W + 300, y + random.randint(-200, 200)), fill=(225, 225, 229, 255), width=random.choice([18, 26, 40]))
    for _ in range(7):
        x = random.randint(0, W + 300); d.line((x, 0, x + random.randint(-250, 250), H + 300), fill=(225, 225, 229, 255), width=random.choice([18, 26, 40]))
    d.line((0, 900, W + 300, 1350), fill=(214, 214, 219, 255), width=60)
    for _ in range(14):
        x, y = random.randint(0, W + 200), random.randint(0, H + 200)
        d.rounded_rectangle((x, y, x + random.randint(80, 220), y + random.randint(80, 220)), 16, fill=(234, 234, 237, 255))
    return m
MAP = build_map()
T_KOMMT = text_sprite(MGT["pin_big"], font("Poppins-Black", 150), INK, shadow=False)[0]
T_VORBEI = text_sprite(MGT["pin_accent"], font("Poppins-BlackItalic", 150), ORANGE, shadow=False)[0]

def pin_sprite(s=1.0):
    S = 4
    w, h = int(150 * S), int(210 * S)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = 70 * S
    cx, cy = w / 2, r + 5 * S
    d.polygon([(cx - r * 0.72, cy + r * 0.62), (cx + r * 0.72, cy + r * 0.62), (cx, h - 4 * S)], fill=ORANGE + (255,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ORANGE + (255,))
    d.ellipse((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42), fill=(255, 255, 255, 255))
    return im.resize((int(w / S * s), int(h / S * s)), Image.LANCZOS)
PIN = pin_sprite(1.3)

def label_card():
    f1, f2 = font("Poppins-Bold", 48), font("Poppins-Medium", 32)
    w = int(max(f1.getlength(MGT["pin_label"]), f2.getlength(MGT["pin_sub"])) + 90)
    im = Image.new("RGBA", (w + 40, 170 + 40), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + 160), 30, fill=80)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + 160), 30, fill=(255, 255, 255, 255))
    d.text((65, 92), MGT["pin_label"], font=f1, fill=INK + (255,), anchor="ls")
    d.text((65, 140), MGT["pin_sub"], font=f2, fill=(120, 120, 125, 255), anchor="ls")
    return im
LABEL = label_card()

def mg_pin(t, d):
    t = t * 1.3
    z = 1.0 + 0.06 * t / max(d, 0.1)
    mp = MAP.resize((int(MAP.width * z), int(MAP.height * z)), Image.BILINEAR)
    im = Image.new("RGBA", (W, H), MIST + (255,))
    im.alpha_composite(mp, (int(W / 2 - mp.width / 2), int(H / 2 - mp.height / 2)))
    q = ease_out(t / 0.22)
    paste_center(im, T_KOMMT, W / 2, 300, alpha=q, scale=1.25 - 0.25 * q, blur=8 * (1 - q))
    q2 = ease_out((t - 0.1) / 0.22)
    if q2 > 0:
        paste_center(im, T_VORBEI, W / 2, 470, alpha=q2, scale=1.25 - 0.25 * q2, blur=8 * (1 - q2))
    gx, gy = W / 2, 1180                                       # ground point of the pin
    # pulse rings
    for k in range(3):
        rp = ((t - 0.45 - k * 0.3) % 0.9) / 0.9 if t > 0.45 + k * 0.3 else -1
        if rp >= 0:
            rad = 30 + 170 * rp
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((gx - rad, gy - rad * 0.4, gx + rad, gy + rad * 0.4), outline=ORANGE + (int(200 * (1 - rp)),), width=6)
            im.alpha_composite(ring)
    # drop with bounce
    dp = min(max((t - 0.1) / 0.4, 0), 1)
    if t > 0.1:
        if dp < 0.6:
            yoff = -700 * (1 - (dp / 0.6) ** 2)
        else:
            u = (dp - 0.6) / 0.4
            yoff = -60 * math.sin(math.pi * u) * (1 - u)
        sq = 1.0
        shadow_s = 0.4 + 0.6 * (1 - min(abs(yoff) / 700, 1))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((gx - 60 * shadow_s, gy - 14 * shadow_s, gx + 60 * shadow_s, gy + 14 * shadow_s), fill=(0, 0, 0, int(70 * shadow_s)))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        im.alpha_composite(PIN, (int(gx - PIN.width / 2), int(gy - PIN.height + yoff)))
    lp = back_out((t - 0.55) / 0.3)
    if lp > 0:
        paste_center(im, LABEL, gx, gy + 170, alpha=min(1, (t - 0.55) / 0.1), scale=max(0.05, lp))
    return im

def mg_title(t, d):
    """Generic insert: big black headline + orange italic accent (MG_TEXT title_big / title_accent, or per-insert big/accent)."""
    im = mg_background(t)
    ins = insert_at_kind("title", t)
    big = (ins or {}).get("big", MGT["title_big"])
    acc = (ins or {}).get("accent", MGT["title_accent"])
    q = ease_out(t / 0.22)
    if big:
        spr = text_sprite(big, fit_font_custom("Poppins-Black", 170, big), INK, shadow=False)[0]
        paste_center(im, spr, W / 2, 860, alpha=q, scale=1.25 - 0.25 * q, blur=8 * (1 - q))
    q2 = ease_out((t - 0.12) / 0.22)
    if acc and q2 > 0:
        spr = text_sprite(acc, fit_font_custom("Poppins-BlackItalic", 150, acc), ORANGE, shadow=False)[0]
        paste_center(im, spr, W / 2, 1040, alpha=q2, scale=1.25 - 0.25 * q2, blur=8 * (1 - q2))
    return im

def fit_font_custom(name, size, text, maxw=960):
    while size > 40 and font(name, size).getlength(text) > maxw:
        size -= 6
    return font(name, size)

_CUR_T = [0.0]
def insert_at_kind(kind, lt):
    i = insert_at(_CUR_T[0])
    return i.get("params") if i and i["kind"] == kind else None

MG = dict(logo=mg_logo, rent=mg_rent, pin=mg_pin, title=mg_title)

# ---------------------------------------------------------------- end card
URL_SPR = text_sprite(MGT["url"], font("Poppins-Medium", 58), (58, 60, 65), shadow=False)[0]
def end_card(t):
    dt = t - T_MAIN
    im = mg_background(dt)
    p = ease_out(dt / 0.45)
    paste_center(im, LOGO_BIG, W / 2, 780, alpha=p, scale=0.82 + 0.06 * p, blur=8 * (1 - p))
    q = ease_out((dt - 0.3) / 0.35)
    if q > 0:
        paste_center(im, URL_SPR, W / 2, 1060 + 20 * (1 - q), alpha=q)
    q = ease_out((dt - 0.4) / 0.4)
    if q > 0:
        ImageDraw.Draw(im).rounded_rectangle((W / 2 - 130 * q, 990, W / 2 + 130 * q, 998), 4, fill=ORANGE + (255,))
    return im

# ---------------------------------------------------------------- compose
def compose(src_rgb, src_idx, t):
    if t >= T_MAIN:
        im = end_card(t)
        return np.asarray(im.convert("RGB"))
    ins = insert_at(t)
    _CUR_T[0] = t
    if ins:
        lt = t - ins["s"]
        im = MG[ins["kind"]](lt, ins["e"] - ins["s"])
        if lt < 0.1:                                   # punch in
            im = im.resize((int(W * (1.08 - 0.8 * lt)), int(H * (1.08 - 0.8 * lt))), Image.BILINEAR)
            im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(180 * (1 - lt / 0.1))))
            im.alpha_composite(fl)
        return np.asarray(im.convert("RGB"))
    seg = seg_at(t)
    base_rgb, mf = frame_for(src_rgb, src_idx, seg, t)
    canvas = Image.fromarray(base_rgb).convert("RGBA")
    for ci in CARD_ITEMS:
        if ci["start"] <= t < ci["end"]:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw_items(layer, ci["items"], t)
            fo = (ci["end"] - t) / 0.08
            if fo < 1:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * max(fo, 0))))
            canvas.alpha_composite(layer)
            if ci["card"].get("behind"):
                person = Image.fromarray(base_rgb).convert("RGBA")
                person.putalpha(Image.fromarray((np.clip(mf * 1.3 - 0.15, 0, 1) * 255).astype(np.uint8)))
                canvas.alpha_composite(person)
    d = t - T_MAIN
    if -0.1 <= d < 0:
        canvas.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (d + 0.1) / 0.1))))
    return np.asarray(canvas.convert("RGB"))

def src_time(t):
    if t >= T_MAIN:
        return None
    s = seg_at(t)
    return s["src_s"] + (t - s["out_s"]) * SPEED

def events():
    ev = dict(cuts=[s["out_s"] for s in TL[1:]], duration=T_TOTAL, main=T_MAIN, speed=SPEED,
              segments=[(s["src_s"], s["src_e"], s["out_s"]) for s in TL],
              inserts=[(i["kind"], i["s"], i["e"]) for i in INS])
    ev["sehr"] = [wout(28), wout(29), wout("@15.64")]
    ev["big_words"] = sorted(it["t"] + 0.04 for ci in CARD_ITEMS for it in ci["items"] if it["style"] in ("B", "O", "T2"))
    rent = next(i for i in INS if i["kind"] == "rent")
    ev["pills"] = [rent["s"] + 0.55 + 0.12 * k for k in range(4)]
    ev["cal"] = [rent["s"] + 0.35 + k * 0.025 for k in range(30)]
    pin = next(i for i in INS if i["kind"] == "pin")
    ev["pin_land"] = pin["s"] + 0.1 + 0.24
    ev["label"] = pin["s"] + 0.55
    ev["speech"] = [(wout(i), src_to_out(words[i]["e"], TL)) for i in range(len(words))]
    return ev

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    json.dump(events(), open(os.path.join(WORK, "events.json"), "w"), indent=1)
    if len(sys.argv) > 3 and sys.argv[3] == "--preview":
        ts = [float(x) for x in sys.argv[4].split(",")]
        os.makedirs(out, exist_ok=True)
        for t in ts:
            st = src_time(t)
            if st is None:
                rgb, idx = np.zeros((SH, SW, 3), np.uint8), 0
            else:
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", src, "-frames:v", "1",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                rgb, idx = np.frombuffer(raw[:SW * SH * 3], np.uint8).reshape(SH, SW, 3), int(round(st * FPS))
            Image.fromarray(compose(rgb, idx, t)).resize((360, 640)).save(os.path.join(out, f"p_{t:05.2f}.jpg"))
        print("preview done; main", round(T_MAIN, 2), "total", round(T_TOTAL, 2), "inserts", [(i["kind"], round(i["s"], 2), round(i["e"], 2)) for i in INS])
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
        enc.stdin.write(compose(cur, max(cur_idx, 0), t).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{n}", flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()
    print("done", out)
