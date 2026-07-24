#!/usr/bin/env python3
"""
Daily screening script for trading strategies.
"""

import sys
import os
import subprocess
from datetime import datetime

def main():
    """Main function to run daily screening."""
    
    print(f"Starting daily screening at {datetime.now()}")
    
    # Activate virtual environment
    venv_python = "venv/bin/python3"
    if not os.path.exists(venv_python):
        print("Virtual environment not found. Please run setup.sh first.")
        sys.exit(1)
    
    # Run the screening script in the virtual environment
    script_path = "scripts/daily_screening_inner.py"
    result = subprocess.run([venv_python, script_path], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("Daily screening completed successfully")
        print(result.stdout)
    else:
        print("Daily screening failed")
        print(result.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()