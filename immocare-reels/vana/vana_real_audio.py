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
iso_wav = os.path.join(WORK, "voice_isolated.wav")
if not os.path.exists(iso_wav):
    orig = load(os.path.join(WORK, "orig.wav"), mono=True)
    fd = int(0.008 * SR)
    parts = []
    for p in ev["pieces"]:
        a = orig[int(p["s"] * SR):int(p["e"] * SR)].copy()
        if len(a) > 2 * fd:
            a[:fd] *= np.linspace(0, 1, fd); a[-fd:] *= np.linspace(1, 0, fd)
        parts.append(a)
    cat = np.concatenate(parts)
    cat_path = os.path.join(WORK, "voice_concat.wav")
    sf.write(cat_path, cat, SR, subtype="PCM_16")
    iso_mp3 = os.path.join(WORK, "voice_isolated.mp3")
    r = subprocess.run(["curl", "-s", "-X", "POST", "https://api.elevenlabs.io/v1/audio-isolation", "-F", f"audio=@{cat_path};type=audio/wav",
                        "-o", iso_mp3, "-w", "%{http_code}"], capture_output=True, text=True)
    assert r.stdout.strip() == "200", ("isolation failed", r.stdout, open(iso_mp3, "rb").read(300))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", iso_mp3, "-ar", str(SR), "-ac", "1", iso_wav], check=True)
proc = os.path.join(WORK, "voice_final.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", iso_wav, "-af",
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
    x = x / (np.max(np.abs(x)) + 1e-9) * db(peak_db)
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
