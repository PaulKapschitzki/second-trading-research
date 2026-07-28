[[Template - Strategie Spezifikation]] [[3 Days Down]]
# Strategy Specification Document - 3 Days Down

## Meta

- **Strategiename:** 3 Days Down Long v1.0
- **Version:** 1.0
- **Datum:** 2026-07-28
- **Status:** Research
- **Autor:** Paul
- **Märkte:** SPY, QQQ, US500 (Daily — kein Intraday)
- **Primary Timeframe:** D1
- **Context Timeframe:** W1 (Wochentrend zur Einordnung)

---

## Marktbedingungen

## Handelszeiten

- **Aktien-ETFs (SPY, QQQ):** Ausführung zum nächsten Tages-Open (NYSE: 15:30 CET)
- **US-Indizes (US500):** Ausführung zum nächsten Tages-Open
- **Ausgeschlossen:** Kein Intraday-Timing erforderlich — alles tagesbasiert

## Ausgeschlossene Zeiten

- ±1 Handelstag um außerordentliche Makro-Events (z. B. Fed-Notfallsitzungen, Kriegsausbruch, Pandemie-Ankündigungen)
- Tage mit extrem hohem Gap am Open (> 2 × ATR14 des Vortages) — kein Entry
- Rollover-Tage bei Index-CFDs (GER40, US500) — Broker-spezifisch prüfen
- Erste 3 Handelstage nach einem Marktausfall (Circuit Breaker)

## Marktregime-Filter (optional, aktivierbar)

- **Primärfilter:** Close(D1) > SMA(200) → nur Long-Entries im Aufwärtstrend
- **Sekundärfilter:** Close(D1) > 85% des 120-Tage-Hochs → Stärkefilter
- **Ausschluss bei:** Beiden Filtern gleichzeitig aktiv und nicht erfüllt → kein Trade
- **Hinweis:** Im Basisscript beide Filter deaktiviert — für konservativere Variante empfohlen

---

## Setup-Bedingungen

_(Alle Bedingungen müssen erfüllt sein — AND-Verknüpfung)_

- **Bedingung 1:** Kerze D1[-1]: Close < Open (roter Tag)
- **Bedingung 2:** Kerze D1[-2]: Close < Open (roter Tag)
- **Bedingung 3:** Kerze D1[-3]: Close < Open (roter Tag)
- **Bedingung 4 (optional):** Jeder Close tiefer als der vorherige — Close[-1] < Close[-2] < Close[-3] (Progressive Closes Filter)
- **Bedingung 5 (optional):** Close[-1] > SMA(200) auf D1
- **Bedingung 6 (optional):** Close[-1] > 85% des höchsten Hochs der letzten 120 Tage

**Kontext-Bedingung (Higher Timeframe):**

- Wöchentlicher Trend bullish empfohlen (Close W1 > SMA50 W1) — nicht zwingend, erhöht jedoch die Trefferquote bei aktiviertem SMA-Filter

---

## Entry

## Trigger

- **Signal:** N aufeinanderfolgende Tageskerzen mit Close < Open (Standard: N = 3)
- **Erzeugung:** Nach Tagesschluss des N-ten Down-Days wird das Signal generiert

## Entry-Typ

- **Ordertyp:** Market Order
- **Ausführung:** Open des Folgetages nach Signal-Close  
  *(Next-Bar-Open — verhindert Lookahead Bias, realistischste Ausführung)*
- **Alternative (vereinfacht):** Close des Signalbars — nur für erste Orientierung, nicht produktiv empfohlen

## Entry-Validierung

- Kein Entry wenn Gap am Folge-Open > 1.5 × ATR(14) des Vortages (außergewöhnliche Marktbewegung)
- Kein Entry wenn bereits eine offene Position im selben Instrument besteht
- Kein Entry wenn Max. Daily Drawdown des Tages bereits erreicht

---

## Stop-Loss

- **Typ:** Panic Stop Loss (fester prozentualer Abstand vom Entry)
- **Berechnung:** `SL = Entry-Preis × (1 − Panic_SL_Pct / 100)`
- **Standard-Wert:** 5% unterhalb des Entry-Preises
- **Auslösung:** Wenn Low des Tagescharts ≤ SL-Preis → Exit am nächsten Tages-Open
- **Mindestabstand:** Entfällt (prozentual, passt sich automatisch an)
- **Maximaler SL:** 10% — wenn mehr Abstand nötig, kein Trade
- **Hinweis:** Im Basisscript ist der Panic-SL optional und standardmäßig deaktiviert — für produktiven Einsatz **dringend empfohlen**

---

## Take-Profit / Exit

