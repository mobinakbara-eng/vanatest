"""SFX cue list for style 4: whoosh on every shot change and into/out of the full-screen scene, tick on every key word.
python3 vana_events.py WORK RMX      (updates WORK/vana_real_events.json, then run vana_real_audio.py WORK mix.wav)"""
import sys, os, json
WORK, RMX = sys.argv[1], sys.argv[2]
c = json.load(open(os.path.join(WORK, "camera10.json")))
k = json.load(open(os.path.join(RMX, "public", "caps.json")))
p = os.path.join(WORK, "vana_real_events.json"); ev = json.load(open(p))
ev["pops"] = []
ev["mg_in"] = [t - 0.05 for t in c["cuts"][1:]] + [c["fs"][0] + 0.1]
ev["mg_out"] = [c["fs"][1] - 0.05]
ev["ticks"] = [w["t"] for ln in k["lines"] for w in ln["words"] if w["key"]]
json.dump(ev, open(p, "w"), indent=0)
print({a: len(b) if isinstance(b, list) else b for a, b in ev.items()})
