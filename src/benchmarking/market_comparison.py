"""
Benchmarking-Modul für die Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any
from datetime import datetime
import yfinance as yf

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BenchmarkComparison:
    """
    Klasse zur Durchführung von Performance-Benchmarking gegen Marktindizes.
    """
    
    def __init__(self):
        """
        Initialisiert das Benchmarking-Modul.
        """
        logger.info("Benchmarking-Modul initialisiert")
    
    def fetch_benchmark_data(self, benchmark_symbols: List[str], start_date: str, end_date: str) -> Dict[str, pd.DataFrame]:
        """
        Ruft Benchmark-Daten für die angegebenen Symbole ab.
        
        Args:
            benchmark_symbols (list): Liste von Benchmark-Symbole
            start_date (str): Startdatum im Format 'YYYY-MM-DD'
            end_date (str): Enddatum im Format 'YYYY-MM-DD'
            
        Returns:
            dict: Dictionary mit Benchmark-Daten
        """
        benchmark_data = {}
        
        for symbol in benchmark_symbols:
            try:
                # Lade Daten von Yahoo Finance
                data = yf.download(symbol, start=start_date, end=end_date)
                if data is not None and not data.empty:
                    benchmark_data[symbol] = data
                    logger.info(f"Benchmark-Daten für {symbol} geladen")
                else:
                    logger.warning(f"Keine Daten für Benchmark {symbol} verfügbar")
            except Exception as e:
                logger.error(f"Fehler beim Laden der Benchmark-Daten für {symbol}: {str(e)}")
        
        return benchmark_data
    
    def calculate_benchmark_returns(self, benchmark_data: Dict[str, pd.DataFrame]) -> Dict[str, float]:
        """
        Berechnet die Renditen der Benchmark-Indizes.
        
        Args:
            benchmark_data (dict): Dictionary mit Benchmark-Daten
            
        Returns:
            dict: Dictionary mit Benchmark-Renditen
        """
        benchmark_returns = {}
        
        for symbol, data in benchmark_data.items():
            if not data.empty and 'Close' in data.columns:
                try:
                    # Berechne die Gesamtrendite
                    first_price = float(data['Close'].iloc[0])
                    last_price = float(data['Close'].iloc[-1])
                    
                    if first_price != 0:
                        total_return = (last_price - first_price) / first_price
                        benchmark_returns[symbol] = total_return
                        logger.info(f"Benchmark-Rendite für {symbol}: {total_return:.4f}")
                    else:
                        logger.warning(f"Erster Preis für {symbol} ist 0")
                except Exception as e:
                    logger.error(f"Fehler bei der Berechnung der Benchmark-Rendite für {symbol}: {str(e)}")
        
        return benchmark_returns
    
    def compare_strategy_to_benchmarks(self, strategy_returns: List[float], 
                                     benchmark_returns: Dict[str, float], 
                                     strategy_name: str = "Swing Strategy") -> Dict[str, Any]:
        """
        Vergleicht die Strategierenditen mit den Benchmark-Renditen.
        
        Args:
            strategy_returns (list): Liste von Strategierenditen
            benchmark_returns (dict): Dictionary mit Benchmark-Renditen
            strategy_name (str): Name der Strategie
            
        Returns:
            dict: Vergleichsergebnisse
        """
        if not strategy_returns:
            logger.warning("Keine Strategierenditen zum Vergleich verfügbar")
            return {}
        
        # Berechne durchschnittliche Strategierendite
        avg_strategy_return = np.mean(strategy_returns)
        
        # Berechne Sharpe-Ratio für die Strategie (vereinfacht, risikofreie Rendite = 0.02/252)
        risk_free_rate_daily = 0.02 / 252
        excess_returns = [r - risk_free_rate_daily for r in strategy_returns]
        strategy_sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252) if np.std(excess_returns) > 0 else 0
        
        # Vergleiche mit Benchmarks
        comparison_results = {
            "strategy": {
                "name": strategy_name,
                "average_return": avg_strategy_return,
                "sharpe_ratio": strategy_sharpe,
                "total_trades": len(strategy_returns)
            },
            "benchmarks": {},
            "comparison": {}
        }
        
        for benchmark_name, benchmark_return in benchmark_returns.items():
            # Berechne Outperformance
            outperformance = avg_strategy_return - benchmark_return
            
            # Berechne Information Ratio (vereinfacht)
            tracking_errors = [sr - benchmark_return for sr in strategy_returns]
            tracking_error = np.std(tracking_errors)
            information_ratio = outperformance / tracking_error if tracking_error > 0 else float('inf')
            
            comparison_results["benchmarks"][benchmark_name] = {
                "return": benchmark_return,
                "sharpe_ratio": "N/A"  # Würde separate Berechnung benötigen
            }
            
            comparison_results["comparison"][benchmark_name] = {
                "outperformance": outperformance,
                "information_ratio": information_ratio,
                "beat_benchmark": outperformance > 0
            }
        
        logger.info("Benchmark-Vergleich abgeschlossen")
        return comparison_results
    
    def generate_benchmark_report(self, comparison_results: Dict[str, Any]) -> str:
        """
        Generiert einen formatierten Benchmark-Bericht.
        
        Args:
            comparison_results (dict): Vergleichsergebnisse
            
        Returns:
            str: Formatierter Bericht
        """
        if not comparison_results:
            return "Keine Benchmark-Vergleichsdaten verfügbar"
        
        strategy_info = comparison_results["strategy"]
        benchmarks = comparison_results["benchmarks"]
        comparisons = comparison_results["comparison"]
        
        report = f"*Benchmark-Vergleichsbericht*\n\n"
        report += f"*Strategie:* {strategy_info['name']}\n"
        report += f"Durchschnittliche Rendite: {strategy_info['average_return']:.4f} ({strategy_info['average_return']*100:.2f}%)\n"
        report += f"Sharpe-Ratio: {strategy_info['sharpe_ratio']:.4f}\n"
        report += f"Anzahl Trades: {strategy_info['total_trades']}\n\n"
        
        report += "*Benchmark-Vergleiche:*\n"
        for benchmark_name, comparison in comparisons.items():
            benchmark_return = benchmarks[benchmark_name]["return"]
            report += f"\n{benchmark_name}:\n"
            report += f"  Rendite: {benchmark_return:.4f} ({benchmark_return*100:.2f}%)\n"
            report += f"  Outperformance: {comparison['outperformance']:.4f} ({comparison['outperformance']*100:.2f}%)\n"
            report += f"  Information Ratio: {comparison['information_ratio']:.4f}\n"
            report += f"  Übertrifft Benchmark: {'Ja' if comparison['beat_benchmark'] else 'Nein'}\n"
        
        return report

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()