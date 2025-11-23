"""
Database management for SkyNote using SQLite
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from .models import Note, Tag, Category, NoteTag, Reminder


class Database:
    """SQLite database manager for SkyNote"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize database connection
        
        Args:
            db_path: Path to database file. If None, uses default location
        """
        if db_path is None:
            # Default location: ~/.config/SkyNote/skynote.db
            config_dir = Path.home() / ".config" / "SkyNote"
            config_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(config_dir / "skynote.db")
        
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Return rows as dict-like objects
        self._init_schema()
    
    def _init_schema(self):
        """Initialize database schema"""
        cursor = self.conn.cursor()
        
        # Notes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT '',
                content TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                is_favorite INTEGER NOT NULL DEFAULT 0,
                is_deleted INTEGER NOT NULL DEFAULT 0,
                category_id INTEGER,
                word_count INTEGER NOT NULL DEFAULT 0,
                file_path TEXT,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)
        
        # Add file_path column if it doesn't exist (migration)
        try:
            cursor.execute("ALTER TABLE notes ADD COLUMN file_path TEXT")
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        # Categories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                parent_id INTEGER,
                color TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (parent_id) REFERENCES categories(id)
            )
        """)
        
        # Tags table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT
            )
        """)
        
        # Note-Tag many-to-many relationship
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS note_tags (
                note_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                PRIMARY KEY (note_id, tag_id),
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        """)
        
        # Reminders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                reminder_time TEXT NOT NULL,
                message TEXT NOT NULL DEFAULT '',
                is_completed INTEGER NOT NULL DEFAULT 0,
                is_recurring INTEGER NOT NULL DEFAULT 0,
                recurrence_pattern TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_notes_updated_at ON notes(updated_at DESC)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_notes_category ON notes(category_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_notes_deleted ON notes(is_deleted)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_notes_favorite ON notes(is_favorite)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_note_tags_note ON note_tags(note_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_note_tags_tag ON note_tags(tag_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reminders_note ON reminders(note_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reminders_time ON reminders(reminder_time)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reminders_completed ON reminders(is_completed)")
        
        self.conn.commit()
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    # ========== Notes CRUD ==========
    
    def create_note(self, note: Note) -> int:
        """Create a new note and return its ID"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO notes (title, content, created_at, updated_at, is_favorite, 
                             is_deleted, category_id, word_count, file_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            note.title,
            note.content,
            note.created_at.isoformat(),
            note.updated_at.isoformat(),
            int(note.is_favorite),
            int(note.is_deleted),
            note.category_id,
            note.word_count,
            note.file_path
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_note(self, note_id: int) -> Optional[Note]:
        """Get a note by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = cursor.fetchone()
        if row:
            return self._row_to_note(row)
        return None
    
    def get_all_notes(self, include_deleted: bool = False) -> List[Note]:
        """Get all notes"""
        cursor = self.conn.cursor()
        if include_deleted:
            cursor.execute("SELECT * FROM notes ORDER BY updated_at DESC")
        else:
            cursor.execute("SELECT * FROM notes WHERE is_deleted = 0 ORDER BY updated_at DESC")
        return [self._row_to_note(row) for row in cursor.fetchall()]
    
    def get_notes_by_category(self, category_id: Optional[int], include_deleted: bool = False) -> List[Note]:
        """Get notes by category"""
        cursor = self.conn.cursor()
        if category_id is None:
            query = "SELECT * FROM notes WHERE category_id IS NULL"
        else:
            query = "SELECT * FROM notes WHERE category_id = ?"
        
        if not include_deleted:
            query += " AND is_deleted = 0"
        
        query += " ORDER BY updated_at DESC"
        
        if category_id is None:
            cursor.execute(query)
        else:
            cursor.execute(query, (category_id,))
        return [self._row_to_note(row) for row in cursor.fetchall()]
    
    def get_favorite_notes(self) -> List[Note]:
        """Get all favorite notes"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE is_favorite = 1 AND is_deleted = 0 ORDER BY updated_at DESC")
        return [self._row_to_note(row) for row in cursor.fetchall()]
    
    def update_note(self, note: Note) -> bool:
        """Update an existing note"""
        if note.id is None:
            return False
        
        note.updated_at = datetime.now()
        note.word_count = len(note.content.split()) if note.content else 0
        
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE notes 
            SET title = ?, content = ?, updated_at = ?, is_favorite = ?,
                is_deleted = ?, category_id = ?, word_count = ?, file_path = ?
            WHERE id = ?
        """, (
            note.title,
            note.content,
            note.updated_at.isoformat(),
            int(note.is_favorite),
            int(note.is_deleted),
            note.category_id,
            note.word_count,
            note.file_path,
            note.id
        ))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def delete_note(self, note_id: int, permanent: bool = False) -> bool:
        """Delete a note (soft delete by default)"""
        if permanent:
            # Delete tags relationships first
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM note_tags WHERE note_id = ?", (note_id,))
            cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            self.conn.commit()
            return cursor.rowcount > 0
        else:
            # Soft delete
            note = self.get_note(note_id)
            if note:
                note.is_deleted = True
                return self.update_note(note)
            return False
    
    def restore_note(self, note_id: int) -> bool:
        """Restore a deleted note"""
        note = self.get_note(note_id)
        if note and note.is_deleted:
            note.is_deleted = False
            return self.update_note(note)
        return False
    
    def search_notes(self, query: str, include_deleted: bool = False) -> List[Note]:
        """Search notes by title or content"""
        cursor = self.conn.cursor()
        search_term = f"%{query}%"
        
        if include_deleted:
            cursor.execute("""
                SELECT * FROM notes 
                WHERE (title LIKE ? OR content LIKE ?)
                ORDER BY updated_at DESC
            """, (search_term, search_term))
        else:
            cursor.execute("""
                SELECT * FROM notes 
                WHERE (title LIKE ? OR content LIKE ?) AND is_deleted = 0
                ORDER BY updated_at DESC
            """, (search_term, search_term))
        
        return [self._row_to_note(row) for row in cursor.fetchall()]
    
    # ========== Tags CRUD ==========
    
    def create_tag(self, tag: Tag) -> int:
        """Create a new tag and return its ID"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("INSERT INTO tags (name, color) VALUES (?, ?)", (tag.name, tag.color))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Tag already exists, return existing ID
            cursor.execute("SELECT id FROM tags WHERE name = ?", (tag.name,))
            row = cursor.fetchone()
            return row['id'] if row else None
    
    def get_tag(self, tag_id: int) -> Optional[Tag]:
        """Get a tag by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tags WHERE id = ?", (tag_id,))
        row = cursor.fetchone()
        if row:
            return Tag(id=row['id'], name=row['name'], color=row['color'])
        return None
    
    def get_all_tags(self) -> List[Tag]:
        """Get all tags"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tags ORDER BY name")
        return [Tag(id=row['id'], name=row['name'], color=row['color']) for row in cursor.fetchall()]
    
    def get_tags_by_note(self, note_id: int) -> List[Tag]:
        """Get all tags for a note"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT t.* FROM tags t
            INNER JOIN note_tags nt ON t.id = nt.tag_id
            WHERE nt.note_id = ?
            ORDER BY t.name
        """, (note_id,))
        return [Tag(id=row['id'], name=row['name'], color=row['color']) for row in cursor.fetchall()]
    
    def add_tag_to_note(self, note_id: int, tag_id: int) -> bool:
        """Add a tag to a note"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("INSERT INTO note_tags (note_id, tag_id) VALUES (?, ?)", (note_id, tag_id))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # Already exists
            return False
    
    def remove_tag_from_note(self, note_id: int, tag_id: int) -> bool:
        """Remove a tag from a note"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM note_tags WHERE note_id = ? AND tag_id = ?", (note_id, tag_id))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def get_notes_by_tag(self, tag_id: int, include_deleted: bool = False) -> List[Note]:
        """Get all notes with a specific tag"""
        cursor = self.conn.cursor()
        if include_deleted:
            cursor.execute("""
                SELECT n.* FROM notes n
                INNER JOIN note_tags nt ON n.id = nt.note_id
                WHERE nt.tag_id = ?
                ORDER BY n.updated_at DESC
            """, (tag_id,))
        else:
            cursor.execute("""
                SELECT n.* FROM notes n
                INNER JOIN note_tags nt ON n.id = nt.note_id
                WHERE nt.tag_id = ? AND n.is_deleted = 0
                ORDER BY n.updated_at DESC
            """, (tag_id,))
        return [self._row_to_note(row) for row in cursor.fetchall()]
    
    def delete_tag(self, tag_id: int) -> bool:
        """Delete a tag (cascades to note_tags)"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    # ========== Categories CRUD ==========
    
    def create_category(self, category: Category) -> int:
        """Create a new category and return its ID"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO categories (name, parent_id, color, created_at)
                VALUES (?, ?, ?, ?)
            """, (category.name, category.parent_id, category.color, category.created_at.isoformat()))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Category already exists
            cursor.execute("SELECT id FROM categories WHERE name = ?", (category.name,))
            row = cursor.fetchone()
            return row['id'] if row else None
    
    def get_category(self, category_id: int) -> Optional[Category]:
        """Get a category by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = cursor.fetchone()
        if row:
            return self._row_to_category(row)
        return None
    
    def get_all_categories(self) -> List[Category]:
        """Get all categories"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        return [self._row_to_category(row) for row in cursor.fetchall()]
    
    def get_root_categories(self) -> List[Category]:
        """Get root categories (no parent)"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE parent_id IS NULL ORDER BY name")
        return [self._row_to_category(row) for row in cursor.fetchall()]
    
    def get_child_categories(self, parent_id: int) -> List[Category]:
        """Get child categories of a parent"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE parent_id = ? ORDER BY name", (parent_id,))
        return [self._row_to_category(row) for row in cursor.fetchall()]
    
    def update_category(self, category: Category) -> bool:
        """Update a category"""
        if category.id is None:
            return False
        
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE categories 
            SET name = ?, parent_id = ?, color = ?
            WHERE id = ?
        """, (category.name, category.parent_id, category.color, category.id))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def delete_category(self, category_id: int) -> bool:
        """Delete a category (notes will have category_id set to NULL)"""
        cursor = self.conn.cursor()
        cursor.execute("UPDATE notes SET category_id = NULL WHERE category_id = ?", (category_id,))
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    # ========== Helper methods ==========
    
    def _row_to_note(self, row) -> Note:
        """Convert database row to Note object"""
        # Check if file_path column exists (for backward compatibility)
        file_path = None
        try:
            if 'file_path' in row.keys():
                file_path = row['file_path']
        except (KeyError, AttributeError):
            pass
        
        return Note(
            id=row['id'],
            title=row['title'] or '',
            content=row['content'] or '',
            created_at=datetime.fromisoformat(row['created_at']),
            updated_at=datetime.fromisoformat(row['updated_at']),
            is_favorite=bool(row['is_favorite']),
            is_deleted=bool(row['is_deleted']),
            category_id=row['category_id'],
            word_count=row['word_count'],
            file_path=file_path
        )
    
    def _row_to_category(self, row) -> Category:
        """Convert database row to Category object"""
        return Category(
            id=row['id'],
            name=row['name'],
            parent_id=row['parent_id'],
            color=row['color'],
            created_at=datetime.fromisoformat(row['created_at'])
        )
    
    def get_stats(self) -> dict:
        """Get database statistics"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM notes WHERE is_deleted = 0")
        total_notes = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM notes WHERE is_favorite = 1 AND is_deleted = 0")
        favorite_notes = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM notes WHERE is_deleted = 1")
        deleted_notes = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM tags")
        total_tags = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM categories")
        total_categories = cursor.fetchone()[0]
        
        return {
            'total_notes': total_notes,
            'favorite_notes': favorite_notes,
            'deleted_notes': deleted_notes,
            'total_tags': total_tags,
            'total_categories': total_categories
        }
    
    # Reminder methods
    def create_reminder(self, reminder: Reminder) -> int:
        """Create a new reminder"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO reminders (note_id, reminder_time, message, is_completed, 
                                 is_recurring, recurrence_pattern, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            reminder.note_id,
            reminder.reminder_time.isoformat() if reminder.reminder_time else None,
            reminder.message,
            1 if reminder.is_completed else 0,
            1 if reminder.is_recurring else 0,
            reminder.recurrence_pattern,
            reminder.created_at.isoformat() if reminder.created_at else datetime.now().isoformat()
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_reminders_by_note(self, note_id: int) -> List[Reminder]:
        """Get all reminders for a note"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM reminders 
            WHERE note_id = ? AND is_completed = 0
            ORDER BY reminder_time ASC
        """, (note_id,))
        return [self._row_to_reminder(row) for row in cursor.fetchall()]
    
    def get_upcoming_reminders(self, limit: int = 10) -> List[Reminder]:
        """Get upcoming reminders"""
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            SELECT r.* FROM reminders r
            WHERE r.reminder_time > ? AND r.is_completed = 0
            ORDER BY r.reminder_time ASC
            LIMIT ?
        """, (now, limit))
        return [self._row_to_reminder(row) for row in cursor.fetchall()]
    
    def update_reminder(self, reminder: Reminder) -> bool:
        """Update a reminder"""
        if reminder.id is None:
            return False
        
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE reminders 
            SET note_id = ?, reminder_time = ?, message = ?, is_completed = ?,
                is_recurring = ?, recurrence_pattern = ?
            WHERE id = ?
        """, (
            reminder.note_id,
            reminder.reminder_time.isoformat() if reminder.reminder_time else None,
            reminder.message,
            1 if reminder.is_completed else 0,
            1 if reminder.is_recurring else 0,
            reminder.recurrence_pattern,
            reminder.id
        ))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def delete_reminder(self, reminder_id: int) -> bool:
        """Delete a reminder"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def complete_reminder(self, reminder_id: int) -> bool:
        """Mark a reminder as completed"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE reminders SET is_completed = 1 WHERE id = ?
        """, (reminder_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def _row_to_reminder(self, row) -> Reminder:
        """Convert database row to Reminder object"""
        return Reminder(
            id=row['id'],
            note_id=row['note_id'],
            reminder_time=datetime.fromisoformat(row['reminder_time']) if row['reminder_time'] else None,
            message=row['message'] or '',
            is_completed=bool(row['is_completed']),
            is_recurring=bool(row['is_recurring']),
            recurrence_pattern=row['recurrence_pattern'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        )

