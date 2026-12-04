"""VANA reel, style 3b (user feedback 2026-12-04): static camera; ONLY the main keywords go big behind him; most of the
time animated line icons + stats (VANA line style, drawn stroke by stroke) instead of text.
python3 vana_s4.py WORK OUT.mp4 [--preview t1,...]      (uses vana_s3.py, vana_real.py, WORK/out_masks.npy)"""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "vana_s3.py")).read()
exec(compile(_s[:_s.rindex('if __name__ == "__main__":')], "vana_s3.py", "exec"))

# ---------------------------------------------------------------- line icons (unit square, strokes drawn in order)
def arc(cx, cy, r, a0, a1, n=28): return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def circ(cx, cy, r): return arc(cx, cy, r, -math.pi / 2, 1.5 * math.pi, 36)
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
def bez(p0, p1, p2, n=20): return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in [i / n for i in range(n + 1)]]

ICONS = {
    "house": [[(0.08, 0.5), (0.5, 0.12), (0.92, 0.5)], [(0.2, 0.4), (0.2, 0.9), (0.8, 0.9), (0.8, 0.4)], [(0.42, 0.9), (0.42, 0.66), (0.58, 0.66), (0.58, 0.9)]],
    "calendar": [rect(0.12, 0.22, 0.88, 0.9), [(0.12, 0.38), (0.88, 0.38)], [(0.32, 0.1), (0.32, 0.3)], [(0.68, 0.1), (0.68, 0.3)]],
    "magnifier": [circ(0.42, 0.42, 0.27), [(0.62, 0.62), (0.9, 0.9)]],
    "person": [circ(0.5, 0.3, 0.15), arc(0.5, 0.98, 0.36, math.pi, 2 * math.pi)],
    "bulb": [arc(0.5, 0.4, 0.27, 0.72 * math.pi, 2.28 * math.pi), [(0.37, 0.64), (0.37, 0.78), (0.63, 0.78), (0.63, 0.64)], [(0.42, 0.88), (0.58, 0.88)],
             [(0.5, 0.0), (0.5, 0.05)], [(0.12, 0.12), (0.16, 0.16)], [(0.88, 0.12), (0.84, 0.16)]],
    "calc": [rect(0.2, 0.08, 0.8, 0.92), rect(0.3, 0.18, 0.7, 0.36)] + [rect(0.3 + 0.15 * c, 0.46 + 0.14 * r, 0.38 + 0.15 * c, 0.54 + 0.14 * r) for r in range(3) for c in range(3)],
    "hammer": [[(0.24, 0.9), (0.58, 0.42)], [(0.42, 0.24), (0.8, 0.5), (0.72, 0.62), (0.34, 0.36), (0.42, 0.24)]],
    "bank": [[(0.08, 0.36), (0.5, 0.1), (0.92, 0.36), (0.08, 0.36)]] + [[(x, 0.44), (x, 0.76)] for x in (0.22, 0.4, 0.6, 0.78)] + [[(0.14, 0.82), (0.86, 0.82)], [(0.08, 0.9), (0.92, 0.9)]],
    "leaf": [bez((0.18, 0.86), (0.12, 0.2), (0.86, 0.14)), bez((0.86, 0.14), (0.88, 0.8), (0.18, 0.86)), [(0.18, 0.86), (0.62, 0.4)]],
    "plan": [rect(0.08, 0.14, 0.92, 0.86), [(0.56, 0.14), (0.56, 0.46)], [(0.56, 0.6), (0.56, 0.86)], [(0.08, 0.56), (0.36, 0.56)], [(0.46, 0.56), (0.56, 0.56)]],
    "coin": [circ(0.5, 0.5, 0.4), circ(0.5, 0.5, 0.31)],
    "key": [circ(0.28, 0.5, 0.17), [(0.45, 0.5), (0.92, 0.5)], [(0.76, 0.5), (0.76, 0.66)], [(0.88, 0.5), (0.88, 0.62)]],
    "bubble": [[(0.22, 0.14), (0.78, 0.14)] + arc(0.78, 0.32, 0.18, -math.pi / 2, math.pi / 2, 12)[1:] + [(0.45, 0.5), (0.3, 0.68), (0.32, 0.5), (0.22, 0.5)]
               + arc(0.22, 0.32, 0.18, math.pi / 2, 1.5 * math.pi, 12)[1:]],
    "chart": [[(0.1, 0.08), (0.1, 0.9), (0.92, 0.9)], [(0.18, 0.74), (0.4, 0.52), (0.56, 0.6), (0.86, 0.24)], [(0.72, 0.24), (0.86, 0.24), (0.86, 0.38)]],
    "check": [[(0.16, 0.54), (0.4, 0.78), (0.86, 0.24)]],
    "cross": [[(0.2, 0.2), (0.8, 0.8)], [(0.8, 0.2), (0.2, 0.8)]],
}

