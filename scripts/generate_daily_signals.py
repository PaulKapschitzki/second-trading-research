"""
Signalgenerierung für die Swing-Trading-Infrastruktur
"""

import sys
import os
from datetime import datetime
import logging

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_acquisition import DataAcquisitionSystem
from src.signals import SignalGenerator
from src.utils.enhanced_notification_system import NotificationSystem

def main():
    """
    Hauptfunktion für die tägliche Signalgenerierung.
    """
    # Logger konfigurieren
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('/var/log/trading-signals.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    logger = logging.getLogger(__name__)
    
    logger.info("Starte tägliche Signalgenerierung...")
    
    try:
        # Initialisiere das Datenbeschaffungssystem
        data_system = DataAcquisitionSystem()
        logger.info("Datenbeschaffungssystem initialisiert")
        
        # Aktualisiere die Daten für die wichtigsten Symbole
        symbols = ["SPY", "QQQ"]
        logger.info("Aktualisiere Daten für Symbole...")
        data_system.update_data(symbols, days=5)
        logger.info("Datenaktualisierung abgeschlossen")
        
        # Initialisiere den Signalgenerator
        signal_generator = SignalGenerator(data_system)
        logger.info("Signalgenerator initialisiert")
        
        # Generiere Signale
        logger.info("Generiere Signale...")
        signals = signal_generator.generate_signals(symbols)
        logger.info(f"Signalgenerierung abgeschlossen. {len(signals)} Signale gefunden.")
        
        if signals:
            # Sende Benachrichtigungen
            notifier = NotificationSystem()
            
            for signal in signals:
                message = f"*3 Days Down Signal*\n\n"
                message += f"Symbol: {signal['symbol']}\n"
                message += f"Datum: {signal['date']}\n"
                message += f"Typ: {signal['signal_type']}\n"
                message += f"Konfidenz: {signal['confidence']}\n\n"
                message += "Details:\n"
                for day, details in signal['details'].items():
                    message += f"  {day}: Open={details['open']:.2f}, Close={details['close']:.2f}\n"
                
                logger.info(f"Sende Benachrichtigung für Signal {signal['symbol']}")
                notifier.send_text_message(message)
        else:
            logger.info("Keine Signale gefunden.")
            
    except Exception as e:
        logger.error(f"Fehler bei der Signalgenerierung: {str(e)}", exc_info=True)
        # Sende Fehlerbenachrichtigung
        try:
            notifier = NotificationSystem()
            notifier.send_text_message(f"*FEHLER* bei der Signalgenerierung: {str(e)}")
        except:
            pass
        
    finally:
        # Schließe das Datenbeschaffungssystem
        try:
            data_system.close()
            logger.info("Datenbeschaffungssystem geschlossen")
        except:
            pass
        
        logger.info("Tägliche Signalgenerierung beendet")

if __name__ == "__main__":
    main()