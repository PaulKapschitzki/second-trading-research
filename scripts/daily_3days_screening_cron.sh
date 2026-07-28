#!/bin/bash
# Daily screening script for 3 Days Down strategy
# Runs at 9:00 AM CET (Berlin time)

# Set timezone to Berlin
export TZ=Europe/Berlin

# Activate virtual environment
source /root/swing-trading-infrastructure/venv/bin/activate

# Set Python path
export PYTHONPATH=/root/swing-trading-infrastructure

# Change to project directory
cd /root/swing-trading-infrastructure

# Run the screening script
python scripts/daily_screening_3days.py

# Log execution
echo "$(date): 3 Days Down strategy screening executed" >> /var/log/trading-screening.log