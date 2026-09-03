"""
Backtesting-Modul für die Swing-Trading-Infrastruktur
"""

import logging
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Order:
    """Repräsentiert eine Handelsorder"""
    
    def __init__(self, symbol: str, quantity: int, price: float, timestamp: datetime, order_type: str):
        self.symbol = symbol
        self.quantity = quantity
        self.price = price
        self.timestamp = timestamp
        self.order_type = order_type  # BUY oder SELL
        self.commission = 0.0

class Trade:
    """Repräsentiert einen abgeschlossenen Trade"""
    
    def __init__(self, symbol: str, entry_order: Order, exit_order: Order):
        self.symbol = symbol
        self.entry_order = entry_order
        self.exit_order = exit_order
        self.pnl = 0.0
        self.commission = 0.0
        self.calculate_pnl()
    
    def calculate_pnl(self):
        """Berechnet den Gewinn/Verlust des Trades"""
        entry_cost = self.entry_order.quantity * self.entry_order.price
        exit_value = self.exit_order.quantity * self.exit_order.price
        self.pnl = exit_value + entry_cost  # quantity bei Exit ist negativ
        self.commission = self.entry_order.commission + self.exit_order.commission

class BacktestEngine:
    """Hauptklasse für das Backtesting der Swing-Trading-Infrastruktur"""
    
    def __init__(self, initial_capital: float = 100000.0):
        """
        Initialisiert die Backtest-Engine.
        
        Args:
            initial_capital (float): Initiales Kapital für den Backtest
        """
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}  # symbol -> quantity
        self.orders = []
        self.trades = []
        self.equity_curve = []
        self.slippage_model = lambda price, qty: 0.0
        self.commission_model = lambda qty, price: max(1.0, abs(qty) * 0.01)  # Mindestens $1, $0.01 pro Aktie
        logger.info(f"Backtest-Engine initialisiert mit Kapital: ${initial_capital:,.2f}")
    
    def set_slippage_model(self, model_func):
        """
        Setzt das Slippage-Modell.
        
        Args:
            model_func: Funktion zur Berechnung der Slippage
        """
        self.slippage_model = model_func
        logger.info("Slippage-Modell aktualisiert")
    
    def set_commission_model(self, model_func):
        """
        Setzt das Commission-Modell.
        
        Args:
            model_func: Funktion zur Berechnung der Commission
        """
        self.commission_model = model_func
        logger.info("Commission-Modell aktualisiert")
    
    def submit_order(self, order: Order):
        """
        Führt eine Order aus.
        
        Args:
            order (Order): Die auszuführende Order
        """
        # Füge Slippage hinzu
        slippage = self.slippage_model(order.price, order.quantity)
        order.price += slippage if order.quantity > 0 else -slippage
        
        # Berechne Commission
        order.commission = self.commission_model(order.quantity, order.price)
        self.current_capital -= order.commission
        
        # Aktualisiere Position
        if order.symbol in self.positions:
            self.positions[order.symbol] += order.quantity
        else:
            self.positions[order.symbol] = order.quantity
        
        # Entferne leere Positionen
        if self.positions[order.symbol] == 0:
            del self.positions[order.symbol]
        
        self.orders.append(order)
        logger.info(f"Order ausgeführt: {order.symbol} {order.quantity} @ ${order.price:.2f}")
    
    def update_equity(self, timestamp: datetime, prices: Dict[str, float]):
        """
        Aktualisiert die Equity-Kurve.
        
        Args:
            timestamp (datetime): Zeitstempel
            prices (dict): Dictionary mit Preisen pro Symbol
        """
        # Berechne den aktuellen Portfoliowert
        portfolio_value = 0.0
        for symbol, quantity in self.positions.items():
            if symbol in prices:
                portfolio_value += quantity * prices[symbol]
        
        total_equity = self.current_capital + portfolio_value
        self.equity_curve.append((timestamp, total_equity))
        logger.debug(f"Equity aktualisiert: ${total_equity:,.2f} am {timestamp}")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Berechnet die Performance-Metriken.
        
        Returns:
            dict: Dictionary mit Performance-Metriken
        """
        if not self.equity_curve:
            return {}
        
        # Konvertiere Equity-Curve in Pandas Series
        equity_series = pd.Series([equity for _, equity in self.equity_curve])
        returns = equity_series.pct_change().dropna()
        
        # Berechne Metriken
        total_return = (equity_series.iloc[-1] / self.initial_capital - 1) if self.initial_capital > 0 else 0
        volatility = returns.std() * (252 ** 0.5) if len(returns) > 1 else 0  # Annualisiert
        sharpe_ratio = (returns.mean() / returns.std() * (252 ** 0.5)) if returns.std() > 0 else 0
        
        # Max Drawdown
        rolling_max = equity_series.expanding().max()
        drawdown = (equity_series - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        metrics = {
            'initial_capital': self.initial_capital,
            'final_equity': equity_series.iloc[-1],
            'total_return': total_return,
            'annualized_volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'total_commissions_paid': sum(order.commission for order in self.orders)
        }
        
        logger.info("Performance-Metriken berechnet")
        return metrics
    
    def get_trade_statistics(self) -> Dict[str, Any]:
        """
        Berechnet Statistiken zu den Trades.
        
        Returns:
            dict: Dictionary mit Trade-Statistiken
        """
        if not self.orders:
            return {}
        
        # Gruppiere Orders in Trades (BUY/SELL Paare)
        buy_orders = [order for order in self.orders if order.quantity > 0]
        sell_orders = [order for order in self.orders if order.quantity < 0]
        
        # Vereinfachte Trade-Berechnung (jede BUY-SELL Paarung ist ein Trade)
        trades_count = min(len(buy_orders), len(sell_orders))
        
        # Berechne PnL für Trades
        total_pnl = 0.0
        winning_trades = 0
        losing_trades = 0
        
        for i in range(trades_count):
            if i < len(buy_orders) and i < len(sell_orders):
                buy_order = buy_orders[i]
                sell_order = sell_orders[i]
                
                # Vereinfachte PnL-Berechnung
                pnl = (sell_order.price - buy_order.price) * abs(buy_order.quantity)
                total_pnl += pnl
                
                if pnl > 0:
                    winning_trades += 1
                else:
                    losing_trades += 1
        
        win_rate = winning_trades / trades_count if trades_count > 0 else 0
        avg_pnl = total_pnl / trades_count if trades_count > 0 else 0
        
        stats = {
            'total_trades': trades_count,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'average_pnl': avg_pnl,
            'max_win': max([0] + [(sell.price - buy.price) * abs(buy.quantity) 
                                 for buy, sell in zip(buy_orders[:trades_count], sell_orders[:trades_count])]),
            'max_loss': min([0] + [(sell.price - buy.price) * abs(buy.quantity) 
                                  for buy, sell in zip(buy_orders[:trades_count], sell_orders[:trades_count])])
        }
        
        logger.info(f"Trade-Statistiken berechnet: {trades_count} Trades")
        return stats

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()