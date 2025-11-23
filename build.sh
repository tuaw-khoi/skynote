#!/bin/bash
# Build script for SkyNote - Tạo STANDALONE executable (không cần Python)
# PyInstaller sẽ bundle tất cả dependencies vào 1 file executable

set -e  # Exit on error

echo "=========================================="
echo "Building SkyNote Standalone Executable"
echo "=========================================="
echo "This will create a standalone executable that"
echo "doesn't require Python or any dependencies!"
echo ""

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

source venv/bin/activate

# Check PyInstaller
if ! command -v pyinstaller &> /dev/null; then
    echo "PyInstaller not found. Installing..."
    pip install pyinstaller
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist *.spec __pycache__

# Create icon directory if needed
mkdir -p resources

# Build with PyInstaller - Standalone mode
echo ""
echo "Building standalone executable (this may take a few minutes)..."
echo ""

pyinstaller \
    --name SkyNote \
    --onefile \
    --windowed \
    --noconsole \
    --clean \
    --noconfirm \
    \
    --add-data "skynote:skynote" \
    \
    --hidden-import PyQt6.QtCore \
    --hidden-import PyQt6.QtGui \
    --hidden-import PyQt6.QtWidgets \
    --hidden-import PyQt6.QtDBus \
    --hidden-import sqlite3 \
    \
    --collect-all PyQt6 \
    --collect-all PyQt6.QtCore \
    --collect-all PyQt6.QtGui \
    --collect-all PyQt6.QtWidgets \
    \
    --exclude-module tkinter \
    --exclude-module matplotlib \
    --exclude-module numpy \
    --exclude-module pandas \
    \
    main.py

# Check if build was successful
if [ -f "dist/SkyNote" ]; then
    # Make executable
    chmod +x dist/SkyNote
    
    # Get file size
    SIZE=$(du -h dist/SkyNote | cut -f1)
    
    echo ""
    echo "=========================================="
    echo "✅ Build successful!"
    echo "=========================================="
    echo "Executable: $(pwd)/dist/SkyNote"
    echo "Size: $SIZE"
    echo ""
    echo "This is a STANDALONE executable that includes:"
    echo "  ✓ Python interpreter"
    echo "  ✓ PyQt6 libraries"
    echo "  ✓ All dependencies"
    echo ""
    echo "Users can run it WITHOUT installing Python!"
    echo ""
    echo "To test:"
    echo "  ./dist/SkyNote"
    echo ""
    echo "To create distributable package:"
    echo "  ./package.sh"
    echo ""
else
    echo ""
    echo "❌ Build failed! Check errors above."
    exit 1
fi
