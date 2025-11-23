# 📦 SkyNote - Package Hoàn Chỉnh

## ✅ Build Thành Công!

Bạn đã có:

### 1. Standalone Executable
- **File**: `dist/SkyNote` (117MB)
- **Loại**: Standalone - KHÔNG CẦN Python
- **Chạy**: `./dist/SkyNote`

### 2. Desktop Application
Để tạo desktop app (mở từ menu):
```bash
./create_desktop_app.sh
```
Chọn option 1 (user) hoặc 2 (system)

### 3. Package Phân Phối
Sau khi chạy `./package.sh`, bạn sẽ có:
- **File**: `SkyNote-standalone-linux-YYYYMMDD.tar.gz`
- **Nội dung**: Executable + README + run script
- **Kích thước**: ~40-50MB (nén)

## 🚀 Cách Phân Phối

### Cho Người Dùng Linux:

**Cách 1: Chia sẻ Executable trực tiếp**
```bash
# Bạn chia sẻ file này:
dist/SkyNote

# Người dùng:
chmod +x SkyNote
./SkyNote
```

**Cách 2: Chia sẻ Package (Khuyên dùng)**
```bash
# Bạn chia sẻ file này:
SkyNote-standalone-linux-*.tar.gz

# Người dùng:
tar -xzf SkyNote-standalone-linux-*.tar.gz
cd SkyNote-standalone
./run.sh
```

**Cách 3: Cài Desktop App**
```bash
# Trên máy người dùng:
tar -xzf SkyNote-standalone-linux-*.tar.gz
cd SkyNote-standalone
./create_desktop_app.sh  # Chọn option 1

# Sau đó mở từ Application Menu
```

## 📋 Checklist Phân Phối

- [x] Build executable thành công
- [ ] Test executable (`./dist/SkyNote`)
- [ ] Tạo package (`./package.sh`)
- [ ] Test package trên máy khác (nếu có)
- [ ] Tạo desktop app (`./create_desktop_app.sh`)
- [ ] Test desktop app (tìm trong menu)

## 📝 Thông Tin Package

- **Executable**: Standalone (không cần Python)
- **Kích thước**: ~117MB (executable), ~40-50MB (package nén)
- **Hệ điều hành**: Linux 64-bit
- **Yêu cầu**: X11/Wayland (thường đã có sẵn)

## 🎯 Sử Dụng

### Trên Máy Của Bạn:
```bash
# Chạy trực tiếp
./dist/SkyNote

# Hoặc tạo desktop app
./create_desktop_app.sh
# Sau đó tìm "SkyNote" trong menu
```

### Cho Người Dùng Khác:
1. Chia sẻ file `SkyNote-standalone-linux-*.tar.gz`
2. Họ extract và chạy `./run.sh`
3. Hoặc họ có thể tạo desktop app để mở từ menu

## 💡 Tips

- Executable có thể copy sang máy khác và chạy trực tiếp
- Database lưu tại `~/.config/SkyNote/skynote.db`
- Mỗi user có database riêng
- Có thể chạy multiple instances

