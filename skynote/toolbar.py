"""
Formatting toolbar for rich text editor
"""

from PyQt6.QtWidgets import (
    QToolBar, QComboBox, QFontComboBox, QColorDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QColor, QKeySequence, QFont, QAction


class FormattingToolbar(QToolBar):
    """Formatting toolbar for rich text editing"""
    
    def __init__(self, parent=None):
        super().__init__("Formatting", parent)
        self.setObjectName("FormattingToolbar")  # Fix warning about objectName
        self.editor = None
        self.init_ui()
    
    def set_editor(self, editor):
        """Set the editor to format"""
        self.editor = editor
    
    def init_ui(self):
        """Initialize toolbar UI"""
        # Bold
        self.action_bold = QAction("Bold", self)
        self.action_bold.setShortcut(QKeySequence("Ctrl+B"))
        self.action_bold.setCheckable(True)
        self.action_bold.triggered.connect(self.toggle_bold)
        self.addAction(self.action_bold)
        
        # Italic
        self.action_italic = QAction("Italic", self)
        self.action_italic.setShortcut(QKeySequence("Ctrl+I"))
        self.action_italic.setCheckable(True)
        self.action_italic.triggered.connect(self.toggle_italic)
        self.addAction(self.action_italic)
        
        # Underline
        self.action_underline = QAction("Underline", self)
        self.action_underline.setShortcut(QKeySequence("Ctrl+U"))
        self.action_underline.setCheckable(True)
        self.action_underline.triggered.connect(self.toggle_underline)
        self.addAction(self.action_underline)
        
        self.addSeparator()
        
        # Font family
        self.font_combo = QFontComboBox()
        self.font_combo.currentFontChanged.connect(self.change_font)
        self.addWidget(self.font_combo)
        
        # Font size
        self.font_size_combo = QComboBox()
        self.font_size_combo.setEditable(True)
        self.font_size_combo.addItems(["8", "9", "10", "11", "12", "14", "16", "18", "20", "24", "28", "32", "36", "48", "72"])
        self.font_size_combo.setCurrentText("12")
        self.font_size_combo.currentTextChanged.connect(self.change_font_size)
        self.addWidget(self.font_size_combo)
        
        self.addSeparator()
        
        # Text color
        self.action_text_color = QAction("Text Color", self)
        self.action_text_color.triggered.connect(self.change_text_color)
        self.addAction(self.action_text_color)
        
        self.addSeparator()
        
        # Headings
        self.heading_combo = QComboBox()
        self.heading_combo.addItems(["Normal", "Heading 1", "Heading 2", "Heading 3", "Heading 4", "Heading 5", "Heading 6"])
        self.heading_combo.currentIndexChanged.connect(self.change_heading)
        self.addWidget(self.heading_combo)
        
        self.addSeparator()
        
        # Bullet list
        self.action_bullet_list = QAction("Bullet List", self)
        self.action_bullet_list.triggered.connect(self.insert_bullet_list)
        self.addAction(self.action_bullet_list)
        
        # Numbered list
        self.action_numbered_list = QAction("Numbered List", self)
        self.action_numbered_list.triggered.connect(self.insert_numbered_list)
        self.addAction(self.action_numbered_list)
        
        self.addSeparator()
        
        # Alignment
        self.action_align_left = QAction("Align Left", self)
        self.action_align_left.triggered.connect(lambda: self.set_alignment(Qt.AlignmentFlag.AlignLeft))
        self.addAction(self.action_align_left)
        
        self.action_align_center = QAction("Align Center", self)
        self.action_align_center.triggered.connect(lambda: self.set_alignment(Qt.AlignmentFlag.AlignCenter))
        self.addAction(self.action_align_center)
        
        self.action_align_right = QAction("Align Right", self)
        self.action_align_right.triggered.connect(lambda: self.set_alignment(Qt.AlignmentFlag.AlignRight))
        self.addAction(self.action_align_right)
    
    def toggle_bold(self):
        """Toggle bold formatting"""
        if self.editor:
            self.editor.set_bold()
            self.update_formatting()
    
    def toggle_italic(self):
        """Toggle italic formatting"""
        if self.editor:
            self.editor.set_italic()
            self.update_formatting()
    
    def toggle_underline(self):
        """Toggle underline formatting"""
        if self.editor:
            self.editor.set_underline()
            self.update_formatting()
    
    def change_font(self, font):
        """Change font family"""
        if self.editor:
            self.editor.set_font_family(font.family())
    
    def change_font_size(self, size):
        """Change font size"""
        if self.editor:
            try:
                self.editor.set_font_size(int(size))
            except ValueError:
                pass
    
    def change_text_color(self):
        """Change text color"""
        if self.editor:
            color = QColorDialog.getColor(self.editor.textColor(), self, "Choose Text Color")
            if color.isValid():
                self.editor.set_text_color(color)
    
    def change_heading(self, index):
        """Change heading level"""
        if self.editor:
            self.editor.set_heading(index)
    
    def insert_bullet_list(self):
        """Insert bullet list"""
        if self.editor:
            self.editor.insert_bullet_list()
    
    def insert_numbered_list(self):
        """Insert numbered list"""
        if self.editor:
            self.editor.insert_numbered_list()
    
    def set_alignment(self, alignment):
        """Set text alignment"""
        if self.editor:
            self.editor.set_alignment(alignment)
    
    def update_formatting(self):
        """Update toolbar buttons based on current formatting"""
        if not self.editor:
            return
        
        cursor = self.editor.textCursor()
        char_format = cursor.charFormat()
        
        # Update bold
        self.action_bold.setChecked(char_format.fontWeight() == QFont.Weight.Bold)
        
        # Update italic
        self.action_italic.setChecked(char_format.fontItalic())
        
        # Update underline
        self.action_underline.setChecked(char_format.fontUnderline())

