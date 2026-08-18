#!/bin/bash
# Reverse Split Screener Runner Script

# Activate virtual environment if available
if [ -f "/root/venv/bin/activate" ]; then
    source /root/venv/bin/activate
fi

# Change to the screener directory
cd /root/swing-trading-infrastructure/src/screening/reverse_split_screener

# Run the screener and capture output
/usr/bin/python3 reverse_split_screener.py > /tmp/reverse_split_screener_output.txt 2>&1

# Check if the screener ran successfully
if [ $? -eq 0 ]; then
    echo "Reverse Split Screener executed successfully"
    # Extract the Telegram message (everything before detailed results)
    sed -n '/DISCLAIMER/q;p' /tmp/reverse_split_screener_output.txt > /tmp/telegram_message.txt
else
    # Send error message
    echo "Error running Reverse Split Screener"
    cat /tmp/reverse_split_screener_output.txt
fi