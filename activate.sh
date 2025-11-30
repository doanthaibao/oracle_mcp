#!/bin/bash
# Quick activation script for the virtual environment

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    ./setup.sh
fi

source venv/bin/activate
echo "Virtual environment activated!"
echo ""
echo "You can now run:"
echo "  python test_connection.py  # Test database connection"
echo "  python src/server.py       # Start MCP server"
echo ""
echo "To deactivate, run: deactivate"

