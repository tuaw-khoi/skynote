# Hướng Dẫn Phân Phối SkyNote

## Standalone Executable

SkyNote được build thành **standalone executable** - nghĩa là:
- ✅ **KHÔNG CẦN** cài Python
- ✅ **KHÔNG CẦN** cài PyQt6
- ✅ **KHÔNG CẦN** cài bất kỳ dependency nào
- ✅ Chỉ cần file executable là chạy được!

## Build Standalone Executable

```bash
./build.sh
```

Sẽ tạo file: `dist/SkyNote` (khoảng 50-100MB)

## Tạo Package Phân Phối

```bash
./package.sh
```

Sẽ tạo file: `SkyNote-standalone-linux-YYYYMMDD.tar.gz`

## Phân Phối Cho Người Dùng

### Cách 1: Chia sẻ file executable
```bash
# Build
./build.sh

# Chia sẻ file này
dist/SkyNote
```

Người dùng chỉ cần:
```bash
chmod +x SkyNote
./SkyNote
```

### Cách 2: Chia sẻ package (khuyên dùng)
```bash
# Tạo package
./package.sh

# Chia sẻ file này
SkyNote-standalone-linux-YYYYMMDD.tar.gz
```

Người dùng:
```bash
# Extract
tar -xzf SkyNote-standalone-linux-YYYYMMDD.tar.gz
cd SkyNote-standalone

# Chạy
./run.sh
```

## Yêu Cầu Hệ Thống (Người Dùng)

### Tối thiểu:
- Linux 64-bit (Ubuntu, Debian, Fedora, Arch, etc.)
- X11 hoặc Wayland display server
- Các thư viện X11 cơ bản (thường đã có sẵn)

### Nếu thiếu thư viện X11:
```bash
# Ubuntu/Debian
sudo apt-get install libxcb-cursor0 libxcb-xinerama0 libxcb-xfixes0

# Fedora
sudo dnf install libxcb

# Arch
sudo pacman -S libxcb
```

## Test Trên Máy Khác

1. Copy file `dist/SkyNote` sang máy khác
2. Chạy: `./SkyNote`
3. Nếu lỗi về thư viện, cài các thư viện X11 cần thiết

## Kích Thước

- Executable: ~50-100MB (bao gồm Python + PyQt6 + tất cả dependencies)
- Package: ~50-100MB (nén ~20-40MB)

## Lưu Ý

- Executable chỉ chạy trên Linux 64-bit
- Cần cùng kiến trúc CPU (x86_64/amd64)
- Database và settings lưu tại `~/.config/SkyNote/`

## Troubleshooting

### Lỗi: "cannot execute binary file"
→ Executable không đúng kiến trúc. Cần build trên máy Linux 64-bit.

### Lỗi: "libQt6Core.so.6: cannot open shared object file"
→ Thiếu thư viện X11. Chạy `sudo ./install_dependencies.sh` trên máy người dùng.

### Executable quá lớn
→ Có thể dùng `--onedir` thay vì `--onefile` để giảm kích thước:
```bash
pyinstaller --onedir --windowed --name SkyNote main.py
```

