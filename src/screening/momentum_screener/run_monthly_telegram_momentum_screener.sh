#!/bin/bash
# Monthly Momentum Screener Runner Script with Telegram Integration
# Runs on the 1st of each month for previous month's results

# Aktiviere virtuelle Umgebung falls vorhanden
if [ -f "/root/swing-trading-infrastructure/venv/bin/activate" ]; then
    source /root/swing-trading-infrastructure/venv/bin/activate
fi

# Set Python path
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Verzeichnis des Screeners
cd /root/swing-trading-infrastructure/src/screening/momentum_screener

# Führe den monatlichen Screener mit Telegram-Integration aus
python monthly_telegram_momentum_screener.py