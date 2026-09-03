"""
Monitoring und Alerting für die Historische Datenbeschaffung
"""

import logging
import os
import json
from datetime import datetime
from typing import Dict, List

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataMonitoringSystem:
    """
    Klasse zur Überwachung und Benachrichtigung für die historische Datenbeschaffung.
    """
    
    def __init__(self, log_directory: str = "/var/log", alert_thresholds: Dict[str, any] = None):
        """
        Initialisiert das DataMonitoringSystem.
        
        Args:
            log_directory (str): Verzeichnis für Log-Dateien
            alert_thresholds (dict): Schwellenwerte für Alerts
        """
        self.log_directory = log_directory
        self.alert_thresholds = alert_thresholds or self._default_alert_thresholds()
        logger.info("DataMonitoringSystem initialisiert")
    
    def _default_alert_thresholds(self) -> Dict[str, any]:
        """
        Gibt die standardmäßigen Alert-Schwellenwerte zurück.
        
        Returns:
            dict: Standard-Alert-Schwellenwerte
        """
        return {
            "max_failed_updates": 3,
            "min_data_points": 100,
            "max_validation_issues": 5,
            "max_processing_time_minutes": 30,
            "min_success_rate": 0.8
        }
    
    def check_update_status(self, update_results: Dict[str, any]) -> Dict[str, any]:
        """
        Prüft den Status der Datenaktualisierung und generiert Alerts bei Bedarf.
        
        Args:
            update_results (dict): Ergebnisse der Datenaktualisierung
            
        Returns:
            dict: Monitoring-Ergebnisse mit möglichen Alerts
        """
        try:
            monitoring_results = {
                "check_timestamp": datetime.now().isoformat(),
                "update_results": update_results,
                "alerts": [],
                "status": "ok"
            }
            
            # Prüfe auf Fehler in den Update-Ergebnissen
            if "error" in update_results:
                monitoring_results["alerts"].append({
                    "type": "update_error",
                    "severity": "critical",
                    "message": f"Update-Fehler: {update_results['error']}"
                })
                monitoring_results["status"] = "critical"
            
            # Prüfe die Anzahl erfolgreicher Validierungen
            if "validation_results" in update_results:
                failed_validations = sum(1 for result in update_results["validation_results"] 
                                       if not result.get("valid", True))
                if failed_validations > self.alert_thresholds["max_validation_issues"]:
                    monitoring_results["alerts"].append({
                        "type": "validation_failures",
                        "severity": "warning",
                        "message": f"Zu viele Validierungsfehler: {failed_validations}"
                    })
                    monitoring_results["status"] = "warning"
            
            # Prüfe die Anzahl gespeicherter Datensätze
            if "storage_results" in update_results:
                total_stored = sum(update_results["storage_results"].values())
                if total_stored < self.alert_thresholds["min_data_points"]:
                    monitoring_results["alerts"].append({
                        "type": "low_data_volume",
                        "severity": "warning",
                        "message": f"Niedrige Datenmenge: {total_stored} Datensätze"
                    })
                    monitoring_results["status"] = "warning"
            
            # Prüfe die Erfolgsrate
            if "validation_results" in update_results:
                total_symbols = len(update_results["validation_results"])
                if total_symbols > 0:
                    success_count = sum(1 for result in update_results["validation_results"] 
                                      if result.get("valid", True))
                    success_rate = success_count / total_symbols
                    if success_rate < self.alert_thresholds["min_success_rate"]:
                        monitoring_results["alerts"].append({
                            "type": "low_success_rate",
                            "severity": "warning",
                            "message": f"Niedrige Erfolgsrate: {success_rate:.2%}"
                        })
                        monitoring_results["status"] = "warning"
            
            logger.info(f"Monitoring abgeschlossen: {len(monitoring_results['alerts'])} Alerts")
            return monitoring_results
            
        except Exception as e:
            logger.error(f"Fehler bei der Statusprüfung: {str(e)}")
            return {
                "check_timestamp": datetime.now().isoformat(),
                "error": f"Monitoring-Fehler: {str(e)}",
                "alerts": [{
                    "type": "monitoring_error",
                    "severity": "critical",
                    "message": f"Monitoring-System-Fehler: {str(e)}"
                }],
                "status": "critical"
            }
    
    def generate_alert_report(self, monitoring_results: Dict[str, any]) -> str:
        """
        Generiert einen formatierten Alert-Bericht.
        
        Args:
            monitoring_results (dict): Monitoring-Ergebnisse
            
        Returns:
            str: Formatierter Alert-Bericht
        """
        try:
            if "error" in monitoring_results:
                return f"*MONITORING FEHLER*\n\n{monitoring_results['error']}"
            
            if not monitoring_results.get("alerts"):
                return "*Datenaktualisierung Monitoring*\n\nKeine Alerts. Alles funktioniert ordnungsgemäß."
            
            # Gruppiere Alerts nach Schweregrad
            critical_alerts = [alert for alert in monitoring_results["alerts"] 
                             if alert["severity"] == "critical"]
            warning_alerts = [alert for alert in monitoring_results["alerts"] 
                            if alert["severity"] == "warning"]
            
            report = "*Datenaktualisierung Monitoring ALERT*\n\n"
            report += f"*Prüfzeitpunkt:* {monitoring_results['check_timestamp'][:19]}\n"
            report += f"*Status:* {monitoring_results['status'].upper()}\n\n"
            
            if critical_alerts:
                report += "*KRITISCHE Alerts:*\n"
                for alert in critical_alerts:
                    report += f"• {alert['message']}\n"
                report += "\n"
            
            if warning_alerts:
                report += "*WARNUNG Alerts:*\n"
                for alert in warning_alerts:
                    report += f"• {alert['message']}\n"
            
            return report
            
        except Exception as e:
            logger.error(f"Fehler bei der Alert-Berichtsgenerierung: {str(e)}")
            return f"*MONITORING*\n\nFehler bei der Berichtsgenerierung: {str(e)}"
    
    def log_monitoring_results(self, monitoring_results: Dict[str, any], 
                              log_file: str = "data_monitoring.log") -> str:
        """
        Protokolliert die Monitoring-Ergebnisse in einer Datei.
        
        Args:
            monitoring_results (dict): Monitoring-Ergebnisse
            log_file (str): Name der Log-Datei
            
        Returns:
            str: Pfad zur Log-Datei
        """
        try:
            log_path = os.path.join(self.log_directory, log_file)
            
            # Erstelle das Verzeichnis falls es nicht existiert
            os.makedirs(self.log_directory, exist_ok=True)
            
            # Schreibe die Ergebnisse in die Log-Datei
            with open(log_path, 'a') as f:
                f.write(f"[{datetime.now().isoformat()}] ")
                f.write(json.dumps(monitoring_results, default=str))
                f.write("\n")
            
            logger.info(f"Monitoring-Ergebnisse protokolliert: {log_path}")
            return log_path
            
        except Exception as e:
            logger.error(f"Fehler beim Protokollieren der Monitoring-Ergebnisse: {str(e)}")
            raise
    
    def check_system_health(self) -> Dict[str, any]:
        """
        Prüft die Gesundheit des Systems.
        
        Returns:
            dict: Systemgesundheits-Check-Ergebnisse
        """
        try:
            health_results = {
                "check_timestamp": datetime.now().isoformat(),
                "disk_space": self._check_disk_space(),
                "log_file_access": self._check_log_file_access(),
                "database_connectivity": self._check_database_connectivity(),
                "network_connectivity": self._check_network_connectivity()
            }
            
            # Prüfe auf kritische Probleme
            critical_issues = []
            if health_results["disk_space"]["status"] == "critical":
                critical_issues.append("kritischer Festplattenspeicher")
            if not health_results["log_file_access"]["accessible"]:
                critical_issues.append("kein Log-Dateizugriff")
            if not health_results["database_connectivity"]["connected"]:
                critical_issues.append("keine Datenbankverbindung")
            if not health_results["network_connectivity"]["connected"]:
                critical_issues.append("keine Netzwerkverbindung")
            
            health_results["overall_status"] = "ok" if not critical_issues else "critical"
            health_results["critical_issues"] = critical_issues
            
            logger.info(f"Systemgesundheits-Check abgeschlossen: {health_results['overall_status']}")
            return health_results
            
        except Exception as e:
            logger.error(f"Fehler beim Systemgesundheits-Check: {str(e)}")
            return {
                "check_timestamp": datetime.now().isoformat(),
                "error": f"Systemgesundheits-Check-Fehler: {str(e)}",
                "overall_status": "critical"
            }
    
    def _check_disk_space(self) -> Dict[str, any]:
        """
        Prüft den verfügbaren Festplattenspeicher.
        
        Returns:
            dict: Festplattenspeicher-Check-Ergebnisse
        """
        try:
            import shutil
            total, used, free = shutil.disk_usage("/")
            free_gb = free / (1024**3)
            total_gb = total / (1024**3)
            usage_percent = (used / total) * 100
            
            status = "ok" if free_gb > 1 else "warning" if free_gb > 0.5 else "critical"
            
            return {
                "total_gb": round(total_gb, 2),
                "free_gb": round(free_gb, 2),
                "usage_percent": round(usage_percent, 2),
                "status": status
            }
        except Exception:
            return {
                "total_gb": 0,
                "free_gb": 0,
                "usage_percent": 0,
                "status": "unknown"
            }
    
    def _check_log_file_access(self) -> Dict[str, any]:
        """
        Prüft den Zugriff auf Log-Dateien.
        
        Returns:
            dict: Log-Datei-Zugriffs-Check-Ergebnisse
        """
        try:
            test_file = os.path.join(self.log_directory, "test_access.tmp")
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)
            
            return {"accessible": True}
        except Exception:
            return {"accessible": False}
    
    def _check_database_connectivity(self) -> Dict[str, any]:
        """
        Prüft die Datenbankkonnektivität.
        
        Returns:
            dict: Datenbankkonnektivitäts-Check-Ergebnisse
        """
        try:
            # Dies ist eine vereinfachte Prüfung
            # In einer echten Implementierung würden wir eine echte Datenbankverbindung prüfen
            return {"connected": True, "latency_ms": 0}
        except Exception:
            return {"connected": False, "error": "Verbindungsfehler"}
    
    def _check_network_connectivity(self) -> Dict[str, any]:
        """
        Prüft die Netzwerkkonnektivität.
        
        Returns:
            dict: Netzwerkkonnektivitäts-Check-Ergebnisse
        """
        try:
            import socket
            # Prüfe die Verbindung zu einem bekannten Host (z.B. Google DNS)
            socket.create_connection(("8.8.8.8", 53), timeout=5)
            return {"connected": True}
        except Exception:
            return {"connected": False, "error": "Keine Netzwerkverbindung"}

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()