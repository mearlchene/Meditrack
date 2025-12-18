from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton,
    QLabel, QLineEdit, QHBoxLayout, QAbstractItemView, QHeaderView,
    QMessageBox, QComboBox
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from control.managercon import ManagerCon
from view.manager_add import ManagerAdd
from view.manager_alter import ManagerAlter
from view.manager_expiry import ManagerExpiry
from view.manager_archive import ManagerArchive


class ManagerInventory(QWidget):
    def __init__(self, userid=2):
        super().__init__()

        self.setWindowTitle("Manager Inventory")
        self.setGeometry(250, 100, 1160, 680)
        self.setStyleSheet("background-color: #E3F2FD;")
        self.userid = userid
        self.control = ManagerCon()
        self.init_ui()
        self.inventory()

        self.control.log_action(self.userid, 'login', None)

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.header_widget = QWidget()
        self.header_widget.setFixedHeight(68)
        self.header_widget.setStyleSheet("background-color: #1976D2;")

        header_layout = QHBoxLayout(self.header_widget)

        # Logo
        logo_label = QLabel()
        pixmap = QPixmap("logo.png")
        pixmap = pixmap.scaled(60, 85, Qt.AspectRatioMode.KeepAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        logo_label.setStyleSheet("padding-left: 10px;")

        self.title = QLabel("Manager Inventory")
        self.title.setStyleSheet("font: 22pt 'Times New Roman'; color: white; padding-left: 10px;")

        nav_layout = QHBoxLayout()

        # Store buttons as instance variables so we can update their styles
        self.home_btn = QPushButton("🏠︎︎ Home")
        self.home_btn.clicked.connect(self.inventory)

        self.expiry_btn = QPushButton("🔍 Expiry Tracking")
        self.expiry_btn.clicked.connect(self.expire)

        self.archive_nav_btn = QPushButton("🗁 Archive")
        self.archive_nav_btn.clicked.connect(self.show_archive)

        self.logout_btn = QPushButton("➜ Logout")
        self.logout_btn.clicked.connect(self.out)

        self.nav_buttons = [self.home_btn, self.expiry_btn, self.archive_nav_btn]

        for btn in self.nav_buttons + [self.logout_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background: #1976D2;
                    font: 12pt 'Times New Roman';
                    color: white;
                }
                QPushButton:hover { background-color: #42A5F5; }
            """)
            nav_layout.addWidget(btn)

        header_layout.addWidget(logo_label)
        header_layout.addWidget(self.title)
        header_layout.addStretch()
        header_layout.addLayout(nav_layout)

        self.main_layout.addWidget(self.header_widget)

    def update_nav_buttons(self, active_button):
        for btn in self.nav_buttons:
            if btn == active_button:

                btn.setStyleSheet("""
                    QPushButton {
                        background: white;
                        font: 12pt 'Times New Roman';
                        color: #1976D2;
                        font-weight: bold;
                    }
                    QPushButton:hover { background-color: #E3F2FD; }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background: #1976D2;
                        font: 12pt 'Times New Roman';
                        color: white;
                    }
                    QPushButton:hover { background-color: #42A5F5; }
                """)

    def inventory(self):
        self.update_nav_buttons(self.home_btn)

        self.title.setText("Manager Inventory")
        self.setWindowTitle("Manager Inventory - Home")

        self.clear_layout()

        page_widget = QWidget()
        page_layout = QVBoxLayout(page_widget)
        page_layout.setSpacing(10)

        dashboard_label = QLabel("Inventory Management Dashboard")
        dashboard_label.setStyleSheet("""
            font: 20pt 'Times New Roman';
            font-weight: bold;
            color: black;
            padding-left: 10px;
        """)

        page_layout.addWidget(dashboard_label)

        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(28, 0, 28, 0)

        search_label = QLabel("Search:")
        search_label.setStyleSheet("color: black; font: 12pt 'Times New Roman';")

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search medicine name...")
        self.search_box.textChanged.connect(self.search)

        self.search_box.setFixedWidth(220)
        self.search_box.setStyleSheet("color: black; background-color: white; border: 2px solid #42A5F5;")

        self.filter_box = QComboBox()
        self.filter_box.addItems(["All", "avail", "low_stock", "average_stock", "out of stock"])
        self.filter_box.setStyleSheet("background-color: white; color: black; border: 2px solid #42A5F5;")
        self.filter_box.currentTextChanged.connect(self.apply_filter)

        top_bar.addWidget(search_label)
        top_bar.addWidget(self.search_box)
        top_bar.addWidget(self.filter_box)
        top_bar.addStretch()

        # Buttons: Add, Alter
        add_btn = QPushButton("✚ Add Medicine")
        alter_btn = QPushButton("✎ Alter Medicine")

        add_btn.clicked.connect(self.open_add)
        alter_btn.clicked.connect(self.open_alter)

        for btn in (add_btn, alter_btn):
            btn.setFixedWidth(120)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    font: 11pt 'Times New Roman';
                }
                QPushButton:hover { background-color: #42A5F5; }
                QPushButton:pressed { background-color: #1565C0; }
            """)

            top_bar.addWidget(btn)

        page_layout.addLayout(top_bar)

        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #BBDEFB;
                color: black;
                gridline-color: #42A5F5;
            }
            QHeaderView::section {
                background-color: #1565C0;
                font-weight: bold;
                color: white;
                padding: 10px;
                border: #64B5F6;
            }
        """)

        page_layout.addWidget(self.table)
        self.main_layout.addWidget(page_widget)

        self.load_table()

    def expire(self):
        self.update_nav_buttons(self.expiry_btn)

        self.title.setText("Expiry Tracking Panel")
        self.setWindowTitle("Manager Inventory - Expiry Tracking")

        self.clear_layout()
        self.expire_widget = ManagerExpiry()
        self.main_layout.addWidget(self.expire_widget)

    def show_archive(self):
        self.update_nav_buttons(self.archive_nav_btn)
        try:

            self.title.setText("Archive Panel")
            self.setWindowTitle("Manager Inventory - Archive")

            if not hasattr(self.control, 'get_expired_items'):
                QMessageBox.critical(self, "Error",
                                     "Missing method 'get_expired_items' in ManagerCon class!")
                return

            test_data = self.control.get_expired_items()
            print(f"Sample data: {test_data[:2] if test_data else 'No data'}")

            self.clear_layout()
            self.archive_widget = ManagerArchive()
            self.main_layout.addWidget(self.archive_widget)

        except Exception as e:
            print(f"ERROR OCCURRED: {type(e).__name__}")
            print(f"Error message: {str(e)}")
            import traceback
            traceback.print_exc()

            QMessageBox.critical(self, "Error", f"Failed to open archive:\n\n{type(e).__name__}: {str(e)}")

    def clear_layout(self):
        while self.main_layout.count() > 1:
            item = self.main_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

    def load_table(self):
        self.all_data = self.control.load_inventory()
        data = self.all_data

        if data:
            print(f"Sample row: {data[0]}")
            unique_statuses = set(row[5] for row in data)
            print(f"All unique Status values in database: {unique_statuses}")

        self.table.setRowCount(len(data))
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Category", "Expiry", "Quantity", "Status", "Restocking Status"
        ])

        for row, item in enumerate(data):
            for col, value in enumerate(item):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    def search(self):
        keyword = self.search_box.text().lower().strip()
        data = self.control.load_inventory()

        if not keyword:
            self.load_table()
            return

        filtered = [row for row in data if keyword in row[1].lower()]

        self.table.setRowCount(len(filtered))
        for row, record in enumerate(filtered):
            for col, value in enumerate(record):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

    def open_add(self):
        self.add = ManagerAdd(userid=self.userid)
        self.add.saved.connect(self.refresh_table)
        self.add.show()

    def open_alter(self):
        selected_row = self.table.currentRow()

        if selected_row < 0:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setWindowTitle("No Selection")
            msg.setText("Please select a medicine from the table to edit!")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color:  #E3F2FD;
                }
                QMessageBox QLabel {
                    color: #F57C00;
                    font-size: 13px;
                    font-weight: 600;
                }
                QMessageBox QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 18px;
                    font-size: 12px;
                    font-weight: 600;
                    min-width: 80px;
                }
                QMessageBox QPushButton:hover {
                    background-color: #42A5F5;
                }
                QMessageBox QPushButton:pressed {
                    background-color:  #1565C0;
                }
            """)
            msg.exec()
            return

        med_id_item = self.table.item(selected_row, 0)

        if not med_id_item:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setWindowTitle("Error")
            msg.setText("Could not retrieve Medicine ID from the selected row!")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color:  #E3F2FD;
                }
                QMessageBox QLabel {
                    color: #C62828;
                    font-size: 13px;
                    font-weight: 600;
                }
                QMessageBox QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 18px;
                    font-size: 12px;
                    font-weight: 600;
                    min-width: 80px;
                }
                QMessageBox QPushButton:hover {
                    background-color: #42A5F5;
                }
                QMessageBox QPushButton:pressed {
                    background-color:  #1565C0;
                }
            """)
            msg.exec()
            return

        medicine_id = med_id_item.text()
        print(f"🔍 Selected Medicine ID: {medicine_id}")

        self.alter = ManagerAlter(userid=self.userid, medicine_id=medicine_id)
        self.alter.updated.connect(self.refresh_table)
        self.alter.show()

    def apply_filter(self):
        selected = self.filter_box.currentText()
        if not hasattr(self, 'all_data') or not self.all_data:
            self.all_data = self.control.load_inventory()

        if selected == "All":
            filtered = self.all_data
        else:
            filtered = [row for row in self.all_data if str(row[5]).lower() == selected.lower()]

        print(f"Filter: {selected}, Found: {len(filtered)} items")

        self.table.setRowCount(len(filtered))
        for row, record in enumerate(filtered):
            for col, value in enumerate(record):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

    def refresh_table(self):
        self.load_table()

    def out(self):
        self.update_nav_buttons(self.logout_btn)

        from view.login_view import LoginView

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle("Confirm Logout")
        msg.setText("Are you sure you want to log out?")
        msg.setInformativeText("You will need to log in again to access the system.")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)

        msg.setStyleSheet("""
            QMessageBox { 
                background-color: #E3F2FD;  
                border: 2px solid #42A5F5; 
            }
            QLabel { 
                color: #0D47A1;  
                font: 11pt 'Times New Roman'; 
            }
            QLabel#qt_msgbox_label {  
                font-size: 13pt;
                font-weight: bold;
                color: #1565C0;  
            }
            QLabel#qt_msgbox_informativelabel {  
                font-size: 10pt;
                color: #1976D2; 
            }
            QPushButton { 
                background-color: white;
                color: #1565C0; 
                padding: 8px 20px; 
                border: 2px solid #42A5F5;  
                border-radius: 4px;
                font-weight: bold;
                font-size: 10pt;
                min-width: 80px;
            }
            QPushButton:hover { 
                background-color: #BBDEFB;  
                border: 2px solid #1976D2;
            }
            QPushButton:pressed { 
                background-color: #90CAF9;  
            }
            QPushButton:default {  
                background-color: #2196F3;  
                color: white;
                border: 2px solid #1976D2;
            }
            QPushButton:default:hover {
                background-color: #1976D2;  
            }
        """)

        response = msg.exec()
        if response == QMessageBox.StandardButton.Yes:
            self.control.log_action(self.userid, 'logout', None)

            self.close()
            self.login_window = LoginView()
            self.login_window.show()