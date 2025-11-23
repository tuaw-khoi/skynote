"""
Search widget for notes
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QLabel, QCheckBox, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence

from .database import Database
from .models import Note


class SearchWidget(QWidget):
    """Widget for searching notes"""
    
    note_selected = pyqtSignal(int)  # note_id
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        
        # Search input
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search notes...")
        self.search_input.textChanged.connect(self.on_search_text_changed)
        self.search_input.returnPressed.connect(self.perform_search)
        search_layout.addWidget(self.search_input)
        
        self.search_btn = QPushButton("Search")
        self.search_btn.clicked.connect(self.perform_search)
        search_layout.addWidget(self.search_btn)
        layout.addLayout(search_layout)
        
        # Filter options
        filter_layout = QVBoxLayout()
        
        favorites_layout = QHBoxLayout()
        self.filter_favorites = QCheckBox("Favorites only")
        self.filter_favorites.toggled.connect(self.perform_search)
        favorites_layout.addWidget(self.filter_favorites)
        favorites_layout.addStretch()
        filter_layout.addLayout(favorites_layout)
        
        category_layout = QHBoxLayout()
        category_layout.addWidget(QLabel("Category:"))
        self.filter_category = QComboBox()
        self.filter_category.addItem("All Categories", None)
        self.filter_category.currentIndexChanged.connect(self.perform_search)
        self.load_categories()
        category_layout.addWidget(self.filter_category)
        filter_layout.addLayout(category_layout)
        
        tag_layout = QHBoxLayout()
        tag_layout.addWidget(QLabel("Tag:"))
        self.filter_tag = QComboBox()
        self.filter_tag.addItem("All Tags", None)
        self.filter_tag.currentIndexChanged.connect(self.perform_search)
        self.load_tags()
        tag_layout.addWidget(self.filter_tag)
        filter_layout.addLayout(tag_layout)
        
        layout.addLayout(filter_layout)
        
        # Results
        layout.addWidget(QLabel("Search Results:"))
        self.results_list = QListWidget()
        self.results_list.itemDoubleClicked.connect(self.on_result_double_clicked)
        layout.addWidget(self.results_list)
    
    def load_categories(self):
        """Load categories for filter"""
        # Clear existing items except "All Categories"
        while self.filter_category.count() > 1:
            self.filter_category.removeItem(1)
        
        categories = self.db.get_all_categories()
        for category in categories:
            self.filter_category.addItem(category.name, category.id)
    
    def load_tags(self):
        """Load tags for filter"""
        tags = self.db.get_all_tags()
        for tag in tags:
            self.filter_tag.addItem(tag.name, tag.id)
    
    def on_search_text_changed(self, text):
        """Handle search text change - auto search"""
        if len(text) >= 2 or len(text) == 0:
            self.perform_search()
    
    def perform_search(self):
        """Perform search with filters"""
        query = self.search_input.text().strip()
        self.results_list.clear()
        
        # Get all notes if no query, or search if query exists
        if query:
            notes = self.db.search_notes(query, include_deleted=False)
        else:
            # If no query, show all notes (with filters applied)
            notes = self.db.get_all_notes(include_deleted=False)
        
        # Apply favorite filter
        if self.filter_favorites.isChecked():
            notes = [n for n in notes if n.is_favorite]
        
        # Apply category filter
        category_id = self.filter_category.currentData()
        if category_id is not None:
            notes = [n for n in notes if n.category_id == category_id]
        
        # Apply tag filter
        tag_id = self.filter_tag.currentData()
        if tag_id is not None:
            # Get notes with this tag
            notes_with_tag = self.db.get_notes_by_tag(tag_id)
            note_ids_with_tag = {n.id for n in notes_with_tag}
            notes = [n for n in notes if n.id in note_ids_with_tag]
        
        # Display results
        if not notes:
            item = QListWidgetItem("(No results)")
            item.setFlags(Qt.ItemFlag.NoItemFlags)  # Disable item
            self.results_list.addItem(item)
        else:
            for note in notes:
                display_text = note.title or "Untitled"
                if note.is_favorite:
                    display_text = "⭐ " + display_text
                item = QListWidgetItem(display_text)
                item.setData(Qt.ItemDataRole.UserRole, note.id)
                preview = note.content[:100] + "..." if len(note.content) > 100 else note.content
                item.setToolTip(f"Title: {note.title}\n\n{preview}")
                self.results_list.addItem(item)
    
    def on_result_double_clicked(self, item):
        """Handle result double click"""
        note_id = item.data(Qt.ItemDataRole.UserRole)
        self.note_selected.emit(note_id)

