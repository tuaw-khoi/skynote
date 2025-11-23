"""
SkyNote - Main entry point
"""

import sys
from PyQt6.QtWidgets import QApplication
from skynote.main_window import MainWindow


def main():
    """Main function"""
    app = QApplication(sys.argv)
    app.setApplicationName("SkyNote")
    app.setOrganizationName("SkyNote")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

