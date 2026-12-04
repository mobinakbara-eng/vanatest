"""VANA reel, style 3 (user's reference 2026-12-04): STATIC wide camera, huge kinetic words in the upper half that sit
BEHIND the speaker (person mask), small words in front, floating cards that travel across behind him.
Reuses the edit (pieces, words, timings, side-card sprites) from vana_real.py.
python3 vana_s3.py WORK OUT.mp4 [--preview t1,t2,...]      (needs WORK/out_masks.npy from vana_masks.py)"""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "vana_real.py")).read().split('if __name__ == "__main__":')[0]
exec(compile(_src, "vana_real.py", "exec"))          # W, H, FPS, PIECES, RW, wt, span_of, PHRASES, fonts, cards …

_mp = os.path.join(WORK, "out_masks.npy")
MASKS = np.load(_mp, mmap_mode="r") if os.path.exists(_mp) else None
_sess = None
def live_mask(src_rgb):
    global _sess
    from rembg import remove, new_session
    if _sess is None: _sess = new_session("u2net_human_seg")
    return np.asarray(remove(Image.fromarray(src_rgb).resize((360, 644)), session=_sess, only_mask=True))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
GRAD = (1 - 0.10 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.30) / (H * 0.8)) ** 2, 0, 1))[..., None]

def base_layers(src_rgb, t):
    """static frame -> (background RGBA, person RGBA)"""
    im = Image.fromarray(src_rgb).resize((W, H), Image.LANCZOS)
    f = np.asarray(im).astype(np.float32) / 255
    mk = np.ascontiguousarray(MASKS[min(int(round(t * FPS)), len(MASKS) - 1)]) if MASKS is not None else live_mask(src_rgb)
    m = np.asarray(Image.fromarray(mk).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255
    # person: a touch more contrast + colour
    g = f.mean(2, keepdims=True)
    per = np.clip(0.5 + (g + (f - g) * 1.15 - 0.5) * 1.07, 0, 1)
    # background: lifted, cleaner, mildly soft, slightly desaturated, soft radial light
    bgi = Image.fromarray((f * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    b = np.asarray(bgi).astype(np.float32) / 255
    bg_g = b.mean(2, keepdims=True)
    b = bg_g + (b - bg_g) * 0.55
    b = np.clip((b * 1.06 + 0.03) * GRAD, 0, 1)
    bg = Image.fromarray((b * 255).astype(np.uint8)).convert("RGBA")
    pr = Image.fromarray((per * 255).astype(np.uint8)).convert("RGBA")
    pr.putalpha(Image.fromarray((np.clip(m[..., 0] * 1.15 - 0.08, 0, 1) * 255).astype(np.uint8)))
    return bg, pr

# ---------------------------------------------------------------- kinetic headlines
def blur_sprite(spr, r):
    if r < 0.5: return spr
    pad = int(r * 2.5)
    big = Image.new("RGBA", (spr.width + 2 * pad, spr.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(spr, (pad, pad))
    return big.filter(ImageFilter.GaussianBlur(r))

def place(dst, spr, cx, cy, alpha=1.0, scale=1.0, blur=0.0):
    if alpha <= 0.01: return
    if abs(scale - 1) > 0.003:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    spr = blur_sprite(spr, blur)
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), ) if cx - spr.width / 2 >= 0 and cy - spr.height / 2 >= 0 \
        else _paste_clip(dst, spr, int(cx - spr.width / 2), int(cy - spr.height / 2))

def _paste_clip(dst, spr, x, y):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + spr.width, dst.width), min(y + spr.height, dst.height)
    if x1 <= x0 or y1 <= y0: return
    dst.alpha_composite(spr.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def tight(spr):
    bb = spr.getbbox()
    return spr.crop(bb) if bb else spr

def big_word(txt, col, maxw=1000, maxh=300):
    f = font("IbarraRealNova", 400, "Bold")
    s = tight(text_sprite(txt, f, col))
    k = min(maxw / s.width, maxh / s.height, 1.0)
    return s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS)

def headlines():
    """per phrase: small words (front) + one huge key word (behind him)"""
    out = []
    ranges_fs = FS
    for k, ph in enumerate(PHRASES):
        t0 = ph[0][1] - 0.04
        t1 = min(ph[-1][1] + 0.75, PHRASES[k + 1][0][1] - 0.06) if k + 1 < len(PHRASES) else ph[-1][1] + 1.2
        if any(a - 0.05 <= t0 < b for a, b in ranges_fs): continue
        toks = [(disp(tok), ts) for tok, ts in ph]
        digs = [i for i, (w, _) in enumerate(toks) if any(c.isdigit() for c in w)]
        keys = [i for i, (tok, _) in enumerate(ph) if is_key(tok) and disp(tok) not in ("€", "%")]
        use = set(); big = None
        if digs:
            i = digs[-1]; w = toks[i][0]; use.add(i)
            if i + 1 < len(toks) and toks[i + 1][0] in ("€", "%"): w += " " + toks[i + 1][0]; use.add(i + 1)
            big = (w, toks[i][1])
        elif keys:
            i = keys[-1]; use.add(i); big = toks[i]
        if toks[0][0] == "Während":                                    # "3 bis 6 Monate" reads as one number
            big = ("3–6", toks[-1][1]); use = {len(toks) - 1}
        if toks[0][0] == "bis" and any(w == "6" for w, _ in toks):
            big = ("MONATE", [ts for w, ts in toks if w == "Monate"][0]); use = {i for i, (w, _) in enumerate(toks) if w in ("6", "Monate", "bis")}
        small = [x for i, x in enumerate(toks) if i not in use and x[0] not in ("€", "%")]
        out.append(dict(t0=t0, t1=t1, small=small, big=big, n=k))
    return out

COLS = [INK, TEAL, DBLUE]
HEAD_Y = 545          # big word centre: its lower part runs behind his head

def draw_headline(back, front, t, h):
    if not (h["t0"] <= t < h["t1"] + 0.2): return
    pout = ease((t - h["t1"]) / 0.18)
    # small words: one line, word-by-word blur-in, in front
    if h["small"]:
        f = font("Gabarito", 64 if h["big"] else 84, "Bold")
        sprs = [tight(text_sprite(w, f, INK)) for w, _ in h["small"]]
        gap = 22; total = sum(s.width for s in sprs) + gap * (len(sprs) - 1)
        k = min(1.0, 940 / total)
        x = W / 2 - total * k / 2
        y = 315 if h["big"] else 470
        for (w, ts), s in zip(h["small"], sprs):
            p = ease((t - ts + 0.05) / 0.16)
            sw = s.width * k
            place(front, s, x + sw / 2, y - 20 * (1 - p) - 40 * pout, alpha=p * (1 - pout), scale=k * (1.25 - 0.25 * p), blur=10 * (1 - p) + 14 * pout)
            x += sw + gap * k
    if h["big"]:
        w, ts = h["big"]
        col = TEAL if any(c.isdigit() for c in w) else COLS[h["n"] % 3]
        if w.upper().startswith("VANA"):
            spr = LOGO_IM.resize((900, int(LOGO_IM.height * 900 / LOGO_IM.width)), Image.LANCZOS)
        else:
            spr = big_word(w.upper() if len(w) <= 7 and w != "KfW" and not any(c.isdigit() for c in w) else w, col)
        p = ease((t - ts + 0.04) / 0.2)
        drift = 1 + 0.035 * max(t - ts, 0)                      # keeps moving while the camera stands still
        place(back, spr, W / 2, HEAD_Y - 30 * pout, alpha=p * (1 - pout), scale=(1.35 - 0.35 * p) * drift + 0.15 * pout,
              blur=22 * (1 - p) + 26 * pout)

# ---------------------------------------------------------------- floating cards that cross BEHIND him
def travel(t, t0, t1, side):
    """x position: fast in from `side`, slow beside him, then glide across behind him and out the other side"""
    u = (t - t0) / max(t1 - t0, 0.1)
    L = -side
    if u < 0.18:   x = L * 1.15 + (L * 0.54 - L * 1.15) * ease(u / 0.18)          # snap in to the hold position
    elif u < 0.70: x = L * 0.54 + (L * 0.46 - L * 0.54) * ((u - 0.18) / 0.52)    # slow drift
    else:          x = L * 0.46 + (-L * 1.3 - L * 0.46) * ((u - 0.70) / 0.30) ** 2  # accelerate across, behind him
    return W / 2 + x * W / 2

CARD_BEATS = [b for b in BEATS if b["side"]]

def draw_cards(back, front, t):
    for b in CARD_BEATS:
        t0, t1 = b["t0"], b["t1"] + 0.45
        if not (t0 <= t < t1): continue
        spr = b["fn"](t, b)
        spr = spr.resize((int(spr.width * 0.95), int(spr.height * 0.95)), Image.LANCZOS)
        x = travel(t, t0, t1, b["side"])
        u = (t - t0) / (t1 - t0)
        vel = abs(travel(min(t + 1 / FPS, t1), t0, t1, b["side"]) - x)
        tilt = -b["side"] * (4 + 4 * math.sin(6 * u))
        s = spr.rotate(tilt, resample=Image.BICUBIC, expand=True)
        place(back, s, x, 1000 + 30 * math.sin(3 * u), blur=min(vel / 10, 12))

# ---------------------------------------------------------------- full-screen number parts (he reads from the floor there)
def fs_frame(src_rgb, t):
    bg, pr = base_layers(src_rgb, t)
    bg.alpha_composite(pr)
    im = bg.filter(ImageFilter.GaussianBlur(28))
    a = np.asarray(im).astype(np.float32) * 0.4 + np.array(CREAM + (255,), np.float32) * 0.6
    im = Image.fromarray(a.astype(np.uint8))
    im.alpha_composite(fs_layer(t))
    return im

# ---------------------------------------------------------------- decoration: a few outline shapes floating near the words
def deco(front, t, h):
    if not h["big"] or not (h["t0"] <= t < h["t1"]): return
    d = ImageDraw.Draw(front)
    u = t - h["t0"]; p = ease(u / 0.25)
    for i, (dx, dy, r) in enumerate([(-430, -130, 16), (440, -40, 12), (-380, 120, 9)]):
        x = W / 2 + dx * (0.9 + 0.1 * p) + 8 * math.sin(2 * u + i); y = HEAD_Y + dy - 12 * u
        a = int(200 * p)
        if i == 1: d.rounded_rectangle((x - r, y - r, x + r, y + r), 5, outline=TEAL + (a,), width=4)
        else: d.ellipse((x - r, y - r, x + r, y + r), outline=INK + (a,), width=4)

HEADS = headlines()

def compose(src_rgb, t):
    for a, b in FS:
        if a <= t < b:
            return fs_frame(src_rgb, t)
    bg, pr = base_layers(src_rgb, t)
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for h in HEADS:
        draw_headline(back, front, t, h); deco(front, t, h)
    draw_cards(back, front, t)
    bg.alpha_composite(back)
    bg.alpha_composite(pr)
    bg.alpha_composite(front)
    return bg

def events_s3():
    ev = events()
    ev["mg_in"] = [b["t0"] + 0.15 for b in CARD_BEATS] + [a + 0.15 for a, _ in FS]
    ev["mg_out"] = [b["t1"] + 0.2 for b in CARD_BEATS] + [b - 0.05 for _, b in FS]
    ev["ticks"] = [h["big"][1] for h in HEADS if h["big"]]
    ev["pops"] = []
    return ev

if __name__ == "__main__":
    out = sys.argv[2]
    json.dump(events_s3(), open(os.path.join(WORK, "vana_real_events.json"), "w"), indent=0)
    if len(sys.argv) > 3 and sys.argv[3] == "--preview":
        os.makedirs(out, exist_ok=True)
        for t in [float(x) for x in sys.argv[4].split(",")]:
            p = piece_at(t); st = p["s"] + (t - p["o"]) * SPEED
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", os.path.join(WORK, "source.mp4"), "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            src = np.frombuffer(raw[:SW * SH * 3], np.uint8).reshape(SH, SW, 3)
            compose(src, t).convert("RGB").resize((360, 640)).save(os.path.join(out, f"p_{t:05.2f}.jpg"))
        print("preview done"); sys.exit()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for p in PIECES:
        n_p = int(round((p["o"] + dur(p)) * FPS)) - int(round(p["o"] * FPS))
        gen = frames_for_piece(p); last = None
        for k in range(n_p):
            fr = next(gen, None); last = fr if fr is not None else last
            enc.stdin.write(np.asarray(compose(last, (int(round(p["o"] * FPS)) + k) / FPS).convert("RGB")).tobytes())
            i += 1
        print("frame", i, flush=True)
    enc.stdin.close(); enc.wait()
