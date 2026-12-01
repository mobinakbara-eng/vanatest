"""ImmoCare4U reel audio.  WORK=... python3 audio.py OUT.wav [sfx_dir|-] [music_file|-]
Defaults: sfx_dir = assets/sfx (ElevenLabs set), music = assets/music/pophouse_123bpm_20s.mp3.
Pass '-' to use the synthesized fallback sfx / beat instead."""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

PIPE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(PIPE), "assets")
WORK = os.path.abspath(os.environ.get("WORK", "."))
SR = 48000
ev = json.load(open(os.path.join(WORK, "events.json")))
SPEED = ev["speed"]
N = int(ev["duration"] * SR) + SR // 4
rng = np.random.default_rng(3)
db = lambda x: 10 ** (x / 20)
sos = lambda kind, f, order=2: butter(order, f, kind, fs=SR, output="sos")

def load(path, mono=False):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    return a if mono else a.reshape(-1, 2)

# ---------------------------------------------------------------- voice (cleaned, sped up, cut)
fast = os.path.join(WORK, "voice_fast.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(WORK, "vocals.wav"), "-af",
                "highpass=f=85,afftdn=nf=-28:nr=10,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,"
                f"acompressor=threshold=-22dB:ratio=3.5:attack=5:release=80:makeup=2,atempo={SPEED},"
                "loudnorm=I=-16:TP=-2:LRA=6", "-ar", str(SR), "-ac", "1", fast], check=True)
vsrc = load(fast, mono=True)
voice = np.zeros(N, np.float32)
fd = int(0.006 * SR)
for s, e, o in ev["segments"]:
    a = vsrc[int(s / SPEED * SR):int(e / SPEED * SR)].copy()
    if len(a) < 2 * fd:
        continue
    a[:fd] *= np.linspace(0, 1, fd)
    a[-fd:] *= np.linspace(1, 0, fd)
    i = int(o * SR)
    L = min(len(a), N - i)
    voice[i:i + L] += a[:L]
v_rms = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2))

# ---------------------------------------------------------------- music: 124 bpm house-pop loop
BPM = 124
beat = 60 / BPM
def env_exp(n, k):
    return np.exp(-np.arange(n) / SR * k)

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 32)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    return np.tanh(1.6 * x)
def clap():
    n = int(0.25 * SR)
    x = sosfilt(sos("bandpass", [900, 5000]), rng.standard_normal(n))
    e = np.zeros(n)
    for d in (0, 0.012, 0.024):
        i = int(d * SR); e[i:] = np.maximum(e[i:], env_exp(n - i, 30 if d == 0.024 else 140))
    return x * e
def hat(open_=False):
    n = int((0.18 if open_ else 0.045) * SR)
    return sosfilt(sos("highpass", 7000), rng.standard_normal(n)) * env_exp(n, 14 if open_ else 90)

def saw(freq, n):
    t = np.arange(n) / SR
    return 2 * ((t * freq) % 1) - 1

PROG = [  # A minor - F - C - G  (root Hz, chord tones)
    (55.0, [220.0, 261.63, 329.63]), (43.65, [174.61, 220.0, 261.63]),
    (65.41, [261.63, 329.63, 392.0]), (49.0, [196.0, 246.94, 293.66])]

music = np.zeros((N, 2), np.float32)
def add(dst, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    L = min(len(x), N - i)
    dst[i:i + L, 0] += x[:L] * gain * (1 - max(pan, 0))
    dst[i:i + L, 1] += x[:L] * gain * (1 + min(pan, 0))

K, C, Hc, Ho = kick(), clap(), hat(), hat(True)
nb = int(ev["duration"] / beat) + 2
kick_times = []
for b in range(nb):
    t = b * beat
    bar = b // 4
    root, chord = PROG[bar % 4]
    add(music, K, t, 0.9); kick_times.append(t)
    if b % 4 in (1, 3): add(music, C, t, 0.35)
    add(music, Hc, t + beat / 2, 0.18, 0.3)
    add(music, Hc, t + beat / 4, 0.07, -0.3)
    add(music, Hc, t + 3 * beat / 4, 0.07, -0.3)
    if b % 4 == 3: add(music, Ho, t + beat / 2, 0.12, 0.2)
    # offbeat pumping bass
    n = int(beat / 2 * SR)
    bs = saw(root * 2, n) * 0.5 + np.sin(2 * np.pi * root * np.arange(n) / SR)
    bs = sosfilt(sos("lowpass", 420), bs) * np.minimum(1, np.arange(n) / (0.01 * SR)) * env_exp(n, 6)
    add(music, bs, t + beat / 2, 0.42)
    # chord stab on the offbeat
    n = int(0.28 * SR)
    st = sum(saw(f, n) + saw(f * 1.006, n) for f in chord)
    cut = 900 + 1800 * (0.5 + 0.5 * np.sin(2 * np.pi * b / 16))
    st = sosfilt(sos("lowpass", cut), st) * env_exp(n, 11)
    add(music, st, t + beat / 2, 0.06, -0.15 if b % 2 else 0.15)
# sidechain pump from the kick
pump = np.ones(N, np.float32)
for kt in kick_times:
    i = int(kt * SR); L = min(int(beat * SR), N - i)
    if L > 0: pump[i:i + L] = np.minimum(pump[i:i + L], 1 - 0.45 * np.exp(-np.arange(L) / SR * 9))
# keep kick un-pumped: rebuild non-kick part pumped
music *= pump[:, None] ** 0.6
music = np.tanh(music * 1.2)
music_file = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ASSETS, "music", "pophouse_123bpm_20s.mp3")
if music_file == "-":
    music_file = None
