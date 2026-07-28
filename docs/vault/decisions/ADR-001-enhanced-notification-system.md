# ADR-001: Erweitertes Benachrichtigungssystem

## Kontext

Für das Trading-System benötigen wir ein flexibles Benachrichtigungssystem, das verschiedene Kommunikationskanäle unterstützt. Neben einfachen Textnachrichten sollten auch interaktive Elemente wie Buttons in Telegram unterstützt werden. Zukünftig soll auch eine E-Mail-Benachrichtigung möglich sein.

## Entscheidung

Wir implementieren ein erweitertes Benachrichtigungssystem mit folgenden Eigenschaften:

1. Einheitliche Schnittstelle für verschiedene Benachrichtigungstypen
2. Unterstützung für Telegram-Textnachrichten
3. Unterstützung für Telegram-Nachrichten mit interaktiven Buttons
4. Vorbereitung für zukünftige E-Mail-Benachrichtigungen
5. Verwendung von Umgebungsvariablen für Zugangsdaten
6. Wiederverwendbarkeit als Skill in Hermes

## Konsequenzen

### Positive Konsequenzen

- Einheitliche API für alle Benachrichtigungen
- Einfache Erweiterbarkeit um neue Kanäle
- Bessere Benutzererfahrung durch interaktive Elemente
- Sicherer Umgang mit Zugangsdaten
- Wiederverwendbarkeit des Codes

### Negative Konsequenzen

- Zusätzliche Komplexität im System
- Abhängigkeit von externen Services (Telegram API)
- Notwendigkeit der Verwaltung mehrerer Zugangsdaten

## Implementierung

Das System wurde als Python-Klasse implementiert und bietet folgende Methoden:

- `send_text_message(message, method)`: Senden von Textnachrichten über verschiedene Kanäle
- `send_message_with_buttons(message, buttons)`: Senden von Telegram-Nachrichten mit Buttons

## Verwandte Entscheidungen

- ADR-002: Telegram-Bot-Integration
- ADR-003: E-Mail-Benachrichtigungssystem (zukünftig)