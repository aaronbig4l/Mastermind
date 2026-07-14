# SuperSuperHirn

Ein erweiterter Mastermind-Klon in Python mit grafischer Oberfläche (Tkinter), entwickelt im Rahmen des Moduls **Software Engineering 2** an der HTW Berlin (SoSe 2026).

## Spielmodi

- **Rater** - Mensch rät, KI codiert
- **Codierer** - KI rät, Mensch bewertet
- **Zuschauer** - KI vs. KI
- **Multiplayer** - Mensch rät gegen externen Server

Die Modi **Rater**, **Codierer**, **Zuschauer** unterstützen **Standard**, **Zeitlimit** und **Verzögertes Feedback**. Multiplayer unterstützt nur den **Standard**-Modus

## Starten

```bash
python main.py
```

## Linting (Ruff)

Installation:
```bash
pip install ruff
```

Vor dem Push:
```bash
ruff check .
```

Automatisch fixen:
```bash
ruff check . --fix
ruff format .
```

Die CI führt bei jedem MR `ruff check` und `ruff format --check` automatisch aus.

## Projektstruktur

```
adapter/        - UI, Rater, Codierer, Repository
application/    - SpielService, Factories, Konfiguration
domain/         - Spiellogik, Spielmodi, Spielbrett
ports/          - Schnittstellen
tests/          - Unit- und Integrationstests
main.py         - Einstiegspunkt
```

## Architektur

Das Projekt folgt der **Hexagonalen Architektur (Ports & Adapters)**.

## Team

| Name | Matrikelnummer |
|------|----------------|
| Aaron Tewelde | 581986 |
| Tarik Selcuk Balci | 582157 |
| Damian Welc | 579131 |
| Zidane Syukri | 579754 |

---

HTW Berlin - Fachbereich 4 - Angewandte Informatik - SoSe 2026