"""
Hauptmodul für das Dashboard der Swing-Trading-Infrastruktur
"""

import sys
import os
from typing import Dict, Any

# Füge das src-Verzeichnis zum Python-Pfad hinzu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dashboard.performance import PerformanceDashboard

class DashboardSystem:
    """
    Hauptklasse für das Dashboard-System der Swing-Trading-Infrastruktur.
    """
    
    def __init__(self, dashboard_directory: str = "./dashboards", reports_directory: str = "./reports"):
        """
        Initialisiert das Dashboard-System.
        
        Args:
            dashboard_directory (str): Verzeichnis für Dashboard-Dateien
            reports_directory (str): Verzeichnis mit den Berichten
        """
        self.performance_dashboard = PerformanceDashboard(dashboard_directory)
        self.reports_directory = reports_directory
        print("Dashboard-System initialisiert")
    
    def generate_sample_dashboard(self):
        """
        Generiert ein Beispiel-Dashboard zur Verifikation.
        """
        print("Generiere Beispiel-Dashboard...")
        
        # Lade Performance-Daten
        performance_data = self.performance_dashboard.load_performance_data(self.reports_directory)
        
        # Berechne KPIs
        kpis = self.performance_dashboard.calculate_kpis(performance_data)
        
        # Generiere HTML-Dashboard
        html_dashboard = self.performance_dashboard.generate_html_dashboard(performance_data, kpis)
        
        # Speichere Dashboard
        dashboard_path = self.performance_dashboard.save_dashboard(html_dashboard, "sample_dashboard.html")
        
        print(f"Beispiel-Dashboard generiert und gespeichert: {dashboard_path}")
        return dashboard_path

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()