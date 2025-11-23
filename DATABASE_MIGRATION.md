# Database Migration - SkyNote

## ✅ Đã Hoàn Thành

### 1. Database System (SQLite)
- ✅ Tạo `database.py` với đầy đủ CRUD operations
- ✅ Tạo `models.py` với Note, Tag, Category models
- ✅ Database tự động tạo tại `~/.config/SkyNote/skynote.db`
- ✅ Indexes cho performance tốt hơn

### 2. Tích Hợp Vào Main Window
- ✅ Chuyển từ file-based sang database-based
- ✅ Notes được lưu tự động vào database
- ✅ Load notes từ database khi khởi động
- ✅ Auto-save khi đóng app
- ✅ Giữ backward compatibility - vẫn có thể import files từ filesystem

### 3. Tính Năng Database

#### Notes:
- Create, Read, Update, Delete notes
- Soft delete (trash) và restore
- Search notes (title và content)
- Filter by category
- Favorites support
- Word count tracking
- Created/Updated timestamps

#### Tags:
- Create tags
- Add/remove tags to notes
- Many-to-many relationship
- Tag colors

#### Categories:
- Create categories/folders
- Hierarchical categories (parent-child)
- Category colors
- Filter notes by category

## 📝 Cách Sử Dụng

### Tạo Note Mới
- `Ctrl+N` hoặc File → New
- Note được lưu tự động vào database

### Lưu Note
- `Ctrl+S` - Lưu vào database (auto-save)
- `Ctrl+Shift+S` - Export ra file

### Mở File
- `Ctrl+O` - Mở file từ filesystem và import vào database

### Tìm Kiếm
- Database có sẵn method `search_notes(query)` - sẽ tích hợp vào UI sau

## 🔄 Migration Từ File-Based

App vẫn hỗ trợ mở files từ filesystem. Khi bạn mở một file:
1. File được đọc từ filesystem
2. Tự động import vào database
3. Lần sau sẽ load từ database

## 📊 Database Schema

```sql
notes:
  - id (PRIMARY KEY)
  - title
  - content
  - created_at
  - updated_at
  - is_favorite
  - is_deleted
  - category_id (FOREIGN KEY)
  - word_count

tags:
  - id (PRIMARY KEY)
  - name (UNIQUE)
  - color

categories:
  - id (PRIMARY KEY)
  - name (UNIQUE)
  - parent_id (FOREIGN KEY)
  - color
  - created_at

note_tags:
  - note_id (FOREIGN KEY)
  - tag_id (FOREIGN KEY)
  - PRIMARY KEY (note_id, tag_id)
```

## 🚀 Next Steps

1. ✅ Database system - DONE
2. ⏭️ Rich text editor
3. ⏭️ Tags UI
4. ⏭️ Categories UI
5. ⏭️ Search UI
6. ⏭️ Trash/Recycle bin UI

## 💡 Notes

- Database file location: `~/.config/SkyNote/skynote.db`
- Backup database file để restore sau này
- Database được tạo tự động lần đầu chạy app

