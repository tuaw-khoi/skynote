"""
Sync functionality between database and filesystem folder
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Optional

from PyQt6.QtWidgets import QFileDialog, QMessageBox

from .database import Database
from .models import Note


class FolderSync:
    """Sync notes between database and a folder"""
    
    def __init__(self, db: Database):
        self.db = db
        self.sync_folder = None
    
    def set_sync_folder(self, folder_path: str):
        """Set the folder to sync with"""
        if os.path.isdir(folder_path):
            self.sync_folder = folder_path
            return True
        return False
    
    def get_sync_folder(self) -> Optional[str]:
        """Get current sync folder"""
        return self.sync_folder
    
    def choose_sync_folder(self, parent_widget=None) -> bool:
        """Let user choose sync folder"""
        folder = QFileDialog.getExistingDirectory(
            parent_widget,
            "Chọn Thư Mục Đồng Bộ / Choose Sync Folder"
        )
        
        if folder:
            self.sync_folder = folder
            return True
        return False
    
    def sync_from_folder_to_db(self, parent_widget=None) -> dict:
        """Import all files from sync folder to database"""
        if not self.sync_folder or not os.path.isdir(self.sync_folder):
            if parent_widget:
                QMessageBox.warning(parent_widget, "Warning", "Sync folder not set")
            return {"imported": 0, "skipped": 0, "errors": 0}
        
        imported = 0
        skipped = 0
        errors = 0
        
        # Get all files in folder
        for root, dirs, files in os.walk(self.sync_folder):
            for file in files:
                file_path = os.path.join(root, file)
                
                # Skip hidden files and certain extensions
                if file.startswith('.') or file.endswith('.swp'):
                    continue
                
                try:
                    # Check if file already exists in database (by title)
                    file_name = os.path.splitext(file)[0]
                    existing_notes = self.db.search_notes(file_name)
                    
                    # Skip if already exists
                    if any(note.title == file_name for note in existing_notes):
                        skipped += 1
                        continue
                    
                    # Read file content
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Create note
                    note = Note(
                        title=file_name,
                        content=content
                    )
                    self.db.create_note(note)
                    imported += 1
                    
                except Exception as e:
                    errors += 1
                    print(f"Error importing {file_path}: {e}")
        
        return {"imported": imported, "skipped": skipped, "errors": errors}
    
    def sync_from_db_to_folder(self, parent_widget=None) -> dict:
        """Export all notes from database to sync folder"""
        if not self.sync_folder or not os.path.isdir(self.sync_folder):
            if parent_widget:
                QMessageBox.warning(parent_widget, "Warning", "Sync folder not set")
            return {"exported": 0, "skipped": 0, "errors": 0}
        
        exported = 0
        skipped = 0
        errors = 0
        
        # Get all notes from database
        notes = self.db.get_all_notes(include_deleted=False)
        
        for note in notes:
            try:
                # Create safe filename
                safe_title = self._sanitize_filename(note.title or "Untitled")
                file_path = os.path.join(self.sync_folder, f"{safe_title}.txt")
                
                # Handle duplicates
                counter = 1
                while os.path.exists(file_path):
                    file_path = os.path.join(self.sync_folder, f"{safe_title}_{counter}.txt")
                    counter += 1
                
                # Write file
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(note.content)
                
                exported += 1
                
            except Exception as e:
                errors += 1
                print(f"Error exporting note {note.id}: {e}")
        
        return {"exported": exported, "skipped": skipped, "errors": errors}
    
    def sync_both_ways(self, parent_widget=None) -> dict:
        """Sync both ways: import from folder and export to folder"""
        result = {
            "imported": 0,
            "exported": 0,
            "skipped": 0,
            "errors": 0
        }
        
        # Import from folder
        import_result = self.sync_from_folder_to_db(parent_widget)
        result["imported"] = import_result["imported"]
        result["skipped"] += import_result["skipped"]
        result["errors"] += import_result["errors"]
        
        # Export to folder
        export_result = self.sync_from_db_to_folder(parent_widget)
        result["exported"] = export_result["exported"]
        result["skipped"] += export_result["skipped"]
        result["errors"] += export_result["errors"]
        
        return result
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for filesystem"""
        # Remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        # Limit length
        if len(filename) > 100:
            filename = filename[:100]
        return filename

