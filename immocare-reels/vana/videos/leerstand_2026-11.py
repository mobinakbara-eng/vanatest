# VANA "Leerstand Berlin" (first video, approved v16) — v17 premium motion config for vana_v10.py
# line indices refer to the default LINES in vana_v10.py
SPECIAL = {1: "count40k", 3: "months", 29: "strike"}
# live calculation card: replaces the caption lines 19..27 (60 m² ... Tilgung); rows = (token, label, value, tone)
LEDGER = dict(first=19, last=27, rows=[
    (88, "Wohnung", "60 m²", "n"),
    (91, "Kaufpreis", "240.000 €", "n"),
    (94, "Sanierung", "60.000 €", "n"),
    (100, "Miete", "+ 950 €", "p"),
    (106, "Kredit", "− 1.150 €", "m"),
    (110, "davon Tilgung", "350 €", "k"),
])
