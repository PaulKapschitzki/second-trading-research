"""
Yahoo Finance API-Anbindung für die Swing-Trading-Infrastruktur
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import time
import logging

# Logger konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fetch_historical_data(symbol, period="1y", interval="1d"):
    """
    Ruft historische Daten von Yahoo Finance ab.
    
    Args:
        symbol (str): Symbol des Wertpapiers (z.B. "AAPL", "SPY")
        period (str): Zeitraum für die Daten ("1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max")
        interval (str): Intervall der Daten ("1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h", "1d", "5d", "1wk", "1mo", "3mo")
        
    Returns:
        pandas.DataFrame: DataFrame mit den historischen Daten
    """
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period=period, interval=interval)
        
        if data.empty:
            logger.warning(f"Keine Daten für {symbol} mit Periode {period} und Intervall {interval} gefunden")
            return None
            
        # Füge das Symbol als Spalte hinzu
        data['Symbol'] = symbol
        
        logger.info(f"Erfolgreich {len(data)} Datenpunkte für {symbol} abgerufen")
        return data
        
    except Exception as e:
        logger.error(f"Fehler beim Abrufen der Daten für {symbol}: {str(e)}")
        return None

def fetch_multiple_symbols(symbols, period="1y", interval="1d"):
    """
    Ruft historische Daten für mehrere Symbole von Yahoo Finance ab.
    
    Args:
        symbols (list): Liste von Symbolen
        period (str): Zeitraum für die Daten
        interval (str): Intervall der Daten
        
    Returns:
        dict: Dictionary mit Symbolen als Schlüssel und DataFrames als Werte
    """
    data_dict = {}
    
    for symbol in symbols:
        logger.info(f"Abrufen von Daten für {symbol}...")
        data = fetch_historical_data(symbol, period, interval)
        
        if data is not None:
            data_dict[symbol] = data
            
        # Kurze Pause, um die API nicht zu überlasten
        time.sleep(0.1)
        
    return data_dict

def fetch_real_time_data(symbol):
    """
    Ruft Echtzeit-Daten von Yahoo Finance ab.
    
    Args:
        symbol (str): Symbol des Wertpapiers
        
    Returns:
        dict: Dictionary mit den aktuellen Daten
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Extrahiere relevante Echtzeit-Informationen
        real_time_data = {
            'symbol': symbol,
            'price': info.get('currentPrice') or info.get('regularMarketPrice'),
            'previous_close': info.get('previousClose'),
            'open': info.get('open'),
            'day_high': info.get('dayHigh'),
            'day_low': info.get('dayLow'),
            'volume': info.get('volume'),
            'market_cap': info.get('marketCap'),
            'pe_ratio': info.get('trailingPE'),
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Echtzeit-Daten für {symbol} erfolgreich abgerufen")
        return real_time_data
        
    except Exception as e:
        logger.error(f"Fehler beim Abrufen der Echtzeit-Daten für {symbol}: {str(e)}")
        return None

def get_market_status():
    """
    Prüft den aktuellen Marktstatus (offen/geschlossen).
    
    Returns:
        str: "OPEN" oder "CLOSED"
    """
    try:
        # Verwende SPY als Referenz für den US-Markt
        ticker = yf.Ticker("SPY")
        info = ticker.info
        
        # Prüfe, ob Handelsdaten aktuell sind
        history = ticker.history(period="1d", interval="1m")
        
        if not history.empty:
            last_update = pd.to_datetime(history.index[-1])
            now = datetime.now()
            
            # Wenn die letzte Aktualisierung weniger als 15 Minuten her ist, ist der Markt wahrscheinlich offen
            if (now - last_update).total_seconds() < 900:
                return "OPEN"
            else:
                return "CLOSED"
        else:
            return "UNKNOWN"
            
    except Exception as e:
        logger.error(f"Fehler beim Prüfen des Marktstatus: {str(e)}")
        return "UNKNOWN"

def fetch_data_with_retry(symbol, period="1y", interval="1d", max_retries=3):
    """
    Ruft Daten mit Wiederholungsversuchen ab.
    
    Args:
        symbol (str): Symbol des Wertpapiers
        period (str): Zeitraum für die Daten
        interval (str): Intervall der Daten
        max_retries (int): Maximale Anzahl von Wiederholungsversuchen
        
    Returns:
        pandas.DataFrame: DataFrame mit den historischen Daten
    """
    for attempt in range(max_retries):
        data = fetch_historical_data(symbol, period, interval)
        
        if data is not None:
            return data
            
        logger.warning(f"Versuch {attempt + 1} fehlgeschlagen für {symbol}. Warte vor nächstem Versuch...")
        time.sleep(2 ** attempt)  # Exponentielles Backoff
        
    logger.error(f"Alle {max_retries} Versuche fehlgeschlagen für {symbol}")
    return None

if __name__ == "__main__":
    # Beispiel für die Verwendung der Funktionen
    
    # Abrufen von historischen Daten
    symbols = ["SPY", "QQQ", "AAPL"]
    historical_data = fetch_multiple_symbols(symbols, period="1mo", interval="1d")
    
    for symbol, data in historical_data.items():
        if data is not None:
            print(f"\n{symbol}:")
            print(data.tail())
    
    # Abrufen von Echtzeit-Daten
    real_time = fetch_real_time_data("SPY")
    if real_time:
        print(f"\nEchtzeit-Daten für SPY:")
        for key, value in real_time.items():
            print(f"  {key}: {value}")
    
    # Marktstatus prüfen
    market_status = get_market_status()
    print(f"\nMarktstatus: {market_status}")