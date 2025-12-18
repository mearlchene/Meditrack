from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QLabel, QPushButton, QMessageBox,
    QDateEdit, QFormLayout, QHBoxLayout, QCheckBox, QButtonGroup, QComboBox
)
from PyQt6.QtCore import QDate, pyqtSignal, Qt
from control.managercon import ManagerCon
from database import Database


class ManagerAlter(QWidget):
    updated = pyqtSignal(str)

    def __init__(self, userid=2, medicine_id=None):
        super().__init__()

        self.setWindowTitle("Edit Product")
        self.setGeometry(550, 350, 550, 200)
        self.setStyleSheet("background-color: #64B5F6;")
        self.userid = userid
        self.control = ManagerCon()
        self.selected_medicine_id = medicine_id  # Store the pre-selected medicine ID

        print(f"🔍 ManagerAlter initialized with medicine_id: {medicine_id}")  # DEBUG

        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setHorizontalSpacing(15)
        form.setVerticalSpacing(12)

        font = QFont("Times New Roman", 12)

        id_label = QLabel("Medicine ID:")
        id_label.setStyleSheet("color: black; font-weight: bold;")
        id_label.setFont(font)

        self.med_id = QLineEdit()
        self.med_id.setPlaceholderText("Required")
        self.med_id.setFixedHeight(28)
        self.med_id.setStyleSheet("""
            background-color: white;
            color: black;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        # Auto-populate Medicine ID if provided
        if self.selected_medicine_id:
            self.med_id.setText(self.selected_medicine_id)
            self.med_id.setReadOnly(True)  # Make it read-only since it's pre-selected
            self.med_id.setStyleSheet("""
                background-color: #E3F2FD;
                color: black;
                border: 2px solid #42A5F5;
                border-radius: 4px;
                padding: 2px 8px;
            """)
            print(f"✅ Medicine ID field set to: {self.selected_medicine_id}")

        name_label = QLabel("Medicine Name:")
        name_label.setStyleSheet("color: black; font-weight: bold;")
        name_label.setFont(font)

        self.name = QLineEdit()
        self.name.setPlaceholderText("Leave blank to keep old")
        self.name.setFixedHeight(28)
        self.name.setStyleSheet("""
            background-color: white;
            color: black;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        category_label = QLabel("Category:")
        category_label.setStyleSheet("color: black; font-weight: bold;")
        category_label.setFont(font)

        self.category = QComboBox()
        self.category.addItems([
            "",
            "Analgesic",
            "Antibiotic",
            "Antifungal",
            "Antiviral",
            "Cardiac",
            "Dermatological",
            "ENT",
            "Gastrointestinal",
            "Respiratory",
            "Topical",
            "Vitamins",
            "Cough",
            "Runny Nose",
            "Fever",
            "Sore Throat"
        ])
        self.category.setFixedHeight(28)
        self.category.setStyleSheet("""
            QComboBox {
                background-color: white;
                color: black;
                border: 2px solid #42A5F5;
                border-radius: 4px;
                padding: 2px 8px;
                padding-right: 30px;
            }
            QComboBox::drop-down {
                border: none;
                width: 25px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #42A5F5;
                margin-right: 8px;
            }
            QComboBox::down-arrow:hover {
                border-top: 6px solid #1976D2;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #42A5F5;
                selection-color: white;
            }
        """)

        qty_label = QLabel("Quantity:")
        qty_label.setStyleSheet("color: black; font-weight: bold;")
        qty_label.setFont(font)

        self.quantity = QLineEdit()
        self.quantity.setPlaceholderText("Enter amount")
        self.quantity.setFixedHeight(28)
        self.quantity.setStyleSheet("""
            background-color: white;
            color: black;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        qty_operation_label = QLabel("")

        qty_checkbox_layout = QHBoxLayout()

        self.add_qty_checkbox = QCheckBox("Add stock")
        self.add_qty_checkbox.setStyleSheet("""
            QCheckBox {
                color: black;
                font-weight: bold;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #42A5F5;
                border-radius: 3px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #2196F3;
                border: 2px solid #1976D2;
            }
            QCheckBox::indicator:hover {
                border: 2px solid #1976D2;
            }
        """)

        self.remove_qty_checkbox = QCheckBox("Remove stock")
        self.remove_qty_checkbox.setStyleSheet("""
            QCheckBox {
                color: black;
                font-weight: bold;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #42A5F5;
                border-radius: 3px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #2196F3;
                border: 2px solid #1976D2;
            }
            QCheckBox::indicator:hover {
                border: 2px solid #1976D2;
            }
        """)

        self.qty_operation_group = QButtonGroup()
        self.qty_operation_group.addButton(self.add_qty_checkbox)
        self.qty_operation_group.addButton(self.remove_qty_checkbox)
        self.qty_operation_group.setExclusive(True)

        qty_checkbox_layout.addWidget(self.add_qty_checkbox)
        qty_checkbox_layout.addSpacing(20)
        qty_checkbox_layout.addWidget(self.remove_qty_checkbox)
        qty_checkbox_layout.addStretch()

        # EXPIRY DATE
        expiry_label = QLabel("Expiry Date:")
        expiry_label.setStyleSheet("color: black; font-weight: bold;")
        expiry_label.setFont(font)

        self.expiry = QDateEdit()
        self.expiry.setCalendarPopup(True)
        self.expiry.setDisplayFormat("yyyy-MM-dd")
        self.expiry.setFixedHeight(28)
        self.expiry.setStyleSheet("""
            background-color: #BBDEFB;
            color: black;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        # Clear Date Button
        self.clear_expiry_btn = QPushButton("Clear Date")
        self.clear_expiry_btn.setFixedWidth(100)
        self.clear_expiry_btn.setFixedHeight(30)
        self.clear_expiry_btn.clicked.connect(self.clear_date)
        self.clear_expiry_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: black;
                border: 2px solid #42A5F5;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #BBDEFB; }
        """)

        form.addRow(id_label, self.med_id)
        form.addRow(name_label, self.name)
        form.addRow(category_label, self.category)
        form.addRow(qty_label, self.quantity)
        form.addRow(qty_operation_label, qty_checkbox_layout)
        form.addRow(expiry_label, self.expiry)
        form.addRow("", self.clear_expiry_btn)

        btn_layout = QHBoxLayout()

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.update_item)
        save_btn.setFixedWidth(80)
        save_btn.setFixedHeight(40)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: black;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #42A5F5; }
            QPushButton:pressed { background-color: #1565C0; }
        """)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.close)
        cancel_btn.setFixedWidth(80)
        cancel_btn.setFixedHeight(40)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: black;
                font-weight: bold;
                border: 2px solid #42A5F5;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #BBDEFB; }
            QPushButton:pressed { background-color: #90CAF9; }
        """)

        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addSpacing(20)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addStretch()

        main_layout.addLayout(form)
        main_layout.addSpacing(15)
        main_layout.addLayout(btn_layout)

        self.setLayout(main_layout)

        # Load existing medicine data if medicine_id is provided
        if self.selected_medicine_id:
            self.load_medicine_data()

    def load_medicine_data(self):
        """Load existing medicine data to populate the form"""
        try:
            conn = Database.connect()
            cursor = conn.cursor()

            query = """
                SELECT medicinename, category, expirydate, quantity 
                FROM inventory 
                WHERE medicineid = %s
            """
            cursor.execute(query, (self.selected_medicine_id,))
            result = cursor.fetchone()

            cursor.close()
            conn.close()

            if result:
                name, category, expiry, quantity = result

                # Display current values as placeholders
                if name:
                    self.name.setPlaceholderText(f"Current: {name}")
                if category:
                    # Find and select the category in combobox
                    index = self.category.findText(category)
                    if index >= 0:
                        self.category.setCurrentIndex(index)
                if expiry:
                    from PyQt6.QtCore import QDate
                    date = QDate.fromString(str(expiry), "yyyy-MM-dd")
                    self.expiry.setDate(date)
                if quantity is not None:
                    self.quantity.setPlaceholderText(f"Current: {quantity}")

                print(f"✅ Loaded medicine data: {name}, {category}, {expiry}, {quantity}")
            else:
                print(f"❌ No data found for Medicine ID: {self.selected_medicine_id}")

        except Exception as e:
            print(f"❌ Error loading medicine data: {e}")
            import traceback
            traceback.print_exc()

    def clear_date(self):
        self.expiry.setDate(QDate(2000, 1, 1))

    def update_item(self):
        try:
            med_id = self.med_id.text().strip()

            if not med_id:
                raise ValueError("Medicine ID is required!")

            name = self.name.text().strip() or None
            category = self.category.currentText().strip() or None

            qty = self.quantity.text().strip()
            quantity = None

            if qty:
                if not qty.isdigit():
                    raise ValueError("Quantity must be a valid number!")

                qty_value = int(qty)

                # add or remove operation
                if self.add_qty_checkbox.isChecked() or self.remove_qty_checkbox.isChecked():
                    print(f"🔍 Fetching current quantity for Medicine ID: {med_id}")

                    current_qty = self.control.get_current_quantity(med_id)

                    print(f"🔍 Result from database: {current_qty}")

                    if current_qty is None:
                        raise ValueError(f"Medicine ID '{med_id}' not found!")

                    current_qty = int(current_qty)
                    print(f"Current quantity in database: {current_qty}")

                    if self.add_qty_checkbox.isChecked():
                        quantity = current_qty + qty_value
                        print(f"Adding {qty_value} to current quantity {current_qty} = {quantity}")
                    elif self.remove_qty_checkbox.isChecked():
                        quantity = current_qty - qty_value
                        if quantity < 0:
                            raise ValueError(
                                f"Cannot remove {qty_value} from current quantity {current_qty}. Result would be negative!")
                        print(f"Removing {qty_value} from current quantity {current_qty} = {quantity}")
                else:
                    quantity = qty_value
                    print(f"Setting quantity directly to {quantity}")

            expiry = self.expiry.date().toString("yyyy-MM-dd")
            if expiry == "2000-01-01":
                expiry = None

            print(f"\nUpdating medicine with:")
            print(f"   Medicine ID: {med_id}")
            print(f"   Name: {name}")
            print(f"   Category: {category}")
            print(f"   Quantity: {quantity}")
            print(f"   Expiry: {expiry}")

            success = self.control.alter_item(
                med_id, name, category, expiry, quantity
            )

            if success:
                log_result = self.control.log_action(self.userid, 'alter', med_id)
                print(f"ALTER Action - userid: {self.userid}, medicineid: {med_id}, logged: {log_result}")

                msg = QMessageBox()
                msg.setIcon(QMessageBox.Icon.Information)
                msg.setText(f"Medicine '{med_id}' updated successfully!")
                msg.setWindowTitle("Success")
                msg.setStyleSheet("""
                    QMessageBox { background-color: #E8F5E9; }
                    QLabel { color: #2E7D32; font-weight: bold; }
                    QPushButton {
                        background-color: #4CAF50;
                        color: white;
                        padding: 5px 15px;
                        border-radius: 4px;
                    }
                """)
                msg.exec()

                self.updated.emit(med_id)
                self.close()
            else:
                raise Exception("Failed to update medicine in database")

        except ValueError as e:
            print(f"Validation Error: {str(e)}")
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(str(e))
            msg.setWindowTitle("Error")
            msg.setStyleSheet("""
                QMessageBox { background-color: #FFF3E0; }
                QLabel { color: #F57C00; font-weight: bold; }
                QPushButton {
                    background-color: #FFA726;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 4px;
                }
            """)
            msg.exec()

        except Exception as e:
            print(f"Error updating medicine: {str(e)}")
            import traceback
            traceback.print_exc()

            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText(f"Error: {str(e)}")
            msg.setWindowTitle("Error")
            msg.setStyleSheet("""
                QMessageBox { background-color: #FFEBEE; }
                QLabel { color: #C62828; font-weight: bold; }
                QPushButton {
                    background-color: #EF5350;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 4px;
                }
            """)
            msg.exec()