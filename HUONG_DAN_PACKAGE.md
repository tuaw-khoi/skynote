# 📦 Hướng Dẫn Sử Dụng Package SkyNote

## ✅ Package Đã Có Đầy Đủ!

Package `SkyNote-standalone-linux-*.tar.gz` bao gồm:
- ✅ `SkyNote` - Executable chính
- ✅ `run.sh` - Script chạy app
- ✅ `create_desktop_app.sh` - **Script tạo desktop app** ⭐
- ✅ `README.txt` - Hướng dẫn chi tiết

## 🚀 Cách Sử Dụng Cho Người Dùng

### Bước 1: Extract Package
```bash
tar -xzf SkyNote-standalone-linux-*.tar.gz
cd SkyNote-standalone
```

### Bước 2: Chọn Một Trong Hai Cách

#### Cách 1: Chạy Trực Tiếp (Không cần cài)
```bash
./run.sh
# hoặc
./SkyNote
```

#### Cách 2: Tạo Desktop App (Mở từ Menu) ⭐
```bash
./create_desktop_app.sh
```

Script sẽ hỏi:
- **Option 1**: Cài cho user hiện tại (không cần sudo)
- **Option 2**: Cài cho tất cả users (cần sudo)

Sau khi chạy xong:
- 🔍 Tìm "SkyNote" trong Application Menu
- 💻 Hoặc chạy `skynote` từ terminal

## 📋 Chi Tiết Script `create_desktop_app.sh`

Script này sẽ:
1. Copy executable vào `~/.local/bin/skynote` (user) hoặc `/usr/local/bin/skynote` (system)
2. Tạo desktop file tại `~/.local/share/applications/skynote.desktop` (user) hoặc `/usr/share/applications/skynote.desktop` (system)
3. Update desktop database để menu nhận diện app
4. Thêm `~/.local/bin` vào PATH nếu chưa có (user installation)

## 💡 Tips

- **User installation** (option 1): Không cần sudo, chỉ cho user hiện tại
- **System installation** (option 2): Cần sudo, cho tất cả users
- Sau khi cài, nếu không thấy trong menu, logout/login lại
- Có thể chạy `skynote` từ terminal sau khi cài

## 🎯 Tóm Tắt

1. Extract package
2. Chạy `./create_desktop_app.sh`
3. Chọn option 1 (user) hoặc 2 (system)
4. Tìm "SkyNote" trong menu và mở!

