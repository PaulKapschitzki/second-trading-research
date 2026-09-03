"""
Hauptmodul für das Backtesting-Framework der Swing-Trading-Infrastruktur
"""

import sys
import os
from typing import List, Dict, Any
from datetime import datetime

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backtesting.engine import BacktestEngine, Order
from backtesting.metrics import calculate_sharpe_ratio, calculate_max_drawdown
from backtesting.data_interface import BacktestDataInterface

# Enum für Order-Typen
class OrderType:
    MARKET = "MARKET"
    LIMIT = "LIMIT"

# Enum für Positions-Seiten
class PositionSide:
    LONG = "LONG"
    SHORT = "SHORT"

class BacktestFramework:
    """
    Hauptklasse für das Backtesting-Framework der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self, data_acquisition_system, initial_capital: float = 100000.0):
        """
        Initialisiert das Backtesting-Framework.
        
        Args:
            data_acquisition_system: Instanz des DataAcquisitionSystem
            initial_capital (float): Initiales Kapital für den Backtest
        """
        self.engine = BacktestEngine(initial_capital)
        self.data_interface = BacktestDataInterface(data_acquisition_system)
        print("Backtest-Framework initialisiert")
    
    def run_sample_backtest(self):
        """
        Führt einen Beispiel-Backtest durch.
        """
        print("Starte Beispiel-Backtest...")
        
        # Initialisiere Backtest-Engine
        engine = BacktestEngine(initial_capital=100000.0)
        
        # Erstelle Beispiel-Orders
        from backtesting.engine import Order  # Import hier, um zirkuläre Abhängigkeiten zu vermeiden
        orders = [
            Order(
                symbol="SPY",
                quantity=100,
                price=400.0,
                timestamp=datetime.now(),
                order_type="MARKET"
            ),
            Order(
                symbol="QQQ",
                quantity=50,
                price=350.0,
                timestamp=datetime.now(),
                order_type="MARKET"
            )
        ]
        
        # Führe Orders aus
        for order in orders:
            engine.submit_order(order)
        
        # Aktualisiere Equity mit Beispiel-Preisen
        sample_prices = {"SPY": 401.0, "QQQ": 352.0}
        engine.update_equity(datetime.now(), sample_prices)
        
        # Zeige Performance-Metriken
        metrics = engine.get_performance_metrics()
        print("\nPerformance-Metriken:")
        for key, value in metrics.items():
            if isinstance(value, float):
                print(f"  {key}: {value:.4f}")
            else:
                print(f"  {key}: {value}")
        
        # Zeige Trade-Statistiken
        trade_stats = engine.get_trade_statistics()
        print("\nTrade-Statistiken:")
        for key, value in trade_stats.items():
            if isinstance(value, float):
                print(f"  {key}: {value:.4f}" if key != "total_pnl" and key != "average_pnl" and key != "max_win" and key != "max_loss" else f"  {key}: ${value:.2f}")
            else:
                print(f"  {key}: {value}")

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()