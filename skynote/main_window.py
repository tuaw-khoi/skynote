"""
Main window for SkyNote
"""

import os
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QListWidget, QListWidgetItem, QStackedWidget, QStatusBar,
    QMenuBar, QFileDialog, QMessageBox, QLabel, QTabWidget,
    QInputDialog, QDialog, QDialogButtonBox, QMenu
)
from PyQt6.QtCore import Qt, QByteArray, pyqtSlot
from PyQt6.QtGui import QAction, QKeySequence, QFont

from .rich_editor import RichEditor
from .toolbar import FormattingToolbar
from .theme import Theme
from .settings import AppSettings
from .database import Database
from .models import Note
from .tags_widget import TagsWidget
from .categories_widget import CategoriesWidget
from .search_widget import SearchWidget
from .reminder_widget import ReminderWidget
from .reminder_manager import ReminderManager
from .export import NoteExporter
from .templates import TemplateManager
from .sync import FolderSync
from .file_browser import FileBrowserDialog
from .simple_file_dialog import SimpleFileDialog


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.settings = AppSettings()
        self.current_theme = self.settings.get_theme()
        
        # Initialize database
        self.db = Database()
        self.exporter = NoteExporter(self.db)
        self.folder_sync = FolderSync(self.db)
        
        # Initialize reminder manager
        self.reminder_manager = ReminderManager(self.db, self)
        self.reminder_manager.reminder_triggered.connect(self.on_reminder_triggered)
        
        # Load sync folder from settings
        sync_folder = self.settings.get_sync_folder()
        if sync_folder and os.path.isdir(sync_folder):
            self.folder_sync.set_sync_folder(sync_folder)
        
        # Editor management: note_id -> Editor
        self.editors = {}  # note_id -> Editor
        self.editor_items = {}  # Editor -> QListWidgetItem
        self.current_editor = None
        self.current_note_id = None
        self.font_size = self.settings.get_font_size()
        
        self.init_ui()
        self.setup_actions()
        self.setup_menu()
        self.apply_theme()
        self.load_notes_from_db()
        
        # Create initial note if no notes exist
        if len(self.editors) == 0:
            self.new_note()
    
    def init_ui(self):
        """Initialize UI components"""
        self.setWindowTitle("SkyNote")
        self.setMinimumSize(800, 600)
        
        # Formatting toolbar
        self.formatting_toolbar = FormattingToolbar()
        self.addToolBar(self.formatting_toolbar)
        
        # Central widget with splitter
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(self.splitter)
        
        # Sidebar with tabs
        self.sidebar_tabs = QTabWidget()
        self.sidebar_tabs.setMaximumWidth(350)
        self.sidebar_tabs.setMinimumWidth(200)
        
        # Notes list tab
        self.sidebar = QListWidget()
        self.sidebar.currentRowChanged.connect(self.on_sidebar_item_changed)
        self.sidebar.itemDoubleClicked.connect(self.on_sidebar_item_double_clicked)
        self.sidebar.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.sidebar.customContextMenuRequested.connect(self.show_sidebar_context_menu)
        self.sidebar_tabs.addTab(self.sidebar, "Notes")
        
        # Search tab
        self.search_widget = SearchWidget(self.db)
        self.search_widget.note_selected.connect(self.open_note_by_id)
        self.sidebar_tabs.addTab(self.search_widget, "Search")
        
        # Categories tab
        self.categories_widget = CategoriesWidget(self.db)
        self.categories_widget.category_selected.connect(self.filter_by_category)
        self.sidebar_tabs.addTab(self.categories_widget, "Categories")
        
        # Refresh search widget when categories/tags change
        if hasattr(self, 'search_widget'):
            # Connect to refresh search filters
            pass
        
        # Tags tab
        self.tags_widget = TagsWidget(self.db)
        self.tags_widget.tag_added.connect(self.on_tag_added)
        self.sidebar_tabs.addTab(self.tags_widget, "Tags")
        
        # Reminders tab
        self.reminder_widget = ReminderWidget(self.db)
        self.sidebar_tabs.addTab(self.reminder_widget, "📅 Reminders")
        
        self.splitter.addWidget(self.sidebar_tabs)
        
        # Stacked widget for editors
        self.editor_stack = QStackedWidget()
        self.splitter.addWidget(self.editor_stack)
        
        # Set splitter sizes (sidebar: 250, editor: 550)
        self.splitter.setSizes([250, 550])
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Status bar labels
        self.status_file_label = QLabel("")
        self.status_saved_label = QLabel("")
        self.status_cursor_label = QLabel("")
        self.status_bar.addWidget(self.status_file_label)
        self.status_bar.addPermanentWidget(self.status_saved_label)
        self.status_bar.addPermanentWidget(self.status_cursor_label)
        
        # Restore window geometry
        geometry = self.settings.get_window_geometry()
        if geometry:
            self.restoreGeometry(QByteArray.fromBase64(geometry.encode()))
        
        window_state = self.settings.get_window_state()
        if window_state:
            self.restoreState(QByteArray.fromBase64(window_state.encode()))
        
        # Restore sidebar visibility
        sidebar_visible = self.settings.get_sidebar_visible()
        if not sidebar_visible:
            self.sidebar_tabs.hide()
        
        # Restore splitter state
        splitter_state = self.settings.get_splitter_state()
        if splitter_state:
            self.splitter.restoreState(QByteArray.fromBase64(splitter_state.encode()))
    
    def setup_actions(self):
        """Setup keyboard shortcuts and actions"""
        # File actions
        self.action_new = QAction("&New", self)
        self.action_new.setShortcut(QKeySequence("Ctrl+N"))
        self.action_new.triggered.connect(self.new_file)
        
        self.action_open = QAction("&Open...", self)
        self.action_open.setShortcut(QKeySequence("Ctrl+O"))
        self.action_open.triggered.connect(self.open_file)
        
        self.action_save = QAction("&Save", self)
        self.action_save.setShortcut(QKeySequence("Ctrl+S"))
        self.action_save.triggered.connect(self.save_file)
        
        self.action_save_as = QAction("Save &As...", self)
        self.action_save_as.setShortcut(QKeySequence("Ctrl+Shift+S"))
        self.action_save_as.triggered.connect(self.save_file_as)
        
        self.action_close = QAction("&Close", self)
        self.action_close.setShortcut(QKeySequence("Ctrl+W"))
        self.action_close.triggered.connect(self.close_current_file)
        
        # Edit actions
        self.action_undo = QAction("&Undo", self)
        self.action_undo.setShortcut(QKeySequence("Ctrl+Z"))
        self.action_undo.triggered.connect(self.undo)
        
        self.action_redo = QAction("&Redo", self)
        self.action_redo.setShortcut(QKeySequence("Ctrl+Y"))
        self.action_redo.triggered.connect(self.redo)
        
        self.action_cut = QAction("Cu&t", self)
        self.action_cut.setShortcut(QKeySequence("Ctrl+X"))
        self.action_cut.triggered.connect(self.cut)
        
        self.action_copy = QAction("&Copy", self)
        self.action_copy.setShortcut(QKeySequence("Ctrl+C"))
        self.action_copy.triggered.connect(self.copy)
        
        self.action_paste = QAction("&Paste", self)
        self.action_paste.setShortcut(QKeySequence("Ctrl+V"))
        self.action_paste.triggered.connect(self.paste)
        
        self.action_select_all = QAction("Select &All", self)
        self.action_select_all.setShortcut(QKeySequence("Ctrl+A"))
        self.action_select_all.triggered.connect(self.select_all)
        
        # View actions
        self.action_zoom_in = QAction("Zoom &In", self)
        self.action_zoom_in.setShortcut(QKeySequence("Ctrl+="))
        self.action_zoom_in.triggered.connect(self.zoom_in)
        
        self.action_zoom_out = QAction("Zoom &Out", self)
        self.action_zoom_out.setShortcut(QKeySequence("Ctrl+-"))
        self.action_zoom_out.triggered.connect(self.zoom_out)
        
        self.action_zoom_reset = QAction("Zoom &Reset", self)
        self.action_zoom_reset.setShortcut(QKeySequence("Ctrl+0"))
        self.action_zoom_reset.triggered.connect(self.zoom_reset)
        
        self.action_toggle_sidebar = QAction("Toggle &Sidebar", self)
        self.action_toggle_sidebar.setShortcut(QKeySequence("F9"))
        self.action_toggle_sidebar.triggered.connect(self.toggle_sidebar)
        
        # Note actions
        self.action_favorite = QAction("&Favorite", self)
        self.action_favorite.setShortcut(QKeySequence("Ctrl+F"))
        self.action_favorite.triggered.connect(self.toggle_favorite)
        
        self.action_export = QAction("&Export...", self)
        self.action_export.setShortcut(QKeySequence("Ctrl+E"))
        self.action_export.triggered.connect(self.export_current_note)
        
        self.action_delete = QAction("&Delete", self)
        self.action_delete.setShortcut(QKeySequence("Ctrl+Delete"))
        self.action_delete.triggered.connect(self.delete_current_note)
        
        self.action_restore = QAction("&Restore", self)
        self.action_restore.triggered.connect(self.restore_deleted_note)
        
        # Template actions
        self.action_template = QAction("New from &Template...", self)
        self.action_template.triggered.connect(self.new_from_template)
        
        # Sync actions
        self.action_set_sync_folder = QAction("Set &Sync Folder...", self)
        self.action_set_sync_folder.triggered.connect(self.set_sync_folder)
        
        self.action_sync_from_folder = QAction("Sync from &Folder", self)
        self.action_sync_from_folder.triggered.connect(self.sync_from_folder)
        
        self.action_sync_to_folder = QAction("Sync to &Folder", self)
        self.action_sync_to_folder.triggered.connect(self.sync_to_folder)
        
        self.action_sync_both = QAction("Sync &Both Ways", self)
        self.action_sync_both.triggered.connect(self.sync_both_ways)
        
        self.action_toggle_theme = QAction("Toggle &Theme", self)
        self.action_toggle_theme.setShortcut(QKeySequence("F10"))
        self.action_toggle_theme.triggered.connect(self.toggle_theme)
        
        # Add actions to window
        self.addAction(self.action_new)
        self.addAction(self.action_open)
        self.addAction(self.action_save)
        self.addAction(self.action_save_as)
        self.addAction(self.action_close)
        self.addAction(self.action_undo)
        self.addAction(self.action_redo)
        self.addAction(self.action_cut)
        self.addAction(self.action_copy)
        self.addAction(self.action_paste)
        self.addAction(self.action_select_all)
        self.addAction(self.action_zoom_in)
        self.addAction(self.action_zoom_out)
        self.addAction(self.action_zoom_reset)
        self.addAction(self.action_toggle_sidebar)
        self.addAction(self.action_toggle_theme)
        self.addAction(self.action_favorite)
        self.addAction(self.action_export)
        self.addAction(self.action_delete)
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        file_menu.addAction(self.action_new)
        file_menu.addAction(self.action_open)
        file_menu.addSeparator()
        file_menu.addAction(self.action_save)
        file_menu.addAction(self.action_save_as)
        file_menu.addSeparator()
        file_menu.addAction(self.action_close)
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        edit_menu.addAction(self.action_undo)
        edit_menu.addAction(self.action_redo)
        edit_menu.addSeparator()
        edit_menu.addAction(self.action_cut)
        edit_menu.addAction(self.action_copy)
        edit_menu.addAction(self.action_paste)
        edit_menu.addSeparator()
        edit_menu.addAction(self.action_select_all)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        view_menu.addAction(self.action_zoom_in)
        view_menu.addAction(self.action_zoom_out)
        view_menu.addAction(self.action_zoom_reset)
        view_menu.addSeparator()
        view_menu.addAction(self.action_toggle_sidebar)
        view_menu.addAction(self.action_toggle_theme)
        
        # Note menu
        note_menu = menubar.addMenu("&Note")
        note_menu.addAction(self.action_favorite)
        note_menu.addAction(self.action_template)
        note_menu.addSeparator()
        note_menu.addAction(self.action_export)
        note_menu.addSeparator()
        note_menu.addAction(self.action_delete)
        note_menu.addAction(self.action_restore)
        
        # Sync menu
        sync_menu = menubar.addMenu("&Sync")
        sync_menu.addAction(self.action_set_sync_folder)
        sync_menu.addSeparator()
        sync_menu.addAction(self.action_sync_from_folder)
        sync_menu.addAction(self.action_sync_to_folder)
        sync_menu.addAction(self.action_sync_both)
    
    def new_note(self):
        """Create a new note in database"""
        note = Note(title="Untitled", content="")
        note_id = self.db.create_note(note)
        
        # Create rich editor
        editor = RichEditor()
        editor.text_changed.connect(self.on_editor_text_changed)
        editor.cursor_position_changed.connect(self.on_cursor_position_changed)
        editor.setFont(QFont("Monospace", self.font_size))
        editor.set_plain_text(note.content)
        
        # Add to stack
        self.editor_stack.addWidget(editor)
        
        # Add to sidebar
        item = QListWidgetItem(note.title or "Untitled")
        self.sidebar.addItem(item)
        
        # Store references
        self.editors[note_id] = editor
        self.editor_items[editor] = item
        
        # Update formatting toolbar
        self.formatting_toolbar.set_editor(editor)
        
        # Update tags widget
        self.tags_widget.set_current_note(note_id)
        
        # Switch to new editor
        self.switch_to_editor(editor, note_id)
        self.update_status_bar()
    
    def new_file(self):
        """Alias for new_note (backward compatibility)"""
        self.new_note()
    
    def open_file(self, file_path=None):
        """Open a file from filesystem and sync with database"""
        import os
        import traceback
        
        # Ensure file_path is None or string
        if file_path is not None and not isinstance(file_path, str):
            file_path = None
        
        if file_path is None:
            default_dir = os.path.expanduser("~")
            file_path = None  # Initialize as None
            
            # Try multiple approaches
            try:
                # First try: Use QFileDialog.getOpenFileName (most standard)
                # Force non-native to ensure it shows
                result = QFileDialog.getOpenFileName(
                    self,
                    "Chọn File để Mở",
                    default_dir,
                    "Text Files (*.txt *.md *.py *.js *.html *.css *.json *.xml *.yaml *.yml *.sh *.log *.ini *.conf);;All Files (*.*)",
                    options=QFileDialog.Option.DontUseNativeDialog
                )
                
                if result and len(result) > 0:
                    file_path = result[0]  # Get file path
                
                # If user cancelled or no file selected, try input dialog
                if not file_path or (isinstance(file_path, str) and not file_path.strip()):
                    # Second try: Simple input dialog
                    result = QInputDialog.getText(
                        self,
                        "Mở File",
                        "Nhập đường dẫn file đầy đủ:",
                        text=default_dir + "/"
                    )
                    
                    if result and len(result) > 0 and result[0]:  # ok is True
                        file_path = result[1] if len(result) > 1 else None  # Get the text value
                    else:
                        return
                
                # Validate file_path is a string
                if not isinstance(file_path, str):
                    file_path = None  # Reset to try custom dialog
                        
            except Exception as e:
                # Fallback: Try custom dialog
                file_path = None  # Reset to try custom dialog
            
            # If still no file_path, try custom dialog
            if not file_path or not isinstance(file_path, str):
                try:
                    dialog = SimpleFileDialog(self, default_dir)
                    dialog.setWindowFlags(
                        Qt.WindowType.Dialog | 
                        Qt.WindowType.WindowTitleHint |
                        Qt.WindowType.WindowSystemMenuHint |
                        Qt.WindowType.WindowCloseButtonHint |
                        Qt.WindowType.WindowStaysOnTopHint
                    )
                    
                    # Ensure dialog is visible
                    dialog.show()
                    dialog.raise_()
                    dialog.activateWindow()
                    
                    from PyQt6.QtWidgets import QApplication
                    QApplication.processEvents()
                    
                    result = dialog.exec()
                    
                    if result == QDialog.DialogCode.Accepted:
                        file_path = dialog.get_selected_file()
                    else:
                        return
                except Exception as e2:
                    QMessageBox.critical(self, "Error", f"Không thể mở file dialog:\n{str(e2)}")
                    return
        
        # Validate file_path is a string
        if not isinstance(file_path, str):
            return
        
        if not file_path or not file_path.strip():
            return
        
        # Expand ~ and resolve path
        file_path = os.path.expanduser(file_path)
        file_path = os.path.abspath(file_path)
        
        # Check if file already open
        existing_notes = self.db.search_notes(os.path.basename(file_path))
        for existing_note in existing_notes:
            if existing_note.file_path == file_path:
                # File already open, switch to it
                if existing_note.id in self.editors:
                    self.switch_to_editor(self.editors[existing_note.id], existing_note.id)
                    return
                else:
                    # Load it
                    self.open_note_by_id(existing_note.id)
                    return
        
        # Check if file is a text file (by extension)
        text_extensions = {'.txt', '.md', '.py', '.js', '.html', '.css', '.json', 
                          '.xml', '.yaml', '.yml', '.sh', '.bat', '.log', '.ini',
                          '.conf', '.cfg', '.csv', '.tsv', '.rtf', '.tex'}
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext not in text_extensions:
            reply = QMessageBox.question(
                self,
                "Binary File",
                f"File '{os.path.basename(file_path)}' có vẻ là file binary (không phải text).\n"
                f"Ứng dụng chỉ hỗ trợ mở text files.\n\n"
                f"Bạn có muốn thử mở file này không? (Có thể gây lỗi)",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        # Try to read file with multiple encodings
        content = None
        encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue
            except Exception as e:
                # Other errors (permission, etc.)
                QMessageBox.critical(
                    self, 
                    "Error", 
                    f"Không thể đọc file:\n{str(e)}\n\n"
                    f"File có thể bị khóa hoặc không có quyền truy cập."
                )
                return
        
        if content is None:
            QMessageBox.critical(
                self,
                "Error",
                f"Không thể đọc file '{os.path.basename(file_path)}'.\n\n"
                f"File có vẻ là binary file hoặc không phải text file.\n"
                f"Ứng dụng chỉ hỗ trợ text files (.txt, .md, .py, .js, .html, v.v.)"
            )
            return
        
        # Create or update note in database with file_path
        note = Note(
            title=os.path.splitext(os.path.basename(file_path))[0],
            content=content,
            file_path=file_path  # Store file path
        )
        note_id = self.db.create_note(note)
        
        # Create rich editor
        editor = RichEditor()
        editor.blockSignals(True)
        editor.set_plain_text(content)
        editor.blockSignals(False)
        editor.text_changed.connect(self.on_editor_text_changed)
        editor.cursor_position_changed.connect(self.on_cursor_position_changed)
        editor.setFont(QFont("Monospace", self.font_size))
        
        # Add to stack
        self.editor_stack.addWidget(editor)
        
        # Add to sidebar
        item = QListWidgetItem(note.title)
        self.sidebar.addItem(item)
        
        # Store references
        self.editors[note_id] = editor
        self.editor_items[editor] = item
        
        # Switch to editor
        self.switch_to_editor(editor, note_id)
        self.update_status_bar()
    
    def load_notes_from_db(self):
        """Load all notes from database"""
        notes = self.db.get_all_notes(include_deleted=False)
        
        # Track which notes are currently in sidebar
        existing_note_ids = set(self.editors.keys())
        notes_to_load = []
        
        for note in notes[:20]:  # Limit to 20 most recent for performance
            if note.id not in existing_note_ids:
                # New note, need to create editor
                notes_to_load.append(note)
            else:
                # Note already exists, just update sidebar item
                editor = self.editors[note.id]
                if editor in self.editor_items:
                    item = self.editor_items[editor]
                    display_name = note.title or "Untitled"
                    if note.is_favorite:
                        display_name = "⭐ " + display_name
                    item.setText(display_name)
        
        # Create editors for new notes only
        for note in notes_to_load:
            editor = RichEditor()
            editor.blockSignals(True)
            editor.set_plain_text(note.content)
            editor.blockSignals(False)
            editor.text_changed.connect(self.on_editor_text_changed)
            editor.cursor_position_changed.connect(self.on_cursor_position_changed)
            editor.setFont(QFont("Monospace", self.font_size))
            
            # Add to stack
            self.editor_stack.addWidget(editor)
            
            # Add to sidebar
            display_name = note.title or "Untitled"
            if note.is_favorite:
                display_name = "⭐ " + display_name
            item = QListWidgetItem(display_name)
            self.sidebar.addItem(item)
            
            # Store references
            self.editors[note.id] = editor
            self.editor_items[editor] = item
        
        # Remove notes that no longer exist (deleted)
        note_ids_in_db = {note.id for note in notes[:20]}
        notes_to_remove = []
        for note_id, editor in list(self.editors.items()):
            if note_id not in note_ids_in_db:
                notes_to_remove.append((note_id, editor))
        
        for note_id, editor in notes_to_remove:
            self._close_editor(editor, note_id)
        
        # Select first note if available and no current selection
        if notes and not self.current_note_id:
            first_note = notes[0]
            if first_note.id in self.editors:
                first_editor = self.editors[first_note.id]
                self.switch_to_editor(first_editor, first_note.id)
    
    def save_file(self):
        """Save current note to database and file (if file_path exists)"""
        if not self.current_editor or self.current_note_id is None:
            return
        
        # Get note from database
        note = self.db.get_note(self.current_note_id)
        if not note:
            return
        
        # Update note content
        content = self.current_editor.to_plain_text()
        note.content = content
        
        # Extract title from first line if title is empty or "Untitled"
        if not note.title or note.title == "Untitled":
            first_line = content.split('\n')[0].strip()
            if first_line:
                note.title = first_line[:50]  # Limit title length
        
        # Save to database
        self.db.update_note(note)
        
        # If note has file_path, also save to file
        if note.file_path:
            try:
                with open(note.file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
            except Exception as e:
                QMessageBox.warning(
                    self, 
                    "File Save Warning", 
                    f"Saved to database but failed to save to file:\n{str(e)}"
                )
        
        # Update editor dirty state
        self.current_editor.blockSignals(True)
        self.current_editor.set_dirty(False)
        self.current_editor.blockSignals(False)
        
        # Update sidebar item
        item = self.editor_items[self.current_editor]
        display_name = note.title or "Untitled"
        if note.is_favorite:
            display_name = "⭐ " + display_name
        item.setText(display_name)
        
        self.update_status_bar()
    
    def save_file_as(self):
        """Export current note to file"""
        if not self.current_editor or self.current_note_id is None:
            return
        
        note = self.db.get_note(self.current_note_id)
        if not note:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Note As", note.title or "Untitled", "Text Files (*.txt);;All Files (*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.current_editor.to_plain_text())
                QMessageBox.information(self, "Success", "Note exported successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export note:\n{str(e)}")
    
    def close_current_file(self):
        """Close current note"""
        if not self.current_editor or self.current_note_id is None:
            return
        
        # Save before closing if dirty
        if self.current_editor.is_dirty():
            reply = QMessageBox.question(
                self, "Unsaved Changes",
                "This note has unsaved changes. Save?",
                QMessageBox.StandardButton.Save |
                QMessageBox.StandardButton.Discard |
                QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Save:
                self.save_file()
            elif reply == QMessageBox.StandardButton.Cancel:
                return
        
        self._close_editor(self.current_editor, self.current_note_id)
    
    def _close_editor(self, editor, note_id):
        """Close an editor"""
        # Remove from stack
        self.editor_stack.removeWidget(editor)
        
        # Remove from sidebar
        item = self.editor_items[editor]
        row = self.sidebar.row(item)
        self.sidebar.takeItem(row)
        
        # Remove references
        if note_id in self.editors:
            del self.editors[note_id]
        del self.editor_items[editor]
        editor.deleteLater()
        
        # Switch to another editor
        if self.editor_stack.count() > 0:
            self.editor_stack.setCurrentIndex(0)
            self.current_editor = self.editor_stack.currentWidget()
            # Find note_id for this editor
            for nid, ed in self.editors.items():
                if ed == self.current_editor:
                    self.current_note_id = nid
                    # Find item for this editor
                    for ed2, item in self.editor_items.items():
                        if ed2 == self.current_editor:
                            self.sidebar.setCurrentItem(item)
                            break
                    break
        else:
            self.current_editor = None
            self.current_note_id = None
            self.new_note()
        
        self.update_status_bar()
    
    def switch_to_editor(self, editor, note_id=None):
        """Switch to a different editor"""
        self.current_editor = editor
        self.current_note_id = note_id
        
        index = self.editor_stack.indexOf(editor)
        if index >= 0:
            self.editor_stack.setCurrentIndex(index)
        
        # Update formatting toolbar
        if hasattr(self, 'formatting_toolbar'):
            self.formatting_toolbar.set_editor(editor)
        
        # Update tags widget
        if hasattr(self, 'tags_widget') and note_id:
            self.tags_widget.set_current_note(note_id)
        
        # Update reminder widget
        if hasattr(self, 'reminder_widget') and note_id:
            self.reminder_widget.set_current_note(note_id)
        
        # Update cursor position immediately
        if editor:
            cursor = editor.textCursor()
            line = cursor.blockNumber() + 1
            column = cursor.columnNumber() + 1
            self.on_cursor_position_changed(line, column)
        self.update_status_bar()
    
    def on_sidebar_item_changed(self, row):
        """Handle sidebar item selection"""
        if row >= 0 and row < self.sidebar.count():
            item = self.sidebar.item(row)
            # Find editor and note_id for this item
            for editor, editor_item in self.editor_items.items():
                if editor_item == item:
                    # Find note_id for this editor
                    for note_id, ed in self.editors.items():
                        if ed == editor:
                            self.switch_to_editor(editor, note_id)
                            break
                    break
    
    def on_sidebar_item_double_clicked(self, item):
        """Handle sidebar item double click (switch to note)"""
        # Double-click should just switch to the note, not close it
        # Find editor and note_id for this item
        for editor, editor_item in self.editor_items.items():
            if editor_item == item:
                # Find note_id for this editor
                for note_id, ed in self.editors.items():
                    if ed == editor:
                        self.switch_to_editor(editor, note_id)
                        break
                break
    
    def show_sidebar_context_menu(self, position):
        """Show context menu for sidebar note"""
        item = self.sidebar.itemAt(position)
        if not item:
            return
        
        # Find note_id for this item
        note_id = None
        for editor, editor_item in self.editor_items.items():
            if editor_item == item:
                for nid, ed in self.editors.items():
                    if ed == editor:
                        note_id = nid
                        break
                break
        
        if note_id is None:
            return
        
        # Get note info
        note = self.db.get_note(note_id)
        if not note:
            return
        
        # Create context menu
        menu = QMenu(self)
        
        # Open
        open_action = menu.addAction("📂 Mở / Open")
        open_action.triggered.connect(lambda: self.open_note_by_id(note_id))
        
        menu.addSeparator()
        
        # Favorite
        if note.is_favorite:
            favorite_action = menu.addAction("⭐ Bỏ Yêu Thích / Unfavorite")
            favorite_action.triggered.connect(lambda: self.toggle_favorite_for_note(note_id))
        else:
            favorite_action = menu.addAction("⭐ Đánh Dấu Yêu Thích / Favorite")
            favorite_action.triggered.connect(lambda: self.toggle_favorite_for_note(note_id))
        
        menu.addSeparator()
        
        # Category submenu
        category_menu = menu.addMenu("📁 Category")
        category_menu.addAction("(None)").triggered.connect(lambda: self.set_note_category(note_id, None))
        category_menu.addSeparator()
        
        categories = self.db.get_all_categories()
        current_category_id = note.category_id
        for cat in categories:
            action = category_menu.addAction(cat.name)
            if cat.id == current_category_id:
                action.setCheckable(True)
                action.setChecked(True)
            # Use default parameter to capture cat.id correctly
            action.triggered.connect(lambda checked, cid=cat.id, nid=note_id: self.set_note_category(nid, cid))
        
        # Tags submenu
        tags_menu = menu.addMenu("🏷️ Tags")
        
        # Add new tag option
        tags_menu.addAction("➕ Thêm Tag Mới / Add New Tag").triggered.connect(
            lambda: self.add_tag_to_note_dialog(note_id)
        )
        tags_menu.addSeparator()
        
        # List of existing tags to add
        all_tags = self.db.get_all_tags()
        note_tags = self.db.get_tags_by_note(note_id)
        note_tag_ids = {tag.id for tag in note_tags}
        
        # Add existing tags that are not yet on this note
        available_tags = [tag for tag in all_tags if tag.id not in note_tag_ids]
        if available_tags:
            add_existing_menu = tags_menu.addMenu("➕ Chọn Tag Có Sẵn / Add Existing Tag")
            for tag in available_tags:
                action = add_existing_menu.addAction(tag.name)
                # Use default parameter to capture tag.id correctly
                action.triggered.connect(lambda checked, tid=tag.id, nid=note_id: self.add_existing_tag_to_note(nid, tid))
        else:
            no_tags_action = tags_menu.addAction("(No available tags)")
            no_tags_action.setEnabled(False)
        
        tags_menu.addSeparator()
        
        # List of tags already on this note (to remove)
        if note_tags:
            remove_menu = tags_menu.addMenu("✖️ Xóa Tag / Remove Tag")
            for tag in note_tags:
                action = remove_menu.addAction(tag.name)
                # Use default parameter to capture tag.id correctly
                action.triggered.connect(lambda checked, tid=tag.id, nid=note_id: self.remove_tag_from_note(nid, tid))
        else:
            no_tags_action = tags_menu.addAction("(No tags on this note)")
            no_tags_action.setEnabled(False)
        
        menu.addSeparator()
        
        # Export
        export_action = menu.addAction("💾 Export...")
        export_action.triggered.connect(lambda: self.export_note_by_id(note_id))
        
        # Duplicate
        duplicate_action = menu.addAction("📋 Duplicate")
        duplicate_action.triggered.connect(lambda: self.duplicate_note(note_id))
        
        # Rename
        rename_action = menu.addAction("✏️ Rename")
        rename_action.triggered.connect(lambda: self.rename_note(note_id))
        
        menu.addSeparator()
        
        # Delete options
        delete_menu = menu.addMenu("🗑️ Delete")
        delete_menu.addAction("🗑️ Soft Delete (Hide from app)").triggered.connect(
            lambda: self.delete_note_by_id(note_id)
        )
        delete_menu.addAction("⚠️ Permanent Delete (Cannot restore)").triggered.connect(
            lambda: self.permanent_delete_note(note_id)
        )
        
        # Show menu
        menu.exec(self.sidebar.mapToGlobal(position))
    
    def toggle_favorite_for_note(self, note_id: int):
        """Toggle favorite status for a note"""
        note = self.db.get_note(note_id)
        if note:
            note.is_favorite = not note.is_favorite
            self.db.update_note(note)
            
            # Update sidebar item if note is open (don't reload all notes)
            if note_id in self.editors:
                editor = self.editors[note_id]
                if editor in self.editor_items:
                    item = self.editor_items[editor]
                    display_name = note.title or "Untitled"
                    if note.is_favorite:
                        display_name = "⭐ " + display_name
                    item.setText(display_name)
            
            if note_id == self.current_note_id:
                self.update_status_bar()
    
    def set_note_category(self, note_id: int, category_id: Optional[int]):
        """Set category for a note"""
        note = self.db.get_note(note_id)
        if note:
            note.category_id = category_id
            self.db.update_note(note)
            
            # Update sidebar item if note is open (don't reload all notes)
            if note_id in self.editors:
                editor = self.editors[note_id]
                if editor in self.editor_items:
                    item = self.editor_items[editor]
                    display_name = note.title or "Untitled"
                    if note.is_favorite:
                        display_name = "⭐ " + display_name
                    item.setText(display_name)
            
            # Refresh categories widget
            if hasattr(self, 'categories_widget'):
                self.categories_widget.load_categories()
            
            # Refresh search widget filters
            if hasattr(self, 'search_widget'):
                self.search_widget.load_categories()
    
    def add_tag_to_note_dialog(self, note_id: int):
        """Show dialog to add tag to note"""
        tag_name, ok = QInputDialog.getText(
            self,
            "Add Tag",
            "Enter tag name:"
        )
        
        if ok and tag_name.strip():
            # Get or create tag
            tags = self.db.get_all_tags()
            tag = next((t for t in tags if t.name.lower() == tag_name.strip().lower()), None)
            
            if not tag:
                # Create new tag
                from .models import Tag
                tag = Tag(name=tag_name.strip())
                tag_id = self.db.create_tag(tag)
                tag.id = tag_id
            else:
                tag_id = tag.id
            
            # Add tag to note (check if already exists)
            existing_tags = self.db.get_tags_by_note(note_id)
            if tag_id not in [t.id for t in existing_tags]:
                self.db.add_tag_to_note(note_id, tag_id)
            
            # Refresh tags widget if it's showing this note
            if hasattr(self, 'tags_widget'):
                self.tags_widget.load_tags()  # Reload all tags
                self.tags_widget.set_current_note(note_id)  # Update note tags
            
            # Refresh search widget filters
            if hasattr(self, 'search_widget'):
                self.search_widget.load_tags()
    
    def add_existing_tag_to_note(self, note_id: int, tag_id: int):
        """Add an existing tag to a note"""
        # Check if tag already on note
        existing_tags = self.db.get_tags_by_note(note_id)
        if tag_id not in [t.id for t in existing_tags]:
            self.db.add_tag_to_note(note_id, tag_id)
            
            # Refresh tags widget if it's showing this note
            if hasattr(self, 'tags_widget'):
                if self.current_note_id == note_id:
                    self.tags_widget.set_current_note(note_id)
                self.tags_widget.load_tags()
    
    def remove_tag_from_note(self, note_id: int, tag_id: int):
        """Remove tag from note"""
        self.db.remove_tag_from_note(note_id, tag_id)
        if hasattr(self, 'tags_widget'):
            if self.current_note_id == note_id:
                self.tags_widget.set_current_note(note_id)
            # Also refresh if note_id matches current
            if note_id == self.current_note_id:
                self.tags_widget.update_note_tags()
    
    def export_note_by_id(self, note_id: int):
        """Export a note by ID"""
        self.exporter.export_note(note_id, self)
    
    def duplicate_note(self, note_id: int):
        """Duplicate a note"""
        note = self.db.get_note(note_id)
        if note:
            from .models import Note
            new_note = Note(
                title=f"{note.title} (Copy)",
                content=note.content,
                is_favorite=False,
                category_id=note.category_id
            )
            new_id = self.db.create_note(new_note)
            
            # Copy tags
            tags = self.db.get_tags_by_note(note_id)
            for tag in tags:
                self.db.add_tag_to_note(new_id, tag.id)
            
            # Reload and open new note
            self.load_notes_from_db()
            self.open_note_by_id(new_id)
    
    def rename_note(self, note_id: int):
        """Rename a note"""
        note = self.db.get_note(note_id)
        if note:
            new_title, ok = QInputDialog.getText(
                self,
                "Rename Note",
                "Enter new title:",
                text=note.title
            )
            
            if ok and new_title.strip():
                note.title = new_title.strip()
                self.db.update_note(note)
                self.load_notes_from_db()
                if note_id == self.current_note_id:
                    self.update_status_bar()
    
    def delete_note_by_id(self, note_id: int):
        """Delete a note by ID (soft delete - hides from app, keeps in database)"""
        note = self.db.get_note(note_id)
        if note:
            # Check if note has file_path
            has_file = note.file_path and os.path.exists(note.file_path)
            
            if has_file:
                reply = QMessageBox.question(
                    self,
                    "Delete Note",
                    f"Are you sure you want to delete '{note.title}'?\n\n"
                    f"Note: This will hide the note from the app (soft delete).\n"
                    f"The file '{os.path.basename(note.file_path)}' will NOT be deleted from disk.\n\n"
                    f"To permanently delete, use 'Permanent Delete' option.",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
            else:
                reply = QMessageBox.question(
                    self,
                    "Delete Note",
                    f"Are you sure you want to delete '{note.title}'?\n\n"
                    f"This will hide the note from the app (soft delete).\n"
                    f"You can restore it later if needed.",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Soft delete (just hide from app, keep in database)
                self.db.delete_note(note_id, permanent=False)
                self.load_notes_from_db()
                
                # If deleted note was current, switch to another
                if note_id == self.current_note_id:
                    if len(self.editors) > 0:
                        first_note_id = list(self.editors.keys())[0]
                        self.open_note_by_id(first_note_id)
                    else:
                        self.new_note()
    
    def permanent_delete_note(self, note_id: int):
        """Permanently delete a note (removes from database, optionally deletes file)"""
        note = self.db.get_note(note_id)
        if note:
            has_file = note.file_path and os.path.exists(note.file_path)
            
            warning_msg = f"⚠️ PERMANENT DELETE ⚠️\n\n"
            warning_msg += f"Are you sure you want to PERMANENTLY delete '{note.title}'?\n\n"
            warning_msg += "This will:\n"
            warning_msg += "• Remove the note from database (cannot restore)\n"
            
            if has_file:
                warning_msg += f"• Keep the file '{os.path.basename(note.file_path)}' on disk\n"
                warning_msg += "\nDo you also want to delete the file from disk?"
                
                reply = QMessageBox.question(
                    self,
                    "⚠️ Permanent Delete",
                    warning_msg,
                    QMessageBox.StandardButton.Yes | 
                    QMessageBox.StandardButton.No |
                    QMessageBox.StandardButton.Cancel,
                    QMessageBox.StandardButton.Cancel
                )
                
                if reply == QMessageBox.StandardButton.Cancel:
                    return
                
                delete_file = (reply == QMessageBox.StandardButton.Yes)
            else:
                reply = QMessageBox.question(
                    self,
                    "⚠️ Permanent Delete",
                    warning_msg + "\nThis action cannot be undone!",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.No:
                    return
                
                delete_file = False
            
            # Permanently delete from database
            self.db.delete_note(note_id, permanent=True)
            
            # Optionally delete file from disk
            if delete_file and has_file:
                try:
                    os.remove(note.file_path)
                except Exception as e:
                    QMessageBox.warning(
                        self,
                        "File Delete Warning",
                        f"Note deleted from database, but failed to delete file:\n{str(e)}"
                    )
            
            self.load_notes_from_db()
            
            # If deleted note was current, switch to another
            if note_id == self.current_note_id:
                if len(self.editors) > 0:
                    first_note_id = list(self.editors.keys())[0]
                    self.open_note_by_id(first_note_id)
                else:
                    self.new_note()
    
    def on_editor_text_changed(self):
        """Handle editor text change"""
        self.update_status_bar()
    
    def on_cursor_position_changed(self, line, column):
        """Handle cursor position change"""
        self.update_status_bar()
    
    def update_status_bar(self):
        """Update status bar information"""
        if self.current_editor and self.current_note_id:
            note = self.db.get_note(self.current_note_id)
            if note:
                # Note title
                title = note.title or "Untitled"
                self.status_file_label.setText(f"Note: {title}")
                
                # Saved/Unsaved
                if self.current_editor.is_dirty():
                    self.status_saved_label.setText("● Unsaved")
                else:
                    self.status_saved_label.setText("Saved")
                
                # Cursor position
                cursor = self.current_editor.textCursor()
                line = cursor.blockNumber() + 1
                column = cursor.columnNumber() + 1
                word_count = len(self.current_editor.to_plain_text().split())
                self.status_cursor_label.setText(f"Ln {line}, Col {column} | Words: {word_count}")
            else:
                self.status_file_label.setText("Note: Untitled")
                self.status_saved_label.setText("")
                self.status_cursor_label.setText("")
        else:
            self.status_file_label.setText("")
            self.status_saved_label.setText("")
            self.status_cursor_label.setText("")
    
    # Edit operations
    def undo(self):
        if self.current_editor:
            self.current_editor.undo()
    
    def redo(self):
        if self.current_editor:
            self.current_editor.redo()
    
    def cut(self):
        if self.current_editor:
            self.current_editor.cut()
    
    def copy(self):
        if self.current_editor:
            self.current_editor.copy()
    
    def paste(self):
        if self.current_editor:
            self.current_editor.paste()
    
    def select_all(self):
        if self.current_editor:
            self.current_editor.selectAll()
    
    # Zoom operations
    def zoom_in(self):
        if self.current_editor:
            new_size = self.current_editor.set_zoom(1)
            self.font_size = new_size
    
    def zoom_out(self):
        if self.current_editor:
            new_size = self.current_editor.set_zoom(-1)
            self.font_size = new_size
    
    def zoom_reset(self):
        if self.current_editor:
            self.current_editor.reset_zoom(self.font_size)
    
    # View operations
    def toggle_sidebar(self):
        """Toggle sidebar visibility"""
        if self.sidebar_tabs.isVisible():
            self.sidebar_tabs.hide()
        else:
            self.sidebar_tabs.show()
        self.settings.set_sidebar_visible(self.sidebar_tabs.isVisible())
    
    def toggle_theme(self):
        """Toggle between light and dark theme"""
        if self.current_theme == Theme.LIGHT:
            self.current_theme = Theme.DARK
        else:
            self.current_theme = Theme.LIGHT
        self.apply_theme()
        self.settings.set_theme(self.current_theme)
    
    def apply_theme(self):
        """Apply current theme to application with modern styling"""
        if self.current_theme == Theme.DARK:
            palette = Theme.get_dark_palette()
        else:
            palette = Theme.get_light_palette()
        self.setPalette(palette)
        
        # Apply modern stylesheets
        sidebar_style = Theme.get_sidebar_stylesheet(self.current_theme)
        button_style = Theme.get_button_stylesheet(self.current_theme)
        
        # Apply to sidebar
        if hasattr(self, 'sidebar'):
            self.sidebar.setStyleSheet(sidebar_style)
        
        # Apply to buttons (formatting toolbar, etc.)
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {Theme.DARK_BG.name() if self.current_theme == Theme.DARK else Theme.LIGHT_BG.name()};
            }}
            QTabWidget::pane {{
                border: 1px solid {Theme.DARK_BORDER.name() if self.current_theme == Theme.DARK else Theme.LIGHT_BORDER.name()};
                border-radius: 4px;
                background-color: {Theme.DARK_SIDEBAR.name() if self.current_theme == Theme.DARK else Theme.LIGHT_SIDEBAR.name()};
            }}
            QTabBar::tab {{
                background-color: {Theme.DARK_SIDEBAR.name() if self.current_theme == Theme.DARK else Theme.LIGHT_SIDEBAR.name()};
                color: {Theme.DARK_TEXT.name() if self.current_theme == Theme.DARK else Theme.LIGHT_TEXT.name()};
                padding: 8px 16px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background-color: {Theme.DARK_BG.name() if self.current_theme == Theme.DARK else Theme.LIGHT_BG.name()};
                border-bottom: 2px solid {Theme.DARK_SELECTED.name()};
            }}
            QTabBar::tab:hover {{
                background-color: {Theme.DARK_HOVER.name() if self.current_theme == Theme.DARK else Theme.LIGHT_HOVER.name()};
            }}
            {button_style}
        """)
    
    def restore_session(self):
        """Restore previous session"""
        # Restore theme
        self.current_theme = self.settings.get_theme()
        self.apply_theme()
        
        # Restore font size
        self.font_size = self.settings.get_font_size()
        for editor in self.editors.values():
            editor.reset_zoom(self.font_size)
    
    def save_session(self):
        """Save current session"""
        # Auto-save all dirty notes
        for note_id, editor in self.editors.items():
            if editor.is_dirty():
                self.current_editor = editor
                self.current_note_id = note_id
                self.save_file()
        
        # Save splitter state
        splitter_state = self.splitter.saveState().toBase64().data().decode()
        self.settings.set_splitter_state(splitter_state)
        
        # Save window geometry
        geometry = self.saveGeometry().toBase64().data().decode()
        self.settings.set_window_geometry(geometry)
        
        # Save window state
        window_state = self.saveState().toBase64().data().decode()
        self.settings.set_window_state(window_state)
        
        # Save font size
        self.settings.set_font_size(self.font_size)
    
    def closeEvent(self, event):
        """Handle window close event"""
        # Check for unsaved notes
        unsaved = []
        for note_id, editor in self.editors.items():
            if editor.is_dirty():
                unsaved.append((note_id, editor))
        
        if unsaved:
            reply = QMessageBox.question(
                self, "Unsaved Changes",
                f"You have {len(unsaved)} note(s) with unsaved changes. Save all?",
                QMessageBox.StandardButton.SaveAll |
                QMessageBox.StandardButton.Discard |
                QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.SaveAll:
                for note_id, editor in unsaved:
                    self.current_editor = editor
                    self.current_note_id = note_id
                    self.save_file()
                    if editor.is_dirty():
                        event.ignore()
                        return
            elif reply == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
        
        # Save session
        self.save_session()
        
        # Close database
        if self.db:
            self.db.close()
        
        event.accept()
    
    # New methods for additional features
    def open_note_by_id(self, note_id):
        """Open a note by ID"""
        if note_id in self.editors:
            editor = self.editors[note_id]
            self.switch_to_editor(editor, note_id)
        else:
            note = self.db.get_note(note_id)
            if note:
                editor = RichEditor()
                editor.blockSignals(True)
                editor.set_plain_text(note.content)
                editor.blockSignals(False)
                editor.text_changed.connect(self.on_editor_text_changed)
                editor.cursor_position_changed.connect(self.on_cursor_position_changed)
                editor.setFont(QFont("Monospace", self.font_size))
                
                self.editor_stack.addWidget(editor)
                display_name = note.title or "Untitled"
                if note.is_favorite:
                    display_name = "⭐ " + display_name
                item = QListWidgetItem(display_name)
                self.sidebar.addItem(item)
                
                self.editors[note_id] = editor
                self.editor_items[editor] = item
                
                self.formatting_toolbar.set_editor(editor)
                self.tags_widget.set_current_note(note_id)
                self.switch_to_editor(editor, note_id)
    
    def filter_by_category(self, category_id):
        """Filter notes by category"""
        self.sidebar.clear()
        notes = self.db.get_notes_by_category(category_id)
        for note in notes:
            display_name = note.title or "Untitled"
            if note.is_favorite:
                display_name = "⭐ " + display_name
            item = QListWidgetItem(display_name)
            item.setData(Qt.ItemDataRole.UserRole, note.id)
            self.sidebar.addItem(item)
            
            # If note is already open, map the item to its editor
            if note.id in self.editors:
                self.editor_items[self.editors[note.id]] = item
    
    def toggle_favorite(self):
        """Toggle favorite status of current note"""
        if not self.current_note_id:
            return
        
        note = self.db.get_note(self.current_note_id)
        if note:
            note.is_favorite = not note.is_favorite
            self.db.update_note(note)
            
            # Update sidebar item
            item = self.editor_items[self.current_editor]
            display_name = note.title or "Untitled"
            if note.is_favorite:
                display_name = "⭐ " + display_name
            item.setText(display_name)
    
    def delete_current_note(self):
        """Delete current note (soft delete)"""
        if not self.current_note_id:
            return
        
        reply = QMessageBox.question(
            self, "Delete Note",
            "Are you sure you want to delete this note?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_note(self.current_note_id, permanent=False)
            self._close_editor(self.current_editor, self.current_note_id)
            self.load_notes_from_db()
    
    def restore_deleted_note(self):
        """Restore a deleted note"""
        # Show dialog to select note to restore
        notes = self.db.get_all_notes(include_deleted=True)
        deleted = [n for n in notes if n.is_deleted]
        
        if not deleted:
            QMessageBox.information(self, "Info", "No deleted notes to restore")
            return
        
        items = [f"{n.title or 'Untitled'} ({n.updated_at.strftime('%Y-%m-%d')})" for n in deleted]
        item, ok = QInputDialog.getItem(self, "Restore Note", "Select note to restore:", items, 0, False)
        
        if ok:
            idx = items.index(item)
            note = deleted[idx]
            if self.db.restore_note(note.id):
                QMessageBox.information(self, "Success", "Note restored successfully")
                self.load_notes_from_db()
    
    def export_current_note(self):
        """Export current note"""
        if self.current_note_id:
            self.exporter.export_note(self.current_note_id, self)
    
    def new_from_template(self):
        """Create new note from template"""
        templates = TemplateManager.get_template_names()
        template, ok = QInputDialog.getItem(
            self, "New from Template", "Select template:", templates, 0, False
        )
        
        if ok:
            title, ok = QInputDialog.getText(
                self, "Note Title", "Enter note title:"
            )
            if ok:
                note = TemplateManager.create_note_from_template(template, title or template)
                note_id = self.db.create_note(note)
                
                editor = RichEditor()
                editor.blockSignals(True)
                editor.set_plain_text(note.content)
                editor.blockSignals(False)
                editor.text_changed.connect(self.on_editor_text_changed)
                editor.cursor_position_changed.connect(self.on_cursor_position_changed)
                editor.setFont(QFont("Monospace", self.font_size))
                
                self.editor_stack.addWidget(editor)
                item = QListWidgetItem(note.title)
                self.sidebar.addItem(item)
                
                self.editors[note_id] = editor
                self.editor_items[editor] = item
                
                self.formatting_toolbar.set_editor(editor)
                self.tags_widget.set_current_note(note_id)
                self.switch_to_editor(editor, note_id)
    
    def on_tag_added(self, note_id, tag_id):
        """Handle tag added to note"""
        if note_id == self.current_note_id:
            # Refresh note display if needed
            pass
    
    # Sync methods
    def set_sync_folder(self):
        """Set sync folder"""
        if self.folder_sync.choose_sync_folder(self):
            self.settings.set_sync_folder(self.folder_sync.get_sync_folder())
            QMessageBox.information(
                self, 
                "Sync Folder Set", 
                f"Sync folder set to:\n{self.folder_sync.get_sync_folder()}"
            )
    
    def sync_from_folder(self):
        """Import files from sync folder to database"""
        if not self.folder_sync.get_sync_folder():
            reply = QMessageBox.question(
                self,
                "No Sync Folder",
                "Sync folder not set. Would you like to set it now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.set_sync_folder()
            else:
                return
        
        if not self.folder_sync.get_sync_folder():
            return
        
        # Show progress
        reply = QMessageBox.question(
            self,
            "Sync from Folder",
            f"Import all files from:\n{self.folder_sync.get_sync_folder()}\n\nThis will add new files to database. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = self.folder_sync.sync_from_folder_to_db(self)
            QMessageBox.information(
                self,
                "Sync Complete",
                f"Imported: {result['imported']} files\n"
                f"Skipped: {result['skipped']} files\n"
                f"Errors: {result['errors']} files"
            )
            # Reload notes
            self.load_notes_from_db()
    
    def sync_to_folder(self):
        """Export notes from database to sync folder"""
        if not self.folder_sync.get_sync_folder():
            reply = QMessageBox.question(
                self,
                "No Sync Folder",
                "Sync folder not set. Would you like to set it now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.set_sync_folder()
            else:
                return
        
        if not self.folder_sync.get_sync_folder():
            return
        
        # Show progress
        reply = QMessageBox.question(
            self,
            "Sync to Folder",
            f"Export all notes to:\n{self.folder_sync.get_sync_folder()}\n\nThis will create/overwrite files. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = self.folder_sync.sync_from_db_to_folder(self)
            QMessageBox.information(
                self,
                "Sync Complete",
                f"Exported: {result['exported']} notes\n"
                f"Skipped: {result['skipped']} notes\n"
                f"Errors: {result['errors']} notes"
            )
    
    def sync_both_ways(self):
        """Sync both ways: import from folder and export to folder"""
        if not self.folder_sync.get_sync_folder():
            reply = QMessageBox.question(
                self,
                "No Sync Folder",
                "Sync folder not set. Would you like to set it now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.set_sync_folder()
            else:
                return
        
        if not self.folder_sync.get_sync_folder():
            return
        
        # Show progress
        reply = QMessageBox.question(
            self,
            "Sync Both Ways",
            f"Sync database with folder:\n{self.folder_sync.get_sync_folder()}\n\n"
            "This will:\n"
            "1. Import new files from folder to database\n"
            "2. Export all notes from database to folder\n\n"
            "Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = self.folder_sync.sync_both_ways(self)
            QMessageBox.information(
                self,
                "Sync Complete",
                f"Imported: {result['imported']} files\n"
                f"Exported: {result['exported']} notes\n"
                f"Skipped: {result['skipped']} items\n"
                f"Errors: {result['errors']} items"
            )
            # Reload notes
            self.load_notes_from_db()
    
    def on_reminder_triggered(self, reminder, note):
        """Handle reminder notification"""
        # Show message box
        message = reminder.message if reminder.message else "Reminder time!"
        reply = QMessageBox.information(
            self,
            f"📅 Reminder: {note.title or 'Untitled'}",
            f"{message}\n\n"
            f"Time: {reminder.reminder_time.strftime('%d/%m/%Y %H:%M') if reminder.reminder_time else 'N/A'}\n\n"
            f"Would you like to open this note?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Open the note
            if note.id in self.editors:
                self.switch_to_editor(self.editors[note.id], note.id)
            else:
                self.open_note_by_id(note.id)
            
            # Switch to reminders tab to see the reminder
            self.sidebar_tabs.setCurrentWidget(self.reminder_widget)
        
        # Mark reminder as completed (optional - user can uncheck if needed)
        # self.db.complete_reminder(reminder.id)

