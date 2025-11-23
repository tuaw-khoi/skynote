"""
Reminder Manager - Handles automatic reminder notifications
"""

from datetime import datetime, timedelta
from PyQt6.QtCore import QTimer, QObject, pyqtSignal
from PyQt6.QtWidgets import QMessageBox, QSystemTrayIcon
from PyQt6.QtGui import QIcon

from .database import Database
from .models import Reminder, Note


class ReminderManager(QObject):
    """Manages reminder notifications and checking"""
    
    reminder_triggered = pyqtSignal(Reminder, Note)  # Emitted when reminder time arrives
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_reminders)
        self.timer.start(60000)  # Check every minute
        self.notified_reminders = set()  # Track already notified reminders
    
    def check_reminders(self):
        """Check for reminders that need to be notified"""
        now = datetime.now()
        
        # Get all active reminders (we'll check time manually)
        # First get upcoming ones
        upcoming = self.db.get_upcoming_reminders(limit=100)
        
        # Also get overdue ones that haven't been notified (within last hour)
        past_time = (now - timedelta(hours=1)).isoformat()
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT r.* FROM reminders r
            WHERE r.is_completed = 0 AND r.reminder_time <= ? AND r.reminder_time >= ?
            ORDER BY r.reminder_time ASC
        """, (now.isoformat(), past_time))
        overdue = [self.db._row_to_reminder(row) for row in cursor.fetchall()]
        
        # Combine both lists
        reminders = list(upcoming) + overdue
        
        for reminder in reminders:
            if reminder.id in self.notified_reminders:
                continue
            
            if reminder.reminder_time:
                # Check if reminder time has arrived (within 1 minute window)
                time_diff = (reminder.reminder_time - now).total_seconds()
                
                if -60 <= time_diff <= 60:  # Within 1 minute window (past or future)
                    # Get note for this reminder
                    note = self.db.get_note(reminder.note_id)
                    if note:
                        self.notify_reminder(reminder, note)
                        self.notified_reminders.add(reminder.id)
                        
                        # Handle recurring reminders
                        if reminder.is_recurring and reminder.recurrence_pattern:
                            self.schedule_next_recurrence(reminder)
    
    def notify_reminder(self, reminder: Reminder, note: Note):
        """Show notification for a reminder"""
        title = f"📅 Reminder: {note.title or 'Untitled'}"
        message = reminder.message if reminder.message else "Reminder time!"
        
        # Emit signal for main window to handle
        self.reminder_triggered.emit(reminder, note)
        
        # Show system notification if available
        try:
            if QSystemTrayIcon.isSystemTrayAvailable():
                tray = QSystemTrayIcon()
                tray.showMessage(
                    title,
                    message,
                    QSystemTrayIcon.MessageIcon.Information,
                    5000  # 5 seconds
                )
        except:
            pass  # System tray not available
    
    def schedule_next_recurrence(self, reminder: Reminder):
        """Schedule next occurrence for recurring reminder"""
        if not reminder.reminder_time or not reminder.recurrence_pattern:
            return
        
        next_time = reminder.reminder_time
        
        if reminder.recurrence_pattern == "daily":
            next_time = reminder.reminder_time + timedelta(days=1)
        elif reminder.recurrence_pattern == "weekly":
            next_time = reminder.reminder_time + timedelta(weeks=1)
        elif reminder.recurrence_pattern == "monthly":
            # Add approximately 30 days (simplified)
            next_time = reminder.reminder_time + timedelta(days=30)
        
        # Update reminder with next time
        reminder.reminder_time = next_time
        reminder.is_completed = False
        self.db.update_reminder(reminder)
        
        # Remove from notified set so it can be notified again
        if reminder.id in self.notified_reminders:
            self.notified_reminders.remove(reminder.id)
    
    def get_upcoming_reminders_summary(self, hours_ahead: int = 24) -> list:
        """Get summary of upcoming reminders in next N hours"""
        now = datetime.now()
        future = now + timedelta(hours=hours_ahead)
        
        upcoming = self.db.get_upcoming_reminders(limit=50)
        result = []
        
        for reminder in upcoming:
            if reminder.reminder_time and now <= reminder.reminder_time <= future:
                note = self.db.get_note(reminder.note_id)
                if note:
                    result.append({
                        'reminder': reminder,
                        'note': note,
                        'time_until': reminder.reminder_time - now
                    })
        
        return sorted(result, key=lambda x: x['reminder'].reminder_time)
    
    def stop(self):
        """Stop the reminder manager"""
        self.timer.stop()

