"""Prepare a new raw video for editing.

    python3 prepare.py SOURCE WORKDIR
SOURCE = local file, Google Drive share link, Dropbox link, or any direct https URL.
Creates in WORKDIR: source.mp4, orig.wav, vocals.wav, no_vocals.wav, words.json, transcript.txt,
faces.json, masks_src.npy.  Every step is skipped when its output already exists.
"""
import sys, os, re, json, subprocess, shutil
import numpy as np

src, work = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(work, exist_ok=True)
P = lambda n: os.path.join(work, n)

def run(cmd, **kw):
    print("+", " ".join(cmd[:6]), "...", flush=True)
    return subprocess.run(cmd, check=True, **kw)

# ---------------------------------------------------------------- 1. fetch
if not os.path.exists(P("source.mp4")):
    if os.path.exists(src):
        shutil.copy(src, P("source.mp4"))
    elif "drive.google.com" in src or "docs.google.com" in src:
        import gdown
        m = re.search(r"/d/([\w-]+)|id=([\w-]+)", src)
        fid = (m.group(1) or m.group(2)) if m else None
        gdown.download(id=fid, output=P("source.mp4"), quiet=False) if fid else gdown.download(src, P("source.mp4"), quiet=False, fuzzy=True)
    elif "dropbox.com" in src:
        url = re.sub(r"[?&]dl=0", "", src)
        url += ("&" if "?" in url else "?") + "dl=1"
        run(["curl", "-L", "--fail", "-o", P("source.mp4"), url])
    else:
        run(["curl", "-L", "--fail", "-o", P("source.mp4"), src])
    head = open(P("source.mp4"), "rb").read(512)
    if b"<html" in head.lower() or b"<!doctype" in head.lower():
        sys.exit("Download returned a web page, not a video: the link is probably not shared as 'Anyone with the link'.")

probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size", "-of", "json", P("source.mp4")],
        capture_output=True, text=True).stdout)
print(json.dumps(probe, indent=1))

# ---------------------------------------------------------------- 2. audio + voice/music split
if not os.path.exists(P("orig.wav")):
    run(["ffmpeg", "-v", "error", "-y", "-i", P("source.mp4"), "-vn", "-ac", "2", "-ar", "44100", P("orig.wav")])
if not os.path.exists(P("vocals.wav")):
    run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", P("sep"), P("orig.wav")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.copy(P("sep/htdemucs/orig/vocals.wav"), P("vocals.wav"))
    shutil.copy(P("sep/htdemucs/orig/no_vocals.wav"), P("no_vocals.wav"))

# ---------------------------------------------------------------- 3. transcript with word timings
if not os.path.exists(P("words.json")):
    import librosa
    from faster_whisper import WhisperModel
    a, _ = librosa.load(P("vocals.wav"), sr=16000)   # pass an array: faster-whisper's own decoder breaks on new PyAV
    m = WhisperModel(os.environ.get("WHISPER_MODEL", "medium"), device="cpu", compute_type="int8")
    segs, info = m.transcribe(a, language=os.environ.get("LANG_CODE", "de"), word_timestamps=True,
                              initial_prompt=os.environ.get("WHISPER_PROMPT", "ImmoCare4U, Kurzzeitvermietung, Immobilienverwaltung, Eigentümer, Vermieter, Berlin."))
    out, lines = [], []
    for s in segs:
        lines.append(f"{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}")
        for w in s.words:
            out.append(dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)))
    json.dump(out, open(P("words.json"), "w"), ensure_ascii=False, indent=0)
    open(P("transcript.txt"), "w").write("\n".join(lines) + "\n")
words = json.load(open(P("words.json")))
print(open(P("transcript.txt")).read())
print("WORD INDEX (use these in the plan):")
print("  ".join(f"{i}:{w['w']}@{w['s']}" for i, w in enumerate(words)))

# ---------------------------------------------------------------- 3b. cut check: loud voice not covered by any word
import librosa
y, sr = librosa.load(P("vocals.wav"), sr=16000)
d = 20 * np.log10(librosa.feature.rms(y=y, frame_length=640, hop_length=160)[0] + 1e-6)
cover = np.zeros(len(d), bool)
for x in words:
    cover[int((x["s"] - 0.04) * 100):int((x["e"] + 0.06) * 100)] = True
extra, st = [], None
for i, v in enumerate((d > -24) & ~cover):
    if v and st is None: st = i
    if not v and st is not None:
        if i - st >= 6: extra.append((st / 100, i / 100, round(float(d[st:i].max()), 1)))
        st = None
print("LOUD BUT NOT IN ANY WORD (speech whisper missed, or breath/noise) -> decide KEEP_EXTRA/CUT_EXTRA:", extra)

# ---------------------------------------------------------------- 4. face positions (zoom framing)
if not os.path.exists(P("faces.json")):
    import cv2   # needs opencv-python-headless<5 (5.x dropped CascadeClassifier)
    cap = cv2.VideoCapture(P("source.mp4"))
    fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    res, i = {}, 0
    vfps = cap.get(cv2.CAP_PROP_FPS) or 30
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % 5 == 0:
            h0, w0 = f.shape[:2]
            sc = 480 / w0
            g = cv2.cvtColor(cv2.resize(f, (480, int(h0 * sc))), cv2.COLOR_BGR2GRAY)
            d = fc.detectMultiScale(g, 1.1, 5, minSize=(50, 50))
            if len(d):
                x, y, w, h = [int(v) for v in max(d, key=lambda r: r[2] * r[3])]
                res[int(round(i / vfps * 30))] = [(x + w / 2) / sc, (y + h / 2) / sc, w / sc]   # keyed by 30 fps frame
        i += 1
    json.dump(res, open(P("faces.json"), "w"))
    print("faces detected in", len(res), "of", i // 5, "sampled frames")

# ---------------------------------------------------------------- 5. person masks (colour subject / soft background)
if not os.path.exists(P("masks_src.npy")):
    from PIL import Image
    from rembg import remove, new_session
    sess = new_session("u2net_human_seg")
    import cv2
    cap = cv2.VideoCapture(P("source.mp4")); ok, fr = cap.read(); cap.release()
    MW = 360; MH = int(round(MW * fr.shape[0] / fr.shape[1] / 2) * 2)   # displayed (rotation-applied) aspect
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", P("source.mp4"), "-vf", f"fps=30,scale={MW}:{MH}", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    masks, n = [], 0
    while True:
        b = dec.stdout.read(MW * MH * 3)
        if len(b) < MW * MH * 3:
            break
        im = Image.fromarray(np.frombuffer(b, np.uint8).reshape(MH, MW, 3))
        masks.append(np.asarray(remove(im, session=sess, only_mask=True)))
        n += 1
        if n % 100 == 0:
            print("masks", n, flush=True)
    np.save(P("masks_src.npy"), np.stack(masks))
print("prepare done:", work)
