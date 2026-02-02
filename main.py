import sys
import argparse
from PySide6.QtWidgets import QApplication
from src.ui.main_window import MainWindow
from src.utils.logger import set_debug

def main():
    parser = argparse.ArgumentParser(description="SnapTranslatePy")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    args = parser.parse_args()
    
    if args.debug:
        set_debug(True)
        print("Debug mode enabled")

    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("SnapTranslatePy")
    app.setOrganizationName("SnapTranslate")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
