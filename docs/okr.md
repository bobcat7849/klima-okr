# klima-okr — Schweiz auf dem Weg zum Netto-Null-Ziel 2050
> Stand: Vintage 13.04.2026 · Datenjahr 2024 · Nächstes Update: April 2027
> Maschinenlesbare Quelle: data/okr.yaml · Dashboard: dashboard.html (generiert)

## Quellen

| Kürzel | Quelle | URL |
|---|---|---|
| Q-KLG | Klimaschutzgesetz (SR 814.310, in Kraft 1.1.2025) | https://www.fedlex.admin.ch/eli/cc/2023/655/de |
| Q-CO2G | CO2-Gesetz (SR 641.71), Art. 3 i.d.F. Änderung 15.3.2024 | https://www.fedlex.admin.ch/eli/cc/2012/855/de |
| Q-CO2V | CO2-Verordnung (SR 641.711) | https://www.fedlex.admin.ch/eli/cc/2012/856/de |
| Q-NDC | Schweizer NDC 2035 (PDF) | https://www.bafu.admin.ch/dam/de/sd-web/gQcW7u9pY41b/engl_Swiss-NDC_2025.pdf |
| Q-PM26 | BAFU-Pressemeldung Inventar, 13.04.2026 | https://www.bafu.admin.ch/de/newnsb/0x0fdVaborNCilTCosvky |
| Q-KG26 | Kenngrössen 2026-07 (PDF, Reihe 1990–2024) | https://www.bafu.admin.ch/dam/de/sd-web/S0ENVZ3HpuzF/Kenngr%C3%B6ssen_2026-07_automatisiert_DE.pdf |
| Q-INV | THG-Inventar (jährlich Mitte April) | https://www.bafu.admin.ch/de/treibhausgasinventar |
| Q-INV-XLSX | Inventar-Tabelle 2026 (XLSX, Stand April 2026; Reihen 1990–2024) | https://www.bafu.admin.ch/dam/de/sd-web/C71YhQGTyfR7/Tabelle-Inventar-2026_DE.xlsx |
| Q-Z30 | Zielerreichung 2030 | https://www.bafu.admin.ch/de/klimaziel-2030 |
| Q-NN | Netto-Null-Ziel 2050 | https://www.bafu.admin.ch/de/netto-null-ziel-2050 |
| Q-CDR | Roadmap CO2-Entnahme und -Speicherung | https://www.bafu.admin.ch/de/roadmap-co2-entnahme-und-speicherung |

## 1. Zielrahmen, Zählbasen und Statusregeln

### Zielsystem

| Jahr | Ziel | Rechtsgrundlage |
|---|---|---|
| 2030 | −50 % ggü. 1990; Ø 2021–2030 mindestens −35 % | Q-CO2G, Art. 3 |
| 2035 | −65 % ggü. 1990 (NDC) | Q-NDC |
| 2040 | −75 % netto inkl. LULUCF | Q-KLG, Art. 3.3 |
| 2050 | netto null inkl. LULUCF, intl. Luft-/Seeschifffahrt und CDR | Q-KLG, Art. 3.1 |

### Zählbasen

- **brutto:** ohne LULUCF, ohne intl. Luft-/Seeschifffahrt (Presse-Kopfzahl, Sektordeckel).
- **netto:** inkl. LULUCF; amtliche Prüfgrundlage für die Ziel-Erreichung.
- **netto inkl. intl.:** nur für das Netto-null-2050-Ziel.

### Statusregeln

| Regel | Anwendung | Kriterium |
|---|---|---|
| A | Reduktion | linearer Referenzpfad Baseline-Jahr→Zieljahr; `on_track`, wenn Ist ≤ Pfadwert des Datenjahres; `at_risk`, wenn Ist ≤ Pfadwert × 1.05; sonst `off_track` (Konvention: 5 % relativ zum Pfadwert) |
| B | Fenster-Durchschnitt | `on_track`, wenn erforderlicher Restdurchschnitt des Budgetfensters ≥ Durchschnitt des linearen Pfads des zugehörigen Punktziel-KR über die Restjahre; sonst `off_track`; `pending`, bis Fenster bzw. Berechnung eröffnet |
| C | Anteil | binär gemäss jährlicher amtlicher BAFU-Einschätzung |
| D | Aufbau (CDR) | wie A, aber mit ≥ statt ≤ |

