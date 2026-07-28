# Enhanced Notification System Skill

## Beschreibung

Dieser Skill bietet ein erweitertes Benachrichtigungssystem für Trading-Anwendungen mit Unterstützung für Textnachrichten, Nachrichten mit interaktiven Buttons und zukünftige E-Mail-Zustellung.

## Funktionen

1. **Textnachrichten**: Senden von einfachen Textnachrichten über Telegram oder E-Mail
2. **Nachrichten mit Buttons**: Senden von interaktiven Telegram-Nachrichten mit Inline-Buttons
3. **Erweiterbarkeit**: Einfache Erweiterung um zusätzliche Benachrichtigungsmethoden
4. **Sicherheit**: Verwendung von Umgebungsvariablen für Zugangsdaten
5. **Einheitliche Schnittstelle**: Konsistente API für verschiedene Benachrichtigungstypen

## Verwendung

```python
# Initialisierung des Benachrichtigungssystems
notifier = NotificationSystem()

# Senden einer einfachen Textnachricht via Telegram
notifier.send_text_message("Dies ist eine einfache Benachrichtigung")

# Senden einer Nachricht mit Buttons
buttons = [
    {"text": "Details anzeigen", "callback_data": "view_details"},
    {"text": "Verwerfen", "callback_data": "dismiss"}
]
notifier.send_message_with_buttons("Neues Handelssignal erkannt!", buttons)
```

## Abhängigkeiten

- python-dotenv
- requests
- smtplib (für E-Mail, optional)

## Konfiguration

Die Zugangsdaten werden über Umgebungsvariablen konfiguriert:

```
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENT=recipient@example.com
```

## Implementierung

Die Implementierung befindet sich in:
- `/src/utils/enhanced_notification_system.py`

## Tests

Ein Testskript ist verfügbar unter:
- `/scripts/test_enhanced_notifications.py`