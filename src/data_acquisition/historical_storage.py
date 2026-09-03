"""
Datenbankspeicherung für historische Daten der Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict
from datetime import datetime

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HistoricalDataStorage:
    """
    Klasse zur Speicherung historischer Daten in der Datenbank.
    """
    
    def __init__(self, database_connection):
        """
        Initialisiert den HistoricalDataStorage.
        
        Args:
            database_connection: Datenbankverbindungsobjekt
        """
        self.db_conn = database_connection
        logger.info("HistoricalDataStorage initialisiert")
    
    def store_historical_data(self, symbol: str, data: pd.DataFrame, timeframe: str = "daily") -> int:
        """
        Speichert historische Daten in der Datenbank.
        
        Args:
            symbol (str): Symbol des Wertpapiers
            data (DataFrame): DataFrame mit den historischen Daten
            timeframe (str): Zeitrahmen der Daten (daily, hourly, four_hour)
            
        Returns:
            int: Anzahl der gespeicherten Datensätze
        """
        if data.empty:
            logger.warning(f"Keine Daten zum Speichern für {symbol}")
            return 0
        
        stored_count = 0
        
        try:
            cursor = self.db_conn.cursor()
            
            # Iteriere durch die Daten und speichere sie
            for index, row in data.iterrows():
                try:
                    # Konvertiere das Datum in einen String
                    if hasattr(index, 'strftime'):
                        date_str = index.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        date_str = str(index)
                    
                    # Extrahiere und konvertiere die benötigten Daten
                    open_price = float(row['Open']) if not pd.isna(row['Open']) and row['Open'] is not None and row['Open'] != '' else 0.0
                    high = float(row['High']) if not pd.isna(row['High']) and row['High'] is not None and row['High'] != '' else 0.0
                    low = float(row['Low']) if not pd.isna(row['Low']) and row['Low'] is not None and row['Low'] != '' else 0.0
                    close = float(row['Close']) if not pd.isna(row['Close']) and row['Close'] is not None and row['Close'] != '' else 0.0
                    volume = int(row['Volume']) if 'Volume' in row and not pd.isna(row['Volume']) and row['Volume'] is not None and row['Volume'] != '' else 0
                    
                    # Berechne zusätzliche Metriken
                    # Vorheriger Schlusskurs (für tägliche Daten)
                    prev_close = None
                    if timeframe == "daily" and 'Close' in data.columns:
                        # Suche den vorherigen Schlusskurs
                        try:
                            current_idx = data.index.get_loc(index)
                            if current_idx > 0:
                                prev_close_val = data.iloc[current_idx - 1]['Close']
                                if not pd.isna(prev_close_val) and prev_close_val is not None and prev_close_val != '':
                                    prev_close = float(prev_close_val)
                        except (KeyError, IndexError):
                            pass
                    
                    # Speichere die Daten in der Datenbank
                    cursor.execute("""
                        INSERT OR REPLACE INTO historical_price_data 
                        (symbol, datetime, timeframe, open, high, low, close, volume, prev_close)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (symbol, date_str, timeframe, open_price, high, low, close, volume, prev_close))
                    
                    stored_count += 1
                    
                except Exception as e:
                    logger.error(f"Fehler beim Speichern von Daten für {symbol} am {index}: {str(e)}")
                    continue
            
            # Commit der Änderungen
            self.db_conn.commit()
            logger.info(f"{stored_count} Datensätze für {symbol} ({timeframe}) gespeichert")
            
        except Exception as e:
            logger.error(f"Fehler beim Speichern der historischen Daten für {symbol}: {str(e)}")
            self.db_conn.rollback()
        
        return stored_count
    
    def store_multiple_symbols_data(self, data_dict: Dict[str, pd.DataFrame], timeframe: str = "daily") -> Dict[str, int]:
        """
        Speichert historische Daten für mehrere Symbole.
        
        Args:
            data_dict (dict): Dictionary mit Symbolen als Keys und DataFrames als Values
            timeframe (str): Zeitrahmen der Daten (daily, hourly, four_hour)
            
        Returns:
            dict: Dictionary mit Symbolen und Anzahl gespeicherter Datensätze
        """
        results = {}
        
        for symbol, data in data_dict.items():
            stored_count = self.store_historical_data(symbol, data, timeframe)
            results[symbol] = stored_count
        
        logger.info(f"Historische Daten für {len(results)} Symbole gespeichert")
        return results
    
    def get_stored_data_info(self) -> Dict[str, Dict[str, int]]:
        """
        Ruft Informationen über gespeicherte historische Daten ab.
        
        Returns:
            dict: Informationen über gespeicherte Daten
        """
        try:
            cursor = self.db_conn.cursor()
            
            # Hole Informationen über alle Symbole und Zeitrahmen
            cursor.execute("""
                SELECT symbol, timeframe, COUNT(*) as count, 
                       MIN(datetime) as first_date, MAX(datetime) as last_date
                FROM historical_price_data
                GROUP BY symbol, timeframe
                ORDER BY symbol, timeframe
            """)
            
            rows = cursor.fetchall()
            info = {}
            
            for row in rows:
                symbol, timeframe, count, first_date, last_date = row
                if symbol not in info:
                    info[symbol] = {}
                info[symbol][timeframe] = {
                    "count": count,
                    "first_date": first_date,
                    "last_date": last_date
                }
            
            logger.info("Informationen über gespeicherte historische Daten abgerufen")
            return info
            
        except Exception as e:
            logger.error(f"Fehler beim Abrufen der Dateninformationen: {str(e)}")
            return {}

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()