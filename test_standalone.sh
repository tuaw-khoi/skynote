#!/bin/bash
# Test script để verify standalone executable có thể chạy

echo "=========================================="
echo "Testing SkyNote Standalone Executable"
echo "=========================================="

if [ ! -f "dist/SkyNote" ]; then
    echo "Error: dist/SkyNote not found!"
    echo "Please build first: ./build.sh"
    exit 1
fi

echo "Checking executable..."
file dist/SkyNote

echo ""
echo "File size:"
ls -lh dist/SkyNote

echo ""
echo "Checking dependencies (should be self-contained)..."
ldd dist/SkyNote 2>/dev/null | head -20 || echo "Note: Some dependencies may be bundled inside"

echo ""
echo "=========================================="
echo "To test run:"
echo "  ./dist/SkyNote"
echo ""
echo "Or copy to another machine and run:"
echo "  cp dist/SkyNote /path/to/other/machine/"
echo "  chmod +x /path/to/other/machine/SkyNote"
echo "  /path/to/other/machine/SkyNote"
echo "=========================================="

