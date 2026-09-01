# Template - Strategy Specification Document

## Meta
- **Strategiename:** [Name v1.0]
- **Version:** 1.0
- **Datum:** 2026-04-XX
- **Status:** Research
- **Autor:** Paul
- **Märkte:** [z.B. GER40, US100]
- **Primary Timeframe:** [z.B. M15]
- **Context Timeframe:** [z.B. H1]

---

## Marktbedingungen

### Handelszeiten
- **GER40:** 09:00–17:30 CET (Xetra-Kernzeit)
- **US100/US500/US30:** 15:30–22:00 CET
- **Forex:** [z.B. London/NY Overlap 14:00–17:00 CET]
- **Ausgeschlossen:** Erste und letzte 15 Minuten der Session

### Ausgeschlossene Zeiten
- ±60 Minuten um High-Impact-News (NFP, FOMC, EZB, CPI)
- Deutsche Feiertage (bei GER40)
- US-Feiertage (bei US-Indizes)
- Montag vor 09:00 CET (Gap-Risiko)

### Marktregime-Filter
- **Bedingung:** [z.B. ADX(14) auf H1 > 25]
- **Ausschluss bei:** [z.B. ADX < 20 = Range-Markt, kein Trade]

---

## Setup-Bedingungen
*(Alle Bedingungen müssen erfüllt sein — AND-Verknüpfung)*

- [ ] Bedingung 1: [exakt messbar, z.B. "Close auf H1 > EMA200(H1)"]
- [ ] Bedingung 2: [...]
- [ ] Bedingung 3: [...]

**Kontext-Bedingung (Higher Timeframe):**
- [z.B. "Trend auf H4 bullish: EMA50 > EMA200"]

**Konfluenzfaktoren (optionale zusätzliche Bestätigungen):**
- [z.B. "RSI(14) < 30 im bullischen Setup"]
- [z.B. "Volumen > 1.5x Durchschnitt der letzten 20 Perioden"]

---

## Entry

### Trigger
- [z.B. "Erstes 15min-Close über dem Vortags-High nach 09:00 CET"]

### Entry-Typ
- **Ordertyp:** Market Order
- **Ausführung:** Open des Folgecandles nach Signal-Close
  *(kein Intrabar-Entry — verhindert Lookahead Bias)*

### Entry-Validierung
- [z.B. "Kein Entry wenn aktuelle Bar bereits > 1.5 × ATR(14) Range hat"]

---

## Stop-Loss

- **Typ:** [Initial / ATR-basiert / Struktur-basiert]
- **Berechnung:** [z.B. "Letzter Swing-Low minus ATR(14) × 0.5"]
- **Mindestabstand:** [z.B. "min. 15 Punkte bei GER40"]
- **Maximaler SL:** [z.B. "max. 40 Punkte — wenn mehr nötig, kein Trade"]

---

## Take-Profit / Exit

- **Primäres Ziel:** [z.B. "2R = 2 × Risikoabstand"]
- **Alternatives Ziel:** [z.B. "nächstes Struktur-High"]
- **Partial Exit:** [z.B. "50% bei 1R, Rest auf Breakeven stellen"]
- **Zeitbasierter Exit:** [z.B. "Tagesschluss: alle Positionen schließen"]
- **Trailing Stop:** [falls verwendet: exakte Logik beschreiben]

---

## Trade-Management

- **Breakeven:** [z.B. "SL auf Entry wenn Preis 1R im Profit"]
- **Maximale Haltedauer:** [z.B. "bis Tagesschluss, nie über Nacht"]
- **Keine manuellen Eingriffe** außer: [Ausnahme exakt beschreiben oder "keine"]

---

## Risiko und Positionsgröße

- **Risiko pro Trade:** 0.5% des Kontos
- **Maximale gleichzeitige Positionen:** 2 (gleicher Markt: max. 1)
- **Max. Daily Drawdown:** 1.5% → Trading-Stopp für den Tag
- **Positionsgrößen-Formel:**
  `Lots = (Kontostand × Risiko%) / (SL_Punkte × Tickwert)`

### Tickwert-Referenz
| Symbol | Tickwert pro Lot | Bemerkung |
|--------|-----------------|-----------|
| GER40  | 1€ pro Punkt    | CFD-abhängig, Broker prüfen |
| US100  | ca. 1$ pro Punkt | CFD-abhängig |
| EURUSD | 10$ pro Pip     | Standard-Lot |

---

## Ausschlussbedingungen
*(Kein Trade wenn eine der folgenden Bedingungen zutrifft)*

