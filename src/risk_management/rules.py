"""
Risikomanagement-Regeln für die Swing-Trading-Infrastruktur
"""

import logging
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RiskManagementRules:
    """
    Klasse zur Verwaltung von Risikomanagement-Regeln für das Swing-Trading.
    """
    
    def __init__(self, max_daily_loss_percent: float = 0.02, max_portfolio_exposure: float = 0.05,
                 max_correlation_risk: float = 0.5, max_sector_exposure: float = 0.3):
        """
        Initialisiert die Risikomanagement-Regeln.
        
        Args:
            max_daily_loss_percent (float): Maximales tägliches Verlustrisiko in Prozent (Standard: 2%)
            max_portfolio_exposure (float): Maximale Portfolio-Exposure pro Position (Standard: 5%)
            max_correlation_risk (float): Maximale Korrelationsrisiko (Standard: 0.5)
            max_sector_exposure (float): Maximale Branchen-Exposure (Standard: 30%)
        """
        self.max_daily_loss_percent = max_daily_loss_percent
        self.max_portfolio_exposure = max_portfolio_exposure
        self.max_correlation_risk = max_correlation_risk
        self.max_sector_exposure = max_sector_exposure
        self.daily_losses = []
        logger.info("Risikomanagement-Regeln initialisiert")
    
    def check_daily_loss_limit(self, account_balance: float, potential_loss: float) -> bool:
        """
        Prüft, ob das tägliche Verlustrisiko eingehalten wird.
        
        Args:
            account_balance (float): Aktuelles Kontoguthaben
            potential_loss (float): Potenzieller Verlust des Trades
            
        Returns:
            bool: True wenn Limit eingehalten wird, False sonst
        """
        max_daily_loss = account_balance * self.max_daily_loss_percent
        current_daily_loss = sum(self.daily_losses)
        total_loss = current_daily_loss + potential_loss
        
        within_limit = total_loss <= max_daily_loss
        
        if not within_limit:
            logger.warning(f"Tägliches Verlustrisiko überschritten: {total_loss:.2f} > {max_daily_loss:.2f}")
        
        return within_limit
    
    def check_position_exposure(self, account_balance: float, position_value: float) -> bool:
        """
        Prüft, ob die Positions-Exposure innerhalb der Limits liegt.
        
        Args:
            account_balance (float): Aktuelles Kontoguthaben
            position_value (float): Wert der Position
            
        Returns:
            bool: True wenn Exposure innerhalb der Limits liegt, False sonst
        """
        exposure = position_value / account_balance
        within_limit = exposure <= self.max_portfolio_exposure
        
        if not within_limit:
            logger.warning(f"Positions-Exposure überschritten: {exposure:.2%} > {self.max_portfolio_exposure:.2%}")
        
        return within_limit
    
    def check_correlation_risk(self, symbol: str, existing_positions: List[str], 
                              correlation_matrix: Dict[str, Dict[str, float]]) -> bool:
        """
        Prüft das Korrelationsrisiko einer neuen Position.
        
        Args:
            symbol (str): Symbol der neuen Position
            existing_positions (list): Liste der bestehenden Positionen
            correlation_matrix (dict): Korrelationsmatrix
            
        Returns:
            bool: True wenn Korrelationsrisiko akzeptabel ist, False sonst
        """
        if not existing_positions or symbol not in correlation_matrix:
            return True
        
        # Berechne durchschnittliche Korrelation zu bestehenden Positionen
        correlations = []
        for pos in existing_positions:
            if pos in correlation_matrix and symbol in correlation_matrix[pos]:
                correlations.append(abs(correlation_matrix[pos][symbol]))
        
        if not correlations:
            return True
        
        avg_correlation = sum(correlations) / len(correlations)
        within_limit = avg_correlation <= self.max_correlation_risk
        
        if not within_limit:
            logger.warning(f"Korrelationsrisiko überschritten: {avg_correlation:.4f} > {self.max_correlation_risk:.4f}")
        
        return within_limit
    
    def check_sector_exposure(self, symbol: str, sector: str, sector_exposures: Dict[str, float]) -> bool:
        """
        Prüft die Branchen-Exposure.
        
        Args:
            symbol (str): Symbol der Position
            sector (str): Branche des Symbols
            sector_exposures (dict): Aktuelle Branchen-Exposures
            
        Returns:
            bool: True wenn Branchen-Exposure innerhalb der Limits liegt, False sonst
        """
        current_exposure = sector_exposures.get(sector, 0.0)
        within_limit = current_exposure <= self.max_sector_exposure
        
        if not within_limit:
            logger.warning(f"Branchen-Exposure überschritten für {sector}: {current_exposure:.2%} > {self.max_sector_exposure:.2%}")
        
        return within_limit
    
    def check_stop_loss_distance(self, entry_price: float, stop_loss_price: float, 
                                atr: float, min_risk_reward: float = 1.5) -> bool:
        """
        Prüft den Stop-Loss Abstand basierend auf dem ATR.
        
        Args:
            entry_price (float): Einstiegspreis
            stop_loss_price (float): Stop-Loss Preis
            atr (float): Average True Range
            min_risk_reward (float): Minimales Risiko/Rendite-Verhältnis
            
        Returns:
            bool: True wenn Stop-Loss Abstand akzeptabel ist, False sonst
        """
        risk = abs(entry_price - stop_loss_price)
        
        # Prüfe Mindestabstand (mindestens 1.5x ATR)
        min_distance = atr * min_risk_reward
        sufficient_distance = risk >= min_distance
        
        if not sufficient_distance:
            logger.warning(f"Stop-Loss Abstand unzureichend: {risk:.2f} < {min_distance:.2f} (Mindestens {min_risk_reward}x ATR)")
        
        return sufficient_distance
    
    def add_daily_loss(self, loss_amount: float, date: datetime = None):
        """
        Fügt einen täglichen Verlust hinzu.
        
        Args:
            loss_amount (float): Verlustbetrag
            date (datetime): Datum des Verlusts (Standard: heute)
        """
        if date is None:
            date = datetime.now()
        
        # Entferne alte Verluste (älter als 1 Tag)
        cutoff_date = date - timedelta(days=1)
        self.daily_losses = [loss for loss in self.daily_losses if loss.get('date', datetime.now()) >= cutoff_date]
        
        # Füge neuen Verlust hinzu
        self.daily_losses.append({'amount': loss_amount, 'date': date})
        logger.info(f"Täglicher Verlust hinzugefügt: ${loss_amount:.2f}")
    
    def reset_daily_losses(self):
        """Setzt die täglichen Verluste zurück."""
        self.daily_losses = []
        logger.info("Tägliche Verluste zurückgesetzt")
    
    def get_total_daily_loss(self) -> float:
        """
        Gibt den Gesamtverlust des Tages zurück.
        
        Returns:
            float: Gesamtverlust des Tages
        """
        return sum(loss['amount'] for loss in self.daily_losses)

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()