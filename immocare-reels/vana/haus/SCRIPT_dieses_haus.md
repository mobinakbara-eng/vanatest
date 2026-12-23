# VANA: "Dieses Haus wollte keiner"

**Idee in einem Satz:** Ein Zug mit der Farbrolle, und das Haus, das keiner wollte, lebt.
**Zuschauer:** Investoren, Kapitalpartner, Eigentümer von Altbauten (keine Mieter).
**Warum VANA:** Das Bild zeigt genau die Arbeit: kaufen, sanieren, Wert schaffen.
**Form:** 9:16, 17 s, eine Einstellung ohne Schnitt, alles eigenes 3D (Blender/Cycles). Kein KI-Video, keine Fotos als Bildinhalt.

| s | Bild | Text | Ton |
|---|---|---|---|
| 0–2 | grauer, rissiger Putz, Brösel fallen, die Rolle kommt von oben | **Dieses Haus wollte keiner.** (auf die Wand gemalt) | dumpfer Wind, Brösel, Rolle setzt auf |
| 2–4 | unter der Rolle entsteht neue Fassade; das erste Fenster geht an, jemand winkt | | echte Rollaufnahme, Lichtschalter, erster Klavierton |
| 4–6,3 | Kamera fährt zurück: Es ist ein ganzes Berliner Mietshaus in einer riesigen Hand | | jedes Fenster ist ein Ton, die Straße wird hörbar |
| 6,3–8,5 | zweiter Zug über die rechte Hälfte | | Luftzug, schnelle Rolle, Töne laufen nach oben |
| 8,5–11 | Hand weg, es wird Abend, Fenster leuchten, Menschen auf den Balkonen | | Café, Vögel, warmer Akkord |
| 11–14 | leuchtendes Haus zwischen grauen Nachbarn | **Wir schon.** | kurze Stille vor der Zeile |
| 14–17 | Logo | **VANA** Kaufen. Sanieren. Wert schaffen. | Schlussakkord |

**Status:** Teil 1 (0–9,5 s) im Rendern. Danach Freigabe, dann Teil 2 (9,5–17 s).

## Technik
Maßstab 1:40, Fassade 0,50 × 0,615 m, Rolle 0,25 m breit, zwei Züge. `film3d/`:
`get.py`, `getm.py`, `props.py`, `tree.py` (Poly Haven, CC0) → `fac.py 7` (alte und neue Fassade als Farb- und Höhenkarten) → `nb.py` (Nachbarhäuser) → `people.py 0..6` (MakeHuman/MPFB, CC0) → `haus.py OUT B H SPP Bilder` (Szene) bzw. `run.sh OUT ANZAHL` → `ton.py`, `sound.py SEK` → `finish.py DIR 1 ANZAHL OUT.mp4`.
Die Fassade ist ein Netz in Streifen; nur der Streifen unter der Rolle wird je Bild umgeschaltet (alt → neu), der Übergang liegt verdeckt unter der Rolle. Hand und Ärmel stammen aus `../wand/film3d/hand.py`.

## Tonquellen (alle CC0)
Farbrolle: freesound 708207. archive.org: SSE_Library_AMBIENCE (Cafe ambience; Distant BG city traffic), SSE_Library_CROWDS (Light cafe background walla), Red_Library_Animals_Birds (R04-34 Bird Songs). Klavierton, Akkord, Schalter, Luftzug: selbst erzeugt.
