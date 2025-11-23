"""
Custom file browser dialog
"""

import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
    QTreeView, QLabel, QMessageBox, QListWidget, QListWidgetItem
)
from PyQt6.QtGui import QFileSystemModel
from PyQt6.QtCore import Qt, QDir


class FileBrowserDialog(QDialog):
    """Custom file browser dialog"""
    
    def __init__(self, parent=None, start_dir=None):
        super().__init__(parent)
        self.selected_file = None
        self.start_dir = start_dir or os.path.expanduser("~")
        self.current_dir = self.start_dir
        self.init_ui()
        self.load_directory(self.current_dir)
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Chọn File để Mở")
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout(self)
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        self.back_btn = QPushButton("← Back")
        self.back_btn.clicked.connect(self.go_back)
        nav_layout.addWidget(self.back_btn)
        
        self.home_btn = QPushButton("Home")
        self.home_btn.clicked.connect(self.go_home)
        nav_layout.addWidget(self.home_btn)
        
        nav_layout.addStretch()
        layout.addLayout(nav_layout)
        
        # Current directory label
        self.dir_label = QLabel(f"Thư mục: {self.current_dir}")
        layout.addWidget(self.dir_label)
        
        # File system model and tree view
        self.model = QFileSystemModel()
        self.model.setRootPath(self.current_dir)
        self.model.setFilter(QDir.Filter.Files | QDir.Filter.Dirs | QDir.Filter.NoDotAndDotDot)
        
        self.tree_view = QTreeView()
        self.tree_view.setModel(self.model)
        self.tree_view.setRootIndex(self.model.index(self.current_dir))
        self.tree_view.setColumnWidth(0, 300)
        self.tree_view.doubleClicked.connect(self.on_double_click)
        self.tree_view.clicked.connect(self.on_clicked)
        layout.addWidget(self.tree_view)
        
        # File path input
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("File:"))
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Nhập đường dẫn file hoặc chọn từ danh sách...")
        self.path_input.returnPressed.connect(self.accept_file)
        path_layout.addWidget(self.path_input)
        layout.addLayout(path_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.open_btn = QPushButton("Mở")
        self.open_btn.setDefault(True)
        self.open_btn.clicked.connect(self.accept_file)
        button_layout.addWidget(self.open_btn)
        
        self.cancel_btn = QPushButton("Hủy")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        # Ensure dialog is visible
        self.setModal(True)
    
    def load_directory(self, directory):
        """Load directory into tree view"""
        if os.path.isdir(directory):
            self.current_dir = directory
            self.dir_label.setText(f"Thư mục: {directory}")
            self.tree_view.setRootIndex(self.model.index(directory))
    
    def go_back(self):
        """Go to parent directory"""
        parent = os.path.dirname(self.current_dir)
        if parent and parent != self.current_dir:
            self.load_directory(parent)
    
    def go_home(self):
        """Go to home directory"""
        self.load_directory(os.path.expanduser("~"))
    
    def on_clicked(self, index):
        """Handle tree view click"""
        file_path = self.model.filePath(index)
        if os.path.isfile(file_path):
            self.path_input.setText(file_path)
        elif os.path.isdir(file_path):
            self.path_input.setText(file_path)
    
    def on_double_click(self, index):
        """Handle tree view double click"""
        file_path = self.model.filePath(index)
        if os.path.isfile(file_path):
            self.selected_file = file_path
            self.accept()
        elif os.path.isdir(file_path):
            # Navigate into directory
            self.load_directory(file_path)
    
    def accept_file(self):
        """Accept selected file"""
        file_path = self.path_input.text().strip()
        
        if not file_path:
            QMessageBox.warning(self, "Warning", "Vui lòng chọn hoặc nhập đường dẫn file")
            return
        
        # Expand ~ and resolve path
        file_path = os.path.expanduser(file_path)
        file_path = os.path.abspath(file_path)
        
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "Warning", f"File không tồn tại:\n{file_path}")
            return
        
        if not os.path.isfile(file_path):
            QMessageBox.warning(self, "Warning", "Đường dẫn không phải là file")
            return
        
        self.selected_file = file_path
        self.accept()
    
    def get_selected_file(self):
        """Get selected file path"""
        return self.selected_file

