"""Own synthesised 120 bpm bed plus the repo's effects, silence before the turn, -14 LUFS.  python sound.py OUT.wav"""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
SR = 48000; n = int(T.DUR * SR); mus = np.zeros(n); fx = np.zeros(n); rng = np.random.default_rng(3)
SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/sfx")


def put(b, s, t, g=1.):
    i = max(0, int(t * SR)); s = s[:max(0, n - i)]; b[i:i + len(s)] += g * s
def filt(x, f, kind): return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SFX}/{name}.flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float); return x / (abs(x).max() + 1e-9)
S = {k: load(k) for k in ("tick", "thud", "thump", "whoosh", "ding", "pop", "boom", "riser")}
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def kick():
    t = tt(.32); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 11)
def hat(d=.05): t = tt(d); return filt(rng.normal(size=len(t)), 7500, "high") * np.exp(-t * 80)
def clap(): t = tt(.18); return filt(rng.normal(size=len(t)), [900, 4500], "band") * np.exp(-t * 24)
def pluck(m, d=.42):
    t = tt(d); f = hz(m); return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.4 * np.exp(-t * (6 + 3 * h)) for h in range(1, 6))
def bass(m, d=.24): t = tt(d); f = hz(m); return np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03)
def pad(ms, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * hz(m) * (1 + e) * t + m) for m in ms for e in (-.002, .002)); return x * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3)


# night: ticking clock and a low minor drone (Am), denser during the chaos
put(mus, pad([45, 52, 57], 5.0), 0, .035)
for i in range(10): put(mus, S["tick"], i * .5, .20 if i % 2 else .30)
for i in range(4, 10):
    put(mus, bass(33, .2), i * .5, .30); put(mus, pluck([57, 60, 64, 63][i % 4]), i * .5 + .25, .10)
for i in range(16, 20): put(mus, hat(), i * .25, .12)
# 5.0-5.5 nothing at all. Then the build: one chord more per floor
CH = [(41, [57, 60, 65]), (43, [59, 62, 67]), (45, [60, 64, 69]), (43, [62, 67, 71])]
for (b, ch), s, e in zip(CH, T.SNAP, T.SNAP[1:] + [T.REVEAL]):
    s += T.LAND
    for j, m in enumerate(ch): put(mus, pluck(m, .8), s + .03 * j, .17)
    put(mus, bass(b - 12 + 12, .3), s, .33)
for i in range(11, 18): put(mus, kick(), i * .5, .42)
for i in range(32, 36): put(mus, clap(), i * .25, .05 + .03 * (i - 32))
# reveal: full groove in C major, two bars F-G-Am-C
PR = [(36, [60, 64, 67, 72]), (41, [60, 65, 69, 72]), (43, [59, 62, 67, 74]), (36, [60, 64, 67, 76]), (41, [60, 65, 69, 72])]
for i in range(10):
    t = T.REVEAL + i * .5; b, ch = PR[i // 2]
    put(mus, kick(), t, .55); put(mus, hat(), t + .25, .16)
    if i % 2: put(mus, clap(), t, .22)
    put(mus, bass(b, .2), t, .30); put(mus, bass(b, .16), t + .25, .24)
    for j in range(2): put(mus, pluck(ch[(i * 2 + j) % 4] + 12, .5), t + .25 * j, .12)
    if i % 2 == 0: put(mus, pad(ch[:3], 1.05), t, .022)
g = np.ones(n); i0, i1 = int(T.FREEZE * SR), int((T.SNAP[0] + .0) * SR)
g[i0:i1] = 0; g[i0 - 480:i0] = np.linspace(1, 0, 480); mus *= g
ie = int(T.LOOP * SR); mus[ie:] *= np.exp(-tt(T.DUR - T.LOOP)[:n - ie] * 9)

put(fx, S["tick"], T.OUT_LIGHT - .25, .4); put(fx, S["thump"], T.OUT_LIGHT, .8)
for t in T.TAGS: put(fx, S["pop"], t, .32); put(fx, S["thud"], t + .1, .34)
for t in T.CHAOS: put(fx, S["whoosh"], t - .05, .20); put(fx, S["thud"], t + .14, .42)
for k, t in enumerate(T.SNAP):
    put(fx, S["whoosh"], t + .02, .34); put(fx, S["thud"], t + T.LAND - .02, .75)
    put(fx, S["tick"], t + T.LAND, .5); put(fx, pluck(72 + [0, 2, 4, 7][k], .7), t + T.LAND + .04, .16)
put(fx, S["boom"], T.REVEAL, .42); put(fx, S["ding"], T.REVEAL, .22); put(fx, S["pop"], T.CTA, .3); put(fx, S["whoosh"], T.LOOP, .4)
x = np.tanh(1.1 * (mus * .85 + fx)); fade = 240; x[-fade:] *= np.linspace(1, 0, fade)
raw = sys.argv[1] + ".raw.wav"
from scipy.io import wavfile
wavfile.write(raw, SR, (x / abs(x).max() * .9 * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", sys.argv[1]], check=True); os.remove(raw)
