#!/bin/bash
# setup.sh - Setup script for swing trading infrastructure

set -e

echo "Setting up Swing Trading Infrastructure..."

# Update system packages
echo "Updating system packages..."
apt-get update

# Install Python and pip if not already installed
echo "Installing Python and pip..."
apt-get install -y python3 python3-pip python3-full

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment and install dependencies
echo "Installing Python dependencies..."
source venv/bin/activate
pip install yfinance pandas requests
deactivate

# Create .env file template if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env template..."
    cat > .env << EOF
# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading
DB_USER=trader
DB_PASSWORD=your_password_here
EOF
    echo "Please update .env with your actual credentials"
fi

echo "Setup completed successfully!"
echo "Remember to:"
echo "1. Update .env with your actual credentials"
echo "2. Activate virtual environment before running scripts: source venv/bin/activate"
echo "3. Install Docker and Docker Compose for database (coming in next steps)"