"""Shared timeline logic for ImmoCare4U reels.

Env:
  WORK  = work dir of one video (words.json, vocals.wav, faces.json, masks_src.npy, ...)
  PLAN  = path to the plan .py for this video (CARDS, INSERTS, optional FORCED/SPEED/ZOOMS/BG_BLUR/MG_TEXT)
"""
import json, os, importlib.util
import numpy as np

PIPE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(PIPE)
ASSETS = os.path.join(ROOT, "assets")
WORK = os.path.abspath(os.environ.get("WORK", "."))

_spec = importlib.util.spec_from_file_location("plan", os.environ["PLAN"])
plan = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(plan)

FPS = 30
W, H = 1080, 1920
ORANGE = (255, 138, 4)
SPEED = getattr(plan, "SPEED", 1.07)            # speech speed-up
END_CARD = getattr(plan, "END_CARD", 2.0)
FORCED = getattr(plan, "FORCED", [])            # extra cut points (source seconds), e.g. on repeated words
ZOOMS = getattr(plan, "ZOOMS", [1.0, 1.38, 1.15, 1.55, 1.05, 1.3])
MAX_SHOT = getattr(plan, "MAX_SHOT", 1.6)       # longest shot before a forced zoom change (source s)
CARDS = plan.CARDS
INSERTS = getattr(plan, "INSERTS", [])

words = json.load(open(os.path.join(WORK, "words.json")))


def _energy_silences(thr=-34, min_len=0.15):
    import librosa
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    r = librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0]
    d = 20 * np.log10(r + 1e-6)
    sil = d < thr
    spans, st = [], None
    for i, s in enumerate(sil):
        if s and st is None:
            st = i
        if (not s or i == len(sil) - 1) and st is not None:
            if (i - st) * 0.01 >= min_len:
                spans.append((st * 0.01, i * 0.01))
            st = None
    return spans


def keep_intervals():
    """Speech intervals: whisper word spans minus energy silences, gaps < 0.1 s merged."""
    cache = os.path.join(WORK, "keep.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    iv = [[max(0, w["s"] - 0.04), w["e"] + 0.06] for w in words]
    # whisper often places the first word late: never cut before the first real voice onset
    import librosa
    y, sr = librosa.load(os.path.join(WORK, "vocals.wav"), sr=16000)
    d = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0] + 1e-6)
    loud = np.convolve(d > -28, np.ones(8), "same") >= 8          # >= 80 ms above -28 dB
    if loud.any():
        onset = max(0.0, np.argmax(loud) * 0.01 - 0.1)
        if onset < iv[0][0]:
            iv.insert(0, [onset, iv[0][0]])
    iv += [list(x) for x in getattr(plan, "KEEP_EXTRA", [])]        # manual fixes from the plan
    for a, b in _energy_silences() + [tuple(x) for x in getattr(plan, "CUT_EXTRA", [])]:
        a2, b2 = (a + 0.05, b - 0.05) if (a, b) not in [tuple(x) for x in getattr(plan, "CUT_EXTRA", [])] else (a, b)
        if b2 - a2 < 0.08:
            continue
        new = []
        for s, e in iv:
            if e <= a2 or s >= b2:
                new.append([s, e])
            else:
                if s < a2: new.append([s, a2])
                if e > b2: new.append([b2, e])
        iv = new
    iv.sort()
    merged = []
    for s, e in iv:
        if merged and s - merged[-1][1] < 0.10:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    merged = [m for m in merged if m[1] - m[0] > 0.06]
    merged[-1][1] = merged[-1][1] + getattr(plan, "OUTRO_TAIL", 0.35)
    json.dump(merged, open(cache, "w"))
    return merged


def build_timeline():
    out, t, k = [], 0.0, 0
    for s, e in keep_intervals():
        cuts = [s] + [c for c in FORCED if s + 0.2 < c < e - 0.2] + [e]
        pieces = []
        for a, b in zip(cuts, cuts[1:]):
            n = int(np.ceil((b - a) / MAX_SHOT))
            for j in range(n):
                pieces.append((a + (b - a) * j / n, a + (b - a) * (j + 1) / n))
        for ps, pe in pieces:
            z = ZOOMS[k % len(ZOOMS)]
            k += 1
            d = (pe - ps) / SPEED
            out.append(dict(src_s=ps, src_e=pe, out_s=t, out_e=t + d, z0=z, z1=z * 1.04, tag=""))
            t += d
    return out, t


def src_to_out(ts, tl):
    for seg in tl:
        if seg["src_s"] - 0.001 <= ts < seg["src_e"]:
            return seg["out_s"] + (ts - seg["src_s"]) / SPEED
    for seg in tl:
        if ts < seg["src_s"]:
            return seg["out_s"]
    return tl[-1]["out_e"]


def word_time(idx):
    """idx = word index, fractional index (20.5 = middle of word 20) or '@12.34' absolute source seconds."""
    if isinstance(idx, str):
        return float(idx[1:])
    i = int(idx)
    f = idx - i
    return words[i]["s"] + f * (words[i]["e"] - words[i]["s"])
