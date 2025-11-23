#!/bin/bash
# Script tạo desktop application cho SkyNote
# Cho phép mở app từ menu/desktop

set -e

echo "=========================================="
echo "Tạo Desktop Application cho SkyNote"
echo "=========================================="

# Check if executable exists
if [ ! -f "dist/SkyNote" ]; then
    echo "Error: dist/SkyNote not found!"
    echo "Please build first: ./build.sh"
    exit 1
fi

# Ask for installation type
echo ""
echo "Chọn phương thức cài đặt:"
echo "  1) User installation (chỉ cho user hiện tại) - Không cần sudo"
echo "  2) System installation (cho tất cả users) - Cần sudo"
echo ""
read -p "Chọn (1 hoặc 2): " choice

if [ "$choice" = "1" ]; then
    # User installation
    BIN_DIR="$HOME/.local/bin"
    DESKTOP_DIR="$HOME/.local/share/applications"
    ICON_DIR="$HOME/.local/share/icons"
    
    echo ""
    echo "Installing for current user only..."
    echo "Location: $HOME/.local"
    
    # Create directories
    mkdir -p "$BIN_DIR"
    mkdir -p "$DESKTOP_DIR"
    mkdir -p "$ICON_DIR"
    
    # Install executable
    echo "Installing executable..."
    cp dist/SkyNote "$BIN_DIR/skynote"
    chmod +x "$BIN_DIR/skynote"
    
    # Create desktop file
    echo "Creating desktop file..."
    DESKTOP_FILE="$DESKTOP_DIR/skynote.desktop"
    cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=SkyNote
GenericName=Note Taking
Comment=Modern note-taking application with rich text editing, tags, categories, and reminders
Exec=$BIN_DIR/skynote
Icon=skynote
Terminal=false
Categories=Office;TextEditor;Utility;
Keywords=note;notes;editor;text;writing;reminder;
StartupNotify=true
MimeType=text/plain;
EOF
    chmod 644 "$DESKTOP_FILE"
    
    # Update desktop database
    echo "Updating desktop database..."
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
    
    # Add to PATH if not already
    if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
        echo ""
        echo "Adding ~/.local/bin to PATH..."
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
        export PATH="$HOME/.local/bin:$PATH"
    fi
    
elif [ "$choice" = "2" ]; then
    # System installation
    if [ "$EUID" -ne 0 ]; then
        echo ""
        echo "System installation requires sudo. Running with sudo..."
        sudo bash "$0" system
        exit 0
    fi
    
    BIN_DIR="/usr/local/bin"
    DESKTOP_DIR="/usr/share/applications"
    ICON_DIR="/usr/share/icons/hicolor"
    
    echo ""
    echo "Installing system-wide..."
    
    # Create directories
    mkdir -p "$BIN_DIR"
    mkdir -p "$DESKTOP_DIR"
    mkdir -p "$ICON_DIR"
    
    # Install executable
    echo "Installing executable..."
    cp dist/SkyNote "$BIN_DIR/skynote"
    chmod +x "$BIN_DIR/skynote"
    
    # Create desktop file
    echo "Creating desktop file..."
    DESKTOP_FILE="$DESKTOP_DIR/skynote.desktop"
    cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=SkyNote
GenericName=Note Taking
Comment=Modern note-taking application with rich text editing, tags, categories, and reminders
Exec=$BIN_DIR/skynote
Icon=skynote
Terminal=false
Categories=Office;TextEditor;Utility;
Keywords=note;notes;editor;text;writing;reminder;
StartupNotify=true
MimeType=text/plain;
EOF
    chmod 644 "$DESKTOP_FILE"
    
    # Update desktop database
    echo "Updating desktop database..."
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
    
else
    echo "Invalid choice. Exiting."
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ Desktop Application đã được tạo!"
echo "=========================================="
echo ""
echo "SkyNote đã được cài đặt tại:"
echo "  - Executable: $BIN_DIR/skynote"
echo "  - Desktop file: $DESKTOP_FILE"
echo ""
echo "Bạn có thể mở SkyNote bằng cách:"
echo "  1. 🔍 Tìm 'SkyNote' trong Application Menu (nhấn Super/Windows key)"
echo "  2. 💻 Chạy từ terminal: skynote"
echo "  3. 📁 Double-click desktop file (nếu có)"
echo ""
echo "Để gỡ cài đặt:"
if [ "$choice" = "1" ]; then
    echo "  rm $BIN_DIR/skynote"
    echo "  rm $DESKTOP_FILE"
    echo "  update-desktop-database $DESKTOP_DIR"
else
    echo "  sudo rm $BIN_DIR/skynote"
    echo "  sudo rm $DESKTOP_FILE"
    echo "  sudo update-desktop-database $DESKTOP_DIR"
fi
echo ""
echo "💡 Tip: Nếu không thấy trong menu, logout/login lại hoặc chạy:"
if [ "$choice" = "1" ]; then
    echo "  update-desktop-database $DESKTOP_DIR"
else
    echo "  sudo update-desktop-database $DESKTOP_DIR"
fi
echo ""
