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
def find(p):
    for s, e, off in bank:
        if s - 0.005 <= p["s"] and p["e"] <= e + 0.005:
            return off, s
missing = [p for p in ev["pieces"] if find(p) is None]
if missing:
    print("isolating", len(missing), "new pieces,", round(sum(p["e"] - p["s"] for p in missing), 1), "s")
    new = isolate(missing)
    old_n = len(bank_audio); off = old_n
    bank_audio = np.concatenate([bank_audio, new[:sum(int(p["e"] * SR) - int(p["s"] * SR) for p in missing)]])
    meta = (json.load(open(iso_meta)) if os.path.exists(iso_meta) else []) + [dict(s=p["s"], e=p["e"]) for p in missing]
    for p in missing:
        L = int(p["e"] * SR) - int(p["s"] * SR); bank.append((p["s"], p["e"], off)); off += L
    sf.write(iso_wav, bank_audio, SR, subtype="PCM_16"); json.dump(meta, open(iso_meta, "w"))
parts = []
for p in ev["pieces"]:
    off, s = find(p)
    i = off + int(round((p["s"] - s) * SR)); L = int(round((p["e"] - p["s"]) * SR))
    x = bank_audio[i:i + L].copy()
    if len(x) > 2 * fd:
        x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
    parts.append(x)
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
win = int(0.08 * SR)
venv = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
duck = 1 - (1 - db(-4)) * np.clip(venv / (v_rms * 0.6), 0, 1)
duck = np.convolve(duck, np.ones(win) / win, mode="same")
mix = np.stack([voice, voice], 1) + m * duck[:, None]

def sfx(name):
    for ext in (".flac", ".wav"):
        p = os.path.join(ASSETS, "sfx", name + ext)
        if os.path.exists(p):
            return load(p)
def place(x, t, peak_db):
    if t is None:
        return
    x = x / (np.max(np.abs(x)) + 1e-9) * db(peak_db + ev.get("sfx_db", 0.0))   # sfx_db: per-video trim (many shot changes -> many whooshes)
    i = max(int(t * SR), 0)
    L = min(len(x), N - i)
    if L > 0:
        mix[i:i + L] += x[:L]

WH, TK, PP, DG = sfx("whoosh"), sfx("tick"), sfx("pop"), sfx("ding")
for t in ev["mg_in"]:
    place(WH, t - 0.2, -19)
for t in ev["mg_out"]:
    place(WH, t - 0.1, -23)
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
if peak > 0.89:                     # gentle soft-clip only on the few peaks above the ceiling
    y = np.where(np.abs(y) > 0.8, np.sign(y) * (0.8 + 0.09 * np.tanh((np.abs(y) - 0.8) / 0.09)), y)
sf.write(out, y.astype(np.float32), SR, subtype="PCM_24")
print("wrote", out, round(N / SR, 2), "s")
