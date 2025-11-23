# Quick Start - SkyNote Standalone

## ✅ Build đã thành công!

Bạn đã có file: `dist/SkyNote` (117MB)

## Bước tiếp theo:

### 1. Test Executable (Kiểm tra)

```bash
# Chạy thử
./dist/SkyNote
```

Nếu chạy được → ✅ OK! Executable hoạt động tốt.

### 2. Tạo Package Phân Phối

```bash
./package.sh
```

Sẽ tạo file: `SkyNote-standalone-linux-YYYYMMDD.tar.gz`

### 3. Chia Sẻ Cho Người Dùng

**Cách 1: Chia sẻ executable trực tiếp**
```bash
# Copy file này cho người dùng
dist/SkyNote

# Người dùng chỉ cần:
chmod +x SkyNote
./SkyNote
```

**Cách 2: Chia sẻ package (khuyên dùng)**
```bash
# Sau khi chạy ./package.sh
# Chia sẻ file: SkyNote-standalone-linux-*.tar.gz

# Người dùng:
tar -xzf SkyNote-standalone-linux-*.tar.gz
cd SkyNote-standalone
./run.sh
```

## Lưu Ý

- ✅ Executable này **KHÔNG CẦN Python** để chạy
- ✅ **KHÔNG CẦN** cài PyQt6 hay dependencies
- ✅ Chỉ cần Linux 64-bit và X11/Wayland
- ✅ Có thể copy sang máy khác và chạy trực tiếp

## Test Trên Máy Khác

1. Copy `dist/SkyNote` sang máy khác (USB, network, etc.)
2. Chạy: `./SkyNote`
3. Nếu lỗi về thư viện, cài: `sudo ./install_dependencies.sh`

## Kích Thước

- Executable: 117MB (bao gồm Python + PyQt6 + tất cả)
- Package: ~40-50MB (nén)

