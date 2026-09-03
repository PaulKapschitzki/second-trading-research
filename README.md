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

## Komponenten

### Datenbeschaffungsschicht
Die Datenbeschaffungsschicht bildet die Grundlage der Infrastruktur. Sie ist für den Zugriff auf Marktdaten und deren Speicherung in einer lokalen SQLite-Datenbank verantwortlich.

#### Funktionen:
- Integration mit Yahoo Finance für historische und Echtzeit-Daten
- SQLite-Datenbank für die Speicherung von Preisdaten
- API zur Abfrage und Aktualisierung von Marktdaten

#### Verwendung:
```python
from src.data_acquisition import DataAcquisitionSystem

# Initialisierung
data_system = DataAcquisitionSystem("./data/trading_data.db")

# Abrufen und Speichern von Daten
data_system.fetch_and_store_historical_data(["SPY", "QQQ"], period="1mo")

# Abrufen gespeicherter Daten
spy_data = data_system.get_stored_data("SPY")
```

### Strategie-Engine
Die Strategie-Engine ist für die Ausführung von Handelsstrategien, die Signalgenerierung und das Backtesting verantwortlich.

#### Funktionen:
- Framework für verschiedene Handelsstrategien
- Signalgenerierung basierend auf Marktanalysen
- Backtesting-Modul für historische Performance-Tests

#### Verwendung:
```python
from src.strategy_engine import StrategyEngine

# Initialisierung
engine = StrategyEngine()

# Signale generieren
signals = engine.generate_signals(["SPY", "QQQ"])

# Backtest durchführen
results = engine.run_backtest("three_days_down", ["SPY", "QQQ"], "2026-01-01", "2026-08-31")
```

### 3 Days Down Strategy
Diese Strategie sucht nach 3 aufeinanderfolgenden Down Days (roten Kerzen) in Index-/ETF-Symbolen.
Wenn ein solches Muster erkannt wird, wird eine Benachrichtigung gesendet.

## Schnellstart

1. Setup ausführen:
   ```bash
   ./scripts/setup.sh
   ```

2. Umgebungsvariablen in `.env` konfigurieren

3. Täglichen Screening-Prozess ausführen:
   ```bash
   python3 scripts/daily_screening_3days.py
   ```

## Verfügbare Skills

### Enhanced Notification System
Erweitertes Benachrichtigungssystem mit Unterstützung für Textnachrichten, 
Nachrichten mit Buttons und zukünftige E-Mail-Zustellung.

Verwendung:
```python
notifier = NotificationSystem()
notifier.send_text_message("Nachricht")
notifier.send_message_with_buttons("Nachricht", buttons)
```

## Cron-Job für automatische Ausführung

Um den täglichen Screening-Prozess zu automatisieren, können Sie den folgenden Cron-Job einrichten:

```bash
# Fügen Sie diese Zeile zu Ihrer crontab hinzu (crontab -e)
0 9 * * 1-5 /root/swing-trading-infrastructure/scripts/daily_3days_screening_cron.sh
```

Dies führt den Screening-Prozess an Werktagen um 9:00 Uhr morgens MEZ (Berlin) aus.

Das Cron-Skript:
- Führt das Screening für die "3 Days Down"-Strategie durch
- Prüft auf 3 aufeinanderfolgende Down Days im QQQ und SPY
- Sendet Telegram-Benachrichtigungen bei gefundenen Signalen
- Loggt die Ausführung in `/var/log/trading-screening.log`

## Architekturentscheidungen

Siehe docs/vault/decisions/