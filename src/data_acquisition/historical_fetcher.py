"""
Historische Datenbeschaffung für Backtesting der Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import yfinance as yf
from typing import Dict, List
from datetime import datetime

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HistoricalDataFetcher:
    """
    Klasse zur Beschaffung historischer Daten für Backtesting-Zwecke.
    """
    
    def __init__(self):
        """
        Initialisiert den HistoricalDataFetcher.
        """
        logger.info("HistoricalDataFetcher initialisiert")
    
    def fetch_daily_data(self, symbols: List[str], period: str = "max") -> Dict[str, pd.DataFrame]:
        """
        Ruft tägliche historische Daten für die angegebenen Symbole ab.
        
        Args:
            symbols (list): Liste von Symbolen
            period (str): Zeitraum für die Daten (Standard: "max")
            
        Returns:
            dict: Dictionary mit Symbolen als Keys und DataFrames als Values
        """
        data = {}
        
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                hist_data = ticker.history(period=period, interval="1d")
                
                if not hist_data.empty:
                    data[symbol] = hist_data
                    logger.info(f"Tägliche Daten für {symbol} abgerufen: {len(hist_data)} Datenpunkte")
                else:
                    logger.warning(f"Keine täglichen Daten für {symbol} verfügbar")
                    
            except Exception as e:
                logger.error(f"Fehler beim Abrufen der täglichen Daten für {symbol}: {str(e)}")
        
        return data
    
    def fetch_hourly_data(self, symbols: List[str], period: str = "730d") -> Dict[str, pd.DataFrame]:
        """
        Ruft stündliche historische Daten für die angegebenen Symbole ab.
        
        Args:
            symbols (list): Liste von Symbolen
            period (str): Zeitraum für die Daten (Standard: "730d" = 2 Jahre)
            
        Returns:
            dict: Dictionary mit Symbolen als Keys und DataFrames als Values
        """
        data = {}
        
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                hist_data = ticker.history(period=period, interval="1h")
                
                if not hist_data.empty:
                    data[symbol] = hist_data
                    logger.info(f"Stündliche Daten für {symbol} abgerufen: {len(hist_data)} Datenpunkte")
                else:
                    logger.warning(f"Keine stündlichen Daten für {symbol} verfügbar")
                    
            except Exception as e:
                logger.error(f"Fehler beim Abrufen der stündlichen Daten für {symbol}: {str(e)}")
        
        return data
    
    def aggregate_to_4hour_data(self, hourly_data: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregiert stündliche Daten zu 4-Stunden-Daten.
        
        Args:
            hourly_data (DataFrame): DataFrame mit stündlichen Daten
            
        Returns:
            DataFrame: DataFrame mit 4-Stunden-Daten
        """
        if hourly_data.empty:
            return hourly_data
        
        try:
            # Gruppiere die Daten in 4-Stunden-Intervalle
            # Verwende 240 Minuten (4 Stunden) als Intervall
            four_hour_data = hourly_data.resample('240min').agg({
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last',
                'Volume': 'sum'
            }).dropna()
            
            logger.info(f"4-Stunden-Daten aggregiert: {len(four_hour_data)} Datenpunkte")
            return four_hour_data
            
        except Exception as e:
            logger.error(f"Fehler bei der Aggregation zu 4-Stunden-Daten: {str(e)}")
            return pd.DataFrame()

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()