"""
Performance-Reporting für die Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any
from datetime import datetime
import json
import os

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PerformanceReport:
    """
    Klasse zur Erstellung von Performance-Berichten für das Swing-Trading.
    """
    
    def __init__(self, report_directory: str = "./reports"):
        """
        Initialisiert das Performance-Reporting.
        
        Args:
            report_directory (str): Verzeichnis für die Berichte
        """
        self.report_directory = report_directory
        os.makedirs(report_directory, exist_ok=True)
        logger.info(f"Performance-Reporting initialisiert mit Verzeichnis: {report_directory}")
    
    def generate_daily_summary(self, date: str, metrics: Dict[str, Any], signals: List[Dict[str, Any]], 
                              trades: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generiert einen täglichen Performance-Bericht.
        
        Args:
            date (str): Datum des Berichts
            metrics (dict): Performance-Metriken
            signals (list): Gefundene Signale
            trades (list): Abgeschlossene Trades
            
        Returns:
            dict: Täglicher Bericht
        """
        daily_report = {
            "date": date,
            "summary": {
                "signals_found": len(signals),
                "trades_executed": len(trades),
                "performance_metrics": metrics
            },
            "signals": signals,
            "trades": trades
        }
        
        # Speichere den Bericht
        filename = f"daily_report_{date}.json"
        filepath = os.path.join(self.report_directory, filename)
        
        with open(filepath, 'w') as f:
            json.dump(daily_report, f, indent=2, default=str)
        
        logger.info(f"Täglicher Bericht gespeichert: {filepath}")
        return daily_report
    
    def generate_weekly_summary(self, start_date: str, end_date: str, daily_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generiert einen wöchentlichen Performance-Bericht.
        
        Args:
            start_date (str): Startdatum
            end_date (str): Enddatum
            daily_reports (list): Liste der täglichen Berichte
            
        Returns:
            dict: Wöchentlicher Bericht
        """
        # Aggregiere Daten aus den täglichen Berichten
        total_signals = sum(report["summary"]["signals_found"] for report in daily_reports)
        total_trades = sum(report["summary"]["trades_executed"] for report in daily_reports)
        
        # Kombiniere alle Signale und Trades
        all_signals = []
        all_trades = []
        
        for report in daily_reports:
            all_signals.extend(report["signals"])
            all_trades.extend(report["trades"])
        
        weekly_report = {
            "period": f"{start_date} bis {end_date}",
            "summary": {
                "total_signals_found": total_signals,
                "total_trades_executed": total_trades,
                "unique_symbols_signaled": len(set(signal["symbol"] for signal in all_signals)),
                "unique_symbols_traded": len(set(trade["symbol"] for trade in all_trades))
            },
            "signals": all_signals,
            "trades": all_trades
        }
        
        # Speichere den Bericht
        filename = f"weekly_report_{start_date}_to_{end_date}.json"
        filepath = os.path.join(self.report_directory, filename)
        
        with open(filepath, 'w') as f:
            json.dump(weekly_report, f, indent=2, default=str)
        
        logger.info(f"Wöchentlicher Bericht gespeichert: {filepath}")
        return weekly_report
    
    def generate_monthly_summary(self, year: int, month: int, daily_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generiert einen monatlichen Performance-Bericht.
        
        Args:
            year (int): Jahr
            month (int): Monat
            daily_reports (list): Liste der täglichen Berichte
            
        Returns:
            dict: Monatlicher Bericht
        """
        # Aggregiere Daten aus den täglichen Berichten
        total_signals = sum(report["summary"]["signals_found"] for report in daily_reports)
        total_trades = sum(report["summary"]["trades_executed"] for report in daily_reports)
        
        # Kombiniere alle Signale und Trades
        all_signals = []
        all_trades = []
        
        for report in daily_reports:
            all_signals.extend(report["signals"])
            all_trades.extend(report["trades"])
        
        # Berechne Performance-Metriken über den Monat
        monthly_pnl = sum(trade.get("pnl", 0) for trade in all_trades)
        winning_trades = [trade for trade in all_trades if trade.get("pnl", 0) > 0]
        losing_trades = [trade for trade in all_trades if trade.get("pnl", 0) < 0]
        
        win_rate = len(winning_trades) / len(all_trades) if all_trades else 0
        avg_win = np.mean([trade["pnl"] for trade in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([abs(trade["pnl"]) for trade in losing_trades]) if losing_trades else 0
        profit_factor = (avg_win * len(winning_trades)) / (avg_loss * len(losing_trades)) if avg_loss > 0 and len(losing_trades) > 0 else float('inf')
        
        monthly_report = {
            "period": f"{year}-{month:02d}",
            "summary": {
                "total_signals_found": total_signals,
                "total_trades_executed": total_trades,
                "monthly_pnl": monthly_pnl,
                "win_rate": win_rate,
                "average_win": avg_win,
                "average_loss": avg_loss,
                "profit_factor": profit_factor,
                "unique_symbols_signaled": len(set(signal["symbol"] for signal in all_signals)),
                "unique_symbols_traded": len(set(trade["symbol"] for trade in all_trades))
            },
            "signals": all_signals,
            "trades": all_trades
        }
        
        # Speichere den Bericht
        filename = f"monthly_report_{year}_{month:02d}.json"
        filepath = os.path.join(self.report_directory, filename)
        
        with open(filepath, 'w') as f:
            json.dump(monthly_report, f, indent=2, default=str)
        
        logger.info(f"Monatlicher Bericht gespeichert: {filepath}")
        return monthly_report
    
    def generate_telegram_report(self, report_data: Dict[str, Any], report_type: str = "daily") -> str:
        """
        Generiert einen formatierten Bericht für Telegram.
        
        Args:
            report_data (dict): Berichtsdaten
            report_type (str): Typ des Berichts (daily, weekly, monthly)
            
        Returns:
            str: Formatierter Telegram-Bericht
        """
        message = ""
        
        if report_type == "daily":
            message = f"*Täglicher Performance-Bericht*\n\n"
            message += f"*Datum:* {report_data['date']}\n\n"
            message += f"*Zusammenfassung:*\n"
            message += f"Signale gefunden: {report_data['summary']['signals_found']}\n"
            message += f"Trades ausgeführt: {report_data['summary']['trades_executed']}\n\n"
            
            if report_data['signals']:
                message += "*Gefundene Signale:*\n"
                for signal in report_data['signals'][:5]:  # Zeige max. 5 Signale
                    message += f"- {signal['symbol']} ({signal['signal_type']})\n"
                if len(report_data['signals']) > 5:
                    message += f"... und {len(report_data['signals']) - 5} weitere\n"
            
        elif report_type == "weekly":
            message = f"*Wöchentlicher Performance-Bericht*\n\n"
            message += f"*Periode:* {report_data['period']}\n\n"
            message += f"*Zusammenfassung:*\n"
            message += f"Signale gefunden: {report_data['summary']['total_signals_found']}\n"
            message += f"Trades ausgeführt: {report_data['summary']['total_trades_executed']}\n"
            message += f"Unterschiedliche Symbole (Signale): {report_data['summary']['unique_symbols_signaled']}\n"
            message += f"Unterschiedliche Symbole (Trades): {report_data['summary']['unique_symbols_traded']}\n\n"
            
        elif report_type == "monthly":
            message = f"*Monatlicher Performance-Bericht*\n\n"
            message += f"*Periode:* {report_data['period']}\n\n"
            message += f"*Zusammenfassung:*\n"
            message += f"Signale gefunden: {report_data['summary']['total_signals_found']}\n"
            message += f"Trades ausgeführt: {report_data['summary']['total_trades_executed']}\n"
            message += f"Monatlicher P&L: ${report_data['summary']['monthly_pnl']:.2f}\n"
            message += f"Gewinnrate: {report_data['summary']['win_rate']:.2%}\n"
            message += f"Durchschnittlicher Gewinn: ${report_data['summary']['average_win']:.2f}\n"
            message += f"Durchschnittlicher Verlust: ${report_data['summary']['average_loss']:.2f}\n"
            message += f"Profitfaktor: {report_data['summary']['profit_factor']:.2f}\n\n"
        
        return message

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()