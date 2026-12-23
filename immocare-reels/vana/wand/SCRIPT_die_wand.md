# VANA „Die Wand“ (25 s, 9:16, eine Einstellung ohne Schnitt)

Eine Idee: Wer zur Miete wohnt, muss beim Auszug auch die Größenstriche seines Kindes überstreichen.
Alles eigene 3D-Animation (Blender), keine Fotos, kein KI-Video.

| s | Bild | Text / Ton |
|---|---|---|
| 0–2 | Farbrolle fährt über die Wand | **Auszug. Alles wieder weiß.** (steht auf der Wand und wird überrollt) |
| 2–9,6 | Striche verschwinden: 18, 15, 12, 9, 7, 5, 3 | bei jedem Strich ein Lachen, jedes Mal jünger |
| 9,6–12 | Nur „Lena, 1“ bleibt. Rolle steht, Hand zittert, ein Tropfen läuft | Stille, dann ein kleines Kind: „Papa“ |
| 12–16 | Rückfahrt: Vater kniet in der leeren Wohnung, ein Karton, Schlüssel | **Die Wand war nur gemietet.** |
| 16–18 | Er streicht, Weiß füllt das Bild | nur die Rolle |
| 18–22 | Neue Wand, warmes Licht, dieselbe Hand schreibt „Mia, 1“ | **Diese gehört uns.** |
| 22–25 | Haus und Logo | **VANA** – Bevor es zu spät ist. Sorge vor. Mit Immobilien. |

Caption: „Wo sind die Striche von deinem Kind?“

Stand 23.12.2026: angehalten. Rückmeldung nach dem Rohschnitt: kein Bezug zum Geschäft von VANA. Der Film spricht Mieter an, VANA aber Investoren und Eigentümer. Hand, Rolle, Wand und Licht (`film3d/`) sind weiter verwendbar.

## Ton (alles CC0, freesound.org)
Rolle 708207 · Lachen 18/15: 218308, 12: 240324, 9/7: 365632, 5: 135387, 3: 260774 · „Papa“ 665064 (Kind, 2 Jahre).
Verwendet sind die frei abrufbaren Vorschau-Dateien. Nasse Rolle, Raumton und Hall sind selbst erzeugt.

## Bauen
`tex.py` (Texturen) → `hand.py` (Hand aus der Figur von „Der Riss“, `HO=w2 TH="95,-15,10,30,50"`) → `run.sh` (Bilder, fortsetzbar) → `sound.py` → `finish.py 1 OUT.mp4`.
Die Pfade zeigen auf den Arbeitsordner der Sitzung und müssen angepasst werden.
