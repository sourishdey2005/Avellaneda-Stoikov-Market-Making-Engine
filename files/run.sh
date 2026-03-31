#!/bin/bash

# Avellaneda-Stoikov Market Making Engine - Quick Start Script
# This script sets up and runs the entire application

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Avellaneda-Stoikov Market Making Engine - Quick Start    ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python installation
echo "✓ Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python3 not found. Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | grep -oP '(?<=Python )\d.\d')
echo "  Found Python $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "✓ Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "  Virtual environment created"
else
    echo "  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null
echo "  Virtual environment activated"
echo ""

# Upgrade pip
echo "✓ Upgrading pip..."
pip install --upgrade pip --quiet
echo "  pip upgraded"
echo ""

# Install requirements
echo "✓ Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt --quiet
    echo "  Dependencies installed successfully"
else
    echo "✗ requirements.txt not found"
    exit 1
fi
echo ""

# Run Streamlit
echo "╔════════════════════════════════════════════════════════════╗"
echo "║              Starting Streamlit Application                 ║"
echo "║              Open: http://localhost:8501                    ║"
echo "║              Press CTRL+C to stop                           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

streamlit run avellaneda_stoikov_mm.py
