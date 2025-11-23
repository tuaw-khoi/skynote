#!/bin/bash
# Installation script for SkyNote

set -e

echo "=========================================="
echo "Installing SkyNote"
echo "=========================================="

# Check if running as root for system installation
if [ "$EUID" -ne 0 ]; then 
    echo "This script needs root privileges to install system-wide."
    echo "Please run: sudo ./install.sh"
    exit 1
fi

# Check if executable exists
if [ ! -f "dist/SkyNote" ]; then
    echo "Error: dist/SkyNote not found!"
    echo "Please build first: ./build.sh"
    exit 1
fi

# Install executable
echo "Installing executable to /usr/local/bin..."
cp dist/SkyNote /usr/local/bin/skynote
chmod +x /usr/local/bin/skynote

# Install desktop file
echo "Installing desktop file..."
mkdir -p /usr/share/applications
cp skynote.desktop /usr/share/applications/skynote.desktop
chmod 644 /usr/share/applications/skynote.desktop

# Update desktop database
echo "Updating desktop database..."
update-desktop-database /usr/share/applications/ 2>/dev/null || true

echo ""
echo "=========================================="
echo "✅ Installation complete!"
echo "=========================================="
echo "SkyNote has been installed to:"
echo "  - Executable: /usr/local/bin/skynote"
echo "  - Desktop file: /usr/share/applications/skynote.desktop"
echo ""
echo "You can now run SkyNote from:"
echo "  - Terminal: skynote"
echo "  - Application menu: Search for 'SkyNote'"
echo ""

