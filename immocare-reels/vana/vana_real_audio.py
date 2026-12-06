"""Audio for the VANA reel from the real recording.  python3 vana_real_audio.py WORK OUT.wav"""
import sys, os, json, subprocess
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.abspath(sys.argv[1])
ASSETS = "/home/user/vanatest/immocare-reels/assets"
SR = 48000
ev = json.load(open(os.path.join(WORK, "vana_real_events.json")))
N = int(round(ev["total"] * SR))
db = lambda x: 10 ** (x / 20)

def load(path, mono=False):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    return a if mono else a.reshape(-1, 2)

# voice: selected pieces of the ORIGINAL recording -> ElevenLabs voice isolation (one call) -> EQ/comp -> tempo
SPEED = ev.get("speed", 1.0)
iso_wav = os.path.join(WORK, "voice_isolated.wav")         # concat of already isolated pieces (reused across re-edits)
iso_meta = os.path.join(WORK, "iso_pieces.json")           # [{s, e}] in the order they sit in iso_wav
orig = load(os.path.join(WORK, "orig.wav"), mono=True)
fd = int(0.008 * SR)
def cut(a, s, e):
    x = a[int(s * SR):int(e * SR)].copy()
    if len(x) > 2 * fd:
        x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
    return x
def isolate(pcs):
    """one ElevenLabs audio-isolation call for the given pieces of the original recording"""
    cat_path = os.path.join(WORK, "voice_concat.wav")
    sf.write(cat_path, np.concatenate([cut(orig, p["s"], p["e"]) for p in pcs]), SR, subtype="PCM_16")
    iso_mp3 = os.path.join(WORK, "voice_isolated_part.mp3")
    r = subprocess.run(["curl", "-s", "-X", "POST", "https://api.elevenlabs.io/v1/audio-isolation", "-F", f"audio=@{cat_path};type=audio/wav",
                        "-o", iso_mp3, "-w", "%{http_code}"], capture_output=True, text=True)
    assert r.stdout.strip() == "200", ("isolation failed", r.stdout, open(iso_mp3, "rb").read(300))
    return load(iso_mp3, mono=True)
bank, bank_audio = [], np.zeros(0, np.float32)
if os.path.exists(iso_wav) and os.path.exists(iso_meta):
    bank_audio = load(iso_wav, mono=True); off = 0
    for p in json.load(open(iso_meta)):
        L = int(p["e"] * SR) - int(p["s"] * SR); bank.append((p["s"], p["e"], off)); off += L
    bank_audio = np.pad(bank_audio, (0, max(0, off - len(bank_audio))))   # the isolation mp3 can come back a few ms short
# reuse: a piece is stitched from already isolated stretches; only the parts no stretch covers are isolated
# (with 0.15 s of context each side), so a re-edit with other padding costs a few seconds of credits, not the whole video
def pick(t, m):
    for k in range(len(bank) - 1, -1, -1):                       # newest first (gap fills carry clean margins)
        s_, e_, off_ = bank[k]
        if s_ + m - 0.005 <= t < e_ - m + 0.005: return k
    return None
def gaps(p):
    out, t = [], p["s"]
    while t < p["e"] - 1e-4:
        if pick(t, 0.0) is None:
            g0 = t
            while t < p["e"] - 1e-4 and pick(t, 0.0) is None: t += 0.005
            out.append([g0, min(t, p["e"])])
        else: t += 0.005
    return out
miss = sorted(g for p in ev["pieces"] for g in gaps(p))
if miss:
    CTX = 0.15; reqs = []
    for g0, g1 in miss:
        a_, b_ = max(g0 - CTX, 0), min(g1 + CTX, len(orig) / SR)
        if reqs and a_ <= reqs[-1]["e"]: reqs[-1]["e"] = max(reqs[-1]["e"], b_)
        else: reqs.append(dict(s=a_, e=b_))
    print("isolating", len(reqs), "uncovered stretches,", round(sum(r["e"] - r["s"] for r in reqs), 1), "s")
    new = isolate(reqs); off = len(bank_audio)
    need_ = sum(int(r["e"] * SR) - int(r["s"] * SR) for r in reqs)
    bank_audio = np.concatenate([bank_audio, np.pad(new, (0, max(0, need_ - len(new))))[:need_]])
    meta = (json.load(open(iso_meta)) if os.path.exists(iso_meta) else []) + [dict(s=r["s"], e=r["e"]) for r in reqs]
    for r in reqs:
        L = int(r["e"] * SR) - int(r["s"] * SR); bank.append((r["s"], r["e"], off)); off += L
    sf.write(iso_wav, bank_audio, SR, subtype="PCM_16"); json.dump(meta, open(iso_meta, "w"))
def piece_audio(p):
    L = int(round((p["e"] - p["s"]) * SR)); out = np.zeros(L, np.float32); t = p["s"]; STEP = 0.01
    while t < p["e"] - 1e-6:
        k = pick(t, 0.03)
        if k is None: k = pick(t, 0.0)
        s_, e_, off_ = bank[k]; t1 = min(t + STEP, p["e"])
        i0, i1 = int(round((t - p["s"]) * SR)), min(int(round((t1 - p["s"]) * SR)), L)
        j = off_ + int(round((t - s_) * SR)); out[i0:i1] = bank_audio[j:j + (i1 - i0)]
        t = t1
    return out
parts = []
for p in ev["pieces"]:
    x = piece_audio(p)
    if len(x) > 2 * fd:
        x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
    parts.append(x)
# level match between takes (EDITOR_PLAYBOOK 5 (R)): pieces > 2 dB off the median move 70 % of the way back, max 6 dB
def lvl(x):
    v = x[np.abs(x) > 0.01]
    return 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-9) if len(v) > SR * 0.1 else None
