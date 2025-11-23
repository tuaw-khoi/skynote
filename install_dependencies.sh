#!/bin/bash
# Install system dependencies for SkyNote

echo "Installing system dependencies for PyQt6..."

sudo apt-get update
sudo apt-get install -y \
    libxcb-cursor0 \
    libxcb-xinerama0 \
    libxcb-xfixes0 \
    libxcb-render-util0 \
    libxcb-image0 \
    libxcb-icccm4 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-shape0 \
    libxcb-sync1 \
    libxkbcommon-x11-0

echo "System dependencies installed!"
echo "Now you can run: python main.py"

