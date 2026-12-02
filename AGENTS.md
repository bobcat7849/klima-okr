# klima-okr

Statisches OKR-Dashboard zu den Schweizer Klimazielen, gespeist aus dem BAFU-THG-Inventar.

## Update-Routine

1. Datenzyklus: Das BAFU publiziert das THG-Inventar jährlich Mitte April (Datenjahr = Publikationsjahr − 2; nächster Stand April 2027). Nach jeder Publikation `data/okr.yaml` aktualisieren (current_*, data_year, updated), Status neu berechnen, Dashboard neu generieren.
2. Vintage-Regel: alle Werte (inkl. 1990-Basiswerte und Historie) aus **derselben** April-Vintage (Pressemeldung + Kenngrössen-PDF); nie neue %-Werte mit alten Mt-Werten mischen — Neuberechnungen ändern die Reihe.
3. Zielzuordnung: 2030 = CO2-Gesetz (SR 641.71, Art. 3 i.d.F. Änderung 15.3.2024); 2040/2050 = KlG (SR 814.310); Sektordeckel 2030 = CO2V Art. 3; Sektor-Richtwerte = KlG Art. 4; NDC-Werte nur aus dem aktuellen NDC-Dokument.
4. Zählgrundlagen: amtliche Zielerreichung auf Netto-Total **inkl. LULUCF**; inländischer Anteil (2/3) **ohne LULUCF**; intl. Luft-/Seeschifffahrt nicht im 2030-Ziel, aber im Netto-null-2050.
5. Restemissions-Vintages nicht mischen: Zielwert = NDC 2025 (13–14 Mt); LTS 2021 (11.8 Mt) nur als Referenz.
6. Abgeleitete Grössen (Lücken, Pfade, Budgets, 1990-Sektorwerte) bei jedem Update neu berechnen und als `derived` markieren.
7. `data/okr.yaml` ist die einzige maschinenlesbare Quelle; docs/okr.md synchron nachziehen; dashboard.html nur über das Skript erzeugen.
8. Offene Fragen OF-1 bis OF-6 bei jeder Vintage prüfen und beantworten, sobald BAFU Abgrenzungen präzisiert.
