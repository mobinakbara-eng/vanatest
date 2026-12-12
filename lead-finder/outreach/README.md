# DOP Outreach: Planer (Claude) + Versand (n8n)

```
Claude-Planer (finden, rechtlich prüfen, Text schreiben)      n8n "DOP – Daily Run" (1 Ausführung am Tag)
 A  Ferienvermietung   Mo–Fr 05:53  ─┐                        07:40 lädt dop_next_batch()
 B  weitere Branchen   Mo–Fr 13:37  ─┼─► Supabase "Dop" ──────►  sendet einzeln, gleichmäßig verteilt (≥4 min Abstand)
 C  Projekte/Gesuche   täglich 05:21 ─┘   dop_* Tabellen  ◄────  dop_sync(): sent / replied / stop / bounced
                                                                  Projekte mit veröffentlichter E-Mail → automatische Antwort
```

- **Länderregeln:** Tabelle `dop_country_rules`. Nur `enabled = true` wird gesucht und angeschrieben (jetzt US, GB nur Ltd/LLP/plc, IE nur Ltd/DAC). `daily_cap` und `send_window` (Berliner Zeit) pro Land. Planer und n8n prüfen beide (doppelte Sperre).
- **Quellen:** Tabelle `dop_sources`. Neue Quelle = neue Zeile (`segment`, `kind`, `value`, `countries`, `status = 'active'`). Vorschläge der Planer stehen als `proposed` drin, bis der Owner sie auf `active` stellt.
- **Segmente:** `dop_segments` (wen, was wir anbieten, echte Referenz). Neues Segment = neue Zeile + Planer B bekommt es in seinen Wochenplan.
- **Sperrliste:** `dop_suppression` (Stop, Antwort, Bounce: ganze Domain).
- Seit 2026-12-12 abends (`migration_2.sql`): Tageslimit US 10 / GB 7 / IE 3, Owner bekommt keine Mails außer echten Antworten. Planer prüfen Seiten mit günstigen Haiku-Subagenten und hören nach ~40 Firmen auf.
- Seit `migration_3.sql`: Hochlauf auf 80 E-Mails/Tag von EINER Adresse (Woche 1: 35, dann 50, 65, 80 – `migration_4.sql`; Tabelle `dop_ramp`, Funktion `dop_effective_caps()`), automatische Bremse bei >3 % Bounces/Stops in 3 Tagen. Kein Verteilen auf mehrere Adressen/Domains. Jeder Lead hat `fit_score` (0–100) + `fit_reason`; n8n sendet nur ab 70, die besten zuerst.
- `migration_5.sql`: `followup_body` (Planer schreibt das eine Follow-up selbst, mit neuem Aufhänger) und `dop_learnings` (Lehren aus Antworten und Recherche; Planer lesen die neuesten 12, der Supervisor schreibt sie Di + Fr). Planer laufen auf Sonnet.
- Schema: `schema.sql`, Startdaten: `seed.sql`, Planer-Texte: `planner_*.txt` + `PLANNER_COMMON.txt` (die aktiven Texte stehen in den Claude-Aufgaben).
