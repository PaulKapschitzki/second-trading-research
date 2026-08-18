"""
Hauptmodul für die Datenbeschaffung der Swing-Trading-Infrastruktur
"""

import os
import sys
import logging
from datetime import datetime, timedelta

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from data_acquisition.database import initialize_database, insert_price_data, get_price_data
from data_acquisition.yahoo_finance import fetch_historical_data, fetch_multiple_symbols, fetch_real_time_data

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataAcquisitionSystem:
    """
    Hauptklasse für die Datenbeschaffungsschicht der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self, db_path="./data/trading_data.db"):
        """
        Initialisiert das Datenbeschaffungssystem.
        
        Args:
            db_path (str): Pfad zur SQLite-Datenbank
        """
        self.db_path = db_path
        self.db_conn = initialize_database(db_path)
        logger.info("Datenbeschaffungssystem initialisiert")
    
    def fetch_and_store_historical_data(self, symbols, period="1y", interval="1d"):
        """
        Ruft historische Daten ab und speichert sie in der Datenbank.
        
        Args:
            symbols (list): Liste von Symbolen
            period (str): Zeitraum für die Daten
            interval (str): Intervall der Daten
        """
        logger.info(f"Abrufen und Speichern historischer Daten für {len(symbols)} Symbole...")
        
        data_dict = fetch_multiple_symbols(symbols, period, interval)
        
        for symbol, data in data_dict.items():
            if data is not None and not data.empty:
                self._store_symbol_data(symbol, data)
                logger.info(f"{symbol}: {len(data)} Datenpunkte gespeichert")
            else:
                logger.warning(f"Keine Daten für {symbol} verfügbar")
    
    def _store_symbol_data(self, symbol, data):
        """
        Speichert Daten für ein einzelnes Symbol in der Datenbank.
        
        Args:
            symbol (str): Symbol des Wertpapiers
            data (pandas.DataFrame): DataFrame mit den Daten
        """
        for index, row in data.iterrows():
            # Konvertiere das Datum in einen String
            date_str = index.strftime('%Y-%m-%d')
            
            # Extrahiere die benötigten Daten
            open_price = row['Open']
            high = row['High']
            low = row['Low']
            close = row['Close']
            volume = row['Volume']
            adjusted_close = row.get('Adj Close', None)
            
            # Speichere die Daten in der Datenbank
            insert_price_data(
                self.db_conn, symbol, date_str, open_price, high, low, 
                close, volume, adjusted_close
            )
    
    def fetch_and_store_real_time_data(self, symbols):
        """
        Ruft Echtzeit-Daten ab und speichert sie (wenn relevant).
        
        Args:
            symbols (list): Liste von Symbolen
        """
        logger.info(f"Abrufen von Echtzeit-Daten für {len(symbols)} Symbole...")
        
        for symbol in symbols:
            data = fetch_real_time_data(symbol)
            if data:
                logger.info(f"Echtzeit-Daten für {symbol}: Preis={data['price']}")
                # Hier könnte man die Daten in einer separaten Tabelle speichern
                # Für jetzt loggen wir sie nur
            else:
                logger.warning(f"Konnte keine Echtzeit-Daten für {symbol} abrufen")
    
    def get_stored_data(self, symbol, start_date=None, end_date=None):
        """
        Ruft gespeicherte Daten aus der Datenbank ab.
        
        Args:
            symbol (str): Symbol des Wertpapiers
            start_date (str, optional): Startdatum im Format 'YYYY-MM-DD'
            end_date (str, optional): Enddatum im Format 'YYYY-MM-DD'
            
        Returns:
            list: Liste von Tupeln mit den Daten
        """
        return get_price_data(self.db_conn, symbol, start_date, end_date)
    
    def update_data(self, symbols, days=30):
        """
        Aktualisiert die Daten für die angegebenen Symbole.
        
        Args:
            symbols (list): Liste von Symbolen
            days (int): Anzahl der Tage, für die Daten abgerufen werden sollen
        """
        logger.info(f"Aktualisieren der Daten für {len(symbols)} Symbole...")
        
        # Berechne das Startdatum
        start_date = datetime.now() - timedelta(days=days)
        period = f"{days}d"
        
        # Abrufen und Speichern der Daten
        self.fetch_and_store_historical_data(symbols, period=period, interval="1d")
        
        logger.info("Datenaktualisierung abgeschlossen")
    
    def close(self):
        """
        Schließt die Datenbankverbindung.
        """
        if self.db_conn:
            self.db_conn.close()
            logger.info("Datenbankverbindung geschlossen")

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Initialisiere das System
    data_system = DataAcquisitionSystem()
    
    # Beispiel-Symbole aus der Three Days Down Strategie
    symbols = ["SPY", "QQQ", "US500"]
    
    try:
        # Abrufen und Speichern historischer Daten
        data_system.fetch_and_store_historical_data(symbols, period="1mo", interval="1d")
        
        # Abrufen von Echtzeit-Daten
        data_system.fetch_and_store_real_time_data(symbols)
        
        # Beispiel für das Abrufen gespeicherter Daten
        spy_data = data_system.get_stored_data("SPY")
        logger.info(f"SPY Datenpunkte in der Datenbank: {len(spy_data)}")
        
        if spy_data:
            # Zeige die neuesten Datenpunkte
            for row in spy_data[-3:]:  # Die letzten 3 Datenpunkte
                print(f"  {row}")
        
    except Exception as e:
        logger.error(f"Fehler im Hauptprogramm: {str(e)}")
    
    finally:
        # Schließe das System
        data_system.close()

if __name__ == "__main__":
    main()