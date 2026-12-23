"""Titles over the 3D frames -> H.264.  python titles.py FRAMES_DIR AUDIO.wav OUT.mp4 [--still t1,t2 DIR]
Safe zone kept for ads too: every title sits between y 270 and 1248, x 65-1015."""
import json, math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import timeline as T
FR, AUD, OUT = sys.argv[1:4]; W, H = 1080, 1920
A = os.path.join(HERE, "../../assets")
GOLD, WHITE, INK, TEAL = (255, 190, 92), (255, 255, 255), (16, 26, 40), (6, 93, 83)


def font(sz, w=800):
    f = ImageFont.truetype(f"{A}/fonts/Gabarito.ttf", sz); f.set_variation_by_axes([w]); return f


def path(f): return os.path.join(FR, f"f_{f:04d}.png")
def base(f):
    """rendered frame, or an optical-flow in-between where only the camera drifts"""
    if os.path.exists(path(f)): im = cv2.imread(path(f))
    else:
        a = f
        while not os.path.exists(path(a)): a -= 1
        b = f
        while not os.path.exists(path(b)): b += 1
        A0, B0 = cv2.imread(path(a)), cv2.imread(path(b)); u = (f - a) / (b - a)
        fl = cv2.calcOpticalFlowFarneback(cv2.cvtColor(A0, 6), cv2.cvtColor(B0, 6), None, .5, 4, 25, 3, 7, 1.5, 0)
        h, w = fl.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        p = cv2.remap(A0, gx - u * fl[..., 0], gy - u * fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        q = cv2.remap(B0, gx + (1 - u) * fl[..., 0], gy + (1 - u) * fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        im = cv2.addWeighted(p, 1 - u, q, u, 0)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 2.2), -.35, 0)
    return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")


def word_sprite(s, sz, col, w=800):
    f = font(sz, w); l, t, r, b = f.getbbox(s); asc, desc = f.getmetrics(); pad = 30
    im = Image.new("RGBA", (int(f.getlength(s)) + 2 * pad, asc + desc + 2 * pad))
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).text((pad, pad + 6), s, font=f, fill=(0, 12, 25, 120)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im.alpha_composite(sh); ImageDraw.Draw(im).text((pad, pad), s, font=f, fill=col); return im, f.getlength(s), pad


CACHE = {}
def paste(img, spr, cx, cy, sc=1., al=1.):
    if al <= .01 or sc <= .02: return
    if abs(sc - 1) > .004: spr = spr.resize((max(1, round(spr.width * sc)), max(1, round(spr.height * sc))), Image.BICUBIC)
    if al < .995: spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * al)))
    x, y = round(cx - spr.width / 2), round(cy - spr.height / 2); img.alpha_composite(spr, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def headline(img, t, t0, t1, lines, y=300, instant=False, stag=.06):
    """lines: [[(word, colour)], size]; words pop in one after another, block leaves upwards"""
    if not t0 <= t < t1: return
    i = 0; out = T.smooth((t - (t1 - .14)) / .14)
    for ws, sz in lines:
        sp = [CACHE.setdefault((w, sz, c), word_sprite(w, sz, c)) for w, c in ws]; gap = sz * .24
        x = W / 2 - (sum(s[1] for s in sp) + gap * (len(sp) - 1)) / 2
        for s, wid, _ in sp:
            u = 1. if instant else T.spring(t - t0 - i * stag, .55, 20)
            al = 1. if instant else T.clamp((t - t0 - i * stag) / .08)
            paste(img, s, x + wid / 2, y + sz * .5 + 34 * (1 - u) - 36 * out, .8 + .2 * u, al * (1 - out)); x += wid + gap; i += 1
        y += sz * 1.02


def pill(s, step=None):
    f = font(50, 700); w = int(f.getlength(s)) + 68; im = Image.new("RGBA", (w + 40, 134)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, 118), 45, fill=(0, 10, 25, 130)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).rounded_rectangle((20, 20, w + 20, 110), 45, fill=WHITE); ImageDraw.Draw(im).text((w / 2 + 20, 65), s, font=f, fill=INK, anchor="mm"); return im


PILLS = [pill(s) for s in ("Makler", "Bank", "Baufirma", "Verwalter")]
PROJ = json.load(open(os.path.join(FR, "proj.json"))) if os.path.exists(os.path.join(FR, "proj.json")) else None
FY = [1395, 1235, 1075, 915]      # floor heights in the frame (fallback)
logo = Image.open(f"{A}/brand_vana/logo.png").convert("RGBA"); lw = Image.new("RGBA", logo.size, WHITE); lw.putalpha(logo.getchannel("A")); lw = lw.resize((430, round(430 * logo.height / logo.width)), Image.LANCZOS)
vign = Image.new("L", (W, H)); ImageDraw.Draw(vign).rectangle((0, 0, W, 760), fill=90); vign = vign.filter(ImageFilter.GaussianBlur(170)); SHADE = Image.new("RGBA", (W, H), (0, 14, 28, 0)); SHADE.putalpha(vign)
HOOK = [([("Dieses", WHITE), ("Haus", WHITE)], 150), ([("verliert", GOLD), ("Geld.", GOLD)], 150)]


