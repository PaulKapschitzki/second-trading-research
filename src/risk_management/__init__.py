"""
Hauptmodul für das Risikomanagement der Swing-Trading-Infrastruktur
"""

import sys
import os
from typing import Dict, List, Any
from datetime import datetime

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from risk_management.position_sizing import PositionSizingManager
from risk_management.rules import RiskManagementRules

class RiskManagementSystem:
    """
    Hauptklasse für das Risikomanagement-System der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self, account_balance: float = 100000.0):
        """
        Initialisiert das Risikomanagement-System.
        
        Args:
            account_balance (float): Initiales Kontoguthaben
        """
        self.account_balance = account_balance
        self.position_sizing_manager = PositionSizingManager()
        self.risk_rules = RiskManagementRules()
        print("Risikomanagement-System initialisiert")
    
    def evaluate_trade_risk(self, symbol: str, entry_price: float, stop_loss_price: float,
                           existing_positions: List[str] = None, sector: str = None) -> Dict[str, Any]:
        """
        Bewertet das Risiko eines Trades.
        
        Args:
            symbol (str): Symbol des Wertpapiers
            entry_price (float): Einstiegspreis
            stop_loss_price (float): Stop-Loss Preis
            existing_positions (list): Liste der bestehenden Positionen
            sector (str): Branche des Symbols
            
        Returns:
            dict: Dictionary mit Risikobewertung
        """
        # Standardwerte für optionale Parameter
        if existing_positions is None:
            existing_positions = []
        if sector is None:
            sector = ""
        
        print(f"Bewerte Risiko für Trade: {symbol}")
        
        # Berechne Positionsgröße
        position_info = self.position_sizing_manager.calculate_position_size_fixed_risk(
            self.account_balance, entry_price, stop_loss_price)
        
        position_size = position_info.get("position_size", 0)
        risk_amount = position_info.get("risk_amount", 0)
        
        # Prüfe Risikoregeln
        daily_loss_check = self.risk_rules.check_daily_loss_limit(self.account_balance, risk_amount)
        position_exposure_check = self.risk_rules.check_position_exposure(self.account_balance, position_size * entry_price)
        
        # Korrelationsrisiko (vereinfacht)
        correlation_check = True
        if existing_positions:
            # Dummy-Korrelationsmatrix für Beispiel
            correlation_matrix = {symbol: {pos: 0.3 for pos in existing_positions} for pos in existing_positions + [symbol]}
            correlation_check = self.risk_rules.check_correlation_risk(symbol, existing_positions, correlation_matrix)
        
        # Branchen-Exposure (vereinfacht)
        sector_check = True
        if sector:
            # Dummy-Sector-Exposures für Beispiel
            sector_exposures = {sector: 0.2}  # 20% Exposure in dieser Branche
            sector_check = self.risk_rules.check_sector_exposure(symbol, sector, sector_exposures)
        
        # Stop-Loss Abstand (vereinfacht)
        # Dummy-ATR für Beispiel
        atr = abs(entry_price - stop_loss_price) / 2
        stop_loss_check = self.risk_rules.check_stop_loss_distance(entry_price, stop_loss_price, atr)
        
        # Gesamtbewertung
        approved = all([daily_loss_check, position_exposure_check, correlation_check, sector_check, stop_loss_check])
        
        result = {
            "symbol": symbol,
            "approved": approved,
            "position_size": position_size,
            "risk_amount": risk_amount,
            "checks": {
                "daily_loss_limit": daily_loss_check,
                "position_exposure": position_exposure_check,
                "correlation_risk": correlation_check,
                "sector_exposure": sector_check,
                "stop_loss_distance": stop_loss_check
            },
            "position_info": position_info
        }
        
        if approved:
            print(f"Trade genehmigt: {position_size} Aktien, Risiko: ${risk_amount:.2f}")
        else:
            print("Trade abgelehnt aufgrund von Risikoregeln")
        
        return result

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()