def draw_strokes(d, strokes, p, S, off, col, w):
    segs = []
    for st in strokes:
        pts = [(off[0] + x * S, off[1] + y * S) for x, y in st]
        segs.append((pts, sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))))
    total = sum(L for _, L in segs); left = total * min(max(p, 0), 1)
    for pts, L in segs:
        if left <= 0: break
        out = [pts[0]]; acc = 0
        for i in range(len(pts) - 1):
            l = math.dist(pts[i], pts[i + 1])
            if acc + l <= left: out.append(pts[i + 1]); acc += l
            else:
                f = (left - acc) / max(l, 1e-6); out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); acc = left; break
        left -= L
        if len(out) > 1: d.line(out, fill=col + (255,), width=w, joint="curve")
        for q in (out[0], out[-1]): d.ellipse((q[0] - w / 2 + 0.5, q[1] - w / 2 + 0.5, q[0] + w / 2 - 0.5, q[1] + w / 2 - 0.5), fill=col + (255,))

def icon(name, S, p, col=TEAL, w=None):
    pad = 16; im = Image.new("RGBA", (S + 2 * pad, S + 2 * pad), (0, 0, 0, 0))
    draw_strokes(ImageDraw.Draw(im), ICONS[name], p, S, (pad, pad), col, w or max(6, int(S * 0.045)))
    return im

def tile(spr, label=None, lab_col=INK, pad=34):
    lab = tight(text_sprite(label, font("Gabarito", 46, "Bold"), lab_col)) if label else None
    wd = max(spr.width, lab.width if lab else 0) + 2 * pad
    ht = spr.height + 2 * pad + (lab.height + 18 if lab else 0)
    im = card(wd, ht)
    im.alpha_composite(spr, (int(im.width / 2 - spr.width / 2), 30 + pad))
    if lab: im.alpha_composite(lab, (int(im.width / 2 - lab.width / 2), 30 + pad + spr.height + 10))
    return im

def life(t, t0, t1, tin=0.22, tout=0.16):
    """(appear 0..1 with overshoot, vanish 0..1) or None outside"""
    if not (t0 <= t < t1 + tout): return None
    return ease_back((t - t0) / tin), ease((t - t1) / tout)

def show(lay, spr, cx, cy, t, t0, t1, bob=10, k=1.45):
    lf = life(t, t0, t1)
    if not lf: return
    pin, pout = lf
    if k != 1: spr = spr.resize((int(spr.width * k), int(spr.height * k)), Image.LANCZOS)
    cx = min(max(cx, spr.width / 2 - 20), W - spr.width / 2 + 20)
    place(lay, spr, cx, cy + bob * math.sin(2.4 * (t - t0)) - 40 * pout, alpha=min(1, (t - t0) / 0.08) * (1 - pout),
          scale=(0.55 + 0.45 * pin) * (1 - 0.25 * pout), blur=14 * pout)

def drawp(t, t0, d=0.55): return ease((t - t0 - 0.05) / d)

# ---------------------------------------------------------------- moments (times from the word timings)
R = lambda ri: span_of([ri])
def M_hook(back, front, t):                      # 40.000 empty flats: houses drawn on both sides, some "empty" (outline only)
    t0, t1 = wt(0, "40") + 0.1, R(0)[1]
    if not (t0 <= t < t1 + 0.2): return
    k = 0
    for side in (-1, 1):
        for j in range(3):
            st = t0 + 0.08 * k; k += 1
            col = TEAL if (k % 3) else MUTED
            show(front, icon("house", 150, drawp(t, st, 0.4), col), W / 2 + side * 390, 960 + j * 200, t, st, t1, bob=4, k=1.25)

