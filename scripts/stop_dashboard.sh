#!/bin/bash
# Stoppskript für das web-basierte Monitoring-Dashboard
# Stoppt das Flask-basierte Dashboard für die historische Datenbeschaffung

# Prüfe ob das PID-File existiert
if [ ! -f /var/run/dashboard.pid ]; then
    echo "Dashboard ist nicht aktiv (kein PID-File gefunden)"
    exit 1
fi

# Lese die Prozess-ID
PID=$(cat /var/run/dashboard.pid)

# Prüfe ob der Prozess noch läuft
if ! kill -0 $PID 2>/dev/null; then
    echo "Dashboard-Prozess mit PID $PID läuft nicht"
    # Entferne das veraltete PID-File
    rm -f /var/run/dashboard.pid
    exit 1
fi

# Stoppe den Prozess
echo "Stoppe Dashboard mit PID $PID..."
kill $PID

# Warte bis der Prozess beendet ist (max. 10 Sekunden)
COUNT=0
while kill -0 $PID 2>/dev/null && [ $COUNT -lt 10 ]; do
    sleep 1
    COUNT=$((COUNT + 1))
done

# Wenn der Prozess noch läuft, erzwinge das Beenden
if kill -0 $PID 2>/dev/null; then
    echo "Erzwinge Beenden des Dashboard-Prozesses..."
    kill -9 $PID
fi

# Entferne das PID-File
rm -f /var/run/dashboard.pid

# Protokolliere das Beenden
echo "Dashboard gestoppt am $(date)" >> /var/log/dashboard.log
echo "----------------------------------------" >> /var/log/dashboard.log

echo "Dashboard erfolgreich gestoppt"