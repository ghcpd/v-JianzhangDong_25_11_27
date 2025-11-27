#!/bin/bash

# setup.sh - Environment setup script for Linux/macOS

echo "Setting up environment for security audit project..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "Python version:"
python3 --version

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Create logs directory
echo "Creating logs directory..."
mkdir -p logs

# Set environment variables (example - should be customized)
echo "Setting up environment variables..."
export THIRD_PARTY_API_KEY="test_api_key"
export DB_PASSWORD="test_password"
export JWT_SECRET="test_jwt_secret"

echo ""
echo "Setup complete!"
echo "To activate the virtual environment manually, run: source venv/bin/activate"
echo "To run tests, execute: ./run_test.sh"
