"""
Simple file selection dialog using QListWidget
"""

import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QLabel, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt


class SimpleFileDialog(QDialog):
    """Simple file selection dialog"""
    
    def __init__(self, parent=None, start_dir=None):
        super().__init__(parent)
        self.selected_file = None
        self.current_dir = start_dir or os.path.expanduser("~")
        self.init_ui()
        self.load_directory(self.current_dir)
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Chọn File để Mở")
        self.setMinimumSize(600, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        
        # Directory navigation
        nav_layout = QHBoxLayout()
        self.path_input = QLineEdit()
        self.path_input.setText(self.current_dir)
        self.path_input.returnPressed.connect(self.on_path_entered)
        nav_layout.addWidget(QLabel("Thư mục:"))
        nav_layout.addWidget(self.path_input)
        
        self.browse_btn = QPushButton("Duyệt...")
        self.browse_btn.clicked.connect(self.browse_directory)
        nav_layout.addWidget(self.browse_btn)
        layout.addLayout(nav_layout)
        
        # File list
        layout.addWidget(QLabel("Files:"))
        self.file_list = QListWidget()
        self.file_list.itemDoubleClicked.connect(self.on_file_double_clicked)
        layout.addWidget(self.file_list)
        
        # File path input
        file_layout = QHBoxLayout()
        file_layout.addWidget(QLabel("File path:"))
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("Nhập đường dẫn file đầy đủ...")
        self.file_input.returnPressed.connect(self.accept_file)
        file_layout.addWidget(self.file_input)
        layout.addLayout(file_layout)
        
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
    
    def browse_directory(self):
        """Browse for directory"""
        dir_path = QFileDialog.getExistingDirectory(
            self, "Chọn Thư Mục", self.current_dir
        )
        if dir_path:
            self.load_directory(dir_path)
    
    def on_path_entered(self):
        """Handle path input"""
        path = self.path_input.text().strip()
        if os.path.isdir(path):
            self.load_directory(path)
        else:
            QMessageBox.warning(self, "Warning", "Thư mục không tồn tại")
    
    def load_directory(self, directory):
        """Load files from directory"""
        self.current_dir = directory
        self.path_input.setText(directory)
        self.file_list.clear()
        
        try:
            # Add parent directory
            if directory != "/" and directory != os.path.expanduser("~"):
                parent_item = QListWidgetItem(".. (lên thư mục)")
                parent_item.setData(Qt.ItemDataRole.UserRole, os.path.dirname(directory))
                self.file_list.addItem(parent_item)
            
            # List files and directories
            items = []
            for item in os.listdir(directory):
                item_path = os.path.join(directory, item)
                if os.path.isfile(item_path):
                    items.append((item, item_path, "file"))
                elif os.path.isdir(item_path):
                    items.append((item + "/", item_path, "dir"))
            
            # Sort: directories first, then files
            items.sort(key=lambda x: (x[2] != "dir", x[0].lower()))
            
            for name, path, item_type in items:
                list_item = QListWidgetItem(name)
                list_item.setData(Qt.ItemDataRole.UserRole, path)
                if item_type == "dir":
                    list_item.setForeground(Qt.GlobalColor.blue)
                self.file_list.addItem(list_item)
                
        except PermissionError:
            QMessageBox.warning(self, "Error", "Không có quyền truy cập thư mục này")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Lỗi: {str(e)}")
    
    def on_file_double_clicked(self, item):
        """Handle file double click"""
        path = item.data(Qt.ItemDataRole.UserRole)
        if os.path.isdir(path):
            self.load_directory(path)
        elif os.path.isfile(path):
            self.file_input.setText(path)
            self.accept_file()
    
    def accept_file(self):
        """Accept selected file"""
        file_path = self.file_input.text().strip()
        
        if not file_path:
            # Try selected item
            current_item = self.file_list.currentItem()
            if current_item:
                path = current_item.data(Qt.ItemDataRole.UserRole)
                if path and os.path.isfile(path):
                    file_path = path
                else:
                    QMessageBox.warning(self, "Warning", "Vui lòng chọn file hoặc nhập đường dẫn")
                    return
            else:
                QMessageBox.warning(self, "Warning", "Vui lòng chọn file hoặc nhập đường dẫn")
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