def M_search(back, front, t):
    t0, t1 = wt(1, "3") - 0.15, wt(1, "suchen", key="e") + 0.1
    lf = life(t, t0, t1)
    if lf:
        ic = icon("calendar", 230, drawp(t, t0, 0.45), INK)
        d = ImageDraw.Draw(ic); f = 6 * ease((t - t0 - 0.35) / 1.1)
        for i in range(6):
            x0 = 16 + 0.2 * 230 + (i % 3) * 0.2 * 230; y0 = 16 + 0.46 * 230 + (i // 3) * 0.2 * 230
            if f - i > 0: d.rounded_rectangle((x0, y0, x0 + 0.14 * 230, y0 + 0.14 * 230), 8, fill=(TEAL if i < 3 else DBLUE) + (255,))
        show(front, tile(ic, "3–6 Monate"), 250, 470, t, t0, t1)
    t2 = wt(1, "wohnung") - 0.1                     # magnifier glides across behind him
    if t2 <= t < t2 + 1.4:
        u = (t - t2) / 1.4
        place(back, icon("magnifier", 260, 1.0, DBLUE), -150 + (W + 300) * (u * u * (3 - 2 * u)), 820 + 40 * math.sin(6 * u), blur=6 * math.sin(math.pi * u))

def M_queue(back, front, t):
    t0, t1 = wt(1, "riesen") - 0.15, R(1)[1] + 0.1
    lf = life(t, t0, t1)
    if not lf: return
    show(front, tile(icon("house", 190, drawp(t, t0, 0.4), TEAL), "Riesenschlange"), W - 230, 430, t, t0, t1)
    u = (t - t0) / (t1 - t0)
    for i in range(7):                               # people walking right, behind him
        x = -120 + 150 * i + 520 * u
        y = 1040 + 10 * abs(math.sin(9 * (t - t0) + i))
        place(back, icon("person", 130, 1.0, INK), x, y, alpha=(1 - lf[1]) * min(1, (t - t0) / 0.2))

def M_think(back, front, t):
    a, _ = R(2); tr = wt(2, "rechnen") - 0.05; tw = wt(2, "was") - 0.05
    show(front, icon("bulb", 230, drawp(t, a, 0.5), TEAL), W / 2, 420, t, a, tr - 0.05)
    lf = life(t, tr, tw)
    if lf:
        ic = icon("calc", 230, drawp(t, tr, 0.5), INK)
        n = fmt_de(300000 * ease((t - tr - 0.3) / 0.7))
        ic.alpha_composite(tight(text_sprite(n, font("Gabarito", 34, "Bold"), TEAL)), (int(0.62 * 230 + 16 - 150), int(0.2 * 230 + 16)))
        show(front, ic, W / 2, 420, t, tr, tw)

def M_umbau(back, front, t):
    t0, t1 = wt(2, "umb"), R(2)[1]
    show(front, tile(icon("hammer", 170, drawp(t, t0, 0.4), INK)), 190, 960, t, t0, t1)
    show(front, tight(text_sprite("?", font("IbarraRealNova", 260, "Bold"), TEAL)), W - 180, 960, t, t0 + 0.15, t1)

def M_energy(back, front, t):
    a, b = R(5); tk = wt(5, "kriegen") - 0.05
    lf = life(t, a, tk)
    if lf:
        im = card(560, 400); d = ImageDraw.Draw(im)
        cols = [(6, 93, 83), (60, 140, 90), (170, 180, 70), (220, 150, 60), (200, 80, 60)]
        for i, (lab, c) in enumerate(zip(["A+", "A", "B", "C", "D"], cols)):
            p = ease((t - a - 0.06 * i) / 0.3)
            wbar = (200 + 60 * i) * p
            y = 60 + i * 66
            d.rectangle((60, y, 60 + wbar, y + 52), fill=c + (255,))
            if p > 0.5: d.text((76, y + 40), lab, font=font("Gabarito", 38, "Black"), fill=WHITE + (255,), anchor="ls")
        pa = ease((t - a - 0.5) / 0.3)
        if pa > 0: d.polygon([(560, 86), (520 + 40 * (1 - pa) + 0, 66), (520, 106)], fill=INK + (255,))
        im.alpha_composite(tight(text_sprite("Effizienzhaus", font("Gabarito", 40, "Bold"), INK)), (330, 380))
        show(front, im, W / 2, 430, t, a, tk, k=1.15)
    show(front, tile(icon("leaf", 150, drawp(t, tk, 0.4), TEAL), "KfW-Förderung"), W / 2, 430, t, tk, b + 0.05)

def M_bank(back, front, t):
    t0, t1 = wt(7, "beispiel") - 0.05, R(7)[1]
    show(front, pill("BEISPIEL", font("Gabarito", 54, "Black"), INK, WHITE, padx=40, pady=22), W / 2, 330, t, t0, wt(7, "nehmen") - 0.05)
    tb = wt(7, "bank") - 0.15
    show(front, tile(icon("bank", 200, drawp(t, tb, 0.5), DBLUE), "Bankkredit"), W / 2, 430, t, tb, t1)

def M_plan(back, front, t):
    a, b = R(8); t0 = wt(8, "wohnung") - 0.1
    lf = life(t, t0, b)
    if lf:
        ic = icon("plan", 360, drawp(t, t0, 0.6), INK, w=10)
        p = ease((t - wt(8, "60")) / 0.25)
        if p > 0:
            ic.alpha_composite(tight(text_sprite("60 m²", font("IbarraRealNova", 92, "Bold"), TEAL)), (60, 120 + int(20 * (1 - p))))
        show(front, ic, W / 2, 430, t, t0, b, k=1.3)

def M_buy(back, front, t):
    t0, ts, b = wt(9, "kauf") - 0.1, wt(9, "sanierung") - 0.05, R(9)[1]
    show(front, tile(icon("key", 170, drawp(t, t0, 0.45), INK), "Kaufpreis"), 190, 1000, t, t0, b)
    show(front, tile(icon("hammer", 170, drawp(t, ts, 0.45), INK), "+60.000 €", TEAL), W - 190, 1000, t, ts, b)

def M_rent(back, front, t):
    a, b = R(10); t0 = wt(10, "miete") - 0.1
    lf = life(t, t0, b)
    if lf:
        ic = Image.new("RGBA", (260, 330), (0, 0, 0, 0))
        n = 1 + int(4 * ease((t - t0) / 0.9))
        d = ImageDraw.Draw(ic)
        for i in range(n):                       # stack of coins growing
            y = 290 - i * 46
            d.ellipse((30, y - 10, 230, y + 50), fill=DBLUE + (255,))
            d.ellipse((30, y - 30, 230, y + 30), fill=TEAL + (255,), outline=WHITE + (255,), width=4)
        d.text((130, 290 - (n - 1) * 46 + 14), "€", font=font("Gabarito", 52, "Black"), fill=WHITE + (255,), anchor="ms")
        show(front, tile(ic, "+950 € Miete", TEAL), 210, 520, t, t0, b)

def M_loan(back, front, t):
    a, b = R(11); t0 = a + 0.05
    show(front, tile(icon("bank", 190, drawp(t, t0, 0.5), DBLUE), "−1.150 € Kredit", DBLUE), W - 220, 520, t, t0, b)

def M_equity(back, front, t):
    a, b = R(12); t0 = wt(12, "tilgung") - 0.1
    lf = life(t, wt(12, "350") - 0.1, b + 0.1)
    if lf:
        S = 200; ic = icon("house", S, 1.0, TEAL)
        fill = ease((t - t0) / 0.8)
        if fill > 0:
            m = Image.new("L", ic.size, 0)
            ImageDraw.Draw(m).polygon([(16 + 0.2 * S, 16 + 0.9 * S), (16 + 0.8 * S, 16 + 0.9 * S), (16 + 0.8 * S, 16 + (0.9 - 0.5 * fill) * S), (16 + 0.2 * S, 16 + (0.9 - 0.5 * fill) * S)], fill=150)
            col = Image.new("RGBA", ic.size, TEAL + (255,)); col.putalpha(m); ic.alpha_composite(col)
        show(front, tile(ic, "dein Vermögen", TEAL), W - 210, 1000, t, wt(12, "350") - 0.1, b + 0.1)

def M_profit(back, front, t):
    tm, te, ts, b = wt(13, "miete") - 0.1, wt(13, "einkauf") - 0.1, wt(13, "sanierung") - 0.1, R(13)[1]
    lf = life(t, tm, te - 0.1)
    if lf:
        ic = icon("house", 180, drawp(t, tm, 0.3), MUTED); ic.alpha_composite(icon("cross", 180, ease((t - tm - 0.2) / 0.2), (200, 70, 60)))
        show(front, tile(ic, "Miete"), W - 210, 1000, t, tm, te - 0.1)
    for (tt, nm, lab, x) in ((te, "key", "Einkauf", 200), (ts, "hammer", "Sanierung", W - 200)):
        if life(t, tt, b):
            ic = icon(nm, 170, drawp(t, tt, 0.35), INK); ic.alpha_composite(icon("check", 100, ease((t - tt - 0.3) / 0.2), TEAL), (100, 100))
            show(front, tile(ic, lab, TEAL), x, 1000, t, tt, b)

def M_comment(back, front, t):
    a, b = R(15); t0 = wt(15, "kommentare") - 0.15
    lf = life(t, t0, b + 1)
    if lf:
        ic = icon("bubble", 200, drawp(t, t0, 0.4), INK)
        d = ImageDraw.Draw(ic)
        for i in range(3):
            if math.sin(10 * (t - t0) - i) > -0.3:
                x = 16 + (0.34 + 0.16 * i) * 200; y = 16 + 0.32 * 200
                d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=TEAL + (255,))
        show(front, ic, 190, 1000, t, t0, b + 1)

