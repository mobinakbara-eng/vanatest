# Plan for the first ImmoCare4U reel (Einstein Kaffee, Dec 2026). Use as the template for new videos.
# Word indices refer to WORK/words.json (print them with: python3 pipeline/transcribe.py --list).
# Transcript (corrected): "Was geht ab, Leute? Ich bin's. Ich wollte euch gern was erzählen über unsere Firma,
# ImmoCare4U. Wir machen kurze Vermietungen, Immobilienverwaltungen sowie die Pflege, und wir arbeiten sehr,
# sehr, sehr eng mit euch zusammen, unseren Eigentümern und Vermietern. Um mehr zu erfahren, kommt gerne
# vorbei bei unserem Einstein Kaffee."

FORCED = [14.70, 15.18, 15.62, 17.02]   # cut on every "sehr" so each gets its own punch-in
BG_BLUR = 1.3                            # mild background blur (user: "nur ein bisschen weich")

# Caption cards. styles: s small white, B big white, O orange italic, T2 extra-big title
# pos: "low" (lower third) or "top" (with top_y); behind=True puts the text behind the person.
CARDS = [
    dict(pos="low", lines=[("s", [("was", 0), ("geht", 1), ("ab,", 2)]), ("B", [("LEUTE?", 3)])]),
    dict(pos="low", lines=[("s", [("ich", 4)]), ("B", [("BIN'S.", 5)])]),
    dict(pos="low", lines=[("s", [("ich", 6), ("wollte", 7), ("euch", 8), ("gern", 9), ("was", 10)]), ("B", [("ERZÄHLEN", 11)])]),
    dict(pos="low", lines=[("s", [("über", 12), ("unsere", 13)]), ("B", [("FIRMA", 14)])]),
    dict(pos="low", lines=[("s", [("wir", 16), ("machen", 17)])]),
    dict(pos="low", lines=[("B", [("IMMOBILIEN", 20)]), ("O", [("verwaltung", 20.5)])]),
    dict(pos="low", lines=[("s", [("sowie", 21), ("die", 23)]), ("O", [("Pflege", 24)])]),
    dict(pos="low", lines=[("s", [("und", 25), ("wir", 26), ("arbeiten", 27)]), ("B", [("SEHR", 28)]), ("B", [("SEHR", 29)]), ("B", [("SEHR", "@15.64")])]),
    dict(pos="low", lines=[("O", [("eng", "@15.98")]), ("s", [("mit", 33), ("euch", 34)]), ("B", [("ZUSAMMEN", 35)])]),
    dict(pos="low", lines=[("s", [("unseren", 36)]), ("B", [("EIGENTÜMERN", 37)]), ("O", [("& Vermietern", 38)])]),
    dict(pos="low", lines=[("s", [("um", 40), ("mehr", 41), ("zu", 42)]), ("B", [("ERFAHREN", 43)])]),
    dict(pos="low", lines=[("s", [("bei", 47), ("unserem", 48)]), ("B", [("EINSTEIN", 49)]), ("O", [("Kaffee", 50)])]),
]

# Full-screen motion-graphic inserts (voice keeps running underneath).
# kind: logo | rent | pin | title ; start/until = word index ; or dur = seconds
INSERTS = [
    dict(kind="logo", start=15, until=19),
    dict(kind="rent", start=19, dur=1.40),
    dict(kind="pin", start=44, until=48),
]

# Texts used inside the motion graphics (defaults shown in render.py)
MG_TEXT = dict(
    rent_small="kurze", rent_big="VERMIETUNGEN",
    pin_big="KOMMT", pin_accent="vorbei!", pin_label="Einstein Kaffee", pin_sub="Berlin",
)
