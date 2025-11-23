"""
Reminder widget for scheduling notes
"""

from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QDateTimeEdit, QLineEdit, QCheckBox, QComboBox, QListWidget,
    QListWidgetItem, QMessageBox, QTimeEdit, QDateEdit
)
from PyQt6.QtCore import Qt, QDateTime, pyqtSignal
from PyQt6.QtGui import QFont, QColor

from .models import Reminder
from .database import Database


class ReminderWidget(QWidget):
    """Widget for managing reminders for a note"""
    
    reminder_added = pyqtSignal(Reminder)
    reminder_updated = pyqtSignal(Reminder)
    reminder_deleted = pyqtSignal(int)
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_note_id = None
        self.reminders = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        title = QLabel("📅 Lịch Nhắc Nhở / Reminders")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Reminders list
        self.reminders_list = QListWidget()
        self.reminders_list.setMaximumHeight(200)
        layout.addWidget(self.reminders_list)
        
        # Add reminder form
        form_layout = QVBoxLayout()
        
        # Date and time
        datetime_layout = QHBoxLayout()
        datetime_layout.addWidget(QLabel("Thời gian:"))
        self.date_edit = QDateEdit()
        self.date_edit.setDate(datetime.now().date())
        self.date_edit.setCalendarPopup(True)
        datetime_layout.addWidget(self.date_edit)
        
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(datetime.now().time().replace(second=0, microsecond=0))
        datetime_layout.addWidget(self.time_edit)
        form_layout.addLayout(datetime_layout)
        
        # Message
        message_layout = QHBoxLayout()
        message_layout.addWidget(QLabel("Tin nhắn:"))
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Nhập tin nhắn nhắc nhở...")
        message_layout.addWidget(self.message_input)
        form_layout.addLayout(message_layout)
        
        # Recurring
        recurring_layout = QHBoxLayout()
        self.recurring_check = QCheckBox("Lặp lại")
        recurring_layout.addWidget(self.recurring_check)
        
        self.recurrence_combo = QComboBox()
        self.recurrence_combo.addItems(["Hàng ngày", "Hàng tuần", "Hàng tháng"])
        self.recurrence_combo.setEnabled(False)
        self.recurring_check.toggled.connect(self.recurrence_combo.setEnabled)
        recurring_layout.addWidget(self.recurrence_combo)
        recurring_layout.addStretch()
        form_layout.addLayout(recurring_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.add_btn = QPushButton("➕ Thêm")
        self.add_btn.clicked.connect(self.add_reminder)
        button_layout.addWidget(self.add_btn)
        
        self.update_btn = QPushButton("✏️ Cập nhật")
        self.update_btn.clicked.connect(self.update_reminder)
        self.update_btn.setEnabled(False)
        button_layout.addWidget(self.update_btn)
        
        self.delete_btn = QPushButton("🗑️ Xóa")
        self.delete_btn.clicked.connect(self.delete_reminder)
        self.delete_btn.setEnabled(False)
        button_layout.addWidget(self.delete_btn)
        
        form_layout.addLayout(button_layout)
        layout.addLayout(form_layout)
        
        # Connect list selection
        self.reminders_list.itemSelectionChanged.connect(self.on_selection_changed)
    
    def set_current_note(self, note_id: int):
        """Set current note and load its reminders"""
        self.current_note_id = note_id
        self.load_reminders()
    
    def load_reminders(self):
        """Load reminders for current note"""
        self.reminders_list.clear()
        self.reminders = []
        
        if self.current_note_id is None:
            return
        
        self.reminders = self.db.get_reminders_by_note(self.current_note_id)
        
        for reminder in self.reminders:
            item = QListWidgetItem()
            reminder_text = self.format_reminder(reminder)
            item.setText(reminder_text)
            item.setData(Qt.ItemDataRole.UserRole, reminder.id)
            
            # Color coding
            if reminder.reminder_time and reminder.reminder_time < datetime.now():
                item.setForeground(QColor(255, 100, 100))  # Red for overdue
            elif reminder.reminder_time and reminder.reminder_time < datetime.now() + timedelta(hours=1):
                item.setForeground(QColor(255, 200, 0))  # Orange for soon
            else:
                item.setForeground(QColor(100, 200, 100))  # Green for upcoming
            
            self.reminders_list.addItem(item)
    
    def format_reminder(self, reminder: Reminder) -> str:
        """Format reminder for display"""
        if reminder.reminder_time:
            time_str = reminder.reminder_time.strftime("%d/%m/%Y %H:%M")
        else:
            time_str = "Chưa đặt"
        
        recurring_str = ""
        if reminder.is_recurring and reminder.recurrence_pattern:
            recurring_str = f" ({reminder.recurrence_pattern})"
        
        message_str = f" - {reminder.message}" if reminder.message else ""
        return f"{time_str}{recurring_str}{message_str}"
    
    def add_reminder(self):
        """Add a new reminder"""
        if self.current_note_id is None:
            QMessageBox.warning(self, "Warning", "Vui lòng chọn một note trước")
            return
        
        date = self.date_edit.date().toPyDate()
        time = self.time_edit.time().toPyTime()
        reminder_time = datetime.combine(date, time)
        
        if reminder_time < datetime.now():
            QMessageBox.warning(self, "Warning", "Thời gian nhắc nhở phải ở tương lai")
            return
        
        message = self.message_input.text().strip()
        is_recurring = self.recurring_check.isChecked()
        recurrence_pattern = None
        
        if is_recurring:
            pattern_map = {
                "Hàng ngày": "daily",
                "Hàng tuần": "weekly",
                "Hàng tháng": "monthly"
            }
            recurrence_pattern = pattern_map.get(self.recurrence_combo.currentText(), None)
        
        reminder = Reminder(
            note_id=self.current_note_id,
            reminder_time=reminder_time,
            message=message,
            is_recurring=is_recurring,
            recurrence_pattern=recurrence_pattern
        )
        
        reminder_id = self.db.create_reminder(reminder)
        reminder.id = reminder_id
        
        self.reminders.append(reminder)
        self.reminder_added.emit(reminder)
        self.load_reminders()
        self.clear_form()
    
    def update_reminder(self):
        """Update selected reminder"""
        current_item = self.reminders_list.currentItem()
        if not current_item:
            return
        
        reminder_id = current_item.data(Qt.ItemDataRole.UserRole)
        reminder = next((r for r in self.reminders if r.id == reminder_id), None)
        
        if not reminder:
            return
        
        date = self.date_edit.date().toPyDate()
        time = self.time_edit.time().toPyTime()
        reminder_time = datetime.combine(date, time)
        
        reminder.reminder_time = reminder_time
        reminder.message = self.message_input.text().strip()
        reminder.is_recurring = self.recurring_check.isChecked()
        
        if reminder.is_recurring:
            pattern_map = {
                "Hàng ngày": "daily",
                "Hàng tuần": "weekly",
                "Hàng tháng": "monthly"
            }
            reminder.recurrence_pattern = pattern_map.get(self.recurrence_combo.currentText(), None)
        else:
            reminder.recurrence_pattern = None
        
        self.db.update_reminder(reminder)
        self.reminder_updated.emit(reminder)
        self.load_reminders()
        self.clear_form()
    
    def delete_reminder(self):
        """Delete selected reminder"""
        current_item = self.reminders_list.currentItem()
        if not current_item:
            return
        
        reminder_id = current_item.data(Qt.ItemDataRole.UserRole)
        
        reply = QMessageBox.question(
            self, "Xác nhận", "Bạn có chắc muốn xóa reminder này?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_reminder(reminder_id)
            self.reminder_deleted.emit(reminder_id)
            self.load_reminders()
            self.clear_form()
    
    def on_selection_changed(self):
        """Handle reminder selection"""
        current_item = self.reminders_list.currentItem()
        has_selection = current_item is not None
        
        self.update_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        
        if has_selection:
            reminder_id = current_item.data(Qt.ItemDataRole.UserRole)
            reminder = next((r for r in self.reminders if r.id == reminder_id), None)
            
            if reminder:
                if reminder.reminder_time:
                    self.date_edit.setDate(reminder.reminder_time.date())
                    self.time_edit.setTime(reminder.reminder_time.time())
                self.message_input.setText(reminder.message)
                self.recurring_check.setChecked(reminder.is_recurring)
                if reminder.recurrence_pattern:
                    pattern_map = {
                        "daily": "Hàng ngày",
                        "weekly": "Hàng tuần",
                        "monthly": "Hàng tháng"
                    }
                    self.recurrence_combo.setCurrentText(pattern_map.get(reminder.recurrence_pattern, "Hàng ngày"))
    
    def clear_form(self):
        """Clear the form"""
        self.date_edit.setDate(datetime.now().date())
        self.time_edit.setTime(datetime.now().time().replace(second=0, microsecond=0))
        self.message_input.clear()
        self.recurring_check.setChecked(False)
        self.recurrence_combo.setCurrentIndex(0)
        self.reminders_list.clearSelection()