MOMENTS = [M_hook, M_search, M_queue, M_think, M_umbau, M_energy, M_bank, M_plan, M_buy, M_rent, M_loan, M_equity, M_profit, M_comment]

# keywords that go big behind him (everything else: icons)
KEEP = {"BERLIN", "40.000", "UMBAU", "40 %", "240.000", "350 €", "GEWINN", "VANA", "WARUM"}
HEADS = [h for h in headlines() if h["big"] and h["big"][0].upper().strip("?.,") in KEEP]
CARD_BEATS = [b for b in BEATS if b["fn"].__name__ == "c_zuschuss"]

# full-screen parts (he reads from the floor): add line icons to the number swaps
_fs_layer_old = fs_layer
def fs_layer(t):
    lay = _fs_layer_old(t)
    a3, b3 = FS[0]; a4, b4 = FS[1]
    if a3 <= t < b3: show(lay, icon("bank", 230, drawp(t, a3, 0.5), DBLUE), W / 2, 1330, t, a3, b3 - 0.1)
    if a4 <= t < b4: show(lay, icon("house", 230, drawp(t, a4, 0.5), TEAL), W / 2, 1330, t, a4, b4 - 0.1)
    return lay

def compose(src_rgb, t):
    for a, b in FS:
        if a <= t < b:
            return fs_frame(src_rgb, t)
    bg, pr = base_layers(src_rgb, t)
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for h in HEADS:
        draw_headline(back, front, t, h); deco(front, t, h)
    for m in MOMENTS:
        m(back, front, t)
    draw_cards(back, front, t)
    bg.alpha_composite(back); bg.alpha_composite(pr); bg.alpha_composite(front)
    return bg

