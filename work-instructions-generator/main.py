"""
Work Instructions Generator - Main Entry Point

Aplicație desktop pentru generarea de instrucțiuni de lucru (Work Instructions)
în format Excel cu imagini și măsuri de siguranță.
"""
import sys
from PyQt6.QtWidgets import QApplication
from src.ui.modern_main_window import ModernMainWindow


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)

    # Set application metadata
    app.setApplicationName("Work Instructions Generator")
    app.setApplicationVersion("2.0 - Modern UI")
    app.setOrganizationName("Industrial Tools")

    # Create and show modern main window
    window = ModernMainWindow()
    window.show()

    # Run application event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
