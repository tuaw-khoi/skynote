"""
Rich text editor widget for SkyNote
"""

from PyQt6.QtWidgets import QTextEdit
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QTextCharFormat, QTextListFormat, QTextBlockFormat, QTextCursor


class RichEditor(QTextEdit):
    """Rich text editor with formatting support"""
    
    # Signals
    text_changed = pyqtSignal()
    cursor_position_changed = pyqtSignal(int, int)  # line, column
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFont(QFont("Monospace", 12))
        
        # Connect signals
        self.textChanged.connect(self._on_text_changed)
        self.cursorPositionChanged.connect(self._on_cursor_position_changed)
        
        self._is_dirty = False
    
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
    
    def is_dirty(self):
        """Check if editor has unsaved changes"""
        return self._is_dirty
    
    def set_dirty(self, dirty):
        """Set dirty state"""
        self._is_dirty = dirty
    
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
    
    # Formatting methods
    def set_bold(self):
        """Toggle bold formatting"""
        fmt = QTextCharFormat()
        cursor = self.textCursor()
        current_weight = cursor.charFormat().fontWeight()
        fmt.setFontWeight(QFont.Weight.Bold if current_weight != QFont.Weight.Bold else QFont.Weight.Normal)
        cursor.mergeCharFormat(fmt)
        self.setTextCursor(cursor)
    
    def set_italic(self):
        """Toggle italic formatting"""
        fmt = QTextCharFormat()
        cursor = self.textCursor()
        fmt.setFontItalic(not cursor.charFormat().fontItalic())
        cursor.mergeCharFormat(fmt)
        self.setTextCursor(cursor)
    
    def set_underline(self):
        """Toggle underline formatting"""
        fmt = QTextCharFormat()
        cursor = self.textCursor()
        current_underline = cursor.charFormat().fontUnderline()
        fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SingleUnderline if not current_underline else QTextCharFormat.UnderlineStyle.NoUnderline)
        cursor.mergeCharFormat(fmt)
        self.setTextCursor(cursor)
    
    def set_font_size(self, size):
        """Set font size"""
        fmt = QTextCharFormat()
        fmt.setFontPointSize(size)
        cursor = self.textCursor()
        cursor.mergeCharFormat(fmt)
        self.setTextCursor(cursor)
    
    def set_font_family(self, family):
        """Set font family"""
        fmt = QTextCharFormat()
        fmt.setFontFamily(family)
        cursor = self.textCursor()
        cursor.mergeCharFormat(fmt)
        self.setTextCursor(cursor)
    
    def set_text_color(self, color):
        """Set text color"""
        fmt = QTextCharFormat()
        fmt.setForeground(color)
        cursor = self.textCursor()
        cursor.mergeCharFormat(fmt)
        self.setTextCursor(cursor)
    
    def textColor(self):
        """Get current text color"""
        cursor = self.textCursor()
        return cursor.charFormat().foreground().color()
    
    def set_heading(self, level):
        """Set heading level (1-6)"""
        cursor = self.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.LineUnderCursor)
        
        fmt = QTextBlockFormat()
        if level == 0:
            # Normal text
            fmt.setHeading(0)
        else:
            fmt.setHeading(level)
        
        cursor.mergeBlockFormat(fmt)
        self.setTextCursor(cursor)
    
    def insert_bullet_list(self):
        """Insert bullet list"""
        cursor = self.textCursor()
        list_format = QTextListFormat()
        list_format.setStyle(QTextListFormat.Style.ListDisc)
        cursor.createList(list_format)
    
    def insert_numbered_list(self):
        """Insert numbered list"""
        cursor = self.textCursor()
        list_format = QTextListFormat()
        list_format.setStyle(QTextListFormat.Style.ListDecimal)
        cursor.createList(list_format)
    
    def set_alignment(self, alignment):
        """Set text alignment"""
        cursor = self.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
        
        block_format = cursor.blockFormat()
        block_format.setAlignment(alignment)
        cursor.mergeBlockFormat(block_format)
        self.setTextCursor(cursor)
    
    def insert_link(self, url, text=None):
        """Insert a link"""
        cursor = self.textCursor()
        if text is None:
            text = url
        
        fmt = QTextCharFormat()
        fmt.setAnchor(True)
        fmt.setAnchorHref(url)
        fmt.setForeground(self.palette().color(self.palette().ColorRole.Link))
        fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SingleUnderline)
        
        cursor.insertText(text, fmt)
    
    def to_plain_text(self):
        """Get plain text content (for database storage)"""
        return self.toPlainText()
    
    def set_plain_text(self, text):
        """Set plain text content"""
        self.setPlainText(text)

