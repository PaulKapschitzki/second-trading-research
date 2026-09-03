"""
Performance-Dashboard für die Swing-Trading-Infrastruktur
"""

import logging
from typing import Dict, List, Any
import json
import os
from datetime import datetime
import pandas as pd

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PerformanceDashboard:
    """
    Klasse zur Erstellung und Verwaltung eines Performance-Dashboards.
    """
    
    def __init__(self, dashboard_directory: str = "./dashboards"):
        """
        Initialisiert das Performance-Dashboard.
        
        Args:
            dashboard_directory (str): Verzeichnis für Dashboard-Dateien
        """
        self.dashboard_directory = dashboard_directory
        os.makedirs(dashboard_directory, exist_ok=True)
        logger.info(f"Performance-Dashboard initialisiert mit Verzeichnis: {dashboard_directory}")
    
    def load_performance_data(self, reports_directory: str = "./reports") -> Dict[str, Any]:
        """
        Lädt Performance-Daten aus den Berichten.
        
        Args:
            reports_directory (str): Verzeichnis mit den Berichten
            
        Returns:
            dict: Geladene Performance-Daten
        """
        performance_data = {
            "daily_reports": [],
            "weekly_reports": [],
            "monthly_reports": [],
            "signals": [],
            "trades": []
        }
        
        # Lade tägliche Berichte
        daily_files = [f for f in os.listdir(reports_directory) if f.startswith("daily_report_")]
        for file in daily_files:
            try:
                with open(os.path.join(reports_directory, file), 'r') as f:
                    report = json.load(f)
                    performance_data["daily_reports"].append(report)
                    
                    # Sammle Signale und Trades
                    performance_data["signals"].extend(report.get("signals", []))
                    performance_data["trades"].extend(report.get("trades", []))
            except Exception as e:
                logger.error(f"Fehler beim Laden des täglichen Berichts {file}: {str(e)}")
        
        # Lade wöchentliche Berichte
        weekly_files = [f for f in os.listdir(reports_directory) if f.startswith("weekly_report_")]
        for file in weekly_files:
            try:
                with open(os.path.join(reports_directory, file), 'r') as f:
                    report = json.load(f)
                    performance_data["weekly_reports"].append(report)
            except Exception as e:
                logger.error(f"Fehler beim Laden des wöchentlichen Berichts {file}: {str(e)}")
        
        # Lade monatliche Berichte
        monthly_files = [f for f in os.listdir(reports_directory) if f.startswith("monthly_report_")]
        for file in monthly_files:
            try:
                with open(os.path.join(reports_directory, file), 'r') as f:
                    report = json.load(f)
                    performance_data["monthly_reports"].append(report)
            except Exception as e:
                logger.error(f"Fehler beim Laden des monatlichen Berichts {file}: {str(e)}")
        
        logger.info(f"Performance-Daten geladen: {len(performance_data['daily_reports'])} tägliche Berichte")
        return performance_data
    
    def calculate_kpis(self, performance_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Berechnet wichtige Kennzahlen (KPIs) aus den Performance-Daten.
        
        Args:
            performance_data (dict): Performance-Daten
            
        Returns:
            dict: Berechnete KPIs
        """
        kpis = {
            "total_signals": len(performance_data["signals"]),
            "total_trades": len(performance_data["trades"]),
            "unique_symbols": len(set(trade["symbol"] for trade in performance_data["trades"])),
            "total_pnl": float(sum(trade.get("pnl", 0) for trade in performance_data["trades"])),
            "winning_trades": len([trade for trade in performance_data["trades"] if trade.get("pnl", 0) > 0]),
            "losing_trades": len([trade for trade in performance_data["trades"] if trade.get("pnl", 0) < 0])
        }
        
        # Berechne Gewinnrate
        if kpis["total_trades"] > 0:
            kpis["win_rate"] = kpis["winning_trades"] / kpis["total_trades"]
        else:
            kpis["win_rate"] = 0
        
        # Berechne durchschnittlichen Gewinn/Verlust
        winning_trades = [trade for trade in performance_data["trades"] if trade.get("pnl", 0) > 0]
        losing_trades = [trade for trade in performance_data["trades"] if trade.get("pnl", 0) < 0]
        
        if winning_trades:
            kpis["avg_win"] = sum(trade["pnl"] for trade in winning_trades) / len(winning_trades)
        else:
            kpis["avg_win"] = 0
        
        if losing_trades:
            kpis["avg_loss"] = sum(trade["pnl"] for trade in losing_trades) / len(losing_trades)
        else:
            kpis["avg_loss"] = 0
        
        # Berechne Profitfaktor
        if kpis["avg_loss"] < 0:
            kpis["profit_factor"] = (kpis["avg_win"] * kpis["winning_trades"]) / (abs(kpis["avg_loss"]) * kpis["losing_trades"]) if kpis["losing_trades"] > 0 else float('inf')
        else:
            kpis["profit_factor"] = float('inf')
        
        logger.info("KPIs berechnet")
        return kpis
    
    def generate_html_dashboard(self, performance_data: Dict[str, Any], kpis: Dict[str, Any]) -> str:
        """
        Generiert ein HTML-Dashboard mit den Performance-Daten.
        
        Args:
            performance_data (dict): Performance-Daten
            kpis (dict): Berechnete KPIs
            
        Returns:
            str: HTML-Code des Dashboards
        """
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Swing Trading Performance Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 10px; }}
        .kpis {{ display: flex; flex-wrap: wrap; gap: 20px; margin: 20px 0; }}
        .kpi-card {{ background-color: #ecf0f1; padding: 15px; border-radius: 8px; flex: 1; min-width: 200px; }}
        .kpi-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
        .section {{ margin: 30px 0; }}
        .section-title {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        .positive {{ color: green; }}
        .negative {{ color: red; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Swing Trading Performance Dashboard</h1>
        <p>Aktualisiert: {current_date}</p>
    </div>
    
    <div class="kpis">
        <div class="kpi-card">
            <h3>Gesamtsignale</h3>
            <div class="kpi-value">{total_signals}</div>
        </div>
        <div class="kpi-card">
            <h3>Gesamttrades</h3>
            <div class="kpi-value">{total_trades}</div>
        </div>
        <div class="kpi-card">
            <h3>Gewinnrate</h3>
            <div class="kpi-value">{win_rate:.2%}</div>
        </div>
        <div class="kpi-card">
            <h3>Gesamt P&L</h3>
            <div class="kpi-value {pnl_class}">${total_pnl:.2f}</div>
        </div>
        <div class="kpi-card">
            <h3>Profitfaktor</h3>
            <div class="kpi-value">{profit_factor:.2f}</div>
        </div>
    </div>
    
    <div class="section">
        <h2 class="section-title">Letzte Trades</h2>
        <table>
            <thead>
                <tr>
                    <th>Datum</th>
                    <th>Symbol</th>
                    <th>Einstieg</th>
                    <th>Ausstieg</th>
                    <th>Menge</th>
                    <th>P&L</th>
                </tr>
            </thead>
            <tbody>
                {trades_table}
            </tbody>
        </table>
    </div>
    
    <div class="section">
        <h2 class="section-title">Letzte Signale</h2>
        <table>
            <thead>
                <tr>
                    <th>Datum</th>
                    <th>Symbol</th>
                    <th>Signal-Typ</th>
                    <th>Konfidenz</th>
                </tr>
            </thead>
            <tbody>
                {signals_table}
            </tbody>
        </table>
    </div>
</body>
</html>
        """
        
        # Formatiere Trades-Tabelle
        trades_rows = ""
        for trade in performance_data["trades"][-10:]:  # Letzte 10 Trades
            pnl = trade.get("pnl", 0)
            pnl_class = "positive" if pnl > 0 else "negative" if pnl < 0 else ""
            trades_rows += f"""
                <tr>
                    <td>{trade.get("entry_date", "N/A")}</td>
                    <td>{trade.get("symbol", "N/A")}</td>
                    <td>${trade.get("entry_price", 0):.2f}</td>
                    <td>${trade.get("exit_price", 0):.2f}</td>
                    <td>{trade.get("quantity", 0)}</td>
                    <td class="{pnl_class}">${pnl:.2f}</td>
                </tr>
            """
        
        # Formatiere Signale-Tabelle
        signals_rows = ""
        for signal in performance_data["signals"][-10:]:  # Letzte 10 Signale
            signals_rows += f"""
                <tr>
                    <td>{signal.get("date", "N/A")}</td>
                    <td>{signal.get("symbol", "N/A")}</td>
                    <td>{signal.get("signal_type", "N/A")}</td>
                    <td>{signal.get("confidence", "N/A")}</td>
                </tr>
            """
        
        # Bestimme P&L-Klasse für Farbcodierung
        pnl_class = "positive" if kpis["total_pnl"] > 0 else "negative" if kpis["total_pnl"] < 0 else ""
        
        html_content = html_template.format(
            current_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_signals=kpis["total_signals"],
            total_trades=kpis["total_trades"],
            win_rate=kpis["win_rate"],
            total_pnl=kpis["total_pnl"],
            profit_factor=kpis["profit_factor"],
            trades_table=trades_rows,
            signals_table=signals_rows,
            pnl_class=pnl_class
        )
        
        return html_content
    
    def save_dashboard(self, html_content: str, filename: str = "performance_dashboard.html"):
        """
        Speichert das Dashboard als HTML-Datei.
        
        Args:
            html_content (str): HTML-Inhalt
            filename (str): Dateiname
        """
        filepath = os.path.join(self.dashboard_directory, filename)
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        logger.info(f"Dashboard gespeichert: {filepath}")
        return filepath

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()