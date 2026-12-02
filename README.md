# klima-okr

OKR-Dashboard für die Schweizer Klimaziele 2030, 2035, 2040 und 2050.

- Daten: `data/okr.yaml` (einzige maschinenlesbare Quelle)
- Dashboard neu erzeugen: `python3 scripts/build_dashboard.py`
- Abhängigkeit: PyYAML (`pip install pyyaml`)
- Quelle: BAFU-THG-Inventar, jährlich Mitte April; Datenjahr = Publikationsjahr − 2
- Dokumentation: `docs/okr.md`
