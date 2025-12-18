from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QLabel, QPushButton, QMessageBox, QDateEdit, QFormLayout, \
    QHBoxLayout, QComboBox
from PyQt6.QtCore import QDate, pyqtSignal, Qt
from control.managercon import ManagerCon


class ManagerAdd(QWidget):
    saved = pyqtSignal(str)

    def __init__(self, userid=2):
        super().__init__()
        self.setWindowTitle("Add Product")
        self.setGeometry(530, 330, 550, 200)
        self.setStyleSheet("background-color: #6BB6F0 ;")
        self.userid = userid
        self.control = ManagerCon()
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(12)

        font = QFont("Times New Roman", 12)

        # Medicine ID
        id_label = QLabel("Medicine ID:")
        id_label.setStyleSheet("color: black; font-weight: bold;")
        id_label.setFont(font)

        self.med_id = QLineEdit()
        self.med_id.setFixedHeight(28)
        self.med_id.setReadOnly(True)  # Make it read-only since it's auto-generated
        self.med_id.setPlaceholderText("Auto-generated")
        self.med_id.setStyleSheet("""
            background-color: #E0E0E0; 
            color: #424242;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        # Generate and display the next Medicine ID
        self.generate_next_med_id()

        # Medicine Name
        name_label = QLabel("Medicine Name:")
        name_label.setStyleSheet("color: black; font-weight: bold;")
        name_label.setFont(font)

        self.name = QLineEdit()
        self.name.setFixedHeight(28)
        self.name.setStyleSheet("""
            background-color: white; 
            color: black;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        # Category
        category_label = QLabel("Category:")
        category_label.setStyleSheet("color: black; font-weight: bold;")
        category_label.setFont(font)

        self.category = QComboBox()
        self.category.addItems([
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

        # Quantity
        qty_label = QLabel("Quantity:")
        qty_label.setStyleSheet("color: black; font-weight: bold;")
        qty_label.setFont(font)

        self.quantity = QLineEdit()
        self.quantity.setFixedHeight(28)
        self.quantity.setStyleSheet("""
            background-color: white; 
            color: black;
            border: 2px solid #42A5F5;
            border-radius: 4px;
            padding: 2px 8px;
        """)

        # Expiry Date
        expiry_label = QLabel("Expiry Date:")
        expiry_label.setStyleSheet("color: black; font-weight: bold;")
        expiry_label.setFont(font)

        self.expiry = QDateEdit()
        self.expiry.setDate(QDate.currentDate())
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

        form_layout.addRow(id_label, self.med_id)
        form_layout.addRow(name_label, self.name)
        form_layout.addRow(category_label, self.category)
        form_layout.addRow(qty_label, self.quantity)
        form_layout.addRow(expiry_label, self.expiry)

        main_layout.addLayout(form_layout)

        btn = QPushButton("Save")
        btn.clicked.connect(self.add_item)
        btn.setFixedWidth(80)
        btn.setFixedHeight(40)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #42A5F5;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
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
            QPushButton:hover {
                background-color: #BBDEFB;
            }
            QPushButton:pressed {
                background-color: #90CAF9;
            }
        """)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(btn)
        button_layout.addSpacing(20)
        button_layout.addWidget(cancel_btn)
        button_layout.addStretch()

        main_layout.addSpacing(20)
        main_layout.addLayout(button_layout)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def generate_next_med_id(self):
        """Generate and set the next Medicine ID in the field"""
        try:
            next_id = self.control.generate_next_medicine_id()
            self.med_id.setText(next_id)
            print(f"✅ Medicine ID set to: {next_id}")
        except Exception as e:
            print(f"❌ Error generating Medicine ID: {e}")
            self.med_id.setText("MED001")  # Fallback

    def add_item(self):
        try:
            medicine_id = self.med_id.text().strip()
            name = self.name.text().strip()
            category = self.category.currentText().strip()
            expiry = self.expiry.date().toString("yyyy-MM-dd")
            quantity_text = self.quantity.text().strip()

            if not medicine_id:
                raise ValueError("Medicine ID cannot be empty")
            if not name:
                raise ValueError("Medicine Name cannot be empty")
            if not category:
                raise ValueError("Category cannot be empty")
            if not quantity_text:
                raise ValueError("Quantity cannot be empty")

            try:
                quantity = int(quantity_text)
                print(f"✅ Quantity converted to int: {quantity}")
            except ValueError:
                raise ValueError(f"Quantity must be a valid number, got: '{quantity_text}'")

            try:
                success = self.control.add_item(
                    medicine_id,
                    name,
                    category,
                    expiry,
                    quantity
                )
                print(f"control.add_item() returned: {success}")

            except Exception as add_error:
                print(f"❌ Exception in control.add_item(): {add_error}")
                import traceback
                traceback.print_exc()
                raise Exception(f"Database error: {str(add_error)}")

            if success:
                print(f"\nMedicine added successfully to database!")

                try:
                    log_result = self.control.log_action(self.userid, 'add', medicine_id)
                    print(f"Log action result: {log_result}")
                except Exception as log_error:
                    print(f"⚠️ Logging failed but medicine was added: {log_error}")

                # Show success message
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Icon.Information)
                msg.setText(f"Item '{name}' added successfully!\nMedicine ID: {medicine_id}")
                msg.setWindowTitle("Saved")
                msg.setStyleSheet("""
                    QMessageBox {
                        background-color: #E3F2FD;
                    }
                    QLabel {
                        color: #2E7D32;
                        font-weight: bold;
                    }
                    QPushButton {
                        background-color: #2196F3;
                        color: white;
                        padding: 5px 15px;
                        border-radius: 4px;
                    }
                """)
                msg.exec()

                self.saved.emit(medicine_id)
                self.close()
            else:
                print(f"control.add_item() returned False - database operation failed")
                raise Exception("Failed to add item to database - returned False")

        except ValueError as e:
            print(f"\n⚠️ VALIDATION ERROR: {str(e)}")
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(f"Invalid input! {str(e)}")
            msg.setWindowTitle("Error")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #FFEBEE;
                }
                QLabel {
                    color: #C62828;
                    font-weight: bold;
                }
                QPushButton {
                    background-color: #EF5350;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 4px;
                }
            """)
            msg.exec()

        except Exception as e:
            print(f"\n❌ GENERAL ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText(f"Error adding item: {str(e)}")
            msg.setWindowTitle("Error")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #FFEBEE;
                }
                QLabel {
                    color: #C62828;
                    font-weight: bold;
                }
                QPushButton {
                    background-color: #EF5350;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 4px;
                }
            """)
            msg.exec()