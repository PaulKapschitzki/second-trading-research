#!/bin/bash
# Startskript für das web-basierte Monitoring-Dashboard
# Startet das Flask-basierte Dashboard für die historische Datenbeschaffung

# Aktiviere virtuelle Umgebung
source /root/swing-trading-infrastructure/venv/bin/activate

# Setze Python-Pfad
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Projektverzeichnis
cd /root/swing-trading-infrastructure

# Erstelle das Logs-Verzeichnis falls es nicht existiert
mkdir -p /var/log

# Starte das Dashboard
echo "Starte web-basiertes Monitoring-Dashboard..." >> /var/log/dashboard.log
date >> /var/log/dashboard.log

# Starte das Dashboard im Hintergrund
nohup python3 scripts/start_dashboard.py > /var/log/dashboard_stdout.log 2> /var/log/dashboard_stderr.log &

# Speichere die Prozess-ID
echo $! > /var/run/dashboard.pid

echo "Dashboard gestartet mit PID $(cat /var/run/dashboard.pid)" >> /var/log/dashboard.log
echo "Dashboard verfügbar unter http://localhost:5000" >> /var/log/dashboard.log

date >> /var/log/dashboard.log
echo "----------------------------------------" >> /var/log/dashboard.log