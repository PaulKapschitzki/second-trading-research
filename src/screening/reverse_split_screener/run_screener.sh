#!/bin/bash
# Script to run the reverse split screener

# Navigate to the script directory
cd /root/swing-trading-infrastructure/src/screening/reverse_split_screener

# Install required packages if not already installed
if [ ! -d "venv" ]; then
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Run the screener
python reverse_split_screener.py

# Deactivate virtual environment
deactivate