def events_s4():
    ev = events()
    starts = [wt(0, "40") + 0.1, wt(1, "3") - 0.15, wt(1, "riesen") - 0.15, R(2)[0], wt(2, "rechnen") - 0.05, wt(2, "umb"), R(5)[0],
              wt(5, "kriegen") - 0.05, wt(7, "beispiel") - 0.05, wt(7, "bank") - 0.15, wt(8, "wohnung") - 0.1, wt(9, "kauf") - 0.1,
              wt(9, "sanierung") - 0.05, wt(10, "miete") - 0.1, R(11)[0] + 0.05, wt(12, "350") - 0.1, wt(13, "miete") - 0.1,
              wt(13, "einkauf") - 0.1, wt(13, "sanierung") - 0.1, wt(15, "kommentare") - 0.15]
    ev["pops"] = starts
    ev["mg_in"] = [wt(1, "wohnung") - 0.1 + 0.2, wt(1, "riesen")] + [b["t0"] + 0.15 for b in CARD_BEATS] + [a + 0.15 for a, _ in FS]
    ev["mg_out"] = [b["t1"] + 0.2 for b in CARD_BEATS] + [b - 0.05 for _, b in FS]
    ev["ticks"] = [h["big"][1] for h in HEADS]
    return ev

if __name__ == "__main__":
    out = sys.argv[2]
    json.dump(events_s4(), open(os.path.join(WORK, "vana_real_events.json"), "w"), indent=0)
    if len(sys.argv) > 3 and sys.argv[3] == "--preview":
        os.makedirs(out, exist_ok=True)
        for t in [float(x) for x in sys.argv[4].split(",")]:
            p = piece_at(t); st = p["s"] + (t - p["o"]) * SPEED
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.3f}", "-i", os.path.join(WORK, "source.mp4"), "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            src = np.frombuffer(raw[:SW * SH * 3], np.uint8).reshape(SH, SW, 3)
            compose(src, t).convert("RGB").resize((360, 640)).save(os.path.join(out, f"p_{t:05.2f}.jpg"))
        print("preview done"); sys.exit()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for p in PIECES:
        n_p = int(round((p["o"] + dur(p)) * FPS)) - int(round(p["o"] * FPS))
        gen = frames_for_piece(p); last = None
        for k in range(n_p):
            fr = next(gen, None); last = fr if fr is not None else last
            enc.stdin.write(np.asarray(compose(last, (int(round(p["o"] * FPS)) + k) / FPS).convert("RGB")).tobytes())
            i += 1
        print("frame", i, flush=True)
    enc.stdin.close(); enc.wait()
