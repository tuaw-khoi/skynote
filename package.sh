#!/bin/bash
# Package SkyNote as standalone portable package
# Tạo package có thể chạy trên bất kỳ Linux nào mà không cần Python

set -e

echo "=========================================="
echo "Packaging SkyNote Standalone"
echo "=========================================="

# Build first
if [ ! -f "dist/SkyNote" ]; then
    echo "Building first..."
    ./build.sh
fi

# Create package directory
PACKAGE_DIR="SkyNote-standalone"
rm -rf "$PACKAGE_DIR"
mkdir -p "$PACKAGE_DIR"

# Copy executable
echo "Creating standalone package..."
cp dist/SkyNote "$PACKAGE_DIR/"
chmod +x "$PACKAGE_DIR/SkyNote"

# Create run script
cat > "$PACKAGE_DIR/run.sh" << 'EOF'
#!/bin/bash
# Run SkyNote standalone

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
./SkyNote "$@"
EOF
chmod +x "$PACKAGE_DIR/run.sh"

# Create desktop app installer script
cat > "$PACKAGE_DIR/create_desktop_app.sh" << 'EOF'
#!/bin/bash
# Script tạo desktop application cho SkyNote từ package
# Cho phép mở app từ menu/desktop

set -e

echo "=========================================="
echo "Tạo Desktop Application cho SkyNote"
echo "=========================================="

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXECUTABLE="$SCRIPT_DIR/SkyNote"

if [ ! -f "$EXECUTABLE" ]; then
    echo "Error: SkyNote executable not found!"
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
    
    echo ""
    echo "Installing for current user only..."
    echo "Location: $HOME/.local"
    
    # Create directories
    mkdir -p "$BIN_DIR"
    mkdir -p "$DESKTOP_DIR"
    
    # Install executable (copy or symlink)
    echo "Installing executable..."
    cp "$EXECUTABLE" "$BIN_DIR/skynote"
    chmod +x "$BIN_DIR/skynote"
    
    # Create desktop file
    echo "Creating desktop file..."
    DESKTOP_FILE="$DESKTOP_DIR/skynote.desktop"
    cat > "$DESKTOP_FILE" << DESKTOP_EOF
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
DESKTOP_EOF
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
        sudo bash "$0"
        exit 0
    fi
    
    BIN_DIR="/usr/local/bin"
    DESKTOP_DIR="/usr/share/applications"
    
    echo ""
    echo "Installing system-wide..."
    
    # Create directories
    mkdir -p "$BIN_DIR"
    mkdir -p "$DESKTOP_DIR"
    
    # Install executable
    echo "Installing executable..."
    cp "$EXECUTABLE" "$BIN_DIR/skynote"
    chmod +x "$BIN_DIR/skynote"
    
    # Create desktop file
    echo "Creating desktop file..."
    DESKTOP_FILE="$DESKTOP_DIR/skynote.desktop"
    cat > "$DESKTOP_FILE" << DESKTOP_EOF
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
DESKTOP_EOF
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
echo ""
echo "💡 Tip: Nếu không thấy trong menu, logout/login lại hoặc chạy:"
if [ "$choice" = "1" ]; then
    echo "  update-desktop-database $DESKTOP_DIR"
else
    echo "  sudo update-desktop-database $DESKTOP_DIR"
fi
echo ""
EOF
chmod +x "$PACKAGE_DIR/create_desktop_app.sh"

# Create README
cat > "$PACKAGE_DIR/README.txt" << 'EOF'
SkyNote - Standalone Executable
================================

Đây là phiên bản STANDALONE - KHÔNG CẦN CÀI PYTHON!

═══════════════════════════════════════════════════════════
CÁCH SỬ DỤNG:
═══════════════════════════════════════════════════════════

1. CHẠY TRỰC TIẾP:
   ./run.sh
   hoặc
   ./SkyNote

2. TẠO DESKTOP APP (Mở từ Menu):
   ./create_desktop_app.sh
   
   Sau đó tìm "SkyNote" trong Application Menu để mở!

═══════════════════════════════════════════════════════════
YÊU CẦU HỆ THỐNG:
═══════════════════════════════════════════════════════════
- Linux (64-bit)
- X11 hoặc Wayland display server
- Các thư viện X11 cơ bản (thường đã có sẵn)

═══════════════════════════════════════════════════════════
DỮ LIỆU:
═══════════════════════════════════════════════════════════
- Notes: ~/.config/SkyNote/skynote.db
- Settings: ~/.config/SkyNote/

═══════════════════════════════════════════════════════════
LƯU Ý:
═══════════════════════════════════════════════════════════
✅ Có thể copy thư mục này sang máy khác và chạy trực tiếp!
✅ Không cần cài Python, PyQt6 hay bất kỳ dependency nào.
✅ Chạy ./create_desktop_app.sh để tạo desktop app.

═══════════════════════════════════════════════════════════
ENGLISH:
═══════════════════════════════════════════════════════════
This is a STANDALONE version - NO PYTHON REQUIRED!

To run:
  ./run.sh
  or
  ./SkyNote

To create desktop app (open from menu):
  ./create_desktop_app.sh
  Then search for "SkyNote" in Application Menu!

System Requirements:
- Linux (64-bit)
- X11 or Wayland display server
- Basic X11 libraries (usually pre-installed)

Data Location:
- Notes: ~/.config/SkyNote/skynote.db
- Settings: ~/.config/SkyNote/

You can copy this folder to another machine and run directly!
No need to install Python, PyQt6 or any dependencies.
EOF

# Create archive
echo "Creating archive..."
VERSION=$(date +%Y%m%d)
ARCHIVE_NAME="SkyNote-standalone-linux-${VERSION}.tar.gz"
tar -czf "$ARCHIVE_NAME" "$PACKAGE_DIR"

echo ""
echo "=========================================="
echo "✅ Standalone package created!"
echo "=========================================="
echo "Package: $ARCHIVE_NAME"
echo "Size: $(du -h "$ARCHIVE_NAME" | cut -f1)"
echo ""
echo "Package contents:"
echo "  - SkyNote (standalone executable)"
echo "  - run.sh (run script)"
echo "  - README.txt (instructions)"
echo ""
echo "To distribute:"
echo "  1. Share the file: $ARCHIVE_NAME"
echo "  2. Users extract: tar -xzf $ARCHIVE_NAME"
echo "  3. Users run: cd SkyNote-standalone && ./run.sh"
echo ""
echo "✅ Users DON'T need Python or any dependencies!"
echo ""

