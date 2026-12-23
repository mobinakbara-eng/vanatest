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
| 8,5–10,5 | Hand weg, es wird Abend, die Kamera steigt, Laternen gehen an | | Café, die Vögel verstummen, Laternen zünden |
| 10,5–13,5 | aus dem Dach steigen Leuchtbuchstaben, die Röhren zünden zweimal | **Wir schon.** | neun Töne aufwärts, kurze Stille, dann voller Akkord |
| 13,5–17 | die Buchstaben versinken, das Dachschild mit dem Logo kommt hoch, die drei Wörter gehen einzeln an | **VANA** Kaufen. Sanieren. Wert schaffen. | Stahlrahmen rastet ein, ein Ton je Wort, Schlussakkord |

**Status:** Teil 1 am 23.12.2026 freigegeben ("sehr gut, mach es fertig"). Teil 2 fertig gebaut, Endfassung 17 s.

## Technik
Maßstab 1:40, Fassade 0,50 × 0,615 m, Rolle 0,25 m breit, zwei Züge. `film3d/`:
`get.py`, `getm.py`, `props.py`, `tree.py` (Poly Haven, CC0) → `fac.py 7` (alte und neue Fassade als Farb- und Höhenkarten) → `nb.py` (Nachbarhäuser) → `people.py 0..6` (MakeHuman/MPFB, CC0) → `haus.py OUT B H SPP Bilder` (Szene) bzw. `run.sh OUT ANZAHL` → `ton.py`, `sound.py 17`. Für das Ende: `sign.py` (Umrisse aus Gabarito und `logo.svg`) → `mk2.py` (baut aus `haus.py` die Fassung mit Abend, Laternen und Dachschild) → `run2.sh`. Dann `plates.py K N 133` (fallender Putz als eigene Ebene) → `finish.py outk 1 408 OUT.mp4`.
`haus.py` heißt im Arbeitsordner `haus_v1.py`.
Die Fassade ist ein Netz in Streifen; nur der Streifen unter der Rolle wird je Bild umgeschaltet (alt → neu), der Übergang liegt verdeckt unter der Rolle. Hand und Ärmel stammen aus `../wand/film3d/hand.py`.

## Tonquellen (alle CC0)
Farbrolle: freesound 708207. archive.org: SSE_Library_AMBIENCE (Cafe ambience; Distant BG city traffic), SSE_Library_CROWDS (Light cafe background walla), Red_Library_Animals_Birds (R04-34 Bird Songs). Klavierton, Akkord, Schalter, Luftzug: selbst erzeugt.
