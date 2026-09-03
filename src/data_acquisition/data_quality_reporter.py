"""
Datenqualitäts-Reporting für historische Daten der Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import json
from typing import Dict, List
from datetime import datetime

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataQualityReporter:
    """
    Klasse zur Erstellung von Datenqualitäts-Berichten für historische Daten.
    """
    
    def __init__(self):
        """
        Initialisiert den DataQualityReporter.
        """
        logger.info("DataQualityReporter initialisiert")
    
    def generate_quality_report(self, validation_results: List[Dict], storage_results: Dict[str, int]) -> Dict[str, any]:
        """
        Generiert einen Datenqualitäts-Bericht basierend auf Validierungsergebnissen.
        
        Args:
            validation_results (list): Liste von Validierungsergebnissen
            storage_results (dict): Ergebnisse der Datenspeicherung
            
        Returns:
            dict: Datenqualitäts-Bericht
        """
        try:
            total_symbols = len(validation_results)
            valid_symbols = sum(1 for result in validation_results if result.get("valid", False))
            invalid_symbols = total_symbols - valid_symbols
            
            # Sammle alle Probleme
            all_issues = []
            total_data_points = 0
            total_issues = 0
            
            for result in validation_results:
                if "issues" in result:
                    all_issues.extend(result["issues"])
                if "data_points" in result:
                    total_data_points += result["data_points"]
                if "issues" in result:
                    total_issues += len(result["issues"])
            
            # Erstelle Zusammenfassung
            summary = {
                "report_date": datetime.now().isoformat(),
                "total_symbols_processed": total_symbols,
                "valid_symbols": valid_symbols,
                "invalid_symbols": invalid_symbols,
                "validity_rate": valid_symbols / total_symbols if total_symbols > 0 else 0,
                "total_data_points": total_data_points,
                "total_issues_found": total_issues,
                "average_issues_per_symbol": total_issues / total_symbols if total_symbols > 0 else 0
            }
            
            # Erstelle detaillierte Problembeschreibungen
            issue_details = {}
            for issue in all_issues:
                if issue in issue_details:
                    issue_details[issue] += 1
                else:
                    issue_details[issue] = 1
            
            # Erstelle Speicherergebnis-Zusammenfassung
            storage_summary = {
                "total_symbols_stored": len(storage_results),
                "total_records_stored": sum(storage_results.values()),
                "storage_results_by_symbol": storage_results
            }
            
            report = {
                "summary": summary,
                "issues": issue_details,
                "storage_summary": storage_summary,
                "validation_details": validation_results
            }
            
            logger.info(f"Datenqualitäts-Bericht generiert: {valid_symbols}/{total_symbols} Symbole gültig")
            return report
            
        except Exception as e:
            logger.error(f"Fehler bei der Generierung des Datenqualitäts-Berichts: {str(e)}")
            return {
                "error": f"Fehler bei der Berichtsgenerierung: {str(e)}",
                "summary": {
                    "report_date": datetime.now().isoformat(),
                    "total_symbols_processed": 0,
                    "valid_symbols": 0,
                    "invalid_symbols": 0,
                    "validity_rate": 0,
                    "total_data_points": 0,
                    "total_issues_found": 0,
                    "average_issues_per_symbol": 0
                }
            }
    
    def generate_detailed_symbol_report(self, symbol: str, validation_result: Dict, 
                                       storage_count: int) -> Dict[str, any]:
        """
        Generiert einen detaillierten Bericht für ein einzelnes Symbol.
        
        Args:
            symbol (str): Symbol des Wertpapiers
            validation_result (dict): Validierungsergebnis für das Symbol
            storage_count (int): Anzahl gespeicherter Datensätze
            
        Returns:
            dict: Detaillierter Symbolbericht
        """
        try:
            report = {
                "symbol": symbol,
                "validation_result": validation_result,
                "storage_count": storage_count,
                "quality_score": self._calculate_quality_score(validation_result, storage_count),
                "recommendations": self._generate_recommendations(validation_result)
            }
            
            logger.info(f"Detaillierter Bericht für {symbol} generiert")
            return report
            
        except Exception as e:
            logger.error(f"Fehler bei der Generierung des detaillierten Berichts für {symbol}: {str(e)}")
            return {
                "symbol": symbol,
                "error": f"Fehler bei der Berichtsgenerierung: {str(e)}"
            }
    
    def _calculate_quality_score(self, validation_result: Dict, storage_count: int) -> float:
        """
        Berechnet einen Qualitäts-Score für die Daten.
        
        Args:
            validation_result (dict): Validierungsergebnis
            storage_count (int): Anzahl gespeicherter Datensätze
            
        Returns:
            float: Qualitäts-Score (0-100)
        """
        try:
            # Basis-Score basierend auf Validität
            if not validation_result.get("valid", True):
                score = 50.0
            else:
                score = 100.0
            
            # Reduziere Score basierend auf Anzahl der Probleme
            if "issues" in validation_result:
                issue_count = len(validation_result["issues"])
                score -= issue_count * 5  # 5 Punkte Abzug pro Problem
            
            # Stelle sicher, dass der Score im Bereich 0-100 bleibt
            score = max(0.0, min(100.0, score))
            
            return score
            
        except Exception:
            return 50.0  # Standard-Score bei Fehlern
    
    def _generate_recommendations(self, validation_result: Dict) -> List[str]:
        """
        Generiert Empfehlungen basierend auf den Validierungsergebnissen.
        
        Args:
            validation_result (dict): Validierungsergebnis
            
        Returns:
            list: Liste von Empfehlungen
        """
        recommendations = []
        
        if not validation_result.get("valid", True):
            recommendations.append("Datenüberprüfung und -bereinigung empfohlen")
        
        if "issues" in validation_result:
            issues = validation_result["issues"]
            for issue in issues:
                if "fehlende Werte" in issue.lower():
                    recommendations.append("Prüfen Sie die Datenquelle auf vollständige Daten")
                elif "negative preise" in issue.lower():
                    recommendations.append("Überprüfen Sie die Daten auf korrekte Preisangaben")
                elif "extreme preisänderungen" in issue.lower():
                    recommendations.append("Prüfen Sie die Daten auf korrekte Preisdaten")
                elif "negative volumina" in issue.lower():
                    recommendations.append("Überprüfen Sie die Volumendaten")
                elif "doppelte datumsangaben" in issue.lower():
                    recommendations.append("Entfernen Sie doppelte Datensätze")
        
        if not recommendations:
            recommendations.append("Datenqualität ist gut - keine spezifischen Maßnahmen erforderlich")
        
        return recommendations
    
    def save_report_to_file(self, report: Dict[str, any], filename: str = None) -> str:
        """
        Speichert den Bericht in einer Datei.
        
        Args:
            report (dict): Datenqualitäts-Bericht
            filename (str): Dateiname (optional)
            
        Returns:
            str: Pfad zur gespeicherten Datei
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"data_quality_report_{timestamp}.json"
            
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            logger.info(f"Datenqualitäts-Bericht gespeichert: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Fehler beim Speichern des Datenqualitäts-Berichts: {str(e)}")
            raise
    
    def generate_telegram_summary(self, report: Dict[str, any]) -> str:
        """
        Generiert eine Telegram-zusammenfassung des Datenqualitäts-Berichts.
        
        Args:
            report (dict): Datenqualitäts-Bericht
            
        Returns:
            str: Formatierte Telegram-Nachricht
        """
        try:
            summary = report.get("summary", {})
            
            message = f"*Datenqualitäts-Bericht*\n\n"
            message += f"*Verarbeitungsdatum:* {summary.get('report_date', 'N/A')[:19]}\n\n"
            message += f"*Verarbeitete Symbole:* {summary.get('total_symbols_processed', 0)}\n"
            message += f"*Gültige Symbole:* {summary.get('valid_symbols', 0)}\n"
            message += f"*Ungültige Symbole:* {summary.get('invalid_symbols', 0)}\n"
            message += f"*Gültigkeitsrate:* {summary.get('validity_rate', 0):.2%}\n\n"
            message += f"*Gesamtdatenpunkte:* {summary.get('total_data_points', 0):,}\n"
            message += f"*Gesamte Probleme:* {summary.get('total_issues_found', 0)}\n"
            message += f"*Durchschn. Probleme/Symbol:* {summary.get('average_issues_per_symbol', 0):.2f}\n\n"
            
            # Füge die häufigsten Probleme hinzu (max. 5)
            issues = report.get("issues", {})
            if issues:
                message += "*Häufigste Probleme:*\n"
                sorted_issues = sorted(issues.items(), key=lambda x: x[1], reverse=True)
                for issue, count in sorted_issues[:5]:
                    message += f"- {issue}: {count}x\n"
            
            return message
            
        except Exception as e:
            logger.error(f"Fehler bei der Generierung der Telegram-Zusammenfassung: {str(e)}")
            return f"*Datenqualitäts-Bericht*\n\nFehler bei der Berichtsgenerierung: {str(e)}"

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()