#!/bin/bash
# setup.sh - Setup script for swing trading infrastructure

set -e

echo "Setting up Swing Trading Infrastructure..."

# Update system packages
echo "Updating system packages..."
apt-get update

# Install Python and pip if not already installed
echo "Installing Python and pip..."
apt-get install -y python3 python3-pip

# Install project dependencies
echo "Installing Python dependencies..."
pip3 install yfinance pandas requests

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
echo "2. Install Docker and Docker Compose for database (coming in next steps)"