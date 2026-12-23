"""VANA "Der Riss": animatic from the key frames (camera moves, shake, dust, sound, titles).
  python animatic.py IMG_DIR OUT.mp4 [--still t1,t2]   needs opencv-python-headless numpy scipy pillow"""
import math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
D, OUT = sys.argv[1:3]; W, H, FPS, DUR = 1080, 1920, 30, 25.0
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets")
EYES, PULL, DRIFT, HAND, FACE, SHOES, BEHIND, RISE, TITLE, LOGO = 3.4, 5.3, 7.9, 10.3, 11.8, 13.6, 15.0, 18.6, 20.6, 22.0
I = {}
for k in ("ground", "eyes_closed", "master", "hand", "face", "behind", "aerial"):
    im = cv2.imread(f"{D}/{k}.png"); h, w = im.shape[:2]; I[k] = cv2.resize(im, (W, round(h * W / w)), interpolation=cv2.INTER_LANCZOS4)
def cl(x): return max(0., min(1., x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)
def out(x, p=3): return 1 - (1 - cl(x)) ** p
def wob(t, s, f=7): return math.sin(f * t * 2.1 + s) * .6 + math.sin(f * t * 3.7 + 2 * s) * .4


def view(k, cx, cy, z, rot=0, dx=0, dy=0):
    im = I[k]; h = im.shape[0]; z = max(z, 1.0 * max(1, H / h))
    X, Y = cx * W, cy * h; half = (W / 2 / z, H / 2 / z)
    X = min(max(X, half[0]), W - half[0]); Y = min(max(Y, half[1]), h - half[1])
    M = cv2.getRotationMatrix2D((X, Y), rot, z); M[0, 2] += W / 2 - X + dx; M[1, 2] += H / 2 - Y + dy
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)


rng = np.random.default_rng(5); n = np.zeros((1200, 1200), np.float32)
for o in range(5):
    s = 5 * 2 ** o; g = rng.random((s, s)).astype(np.float32); n += cv2.resize(np.pad(g, ((0, 1), (0, 1)), "wrap"), (1200, 1200), interpolation=cv2.INTER_CUBIC) / 1.7 ** o
n = (n - n.min()) / (n.max() - n.min()); DUST = np.clip((n - .42) * 2.4, 0, 1)
SP = rng.random((90, 4))


def dust(im, t, amt, z=None, wind=260):
    if z:    # flying through it: layers scale out of the vanishing point
        a = np.zeros((H, W), np.float32)
        for l in range(3):
            u = (t * z + l / 3) % 1; s = 1 + 3.2 * u * u * 2; M = np.float32([[s, 0, W / 2 - 600 * s], [0, s, H * .36 - (500 + 120 * l) * s]])
            a += cv2.warpAffine(DUST, M, (W, H), borderMode=cv2.BORDER_WRAP) * math.sin(math.pi * u)
    else:
        M = np.float32([[1.7, 0, -(t * wind) % 2040 - 2040], [0, 1.7, -60 + 20 * math.sin(t)]]); a = cv2.warpAffine(DUST, M, (W, H), borderMode=cv2.BORDER_WRAP)
        M = np.float32([[3, 0, -(t * wind * 2.4) % 3600 - 3600], [0, 3, -300]]); a += .7 * cv2.warpAffine(DUST, M, (W, H), borderMode=cv2.BORDER_WRAP)
    a = np.clip(a * amt, 0, .93)[..., None]; im = im * (1 - a) + np.float32([128, 156, 178]) * a
    for x, y, v, r in SP:                                            # grains
        if z: q = (t * (.8 + v) + r) % 1; q = q ** 2.2; px, py = W / 2 + (x - .5) * 2600 * q, H * .36 + (y - .25) * 3400 * q; rad = 1 + 11 * q * r
        else: px, py = W - ((t * (300 + 900 * v) + x * W * 2) % (W * 1.2)), y * H + 30 * math.sin(3 * t + 9 * r); rad = 1 + 2.4 * r
        if 0 < px < W and 0 < py < H: cv2.circle(im, (int(px), int(py)), max(1, int(rad)), (62, 84, 104) if r > .5 else (120, 146, 168), -1, cv2.LINE_AA)
    return im


