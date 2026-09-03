"""
Web-basiertes Monitoring-Dashboard für die Historische Datenbeschaffung
"""

import logging
from datetime import datetime
import json
import os
from typing import Dict, List
from flask import Flask, render_template, jsonify, request

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataMonitoringDashboard:
    """
    Klasse für das web-basierte Monitoring-Dashboard der historischen Datenbeschaffung.
    """
    
    def __init__(self, monitoring_system, log_directory: str = "/var/log"):
        """
        Initialisiert das DataMonitoringDashboard.
        
        Args:
            monitoring_system: DataMonitoringSystem-Instanz
            log_directory (str): Verzeichnis für Log-Dateien
        """
        self.monitoring_system = monitoring_system
        self.log_directory = log_directory
        self.app = Flask(__name__)
        self._setup_routes()
        logger.info("DataMonitoringDashboard initialisiert")
    
    def _setup_routes(self):
        """
        Richtet die Web-Routen für das Dashboard ein.
        """
        @self.app.route('/')
        def index():
            return render_template('dashboard.html')
        
        @self.app.route('/api/status')
        def api_status():
            # Holt den aktuellen Systemstatus
            health_check = self.monitoring_system.check_system_health()
            return jsonify(health_check)
        
        @self.app.route('/api/alerts')
        def api_alerts():
            # Holt aktuelle Alerts aus den Log-Dateien
            alerts = self._get_recent_alerts()
            return jsonify(alerts)
        
        @self.app.route('/api/update-history')
        def api_update_history():
            # Holt den Verlauf der Datenaktualisierungen
            history = self._get_update_history()
            return jsonify(history)
        
        @self.app.route('/api/metrics')
        def api_metrics():
            # Holt aktuelle Metriken
            metrics = self._get_current_metrics()
            return jsonify(metrics)
    
    def _get_recent_alerts(self) -> List[Dict]:
        """
        Holt die letzten Alerts aus den Log-Dateien.
        
        Returns:
            list: Liste der letzten Alerts
        """
        try:
            alerts = []
            log_file = os.path.join(self.log_directory, "data_monitoring.log")
            
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    # Lese die letzten 50 Zeilen
                    lines = f.readlines()[-50:]
                    for line in lines:
                        try:
                            # Parse den JSON-Teil der Zeile
                            json_part = line[line.find('{'):] if '{' in line else '{}'
                            alert_data = json.loads(json_part)
                            alerts.append(alert_data)
                        except json.JSONDecodeError:
                            # Überspringe ungültige Zeilen
                            continue
            
            return alerts
        except Exception as e:
            logger.error(f"Fehler beim Lesen der Alerts: {str(e)}")
            return []
    
    def _get_update_history(self) -> List[Dict]:
        """
        Holt den Verlauf der Datenaktualisierungen.
        
        Returns:
            list: Liste der Update-Verläufe
        """
        try:
            history = []
            # In einer echten Implementierung würden wir die Update-Historie aus der Datenbank holen
            # oder aus spezifischen Log-Dateien lesen
            return history
        except Exception as e:
            logger.error(f"Fehler beim Lesen der Update-Historie: {str(e)}")
            return []
    
    def _get_current_metrics(self) -> Dict[str, any]:
        """
        Holt aktuelle Metriken für das Dashboard.
        
        Returns:
            dict: Aktuelle Metriken
        """
        try:
            # In einer echten Implementierung würden wir aktuelle Metriken sammeln
            metrics = {
                "timestamp": datetime.now().isoformat(),
                "active_connections": 0,
                "data_points_processed": 0,
                "successful_updates": 0,
                "failed_updates": 0,
                "validation_errors": 0,
                "system_uptime": "0 days",
                "cpu_usage": 0.0,
                "memory_usage": 0.0,
                "disk_usage": 0.0
            }
            return metrics
        except Exception as e:
            logger.error(f"Fehler beim Sammeln der Metriken: {str(e)}")
            return {
                "error": f"Fehler beim Sammeln der Metriken: {str(e)}"
            }
    
    def run(self, host: str = 'localhost', port: int = 5000, debug: bool = False):
        """
        Startet den Web-Server für das Dashboard.
        
        Args:
            host (str): Host-Adresse (Standard: 'localhost')
            port (int): Port-Nummer (Standard: 5000)
            debug (bool): Debug-Modus (Standard: False)
        """
        try:
            logger.info(f"Starte Monitoring-Dashboard auf http://{host}:{port}")
            self.app.run(host=host, port=port, debug=debug)
        except Exception as e:
            logger.error(f"Fehler beim Starten des Dashboards: {str(e)}")
            raise

