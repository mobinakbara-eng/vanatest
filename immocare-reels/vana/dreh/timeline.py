"""Shared timing of the VANA "Drehhaus" reel (120 bpm, 1 beat = 0.5 s). Used by scene, titles and sound."""
import math
FPS, DUR = 30, 14.5
N = int(FPS * DUR)
OUT_LIGHT = 0.7                      # last window goes dark
TAGS = [2.0, 2.5, 3.0, 3.5]          # Makler, Bank, Baufirma, Verwalter: each jerks its own floor
CHAOS = [4.0, 4.25, 4.5, 4.75]
FREEZE = 5.0                         # silence
SNAP = [5.5, 6.5, 7.25, 8.0]         # start of each floor's turn, lands SNAP + LAND later
LAND = 0.42
REVEAL, CTA, LOOP = 9.0, 11.5, 14.0
A0 = [-16, 24, -28, 18]              # |angle| <= 32, otherwise the renovated sides peek out


def clamp(x): return max(0., min(1., x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x, s=1.5): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x * x
def spring(x, z=.45, w=16):          # x in seconds
    return 0. if x <= 0 else 1 - math.exp(-z * w * x) * (math.cos(w * x * .89) + z / .89 * math.sin(w * x * .89))


def moves(k):
    sg = 1 if A0[k] < 0 else -1
    m = [(TAGS[k], 0.3, sg * 27)]
    for i, t in enumerate(CHAOS):
        m.append((t + .03 * k, 0.2, (30 if (i + k) % 2 else -30) * (1 if k != 1 else -.8)))
    return m


def angle(k, t):
    a = A0[k]
    for t0, d, to in moves(k):
        if t < t0: break
        a = a + (to - a) * back((t - t0) / d)
    a += 1.2 * math.sin(2.2 * t + k) * (1 - smooth((t - 1.6) / .4))
    if t >= SNAP[k]:
        u = t - SNAP[k]
        start = a
        if u < .12: a = start - 9 * smooth(u / .12)              # anticipation
        else: a = start - 9 + (180 - start + 9) * back((u - .12) / .3, 1.1)
    if t >= LOOP:
        end = A0[k] + 1.2 * math.sin(k)
        a = 180 + (360 + end - 180) * smooth((t - LOOP - .03 * k) / .38)
    return a


def glow(k, t):
    on = t - (SNAP[k] + LAND)
    v = 0 if on < 0 else 1.5 + 2.5 * math.exp(-8 * on)
    if t >= REVEAL: v += .1 + 2.5 * math.exp(-6 * (t - REVEAL))
    return v * (1 - smooth((t - LOOP) / .2))


def last_window(t):
    if t >= LOOP + .3: return 3.
    if t > OUT_LIGHT: return 0.
    return 3. if t < OUT_LIGHT - .25 else (0.4 if int(t * 20) % 2 else 3.)   # flicker, then dark


def day(t):   # 0 night, 1 warm
    n = sum(smooth((t - s - LAND) / .3) for s in SNAP) * .1
    return (n + (1 - .4) * smooth((t - REVEAL) / .45)) * (1 - smooth((t - LOOP) / .35))


def skip(f):   # only the slow camera drift happens here: render every 4th frame, titles.py fills in by optical flow
    return any(a < f < b and (f - a) % 4 for a, b in CALM)


CALM = [(0, 12), (24, 56), (152, 164), (294, 418)]


def fast(f):   # motion blur only where a floor really moves (it doubles the render time)
    return any(abs(angle(k, (f + .5) / FPS) - angle(k, (f - .5) / FPS)) > .8 for k in range(4))
