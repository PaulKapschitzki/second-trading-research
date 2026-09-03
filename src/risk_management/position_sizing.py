"""
Positionsgrößen-Management für die Swing-Trading-Infrastruktur
"""

import logging
from typing import Dict, Any
import math

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PositionSizingManager:
    """
    Manager für die Berechnung von Positionsgrößen basierend auf verschiedenen Risikomodellen.
    """
    
    def __init__(self, account_risk_percent: float = 0.01, max_position_size_percent: float = 0.05):
        """
        Initialisiert den PositionSizingManager.
        
        Args:
            account_risk_percent (float): Prozentualer Risikoaufsatz pro Trade (Standard: 1%)
            max_position_size_percent (float): Maximale Positionsgröße in Prozent des Kontos (Standard: 5%)
        """
        self.account_risk_percent = account_risk_percent
        self.max_position_size_percent = max_position_size_percent
        logger.info(f"PositionSizingManager initialisiert mit {account_risk_percent*100}% Risiko pro Trade")
    
    def calculate_position_size_fixed_risk(self, account_balance: float, entry_price: float, 
                                         stop_loss_price: float) -> Dict[str, Any]:
        """
        Berechnet die Positionsgröße basierend auf einem festen Risikobetrag.
        
        Args:
            account_balance (float): Aktuelles Kontoguthaben
            entry_price (float): Einstiegspreis
            stop_loss_price (float): Stop-Loss Preis
            
        Returns:
            dict: Dictionary mit Positionsgrößeninformationen
        """
        # Berechne Risiko pro Aktie
        risk_per_share = abs(entry_price - stop_loss_price)
        
        if risk_per_share == 0:
            logger.warning("Stop-Loss und Einstiegspreis sind identisch")
            return {"position_size": 0, "risk_amount": 0, "reason": "Kein Risiko pro Aktie"}
        
        # Berechne maximales Risiko für diesen Trade
        max_risk_amount = account_balance * self.account_risk_percent
        
        # Berechne Positionsgröße
        position_size = max_risk_amount / risk_per_share
        
        # Runde auf volle Aktien
        position_size = math.floor(position_size)
        
        # Prüfe maximale Positionsgröße
        max_allowed_position = math.floor((account_balance * self.max_position_size_percent) / entry_price)
        position_size = min(position_size, max_allowed_position)
        
        # Berechne tatsächliches Risiko
        actual_risk = position_size * risk_per_share
        
        result = {
            "position_size": position_size,
            "risk_amount": actual_risk,
            "risk_per_share": risk_per_share,
            "max_risk_allowed": max_risk_amount,
            "max_position_allowed": max_allowed_position,
            "entry_price": entry_price,
            "stop_loss_price": stop_loss_price
        }
        
        logger.info(f"Positionsgröße berechnet: {position_size} Aktien, Risiko: ${actual_risk:.2f}")
        return result
    
    def calculate_position_size_fixed_fractional(self, account_balance: float, entry_price: float, 
                                               fraction: float = 0.02) -> Dict[str, Any]:
        """
        Berechnet die Positionsgröße als festen Bruchteil des Kontos.
        
        Args:
            account_balance (float): Aktuelles Kontoguthaben
            entry_price (float): Einstiegspreis
            fraction (float): Bruchteil des Kontos (Standard: 2%)
            
        Returns:
            dict: Dictionary mit Positionsgrößeninformationen
        """
        # Berechne Investitionsbetrag
        investment_amount = account_balance * fraction
        
        # Berechne Positionsgröße
        position_size = math.floor(investment_amount / entry_price)
        
        # Prüfe maximale Positionsgröße
        max_allowed_position = math.floor((account_balance * self.max_position_size_percent) / entry_price)
        position_size = min(position_size, max_allowed_position)
        
        result = {
            "position_size": position_size,
            "investment_amount": position_size * entry_price,
            "fraction_used": fraction,
            "max_position_allowed": max_allowed_position,
            "entry_price": entry_price
        }
        
        logger.info(f"Positionsgröße berechnet: {position_size} Aktien, Investition: ${position_size * entry_price:.2f}")
        return result
    
    def calculate_position_size_kelly_criterion(self, account_balance: float, entry_price: float,
                                              win_probability: float, average_win: float, 
                                              average_loss: float) -> Dict[str, Any]:
        """
        Berechnet die Positionsgröße basierend auf dem Kelly-Kriterium.
        
        Args:
            account_balance (float): Aktuelles Kontoguthaben
            entry_price (float): Einstiegspreis
            win_probability (float): Gewinnwahrscheinlichkeit (0-1)
            average_win (float): Durchschnittlicher Gewinn pro Aktie
            average_loss (float): Durchschnittlicher Verlust pro Aktie
            
        Returns:
            dict: Dictionary mit Positionsgrößeninformationen
        """
        # Kelly-Kriterium Formel: f* = (bp - q) / b
        # b = average_win / average_loss (Gewinn/Verlust Verhältnis)
        # p = win_probability
        # q = 1 - win_probability
        
        if average_loss == 0:
            logger.warning("Durchschnittlicher Verlust ist 0")
            return {"position_size": 0, "reason": "Durchschnittlicher Verlust ist 0"}
        
        b = average_win / average_loss
        p = win_probability
        q = 1 - win_probability
        
        if b == 0:
            logger.warning("Gewinn/Verlust Verhältnis ist 0")
            return {"position_size": 0, "reason": "Gewinn/Verlust Verhältnis ist 0"}
        
        # Kelly-Fraktion
        kelly_fraction = (b * p - q) / b if b > 0 else 0
        
        # Begrenze Kelly-Fraktion auf maximal 25% (Fractional Kelly)
        kelly_fraction = min(kelly_fraction, 0.25)
        
        if kelly_fraction <= 0:
            logger.info("Kelly-Kriterium ergibt negative oder Null-Position")
            return {"position_size": 0, "kelly_fraction": kelly_fraction, "reason": "Negative Kelly-Fraktion"}
        
        # Berechne Positionsgröße basierend auf Kelly-Fraktion
        investment_amount = account_balance * kelly_fraction
        position_size = math.floor(investment_amount / entry_price)
        
        # Prüfe maximale Positionsgröße
        max_allowed_position = math.floor((account_balance * self.max_position_size_percent) / entry_price)
        position_size = min(position_size, max_allowed_position)
        
        result = {
            "position_size": position_size,
            "investment_amount": position_size * entry_price,
            "kelly_fraction": kelly_fraction,
            "win_probability": win_probability,
            "average_win": average_win,
            "average_loss": average_loss,
            "max_position_allowed": max_allowed_position,
            "entry_price": entry_price
        }
        
        logger.info(f"Kelly-Positionsgröße berechnet: {position_size} Aktien, Kelly-Fraktion: {kelly_fraction:.4f}")
        return result

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()