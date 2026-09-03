"""
Regelmäßige Updates der historischen Daten mit automatischem Datenqualitäts-Reporting
"""

import logging
import pandas as pd
from typing import Dict, List
from datetime import datetime
import json
import os

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HistoricalDataUpdater:
    """
    Klasse zur regelmäßigen Aktualisierung historischer Daten mit automatischem Datenqualitäts-Reporting.
    """
    
    def __init__(self, data_fetcher, data_storage, data_validator, quality_reporter):
        """
        Initialisiert den HistoricalDataUpdater.
        
        Args:
            data_fetcher: HistoricalDataFetcher-Instanz
            data_storage: HistoricalDataStorage-Instanz
            data_validator: HistoricalDataValidator-Instanz
            quality_reporter: DataQualityReporter-Instanz
        """
        self.data_fetcher = data_fetcher
        self.data_storage = data_storage
        self.data_validator = data_validator
        self.quality_reporter = quality_reporter
        logger.info("HistoricalDataUpdater initialisiert")
    
    def update_historical_data(self, symbols: List[str], timeframes: List[str] = ["daily"]) -> Dict[str, any]:
        """
        Aktualisiert historische Daten für die angegebenen Symbole und Zeitrahmen.
        
        Args:
            symbols (list): Liste von Symbolen
            timeframes (list): Liste von Zeitrahmen (Standard: ["daily"])
            
        Returns:
            dict: Aktualisierungsergebnis
        """
        try:
            update_results = {
                "update_date": datetime.now().isoformat(),
                "symbols": symbols,
                "timeframes": timeframes,
                "fetch_results": {},
                "validation_results": [],
                "storage_results": {},
                "quality_reports": []
            }
            
            # Daten für jedes Zeitfenster abrufen
            for timeframe in timeframes:
                logger.info(f"Aktualisiere Daten für Zeitfenster: {timeframe}")
                
                # Abrufen der Daten (letzte 30 Tage für tägliche, letzte 7 Tage für stündliche Daten)
                period = "30d" if timeframe == "daily" else "7d"
                fetched_data = self.data_fetcher.fetch_daily_data(symbols, period) if timeframe == "daily" else \
                              self.data_fetcher.fetch_hourly_data(symbols, period)
                
                update_results["fetch_results"][timeframe] = {
                    "symbols_fetched": list(fetched_data.keys()),
                    "fetch_time": datetime.now().isoformat()
                }
                
                # Verarbeite die abgerufenen Daten
                for symbol, data in fetched_data.items():
                    if not data.empty:
                        # Validiere die Daten
                        validation_result = self.data_validator.validate_data_integrity(data, symbol)
                        update_results["validation_results"].append(validation_result)
                        
                        # Bereinige die Daten falls nötig
                        if not validation_result.get("valid", True):
                            logger.info(f"Bereinige Daten für {symbol}")
                            data, repair_report = self.data_validator.clean_and_repair_data(data, symbol)
                            logger.info(f"Datenbereinigung abgeschlossen: {repair_report['actions_taken']}")
                        
                        # Speichere die Daten
                        stored_count = self.data_storage.store_historical_data(symbol, data, timeframe)
                        update_results["storage_results"][f"{symbol}_{timeframe}"] = stored_count
                        
                        # Erstelle einen detaillierten Qualitätsbericht
                        quality_report = self.quality_reporter.generate_detailed_symbol_report(
                            symbol, validation_result, stored_count)
                        update_results["quality_reports"].append(quality_report)
            
            logger.info(f"Datenaktualisierung abgeschlossen für {len(symbols)} Symbole")
            return update_results
            
        except Exception as e:
            logger.error(f"Fehler bei der Datenaktualisierung: {str(e)}")
            return {
                "error": f"Fehler bei der Datenaktualisierung: {str(e)}",
                "update_date": datetime.now().isoformat()
            }
    
    def generate_update_report(self, update_results: Dict[str, any]) -> str:
        """
        Generiert einen formatierten Bericht über die Datenaktualisierung.
        
        Args:
            update_results (dict): Ergebnisse der Datenaktualisierung
            
        Returns:
            str: Formatierter Bericht
        """
        try:
            if "error" in update_results:
                return f"*Datenaktualisierung FEHLER*\n\n{update_results['error']}"
            
            # Erstelle einen Gesamtqualitätsbericht
            quality_report = self.quality_reporter.generate_quality_report(
                update_results["validation_results"], 
                {k: v for k, v in update_results["storage_results"].items() if "_" in k}
            )
            
            # Generiere Telegram-Zusammenfassung
            telegram_summary = self.quality_reporter.generate_telegram_summary(quality_report)
            
            # Ergänze um Aktualisierungsinformationen
            update_info = f"*Datenaktualisierung abgeschlossen*\n\n"
            update_info += f"*Datum:* {update_results['update_date'][:19]}\n"
            update_info += f"*Symbole:* {', '.join(update_results['symbols'])}\n"
            update_info += f"*Zeitrahmen:* {', '.join(update_results['timeframes'])}\n\n"
            
            # Kombiniere beide Teile
            full_report = update_info + telegram_summary[telegram_summary.find('\n')+1:]  # Entferne die Überschrift
            
            return full_report
            
        except Exception as e:
            logger.error(f"Fehler bei der Berichtsgenerierung: {str(e)}")
            return f"*Datenaktualisierung*\n\nFehler bei der Berichtsgenerierung: {str(e)}"
    
    def save_update_results(self, update_results: Dict[str, any], directory: str = "./reports") -> str:
        """
        Speichert die Aktualisierungsergebnisse in einer Datei.
        
        Args:
            update_results (dict): Ergebnisse der Datenaktualisierung
            directory (str): Verzeichnis für die Speicherung
            
        Returns:
            str: Pfad zur gespeicherten Datei
        """
        try:
            os.makedirs(directory, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"update_results_{timestamp}.json"
            filepath = os.path.join(directory, filename)
            
            with open(filepath, 'w') as f:
                json.dump(update_results, f, indent=2, default=str)
            
            logger.info(f"Aktualisierungsergebnisse gespeichert: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Fehler beim Speichern der Aktualisierungsergebnisse: {str(e)}")
            raise

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()