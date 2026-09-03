"""
Hauptmodul für das Benchmarking der Swing-Trading-Infrastruktur
"""

import sys
import os
import pandas as pd
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from benchmarking.market_comparison import BenchmarkComparison

class BenchmarkingSystem:
    """
    Hauptklasse für das Benchmarking-System der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self):
        """
        Initialisiert das Benchmarking-System.
        """
        self.benchmark_comparison = BenchmarkComparison()
        print("Benchmarking-System initialisiert")
    
    def run_sample_benchmark(self):
        """
        Führt einen Beispiel-Benchmark-Vergleich durch.
        """
        print("Starte Beispiel-Benchmark...")
        
        # Definiere Benchmark-Symbole
        benchmark_symbols = ["SPY", "QQQ", "^IXIC", "^GSPC"]
        
        # Definiere Zeitraum (letzte 30 Tage)
        end_date = datetime.now()
        start_date = end_date - pd.Timedelta(days=30)
        start_date_str = start_date.strftime("%Y-%m-%d")
        end_date_str = end_date.strftime("%Y-%m-%d")
        
        # Lade Benchmark-Daten
        benchmark_data = self.benchmark_comparison.fetch_benchmark_data(
            benchmark_symbols, start_date_str, end_date_str)
        
        # Berechne Benchmark-Renditen
        benchmark_returns = self.benchmark_comparison.calculate_benchmark_returns(benchmark_data)
        
        # Beispiel-Strategierenditen (simulierte Daten)
        strategy_returns = [0.01, -0.005, 0.02, 0.003, -0.01, 0.015, 0.008, -0.002, 0.012, 0.006]
        
        # Vergleiche Strategie mit Benchmarks
        comparison_results = self.benchmark_comparison.compare_strategy_to_benchmarks(
            strategy_returns, benchmark_returns, "3-Day Down Strategy")
        
        # Generiere Bericht
        benchmark_report = self.benchmark_comparison.generate_benchmark_report(comparison_results)
        
        print("Beispiel-Benchmark abgeschlossen:")
        print(benchmark_report)
        
        return comparison_results, benchmark_report

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()