# Erstelle ein einfaches HTML-Template für das Dashboard
dashboard_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Swing Trading Data Monitoring Dashboard</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .header { background-color: #2c3e50; color: white; padding: 20px; border-radius: 10px; }
        .container { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-top: 20px; }
        .card { background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .card-title { font-size: 18px; font-weight: bold; margin-bottom: 15px; color: #2c3e50; }
        .status-indicator { display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 10px; }
        .status-ok { background-color: #27ae60; }
        .status-warning { background-color: #f39c12; }
        .status-critical { background-color: #e74c3c; }
        .metric-value { font-size: 24px; font-weight: bold; color: #2c3e50; }
        .alert-list { list-style-type: none; padding: 0; }
        .alert-item { padding: 10px; margin: 5px 0; border-radius: 5px; }
        .alert-critical { background-color: #ffeaea; border-left: 4px solid #e74c3c; }
        .alert-warning { background-color: #fef9e7; border-left: 4px solid #f39c12; }
        .refresh-button { background-color: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
        .refresh-button:hover { background-color: #2980b9; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Swing Trading Data Monitoring Dashboard</h1>
        <p>Echtzeit-Überwachung der historischen Datenbeschaffung</p>
    </div>
    
    <div style="margin: 20px 0;">
        <button class="refresh-button" onclick="refreshData()">Daten aktualisieren</button>
    </div>
    
    <div class="container">
        <div class="card">
            <div class="card-title">Systemstatus</div>
            <div id="system-status">Lade...</div>
        </div>
        
        <div class="card">
            <div class="card-title">Aktuelle Metriken</div>
            <div id="current-metrics">Lade...</div>
        </div>
        
        <div class="card">
            <div class="card-title">Letzte Alerts</div>
            <div id="recent-alerts">Lade...</div>
        </div>
    </div>
    
    <script>
        // Funktion zum Aktualisieren aller Daten
        function refreshData() {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    updateSystemStatus(data);
                })
                .catch(error => {
                    console.error('Fehler beim Abrufen des Systemstatus:', error);
                });
            
            fetch('/api/metrics')
                .then(response => response.json())
                .then(data => {
                    updateMetrics(data);
                })
                .catch(error => {
                    console.error('Fehler beim Abrufen der Metriken:', error);
                });
            
            fetch('/api/alerts')
                .then(response => response.json())
                .then(data => {
                    updateAlerts(data);
                })
                .catch(error => {
                    console.error('Fehler beim Abrufen der Alerts:', error);
                });
        }
        
        // Funktion zum Aktualisieren des Systemstatus
        function updateSystemStatus(data) {
            const statusDiv = document.getElementById('system-status');
            if (data.error) {
                statusDiv.innerHTML = `<span class="status-indicator status-critical"></span> Fehler: ${data.error}`;
                return;
            }
            
            let statusHtml = '';
            statusHtml += `<div><span class="status-indicator ${data.overall_status === 'ok' ? 'status-ok' : data.overall_status === 'warning' ? 'status-warning' : 'status-critical'}"></span>`;
            statusHtml += `Gesamtstatus: ${data.overall_status.toUpperCase()}</div>`;
            statusHtml += `<div>Prüfzeitpunkt: ${data.check_timestamp}</div>`;
            
            if (data.critical_issues && data.critical_issues.length > 0) {
                statusHtml += `<div>Kritische Probleme: ${data.critical_issues.join(', ')}</div>`;
            }
            
            statusDiv.innerHTML = statusHtml;
        }
        
        // Funktion zum Aktualisieren der Metriken
        function updateMetrics(data) {
            const metricsDiv = document.getElementById('current-metrics');
            if (data.error) {
                metricsDiv.innerHTML = `Fehler: ${data.error}`;
                return;
            }
            
            let metricsHtml = '';
            metricsHtml += `<div>Datapunkte verarbeitet: ${data.data_points_processed || 0}</div>`;
            metricsHtml += `<div>Erfolgreiche Updates: ${data.successful_updates || 0}</div>`;
            metricsHtml += `<div>Fehlgeschlagene Updates: ${data.failed_updates || 0}</div>`;
            metricsHtml += `<div>Validierungsfehler: ${data.validation_errors || 0}</div>`;
            metricsHtml += `<div>CPU-Auslastung: ${(data.cpu_usage || 0).toFixed(2)}%</div>`;
            metricsHtml += `<div>Speicherauslastung: ${(data.memory_usage || 0).toFixed(2)}%</div>`;
            
            metricsDiv.innerHTML = metricsHtml;
        }
        
        // Funktion zum Aktualisieren der Alerts
        function updateAlerts(data) {
            const alertsDiv = document.getElementById('recent-alerts');
            if (!data || data.length === 0) {
                alertsDiv.innerHTML = 'Keine Alerts';
                return;
            }
            
            let alertsHtml = '<ul class="alert-list">';
            // Zeige die letzten 5 Alerts
            const recentAlerts = data.slice(0, 5);
            recentAlerts.forEach(alert => {
                const severityClass = alert.severity === 'critical' ? 'alert-critical' : 
                                    alert.severity === 'warning' ? 'alert-warning' : '';
                alertsHtml += `<li class="alert-item ${severityClass}">`;
                alertsHtml += `${alert.message || 'Unbekannter Alert'}`;
                alertsHtml += `</li>`;
            });
            alertsHtml += '</ul>';
            
            alertsDiv.innerHTML = alertsHtml;
        }
        
        // Initial laden der Daten
        document.addEventListener('DOMContentLoaded', function() {
            refreshData();
            // Automatische Aktualisierung alle 30 Sekunden
            setInterval(refreshData, 30000);
        });
    </script>
</body>
</html>
"""

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()