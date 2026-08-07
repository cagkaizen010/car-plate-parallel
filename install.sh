#!/bin/bash

echo "Starting installation for project dependencies..."

sudo apt-get update
sudo apt install unzip


# Setup venv
echo "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate


# Install Python dependencies
echo "Installing Python packages..."
pip install -r requirements.txt

# Downloading dataset

echo "Downloading dataset..."
curl -L -o ./car-plate-detection.zip https://www.kaggle.com/api/v1/datasets/download/andrewmvd/car-plate-detection && \
unzip -q ./car-plate-detection.zip -d . && \
rm -rf ./annotations ./car-plate-detection.zip