def frame(f):
    t = f / T.FPS; img = base(f)
    # impact: tiny push on every landing
    k = sum(math.exp(-9 * (t - s - T.LAND)) for s in T.SNAP if 0 <= t - s - T.LAND < .5) * .012 + (math.exp(-7 * (t - T.REVEAL)) * .035 if 0 <= t - T.REVEAL < .7 else 0)
    if k > .001:
        c = (W * k / 2, H * k / 2); img = img.resize((W, H), Image.BICUBIC, (c[0], c[1], W - c[0], H - c[1]))
    img.alpha_composite(SHADE)
    headline(img, t, 0, 2.0, HOOK, instant=True)
    headline(img, t, 2.0, 5.0, [([("Weil", WHITE), ("jeder", WHITE)], 132), ([("für", GOLD), ("sich", GOLD), ("dreht.", GOLD)], 140)])
    for i, t0 in enumerate(T.TAGS):
        if t0 <= t < T.FREEZE + .12:
            y = H * (1 - PROJ[str(f)][i][1]) if PROJ and str(f) in PROJ else FY[i]
            sh = sum(math.exp(-10 * (t - c)) * math.sin(45 * (t - c)) for c in T.CHAOS if t >= c) * 16
            u = T.spring(t - t0, .5, 20); paste(img, PILLS[i], (190 if i % 2 == 0 else 890) + sh, y, .5 + .5 * u, T.clamp((t - t0) / .07) * (1 - T.smooth((t - T.FREEZE) / .12)))
    headline(img, t, T.FREEZE + .1, T.SNAP[0] + .2, [([("Und", WHITE), ("jetzt", WHITE)], 132), ([("mit", GOLD), ("Plan.", GOLD)], 160)], stag=0)
    ends = [s + .2 for s in T.SNAP[1:]] + [T.REVEAL]
    for i, (w, s, e) in enumerate(zip(("Prüfen", "Finanzieren", "Sanieren", "Vermieten"), T.SNAP, ends)):
        headline(img, t, s + .2, e, [([(str(i + 1), GOLD), (w, WHITE)], 160 if i != 1 else 142)], y=330)
    headline(img, t, T.REVEAL, T.CTA, [([("Gleiches", WHITE), ("Haus.", WHITE)], 146), ([("Ein", GOLD), ("Plan.", GOLD)], 170)])
    if T.CTA <= t < T.LOOP + .16:
        u = T.spring(t - T.CTA, .6, 16); out = T.smooth((t - T.LOOP) / .16)
        paste(img, lw, W / 2, 360 + 30 * (1 - u) - 36 * out, .85 + .15 * u, T.clamp((t - T.CTA) / .1) * (1 - out))
        headline(img, t, T.CTA + .25, T.LOOP + .16, [([("Steht", WHITE), ("bei", WHITE), ("dir", WHITE), ("eins", WHITE), ("leer?", WHITE)], 82), ([("Schreib", GOLD), ("uns.", GOLD)], 104)], y=478)
    if t >= T.LOOP + .16:                                # hook is back before the cut, so the loop is invisible
        u = T.smooth((t - T.LOOP - .16) / .14); ly = Image.new("RGBA", (W, H)); headline(ly, 1, 0, 2, HOOK, instant=True)
        paste(img, ly, W / 2, H / 2, 1, u)
    return img.convert("RGB")


if "--still" in sys.argv:
    ts = sys.argv[sys.argv.index("--still") + 1]
    ims = [frame(int(float(x) * T.FPS)).resize((432, 768)) for x in ts.split(",")]
    s = Image.new("RGB", (432 * len(ims), 768)); [s.paste(im, (432 * i, 0)) for i, im in enumerate(ims)]; s.save(OUT); sys.exit()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(T.FPS), "-i", "-", "-i", AUD, "-c:v", "libx264", "-preset", "medium",
                      "-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-t", str(T.DUR), "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
from multiprocessing import Pool
def raw(f): return frame(f).tobytes()
with Pool(4) as pool:
    for b in pool.imap(raw, range(T.N), 4): p.stdin.write(b)
p.stdin.close(); sys.exit(p.wait())
