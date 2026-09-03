#!/bin/bash
# Startskript für das Datenqualitäts-Dashboard
# Startet das Flask-basierte Dashboard für die Datenqualität

# Aktiviere virtuelle Umgebung
source /root/swing-trading-infrastructure/venv/bin/activate

# Setze Python-Pfad
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Projektverzeichnis
cd /root/swing-trading-infrastructure

# Erstelle das Logs-Verzeichnis falls es nicht existiert
mkdir -p /var/log

# Starte das Dashboard
echo "Starte Datenqualitäts-Dashboard..." >> /var/log/data_quality_dashboard.log
date >> /var/log/data_quality_dashboard.log

# Starte das Dashboard im Hintergrund
nohup python3 scripts/start_data_quality_dashboard.py > /var/log/data_quality_dashboard_stdout.log 2> /var/log/data_quality_dashboard_stderr.log &

# Speichere die Prozess-ID
echo $! > /var/run/data_quality_dashboard.pid

echo "Datenqualitäts-Dashboard gestartet mit PID $(cat /var/run/data_quality_dashboard.pid)" >> /var/log/data_quality_dashboard.log
echo "Dashboard verfügbar unter http://localhost:5001" >> /var/log/data_quality_dashboard.log

date >> /var/log/data_quality_dashboard.log
echo "----------------------------------------" >> /var/log/data_quality_dashboard.log