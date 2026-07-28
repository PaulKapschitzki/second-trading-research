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

## Strategien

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
0 9 * * 1-5 /root/swing-trading-infrastructure/scripts/daily_screening_cron.sh
```

Dies führt den Screening-Prozess an Werktagen um 9:00 Uhr morgens aus.

## Architekturentscheidungen

Siehe docs/vault/decisions/