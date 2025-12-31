#!/bin/bash

# Setup script for backend with pydantic-core fix

echo "Setting up Python virtual environment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

echo "Upgrading pip, setuptools, and wheel..."
pip install --upgrade pip setuptools wheel

echo "Installing dependencies..."
# Try installing with upgraded pip first
pip install -r requirements.txt

# If that fails, try installing pydantic separately
if [ $? -ne 0 ]; then
    echo "Standard installation failed. Trying alternative approach..."
    pip install --upgrade pip
    pip install pydantic --no-build-isolation || pip install --pre pydantic
    pip install -r requirements.txt
fi

echo "Setup complete!"
echo "To activate the virtual environment, run: source venv/bin/activate"

