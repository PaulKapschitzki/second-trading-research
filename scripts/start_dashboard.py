"""
Startskript für das web-basierte Monitoring-Dashboard
"""

import sys
import os
from datetime import datetime

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_acquisition.data_dashboard import DataMonitoringDashboard
from src.data_acquisition.data_monitoring import DataMonitoringSystem

def main():
    """
    Hauptfunktion zum Starten des Dashboards.
    """
    print("Starte web-basiertes Monitoring-Dashboard...")
    
    try:
        # Initialisiere das Monitoring-System
        monitoring_system = DataMonitoringSystem()
        print("Monitoring-System initialisiert")
        
        # Initialisiere das Dashboard
        dashboard = DataMonitoringDashboard(monitoring_system, log_directory="/var/log")
        print("Dashboard initialisiert")
        
        # Starte das Dashboard
        print("Dashboard gestartet - Verfügbar unter http://localhost:5000")
        print("Drücken Sie Ctrl+C zum Beenden")
        
        # Starte den Web-Server
        dashboard.run(host='localhost', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\nDashboard wird beendet...")
        sys.exit(0)
    except Exception as e:
        print(f"Fehler beim Starten des Dashboards: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()