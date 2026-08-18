#!/bin/bash
# Extended Momentum Screener Runner Script with Telegram Integration
# Runs on the 1st of each month for previous month's results

# Aktiviere virtuelle Umgebung
source /root/swing-trading-infrastructure/venv/bin/activate

# Set Python path
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Verzeichnis des Screeners
cd /root/swing-trading-infrastructure/src/screening/momentum_screener

# Führe den erweiterten Screener mit Telegram-Integration aus
timeout 300 python extended_telegram_momentum_screener.py