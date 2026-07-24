# Swing Trading Infrastructure

Multi-Strategie Swingtrading-Infrastruktur auf Hetzner VPS.

## Projektstruktur

- `src/` - Quellcode
- `tests/` - Testfälle
- `strategies/` - Handelsstrategien
- `notebooks/` - Jupyter Notebooks für Analysen
- `scripts/` - Hilfsskripte
- `config/` - Konfigurationsdateien
- `db/` - Datenbank-Dateien
- `docs/vault/` - Dokumentation

## Schnellstart

1. Setup ausführen:
   ```bash
   ./scripts/setup.sh
   ```

2. Umgebungsvariablen in `.env` konfigurieren

3. Täglichen Screening-Prozess ausführen:
   ```bash
   python3 scripts/daily_screening.py
   ```

## Architekturentscheidungen

Siehe docs/vault/decisions/