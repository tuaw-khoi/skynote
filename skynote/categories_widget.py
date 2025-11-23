"""
Categories management widget
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
    QTreeWidget, QTreeWidgetItem, QColorDialog, QInputDialog, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor

from .database import Database
from .models import Category


class CategoriesWidget(QWidget):
    """Widget for managing categories"""
    
    category_selected = pyqtSignal(int)  # category_id
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        self.load_categories()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        
        # Add category section
        add_layout = QHBoxLayout()
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("Enter category name...")
        self.category_input.returnPressed.connect(self.add_category)
        add_layout.addWidget(self.category_input)
        
        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.add_category)
        add_layout.addWidget(self.add_btn)
        layout.addLayout(add_layout)
        
        # Categories tree
        self.categories_tree = QTreeWidget()
        self.categories_tree.setHeaderLabel("Categories")
        self.categories_tree.itemDoubleClicked.connect(self.on_category_double_clicked)
        layout.addWidget(self.categories_tree)
    
    def load_categories(self):
        """Load all categories"""
        self.categories_tree.clear()
        
        # Load root categories
        root_categories = self.db.get_root_categories()
        for category in root_categories:
            item = self._create_tree_item(category)
            self.categories_tree.addTopLevelItem(item)
            self._load_child_categories(item, category.id)
        
        self.categories_tree.expandAll()
    
    def _create_tree_item(self, category):
        """Create tree item for category"""
        item = QTreeWidgetItem([category.name])
        item.setData(0, Qt.ItemDataRole.UserRole, category.id)
        if category.color:
            item.setForeground(0, QColor(category.color))
        return item
    
    def _load_child_categories(self, parent_item, parent_id):
        """Load child categories recursively"""
        children = self.db.get_child_categories(parent_id)
        for category in children:
            item = self._create_tree_item(category)
            parent_item.addChild(item)
            self._load_child_categories(item, category.id)
    
    def add_category(self):
        """Add a new category"""
        name = self.category_input.text().strip()
        if not name:
            return
        
        # Check if category exists
        existing = self.db.get_all_categories()
        if any(cat.name.lower() == name.lower() for cat in existing):
            QMessageBox.warning(self, "Warning", "Category already exists")
            return
        
        # Ask for parent category
        parent_id = None
        selected_items = self.categories_tree.selectedItems()
        if selected_items:
            parent_id = selected_items[0].data(0, Qt.ItemDataRole.UserRole)
        
        category = Category(name=name, parent_id=parent_id)
        self.db.create_category(category)
        
        self.category_input.clear()
        self.load_categories()
    
    def on_category_double_clicked(self, item, column):
        """Handle category double click"""
        category_id = item.data(0, Qt.ItemDataRole.UserRole)
        self.category_selected.emit(category_id)

