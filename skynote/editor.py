"""
Editor widget for text editing
"""

from PyQt6.QtWidgets import QPlainTextEdit
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class Editor(QPlainTextEdit):
    """Custom text editor widget"""
    
    # Signals
    text_changed = pyqtSignal()
    cursor_position_changed = pyqtSignal(int, int)  # line, column
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFont(QFont("Monospace", 12))
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        
        # Connect signals
        self.textChanged.connect(self._on_text_changed)
        self.cursorPositionChanged.connect(self._on_cursor_position_changed)
        
        self._is_dirty = False
        self._file_path = None
    
    def _on_text_changed(self):
        """Handle text change"""
        self._is_dirty = True
        self.text_changed.emit()
    
    def _on_cursor_position_changed(self):
        """Handle cursor position change"""
        cursor = self.textCursor()
        line = cursor.blockNumber() + 1
        column = cursor.columnNumber() + 1
        self.cursor_position_changed.emit(line, column)
    
    def set_file_path(self, path):
        """Set the file path for this editor"""
        self._file_path = path
        self._is_dirty = False
    
    def get_file_path(self):
        """Get the file path"""
        return self._file_path
    
    def is_dirty(self):
        """Check if editor has unsaved changes"""
        return self._is_dirty
    
    def set_dirty(self, dirty):
        """Set dirty state"""
        self._is_dirty = dirty
    
    def get_file_name(self):
        """Get file name from path"""
        if self._file_path:
            import os
            return os.path.basename(self._file_path)
        return "Untitled"
    
    def set_zoom(self, delta):
        """Zoom in/out by delta"""
        font = self.font()
        new_size = font.pointSize() + delta
        if new_size >= 6 and new_size <= 72:
            font.setPointSize(new_size)
            self.setFont(font)
            return new_size
        return font.pointSize()
    
    def reset_zoom(self, size=12):
        """Reset zoom to default size"""
        font = self.font()
        font.setPointSize(size)
        self.setFont(font)

