"""
Configuration file for the Reverse Split Screener
"""
import os
from datetime import datetime, timedelta

# Konfiguration der Schwellenwerte entsprechend den Anforderungen
REVERSE_SPLIT_MIN_FACTOR = float(os.getenv('REVERSE_SPLIT_MIN_FACTOR', 10.0))
LOOKBACK_DAYS_CALENDAR = int(os.getenv('LOOKBACK_DAYS_CALENDAR', 30))
FLOAT_MIN_SHARES = int(os.getenv('FLOAT_MIN_SHARES', 400000))
FLOAT_MAX_SHARES = int(os.getenv('FLOAT_MAX_SHARES', 50000000))
MIN_AVG_DOLLAR_VOLUME_20D = float(os.getenv('MIN_AVG_DOLLAR_VOLUME_20D', 100000.0))
MIN_CLOSE_PRICE = float(os.getenv('MIN_CLOSE_PRICE', 0.35))
MIN_SPIKE_DOLLAR_VOLUME = float(os.getenv('MIN_SPIKE_DOLLAR_VOLUME', 250000.0))
SPIKE_VOLUME_MULTIPLIER = float(os.getenv('SPIKE_VOLUME_MULTIPLIER', 4.0))
SPIKE_DOLLAR_VOL_MULTIPLIER = float(os.getenv('SPIKE_DOLLAR_VOL_MULTIPLIER', 3.0))
PUMP_ATR_MULTIPLIER = float(os.getenv('PUMP_ATR_MULTIPLIER', 4.0))
PUMP_CLOSE_HOLD_MIN = float(os.getenv('PUMP_CLOSE_HOLD_MIN', 0.5))
INCLUDE_OTC = os.getenv('INCLUDE_OTC', 'false').lower() == 'true'
IO_BUDGET_PER_RUN = int(os.getenv('IO_BUDGET_PER_RUN', 200))

# Preis-Tier-Schwellen für den Pre-Split-Pump-Filter
PUMP_TIER_THRESHOLDS = {
    'low': float(os.getenv('PUMP_TIER_LOW', 3.0)),      # < 0.10 USD -> 300%
    'medium': float(os.getenv('PUMP_TIER_MEDIUM', 1.5)),  # 0.10-1.00 -> 150%
    'high': float(os.getenv('PUMP_TIER_HIGH', 1.0))     # > 1.00 USD -> 100%
}

# Telegram Bot Einstellungen
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')

# Datenbank-Einstellungen
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 5432))
DB_NAME = os.getenv('DB_NAME', 'trading_db')
DB_USER = os.getenv('DB_USER', 'trader')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')

# Caching-Einstellungen
OHLCV_CACHE_TTL = int(os.getenv('OHLCV_CACHE_TTL', 86400))  # 24 Stunden
FLOAT_CACHE_TTL = int(os.getenv('FLOAT_CACHE_TTL', 604800))  # 7 Tage

# Snapshot-Verzeichnis für Rohdaten
SNAPSHOT_DIR = os.getenv('SNAPSHOT_DIR', '/root/swing-trading-infrastructure/src/screening/reverse_split_screener/snapshots')

# Zeitzone und Ausführungszeit
TIMEZONE = 'America/New_York'
EXECUTION_TIME = '22:00'  # MEZ/MESZ nach US-Marktschluss + 60 Minuten

# Gültige Börsenplätze
VALID_EXCHANGES = ['NASDAQ', 'NYSE']
OTC_EXCHANGES = ['OTCQB', 'OTCQX']

# File-Pfade
LOG_FILE = '/root/swing-trading-infrastructure/src/screening/reverse_split_screener/logs/reverse_split_screener.log'