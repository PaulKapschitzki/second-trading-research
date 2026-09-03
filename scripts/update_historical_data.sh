#!/bin/bash
# Regelmäßige Aktualisierung der historischen Daten
# Führt die tägliche Aktualisierung der historischen Daten mit Datenqualitäts-Reporting aus

# Aktiviere virtuelle Umgebung
source /root/swing-trading-infrastructure/venv/bin/activate

# Setze Python-Pfad
export PYTHONPATH=/root/swing-trading-infrastructure

# Wechsel in das Projektverzeichnis
cd /root/swing-trading-infrastructure

# Führe die Datenaktualisierung aus
echo "Starte Datenaktualisierung..." >> /var/log/historical-data-update.log
date >> /var/log/historical-data-update.log

# Führe das Python-Skript aus und leite die Ausgabe in eine Datei
timeout 300 python3 scripts/update_historical_data.py > /tmp/historical_data_update_output.txt 2>&1

# Prüfe den Exit-Status
if [ $? -eq 0 ]; then
    echo "Datenaktualisierung erfolgreich abgeschlossen" >> /var/log/historical-data-update.log
    # Extrahiere die wichtigsten Informationen für die Benachrichtigung
    grep -E "(Symbole verarbeitet|Gültige Symbole|Gültigkeitsrate|Gesamte Probleme)" /tmp/historical_data_update_output.txt >> /var/log/historical-data-update.log
else
    echo "Fehler bei der Datenaktualisierung" >> /var/log/historical-data-update.log
    # Sende eine Fehlerbenachrichtigung
    python3 -c "
from src.utils.enhanced_notification_system import NotificationSystem
notifier = NotificationSystem()
notifier.send_text_message('*FEHLER* bei der historischen Datenaktualisierung. Bitte Protokolle prüfen.')
" >> /var/log/historical-data-update.log 2>&1
fi

date >> /var/log/historical-data-update.log
echo "----------------------------------------" >> /var/log/historical-data-update.log