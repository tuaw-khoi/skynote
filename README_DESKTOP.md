# Tạo Desktop Application cho SkyNote

## Cách Tạo Desktop App (Có thể mở từ Menu)

### Phương Pháp 1: Tự Động (Khuyên dùng)

```bash
./create_desktop_app.sh
```

Script sẽ hỏi bạn:
- **Option 1**: Cài cho user hiện tại (không cần sudo)
  - Location: `~/.local/bin/skynote`
  - Desktop file: `~/.local/share/applications/skynote.desktop`
  
- **Option 2**: Cài cho tất cả users (cần sudo)
  - Location: `/usr/local/bin/skynote`
  - Desktop file: `/usr/share/applications/skynote.desktop`

### Phương Pháp 2: Thủ Công

#### A. Cài cho User hiện tại (không cần sudo)

```bash
# 1. Copy executable
mkdir -p ~/.local/bin
cp dist/SkyNote ~/.local/bin/skynote
chmod +x ~/.local/bin/skynote

# 2. Tạo desktop file
mkdir -p ~/.local/share/applications
cat > ~/.local/share/applications/skynote.desktop << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=SkyNote
Comment=Modern note-taking application
Exec=$HOME/.local/bin/skynote
Icon=skynote
Terminal=false
Categories=Office;TextEditor;
EOF

# 3. Update desktop database
update-desktop-database ~/.local/share/applications

# 4. Thêm vào PATH (nếu chưa có)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

#### B. Cài cho System (cần sudo)

```bash
# 1. Copy executable
sudo cp dist/SkyNote /usr/local/bin/skynote
sudo chmod +x /usr/local/bin/skynote

# 2. Tạo desktop file
sudo cp skynote.desktop /usr/share/applications/
sudo chmod 644 /usr/share/applications/skynote.desktop

# 3. Update desktop database
sudo update-desktop-database /usr/share/applications
```

## Sau Khi Cài Đặt

### Cách Mở SkyNote:

1. **Từ Application Menu:**
   - Nhấn Super/Windows key
   - Tìm "SkyNote"
   - Click để mở

2. **Từ Terminal:**
   ```bash
   skynote
   ```

3. **Từ Desktop:**
   - Nếu có desktop file, double-click để mở

4. **Từ Command Line:**
   ```bash
   /usr/local/bin/skynote  # System install
   # hoặc
   ~/.local/bin/skynote    # User install
   ```

## Kiểm Tra

```bash
# Kiểm tra executable
which skynote

# Kiểm tra desktop file
ls ~/.local/share/applications/skynote.desktop
# hoặc
ls /usr/share/applications/skynote.desktop

# Test chạy
skynote
```

## Gỡ Cài Đặt

### User Installation:
```bash
rm ~/.local/bin/skynote
rm ~/.local/share/applications/skynote.desktop
update-desktop-database ~/.local/share/applications
```

### System Installation:
```bash
sudo rm /usr/local/bin/skynote
sudo rm /usr/share/applications/skynote.desktop
sudo update-desktop-database /usr/share/applications
```

## Troubleshooting

### App không hiện trong menu:
```bash
# Update desktop database
update-desktop-database ~/.local/share/applications

# Hoặc logout/login lại
```

### "Command not found: skynote":
```bash
# Thêm vào PATH
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Hoặc dùng full path
~/.local/bin/skynote
```

### Desktop file không hoạt động:
- Kiểm tra Exec path trong desktop file
- Đảm bảo executable có quyền chạy: `chmod +x skynote`
- Kiểm tra desktop file syntax: `desktop-file-validate skynote.desktop`

