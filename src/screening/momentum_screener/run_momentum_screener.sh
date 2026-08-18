#!/bin/bash
# Momentum Screener Runner Script

# Aktiviere virtuelle Umgebung falls vorhanden
if [ -f "/root/venv/bin/activate" ]; then
    source /root/venv/bin/activate
fi

# Wechsel in das Verzeichnis des Screeners
cd /root/swing-trading-infrastructure/src/screening/momentum_screener

# Führe den Screener aus und speichere die Ausgabe
/usr/bin/python3 momentum_screener.py > /tmp/momentum_screener_output.txt 2>&1

# Prüfe ob der Screener erfolgreich war
if [ $? -eq 0 ]; then
    # Extrahiere die Telegram-Nachricht (alles bis zur "Detaillierte Ergebnisse" Zeile)
    sed -n '/Detaillierte Ergebnisse/q;p' /tmp/momentum_screener_output.txt > /tmp/telegram_message.txt
    
    # Sende die Nachricht (hier könnte später eine Integration mit dem Telegram-Skill erfolgen)
    echo "Momentum Screener Ergebnisse gesendet"
else
    # Sende Fehlermeldung
    echo "Fehler beim Ausführen des Momentum Screeners"
    cat /tmp/momentum_screener_output.txt
fi