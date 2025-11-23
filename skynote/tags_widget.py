"""
Tags management widget
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QColorDialog, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor

from .database import Database
from .models import Tag


class TagsWidget(QWidget):
    """Widget for managing tags"""
    
    tag_selected = pyqtSignal(int)  # tag_id
    tag_added = pyqtSignal(int, int)  # note_id, tag_id
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_note_id = None
        self.init_ui()
        self.load_tags()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        
        # Add tag section
        add_layout = QHBoxLayout()
        self.tag_input = QLineEdit()
        self.tag_input.setPlaceholderText("Enter tag name...")
        self.tag_input.returnPressed.connect(self.add_tag)
        add_layout.addWidget(self.tag_input)
        
        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.add_tag)
        add_layout.addWidget(self.add_btn)
        layout.addLayout(add_layout)
        
        # Tags list
        self.tags_list = QListWidget()
        self.tags_list.itemDoubleClicked.connect(self.on_tag_double_clicked)
        layout.addWidget(self.tags_list)
        
        # Note tags section
        layout.addWidget(QLabel("Note Tags:"))
        self.note_tags_list = QListWidget()
        self.note_tags_list.itemDoubleClicked.connect(self.remove_tag_from_note)
        layout.addWidget(self.note_tags_list)
    
    def load_tags(self):
        """Load all tags"""
        self.tags_list.clear()
        tags = self.db.get_all_tags()
        for tag in tags:
            item = QListWidgetItem(tag.name)
            item.setData(Qt.ItemDataRole.UserRole, tag.id)
            if tag.color:
                item.setForeground(QColor(tag.color))
            self.tags_list.addItem(item)
    
    def set_current_note(self, note_id):
        """Set current note for tag management"""
        self.current_note_id = note_id
        self.update_note_tags()
    
    def update_note_tags(self):
        """Update note tags list"""
        self.note_tags_list.clear()
        if self.current_note_id:
            tags = self.db.get_tags_by_note(self.current_note_id)
            for tag in tags:
                item = QListWidgetItem(tag.name)
                item.setData(Qt.ItemDataRole.UserRole, tag.id)
                if tag.color:
                    item.setForeground(QColor(tag.color))
                self.note_tags_list.addItem(item)
    
    def add_tag(self):
        """Add a new tag"""
        name = self.tag_input.text().strip()
        if not name:
            return
        
        tag = Tag(name=name)
        tag_id = self.db.create_tag(tag)
        
        if tag_id:
            self.tag_input.clear()
            self.load_tags()
            
            # Add to current note if available
            if self.current_note_id:
                self.db.add_tag_to_note(self.current_note_id, tag_id)
                self.update_note_tags()
                self.tag_added.emit(self.current_note_id, tag_id)
    
    def on_tag_double_clicked(self, item):
        """Handle tag double click - add to current note"""
        if not self.current_note_id:
            QMessageBox.information(self, "Info", "Please select a note first")
            return
        
        tag_id = item.data(Qt.ItemDataRole.UserRole)
        if self.db.add_tag_to_note(self.current_note_id, tag_id):
            self.update_note_tags()
            self.tag_added.emit(self.current_note_id, tag_id)
    
    def remove_tag_from_note(self, item):
        """Remove tag from current note"""
        if not self.current_note_id:
            return
        
        tag_id = item.data(Qt.ItemDataRole.UserRole)
        if self.db.remove_tag_from_note(self.current_note_id, tag_id):
            self.update_note_tags()

