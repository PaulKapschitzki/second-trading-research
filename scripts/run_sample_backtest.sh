#!/bin/bash
# Beispiel-Backtest-Runner
# Führt einen Beispiel-Backtest für die Swing-Trading-Infrastruktur aus

# Aktiviere virtuelle Umgebung
source /root/swing-trading-infrastructure/venv/bin/activate

# Setze Python-Pfad
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Projektverzeichnis
cd /root/swing-trading-infrastructure

# Führe den Beispiel-Backtest aus
python3 -c "
from src.backtesting import BacktestFramework
from src.data_acquisition import DataAcquisitionSystem

print('Initialisiere Backtest-Framework...')

# Initialisiere Datenbeschaffungssystem
data_system = DataAcquisitionSystem()

try:
    # Initialisiere Backtest-Framework
    backtest_framework = BacktestFramework(data_system)
    
    # Führe Beispiel-Backtest durch
    backtest_framework.run_sample_backtest()
    
    print('Beispiel-Backtest abgeschlossen')
    
finally:
    # Schließe Datenbeschaffungssystem
    data_system.close()
"