def cam(t):
    if t < EYES:
        u = t / EYES; z = 1.0 * math.exp(3.55 * u ** 2.3); s = 11 * (1 - .4 * u)
        return view("ground", .503, .5 + (.303 - .5) * sm(u * 1.5), z, .5 * wob(t, 1), s * wob(t, 0), s * wob(t, 3)), .32 + .55 * sm((u - .72) / .28), 1.5
    if t < PULL:
        u = t - EYES; b = .004 * math.sin(3 * u); return view("eyes_closed", .5, .5, 1.12 + .9 * math.exp(-13 * u) + .03 * u + b, 0, 1.5 * wob(t, 0, 2), 0), .05, None
    if t < DRIFT:
        u = (t - PULL) / (DRIFT - PULL); z = 1 + 6.5 * math.exp(-6.2 * u) * (1 - u); s = 14 * math.exp(-4 * u)
        return view("master", .46 + .04 * sm(u), .297 + .203 * out(u, 4), z, .4 * wob(t, 1) * math.exp(-4 * u), s * wob(t, 0), s * wob(t, 2)), .12, None
    if t < HAND:
        u = (t - DRIFT) / (HAND - DRIFT); e = math.sin(math.pi * cl(u * 1.15)); return view("master", .40 + .10 * sm(u), .42, 1.3 + .05 * u, .35 * e * wob(t, 1, 11), 4 * e * wob(t, 0, 13), -14 * e + 3 * e * wob(t, 4, 13)), .14, None
    if t < FACE:
        u = (t - HAND) / (FACE - HAND); return view("hand", .47, .53, 1.12 + .07 * u, .25 * wob(t, 1, 13), 6 * wob(t, 0, 15), 6 * wob(t, 2, 15)), .05, None
    if t < SHOES:
        u = (t - FACE) / (SHOES - FACE); return view("face", .5 + .02 * u, .46, 1.1 + .1 * u, .2 * wob(t, 1, 10), 4 * wob(t, 0, 12), 4 * wob(t, 2, 12)), .07, None
    if t < BEHIND:
        u = (t - SHOES) / (BEHIND - SHOES); return view("master", .60, .76, 2.0 + .12 * u, .4 * wob(t, 1, 5), 3 * wob(t, 0, 9), 3 * wob(t, 2, 9)), .10, None
    if t < RISE:
        u = (t - BEHIND) / (RISE - BEHIND); br = math.sin(2 * math.pi * 1.0 * (t - BEHIND)) * (1 - .45 * u); return view("behind", .47, .5, 1.13 - .03 * u, 0, 0, 5 * br), .12, None
    u = (t - RISE) / 4.6; z = 1.0 + 2.2 * math.exp(-4.2 * u ** 1.25)
    b = view("aerial", .483, .514, z)
    if t < RISE + .5:
        v = sm((t - RISE) / .5); b = view("behind", .47, .5 - .08 * v, 1.10, 0, 0, 40 * v) * (1 - v) + b * v
    return b, .13, None


def font(sz, f="Gabarito", w=700):
    x = ImageFont.truetype(f"{A}/fonts/{f}.ttf", sz); x.set_variation_by_axes([w]); return x
def line(s, sz, f, w, col=(255, 255, 255)):
    ft = font(sz, f, w); im = Image.new("RGBA", (W, sz * 2)); sh = im.copy(); ImageDraw.Draw(sh).text((W / 2, sz), s, font=ft, fill=(20, 16, 12, 190), anchor="mm")
    im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), im); ImageDraw.Draw(im).text((W / 2, sz), s, font=ft, fill=col, anchor="mm"); return im
L1, L2, L3 = line("Bevor es zu spät ist:", 66, "Gabarito", 500), line("Sorgen Sie vor.", 128, "Gabarito", 800), line("Mit Immobilien.", 84, "Gabarito", 700, (255, 214, 150))
lg = Image.open(f"{A}/brand_vana/logo.png").convert("RGBA"); LG = Image.new("RGBA", lg.size, (255, 255, 255)); LG.putalpha(lg.getchannel("A")); LG = LG.resize((470, round(470 * lg.height / lg.width)), Image.LANCZOS)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .42 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.3) * 2, 0, 1))[..., None]


