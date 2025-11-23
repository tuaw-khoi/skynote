# Hướng Dẫn Đóng Gói SkyNote cho Linux

## Yêu Cầu

- Python 3.8+
- PyQt6
- PyInstaller
- Linux (64-bit)

## Cài Đặt Dependencies

### 1. System Dependencies
```bash
sudo ./install_dependencies.sh
```

### 2. Python Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Đóng Gói

### Cách 1: Build Executable
```bash
./build.sh
```

Executable sẽ được tạo tại: `dist/SkyNote`

### Cách 2: Cài Đặt System-wide
```bash
# Build trước
./build.sh

# Cài đặt
sudo ./install.sh
```

Sau khi cài đặt, có thể chạy:
- Từ terminal: `skynote`
- Từ application menu: Tìm "SkyNote"

### Cách 3: Tạo Portable Package
```bash
./package.sh
```

Sẽ tạo file `SkyNote-portable-linux.tar.gz` có thể:
- Extract và chạy trên bất kỳ Linux nào
- Không cần cài đặt
- Chạy bằng: `./run.sh` hoặc `./SkyNote`

## Cấu Trúc Package

```
SkyNote-portable/
├── SkyNote          # Executable
├── run.sh           # Script chạy
└── README.txt       # Hướng dẫn
```

## Data Storage

- Database: `~/.config/SkyNote/skynote.db`
- Settings: `~/.config/SkyNote/`

## Troubleshooting

### Lỗi: "libQt6Core.so.6: cannot open shared object file"
```bash
sudo ./install_dependencies.sh
```

### Lỗi: "No module named 'PyQt6'"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Build quá lớn
Có thể dùng `--onedir` thay vì `--onefile` để giảm kích thước:
```bash
pyinstaller --onedir --windowed --name SkyNote main.py
```

## Tạo .deb Package (Advanced)

Nếu muốn tạo .deb package cho Debian/Ubuntu:

```bash
# Cần: dpkg-deb
mkdir -p skynote-deb/usr/local/bin
mkdir -p skynote-deb/usr/share/applications
cp dist/SkyNote skynote-deb/usr/local/bin/skynote
cp skynote.desktop skynote-deb/usr/share/applications/

# Tạo control file
mkdir -p skynote-deb/DEBIAN
cat > skynote-deb/DEBIAN/control << EOF
Package: skynote
Version: 1.0.0
Section: office
Priority: optional
Architecture: amd64
Maintainer: Your Name <your.email@example.com>
Description: Modern note-taking application
 SkyNote is a feature-rich note-taking application with:
 - Rich text editing
 - Tags and categories
 - Search functionality
 - Reminders
 - Export/Import
EOF

# Build .deb
dpkg-deb --build skynote-deb skynote_1.0.0_amd64.deb
```

## Notes

- Executable sẽ tự động tìm và load các module từ thư mục hiện tại
- Database và settings được lưu trong `~/.config/SkyNote/`
- Có thể chạy multiple instances (mỗi instance có database riêng nếu dùng db_path khác)

