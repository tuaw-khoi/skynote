# Changelog - SkyNote

## Version 2.0 - Complete Note-Taking App

### ✅ Đã Hoàn Thành

#### 1. Database System
- ✅ SQLite database với đầy đủ CRUD operations
- ✅ Models: Note, Tag, Category, NoteTag
- ✅ Auto-create database tại `~/.config/SkyNote/skynote.db`
- ✅ Indexes cho performance tốt

#### 2. Rich Text Editor
- ✅ Thay QPlainTextEdit bằng RichEditor (QTextEdit)
- ✅ Formatting toolbar với:
  - Bold, Italic, Underline (Ctrl+B, Ctrl+I, Ctrl+U)
  - Font family và size selection
  - Text color
  - Headings (H1-H6)
  - Bullet lists và numbered lists
  - Text alignment (left, center, right)

#### 3. Tags System
- ✅ Create và manage tags
- ✅ Add/remove tags to notes
- ✅ Tag colors
- ✅ Tags widget trong sidebar tab
- ✅ Filter notes by tags

#### 4. Categories System
- ✅ Hierarchical categories (folders)
- ✅ Create categories với parent-child relationship
- ✅ Category colors
- ✅ Categories tree widget trong sidebar
- ✅ Filter notes by category

#### 5. Search Functionality
- ✅ Full-text search trong notes
- ✅ Search widget với filters:
  - Favorites only
  - Filter by category
- ✅ Real-time search results
- ✅ Search tab trong sidebar

#### 6. Favorites
- ✅ Star/unstar notes (Ctrl+F)
- ✅ Visual indicator (⭐) trong sidebar
- ✅ Filter favorites

#### 7. Trash/Recycle Bin
- ✅ Soft delete notes
- ✅ Restore deleted notes
- ✅ Permanent delete option

#### 8. Export Functionality
- ✅ Export single note:
  - Text (.txt)
  - HTML (.html)
  - Markdown (.md)
- ✅ Export multiple notes
- ✅ Export với metadata

#### 9. Templates
- ✅ 8 pre-built templates:
  - Meeting Notes
  - Todo List
  - Journal Entry
  - Recipe
  - Project Plan
  - Book Notes
  - Daily Standup
  - Brainstorm
- ✅ Create note from template
- ✅ Template variables (date, time, title)

#### 10. UI Improvements
- ✅ Tabbed sidebar với 4 tabs:
  - Notes
  - Search
  - Categories
  - Tags
- ✅ Formatting toolbar
- ✅ Better status bar với word count
- ✅ Improved note list display

### 📝 Keyboard Shortcuts

#### File Operations
- `Ctrl+N`: New note
- `Ctrl+O`: Open file (import to database)
- `Ctrl+S`: Save note
- `Ctrl+Shift+S`: Export note
- `Ctrl+W`: Close note
- `Ctrl+E`: Export current note

#### Edit Operations
- `Ctrl+Z`: Undo
- `Ctrl+Y`: Redo
- `Ctrl+C`: Copy
- `Ctrl+V`: Paste
- `Ctrl+X`: Cut
- `Ctrl+A`: Select All

#### Formatting
- `Ctrl+B`: Bold
- `Ctrl+I`: Italic
- `Ctrl+U`: Underline

#### Note Operations
- `Ctrl+F`: Toggle favorite
- `Ctrl+Delete`: Delete note

#### View Operations
- `Ctrl++` or `Ctrl+=`: Zoom in
- `Ctrl+-`: Zoom out
- `Ctrl+0`: Reset zoom
- `F9`: Toggle sidebar
- `F10`: Toggle theme

### 🗂️ Files Structure

```
skynote/
├── main.py
├── requirements.txt
├── skynote/
│   ├── __init__.py
│   ├── main_window.py      # Main window (updated)
│   ├── rich_editor.py      # Rich text editor (NEW)
│   ├── toolbar.py          # Formatting toolbar (NEW)
│   ├── database.py         # Database manager (NEW)
│   ├── models.py           # Data models (NEW)
│   ├── tags_widget.py      # Tags widget (NEW)
│   ├── categories_widget.py # Categories widget (NEW)
│   ├── search_widget.py    # Search widget (NEW)
│   ├── export.py           # Export functionality (NEW)
│   ├── templates.py        # Templates (NEW)
│   ├── editor.py           # (kept for compatibility)
│   ├── theme.py
│   └── settings.py
```

### 🚀 Cách Sử Dụng

1. **Tạo Note Mới**: `Ctrl+N` hoặc File → New
2. **Từ Template**: Note → New from Template
3. **Format Text**: Sử dụng formatting toolbar hoặc shortcuts
4. **Thêm Tags**: Vào tab Tags, double-click tag để add vào note hiện tại
5. **Tạo Category**: Vào tab Categories, nhập tên và click Add
6. **Tìm Kiếm**: Vào tab Search, nhập từ khóa
7. **Favorite**: `Ctrl+F` hoặc Note → Favorite
8. **Export**: `Ctrl+E` hoặc Note → Export

### 📊 Database Schema

- **notes**: id, title, content, created_at, updated_at, is_favorite, is_deleted, category_id, word_count
- **tags**: id, name, color
- **categories**: id, name, parent_id, color, created_at
- **note_tags**: note_id, tag_id (many-to-many)

### 🎯 Next Steps (Future)

- [ ] Markdown preview mode
- [ ] Image attachments
- [ ] Version history
- [ ] Auto-backup
- [ ] More themes
- [ ] Customizable shortcuts
- [ ] Note encryption
- [ ] Cloud sync

### 🐛 Known Issues

- Rich text formatting được lưu dưới dạng plain text trong database (cần HTML storage)
- Templates có thể cần customization
- Search có thể cần full-text search engine cho performance tốt hơn

### 📝 Notes

- Database tự động tạo lần đầu chạy
- Backup database file tại `~/.config/SkyNote/skynote.db`
- Tất cả notes được lưu trong database, không còn file-based

