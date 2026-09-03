# ADR-002: Datenbeschaffungsschicht

## Kontext

Für das Trading-System benötigen wir eine zuverlässige Datenbeschaffungsschicht, die Marktdaten von verschiedenen Quellen abrufen und in einer lokalen Datenbank speichern kann. Die Lösung muss robust gegenüber Netzwerkfehlern sein und eine effiziente Speicherung sowie Abfrage der Daten ermöglichen.

## Entscheidung

Wir implementieren eine Datenbeschaffungsschicht mit folgenden Eigenschaften:

1. Integration mit Yahoo Finance für historische und Echtzeit-Daten
2. SQLite-Datenbank für die Speicherung von Preisdaten
3. API zur Abfrage und Aktualisierung von Marktdaten
4. Fehlerbehandlung und Wiederholungsmechanismen
5. Datenvalidierung vor der Speicherung

## Konsequenzen

### Positive Konsequenzen

- Unabhängigkeit von externen Datenanbietern (keine laufenden Kosten)
- Effiziente lokale Speicherung und Abfrage
- Robustheit gegenüber Netzwerkproblemen durch Retry-Mechanismen
- Skalierbarkeit für zusätzliche Datenquellen

### Negative Konsequenzen

- Abhängigkeit von der Verfügbarkeit der kostenlosen Yahoo Finance API
- Notwendigkeit der regelmäßigen Wartung und Aktualisierung
- Begrenzte Datenqualität im Vergleich zu kommerziellen Anbietern

## Implementierung

Die Datenbeschaffungsschicht wurde als Python-Modul implementiert und bietet folgende Hauptkomponenten:

- `DataAcquisitionSystem`: Hauptklasse zur Koordination aller Funktionen
- `database.py`: Datenbank-Initialisierung und -operationen
- `yahoo_finance.py`: Integration mit der Yahoo Finance API

## Verwandte Entscheidungen

- ADR-001: Erweitertes Benachrichtigungssystem
- ADR-003: Strategie-Engine-Architektur