- **Primäres Ziel (Exit-Signal 1):** Close(D1) > Open(D1[-1]) → erster grüner Tagesabschluss über dem Open des Vortages
- **Primäres Ziel (Exit-Signal 2, schärfer):** Close(D1) > High(D1[-1]) → Tagesschluss über dem Vortages-Hoch
- **Beide Signale:** OR-Verknüpfung — erstes ausgelöstes Signal gewinnt
- **Partial Exit:** Nicht implementiert (Basisversion — 100% Exit)
- **Zeitbasierter Exit:** Nicht implementiert — Position bleibt bis Exit-Signal
- **Trailing Stop:** Nicht implementiert in Basisversion

## Empfohlene Erweiterung

- Schlusskurs muss über Highest-High der letzten 90 Tage - 15% sein
- Schlusskurs muss über 90er SMA liegen 
- 50% bei erstem Exit-Signal schließen, Rest mit engerem Trailing Stop (z. B. ATR × 1.5) weiterführen

---

## Trade-Management

- **Breakeven:** Nicht implementiert in Basisversion — Erweiterung empfohlen: SL auf Entry wenn Close > Entry + 0.5 × ATR(14)
- **Maximale Haltedauer:** Keine feste Grenze — historisch durchschnittlich 2–5 Tage
- **Empfohlenes Haltedauer-Limit:** Max. 10 Handelstage — danach Marktorder zum Close
- **Keine manuellen Eingriffe** außer: Außergewöhnliche Marktereignisse (Circuit Breaker, Handelsaussetzung)

---

## Risiko und Positionsgröße

- **Risiko pro Trade:** 1.0% des Kontos (konservativ: 0.5%)
- **Maximale gleichzeitige Positionen:** 1 pro Instrument, max. 3 gesamt
- **Max. Daily Drawdown:** 2% → Trading-Stopp für den Tag
- **Positionsgrößen-Formel:**  
  `Lots = (Kontostand × Risiko%) / (SL_Punkte × Tickwert)`

## Tickwert-Referenz

|Symbol|Tickwert pro Lot|Bemerkung|
|---|---|---|
|US500|ca. 1$ pro Punkt|CFD-abhängig|

## Positionsgröße im Python-Script

- `position_multiplier = 1.0` → 100% des verfügbaren Kapitals pro Trade
- Für MT5-EA: `InpPositionSizePct` auf 1–5% setzen bei gehebelten CFDs

---

## Ausschlussbedingungen

_(Kein Trade wenn eine der folgenden Bedingungen zutrifft)_

- Feiertag (US oder DE je nach Markt)
- Gap am Folge-Open > 1.5 × ATR(14)
- Spread > 5 Punkte bei Indizes zum Entry-Zeitpunkt
- ATR(14) unter 0.3% des Kursniveaus — zu wenig Bewegung, Exit-Signal kaum erreichbar
- Max. Daily Drawdown bereits erreicht
- Aktive Position im selben Instrument
- Mehr als 2 aufeinanderfolgende Verlust-Trades am gleichen Tag (optionaler Cooling-off)

---

## Besonderheiten je Markt

## Indizes (US500)

- Gap-Risiko am Montag-Open und nach Feiertagen besonders relevant — Entry-Validierung beachten
- Rollover-Dates des CFDs beim Broker prüfen (typisch alle 3 Monate)
- Pre-Market-Bewegungen (US-Futures) beeinflussen das Open stark
- Strategie funktioniert auf **adjustierten Daten** (Dividenden, Splits bereinigt) — bei Yahoo Finance Standard

## ETFs (SPY, QQQ)

- Dividendenausschüttungen können künstliche Down-Days erzeugen → adjustierte Schlusskurse verwenden (`yfinance` macht das automatisch)
- Kein Hebel in der Basisversion → geringeres Risiko, aber auch geringere absolute Returns

## Allgemein

- Strategie ist **Long-Only** → in anhaltenden Bärenmärkten (2022, März 2020) deutlich underperformend
- Mean-Reversion funktioniert am besten in **trending-up, aber volatilen** Märkten (z. B. 2019, 2021, 2023)

---

## Annahmen und Unsicherheiten

|Annahme|Wahrscheinlichkeit korrekt|Risiko bei Abweichung|
|---|---|---|
|Entry auf Next-Bar-Open immer fillbar|Hoch|Gering — liquide Märkte|
|Adjustierte Schlusskurse eliminieren Dividenden-Artefakte|Hoch|Mittel — künstliche Down-Days möglich|
|Spread fix wie im Backtest|Mittel|Mittel — morgens variabel, besonders Montag|
|Kein Requote bei Index-Open|Niedrig|Hoch — in Backtest Slippage von 1–2 Punkten einrechnen|
|3 Down-Days sind statistisch mean-reverting|Mittel|Hoch — in Trending-Down-Märkten versagt die Annahme|
|Panic-SL von 5% ist ausreichend|Mittel|Hoch — bei Flash Crashes unzureichend (Gap-Down über SL)|
|Keine Positions-Überschneidung bei mehreren Instrumenten|Hoch|Mittel — Korrelationsrisiko bei gleichzeitigen SPY+QQQ Trades|

---