"""
Data models for SkyNote
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class Note:
    """Note data model"""
    id: Optional[int] = None
    title: str = ""
    content: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_favorite: bool = False
    is_deleted: bool = False
    category_id: Optional[int] = None
    word_count: int = 0
    file_path: Optional[str] = None  # Path to file on filesystem
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
        if self.word_count == 0 and self.content:
            self.word_count = len(self.content.split())


@dataclass
class Tag:
    """Tag data model"""
    id: Optional[int] = None
    name: str = ""
    color: Optional[str] = None  # Hex color code
    
    def __post_init__(self):
        if self.color is None:
            self.color = "#808080"  # Default gray


@dataclass
class Category:
    """Category/Folder data model"""
    id: Optional[int] = None
    name: str = ""
    parent_id: Optional[int] = None
    color: Optional[str] = None
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.color is None:
            self.color = "#4A90E2"  # Default blue


@dataclass
class NoteTag:
    """Many-to-many relationship between Notes and Tags"""
    note_id: int
    tag_id: int


@dataclass
class Reminder:
    """Reminder/Schedule data model"""
    id: Optional[int] = None
    note_id: int = 0
    reminder_time: Optional[datetime] = None
    message: str = ""
    is_completed: bool = False
    is_recurring: bool = False
    recurrence_pattern: Optional[str] = None  # "daily", "weekly", "monthly"
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

