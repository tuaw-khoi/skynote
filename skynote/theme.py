"""
Theme management for SkyNote
"""

from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt


class Theme:
    """Theme definitions for light and dark modes with modern design"""
    
    LIGHT = "light"
    DARK = "dark"
    
    # Modern color scheme
    LIGHT_BG = QColor(250, 250, 252)
    LIGHT_SIDEBAR = QColor(245, 245, 247)
    LIGHT_BORDER = QColor(220, 220, 225)
    LIGHT_HOVER = QColor(240, 240, 245)
    LIGHT_SELECTED = QColor(74, 144, 226)  # Modern blue
    LIGHT_TEXT = QColor(30, 30, 35)
    LIGHT_TEXT_SECONDARY = QColor(100, 100, 110)
    
    DARK_BG = QColor(26, 26, 30)
    DARK_SIDEBAR = QColor(32, 32, 36)
    DARK_BORDER = QColor(50, 50, 55)
    DARK_HOVER = QColor(40, 40, 45)
    DARK_SELECTED = QColor(74, 144, 226)  # Modern blue
    DARK_TEXT = QColor(240, 240, 245)
    DARK_TEXT_SECONDARY = QColor(160, 160, 170)
    
    @staticmethod
    def get_light_palette():
        """Returns modern light theme palette"""
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, Theme.LIGHT_BG)
        palette.setColor(QPalette.ColorRole.WindowText, Theme.LIGHT_TEXT)
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, Theme.LIGHT_SIDEBAR)
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(50, 50, 55))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Text, Theme.LIGHT_TEXT)
        palette.setColor(QPalette.ColorRole.Button, Theme.LIGHT_SIDEBAR)
        palette.setColor(QPalette.ColorRole.ButtonText, Theme.LIGHT_TEXT)
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 80, 80))
        palette.setColor(QPalette.ColorRole.Link, Theme.LIGHT_SELECTED)
        palette.setColor(QPalette.ColorRole.Highlight, Theme.LIGHT_SELECTED)
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        return palette
    
    @staticmethod
    def get_dark_palette():
        """Returns modern dark theme palette"""
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, Theme.DARK_BG)
        palette.setColor(QPalette.ColorRole.WindowText, Theme.DARK_TEXT)
        palette.setColor(QPalette.ColorRole.Base, QColor(30, 30, 35))
        palette.setColor(QPalette.ColorRole.AlternateBase, Theme.DARK_SIDEBAR)
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(50, 50, 55))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Text, Theme.DARK_TEXT)
        palette.setColor(QPalette.ColorRole.Button, Theme.DARK_SIDEBAR)
        palette.setColor(QPalette.ColorRole.ButtonText, Theme.DARK_TEXT)
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 100, 100))
        palette.setColor(QPalette.ColorRole.Link, Theme.DARK_SELECTED)
        palette.setColor(QPalette.ColorRole.Highlight, Theme.DARK_SELECTED)
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        return palette
    
    @staticmethod
    def get_sidebar_stylesheet(theme: str) -> str:
        """Get stylesheet for sidebar"""
        if theme == Theme.DARK:
            return f"""
                QListWidget {{
                    background-color: {Theme.DARK_SIDEBAR.name()};
                    border: none;
                    padding: 5px;
                }}
                QListWidget::item {{
                    padding: 8px;
                    border-radius: 6px;
                    margin: 2px;
                }}
                QListWidget::item:hover {{
                    background-color: {Theme.DARK_HOVER.name()};
                }}
                QListWidget::item:selected {{
                    background-color: {Theme.DARK_SELECTED.name()};
                    color: white;
                }}
            """
        else:
            return f"""
                QListWidget {{
                    background-color: {Theme.LIGHT_SIDEBAR.name()};
                    border: none;
                    padding: 5px;
                }}
                QListWidget::item {{
                    padding: 8px;
                    border-radius: 6px;
                    margin: 2px;
                }}
                QListWidget::item:hover {{
                    background-color: {Theme.LIGHT_HOVER.name()};
                }}
                QListWidget::item:selected {{
                    background-color: {Theme.LIGHT_SELECTED.name()};
                    color: white;
                }}
            """
    
    @staticmethod
    def get_button_stylesheet(theme: str) -> str:
        """Get stylesheet for buttons"""
        if theme == Theme.DARK:
            return f"""
                QPushButton {{
                    background-color: {Theme.DARK_SIDEBAR.name()};
                    color: {Theme.DARK_TEXT.name()};
                    border: 1px solid {Theme.DARK_BORDER.name()};
                    border-radius: 6px;
                    padding: 6px 12px;
                    min-height: 24px;
                }}
                QPushButton:hover {{
                    background-color: {Theme.DARK_HOVER.name()};
                }}
                QPushButton:pressed {{
                    background-color: {Theme.DARK_SELECTED.name()};
                    color: white;
                }}
            """
        else:
            return f"""
                QPushButton {{
                    background-color: {Theme.LIGHT_SIDEBAR.name()};
                    color: {Theme.LIGHT_TEXT.name()};
                    border: 1px solid {Theme.LIGHT_BORDER.name()};
                    border-radius: 6px;
                    padding: 6px 12px;
                    min-height: 24px;
                }}
                QPushButton:hover {{
                    background-color: {Theme.LIGHT_HOVER.name()};
                }}
                QPushButton:pressed {{
                    background-color: {Theme.LIGHT_SELECTED.name()};
                    color: white;
                }}
            """

