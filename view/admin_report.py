from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QFrame, QMessageBox, QScrollArea,
                             QGraphicsDropShadowEffect, QFileDialog, QApplication,
                             QComboBox)
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QFont, QColor, QPainter, QPageSize, QPageLayout, QPixmap
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtCore import QMarginsF
import datetime
import traceback
import pandas as pd


class AdminReport(QWidget):
    def __init__(self, control=None):
        super().__init__()
        self.setWindowTitle("Administrative Report - Medicine Inventory")
        self.control = control
        self.setStyleSheet("background-color: #E3F2FD;")
        self.section_widgets = {}  # Store sections for filtering

        try:
            print("AdminReport: Initializing UI...")
            self.init_ui()
            print("AdminReport: UI initialized successfully")
        except Exception as e:
            print(f"AdminReport: Error in init_ui: {e}")
            traceback.print_exc()
            raise
        try:
            self.load_report()
            print("AdminReport: Report loaded successfully")
        except Exception as e:
            print(f"AdminReport: Error loading report: {e}")
            traceback.print_exc()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {border: none; background-color: transparent;}
            QScrollBar:vertical {background: #E3F2FD; width: 12px; border-radius: 6px;}
            QScrollBar::handle:vertical {background: #42A5F5; border-radius: 6px; min-height: 30px;}
            QScrollBar::handle:vertical:hover {background: #1976D2;}
        """)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(30, 20, 30, 20)
        self.content_layout.setSpacing(20)

        # Title
        title_label = QLabel("ADMINISTRATIVE REPORT")
        title_label.setFont(QFont("Times New Roman", 20, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #000000; padding: 10px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(title_label)

        subtitle_label = QLabel("Medicine Inventory Management System")
        subtitle_label.setFont(QFont("Times New Roman", 12))
        subtitle_label.setStyleSheet("color: #000000; padding-bottom: 10px;")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(subtitle_label)

        self.datetime_label = QLabel()
        self.datetime_label.setFont(QFont("Times New Roman", 10))
        self.datetime_label.setStyleSheet("color: #000000; padding-bottom: 10px;")
        self.datetime_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(self.datetime_label)

        # Filter Section
        filter_frame = QFrame()
        filter_frame.setStyleSheet("QFrame {background-color: white; border-radius: 8px; padding: 15px;}")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 80))
        filter_frame.setGraphicsEffect(shadow)

        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(15, 15, 15, 15)
        filter_layout.setSpacing(15)

        filter_icon = QLabel("🔍")
        filter_icon.setFont(QFont("Segoe UI", 16))
        filter_layout.addWidget(filter_icon)

        filter_label = QLabel("Select Report Type:")
        filter_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        filter_label.setStyleSheet("color: #1976D2;")
        filter_layout.addWidget(filter_label)

        self.filter_combo = QComboBox()
        self.filter_combo.addItem("All Reports (Complete Overview)", "all")
        self.filter_combo.addItem("Inventory Summary Only", "inventory")
        self.filter_combo.addItem("Activity Summary Only", "activity")
        self.filter_combo.addItem("Category Breakdown Only", "category")
        self.filter_combo.addItem("Inventory Health Only", "health")
        self.filter_combo.addItem("Alerts & Status Only", "alerts")
        self.filter_combo.addItem("Recommendations Only", "recommendations")

        self.filter_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                border: 2px solid #1976D2;
                border-radius: 6px;
                background-color: #F5F9FF;
                color: #0D1B2A;
                font-size: 13px;
                font-weight: 500;
                min-width: 300px;
            }
            QComboBox:hover {
                border-color: #42A5F5;
                background-color: #E3F2FD;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #1976D2;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                border: 2px solid #1976D2;
                background-color: #FFFFFF;
                color: #0D1B2A;
                selection-background-color: #E3F2FD;
                selection-color: #0D1B2A;
                padding: 6px;
            }
        """)

        self.filter_combo.currentIndexChanged.connect(self.apply_filter)
        filter_layout.addWidget(self.filter_combo, 1)

        apply_btn = QPushButton("Apply Filter")
        apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2; color: white; border: none; border-radius: 6px;
                padding: 10px 25px; font-size: 13px; font-weight: bold;
            }
            QPushButton:hover {background-color: #42A5F5;}
            QPushButton:pressed {background-color: #1565C0;}
        """)
        apply_btn.clicked.connect(self.apply_filter)
        apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        filter_layout.addWidget(apply_btn)

        self.content_layout.addWidget(filter_frame)
        self.content_layout.addSpacing(10)

        self.scroll_area.setWidget(self.content_widget)
        main_layout.addWidget(self.scroll_area)

        # Bottom Buttons
        button_bar = QWidget()
        button_bar.setFixedHeight(80)
        button_bar.setStyleSheet("background-color: #E3F2FD;")
        button_bar_layout = QHBoxLayout(button_bar)
        button_bar_layout.setContentsMargins(30, 10, 30, 10)
        button_bar_layout.addStretch()

        pdf_btn = QPushButton("Export to PDF")
        pdf_btn.setStyleSheet(self.get_button_style("#1976D2"))
        pdf_btn.clicked.connect(self.generate_pdf)
        pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pdf_btn.setMinimumWidth(180)
        pdf_btn.setFixedHeight(45)
        button_bar_layout.addWidget(pdf_btn)
        button_bar_layout.addSpacing(20)

        print_btn = QPushButton("Print Report")
        print_btn.setStyleSheet(self.get_button_style("#1976D2"))
        print_btn.clicked.connect(self.print_report)
        print_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        print_btn.setMinimumWidth(180)
        print_btn.setFixedHeight(45)
        button_bar_layout.addWidget(print_btn)
        button_bar_layout.addStretch()
        main_layout.addWidget(button_bar)

    def apply_filter(self):
        filter_value = self.filter_combo.currentData()
        print(f"Applying filter: {filter_value}")

        for section_name, section_widget in self.section_widgets.items():
            if filter_value == "all":
                section_widget.setVisible(True)
            elif filter_value == section_name:
                section_widget.setVisible(True)
            else:
                section_widget.setVisible(False)

    def get_button_style(self, color):
        return f"""
            QPushButton {{background-color: {color}; color: white; border: none; border-radius: 8px;
                padding: 12px 30px; font-size: 14px; font-weight: bold;}}
            QPushButton:hover {{background-color: #42A5F5;}}
            QPushButton:pressed {{background-color: #1565C0;}}
        """

    def create_section_frame(self, title):
        section_frame = QFrame()
        section_frame.setStyleSheet("QFrame {background-color: white; border-radius: 8px; padding: 20px;}")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QColor(0, 0, 0, 80))
        section_frame.setGraphicsEffect(shadow)
        section_layout = QVBoxLayout(section_frame)
        section_layout.setContentsMargins(20, 15, 20, 15)
        section_layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setFont(QFont("Times New Roman", 13, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #000000; border-bottom: 2px solid #E0E0E0; padding-bottom: 8px;")
        section_layout.addWidget(title_label)
        return section_frame, section_layout

    def create_stat_row(self, label, value, value_color="#000000"):
        row_frame = QFrame()
        row_frame.setStyleSheet("QFrame {background-color: white; border-radius: 5px; padding: 10px;}")
        row_layout = QHBoxLayout(row_frame)
        row_layout.setContentsMargins(10, 10, 10, 10)

        label_widget = QLabel(label)
        label_widget.setFont(QFont("Times New Roman", 11))
        label_widget.setStyleSheet("color: #000000; font-weight: 500;")
        value_widget = QLabel(str(value))
        value_widget.setFont(QFont("Times New Roman", 14, QFont.Weight.Bold))
        value_widget.setStyleSheet(f"color: {value_color};")
        value_widget.setAlignment(Qt.AlignmentFlag.AlignRight)
        row_layout.addWidget(label_widget)
        row_layout.addStretch()
        row_layout.addWidget(value_widget)
        return row_frame

    def create_health_box(self, percentage, status, color):
        health_frame = QFrame()
        health_frame.setStyleSheet(
            f"QFrame {{background-color: white; border: 3px solid {color}; border-radius: 10px; padding: 25px;}}")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 100))
        health_frame.setGraphicsEffect(shadow)
        health_layout = QVBoxLayout(health_frame)
        health_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Inventory Health Score")
        title.setFont(QFont("Times New Roman", 11))
        title.setStyleSheet("color: #000000;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        score = QLabel(f"{percentage}%")
        score.setFont(QFont("Times New Roman", 36, QFont.Weight.Bold))
        score.setStyleSheet(f"color: {color};")
        score.setAlignment(Qt.AlignmentFlag.AlignCenter)

        status_label = QLabel(status)
        status_label.setFont(QFont("Times New Roman", 16, QFont.Weight.Bold))
        status_label.setStyleSheet(f"color: {color};")
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        health_layout.addWidget(title)
        health_layout.addWidget(score)
        health_layout.addWidget(status_label)
        return health_frame

    def create_alert_box(self, alert_type, message):
        colors = {
            'danger': ('#FFEBEE', '#C62828', '#000000'),
            'warning': ('#FFF3E0', '#F57C00', '#000000'),
            'success': ('#E8F5E9', '#2E7D32', '#000000')
        }
        bg_color, border_color, text_color = colors.get(alert_type, colors['danger'])

        alert_frame = QFrame()
        alert_frame.setStyleSheet(f"QFrame {{background-color: {bg_color}; border-radius: 6px; padding: 12px 15px;}}")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setXOffset(0)
        shadow.setYOffset(2)
        shadow.setColor(QColor(0, 0, 0, 60))
        alert_frame.setGraphicsEffect(shadow)
        alert_layout = QVBoxLayout(alert_frame)
        alert_layout.setContentsMargins(10, 10, 10, 10)
        alert_label = QLabel(message)
        alert_label.setFont(QFont("Times New Roman", 10))
        alert_label.setStyleSheet(f"color: {text_color};")
        alert_label.setWordWrap(True)
        alert_layout.addWidget(alert_label)
        return alert_frame

    def load_report(self):
        try:
            if not self.control:
                error_label = QLabel("Error: No control object provided")
                error_label.setStyleSheet("color: red; padding: 20px;")
                self.content_layout.addWidget(error_label)
                return

            self.datetime_label.setText(f"Generated: {datetime.datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}")

            try:
                df_inventory = self.control.get_inventory_dataframe()
                print(f"load_report: Got {len(df_inventory)} inventory records")
            except Exception as e:
                traceback.print_exc()
                error_label = QLabel(f"Error getting inventory data:\n{str(e)}")
                error_label.setStyleSheet("color: red; padding: 20px;")
                self.content_layout.addWidget(error_label)
                return

            total_items = len(df_inventory[df_inventory['status'] != 'expired'])
            low_stock = len(df_inventory[df_inventory['status'] == 'low_stock'])
            average_stock = len(df_inventory[df_inventory['status'] == 'average_stock'])
            out_of_stock = len(df_inventory[df_inventory['status'] == 'out of stock'])
            available = len(df_inventory[df_inventory['status'] == 'avail'])
            expired = len(df_inventory[df_inventory['status'] == 'expired'])

            print("load_report: Getting activity logs...")
            try:
                df_logs = self.control.get_activity_logs_dataframe(limit=1000)
                print(f"load_report: Got {len(df_logs)} log records")
            except Exception as e:
                df_logs = pd.DataFrame()

            if not df_logs.empty:
                items_added = len(df_logs[df_logs['actiontype'].str.lower().str.contains('add', na=False)])
                items_altered = len(df_logs[df_logs['actiontype'].str.lower().str.contains('alter', na=False)])
                total_activities = len(df_logs)
            else:
                items_added = items_altered = total_activities = 0

            if 'quantity' in df_inventory.columns and len(df_inventory) > 0:
                avg_quantity = df_inventory['quantity'].mean()
                total_quantity = df_inventory['quantity'].sum()
            else:
                avg_quantity = total_quantity = 0

            categories = {}
            if 'category' in df_inventory.columns:
                category_counts = df_inventory.groupby('category')['quantity'].sum()
                categories = category_counts.to_dict()

            if total_items > 0:
                critical_ratio = (average_stock + low_stock + out_of_stock + expired) / total_items
                if critical_ratio < 0.15:
                    health_status, health_color = "EXCELLENT", "#2E7D32"
                elif critical_ratio < 0.30:
                    health_status, health_color = "GOOD", "#43A047"
                elif critical_ratio < 0.50:
                    health_status, health_color = "NEEDS ATTENTION", "#F57C00"
                else:
                    health_status, health_color = "CRITICAL", "#C62828"
                health_percentage = int((1 - critical_ratio) * 100)
            else:
                health_status, health_color, health_percentage = "NO DATA", "white", 0

            # INVENTORY SUMMARY
            inv_section, inv_layout = self.create_section_frame("INVENTORY SUMMARY")
            inv_layout.addWidget(self.create_stat_row("Total Items in Inventory", total_items))
            inv_layout.addWidget(self.create_stat_row("Available Items", available))
            inv_layout.addWidget(self.create_stat_row("Average Stock Items", average_stock))
            inv_layout.addWidget(self.create_stat_row("Low Stock Items", low_stock))
            inv_layout.addWidget(self.create_stat_row("Out of Stock Items", out_of_stock))
            inv_layout.addWidget(self.create_stat_row("Expired Items", expired))
            inv_layout.addWidget(self.create_stat_row("Average Stock Quantity", f"{avg_quantity:.2f} units"))
            inv_layout.addWidget(self.create_stat_row("Total Stock Quantity", f"{total_quantity:,} units"))
            self.content_layout.addWidget(inv_section)
            self.section_widgets['inventory'] = inv_section

            # ACTIVITY SUMMARY
            activity_section, activity_layout = self.create_section_frame("ACTIVITY SUMMARY")
            activity_layout.addWidget(self.create_stat_row("Items Added", items_added))
            activity_layout.addWidget(self.create_stat_row("Items Altered", items_altered))
            activity_layout.addWidget(self.create_stat_row("Total Activities Logged", total_activities))
            self.content_layout.addWidget(activity_section)
            self.section_widgets['activity'] = activity_section

            # CATEGORY BREAKDOWN
            if categories:
                category_section, category_layout = self.create_section_frame("CATEGORY BREAKDOWN")
                for category, quantity in sorted(categories.items(), key=lambda x: x[1], reverse=True):
                    category_layout.addWidget(self.create_stat_row(category, f"{quantity:,} units"))
                self.content_layout.addWidget(category_section)
                self.section_widgets['category'] = category_section

            # HEALTH BOX
            health_box = self.create_health_box(health_percentage, health_status, health_color)
            self.content_layout.addWidget(health_box)
            self.section_widgets['health'] = health_box

            # ALERTS SECTION
            alerts_section, alerts_layout = self.create_section_frame("ALERTS & STATUS")
            if expired > 0:
                alerts_layout.addWidget(self.create_alert_box('danger',
                                                              f"Critical Alert: {expired} medicine(s) have expired or are expiring soon. Immediate action required: Remove from inventory."))
            if out_of_stock > 0:
                alerts_layout.addWidget(self.create_alert_box('danger',
                                                              f"Out of Stock Alert: {out_of_stock} medicine(s) are completely out of stock. Urgent action required: Restock immediately."))
            if low_stock > 0:
                alerts_layout.addWidget(self.create_alert_box('warning',
                                                              f"Low Stock Warning: {low_stock} medicine(s) are below minimum stock level. Action required: Reorder soon."))
            if average_stock > 0:
                alerts_layout.addWidget(self.create_alert_box('success',
                                                              f"Average Stock: {average_stock} medicine(s) are at normal stock levels."))
            if available > 0:
                alerts_layout.addWidget(self.create_alert_box('success',
                                                              f"Available: {available} medicine(s) are well-stocked and available."))

            attention_frame = QFrame()
            attention_frame.setStyleSheet("QFrame {background-color: white; border-radius: 6px; padding: 12px;}")
            attention_layout = QHBoxLayout(attention_frame)
            attention_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            attention_label = QLabel("Items Requiring Immediate Attention:")
            attention_label.setFont(QFont("Times New Roman", 11, QFont.Weight.Bold))
            attention_label.setStyleSheet("color: #000000;")
            attention_value = QLabel(str(low_stock + out_of_stock + expired))
            attention_value.setFont(QFont("Times New Roman", 18, QFont.Weight.Bold))
            attention_value.setStyleSheet("color: #D32F2F;")
            attention_layout.addWidget(attention_label)
            attention_layout.addWidget(attention_value)
            alerts_layout.addWidget(attention_frame)
            self.content_layout.addWidget(alerts_section)
            self.section_widgets['alerts'] = alerts_section

            # RECOMMENDATIONS
            recommend_section, recommend_layout = self.create_section_frame("💡 RECOMMENDATIONS")
            recommend_frame = QFrame()
            recommend_frame.setStyleSheet("QFrame {background-color: #E3F2FD; border-radius: 8px; padding: 15px;}")
            recommend_content = QVBoxLayout(recommend_frame)
            recommend_content.setSpacing(8)
            recommendations = [
                f"URGENT: Restock {out_of_stock} out of stock medicines immediately" if out_of_stock > 0 else None,
                f"URGENT: Review and reorder {low_stock} low stock medicines" if low_stock > 0 else None,
                f"URGENT: Remove or dispose of {expired} expired medicines" if expired > 0 else None,
            ]
            for rec in [r for r in recommendations if r]:
                rec_label = QLabel(f"• {rec}")
                rec_label.setFont(QFont("Times New Roman", 10))
                rec_label.setStyleSheet("color: #000000;")
                rec_label.setWordWrap(True)
                recommend_content.addWidget(rec_label)
            recommend_layout.addWidget(recommend_frame)
            self.content_layout.addWidget(recommend_section)
            self.section_widgets['recommendations'] = recommend_section

            # FOOTER
            footer_frame = QFrame()
            footer_frame.setStyleSheet("QFrame {border-top: 2px solid #E0E0E0; padding-top: 20px; margin-top: 30px;}")
            footer_layout = QVBoxLayout(footer_frame)
            footer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            footer_title = QLabel(f"Medicine Inventory Management System © {datetime.datetime.now().year}")
            footer_title.setFont(QFont("Times New Roman", 10, QFont.Weight.Bold))
            footer_title.setStyleSheet("color: #000000;")
            footer_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            footer_text = QLabel("This report is confidential and intended for authorized personnel only.")
            footer_text.setFont(QFont("Times New Roman", 9))
            footer_text.setStyleSheet("color: #000000;")
            footer_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
            footer_layout.addWidget(footer_title)
            footer_layout.addWidget(footer_text)
            self.content_layout.addWidget(footer_frame)
            print("load_report: Report loaded successfully!")

        except Exception as e:
            error_msg = f"Error loading report: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
            error_label = QLabel(error_msg)
            error_label.setStyleSheet("color: red; padding: 20px;")
            error_label.setWordWrap(True)
            self.content_layout.addWidget(error_label)

    def generate_pdf(self):
        """Generate PDF report with proper error handling."""
        try:
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"Admin_Report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                "PDF Files (*.pdf)"
            )
            if not filename:
                return

            content_widget = self.content_widget
            content_widget.updateGeometry()
            QApplication.processEvents()

            pixmap = QPixmap(content_widget.width(), content_widget.height())
            pixmap.fill(Qt.GlobalColor.white)
            content_widget.render(pixmap)

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)

            page_layout = printer.pageLayout()
            page_layout.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            page_layout.setOrientation(QPageLayout.Orientation.Portrait)
            page_layout.setMargins(QMarginsF(15, 15, 15, 15))
            printer.setPageLayout(page_layout)

            # CREATE PAINTER FIRST! This was the bug
            painter = QPainter()

            if not painter.begin(printer):
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Icon.Critical)
                msg.setWindowTitle("PDF Error")
                msg.setText("Failed to open PDF for writing.")
                msg.setInformativeText(
                    "The PDF file could not be created. Please check:\n"
                    "• File permissions\n"
                    "• Available disk space\n"
                    "• File is not already open"
                )
                msg.setStyleSheet("""
                    QMessageBox {
                        background-color:#E3F2FD;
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
                        background-color:  #42A5F5;
                    }
                    QMessageBox QPushButton:pressed {
                        background-color: #1565C0;
                    }
                """)
                msg.exec()
                return False

            try:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

                page_rect = painter.viewport()
                scale = page_rect.width() / content_widget.width()
                scaled_page_height = page_rect.height() / scale
                num_pages = max(
                    1,
                    int((content_widget.height() + scaled_page_height - 1) / scaled_page_height)
                )

                for page in range(num_pages):
                    if page > 0:
                        printer.newPage()
                    painter.save()
                    y_offset = page * scaled_page_height
                    painter.scale(scale, scale)
                    painter.translate(0, -y_offset)
                    painter.setClipRect(
                        QRectF(
                            0,
                            y_offset,
                            content_widget.width(),
                            min(scaled_page_height, content_widget.height() - y_offset)
                        )
                    )
                    painter.drawPixmap(0, 0, pixmap)
                    painter.restore()

                painter.end()

                # Success message
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Icon.Information)
                msg.setWindowTitle("Success")
                msg.setText(
                    f"PDF report successfully saved!\n\n"
                    f"File: {filename.split('/')[-1]}\n"
                    f"Pages: {num_pages}"
                )
                msg.setStyleSheet("""
                    QMessageBox {
                        background-color: #E3F2FD;
                    }
                    QMessageBox QLabel {
                        color: #2E7D32;
                        font-size: 13px;
                        font-weight: 600;
                    }
                    QMessageBox QPushButton {
                        background-color:  #2196F3;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 6px 18px;
                        font-size: 12px;
                        font-weight: 600;
                        min-width: 80px;
                    }
                    QMessageBox QPushButton:hover {
                        background-color:  #42A5F5;
                    }
                    QMessageBox QPushButton:pressed {
                        background-color: #1565C0;
                    }
                """)
                msg.exec()

            except Exception as e:
                painter.end()
                raise e

        except Exception as e:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setWindowTitle("Error")
            msg.setText(f"Failed to generate PDF:\n\n{str(e)}")
            msg.setStyleSheet("""
                QMessageBox {
                 background-color: #E3F2FD;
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
                    background-color: #1565C0;
                }
            """)
            msg.exec()
            traceback.print_exc()

    def print_report(self):
        try:
            content_widget = self.content_widget
            content_widget.updateGeometry()
            QApplication.processEvents()

            content_width = content_widget.width()
            content_height = content_widget.height()

            pixmap = QPixmap(content_width, content_height)
            pixmap.fill(Qt.GlobalColor.white)
            content_widget.render(pixmap)

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)

            page_layout = printer.pageLayout()
            page_layout.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            page_layout.setOrientation(QPageLayout.Orientation.Portrait)
            page_layout.setMargins(QMarginsF(15, 15, 15, 15))
            printer.setPageLayout(page_layout)

            dialog = QPrintDialog(printer, self)
            dialog.setWindowTitle("Print Report")

            if dialog.exec() == QPrintDialog.DialogCode.Accepted:
                painter = QPainter()
                if not painter.begin(printer):
                    msg = QMessageBox(self)
                    msg.setIcon(QMessageBox.Icon.Critical)
                    msg.setWindowTitle("Error")
                    msg.setText("Failed to start printing.")
                    msg.setStyleSheet("""
                        QMessageBox {
                            background-color: #E3F2FD;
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
                            background-color: #1565C0;
                        }
                    """)
                    msg.exec()
                    return

                try:
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

                    page_rect = painter.viewport()
                    page_width = page_rect.width()
                    page_height = page_rect.height()

                    scale = page_width / content_width
                    scaled_page_height = page_height / scale

                    num_pages = max(
                        1,
                        int((content_height + scaled_page_height - 1) / scaled_page_height)
                    )

                    for page in range(num_pages):
                        if page > 0:
                            printer.newPage()

                        painter.save()

                        y_offset = page * scaled_page_height
                        remaining_height = content_height - y_offset
                        current_page_height = min(scaled_page_height, remaining_height)

                        painter.scale(scale, scale)
                        painter.translate(0, -y_offset)

                        painter.setClipRect(
                            QRectF(0, y_offset, content_width, current_page_height)
                        )
                        painter.drawPixmap(0, 0, pixmap)

                        painter.restore()

                    painter.end()

                    msg = QMessageBox(self)
                    msg.setIcon(QMessageBox.Icon.Information)
                    msg.setWindowTitle("Success")
                    msg.setText(
                        f"Report sent to printer successfully!\n\n"
                        f"Total pages: {num_pages}"
                    )
                    msg.setStyleSheet("""
                        QMessageBox {
                            background-color: #E3F2FD;
                        }
                        QMessageBox QLabel {
                            color: #2E7D32;
                            font-size: 13px;
                            font-weight: 600;
                        }
                        QMessageBox QPushButton {
                            background-color:  #2196F3;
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
                            background-color: #1565C0;
                        }
                    """)
                    msg.exec()

                except Exception:
                    painter.end()
                    raise

        except Exception as e:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setWindowTitle("Error")
            msg.setText(f"Failed to print report:\n\n{str(e)}")
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: #E3F2FD;
                }
                QMessageBox QLabel {
                    color: #C62828;
                    font-size: 13px;
                    font-weight: 600;
                }
                QMessageBox QPushButton {
                    background-color:  #E8F5E9;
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
                    background-color: #1565C0;
                }
            """)
            msg.exec()
            traceback.print_exc()