# DOP Outreach: Planer (Claude) + Versand (n8n)

```
Claude-Planer (finden, rechtlich prüfen, Text schreiben)      n8n "DOP – Daily Run" (1 Ausführung am Tag)
 A  Ferienvermietung   Mo–Fr 05:53  ─┐                        07:40 lädt dop_next_batch()
 B  weitere Branchen   Mo–Fr 13:37  ─┼─► Supabase "Dop" ──────►  sendet zu zufälligen Zeiten, Länder-Fenster
 C  Projekte/Gesuche   täglich 06:11 ─┘   dop_* Tabellen  ◄────  dop_sync(): sent / replied / stop / bounced
                                                                  Projekte → Mail an den Owner (er antwortet selbst)
```

- **Länderregeln:** Tabelle `dop_country_rules`. Nur `enabled = true` wird gesucht und angeschrieben (jetzt US, GB nur Ltd/LLP/plc, IE nur Ltd/DAC). `daily_cap` und `send_window` (Berliner Zeit) pro Land. Planer und n8n prüfen beide (doppelte Sperre).
- **Quellen:** Tabelle `dop_sources`. Neue Quelle = neue Zeile (`segment`, `kind`, `value`, `countries`, `status = 'active'`). Vorschläge der Planer stehen als `proposed` drin, bis der Owner sie auf `active` stellt.
- **Segmente:** `dop_segments` (wen, was wir anbieten, echte Referenz). Neues Segment = neue Zeile + Planer B bekommt es in seinen Wochenplan.
- **Sperrliste:** `dop_suppression` (Stop, Antwort, Bounce: ganze Domain).
- Schema: `schema.sql`, Startdaten: `seed.sql`, Planer-Texte: `planner_*.txt` + `PLANNER_COMMON.txt` (die aktiven Texte stehen in den Claude-Aufgaben).
