# SkyNote - Complete Note-Taking App

A modern, full-featured note-taking application built with Python and PyQt6 for Ubuntu.

## ✨ Features

### Core Features
✅ **Database-based storage** - SQLite database for all notes
✅ **Rich text editing** - Bold, italic, underline, lists, headings, colors
✅ **Formatting toolbar** - Easy access to all formatting options
✅ **Multi-note management** - Open and manage multiple notes
✅ **Dark/Light theme** switching (F10) - applies instantly
✅ **Session restore** - remembers open notes, window size, theme, sidebar state
✅ **Zoom in/out/reset** (Ctrl++, Ctrl+-, Ctrl+0)
✅ **Full undo/redo** support
✅ **Status bar** - shows note title, saved/unsaved status, cursor position, word count

### Organization
✅ **Tags system** - Create tags, add to notes, filter by tags
✅ **Categories/Folders** - Hierarchical organization with tree view
✅ **Favorites** - Star important notes (Ctrl+F)
✅ **Search** - Full-text search with filters (favorites, categories)
✅ **Trash/Recycle bin** - Soft delete with restore capability

### Productivity
✅ **Templates** - 8 pre-built templates (Meeting, Todo, Journal, Recipe, etc.)
✅ **Export** - Export notes to TXT, HTML, Markdown (Ctrl+E)
✅ **Import** - Import files from filesystem into database

### UI/UX
✅ **Tabbed sidebar** - Notes, Search, Categories, Tags tabs
✅ **Resizable splitter** - Drag to adjust sidebar/editor width
✅ **Modern interface** - Clean and intuitive design

## Installation

### Prerequisites

- Python 3.10 - 3.12
- Ubuntu (tested on Ubuntu 22.04+)

**Important:** Before running, install system dependencies for PyQt6:
```bash
sudo apt-get update
sudo apt-get install -y libxcb-cursor0 libxcb-xinerama0 libxcb-xfixes0 libxcb-render-util0 libxcb-image0 libxcb-icccm4 libxcb-keysyms1 libxcb-randr0 libxcb-shape0 libxcb-sync1 libxkbcommon-x11-0
```

### Setup

1. Clone or download this repository:
```bash
cd skynote
```

2. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running

```bash
python main.py
```

Or if using virtual environment:
```bash
source venv/bin/activate
python main.py
```

## Building Standalone Executable

Build with PyInstaller to create a standalone executable:

```bash
# Using the build script
./build.sh

# Or manually
pyinstaller --noconsole --name SkyNote main.py
```

The executable will be in the `dist/` folder.

## ⌨️ Keyboard Shortcuts

### File Operations
- `Ctrl+N`: New note
- `Ctrl+O`: Open file (import to database)
- `Ctrl+S`: Save note
- `Ctrl+Shift+S`: Export note
- `Ctrl+W`: Close current note
- `Ctrl+E`: Export current note

### Edit Operations
- `Ctrl+Z`: Undo
- `Ctrl+Y`: Redo
- `Ctrl+C`: Copy
- `Ctrl+V`: Paste
- `Ctrl+X`: Cut
- `Ctrl+A`: Select All

### Formatting
- `Ctrl+B`: Bold
- `Ctrl+I`: Italic
- `Ctrl+U`: Underline

### Note Operations
- `Ctrl+F`: Toggle favorite
- `Ctrl+Delete`: Delete note

### View Operations
- `Ctrl++` or `Ctrl+=`: Zoom in
- `Ctrl+-`: Zoom out
- `Ctrl+0`: Reset zoom
- `F9`: Toggle sidebar visibility
- `F10`: Toggle theme (Light/Dark)

## 📁 Project Structure

```
skynote/
├── main.py                    # Entry point
├── requirements.txt           # Dependencies
├── build.sh                  # Build script
├── README.md                 # This file
├── PLAN.md                   # Development plan
├── CHANGELOG.md              # Changelog
└── skynote/                  # Main package
    ├── __init__.py
    ├── main_window.py        # Main window and application logic
    ├── rich_editor.py        # Rich text editor widget
    ├── toolbar.py            # Formatting toolbar
    ├── database.py           # Database manager (SQLite)
    ├── models.py             # Data models (Note, Tag, Category)
    ├── tags_widget.py        # Tags management widget
    ├── categories_widget.py  # Categories management widget
    ├── search_widget.py     # Search widget
    ├── export.py             # Export functionality
    ├── templates.py          # Note templates
    ├── editor.py             # (legacy, kept for compatibility)
    ├── theme.py              # Theme management
    └── settings.py           # QSettings for session restore
```

## 🏗️ Architecture

- **MainWindow**: Main application window with tabbed sidebar, formatting toolbar, and editor stack
- **RichEditor**: Custom QTextEdit with rich text formatting support
- **FormattingToolbar**: Toolbar for text formatting (bold, italic, colors, etc.)
- **Database**: SQLite database manager for notes, tags, and categories
- **Models**: Data models (Note, Tag, Category, NoteTag)
- **Widgets**: TagsWidget, CategoriesWidget, SearchWidget for organization
- **Theme**: Light/Dark theme palettes
- **AppSettings**: QSettings wrapper for session persistence

## 💾 Data Storage

- **Database**: SQLite database at `~/.config/SkyNote/skynote.db`
- **Settings**: QSettings at `~/.config/SkyNote/SkyNote.conf`

SkyNote automatically saves and restores:
- All notes in database
- Window size and position
- Splitter position
- Theme preference
- Sidebar visibility
- Font size

## 📝 Templates

SkyNote includes 8 pre-built templates:
1. **Meeting Notes** - For meeting minutes
2. **Todo List** - Task management
3. **Journal Entry** - Daily journaling
4. **Recipe** - Recipe notes
5. **Project Plan** - Project planning
6. **Book Notes** - Book reading notes
7. **Daily Standup** - Daily standup notes
8. **Brainstorm** - Brainstorming sessions

Access via: **Note → New from Template**

## 🛠️ Tech Stack

- **Python 3.10-3.12**: Core language
- **PyQt6**: GUI framework
- **SQLite**: Database (built-in)
- **PyInstaller**: Application packaging
- **QSettings**: Settings persistence
- **Ubuntu**: Target platform

## 🎯 Usage Tips

1. **Create Note from Template**: Use `Note → New from Template` for structured notes
2. **Organize with Tags**: Double-click a tag in Tags tab to add it to current note
3. **Create Categories**: Use Categories tab to organize notes into folders
4. **Search**: Use Search tab for full-text search with filters
5. **Favorite Notes**: Press `Ctrl+F` to star important notes
6. **Export**: Use `Ctrl+E` to export notes in various formats
7. **Format Text**: Use formatting toolbar or shortcuts (Ctrl+B, Ctrl+I, Ctrl+U)

## 🔄 Migration from File-Based

If you have existing files:
1. Use `Ctrl+O` to open files
2. Files are automatically imported into database
3. All future saves go to database
4. You can still export to files anytime

## License

This project is created for educational purposes.