- [ ] Feiertag (DE oder US, je nach Markt)
- [ ] High-Impact-News ±60 min
- [ ] Spread > [X] Punkte/Pips zum Entry-Zeitpunkt
- [ ] ATR(14) unter [X] — zu wenig Bewegung für Ziel erreichbar
- [ ] Max. Daily Drawdown bereits erreicht
- [ ] [weitere marktspezifische Ausnahmen]

---

## Besonderheiten je Markt

### Indizes (GER40, US100, US500, US30)
- Gap-Risiko am Montag-Open und nach Feiertagen beachten
- Rollover-Dates des CFDs beim Broker prüfen
- Pre-Market-Bewegungen beeinflussen das Open stark
- Liquidität am Open (erste 15 min) oft unzuverlässig

### Forex
- Swap-Kosten bei Overnight-Positionen einkalkulieren
- Spread variiert stark außerhalb der London/NY-Session
- Korrelationen beachten: kein simultaner Trade EURUSD + GBPUSD
  in gleiche Richtung (hohe Korrelation)

---

## Validierung und Backtesting

### Backtesting-Methodik
- **Zeitraum:** [z.B. 2015-2026]
- **Walk-Forward-Analyse:** Ja/Nein
- **Out-of-Sample-Test:** [Prozentsatz der Daten]
- **Berücksichtigte Kosten:** [Spread, Kommissionen, Slippage]

### Performance-Metriken
| Metrik | Mindestanforderung | Erwarteter Wert |
|--------|--------------------|-----------------|
| Win Rate | [z.B. > 50%] | [z.B. 55%] |
| Risk/Reward Ratio | [z.B. > 1.5] | [z.B. 2.0] |
| Sharpe Ratio | [z.B. > 1.0] | [z.B. 1.5] |
| Maximum Drawdown | [z.B. < 20%] | [z.B. 15%] |
| Profit Factor | [z.B. > 1.5] | [z.B. 2.0] |

### Statistische Signifikanz
- **Mindestanzahl Trades:** [z.B. > 100]
- **Konfidenzintervall:** [z.B. 95%]
- **p-Wert für Edge:** [z.B. < 0.05]

---

## Robustheit und Optimierung

### Sensitivitätsanalyse
- **Parameterstabilität:** [Beschreibung der Stabilität bei Parameteränderungen]
- **Kurvenglättung:** [Welche Indikatoren wurden geglättet?]
- **Zeitfenster-Robustheit:** [Wie stabil ist die Strategie bei anderen Zeitfenstern?]

### Parameteroptimierung
- **Optimierte Parameter:** [Liste]
- **Optimierungsmethode:** [z.B. Walk-Forward, Monte Carlo]
- **Overfitting-Prävention:** [Maßnahmen]

---

## Annahmen und Unsicherheiten

| Annahme | Wahrscheinlichkeit korrekt | Risiko bei Abweichung |
|---------|---------------------------|----------------------|
| Entry auf Next-Bar-Open immer fillbar | Hoch | Gering |
| Spread fix wie im Backtest | Mittel | Mittel — morgens variabel |
| Kein Requote bei Indizes-Open | Niedrig | Hoch — in Backtest Slippage erhöhen |
| [weitere Annahme] | | |

---

## Psychologische Herausforderungen und Verhaltensregeln

### Emotionale Fallstricke
- [z.B. "Verlustaversion nach mehreren Verlusten"]
- [z.B. "Übermut nach mehreren Gewinnen"]

### Verhaltensregeln
- [z.B. "Keine Entscheidungen treffen, wenn emotional aufgewühlt"]
- [z.B. "Daily Review durchführen, auch nach schlechten Tagen"]

---

## Monitoring und Weiterentwicklung

### Erfolgskontrolle
- **Regelmäßige Reviews:** [z.B. monatlich]
- **Performance-Abweichung Alarm:** [z.B. > 20% Abweichung vom Erwartungswert]
- **Anpassungskriterien:** [Wann wird die Strategie angepasst?]

### Dokumentation
- **Trading Journal Integration:** [Wie werden Trades dokumentiert?]
- **Performance Tracking:** [Welche Tools werden verwendet?]

---

## Implementierungscheckliste

- [ ] Alle Regeln exakt formuliert und messbar
- [ ] Automatische Implementierung möglich
- [ ] Risikomanagement vollständig definiert
- [ ] Alle Ausnahmen dokumentiert
- [ ] Performance-Metriken festgelegt
- [ ] Psychologische Herausforderungen identifiziert

---

## Versionsverlauf

| Version | Datum | Änderung |
|---------|-------|----------|
| 1.0 | 2026-04-XX | Initiale Spezifikation |