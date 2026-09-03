# Analyse der verfügbaren historischen Daten für Backtesting

## Zusammenfassung der Datenverfügbarkeit

### Zeitliche Abdeckung
- **SPY**: 1993-01-29 bis 2026-09-02 (33 Jahre)
- **QQQ**: 1999-03-10 bis 2026-09-02 (27 Jahre)
- **^GDAXI** (DAX): 1987-12-30 bis 2026-09-03 (39 Jahre)
- **AUDCAD=X**: 2003-12-01 bis 2026-09-02 (23 Jahre)
- **NZDCAD=X**: 2003-12-01 bis 2026-09-02 (23 Jahre)
- **GBPJPY=X**: 2003-12-01 bis 2026-09-02 (23 Jahre)

### Datenintervalle verfügbar
1. **Tägliche Daten (1d)**: Für alle Symbole über den gesamten Zeitraum
2. **1-Stündliche Daten (1h)**: Für alle Symbole, aber beschränkt auf max. 730 Tage (ca. 2 Jahre)
3. **4-Stündliche Daten (4h)**: Können durch Aggregation der 1h-Daten erstellt werden

### Datenmengen
- **Tägliche Daten**: 6.914 - 9.781 Datenpunkte pro Symbol
- **1-Stündliche Daten**: 5.082 - 17.351 Datenpunkte pro Symbol (letzte 2 Jahre)
- **4-Stündliche Daten**: 1.453 - 4.377 Datenpunkte pro Symbol (letzte 2 Jahre)

## Bewertung für Backtesting

### Stärken
1. **Umfangreiche historische Daten** für tägliche Strategien (>25 Jahre für wichtige Symbole)
2. **Gute Abdeckung** der gewünschten Assetklassen (ETFs, Indizes, Devisenpaare)
3. **Mehrere Zeitrahmen** verfügbar für Multi-Timeframe-Analysen
4. **Kostenlose Verfügbarkeit** über yfinance-API

### Einschränkungen
1. **Begrenzte 1h/4h-Daten** auf ca. 2 Jahre zurück (730 Tage Limit bei yfinance)
2. **Keine intraday-Daten** mit höherer Frequenz als 1 Stunde
3. **Keine direkten DAX-Daten** (müssen ^GDAXI Indexpunkte verwendet werden)

## Empfehlungen für Backtesting

1. **Langfristige Strategien** (Swing/Monthly): Sehr gut geeignet mit >25 Jahren Daten
2. **Mittelfristige Strategien** (Tagebuch): Gut geeignet mit ausreichend Datenpunkten
3. **Kurzfristige Strategien** (Intraday): Begrenzt geeignet aufgrund des 2-Jahres-Limits für 1h-Daten

## Nächste Schritte

1. Implementierung eines Datenabruf-Skripts für alle Symbole
2. Speicherung der Daten im bestehenden SQLite-Datenbankformat
3. Erstellung einer Aggregationsfunktion für 4h-Daten
4. Entwicklung von Beispiel-Backtests mit den verfügbaren Daten