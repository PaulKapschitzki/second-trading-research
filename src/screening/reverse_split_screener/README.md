# Reverse Split Screener

Dieser Screener identifiziert US-Aktien mit Reverse Splits und analysiert deren Verhalten nach dem Split-Ereignis.

## Funktionen

- Erkennung von Reverse Split-Ereignissen über SEC EDGAR und yfinance
- Filterung nach kumuliertem Split-Faktor (min. 10:1)
- Ausschluss von Aktien mit Pre-Split-Pumps
- Identifikation von Post-Split-Volumenspikes
- Berücksichtigung von Float und Liquiditätskriterien
- ADR- und OTC-Klassifizierung
- Telegram-Benachrichtigungen

## Konfiguration

Die folgenden Umgebungsvariablen können angepasst werden:

- `REVERSE_SPLIT_MIN_FACTOR`: Mindest-Split-Faktor (Standard: 10.0)
- `LOOKBACK_DAYS_CALENDAR`: Rückblick in Kalendertagen (Standard: 30)
- `FLOAT_MIN_SHARES`: Mindest-Floating Shares (Standard: 400,000)
- `FLOAT_MAX_SHARES`: Maximal-Floating Shares (Standard: 50,000,000)
- `MIN_AVG_DOLLAR_VOLUME_20D`: Mindest-Dollar-Volumen (Standard: 100,000)
- `MIN_CLOSE_PRICE`: Mindest-Schlusskurs (Standard: 0.35)
- `MIN_SPIKE_DOLLAR_VOLUME`: Mindest-Spike-Dollar-Volumen (Standard: 250,000)
- `INCLUDE_OTC`: OTC-Aktien einbeziehen (Standard: false)

## Verwendung

```bash
cd /root/swing-trading-infrastructure/src/screening/reverse_split_screener
./run_screener.sh
```

Oder direkt:

```bash
python reverse_split_screener.py
```