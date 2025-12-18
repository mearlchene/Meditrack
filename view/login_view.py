from PyQt6.QtGui import QFont, QPixmap, QIcon
from PyQt6.QtWidgets import (QWidget, QLineEdit, QLabel, QPushButton,
                             QVBoxLayout, QMessageBox, QFormLayout)
from PyQt6.QtCore import Qt, QSize
from control.logcon import LogCon
from view.admin_dash import AdminDashboard
from view.manager_view import ManagerInventory


class LoginView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MediTrack")
        self.setGeometry(580, 280, 400, 250)
        self.control = LogCon()
        self.setStyleSheet("background-color: #BBDEFB;")
        self.password_visible = False
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 30, 40, 30)

        # Logo
        logo_label = QLabel()
        pixmap = QPixmap("app_logo.png")
        pixmap = pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title
        title = QLabel("MediTrack")
        title.setStyleSheet("color: #0D47A1; font-weight: bold;")
        title.setFont(QFont("Times New Roman", 20))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        login_container = QWidget()
        login_container.setStyleSheet("""
            background-color: white;
            border-radius: 10px;
        """)

        container_layout = QVBoxLayout()
        container_layout.setContentsMargins(30, 25, 30, 25)
        container_layout.setSpacing(15)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setSpacing(12)

        user_label = QLabel("Username:")
        user_label.setStyleSheet("color: black; font-weight: bold;")
        user_label.setFont(QFont("Times New Roman", 11))

        self.username = QLineEdit()
        self.username.setFixedHeight(32)
        self.username.setStyleSheet("""
            QLineEdit {
                background-color: #E3F2FD;
                color: black;
                border: 2px solid #90CAF9;
                border-radius: 5px;
                padding: 5px 10px;
                font-size: 11pt;
            }
            QLineEdit:hover {
                border: 2px solid #42A5F5;
                background-color: #BBDEFB;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: white;
            }
        """)

        # Password label
        pass_label = QLabel("Password:")
        pass_label.setStyleSheet("color: black; font-weight: bold;")
        pass_label.setFont(QFont("Times New Roman", 11))

        # Password
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setFixedHeight(32)
        self.password.setStyleSheet("""
            QLineEdit {
                background-color: #E3F2FD;
                color: black;
                border: 2px solid #90CAF9;
                border-radius: 5px;
                padding: 5px 35px 5px 10px;
                font-size: 11pt;
            }
            QLineEdit:hover {
                border: 2px solid #42A5F5;
                background-color: #BBDEFB;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: white;
            }
        """)

        self.eye_btn = QPushButton(self.password)
        self.eye_btn.setFixedSize(28, 28)
        self.eye_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.eye_closed_icon = QIcon("hidden.png")
        self.eye_open_icon = QIcon("eye.png")
        self.eye_btn.setIcon(self.eye_closed_icon)
        self.eye_btn.setIconSize(QSize(20, 20))

        self.eye_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 14px;
            }
            QPushButton:hover {
                background-color: rgba(66, 165, 245, 0.25);
            }
            QPushButton:pressed {
                background-color: rgba(33, 150, 243, 0.4);
            }
        """)
        self.eye_btn.clicked.connect(self.toggle_password)

        self.password.resizeEvent = self.position_eye_button

        form_layout.addRow(user_label, self.username)
        form_layout.addRow(pass_label, self.password)

        login_btn = QPushButton("Login")
        login_btn.setFixedHeight(38)
        login_btn.setFixedWidth(120)
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                border: none;
                font-size: 12pt;
            }
            QPushButton:hover {
                background-color: #42A5F5;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
        """)
        login_btn.setFont(QFont("Times New Roman", 12))
        login_btn.clicked.connect(self.login_action)

        container_layout.addLayout(form_layout)
        container_layout.addSpacing(10)
        container_layout.addWidget(login_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        login_container.setLayout(container_layout)

        main_layout.addWidget(logo_label)
        main_layout.addSpacing(5)
        main_layout.addWidget(title)
        main_layout.addSpacing(10)
        main_layout.addWidget(login_container)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def position_eye_button(self, event):
        button_width = self.eye_btn.width()
        button_height = self.eye_btn.height()

        x = self.password.width() - button_width - 5
        y = (self.password.height() - button_height) // 2

        self.eye_btn.move(x, y)

    def toggle_password(self):
        if self.password_visible:
            # Hide password
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.eye_btn.setIcon(self.eye_closed_icon)
            self.password_visible = False
        else:
            # Show password
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.eye_btn.setIcon(self.eye_open_icon)
            self.password_visible = True

    def login_action(self):
        uname = self.username.text()
        pwd = self.password.text()

        role = self.control.log(uname, pwd)

        if not role:
            msg = QMessageBox(self)
            msg.setWindowTitle("Login Failed")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setInformativeText("Invalid username or password.")
            msg.setStyleSheet(""" background-color: #E3F2FD;
            }
            QMessageBox {
            background-color: #E3F2FD;
            }
            QLabel {
                color: #C62828;
                font-size: 12pt;
            }
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 8px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #42A5F5;
            }
        """)
            msg.exec()
            return

        if role == "admin":
            self.admin = AdminDashboard()
            self.admin.show()
            self.close()
        elif role == "manager":
            self.manager = ManagerInventory()
            self.manager.show()
            self.close()