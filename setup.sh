#!/bin/bash

# Setup script for Linux/macOS environments
# This script sets up the Python environment and installs dependencies

set -e

echo "========================================="
echo "Security Audit - Environment Setup"
echo "========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Python version:"
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

# Set environment variables for testing
export THIRD_PARTY_API_KEY="test_api_key_123"
export DB_PASSWORD="test_password_456"
export JWT_SECRET="test_jwt_secret_789"
export ALLOWED_DOMAINS="example.com,api.example.com"

echo "========================================="
echo "Setup completed successfully!"
echo "========================================="
echo ""
echo "To activate the virtual environment manually, run:"
echo "  source venv/bin/activate"
echo ""
echo "Environment variables have been set for this session."
