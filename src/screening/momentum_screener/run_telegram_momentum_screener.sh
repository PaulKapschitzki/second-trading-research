#!/bin/bash
# Momentum Screener Runner Script with Telegram Integration

# Aktiviere virtuelle Umgebung falls vorhanden
if [ -f "/root/swing-trading-infrastructure/venv/bin/activate" ]; then
    source /root/swing-trading-infrastructure/venv/bin/activate
fi

# Set Python path
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Verzeichnis des Screeners
cd /root/swing-trading-infrastructure/src/screening/momentum_screener

# Führe den Screener mit Telegram-Integration aus
python telegram_momentum_screener.py