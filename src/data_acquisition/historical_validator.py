"""
Datenvalidierung für historische Daten der Swing-Trading-Infrastruktur
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HistoricalDataValidator:
    """
    Klasse zur Validierung historischer Daten vor der Speicherung.
    """
    
    def __init__(self):
        """
        Initialisiert den HistoricalDataValidator.
        """
        logger.info("HistoricalDataValidator initialisiert")
    
    def validate_data_integrity(self, data: pd.DataFrame, symbol: str) -> Dict[str, any]:
        """
        Validiert die Integrität der historischen Daten.
        
        Args:
            data (DataFrame): DataFrame mit den historischen Daten
            symbol (str): Symbol des Wertpapiers
            
        Returns:
            dict: Validierungsergebnisse
        """
        if data.empty:
            logger.warning(f"Leere Daten für {symbol} zur Validierung erhalten")
            return {
                "symbol": symbol,
                "valid": False,
                "issues": ["Keine Daten vorhanden"],
                "data_points": 0
            }
        
        issues = []
        valid = True
        
        try:
            # Prüfe auf doppelte Datumsangaben
            if data.index.duplicated().any():
                duplicates = data.index[data.index.duplicated()].unique()
                issues.append(f"Doppelte Datumsangaben gefunden: {len(duplicates)}")
                valid = False
            
            # Prüfe auf fehlende Werte
            missing_values = data.isnull().sum()
            if missing_values.sum() > 0:
                issues.append(f"Fehlende Werte: {missing_values.to_dict()}")
            
            # Prüfe auf negative Preise (außer Volume)
            if 'Open' in data.columns and 'High' in data.columns and 'Low' in data.columns and 'Close' in data.columns:
                negative_prices_open = (data['Open'] < 0).sum() if not data['Open'].empty else 0
                negative_prices_high = (data['High'] < 0).sum() if not data['High'].empty else 0
                negative_prices_low = (data['Low'] < 0).sum() if not data['Low'].empty else 0
                negative_prices_close = (data['Close'] < 0).sum() if not data['Close'].empty else 0
                
                total_negative_prices = negative_prices_open + negative_prices_high + negative_prices_low + negative_prices_close
                if total_negative_prices > 0:
                    issues.append(f"Negative Preise gefunden: Open({negative_prices_open}), High({negative_prices_high}), Low({negative_prices_low}), Close({negative_prices_close})")
            
            # Prüfe auf inkonsistente High/Low-Werte
            if 'High' in data.columns and 'Low' in data.columns and 'Open' in data.columns and 'Close' in data.columns:
                inconsistent_high_low = 0
                for idx in data.index:
                    high = data.loc[idx, 'High']
                    low = data.loc[idx, 'Low']
                    open_price = data.loc[idx, 'Open']
                    close = data.loc[idx, 'Close']
                    
                    if (not pd.isna(high) and not pd.isna(low) and 
                        not pd.isna(open_price) and not pd.isna(close)):
                        if (high < low or high < open_price or low > open_price or 
                            high < close or low > close):
                            inconsistent_high_low += 1
                
                if inconsistent_high_low > 0:
                    issues.append(f"Inkonsistente High/Low-Werte in {inconsistent_high_low} Zeilen")
            
            # Prüfe auf extreme Preisänderungen (>50% in einem Tag)
            if len(data) > 1 and 'Close' in data.columns:
                data_copy = data.copy()
                data_copy['Prev_Close'] = data_copy['Close'].shift(1)
                extreme_changes = 0
                
                for idx in data_copy.index[1:]:  # Überspringe den ersten Index
                    prev_close = data_copy.loc[idx, 'Prev_Close']
                    close = data_copy.loc[idx, 'Close']
                    
                    if not pd.isna(prev_close) and not pd.isna(close) and prev_close != 0:
                        change = abs((close - prev_close) / prev_close)
                        if change > 0.5:
                            extreme_changes += 1
                
                if extreme_changes > 0:
                    issues.append(f"Extreme Preisänderungen (>50%) in {extreme_changes} Fällen")
            
            # Prüfe auf negative Volumina
            if 'Volume' in data.columns:
                negative_volume = 0
                for idx in data.index:
                    volume = data.loc[idx, 'Volume']
                    if not pd.isna(volume) and volume < 0:
                        negative_volume += 1
                
                if negative_volume > 0:
                    issues.append(f"Negative Volumina in {negative_volume} Fällen")
            
            # Prüfe auf chronologische Reihenfolge
            if not data.index.is_monotonic_increasing:
                issues.append("Daten sind nicht chronologisch sortiert")
            
            if len(issues) > 0:
                valid = False
            
            result = {
                "symbol": symbol,
                "valid": valid,
                "issues": issues,
                "data_points": len(data),
                "date_range": {
                    "start": str(data.index.min()) if not data.index.empty else "N/A",
                    "end": str(data.index.max()) if not data.index.empty else "N/A"
                }
            }
            
            if valid:
                logger.info(f"Datenvalidierung für {symbol} erfolgreich: {len(data)} Datenpunkte")
            else:
                logger.warning(f"Datenvalidierung für {symbol} mit Problemen: {issues}")
            
            return result
            
        except Exception as e:
            logger.error(f"Fehler bei der Datenvalidierung für {symbol}: {str(e)}")
            return {
                "symbol": symbol,
                "valid": False,
                "issues": [f"Validierungsfehler: {str(e)}"],
                "data_points": len(data) if not data.empty else 0
            }
    
    def validate_data_completeness(self, data: pd.DataFrame, expected_periods: int, 
                                  completeness_threshold: float = 0.95) -> Dict[str, any]:
        """
        Validiert die Vollständigkeit der historischen Daten.
        
        Args:
            data (DataFrame): DataFrame mit den historischen Daten
            expected_periods (int): Erwartete Anzahl an Perioden
            completeness_threshold (float): Schwelle für akzeptable Vollständigkeit (Standard: 95%)
            
        Returns:
            dict: Validierungsergebnisse
        """
        if data.empty:
            logger.warning("Leere Daten zur Vollständigkeitsprüfung erhalten")
            return {
                "complete": False,
                "actual_periods": 0,
                "expected_periods": expected_periods,
                "completeness_ratio": 0.0,
                "issues": ["Keine Daten vorhanden"]
            }
        
        actual_periods = len(data)
        completeness_ratio = actual_periods / expected_periods if expected_periods > 0 else 0
        
        issues = []
        complete = True
        
        if completeness_ratio < completeness_threshold:
            issues.append(f"Vollständigkeit unter Schwelle: {completeness_ratio:.2%} < {completeness_threshold:.2%}")
            complete = False
        
        result = {
            "complete": complete,
            "actual_periods": actual_periods,
            "expected_periods": expected_periods,
            "completeness_ratio": completeness_ratio,
            "issues": issues
        }
        
        if complete:
            logger.info(f"Vollständigkeitsprüfung erfolgreich: {completeness_ratio:.2%}")
        else:
            logger.warning(f"Vollständigkeitsprüfung mit Problemen: {issues}")
        
        return result
    
    def clean_and_repair_data(self, data: pd.DataFrame, symbol: str) -> Tuple[pd.DataFrame, Dict[str, any]]:
        """
        Bereinigt und repariert historische Daten.
        
        Args:
            data (DataFrame): DataFrame mit den historischen Daten
            symbol (str): Symbol des Wertpapiers
            
        Returns:
            tuple: (bereinigte Daten, Reparaturbericht)
        """
        if data.empty:
            logger.warning(f"Keine Daten zum Bereinigen für {symbol}")
            return data, {
                "symbol": symbol,
                "actions_taken": [],
                "data_points_before": 0,
                "data_points_after": 0
            }
        
        original_length = len(data)
        actions_taken = []
        
        try:
            # Entferne doppelte Datumsangaben (behalt den ersten Eintrag)
            if data.index.duplicated().any():
                duplicates_count = data.index.duplicated().sum()
                data_cleaned = data[~data.index.duplicated(keep='first')]
                actions_taken.append(f"{duplicates_count} doppelte Einträge entfernt")
                data = data_cleaned
            
            # Entferne Zeilen mit fehlenden OHLC-Daten
            if 'Open' in data.columns and 'Close' in data.columns:
                missing_ohlc = data[['Open', 'High', 'Low', 'Close']].isnull().any(axis=1)
                if missing_ohlc.any():
                    missing_count = missing_ohlc.sum()
                    data_cleaned = data[~missing_ohlc]
                    actions_taken.append(f"{missing_count} Zeilen mit fehlenden OHLC-Daten entfernt")
                    data = data_cleaned
            
            # Entferne Zeilen mit negativen Preisen
            negative_prices_mask = pd.Series(False, index=data.index)
            price_columns = ['Open', 'High', 'Low', 'Close']
            
            for col in price_columns:
                if col in data.columns:
                    negative_prices_mask |= (data[col] < 0)
            
            if negative_prices_mask.any():
                negative_count = negative_prices_mask.sum()
                data_cleaned = data[~negative_prices_mask]
                actions_taken.append(f"{negative_count} Zeilen mit negativen Preisen entfernt")
                data = data_cleaned
            
            # Sortiere chronologisch
            if not data.index.is_monotonic_increasing:
                data = data.sort_index()
                actions_taken.append("Daten chronologisch sortiert")
            
            # Setze negative Volumina auf 0
            if 'Volume' in data.columns:
                negative_volume_mask = (data['Volume'] < 0)
                if negative_volume_mask.any():
                    negative_count = negative_volume_mask.sum()
                    data.loc[negative_volume_mask, 'Volume'] = 0
                    actions_taken.append(f"{negative_count} negative Volumina auf 0 gesetzt")
            
            cleaned_length = len(data)
            
            repair_report = {
                "symbol": symbol,
                "actions_taken": actions_taken,
                "data_points_before": original_length,
                "data_points_after": cleaned_length,
                "data_removed": original_length - cleaned_length
            }
            
            if actions_taken:
                logger.info(f"Datenbereinigung für {symbol} abgeschlossen: {actions_taken}")
            else:
                logger.info(f"Keine Datenbereinigung für {symbol} erforderlich")
            
            return data, repair_report
            
        except Exception as e:
            logger.error(f"Fehler bei der Datenbereinigung für {symbol}: {str(e)}")
            return data, {
                "symbol": symbol,
                "actions_taken": [f"Fehler bei der Bereinigung: {str(e)}"],
                "data_points_before": original_length,
                "data_points_after": original_length,
                "data_removed": 0
            }

def main():
    """
    Hauptfunktion für Tests und Beispiele.
    """
    # Diese Funktion wird später mit dem vollständigen System integriert
    pass

if __name__ == "__main__":
    main()