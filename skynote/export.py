"""
Export functionality for notes
"""

import os
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import QFileDialog, QMessageBox

from .database import Database
from .models import Note


class NoteExporter:
    """Export notes to various formats"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def export_note(self, note_id: int, parent_widget=None):
        """Export a single note"""
        note = self.db.get_note(note_id)
        if not note:
            return False
        
        file_path, selected_filter = QFileDialog.getSaveFileName(
            parent_widget,
            "Export Note",
            note.title or "Untitled",
            "Text Files (*.txt);;HTML Files (*.html);;Markdown Files (*.md);;All Files (*)"
        )
        
        if not file_path:
            return False
        
        try:
            if file_path.endswith('.html') or selected_filter.startswith('HTML'):
                self._export_html(note, file_path)
            elif file_path.endswith('.md') or selected_filter.startswith('Markdown'):
                self._export_markdown(note, file_path)
            else:
                self._export_text(note, file_path)
            
            QMessageBox.information(parent_widget, "Success", "Note exported successfully!")
            return True
        except Exception as e:
            QMessageBox.critical(parent_widget, "Error", f"Failed to export note:\n{str(e)}")
            return False
    
    def export_multiple_notes(self, note_ids: list, parent_widget=None):
        """Export multiple notes to a folder"""
        if not note_ids:
            return False
        
        folder_path = QFileDialog.getExistingDirectory(
            parent_widget,
            "Select Export Folder"
        )
        
        if not folder_path:
            return False
        
        try:
            exported = 0
            for note_id in note_ids:
                note = self.db.get_note(note_id)
                if note:
                    # Create safe filename
                    filename = self._sanitize_filename(note.title or "Untitled")
                    file_path = os.path.join(folder_path, f"{filename}.txt")
                    
                    # Handle duplicates
                    counter = 1
                    while os.path.exists(file_path):
                        file_path = os.path.join(folder_path, f"{filename}_{counter}.txt")
                        counter += 1
                    
                    self._export_text(note, file_path)
                    exported += 1
            
            QMessageBox.information(
                parent_widget,
                "Success",
                f"Exported {exported} note(s) successfully!"
            )
            return True
        except Exception as e:
            QMessageBox.critical(parent_widget, "Error", f"Failed to export notes:\n{str(e)}")
            return False
    
    def _export_text(self, note: Note, file_path: str):
        """Export note as plain text"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"{note.title}\n")
            f.write("=" * len(note.title) + "\n\n")
            f.write(note.content)
            if note.content and not note.content.endswith('\n'):
                f.write("\n")
    
    def _export_html(self, note: Note, file_path: str):
        """Export note as HTML"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{self._escape_html(note.title or "Untitled")}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }}
        h1 {{ color: #333; border-bottom: 2px solid #333; padding-bottom: 10px; }}
        .meta {{ color: #666; font-size: 0.9em; margin-bottom: 20px; }}
        .content {{ line-height: 1.6; white-space: pre-wrap; }}
    </style>
</head>
<body>
    <h1>{self._escape_html(note.title or "Untitled")}</h1>
    <div class="meta">
        Created: {note.created_at.strftime("%Y-%m-%d %H:%M:%S")}<br>
        Updated: {note.updated_at.strftime("%Y-%m-%d %H:%M:%S")}
    </div>
    <div class="content">{self._escape_html(note.content)}</div>
</body>
</html>"""
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html)
    
    def _export_markdown(self, note: Note, file_path: str):
        """Export note as Markdown"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"# {note.title or 'Untitled'}\n\n")
            f.write(f"*Created: {note.created_at.strftime('%Y-%m-%d %H:%M:%S')}*\n")
            f.write(f"*Updated: {note.updated_at.strftime('%Y-%m-%d %H:%M:%S')}*\n\n")
            f.write("---\n\n")
            f.write(note.content)
            if note.content and not note.content.endswith('\n'):
                f.write("\n")
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#39;"))
    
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

