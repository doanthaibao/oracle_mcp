#!/bin/bash
# Setup script for Oracle MCP Server

set -e

echo "Oracle MCP Server Setup"
echo "======================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Error: Python 3 is required"; exit 1; }

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo ""
    echo "Virtual environment already exists, skipping..."
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp config.example.env .env
    echo "Please edit .env with your database credentials"
else
    echo ""
    echo ".env file already exists, skipping..."
fi

# Make scripts executable
chmod +x src/server.py
chmod +x test_connection.py

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Edit .env with your database credentials"
echo "3. Run: python test_connection.py"
echo "4. Configure your MCP client to use this server"
echo ""
echo "Note: Always activate the virtual environment before running the server:"
echo "  source venv/bin/activate"
echo ""
echo "See USAGE.md for detailed instructions."