L_ = [lvl(x) for x in parts]; med_ = np.median([l for l in L_ if l is not None])
for k, l in enumerate(L_):
    if l is not None and abs(l - med_) > 2:
        g = float(np.clip((med_ - l) * 0.7, -6, 6)); parts[k] = parts[k] * db(g); print(f"piece {k}: level {l - med_:+.1f} dB -> gain {g:+.1f} dB")
voice_cut = os.path.join(WORK, "voice_cut.wav")
cut_audio = np.concatenate(parts)
swap = os.environ.get("VOICE_SWAP")   # speech-to-speech result of voice_cut.wav (same timing, other voice)
if swap:
    sw = load(swap, mono=True)
    sw = np.pad(sw, (0, max(0, len(cut_audio) - len(sw))))[:len(cut_audio)]
    print("voice swapped from", os.path.basename(swap))
    voice_cut = os.path.join(WORK, "voice_cut_swap.wav")
    cut_audio = sw
sf.write(voice_cut, cut_audio, SR, subtype="FLOAT")
proc = os.path.join(WORK, "voice_final.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice_cut, "-af",
                "highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=9000:t=h:w=0.7:g=1.5,"
                f"acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,atempo={SPEED}",
                "-ar", str(SR), "-ac", "1", proc], check=True)
voice = load(proc, mono=True)[:N]
voice = np.pad(voice, (0, max(0, N - len(voice))))
print("voice", round(len(load(proc, mono=True)) / SR, 2), "s vs timeline", round(N / SR, 2), "s")
v_rms = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2))

# music: seamless loop over exactly N samples (crossfade the tail into the head)
mus = load(os.path.join(ASSETS, "music", "pophouse_123bpm_20s.mp3"))
xf = SR
need = N + xf
while len(mus) < need:
    fade = np.linspace(0, 1, xf)[:, None]
    mus = np.concatenate([mus[:-xf], mus[-xf:] * (1 - fade) + mus[:xf] * fade, mus[xf:]])
m = mus[:need].copy()
fade = np.linspace(0, 1, xf)[:, None]
m[:xf] = m[:xf] * fade + m[N:N + xf] * (1 - fade)
m = m[:N]
m *= v_rms * db(-17) / (np.sqrt(np.mean(m ** 2)) + 1e-9)
# ducking (R): music rests -17 dB under the voice and ducks a further DUCK_DB while he speaks; attack 50 ms, release 350 ms
DUCK_DB = ev.get("duck_db", -7.0)
win = int(0.03 * SR)
venv = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
tgt = 1 - (1 - db(DUCK_DB)) * np.clip(venv / (v_rms * 0.6), 0, 1)
hop = int(0.005 * SR); tg = tgt[::hop]; g = np.empty_like(tg); cur = 1.0
aA, aR = np.exp(-0.005 / 0.05), np.exp(-0.005 / 0.35)
for k, x in enumerate(tg):
    cur = (aA if x < cur else aR) * cur + (1 - (aA if x < cur else aR)) * x; g[k] = cur
duck = np.interp(np.arange(len(tgt)), np.arange(len(g)) * hop, g).astype(np.float32)
mix = np.stack([voice, voice], 1) + m * duck[:, None]

def sfx(name):
    for ext in (".flac", ".wav"):
        p = os.path.join(ASSETS, "sfx", name + ext)
        if os.path.exists(p):
            return load(p)
def place(x, t, peak_db):
    """t = the moment the SFX should HIT: the file's peak lands there (R: align by peak, not by file start)"""
    if t is None:
        return
    t = t - np.argmax(np.abs(x).max(1) if x.ndim > 1 else np.abs(x)) / SR
    x = x / (np.max(np.abs(x)) + 1e-9) * db(peak_db + ev.get("sfx_db", 0.0))   # sfx_db: per-video trim (many shot changes -> many whooshes)
    i = max(int(t * SR), 0)
    L = min(len(x), N - i)
    if L > 0:
        mix[i:i + L] += x[:L]

WH, TK, PP, DG = sfx("whoosh"), sfx("tick"), sfx("pop"), sfx("ding")
for t in ev["mg_in"]:
    place(WH, t + 0.05, -19)          # mg_in = cut - 0.05: the whoosh peak lands on the cut frame
for t in ev["mg_out"]:
    place(WH, t + 0.1, -23)
for t in ev["ticks"]:
    place(TK, t, -26)
for t in ev["pops"]:
    place(PP, t, -24)
place(DG, ev["ding"], -18)

out = sys.argv[2]
tmp = os.path.join(WORK, "vana_mix_raw.wav")
sf.write(tmp, mix, SR, subtype="FLOAT")
# fixed gain to -14 LUFS (loudnorm's dynamic mode fades in at the start, which would break the loop seam)
meas = subprocess.run(["ffmpeg", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float([l for l in meas.splitlines() if l.strip().startswith("I:")][-1].split()[1])
g = 10 ** ((-14 - I) / 20)
y = mix * g
peak = np.max(np.abs(y))
# soft-clip only the few peaks above the knee; ceiling 0.84 (-1.5 dBFS) leaves room for inter-sample peaks (target <= -1 dBTP)
KNEE, CEIL = 0.72, 0.84
if peak > KNEE:
    y = np.where(np.abs(y) > KNEE, np.sign(y) * (KNEE + (CEIL - KNEE) * np.tanh((np.abs(y) - KNEE) / (CEIL - KNEE))), y)
sf.write(out, y.astype(np.float32), SR, subtype="PCM_24")
print("wrote", out, round(N / SR, 2), "s")
