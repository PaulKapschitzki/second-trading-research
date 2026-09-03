"""
Hauptskript für die regelmäßige Aktualisierung historischer Daten
"""

import sys
import os
from datetime import datetime

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_acquisition.historical_fetcher import HistoricalDataFetcher
from src.data_acquisition.historical_storage import HistoricalDataStorage
from src.data_acquisition.historical_validator import HistoricalDataValidator
from src.data_acquisition.data_quality_reporter import DataQualityReporter
from src.data_acquisition.historical_updater import HistoricalDataUpdater
from src.data_acquisition.database import initialize_database
from src.utils.enhanced_notification_system import NotificationSystem

def main():
    """
    Hauptfunktion für die Datenaktualisierung.
    """
    print("Starte regelmäßige Datenaktualisierung...")
    
    try:
        # Initialisiere die Datenbank
        db_conn = initialize_database("./data/trading_data.db")
        
        # Initialisiere die Komponenten
        data_fetcher = HistoricalDataFetcher()
        data_storage = HistoricalDataStorage(db_conn)
        data_validator = HistoricalDataValidator()
        quality_reporter = DataQualityReporter()
        
        # Initialisiere den Updater
        updater = HistoricalDataUpdater(data_fetcher, data_storage, data_validator, quality_reporter)
        
        # Definiere die zu aktualisierenden Symbole
        symbols = ["SPY", "QQQ", "^GDAXI", "AUDCAD=X", "NZDCAD=X", "GBPJPY=X"]
        
        # Definiere die Zeitrahmen
        timeframes = ["daily", "hourly"]
        
        print(f"Aktualisiere Daten für {len(symbols)} Symbole: {', '.join(symbols)}")
        print(f"Zeitrahmen: {', '.join(timeframes)}")
        
        # Führe die Aktualisierung durch
        update_results = updater.update_historical_data(symbols, timeframes)
        
        # Generiere den Bericht
        update_report = updater.generate_update_report(update_results)
        print("\nAktualisierungsbericht:")
        print("=" * 50)
        print(update_report)
        
        # Speichere die Ergebnisse
        report_filepath = updater.save_update_results(update_results)
        print(f"\nErgebnisse gespeichert: {report_filepath}")
        
        # Sende Benachrichtigung
        try:
            notifier = NotificationSystem()
            success = notifier.send_text_message(update_report)
            if success:
                print("Benachrichtigung erfolgreich gesendet")
            else:
                print("Fehler beim Senden der Benachrichtigung")
        except Exception as e:
            print(f"Fehler beim Senden der Benachrichtigung: {str(e)}")
        
        # Schließe die Datenbankverbindung
        db_conn.close()
        
        print("\nDatenaktualisierung abgeschlossen")
        
    except Exception as e:
        print(f"Fehler bei der Datenaktualisierung: {str(e)}")
        
        # Sende Fehlerbenachrichtigung
        try:
            notifier = NotificationSystem()
            notifier.send_text_message(f"*FEHLER* bei der historischen Datenaktualisierung: {str(e)}")
        except:
            pass
        
        sys.exit(1)

if __name__ == "__main__":
    main()