if music_file:
    music = load(music_file)[:N].copy()
    if len(music) < N:   # loop with a 1 s crossfade for videos longer than the track
        base, xf = music.copy(), SR
        while len(music) < N:
            fade = np.linspace(0, 1, xf)[:, None]
            tail = music[-xf:] * (1 - fade) + base[:xf] * fade
            music = np.concatenate([music[:-xf], tail, base[xf:]])
        music = music[:N]

m_rms = np.sqrt(np.mean(music[:int(ev["main"] * SR)] ** 2)) + 1e-9
music *= v_rms * db(-15) / m_rms
# duck under speech (3.5 dB), drop out right before the logo hit, outro fade
vd = np.abs(voice)
win = int(0.08 * SR)
venv = np.convolve(vd, np.ones(win) / win, mode="same")
duck = 1 - (1 - db(-3.5)) * np.clip(venv / (v_rms * 0.6), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
gain = duck.astype(np.float32)
logo_s = next(s for k, s, e in ev["inserts"] if k == "logo")
i0, i1 = int((logo_s - 0.35) * SR), int(logo_s * SR)
gain[i0:i1] *= np.linspace(1, 0.05, i1 - i0)
iE = int(ev["main"] * SR)
gain[iE:] *= np.linspace(1.5, 0.0, N - iE) ** 0.7
gain[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
mix = np.stack([voice, voice], 1) + music * gain[:, None]

# ---------------------------------------------------------------- SFX
def norm(x, peak_db):
    return x / (np.max(np.abs(x)) + 1e-9) * db(peak_db)
def st(x):
    return np.stack([x, x], 1) if x.ndim == 1 else x
def whoosh(d=0.4):
    n = int(d * SR); t = np.linspace(0, 1, n)
    x = rng.standard_normal(n); out = np.zeros(n); y = 0.0
    a = 1 - np.exp(-2 * np.pi * (300 + 6000 * np.sin(np.pi * t) ** 2) / SR)
    for k in range(n):
        y += a[k] * (x[k] - y); out[k] = y
    out *= np.sin(np.pi * t) ** 2.5
    return np.stack([out * (1 - 0.6 * t), out * (0.4 + 0.6 * t)], 1)
def boom(d=1.5):
    n = int(d * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(38 + 45 * np.exp(-t * 9)) / SR) * np.exp(-t * 2.8)
    click = sosfilt(sos("lowpass", 2000), rng.standard_normal(n)) * np.exp(-t * 60)
    return np.tanh(2.2 * (body + 0.5 * click))
def riser(d=0.55):
    n = int(d * SR); t = np.linspace(0, 1, n)
    x = sosfilt(sos("bandpass", [1500, 9000]), rng.standard_normal(n))
    x = (x + 0.3 * np.sin(2 * np.pi * np.cumsum(300 + 1200 * t ** 2) / SR)) * t ** 2.2
    return x
def tick():
    n = int(0.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 220) + 0.3 * rng.standard_normal(n) * np.exp(-t * 600)
def pop():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(1300 * np.exp(-t * 22) + 350) / SR) * np.exp(-t * 40)
def blip(f=1800):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 70)
def thump():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t * 25)) / SR) * np.exp(-t * 9))
def ding(d=1.8):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in
            [(1318.5, 1, 2.6), (1975.5, .5, 3.5), (2637, .25, 5), (3951, .12, 7)])
    return x * np.minimum(1, t / 0.004)
def drop_thud():
    n = int(0.3 * SR); t = np.arange(n) / SR
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t * 30)) / SR) * np.exp(-t * 14))

SFX = dict(whoosh=whoosh(), boom=boom(), riser=riser(), tick=tick(), pop=pop(), blip=blip(), thump=thump(), ding=ding(), thud=drop_thud())
sfx_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ASSETS, "sfx")
if sfx_dir == "-":
    sfx_dir = None
if sfx_dir:
    for k in list(SFX):
        p = next((os.path.join(sfx_dir, k + ext) for ext in (".wav", ".flac", ".mp3")
                  if os.path.exists(os.path.join(sfx_dir, k + ext))), None)
        if p:
            SFX[k] = load(p).copy(); print("using", p)

def place(name, t, peak_db, align_end=False):
    x = st(norm(SFX[name], peak_db))
    i = max(int(t * SR) - (len(x) if align_end else 0), 0)
    L = min(len(x), N - i)
    if L > 0: mix[i:i + L] += x[:L]

for kind, s, e in ev["inserts"]:
    if kind == "logo":
        place("riser", s, -22, align_end=True)
        place("boom", s, -6)
    place("whoosh", s - 0.12, -17)
    if kind != "logo" or True:
        place("whoosh", e - 0.15, -21)
for k, t in enumerate(ev["sehr"]):
    place("thump", t, -15 + 3 * k)
for t in ev["pills"]:
    place("pop", t, -19)
for t in ev["cal"][::3]:
    place("blip", t, -32)
place("thud", ev["pin_land"], -12)
place("pop", ev["label"], -18)
ins_spans = [(s, e) for _, s, e in ev["inserts"]]
for c in ev["cuts"]:
    if all(not (s - 0.1 <= c <= e + 0.1) for s, e in ins_spans):
        place("whoosh", c - 0.12, -30)
for t in ev["big_words"]:
    place("tick", t, -31)
place("whoosh", ev["main"] - 0.25, -16)
place("ding", ev["main"] + 0.2, -16)

out = sys.argv[1]
tmp = os.path.join(WORK, "mix_raw.wav")
sf.write(tmp, mix, SR, subtype="FLOAT")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,alimiter=limit=0.89",
                "-ar", str(SR), out], check=True)
print("wrote", out)
