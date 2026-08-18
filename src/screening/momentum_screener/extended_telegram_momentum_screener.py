#!/usr/bin/env python3
"""
Extended Momentum Screener with direct Telegram integration
Calculates both standard momentum and alternative momentum (without 1M)
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging
import os
import sys
from dateutil.relativedelta import relativedelta
import warnings
from typing import List, Dict, Optional

# Add project root to path
sys.path.insert(0, '/root/swing-trading-infrastructure')

from src.utils.enhanced_notification_system import NotificationSystem

# Filter warnings
warnings.filterwarnings('ignore')

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExtendedMomentumScreener:
    def __init__(self):
        self.results_dir = "/root/swing-trading-infrastructure/src/screening/momentum_screener/results"
        os.makedirs(self.results_dir, exist_ok=True)
        
    def get_previous_month_end_date(self) -> datetime:
        """
        Gibt das Datum des letzten Tages des VORMONATS zurück
        """
        # Erster des aktuellen Monats
        first_of_current_month = datetime.now().replace(day=1)
        # Letzter Tag des Vormonats = erster Tag des aktuellen Monats - 1 Tag
        last_day_of_previous_month = first_of_current_month - timedelta(days=1)
        return last_day_of_previous_month
        
    def get_nasdaq_tickers(self) -> List[str]:
        """
        Ermittelt Nasdaq-gelistete Aktien (vereinfachte Version)
        In einer produktiven Umgebung würde dies von einer API oder einer aktuellen Liste stammen
        """
        # Für eine produktive Implementierung könnten Sie eine API wie z.B. Alpha Vantage oder eine CSV-Liste verwenden
        # Diese vereinfachte Version verwendet eine kleine Auswahl an bekannten Nasdaq-Aktien
        nasdaq_tickers = [
            "AAPL", "MSFT", "AMZN", "META", "GOOGL", "GOOG", "TSLA", "NVDA", "NFLX", "ADBE",
            "PYPL", "INTC", "AVGO", "TXN", "CSCO", "QCOM", "COST", "SBUX", "AMGN", "MDLZ",
            "ADP", "INTU", "ILMN", "VRTX", "REGN", "BIIB", "VRTX", "IDXX", "KLAC", "SNPS",
            "ROST", "MNST", "ORLY", "MRNA", "TEAM", "ASML", "CTAS", "FAST", "EXC", "VRSK",
            "PCAR", "XLNX", "MAR", "LRCX", "EA", "VRSN", "CSX", "NTES", "BIDU", "MU"
        ]
        return nasdaq_tickers
    
    def get_spy_regime(self, cutoff_date: datetime) -> Dict:
        """
        Ermittelt das Market Regime basierend auf SPY und 200-Tage-SMA
        """
        try:
            # Lade SPY-Daten (etwas längerer Zeitraum für 200-SMA)
            start_date = cutoff_date - timedelta(days=300)
            spy = yf.download("SPY", start=start_date, end=cutoff_date + timedelta(days=1))
            
            # Prüfe ob Daten vorhanden sind
            if spy is None or spy.empty or len(spy) < 200:
                return {"error": "Nicht genügend Daten für 200-Tage-SMA"}
            
            # Berechne 200-Tage-SMA
            spy['SMA_200'] = spy['Close'].rolling(window=200).mean()
            
            # Aktuellster Schlusskurs und SMA
            latest_spy = spy.iloc[-1]
            spy_close = float(latest_spy['Close'].iloc[0]) if hasattr(latest_spy['Close'], 'iloc') else float(latest_spy['Close'])
            spy_sma = float(latest_spy['SMA_200'].iloc[0]) if hasattr(latest_spy['SMA_200'], 'iloc') else float(latest_spy['SMA_200'])
            
            # Abstand zum SMA in %
            distance_to_sma = ((spy_close - spy_sma) / spy_sma) * 100
            
            # Market Regime
            regime = "RISK-ON" if spy_close > spy_sma else "RISK-OFF"
            decision = "NEUE POSITIONEN ERLAUBT" if regime == "RISK-ON" else "KEINE NEUEN POSITIONEN"
            
            return {
                "spy_close": spy_close,
                "spy_sma": spy_sma,
                "distance_to_sma": distance_to_sma,
                "regime": regime,
                "decision": decision
            }
        except Exception as e:
            logger.error(f"Fehler bei der SPY-Regime-Berechnung: {e}")
            return {"error": str(e)}
    
    def get_stock_data(self, ticker: str, cutoff_date: datetime) -> pd.DataFrame:
        """
        Lädt historische Kursdaten für eine Aktie bis zum Stichtag
        """
        try:
            # Lade Daten (etwas längerer Zeitraum für alle Berechnungen)
            start_date = cutoff_date - timedelta(days=365)  # Ein Jahr plus Puffer
            data = yf.download(ticker, start=start_date, end=cutoff_date + timedelta(days=1))
            return data if data is not None and not data.empty else pd.DataFrame()
        except Exception as e:
            logger.error(f"Fehler beim Laden der Daten für {ticker}: {e}")
            return pd.DataFrame()
    
    def calculate_performance_metrics(self, data: pd.DataFrame) -> Optional[Dict]:
        """
        Berechnet die 1Y, 6M, 3M und 1M Performance
        """
        # Prüfe ob Daten vorhanden sind
        if data is None or data.empty or len(data) < 21:  # Mindestens 1 Monat benötigt
            return None
            
        try:
            # Aktuellster Schlusskurs
            current_price = data['Close'].iloc[-1]
            current_price = float(current_price.iloc[0]) if hasattr(current_price, 'iloc') else float(current_price)
            
            # Performance-Berechnungen
            perf_metrics = {}
            
            # 1 Monat (21 Handelstage)
            if len(data) >= 21:
                price_1m = data['Close'].iloc[-21]
                price_1m = float(price_1m.iloc[0]) if hasattr(price_1m, 'iloc') else float(price_1m)
                perf_metrics['1M'] = ((current_price - price_1m) / price_1m) * 100
            else:
                perf_metrics['1M'] = 0.0
                
            # 3 Monate (63 Handelstage)
            if len(data) >= 63:
                price_3m = data['Close'].iloc[-63]
                price_3m = float(price_3m.iloc[0]) if hasattr(price_3m, 'iloc') else float(price_3m)
                perf_metrics['3M'] = ((current_price - price_3m) / price_3m) * 100
            else:
                perf_metrics['3M'] = 0.0
                
            # 6 Monate (126 Handelstage)
            if len(data) >= 126:
                price_6m = data['Close'].iloc[-126]
                price_6m = float(price_6m.iloc[0]) if hasattr(price_6m, 'iloc') else float(price_6m)
                perf_metrics['6M'] = ((current_price - price_6m) / price_6m) * 100
            else:
                perf_metrics['6M'] = 0.0
                
            # 1 Jahr (252 Handelstage)
            if len(data) >= 252:
                price_1y = data['Close'].iloc[-252]
                price_1y = float(price_1y.iloc[0]) if hasattr(price_1y, 'iloc') else float(price_1y)
                perf_metrics['1Y'] = ((current_price - price_1y) / price_1y) * 100
            else:
                perf_metrics['1Y'] = 0.0
                
            return perf_metrics
        except Exception as e:
            logger.error(f"Fehler bei der Performance-Berechnung: {e}")
            return None
    
    def calculate_alternative_performance_metrics(self, data: pd.DataFrame) -> Optional[Dict]:
        """
        Berechnet die 1Y, 6M, 3M Performance (OHNE 1M)
        """
        # Prüfe ob Daten vorhanden sind
        if data is None or data.empty or len(data) < 21:  # Mindestens 1 Monat benötigt
            return None
            
        try:
            # Aktuellster Schlusskurs
            current_price = data['Close'].iloc[-1]
            current_price = float(current_price.iloc[0]) if hasattr(current_price, 'iloc') else float(current_price)
            
            # Performance-Berechnungen (OHNE 1M)
            perf_metrics = {}
                
            # 3 Monate (63 Handelstage)
            if len(data) >= 63:
                price_3m = data['Close'].iloc[-63]
                price_3m = float(price_3m.iloc[0]) if hasattr(price_3m, 'iloc') else float(price_3m)
                perf_metrics['3M'] = ((current_price - price_3m) / price_3m) * 100
            else:
                perf_metrics['3M'] = 0.0
                
            # 6 Monate (126 Handelstage)
            if len(data) >= 126:
                price_6m = data['Close'].iloc[-126]
                price_6m = float(price_6m.iloc[0]) if hasattr(price_6m, 'iloc') else float(price_6m)
                perf_metrics['6M'] = ((current_price - price_6m) / price_6m) * 100
            else:
                perf_metrics['6M'] = 0.0
                
            # 1 Jahr (252 Handelstage)
            if len(data) >= 252:
                price_1y = data['Close'].iloc[-252]
                price_1y = float(price_1y.iloc[0]) if hasattr(price_1y, 'iloc') else float(price_1y)
                perf_metrics['1Y'] = ((current_price - price_1y) / price_1y) * 100
            else:
                perf_metrics['1Y'] = 0.0
                
            return perf_metrics
        except Exception as e:
            logger.error(f"Fehler bei der alternativen Performance-Berechnung: {e}")
            return None
    
    def screen_momentum_stocks(self, cutoff_date: datetime) -> Dict:
        """
        Führt den Momentum-Screen für Nasdaq-Aktien durch
        """
        logger.info(f"Starte Extended Momentum-Screen für Stichtag: {cutoff_date.strftime('%Y-%m-%d')}")
        
        # Ermittle Market Regime
        regime_data = self.get_spy_regime(cutoff_date)
        if "error" in regime_data:
            logger.error(f"Fehler beim Market-Regime: {regime_data['error']}")
            return {"error": regime_data["error"]}
        
        # Ermittle Nasdaq-Ticker
        tickers = self.get_nasdaq_tickers()
        logger.info(f"Verarbeite {len(tickers)} Nasdaq-Aktien")
        
        # Speichere Ergebnisse für beide Berechnungen
        momentum_results = []
        alternative_momentum_results = []
        
        # Verarbeite jede Aktie
        for i, ticker in enumerate(tickers):
            try:
                if i % 10 == 0:
                    logger.info(f"Fortschritt: {i}/{len(tickers)} - Verarbeite {ticker}")
                
                # Lade Kursdaten
                stock_data = self.get_stock_data(ticker, cutoff_date)
                if stock_data.empty or len(stock_data) < 21:  # Mindestens 1 Monat Daten benötigt
                    continue
                
                # Berechne Performance-Metriken für Standard-Berechnung
                perf_metrics = self.calculate_performance_metrics(stock_data)
                if perf_metrics is None:
                    continue
                
                # Berechne Momentum Score für Standard-Berechnung
                momentum_score = (
                    perf_metrics.get('1Y', 0) +
                    perf_metrics.get('6M', 0) +
                    perf_metrics.get('3M', 0) +
                    perf_metrics.get('1M', 0)
                )
                
                # Speichere Ergebnis für Standard-Berechnung
                result = {
                    "ticker": ticker,
                    "1Y": float(perf_metrics.get('1Y', 0)),
                    "6M": float(perf_metrics.get('6M', 0)),
                    "3M": float(perf_metrics.get('3M', 0)),
                    "1M": float(perf_metrics.get('1M', 0)),
                    "momentum_score": float(momentum_score)
                }
                momentum_results.append(result)
                
                # Berechne Performance-Metriken für alternative Berechnung (OHNE 1M)
                alt_perf_metrics = self.calculate_alternative_performance_metrics(stock_data)
                if alt_perf_metrics is not None:
                    # Berechne alternativen Momentum Score (OHNE 1M)
                    alt_momentum_score = (
                        alt_perf_metrics.get('1Y', 0) +
                        alt_perf_metrics.get('6M', 0) +
                        alt_perf_metrics.get('3M', 0)
                    )
                    
                    # Speichere Ergebnis für alternative Berechnung
                    alt_result = {
                        "ticker": ticker,
                        "1Y": float(alt_perf_metrics.get('1Y', 0)),
                        "6M": float(alt_perf_metrics.get('6M', 0)),
                        "3M": float(alt_perf_metrics.get('3M', 0)),
                        "momentum_score": float(alt_momentum_score)
                    }
                    alternative_momentum_results.append(alt_result)
                
            except Exception as e:
                logger.error(f"Fehler bei der Verarbeitung von {ticker}: {e}")
                continue
        
        # Sortiere nach Momentum Score (absteigend)
        momentum_results.sort(key=lambda x: x['momentum_score'], reverse=True)
        alternative_momentum_results.sort(key=lambda x: x['momentum_score'], reverse=True)
        
        # Ermittle Top 5 für beide Berechnungen
        top_5_standard = momentum_results[:5]
        top_5_alternative = alternative_momentum_results[:5]
        
        # Erstelle Ergebnisstruktur
        results = {
            "stichtag": cutoff_date.strftime('%Y-%m-%d'),
            "market_regime": regime_data,
            "top_5_standard": top_5_standard,
            "top_5_alternative": top_5_alternative
        }
        
        # Speichere Ergebnisse
        self.save_results(results, cutoff_date)
        
        return results
    
    def save_results(self, results: Dict, cutoff_date: datetime):
        """
        Speichert die Ergebnisse für zukünftige Vergleiche
        """
        filename = f"extended_momentum_results_{cutoff_date.strftime('%Y-%m')}.json"
        filepath = os.path.join(self.results_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"Ergebnisse gespeichert unter: {filepath}")
    
    def load_previous_results(self, months_back: int = 1) -> Optional[Dict]:
        """
        Lädt die Ergebnisse aus dem vorherigen Monat für Vergleiche
        """
        # Für eine produktive Implementierung müssten hier Dateien aus dem Dateisystem geladen werden
        # Momentan geben wir None zurück, da wir noch keine vorherigen Ergebnisse haben
        return None
    
    def generate_telegram_message(self, results: Dict) -> str:
        """
        Generiert die Telegram-Nachricht mit den Ergebnissen
        """
        # Market Regime Informationen
        regime = results['market_regime']
        message = f"*Extended Momentum Screener Ergebnisse*\n\n"
        message += f"*Stichtag: {results['stichtag']}*\n\n"
        message += "*Market Regime*\n"
        message += f"SPY Schlusskurs: {regime['spy_close']:.2f}\n"
        message += f"SPY SMA 200: {regime['spy_sma']:.2f}\n"
        message += f"Abstand zum SMA 200: {regime['distance_to_sma']:.2f}%\n"
        message += f"Status: {regime['regime']}\n"
        message += f"Trading Decision: {regime['decision']}\n\n"
        
        # Top 5 Standard Momentum-Aktien
        message += "*Top 5 Aktien (Standard: 1Y + 6M + 3M + 1M)*\n"
        message += "| Rang | Ticker |  1Y |  6M |  3M |  1M | Momentum Score |\n"
        message += "| ---- | ------ | --: | --: | --: | --: | -------------: |\n"
        
        for i, stock in enumerate(results['top_5_standard'], 1):
            message += f"| {i} | {stock['ticker']} | {stock['1Y']:.1f}% | {stock['6M']:.1f}% | {stock['3M']:.1f}% | {stock['1M']:.1f}% | {stock['momentum_score']:.1f} |\n"
        
        message += "\n"
        
        # Top 5 Alternative Momentum-Aktien (OHNE 1M)
        message += "*Top 5 Aktien (Alternative: 1Y + 6M + 3M)*\n"
        message += "| Rang | Ticker |  1Y |  6M |  3M | Momentum Score |\n"
        message += "| ---- | ------ | --: | --: | --: | -------------: |\n"
        
        for i, stock in enumerate(results['top_5_alternative'], 1):
            message += f"| {i} | {stock['ticker']} | {stock['1Y']:.1f}% | {stock['6M']:.1f}% | {stock['3M']:.1f}% | {stock['momentum_score']:.1f} |\n"
        
        return message

def send_telegram_notification(message: str) -> bool:
    """
    Sendet eine Telegram-Nachricht über das Enhanced Notification System
    """
    try:
        notifier = NotificationSystem()
        success = notifier.send_text_message(message)
        return success
    except Exception as e:
        logger.error(f"Fehler beim Senden der Telegram-Nachricht: {e}")
        return False

def main():
    # Erstelle Screener-Instanz
    screener = ExtendedMomentumScreener()
    
    # Stichtag festlegen (letzter Tag des Vormonats)
    cutoff_date = screener.get_previous_month_end_date()
    
    # Führe Screen durch
    logger.info("Starte Extended Momentum-Screen")
    results = screener.screen_momentum_stocks(cutoff_date)
    
    # Prüfe auf Fehler
    if "error" in results:
        error_message = f"Fehler beim Ausführen des Extended Momentum Screeners: {results['error']}"
        logger.error(error_message)
        send_telegram_notification(f"*FEHLER* - Extended Momentum Screener\n\n{error_message}")
        return 1
    
    # Generiere Telegram-Nachricht
    telegram_message = screener.generate_telegram_message(results)
    
    # Sende Telegram-Nachricht
    logger.info("Sende Telegram-Nachricht...")
    success = send_telegram_notification(telegram_message)
    
    if success:
        logger.info("Telegram-Nachricht erfolgreich gesendet!")
        print("✅ Telegram-Nachricht erfolgreich gesendet!")
    else:
        logger.error("Fehler beim Senden der Telegram-Nachricht")
        print("❌ Fehler beim Senden der Telegram-Nachricht")
    
    # Zeige auch die Rohdaten an
    print("\n\nDetaillierte Ergebnisse:")
    print(json.dumps(results, indent=2, default=str))
    
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)