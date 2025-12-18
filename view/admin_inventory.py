from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QLabel, QLineEdit, QHBoxLayout
)
from PyQt6.QtCore import Qt
from control.admincon import AdminCon


class AdminInventory(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Inventory")
        self.setStyleSheet("background-color: white;")
        self.control = AdminCon()
        self.all_data = []
        self.init_ui()
        self.load_table()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(15, 23, 15, 15)
        self.layout.setSpacing(10)

        self.create_search_bar()
        self.create_table()

    def create_search_bar(self):
        search_layout = QHBoxLayout()
        search_label = QLabel("Search:")
        search_label.setStyleSheet("color: black; font: 12pt 'Times New Roman';")

        self.search_box = QLineEdit()
        self.search_box.setStyleSheet(
            "color: black; background-color: white; border: 2px solid #42A5F5;"
        )
        self.search_box.setPlaceholderText("Search medicine name...")
        self.search_box.textChanged.connect(self.search)
        self.search_box.setFixedWidth(220)

        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_box)
        search_layout.addStretch()
        self.layout.addLayout(search_layout)

    def create_table(self):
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
                border: 1px solid #42A5F5;
            }
            QHeaderView::section {
                background-color: #1565C0;
                font-weight: bold;
                color: white;
                padding: 10px;
                border: none;
            }
            QTableWidget::item {
                padding: 10px;
            }
        """)

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setDefaultSectionSize(40)

        self.layout.addWidget(self.table)

    def load_table(self):
        self.all_data = self.control.load_inventory()
        self.display_data(self.all_data)

    def display_data(self, data):
        self.table.setRowCount(len(data))
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Category", "Expiry Date", "Quantity", "Status"
        ])

        for row, record in enumerate(data):
            for col, value in enumerate(record):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, cell)

    def search(self):
        keyword = self.search_box.text().lower().strip()
        if not keyword:
            self.display_data(self.all_data)
            return

        filtered = [row for row in self.all_data if keyword in row[1].lower()]
        self.display_data(filtered)
