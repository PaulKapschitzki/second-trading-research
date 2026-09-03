"""
Dateninterface für das Backtesting der Swing-Trading-Infrastruktur
"""

import logging
from typing import List, Dict, Any
from datetime import datetime

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BacktestDataInterface:
    """
    Interface für den Zugriff auf historische Daten für Backtests.
    """
    
    def __init__(self, data_acquisition_system):
        """
        Initialisiert das Dateninterface.
        
        Args:
            data_acquisition_system: Instanz des DataAcquisitionSystem
        """
        self.data_system = data_acquisition_system
        logger.info("Backtest-Dateninterface initialisiert")
    
    def get_historical_prices(self, symbol: str, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Ruft historische Preise für ein Symbol ab.
        
        Args:
            symbol (str): Symbol des Wertpapiers
            start_date (str): Startdatum im Format 'YYYY-MM-DD'
            end_date (str): Enddatum im Format 'YYYY-MM-DD'
            
        Returns:
            list: Liste von Dictionaries mit Preisdaten
        """
        try:
            # Hole Daten aus der Datenbank
            data = self.data_system.get_stored_data(symbol, start_date, end_date)
            
            # Konvertiere in ein geeignetes Format
            prices = []
            for row in data:
                prices.append({
                    'date': row[2],  # date
                    'open': float(row[3]),  # open
                    'high': float(row[4]),  # high
                    'low': float(row[5]),  # low
                    'close': float(row[6]),  # close
                    'volume': int(row[7]),  # volume
                    'adjusted_close': float(row[8]) if row[8] is not None else float(row[6])  # adjusted_close
                })
            
            logger.info(f"Historische Preise für {symbol} abgerufen: {len(prices)} Datenpunkte")
            return prices
        except Exception as e:
            logger.error(f"Fehler beim Abrufen historischer Preise für {symbol}: {str(e)}")
            return []
    
    def get_multiple_symbols_data(self, symbols: List[str], start_date: str, end_date: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Ruft historische Preise für mehrere Symbole ab.
        
        Args:
            symbols (list): Liste von Symbolen
            start_date (str): Startdatum im Format 'YYYY-MM-DD'
            end_date (str): Enddatum im Format 'YYYY-MM-DD'
            
        Returns:
            dict: Dictionary mit Symbolen als Keys und Preisdaten als Values
        """
        data = {}
        for symbol in symbols:
            data[symbol] = self.get_historical_prices(symbol, start_date, end_date)
        
        logger.info(f"Historische Preise für {len(symbols)} Symbole abgerufen")
        return data

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()