def frame(f):
    t = f / FPS; fast = t < EYES + .3 or PULL <= t < PULL + 1.1; m = 7 if fast else 1; acc = 0
    for i in range(m):                                               # shutter: average sub-frames, real motion blur
        im, d, z = cam(max(0, t + (i / m - .5) * .6 / FPS)) if m > 1 else cam(t); acc = acc + im / m
    im = dust(acc, t, d, z) * VIG
    im = cv2.add(im, np.random.default_rng(f).normal(0, 4.5, (H, W, 1)).astype(np.float32).repeat(3, 2))
    if t < EYES: im *= 1 - .9 * sm((t - EYES + .07) / .07)           # swallowed by dust, then black for a blink
    if PULL - .1 < t < PULL: im *= .15
    im *= 1 - sm((t - DUR + .4) / .4) * .0
    if t > TITLE - .3: im *= 1 - .30 * sm((t - TITLE + .3) / 1.2) * np.clip(1.25 - yy / H * 1.6, 0, 1)[..., None]
    p = Image.fromarray(cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), 4)).convert("RGBA")
    for s, y, t0 in ((L1, 450, TITLE), (L2, 522, TITLE + .55), (L3, 706, TITLE + 1.1)):
        a = sm((t - t0) / .6)
        if a > 0: q = s.copy(); q.putalpha(q.getchannel("A").point(lambda v: int(v * a))); p.alpha_composite(q, (0, int(y + 18 * (1 - a))))
    a = sm((t - LOGO - .4) / .7)
    if a > 0: q = LG.copy(); q.putalpha(q.getchannel("A").point(lambda v: int(v * a))); p.alpha_composite(q, ((W - 470) // 2, 262))
    return p.convert("RGB")


def sound(path):
    SR = 48000; N = int(DUR * SR); tt = np.arange(N) / SR; r = np.random.default_rng(1); x = np.zeros(N)
    def flt(s, f, k): return sosfilt(butter(2, f, k, fs=SR, output="sos"), s)
    def env(pts): return np.interp(tt, *zip(*pts))
    w = r.normal(size=N); gust = .65 + .35 * np.sin(2 * np.pi * .23 * tt) * np.sin(2 * np.pi * .11 * tt + 1)
    x += (flt(w, [180, 750], "band") * 1.1 + flt(w, [900, 2200], "band") * .35) * gust * env([(0, .5), (3.3, 1.5), (3.42, .05), (5.2, .05), (5.35, .8), (8, .32), (18, .30), (20, .5), (DUR - .1, .45), (DUR, 0)]) * .5
    rb = flt(r.normal(size=N), [24, 75], "band"); x += rb * 4.2 * env([(0, .5), (3.2, 1.3), (3.42, 0), (5.25, 0), (5.3, 1.6), (6.6, .35), (13.6, .3), (15, .05), (18.6, .05), (20, .25), (DUR, 0)])
    for i in range(120):                                             # earth cracking
        t0 = r.uniform(0, 3.3) if i < 80 else r.uniform(5.3, 7) if i < 100 else r.uniform(8, 15); k = int(t0 * SR); d = int(r.uniform(.02, .11) * SR); d = min(d, N - k)
        x[k:k + d] += flt(r.normal(size=d), [r.uniform(200, 700), r.uniform(1500, 5000)], "band") * np.exp(-np.arange(d) / d * 6) * r.uniform(.25, .9) * (1 if i < 100 else .35)
    def beat(t0, g):
        for o, q in ((0, 1), (.19, .7)):
            k = int((t0 + o) * SR); d = min(int(.22 * SR), N - k); u = np.arange(d) / SR; x[k:k + d] += g * q * np.sin(2 * np.pi * (46 * u + 1.4 * (1 - np.exp(-u * 30)))) * np.exp(-u * 17)
    for b in (3.75, 4.55): beat(b, .95)
    for b in np.arange(8.2, 15, .62): beat(b, .38)
    for b in np.arange(15.2, 20, .95): beat(b, .30)
    k = int(PULL * SR); u = np.arange(int(2.6 * SR)) / SR; x[k:k + len(u)] += 1.5 * np.sin(2 * np.pi * (34 * u + 7 * (1 - np.exp(-u * 7)))) * np.exp(-u * 2)
    for t0 in list(np.arange(15.1, 18.5, 1.0)) + [10.4, 11.9, 12.8]:     # laboured breath
        for o, d, lo, hi, g in ((0, .38, 700, 2600, .30), (.48, .45, 350, 1500, .42)):
            k = int((t0 + o) * SR); m = int(d * SR); x[k:k + m] += flt(r.normal(size=m), [lo, hi], "band") * np.sin(np.pi * np.arange(m) / m) ** 1.5 * g
    for m, a, det in ((45, .12, 0), (52, .09, .3), (57, .08, -.2), (60, .07, .2), (64, .05, .1)):   # strings-like bed under the exhaustion and rise
        f0 = 440 * 2 ** ((m - 69) / 12) + det; e = env([(0, 0), (14.6, 0), (18.5, .5), (21, 1), (DUR - 1, .9), (DUR, 0)])
        s = sum(np.sin(2 * np.pi * f0 * h * tt + .8 * np.sin(2 * np.pi * 4.8 * tt) * .3 * h) / h ** 1.7 for h in range(1, 7)); x += flt(s, 1800, "low") * a * e
    x = np.tanh(x * .8); wavfile.write(path + ".raw.wav", SR, (x / abs(x).max() * .9 * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path + ".raw.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=14", "-ar", "48000", "-ac", "2", path], check=True); os.remove(path + ".raw.wav")


if "--still" in sys.argv:
    ts = [float(x) for x in sys.argv[-1].split(",")]; s = Image.new("RGB", (270 * 7, 480 * math.ceil(len(ts) / 7)))
    for i, t in enumerate(ts): s.paste(frame(int(t * FPS)).resize((270, 480)), (270 * (i % 7), 480 * (i // 7)))
    s.save(OUT); sys.exit()
cv2.setNumThreads(1); sound(OUT + ".wav")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", OUT + ".wav", "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", str(DUR), "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
from multiprocessing import Pool
def raw(f): return frame(f).tobytes()
with Pool(4) as pool:
    for b in pool.imap(raw, range(int(DUR * FPS)), 4): p.stdin.write(b)
p.stdin.close(); sys.exit(p.wait())