### Statuswerte

`on_track` (auf Kurs) · `at_risk` (gefährdet; ≤ Pfadwert × 1.05 — Konvention, nicht amtlich) · `off_track` (nicht auf Kurs) · `achieved` (erfüllt) · `pending` (Fenster/Prüfung offen).

### †-Konvention und Vintage-Regel

`†` markiert **abgeleitete** Werte (Rechnung aus amtlichen Zahlen, kein amtlicher Einzelwert). Alle Werte stammen aus derselben April-Vintage; nie neue %-Werte mit alten Mt-Werten mischen.

### Jahresreihen (Charts)

Jahresreihen 1990–2024 aus Q-INV-XLSX tragen KR-1.1, 1.2, 2.1–2.5, 3.1, 3.2, 4.2, 4.3 und 5.1; je Karte steht der reale Verlauf (durchgezogen) gegen den idealen linearen Pfad (gestrichelt). Sektor-Mapping (Inventar-Kategorien): Gebäude = 1A4a+1A4b; Verkehr = 1A3+1A5; Industrie = 1A1+1A2+1B+Kat. 2 − F-Gase; Landwirtschaft = Kat. 3+1A4c; Übrige = Kat. 3+1A4c+Kat. 5+F-Gase (berechnet); KR-4.2 = netto + intl. Luft-/Seeschifffahrt − industrielle NET-Entnahmen (berechnet†). Dokumentierte Abweichungen: Übrige 1990 10.283 Mt statt 10.2 Mt (yaml-Baseline abgeleitet), Gebäude 2024 8.829 Mt statt 8.84 Mt. Die yaml-Baselines bleiben unverändert; die Charts plotten die Reihe unverändert.

## 2. Übersicht

| Objective | Thema | Aggregat |
|---|---|---|
| O1 | Gesamtemissionen bis 2030 halbieren | off_track |
| O2 | Sektordeckel 2030 | off_track |
| O3 | NDC 2035 / KlG 2040 | off_track |
| O4 | Netto null 2050 | off_track |
| O5 | CO2-Entnahmen und Senken | off_track |

**Kopfzahlen 2024:** brutto 40.11 Mt / −27.3 % · netto 41.30 Mt / −22.3 % · 4.5 t pro Kopf · Lücke 2030 ~12.5 Mt†.

## 3. Objectives & Key Results

### O1 — Die Schweiz halbiert ihre Gesamtemissionen bis 2030 (CO2-Gesetz)
**Aggregat-Status:** off_track — massgebend KR-1.2 (amtliche Prüfgrundlage)

#### KR-1.1 — Gesamtemissionen brutto gegenüber 1990 mindestens halbieren
- Einheit/Basis: Mt CO2eq · brutto (ohne LULUCF, ohne intl. Luft-/Seeschifffahrt)
- Baseline: 55.17 Mt (1990) — Q-KG26
- Ziel: ≤ 27.6 Mt bis 2030 (= −50 %; Zielwert abgeleitet†) — Q-CO2G, Art. 3 Abs. 1 lit. a
- Ist: 40.11 Mt (−27.3 %), Datenjahr 2024 — Q-PM26 / Q-KG26
- Abgeleitet†: Lücke ~12.5 Mt; erforderliche Rate 2025–2030 ~2.1 Mt/a; Pfadwert 2024: 31.7 Mt
- Statusregel: A — linearer Referenzpfad 1990→2030; on_track, wenn Ist ≤ Pfadwert des Datenjahres; at_risk bis Pfadwert × 1.05; sonst off_track
- Status: off_track (Ist 40.11 > Pfad 31.7)

#### KR-1.2 — Zielerreichung auf amtlicher Prüfgrundlage (netto inkl. LULUCF)
- Einheit/Basis: Mt CO2eq · netto inkl. LULUCF, ohne intl. Luft-/Seeschifffahrt
- Baseline: 53.18 Mt† (1990; 55.17 brutto − 1.99 LULUCF-Senke) — Q-KG26
- Ziel: ≤ 26.6 Mt bis 2030 (= −50 %; abgeleitet†) — Q-CO2G; Prüfgrundlage inkl. LULUCF — Q-Z30
- Ist: 41.30 Mt (−22.3 %), Datenjahr 2024 — Q-PM26 / Q-KG26
- Abgeleitet†: Lücke ~14.7 Mt; Rate ~2.45 Mt/a (2025–2030); Pfadwert 2024: 30.6 Mt
- Statusregel: A (wie KR-1.1) · Status: off_track (Ist 41.30 > Pfad 30.6)

