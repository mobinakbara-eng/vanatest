"""Recolour chosen LottieFiles animations to the VANA palette (exact colour map per file).  python3 lottie_brand.py RMX"""
import sys, json, os
RMX = sys.argv[1]
hx = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
MAP = {
 "calendar_5": {(0.99, 0.78, 0.18): "#063c5d", (0.93, 0.9, 1): "#e6ece8", (0.87, 0.04, 0.04): "#065d53", (0.75, 0.72, 0.84): "#a9b8b3", (0, 0.63, 0): "#063c5d", (1, 1, 1): "#fbfaf6"},
 "calculator_10": {(0.61, 0.63, 0.75): "#065d53", (0.17, 0.19, 0.32): "#17202e"},
 "percentage_12": {(0.12, 0.26, 1): "#065d53", (0.83, 0.83, 0.83): "#e3ddd0", "text": "#17202e"},
 "growth_chart_4": {(0.45, 0.76, 0.33): "#6aa397", (0, 0.55, 0.37): "#065d53"},
}
for name, m in MAP.items():
    a = json.load(open(os.path.join(RMX, "src", "lot", name + ".json")))
    miss = set()
    def rc(k):
        key = tuple(round(x, 2) for x in k[:3])
        if key in m: return hx(m[key]) + list(k[3:])
        miss.add(key); return k
    def walk(o):
        if isinstance(o, dict):
            if o.get("ty") in ("fl", "st") and "c" in o:
                k = o["c"]["k"]
                if k and isinstance(k[0], dict):
                    for kf in k:
                        for f in ("s", "e"):
                            if f in kf: kf[f] = rc(kf[f])
                else: o["c"]["k"] = rc(k)
            if "fc" in o and "text" in m: o["fc"] = hx(m["text"])
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(a)
    if name == "percentage_12":                     # lottie-web text glitches in sequence renders: the number is drawn in Gabarito by Caps.tsx
        a["layers"] = [l for l in a["layers"] if l["ty"] != 5]; a.pop("chars", None); a.pop("fonts", None)
    json.dump(a, open(os.path.join(RMX, "src", "lot", "use_" + name + ".json"), "w"))
    print(name, "unmapped:", miss or "none")
