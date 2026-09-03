"""
Datenbank-Initialisierung für die Swing-Trading-Infrastruktur
"""

import sqlite3
import os
from datetime import datetime

def initialize_database(db_path="./data/trading_data.db"):
    """
    Initialisiert die SQLite-Datenbank für die Speicherung von Handelsdaten.
    
    Args:
        db_path (str): Pfad zur Datenbankdatei
        
    Returns:
        sqlite3.Connection: Datenbankverbindung
    """
    # Erstelle das Datenverzeichnis, falls es nicht existiert
    os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else ".", exist_ok=True)
    
    # Verbinde mit der Datenbank (erstellt die Datei, falls sie nicht existiert)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Erstelle die Tabelle für historische Preisdaten
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            date TEXT NOT NULL,
            open REAL NOT NULL,
            high REAL NOT NULL,
            low REAL NOT NULL,
            close REAL NOT NULL,
            volume INTEGER NOT NULL,
            adjusted_close REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, date)
        )
    """)
    
    # Erstelle die Tabelle für historische Preisdaten mit Zeitrahmen (für Backtesting)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historical_price_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            datetime TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            open REAL NOT NULL,
            high REAL NOT NULL,
            low REAL NOT NULL,
            close REAL NOT NULL,
            volume INTEGER NOT NULL,
            prev_close REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, datetime, timeframe)
        )
    """)
    
    # Erstelle einen Index für schnellere Abfragen
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_symbol_date ON price_data (symbol, date)
    """)
    
    # Erstelle einen Index für die historischen Daten
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_historical_symbol_datetime ON historical_price_data (symbol, datetime, timeframe)
    """)
    
    # Erstelle die Tabelle für fundamentale Daten (für zukünftige Erweiterungen)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fundamental_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            date TEXT NOT NULL,
            metric_name TEXT NOT NULL,
            metric_value REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, date, metric_name)
        )
    """)
    
    # Erstelle die Tabelle für technische Indikatoren (für zukünftige Erweiterungen)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS technical_indicators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            date TEXT NOT NULL,
            indicator_name TEXT NOT NULL,
            indicator_value REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, date, indicator_name)
        )
    """)
    
    # Commit der Änderungen
    conn.commit()
    
    print(f"Datenbank erfolgreich initialisiert: {db_path}")
    return conn

def insert_price_data(conn, symbol, date, open_price, high, low, close, volume, adjusted_close=None):
    """
    Fügt Preisdaten in die Datenbank ein.
    
    Args:
        conn (sqlite3.Connection): Datenbankverbindung
        symbol (str): Symbol des Wertpapiers
        date (str): Datum im Format 'YYYY-MM-DD'
        open_price (float): Eröffnungskurs
        high (float): Höchstkurs
        low (float): Tiefstkurs
        close (float): Schlusskurs
        volume (int): Handelsvolumen
        adjusted_close (float, optional): Adjustierter Schlusskurs
    """
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT OR REPLACE INTO price_data 
        (symbol, date, open, high, low, close, volume, adjusted_close)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (symbol, date, open_price, high, low, close, volume, adjusted_close))
    
    conn.commit()

def insert_historical_price_data(conn, symbol, datetime, timeframe, open_price, high, low, close, volume, prev_close=None):
    """
    Fügt historische Preisdaten in die Datenbank ein.
    
    Args:
        conn (sqlite3.Connection): Datenbankverbindung
        symbol (str): Symbol des Wertpapiers
        datetime (str): Datum und Uhrzeit
        timeframe (str): Zeitrahmen (daily, hourly, four_hour)
        open_price (float): Eröffnungskurs
        high (float): Höchstkurs
        low (float): Tiefstkurs
        close (float): Schlusskurs
        volume (int): Handelsvolumen
        prev_close (float, optional): Vorheriger Schlusskurs
    """
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT OR REPLACE INTO historical_price_data 
        (symbol, datetime, timeframe, open, high, low, close, volume, prev_close)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (symbol, datetime, timeframe, open_price, high, low, close, volume, prev_close))
    
    conn.commit()

def get_price_data(conn, symbol, start_date=None, end_date=None):
    """
    Ruft Preisdaten aus der Datenbank ab.
    
    Args:
        conn (sqlite3.Connection): Datenbankverbindung
        symbol (str): Symbol des Wertpapiers
        start_date (str, optional): Startdatum im Format 'YYYY-MM-DD'
        end_date (str, optional): Enddatum im Format 'YYYY-MM-DD'
        
    Returns:
        list: Liste von Tupeln mit den Preisdaten
    """
    cursor = conn.cursor()
    
    query = "SELECT * FROM price_data WHERE symbol = ?"
    params = [symbol]
    
    if start_date:
        query += " AND date >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND date <= ?"
        params.append(end_date)
    
    query += " ORDER BY date"
    
    cursor.execute(query, params)
    return cursor.fetchall()

def get_historical_price_data(conn, symbol, timeframe=None, start_datetime=None, end_datetime=None):
    """
    Ruft historische Preisdaten aus der Datenbank ab.
    
    Args:
        conn (sqlite3.Connection): Datenbankverbindung
        symbol (str): Symbol des Wertpapiers
        timeframe (str, optional): Zeitrahmen (daily, hourly, four_hour)
        start_datetime (str, optional): Startdatum und Uhrzeit
        end_datetime (str, optional): Enddatum und Uhrzeit
        
    Returns:
        list: Liste von Tupeln mit den historischen Preisdaten
    """
    cursor = conn.cursor()
    
    query = "SELECT * FROM historical_price_data WHERE symbol = ?"
    params = [symbol]
    
    if timeframe:
        query += " AND timeframe = ?"
        params.append(timeframe)
    
    if start_datetime:
        query += " AND datetime >= ?"
        params.append(start_datetime)
    
    if end_datetime:
        query += " AND datetime <= ?"
        params.append(end_datetime)
    
    query += " ORDER BY datetime"
    
    cursor.execute(query, params)
    return cursor.fetchall()

if __name__ == "__main__":
    # Initialisiere die Datenbank für Tests
    conn = initialize_database()
    
    # Beispiel für das Einfügen von Daten
    # insert_price_data(conn, "TEST", "2026-01-01", 100.0, 110.0, 95.0, 105.0, 1000000, 105.0)
    
    # Beispiel für das Abrufen von Daten
    # data = get_price_data(conn, "TEST")
    # print(data)
    
    conn.close()