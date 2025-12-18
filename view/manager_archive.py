from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton,
    QLabel, QLineEdit, QHBoxLayout, QAbstractItemView, QHeaderView,
    QMessageBox
)
from control.managercon import ManagerCon


class ManagerArchive(QWidget):
    def __init__(self):
        super().__init__()

        self.control = ManagerCon()
        self.all_data = []
        self.init_ui()
        self.load_archive()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Title
        title = QLabel("Archived Expired Medicines")
        title.setStyleSheet("""
            font: 20pt 'Times New Roman';
            font-weight: bold;
            color: black;
            padding-left: 10px;
        """)
        layout.addWidget(title)

        # Search bar
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(28, 0, 28, 0)

        search_label = QLabel("Search:")
        search_label.setStyleSheet("color: black; font: 12pt 'Times New Roman';")

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search expired medicine...")
        self.search_box.setFixedWidth(220)
        self.search_box.setStyleSheet("color: black; background-color: white; border: 2px solid #42A5F5;")
        self.search_box.textChanged.connect(self.search_archive)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setFixedWidth(100)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: black;
                font: 11pt 'Times New Roman';
            }
            QPushButton:hover { background-color: #42A5F5; }
        """)
        refresh_btn.clicked.connect(self.load_archive)

        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_box)
        search_layout.addStretch()
        search_layout.addWidget(refresh_btn)

        layout.addLayout(search_layout)

        # Table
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

        layout.addWidget(self.table)

    def load_archive(self):
        try:
            print("Loading archive...")
            self.all_data = self.control.get_expired_items()
            print(f"Found {len(self.all_data)} expired items")
            self.all_data.sort(key=lambda x: x[3])
            self.display_data(self.all_data)
        except AttributeError as e:
            print(f"AttributeError: {e}")
            QMessageBox.critical(self, "Error", f"Method not found in controller: {str(e)}")
        except Exception as e:
            print(f"Error loading archive: {e}")
            QMessageBox.critical(self, "Error", f"Failed to load archive: {str(e)}")

    def display_data(self, data):
        try:
            self.table.setRowCount(len(data))
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels([
                "ID", "Name", "Category", "Expiry Date", "Quantity", "Status"
            ])

            for row, item in enumerate(data):
                for col, value in enumerate(item):
                    self.table.setItem(row, col, QTableWidgetItem(str(value)))

            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        except Exception as e:
            print(f"Error displaying data: {e}")
            QMessageBox.critical(self, "Error", f"Failed to display data: {str(e)}")

    def search_archive(self):
        try:
            keyword = self.search_box.text().lower().strip()

            if not keyword:
                self.display_data(self.all_data)
                return

            filtered = [row for row in self.all_data if keyword in row[1].lower()]
            self.display_data(filtered)
        except Exception as e:
            print(f"Error searching: {e}")