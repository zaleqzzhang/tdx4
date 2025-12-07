#!/bin/bash

# Quant Backtest Framework Web Interface Launcher
# This script starts the Streamlit web application

echo "🚀 Starting Quant Backtest Web Interface..."
echo "========================================"
echo ""
echo "📊 Quant Backtest Framework"
echo "🌐 Web Interface: http://localhost:8501"
echo "❌ Press Ctrl+C to stop"
echo ""
echo "========================================"

# Check if Python is available
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Error: Python not found!"
    exit 1
fi

# Check if streamlit is installed
$PYTHON_CMD -c "import streamlit" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Error: Streamlit not installed!"
    echo "Please run: pip install -r requirements.txt"
    exit 1
fi

# Start the web application
$PYTHON_CMD -m streamlit run app.py --server.headless true --server.port 8501 --server.address 0.0.0.0

echo ""
echo "👋 Web interface stopped."
