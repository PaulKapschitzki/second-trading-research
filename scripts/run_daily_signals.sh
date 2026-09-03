#!/bin/bash
# Täglicher Signalgenerierungs-Runner
# Führt die tägliche Signalgenerierung für die Swing-Trading-Infrastruktur aus

# Aktiviere virtuelle Umgebung
source /root/swing-trading-infrastructure/venv/bin/activate

# Setze Python-Pfad
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Projektverzeichnis
cd /root/swing-trading-infrastructure

# Führe die Signalgenerierung aus
python3 scripts/generate_daily_signals.py