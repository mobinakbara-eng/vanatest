# VANA: „Alle wollten es abreißen."

Eine Einstellung ohne Schnitt, vollständig in 3D gebaut (keine KI-Videos, keine Fotos als Bild), 9:16, rund 17 Sekunden.

- **Zuschauer:** Eigentümer eines alten Hauses, das alle aufgegeben haben.
- **Auflösung:** Unter der kaputten Hülle steckt ein gutes Haus. VANA sieht es.
- **Grund zum Weiterschicken:** „Stell dir vor, da wohnt noch jemand."
- **Ziel:** Reichweite.

| Zeit | Bild | Text im Bild | Ton |
|---|---|---|---|
| 0–2,5 s | Kamera fliegt dicht hinter einer tonnenschweren Abrissbirne auf ein verfallenes Haus zu | **Alle wollten es abreißen.** (auf der Fassade) | Sturm, Dröhnen, Kette, ferne Sirene |
| 2,5–3,4 s | Hinter einem dunklen Fenster geht Licht an: Da ist noch jemand. Die Birne ist nicht mehr aufzuhalten | | alles wird leise, Herzschlag |
| 3,4–6,3 s | Einschlag, dann fast Stillstand: Kamera gleitet zwischen Ziegeln, Glas und Putz hindurch zum erleuchteten Fenster | | Knall, dann Stille und Herzschlag |
| 6,3–8,3 s | Die Zeit läuft wieder: Die alte Hülle stürzt ab, aus dem Staub tritt das sanierte Haus hervor | | Lawine aus Stein |
| 8,3–10,3 s | Goldenes Licht. Die Frau öffnet das Fenster, bläst den Staub vom Sims und winkt | | warmer Akkord, Vögel |
| 10,3–14 s | Es wird Nacht, auf dem Dach leuchtet es auf; die Abrissbirne liegt still auf der Straße | **Wir nicht.** | Neon |
| 14–17,7 s | Schild wechselt zum Logo | **VANA** / **Kaufen. Sanieren. Wert schaffen.** | Schlussakkord |

Der Text erzählt eine Figur, keine Zahl und kein Versprechen. Kein Preis, keine Rendite.

## Dateien (`film3d/`)

| Datei | Zweck |
|---|---|
| `zeit.py` | alle Uhren und Wege: Einschlag, Zeitlupe, Birne, Kamera |
| `fac3.py` | alte und neue Fassade als Höhen- und Farbkarten |
| `shell.py` | zerlegt die alte Fassade in rund 790 lose Stücke |
| `kugel_part.py`, `mkb.py` | neue Szenenteile; `mkb.py` setzt sie mit Teilen aus `../haus/film3d/haus_v2.py` zu `kugel.py` zusammen |
| `staub.py` | Staub als echtes Volumen, mit Tiefe und Licht über die Bilder gelegt |
| `finish.py` | Staub, Farbe, Korn, Ton |
| `run_any.sh`, `final.sh` | rendern fehlende Bilder, auf mehrere Prozesse verteilt (Einsturz nur mit zwei, sonst reicht der Speicher nicht) |
| `snd_part.py`, `mksnd.py` | Ton; Aufnahmen CC0 (Red Library, SSE Library auf archive.org), Rest synthetisch |
| `sign.py`, `people3.py`, `props.py`, `get.py` | Dachschild, Frau am Fenster, Requisiten |

## Endfassung (24.12.2026)
17,75 s, 426 Bilder, 1080×1920, 24 fps, gerendert in 720×1280 und hochskaliert, Ton −15 LUFS, Spitze −1,6 dB, rund 41 MB.
Renderzeit etwa 5 Stunden: 77–100 s je Bild und Prozess für Fenster und Nacht, etwa 116 s für Flug und Einsturz.
