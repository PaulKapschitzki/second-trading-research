"""
Startskript für das Datenqualitäts-Dashboard
"""

import sys
import os
from datetime import datetime

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_acquisition.data_quality_dashboard import DataQualityDashboard

def main():
    """
    Hauptfunktion zum Starten des Datenqualitäts-Dashboards.
    """
    print("Starte Datenqualitäts-Dashboard...")
    
    try:
        # Initialisiere das Dashboard
        dashboard = DataQualityDashboard(log_directory="/var/log")
        print("Datenqualitäts-Dashboard initialisiert")
        
        # Starte das Dashboard
        print("Datenqualitäts-Dashboard gestartet - Verfügbar unter http://localhost:5001")
        print("Drücken Sie Ctrl+C zum Beenden")
        
        # Starte den Web-Server
        dashboard.run(host='localhost', port=5001, debug=False)
        
    except KeyboardInterrupt:
        print("\nDatenqualitäts-Dashboard wird beendet...")
        sys.exit(0)
    except Exception as e:
        print(f"Fehler beim Starten des Datenqualitäts-Dashboards: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()