#### KR-1.3 — Durchschnittsziel Ø 2021–2030 ≥ −35 %
- Einheit/Basis: kumuliertes Budget, Mt CO2eq · brutto · Baseline: 55.17 Mt/a (1990) — Q-KG26
- Ziel: Ø 2021–2030 ≥ −35 % ⇒ kumuliert ≤ 358.6 Mt† — Q-CO2G, Art. 3 Abs. 1 lit. b
- Ist: Stufenfenster 2021–2024 amtlich um 0.13 Mt verfehlt (Zertifikate nicht verfügbar; inländische Reduktion erfüllt) — Q-PM26; Restschnitt mit Jahreswerten aus Q-KG26 (OF-3)
- Statusregel: B — on_track, wenn erforderlicher Restdurchschnitt ≥ Durchschnitt des linearen Pfads von KR-1.1 über die Restjahre; sonst off_track
- Status: off_track (Stufenfenster amtlich verfehlt; exakte Berechnung bei Erstbefüllung)

#### KR-1.4 — Reduktion zu mindestens zwei Dritteln im Inland
- Einheit/Basis: inländischer Reduktionsanteil (ohne LULUCF) · Ziel: ≥ 2/3, laufend — Q-CO2V Art. 2a
- Ist: erfüllt 2021–2024 (BAFU) — Q-PM26 / Q-Z30
- Statusregel: C — binär gemäss jährlicher amtlicher Einschätzung (Q-Z30)
- Status: achieved (Stand Datenjahr 2024; jährlich neu prüfen)

### O2 — Jeder Sektor bleibt unter seinem 2030-Deckel (CO2V Art. 3; brutto)
**Aggregat-Status:** off_track

