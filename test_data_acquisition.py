"""
Testskript für die Datenbeschaffungsschicht
"""

import sys
import os

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_acquisition import DataAcquisitionSystem

def test_data_acquisition():
    """
    Testet die Datenbeschaffungsschicht.
    """
    print("=== Test der Datenbeschaffungsschicht ===")
    
    # Initialisiere das System
    data_system = DataAcquisitionSystem("./data/test_trading_data.db")
    
    try:
        # Teste das Abrufen und Speichern historischer Daten
        print("\n1. Teste das Abrufen und Speichern historischer Daten...")
        symbols = ["SPY", "QQQ"]
        data_system.fetch_and_store_historical_data(symbols, period="5d", interval="1d")
        print("   ✓ Historische Daten erfolgreich abgerufen und gespeichert")
        
        # Teste das Abrufen gespeicherter Daten
        print("\n2. Teste das Abrufen gespeicherter Daten...")
        spy_data = data_system.get_stored_data("SPY")
        print(f"   ✓ {len(spy_data)} SPY-Datenpunkte in der Datenbank gefunden")
        
        # Zeige einige Datenpunkte an
        if spy_data:
            print("   Beispiel-Datenpunkte:")
            for row in spy_data[-2:]:  # Die letzten 2 Datenpunkte
                print(f"     {row}")
        
        # Teste die Datenaktualisierung
        print("\n3. Teste die Datenaktualisierung...")
        data_system.update_data(symbols, days=7)
        print("   ✓ Datenaktualisierung erfolgreich")
        
        print("\n=== Alle Tests erfolgreich abgeschlossen ===")
        
    except Exception as e:
        print(f"\n✗ Fehler während der Tests: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Schließe das System
        data_system.close()
        print("\nDatenbankverbindung geschlossen.")

if __name__ == "__main__":
    test_data_acquisition()