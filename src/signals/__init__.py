"""
Signalerkennung für die Swing-Trading-Infrastruktur
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SignalGenerator:
    """
    Hauptklasse für die Signalerkennung in der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self, data_acquisition_system):
        """
        Initialisiert den Signalgenerator.
        
        Args:
            data_acquisition_system: Instanz des DataAcquisitionSystem
        """
        self.data_system = data_acquisition_system
        logger.info("Signalgenerator initialisiert")
    
    def detect_three_days_down(self, symbols: List[str], days_back: int = 10) -> List[Dict[str, Any]]:
        """
        Erkennt 3 aufeinanderfolgende Down Days (roten Kerzen) in Index-/ETF-Symbolen.
        
        Args:
            symbols (list): Liste von Symbolen
            days_back (int): Anzahl der Tage zurückblicken
            
        Returns:
            list: Liste von Signalen
        """
        signals = []
        
        for symbol in symbols:
            try:
                # Hole historische Daten
                end_date = datetime.now()
                start_date = end_date - timedelta(days=days_back)
                
                data = self.data_system.get_stored_data(
                    symbol, 
                    start_date=start_date.strftime('%Y-%m-%d'),
                    end_date=end_date.strftime('%Y-%m-%d')
                )
                
                if len(data) < 3:
                    logger.debug(f"Nicht genügend Daten für {symbol}")
                    continue
                
                # Prüfe auf 3 aufeinanderfolgende Down Days
                for i in range(len(data) - 2):
                    day1 = data[i]
                    day2 = data[i+1]
                    day3 = data[i+2]
                    
                    # Prüfe ob alle drei Tage Down Days sind (Close < Open)
                    if (float(day1[6]) < float(day1[3]) and  # Close < Open für Tag 1
                        float(day2[6]) < float(day2[3]) and  # Close < Open für Tag 2
                        float(day3[6]) < float(day3[3])):   # Close < Open für Tag 3
                    
                        # Prüfe ob die Tage aufeinanderfolgen
                        date1 = datetime.strptime(str(day1[2]), '%Y-%m-%d')
                        date2 = datetime.strptime(str(day2[2]), '%Y-%m-%d')
                        date3 = datetime.strptime(str(day3[2]), '%Y-%m-%d')
                        
                        if (date2 - date1).days == 1 and (date3 - date2).days == 1:
                            signal = {
                                'symbol': symbol,
                                'signal_type': 'three_days_down',
                                'date': date3.strftime('%Y-%m-%d'),
                                'confidence': 'high',
                                'details': {
                                    'day1': {'date': date1.strftime('%Y-%m-%d'), 'open': day1[1], 'close': day1[4]},
                                    'day2': {'date': date2.strftime('%Y-%m-%d'), 'open': day2[1], 'close': day2[4]},
                                    'day3': {'date': date3.strftime('%Y-%m-%d'), 'open': day3[1], 'close': day3[4]}
                                }
                            }
                            signals.append(signal)
                            logger.info(f"3 Days Down Signal gefunden für {symbol}")
                            
            except Exception as e:
                logger.error(f"Fehler bei der Signalerkennung für {symbol}: {str(e)}")
        
        return signals
    
    def generate_signals(self, symbols: List[str]) -> List[Dict[str, Any]]:
        """
        Generiert alle verfügbaren Signale für die angegebenen Symbole.
        
        Args:
            symbols (list): Liste von Symbolen
            
        Returns:
            list: Liste von Signalen
        """
        all_signals = []
        
        # 3 Days Down Strategie
        three_days_signals = self.detect_three_days_down(symbols)
        all_signals.extend(three_days_signals)
        
        logger.info(f"Insgesamt {len(all_signals)} Signale generiert")
        return all_signals

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()