#### KR-2.1 — Gebäude unter dem 2030-Deckel
- Einheit/Basis: Mt CO2eq · brutto; Sektordeckel CO2V Art. 3
- Baseline: ~16.7 Mt† (1990; aus Ist-%-Wert abgeleitet) — Q-KG26
- Ziel: ≤ ~8.3 Mt† (−50 %), 2030 — Q-CO2V Art. 3
- Ist: 8.84 Mt (−47 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Restlücke zum Deckel ~0.5 Mt; 1990-Wert aus Ist-% abgeleitet
- Statusregel: A — linearer Pfad 1990→2030, at_risk bis Pfadwert × 1.05
- Status: on_track

#### KR-2.2 — Verkehr unter dem 2030-Deckel
- Einheit/Basis: Mt CO2eq · brutto; Sektordeckel CO2V Art. 3
- Baseline: ~14.9 Mt† (1990) — Q-KG26
- Ziel: ≤ ~11.2 Mt† (≤ 75 %), 2030 — Q-CO2V Art. 3
- Ist: 13.42 Mt (−9.9 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Restlücke ~2.2 Mt; 1990-Wert aus Ist-% abgeleitet
- Statusregel: A — linearer Pfad 1990→2030, at_risk bis Pfadwert × 1.05
- Status: off_track

#### KR-2.3 — Industrie unter dem 2030-Deckel
- Einheit/Basis: Mt CO2eq · brutto; Sektordeckel CO2V Art. 3
- Baseline: ~13.3 Mt† (1990) — Q-KG26
- Ziel: ≤ ~8.6 Mt† (≤ 65 %), 2030 — Q-CO2V Art. 3
- Ist: 8.94 Mt (−32.6 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Restlücke ~0.3 Mt; 1990-Wert aus Ist-% abgeleitet
- Statusregel: A — linearer Pfad 1990→2030, at_risk bis Pfadwert × 1.05
- Status: on_track

#### KR-2.4 — Übrige Sektoren unter dem 2030-Deckel
- Einheit/Basis: Mt CO2eq · brutto; Sektordeckel CO2V Art. 3; Landwirtschaft + Abfall + F-Gase
- Baseline: ~10.2 Mt† (1990) — Q-KG26
- Ziel: ≤ ~7.7 Mt† (≤ 75 %), 2030 — Q-CO2V Art. 3
- Ist: 8.91 Mt (−13 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Restlücke ~1.2 Mt; 1990-Wert aus Ist-% abgeleitet
- Statusregel: A — linearer Pfad 1990→2030, at_risk bis Pfadwert × 1.05
- Status: off_track

#### KR-2.5 — Landwirtschaft auf dem NDC-Pfad bis 2035
- Einheit/Basis: Mt CO2eq · brutto; Teilmenge von KR-2.4; indikatives NDC-Ziel
- Baseline: ~7.8 Mt† (1990) — Q-KG26
- Ziel: ≤ ~5.8 Mt† (−25 %), 2035 — Q-NDC (indikativ)
- Ist: 6.61 Mt (−15.1 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Ziel aus NDC-Prozentwert; 1990-Wert aus Ist-% abgeleitet
- Statusregel: A (Zieljahr 2035) — at_risk bis Pfadwert × 1.05
- Status: off_track (grenzwertig: Ist 6.61 liegt 0.1 % über der at_risk-Grenze 6.603†)

Hinweise: 1990-Sektorwerte aus Ist-%-Werten abgeleitet† (Kontrolle: Summe ≈ 55.1 ≈ 55.17 ✓); authentische Werte aus Q-KG26 übernehmen. Restlücken zu Deckeln†: Gebäude 0.5 / Verkehr 2.2 / Industrie 0.3 / Übrige 1.2 Mt. Meilensteine: KlG Art. 4.1 (Gebäude −82 %/2040, −100 %/2050; Verkehr −57 %/−100 %; Industrie −50 %/−90 %; Landwirtschaft −40 %/2050 — Q-KLG) und NDC-2035 (Gebäude −66 %, Verkehr −41 %, Industrie −42.5 %, Übrige −33 % — Q-NDC). **Rechenprobe†:** Die vier Deckel summieren auf ~35.8 Mt (≈ −35 %); das −50 %-Gesamtziel 2030 verlangt ~8.2 Mt *unterhalb* der Deckel — Zielarchitektur beobachten (OF-6).

### O3 — Nach 2030 auf dem verankerten Pfad: NDC 2035 und KlG-Etappe 2040
**Aggregat-Status:** off_track

#### KR-3.1 — NDC-2035: −65 % brutto gegenüber 1990
- Einheit/Basis: Mt CO2eq · brutto (ohne LULUCF, ohne intl. Luft-/Seeschifffahrt)
- Baseline: 55.17 Mt (1990) — Q-KG26
- Ziel: ≤ 19.3 Mt† (−65 %), 2035; offizielles Budget 106.8 Mt 2031–2035 — Q-NDC
- Ist: 40.11 Mt (−27.3 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Zielwert aus −65 %; Zählbasis intl. Luft-/Seeschifffahrt offen (OF-1)
- Statusregel: A (Zieljahr 2035)
- Status: off_track

#### KR-3.2 — KlG-Etappe 2040: −75 % netto inkl. LULUCF
- Einheit/Basis: Mt CO2eq · netto inkl. LULUCF
- Baseline: 53.18 Mt† (1990) — Q-KG26
- Ziel: ≤ 13.3 Mt† (−75 %), 2040 — Q-KLG, Art. 3.3
- Ist: 41.30 Mt (−22.3 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: Zielwert aus −75 %; Zählbasis intl. Luft-/Seeschifffahrt offen (OF-1)
- Statusregel: A (Zieljahr 2040)
- Status: off_track

#### KR-3.3 — Durchschnittsziel Ø 2031–2040 netto inkl. LULUCF
- Einheit/Basis: Mt CO2eq/a · netto inkl. LULUCF · Baseline: 53.18 Mt†/a (1990) — Q-KG26
- Ziel: Ø 2031–2040 ≥ −64 % ⇒ kumuliert ≤ 191.4 Mt† — Q-KLG, Art. 3.3
- Ist: Fenster ab 2031; noch kein amtlicher Ist-Wert
- Abgeleitet†: linearer Pfad 2024→2040 ergibt Ø ~21.2 Mt/a > 19.1 Mt/a† — Durchschnittsziel bindender
- Statusregel: B (Vorprüfung) — Fenster öffnet 2031; bereits der lineare Pfad zum Punktziel (KR-3.2) überschreitet das Jahresbudget ⇒ off_track†; Neuberechnung bei Fensteröffnung
- Status: off_track†

Hinweise: Das NDC-2035-Budget 106.8 Mt deutet auf eine 1990-Referenz von ~61 Mt† (brutto + intl.) hin; Zählbasis offen (OF-1). Frühere Reduktionen sind nötig, weil das Durchschnittsziel strikter ist als das Punktziel.

### O4 — Bis 2050 netto null: Restemissionen begrenzen (KlG)
**Aggregat-Status:** off_track

#### KR-4.1 — Durchschnittsziel Ø 2041–2050 netto inkl. LULUCF
- Einheit/Basis: Mt CO2eq/a · netto inkl. LULUCF · Baseline: 53.18 Mt†/a (1990) — Q-KG26
- Ziel: Ø 2041–2050 ≥ −89 % ⇒ kumuliert ≤ 58.5 Mt† — Q-KLG, Art. 3.3
- Ist: Fenster ab 2041; noch kein amtlicher Ist-Wert
- Abgeleitet†: linearer Pfad 2040→2050 ergibt Ø ~6.6 Mt/a > 5.85 Mt/a†
- Statusregel: B (Vorprüfung) — Fenster öffnet 2041; bereits der lineare Pfad zum Punktziel (KR-4.2) überschreitet das Jahresbudget ⇒ off_track†; Neuberechnung bei Fensteröffnung
- Status: off_track†

#### KR-4.2 — Netto-Bilanz null inkl. LULUCF, intl. Luft-/Seeschifffahrt und CDR
- Einheit/Basis: Mt CO2eq · netto inkl. LULUCF, intl. Luft-/Seeschifffahrt und CDR
- Baseline: 56.321 Mt† (1990; netto + intl. − NET aus Q-INV-XLSX; OF-2 beantwortet) — Q-KG26
- Ziel: ≤ 0, 2050 — Q-KLG, Art. 3.1
- Ist: 46.846 Mt† (2024; netto + intl. − NET aus Q-INV-XLSX), Datenjahr 2024
- Abgeleitet†: erforderliche Rate ~1.8 Mt/a ab 2024; Baseline enthält intl. Anteil†
- Statusregel: A
- Status: off_track

#### KR-4.3 — Restemissionen brutto bis 2050 begrenzen
- Einheit/Basis: Mt CO2eq · brutto (ohne LULUCF)
- Baseline: 55.17 Mt (1990) — Q-KG26
- Ziel: ≤ 13–14 Mt, 2050 — Q-NDC 2025 (Zielwert 14 Mt = obere Grenze)
- Ist: 40.11 Mt (−27.3 %), Datenjahr 2024 — Q-KG26
- Abgeleitet†: erforderliche Rate ~1.0 Mt/a ab 2024
- Statusregel: A
- Status: off_track

Hinweise: LTS 2021 (11.8 Mt) nur als Referenz, nicht mit dem NDC-Ziel mischen. KlG Art. 3.2 (netto-negativ nach 2050) nur als Meilenstein in KR-4.2 führen, kein eigener KR.

### O5 — CO2-Entnahmen und Senken in Industriegrösse bringen (Baustein für netto null)
**Aggregat-Status:** off_track

#### KR-5.1 — LULUCF-Bilanz bis 2050 höchstens null
- Einheit/Basis: Mt CO2eq · LULUCF-Bilanz (Senke negativ)
- Baseline: −1.99 Mt (1990, Senke) — Q-KG26
- Ziel: ≤ 0†, 2050 — abgeleitet aus der Netto-null-Bilanzgleichung mit offiziellen Restemissions-/CDR-Werten; kein amtlicher LULUCF-Einzelzielwert
- Ist: +1.19 Mt (2024, Quelle) — Q-KG26
- Abgeleitet†: Zielwert aus Bilanzgleichung
- Statusregel: A
- Status: off_track

#### KR-5.2 — Industrielle CO2-Entnahmen auf rund 12 Mt/a
- Einheit/Basis: Mt CO2eq/a · industrielle Entnahmen (CCS/DAC etc., Inventar); manuelle jährliche Erfassung
- Baseline: 0 (2023)
- Ziel: ≈ 12, 2050 (offizieller Bedarf CCS+NET; + bis 2 Mt intl. Luftfahrt) — Q-NN / Q-CDR / Q-NDC
- Ist: 0.000705 Mt (705 t, erste inventarisierte Entnahme, Recyclingbeton), Datenjahr 2024
- Abgeleitet†: erforderlicher Aufbau ~0.46 Mt/a ab 2024
- Statusregel: D — wie A, aber mit ≥ statt ≤
- Status: off_track

Hinweise: KR-5.2 ist der vom Datenbestand geforderte **manuelle/jährliche** Verfolgungs-KR (`manual_tracking: true`); ein eigener amtlicher Gesamt-CDR-Indikator existiert nicht. Erfassung jährlich aus Inventar/Kenngrössen.

**Nicht als KR übernommen** (keine amtliche Messreihe, keine erfundenen Ziele): Bundesverwaltung netto null bis 2040 (KlG Art. 10), Unternehmen netto null bis 2050 (KlG Art. 5) — als Beobachtungspunkte führen. Pro-Kopf-Emissionen (4.5 t, 2024) als Kontextkennzahl im Kopfbereich, kein amtliches Ziel bekannt.

## 4. Offene Fragen

| OF | Frage | Betroffene KRs | Wo amtlich beantwortet |
|---|---|---|---|
| OF-1 | Zählbasis intl. Luft-/Seefahrt beim 2040-Etappenziel und im NDC-2035-Budget | KR-3.1, KR-3.2 | Q-Z30 / Q-NDC |
| OF-2 | 1990-Wert intl. Luft-/Seeschifffahrt für KR-4.2-Baseline aus Vintage ergänzen — **beantwortet:** intl. 1990 aus dem April-2026-Workbook (Q-INV-XLSX) | KR-4.2 | Q-KG26 |
| OF-3 | Exakte Definition des geprüften Stufenfensters 2021–2024 aus Q-Z30 übernehmen; Jahreswerte 2021–2024 aus Q-KG26 für KR-1.3-Restschnitt | KR-1.3 | Q-Z30 / Q-KG26 |
| OF-4 | Zählkonvention industrieller CDR in der amtlichen Prüfgrundlage, sobald BAFU einen CDR-Indikator führt | KR-5.2 | Q-INV / Q-CDR |
| OF-5 | Prüfgrundlage «inkl. LULUCF» bei Erstbefüllung gegen Q-Z30 bestätigen | KR-1.2, 3.2, 3.3, 4.1 | Q-Z30 |
| OF-6 | Inkonsistenz Sektordeckel (Summe ≈ −35 %) vs. −50 %-Gesamtziel 2030 beobachten | O2, KR-1.1 | Q-CO2V / Q-Z30 |

## 5. Abgeleitete Grössen & Rechenproben

- **1990-Sektorwerte†:** 16.7 + 14.9 + 13.3 + 10.2 = 55.1 ≈ 55.17 ✓.
- **Deckelsumme†:** 8.3 + 11.2 + 8.6 + 7.7 = 35.8 Mt ≈ −35 %; das −50 %-Ziel (27.6 Mt) liegt ~8.2 Mt darunter (OF-6).
- **Lücken/Raten†:** KR-1.1 ~12.5 Mt / ~2.1 Mt/a; KR-1.2 ~14.7 Mt / ~2.45 Mt/a; KR-1.3 kumuliert ≤ 358.6 Mt.
- **Fenster-Rechenproben†:** KR-3.3 linearer Pfad 2024→2040 Ø ~21.2 > 19.1 Mt/a†; KR-4.1 linearer Pfad 2040→2050 Ø ~6.6 > 5.85 Mt/a†.
- **NDC-Budget†:** 106.8 Mt / 5 Jahre / 0.35 ⇒ 1990-Referenz ≈ 61 Mt† (brutto + intl.; OF-1).
- **Restemissions-Raten†:** KR-4.2 ~1.8 Mt/a; KR-4.3 ~1.0 Mt/a; KR-5.2 ~0.46 Mt/a ab 2024.
- **KR-4.2-Ist†:** 46.846 Mt (2024); Baseline 56.321 Mt (1990) — Q-INV-XLSX (netto + intl. − NET).

## 6. Änderungsprotokoll

| Datum | Vintage | Datenjahr | Änderungen (KRs, Neuberechnungen, beantwortete OFs) |
|---|---|---|---|
| 2026-12-02 | 2026-04-13 | 2024 | Erstfassung (17 KRs); KR-4.2-Baseline/Ist aus Q-INV-XLSX (OF-2 beantwortet); KR-5.2-Chart-Reihe ergänzt |
