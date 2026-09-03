"""
Performance-Metriken für das Backtesting der Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import numpy as np
from typing import List, Dict, Any
from datetime import datetime

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """
    Berechnet das Sharpe-Ratio.
    
    Args:
        returns (pd.Series): Zeitreihe der Renditen
        risk_free_rate (float): Risikofreier Zinssatz (jährlich)
        
    Returns:
        float: Sharpe-Ratio
    """
    if len(returns) == 0 or returns.std() == 0:
        return 0.0
    
    # Konvertiere jährlichen risikofreien Zinssatz zu periodenbasiert
    risk_free_periodic = risk_free_rate / 252  # Tägliche Annahme
    
    excess_returns = returns - risk_free_periodic
    sharpe = excess_returns.mean() / returns.std()
    
    # Annualisiere das Sharpe-Ratio
    sharpe_annualized = sharpe * np.sqrt(252)
    
    logger.debug(f"Sharpe-Ratio berechnet: {sharpe_annualized:.4f}")
    return sharpe_annualized

def calculate_max_drawdown(equity_curve: pd.Series) -> tuple:
    """
    Berechnet den maximalen Drawdown.
    
    Args:
        equity_curve (pd.Series): Zeitreihe des Kapitals
        
    Returns:
        tuple: (max_drawdown, drawdown_duration)
    """
    if len(equity_curve) == 0:
        return 0.0, 0
    
    # Berechne Rolling Maximum
    if isinstance(equity_curve, pd.Series):
        rolling_max = equity_curve.expanding().max()
        
        # Berechne Drawdown
        drawdown = (equity_curve - rolling_max) / rolling_max
        
        # Maximaler Drawdown
        max_drawdown = drawdown.min()
        
        # Dauer des maximalen Drawdowns
        max_dd_index = drawdown.idxmin()
        if max_dd_index is not None:
            peak_values = equity_curve[:max_dd_index]
            if len(peak_values) > 0 and hasattr(peak_values, 'idxmax'):
                peak_index = peak_values.idxmax()
                drawdown_duration = (max_dd_index - peak_index).days if max_dd_index > peak_index else 0
            else:
                drawdown_duration = 0
        else:
            drawdown_duration = 0
    else:
        # Falls es kein Pandas Series Objekt ist
        max_drawdown = 0.0
        drawdown_duration = 0
    
    logger.debug(f"Max Drawdown berechnet: {max_drawdown:.4f}, Dauer: {drawdown_duration} Tage")
    return max_drawdown, drawdown_duration

def calculate_win_loss_ratio(trades: List[Dict[str, Any]]) -> float:
    """
    Berechnet das Gewinn/Verlust-Verhältnis.
    
    Args:
        trades (list): Liste von Trades
        
    Returns:
        float: Gewinn/Verlust-Verhältnis
    """
    if not trades:
        return 0.0
    
    winning_trades = [trade for trade in trades if trade.get('pnl', 0) > 0]
    losing_trades = [trade for trade in trades if trade.get('pnl', 0) < 0]
    
    win_loss_ratio = len(winning_trades) / len(losing_trades) if len(losing_trades) > 0 else float('inf')
    
    logger.debug(f"Win/Loss Ratio berechnet: {win_loss_ratio:.4f}")
    return win_loss_ratio

def calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """
    Berechnet das Sortino-Ratio (nur negative Abweichungen berücksichtigt).
    
    Args:
        returns (pd.Series): Zeitreihe der Renditen
        risk_free_rate (float): Risikofreier Zinssatz (jährlich)
        
    Returns:
        float: Sortino-Ratio
    """
    if len(returns) == 0:
        return 0.0
    
    # Konvertiere jährlichen risikofreien Zinssatz zu periodenbasiert
    risk_free_periodic = risk_free_rate / 252
    
    excess_returns = returns - risk_free_periodic
    negative_returns = excess_returns[excess_returns < 0]
    
    if len(negative_returns) == 0:
        return float('inf')
    
    downside_deviation = negative_returns.std()
    
    if downside_deviation == 0:
        return 0.0
    
    sortino = excess_returns.mean() / downside_deviation
    sortino_annualized = sortino * np.sqrt(252)
    
    logger.debug(f"Sortino-Ratio berechnet: {sortino_annualized:.4f}")
    return sortino_annualized

def calculate_calmar_ratio(returns: pd.Series, equity_curve: pd.Series) -> float:
    """
    Berechnet das Calmar-Ratio (Return / Max Drawdown).
    
    Args:
        returns (pd.Series): Zeitreihe der Renditen
        equity_curve (pd.Series): Zeitreihe des Kapitals
        
    Returns:
        float: Calmar-Ratio
    """
    if len(returns) == 0:
        return 0.0
    
    total_return = (equity_curve.iloc[-1] / equity_curve.iloc[0]) - 1 if equity_curve.iloc[0] > 0 else 0
    
    max_drawdown, _ = calculate_max_drawdown(equity_curve)
    
    if max_drawdown == 0:
        return float('inf')
    
    calmar = abs(total_return / max_drawdown) if max_drawdown < 0 else 0
    
    logger.debug(f"Calmar-Ratio berechnet: {calmar:.4f}")
    return calmar

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()