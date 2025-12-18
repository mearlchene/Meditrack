# main.py
import sys
from PyQt6.QtWidgets import QApplication
from view.login_view import LoginView
from database import Database

if __name__ == "__main__":
    Database.connect()
    app = QApplication(sys.argv)
    window = LoginView()
    window.show()
    sys.exit(app.exec())
