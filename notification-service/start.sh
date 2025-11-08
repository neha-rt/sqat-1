#!/bin/bash

# Quick Start Script for Notification Service

echo "==================================="
echo "Notification Service - Quick Start"
echo "==================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo "✓ Dependencies installed"

# Run the service
echo ""
echo "==================================="
echo "Starting Notification Service..."
echo "==================================="
echo ""
echo "API Documentation: http://localhost:5005/api/docs"
echo "Health Check: http://localhost:5005/health"
echo "Metrics: http://localhost:5005/metrics"
echo ""
echo "Press Ctrl+C to stop the service"
echo ""

python -m app.main
