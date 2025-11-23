"""
Settings management using QSettings
"""

from PyQt6.QtCore import QSettings


class AppSettings:
    """Manages application settings using QSettings"""
    
    def __init__(self):
        self.settings = QSettings("SkyNote", "SkyNote")
    
    def get_open_files(self):
        """Get list of previously open files"""
        files = self.settings.value("open_files", [])
        if isinstance(files, str):
            return [files] if files else []
        return files if files else []
    
    def set_open_files(self, files):
        """Save list of open files"""
        self.settings.setValue("open_files", files)
    
    def get_theme(self):
        """Get saved theme (light/dark)"""
        return self.settings.value("theme", "light")
    
    def set_theme(self, theme):
        """Save theme preference"""
        self.settings.setValue("theme", theme)
    
    def get_sidebar_visible(self):
        """Get sidebar visibility state"""
        return self.settings.value("sidebar_visible", True, type=bool)
    
    def set_sidebar_visible(self, visible):
        """Save sidebar visibility state"""
        self.settings.setValue("sidebar_visible", visible)
    
    def get_splitter_state(self):
        """Get splitter state (sizes)"""
        return self.settings.value("splitter_state")
    
    def set_splitter_state(self, state):
        """Save splitter state"""
        self.settings.setValue("splitter_state", state)
    
    def get_window_geometry(self):
        """Get window geometry (size and position)"""
        return self.settings.value("window_geometry")
    
    def set_window_geometry(self, geometry):
        """Save window geometry"""
        self.settings.setValue("window_geometry", geometry)
    
    def get_window_state(self):
        """Get window state (maximized, etc.)"""
        return self.settings.value("window_state")
    
    def set_window_state(self, state):
        """Save window state"""
        self.settings.setValue("window_state", state)
    
    def get_font_size(self):
        """Get font size"""
        return self.settings.value("font_size", 12, type=int)
    
    def set_font_size(self, size):
        """Save font size"""
        self.settings.setValue("font_size", size)
    
    def get_sync_folder(self):
        """Get sync folder path"""
        return self.settings.value("sync_folder", "")
    
    def set_sync_folder(self, folder_path):
        """Save sync folder path"""
        self.settings.setValue("sync_folder", folder_path)

