# Same café clip as 2026-12-01_cafe_einstein.py, in "style 2" (warm cinematic) — render with render_s2.py.
# Style reference: user's sample #2 (dark-red editor showcase, Dec 2026): arc text around the head, Anton + script,
# doodles, design-tool box, B&W moment, face collage, torn-paper cuts, AI-image b-roll with stamped words.

FORCED = [14.70, 15.18, 15.62, 17.02]
BG_BLUR = 1.0

CARDS = [
    dict(pos="low", layout="arc", doodles=[dict(kind="spark", t=1)],
         lines=[("s", [("was", 0), ("geht", 1), ("ab,", 2)]), ("B", [("LEUTE?", 3)])]),
    dict(pos="low", layout="vertical", bw=True, lines=[("s", [("ich", 4)]), ("B", [("BIN'S.", 5)])]),
    dict(pos="low", lines=[("s", [("ich", 6), ("wollte", 7), ("euch", 8), ("gern", 9), ("was", 10)]), ("B", [("ERZÄHLEN", 11)])]),
    dict(pos="low", layout="box", lines=[("s", [("über", 12), ("unsere", 13)]), ("B", [("FIRMA", 14)])]),
    dict(pos="low", lines=[("s", [("wir", 16), ("machen", 17)])]),
    dict(pos="low", doodles=[dict(kind="underline", t=20.5)], lines=[("B", [("IMMOBILIEN", 20)]), ("O", [("verwaltung", 20.5)])]),
    dict(pos="low", doodles=[dict(kind="spark", t=24)], lines=[("s", [("sowie", 21), ("die", 23)]), ("O", [("Pflege", 24)])]),
    dict(pos="low", collage=True, lines=[("s", [("und", 25), ("wir", 26), ("arbeiten", 27)]), ("B", [("SEHR", 28)]), ("B", [("SEHR", 29)]), ("B", [("SEHR", "@15.64")])]),
    dict(pos="low", layout="arc", lines=[("s", [("eng", "@15.98"), ("mit", 33), ("euch", 34)]), ("B", [("ZUSAMMEN", 35)])]),
    dict(pos="low", layout="bbox", lines=[("s", [("unseren", 36)]), ("B", [("EIGENTÜMERN", 37)]), ("O", [("& Vermietern", 38)])]),
    dict(pos="low", doodles=[dict(kind="exclaim", t=43)], lines=[("s", [("um", 40), ("mehr", 41), ("zu", 42)]), ("B", [("ERFAHREN", 43)])]),
    dict(pos="low", lines=[("s", [("bei", 47), ("unserem", 48)]), ("T2", [("EINSTEIN", 49)]), ("O", [("Kaffee", 50)])]),
]

INSERTS = [
    dict(kind="logo", start=15, until=19),
    dict(kind="rent", start=19, dur=1.40),
    dict(kind="pin", start=44, until=48),
]

MG_TEXT = dict(rent_small="kurze", rent_big="VERMIETUNGEN",
               pin_big="KOMMT", pin_accent="vorbei!", pin_label="Einstein Kaffee", pin_sub="Berlin")

# AI b-roll (ElevenLabs gpt-image-2.5, Dec 2026), vertical crops upscaled with Real-ESRGAN
BROLL = dict(rent="../assets/broll/apartment_9x16.jpg", pin="../assets/broll/berlin_9x16.jpg")
