from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QMessageBox, QLabel, QLineEdit, QAbstractItemView, QHeaderView, QHBoxLayout
)
from PyQt6.QtCore import QTimer
from control.managercon import ManagerCon


class ManagerExpiry(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Expiry Tracking")
        self.setGeometry(300, 120, 1200, 700)
        self.showMaximized()
        self.setStyleSheet("background-color: #E3F2FD;")
        self.control = ManagerCon()

        self.init_ui()
        self.load_expiry()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        search_layout = QHBoxLayout()

        search_label = QLabel("Search:")
        search_label.setStyleSheet("color: black; font: 12pt 'Times New Roman';")

        # SEARCH BOX
        self.search_box = QLineEdit()
        self.search_box.setStyleSheet("color: black; background-color: white; border: 2px solid #42A5F5;")
        self.search_box.setPlaceholderText("Search medicine name...")
        self.search_box.setMinimumWidth(30)
        self.search_box.textChanged.connect(self.filter_table)

        # TABLE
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
                border: none;
            }
        """)

        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_box)
        search_layout.addStretch()
        self.layout.addLayout(search_layout)
        self.layout.addWidget(self.table, stretch=1)

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setStretchLastSection(True)

        self.table.verticalHeader().setDefaultSectionSize(40)

    def load_expiry(self):
        expiring = self.control.check_expiry()

        if not expiring:
            QMessageBox.information(self, "Expiry Status", "No expiring medicines.")
            self.table.setRowCount(0)
            return

        self.table.setRowCount(len(expiring))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Category", "Expiry", "Days Left"])

        for row, item in enumerate(expiring):
            for col, value in enumerate(item):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        critical_medicines = [item for item in expiring if 0 <= int(item[4]) <= 10]
        QTimer.singleShot(100, lambda: self.show_expiry_notification(critical_medicines))

    def show_expiry_notification(self, critical_medicines):
        if len(critical_medicines) == 0:
            return

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle("Expiry Alert")
        msg.setText(f"Critical Expiry Notification")

        # Build specific medicine list
        medicine_list = ""
        for med in critical_medicines:
            med_id = med[0]
            med_name = med[1]
            days_left = med[4]
            medicine_list += f"• {med_name} (ID: {med_id}) - {days_left} days left\n"

        msg.setInformativeText(
            f"You have {len(critical_medicines)} medicine(s) expiring within 10 days:\n\n"
            f"{medicine_list}\n"
            f"Please review the expiry table below."
        )
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)

        msg.setStyleSheet("""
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

    def filter_table(self):
        text = self.search_box.text().lower()

        for row in range(self.table.rowCount()):
            name = self.table.item(row, 1).text().lower()
            match = text in name
            self.table.setRowHidden(row, not match)