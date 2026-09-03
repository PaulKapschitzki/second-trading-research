"""
Hauptmodul für das Reporting der Swing-Trading-Infrastruktur
"""

import sys
import os
from typing import Dict, List, Any
from datetime import datetime

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from reporting.performance import PerformanceReport

class ReportingSystem:
    """
    Hauptklasse für das Reporting-System der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self, report_directory: str = "./reports"):
        """
        Initialisiert das Reporting-System.
        
        Args:
            report_directory (str): Verzeichnis für die Berichte
        """
        self.performance_report = PerformanceReport(report_directory)
        print("Reporting-System initialisiert")
    
    def generate_sample_report(self):
        """
        Generiert einen Beispielbericht zur Verifikation.
        """
        print("Generiere Beispielbericht...")
        
        # Beispiel-Daten für einen täglichen Bericht
        sample_date = datetime.now().strftime("%Y-%m-%d")
        sample_metrics = {
            "total_return": 0.015,
            "sharpe_ratio": 1.2,
            "max_drawdown": -0.008,
            "volatility": 0.02
        }
        
        sample_signals = [
            {
                "symbol": "SPY",
                "signal_type": "three_days_down",
                "date": sample_date,
                "confidence": "high"
            },
            {
                "symbol": "QQQ",
                "signal_type": "three_days_down",
                "date": sample_date,
                "confidence": "medium"
            }
        ]
        
        sample_trades = [
            {
                "symbol": "SPY",
                "entry_date": sample_date,
                "exit_date": sample_date,
                "entry_price": 400.0,
                "exit_price": 405.0,
                "quantity": 100,
                "pnl": 500.0,
                "commission": 1.0
            }
        ]
        
        # Generiere täglichen Bericht
        daily_report = self.performance_report.generate_daily_summary(
            sample_date, sample_metrics, sample_signals, sample_trades)
        
        # Generiere Telegram-Bericht
        telegram_report = self.performance_report.generate_telegram_report(daily_report, "daily")
        
        print("Beispielbericht generiert:")
        print(telegram_report)
        
        return daily_report, telegram_report

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()