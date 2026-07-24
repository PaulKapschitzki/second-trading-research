#!/bin/bash
# daily_screening_cron.sh - Cron job script for daily screening

# Navigate to project directory
cd /root/swing-trading-infrastructure

# Activate virtual environment
source venv/bin/activate

# Run daily screening
python scripts/daily_screening_inner.py