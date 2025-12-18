from PyQt6.QtCore import Qt, QMargins
from PyQt6.QtGui import QFont, QPainter, QColor, QPixmap
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QMessageBox, QFrame, QScrollArea, QGraphicsDropShadowEffect
)
from PyQt6.QtCharts import QChart, QChartView, QPieSeries
from control.admincon import AdminCon
from view.admin_inventory import AdminInventory
from view.admin_report import AdminReport
from datetime import datetime
import pandas as pd


class AdminDashboard(QWidget):
    def __init__(self, userid=1):
        super().__init__()
        self.userid = userid
        self.setWindowTitle("Admin Dashboard")
        self.setGeometry(180, 80, 1200, 680)
        self.setStyleSheet("background-color: #E3F2FD;")
        self.control = AdminCon()

        # Initialize child widgets
        self.inv = None
        self.rep = None
        self.login_window = None

        self.init_ui()
        self.dash()

        self.control.log_login(self.userid)

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        # HEADER BAR
        self.header = QWidget()
        self.header.setFixedHeight(68)
        self.header.setStyleSheet("background-color: #1976D2;")

        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 0, 20, 0)

        # LOGO
        logo_label = QLabel()
        try:
            pixmap = QPixmap("logo.png")
            if not pixmap.isNull():
                pixmap = pixmap.scaled(60, 85, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
                logo_label.setPixmap(pixmap)
        except Exception as e:
            print(f"Logo loading error: {e}")
        logo_label.setStyleSheet("padding-left: 10px; padding-right: 5px;")

        # HEADER TITLE
        self.title_layout = QVBoxLayout()
        self.title_layout.setSpacing(0)
        self.title_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.header_title = QLabel("Admin Dashboard")
        self.setWindowTitle("Admin Dashboard - Home")
        self.header_title.setFont(QFont("Times New Roman", 22))
        self.header_title.setStyleSheet("color: white; padding-left: 10px;")

        self.title_layout.addWidget(self.header_title)

        # TAB - Store as instance variables
        tab_layout = QHBoxLayout()

        self.home_btn = QPushButton(" 🏠︎︎ Home")
        self.inventory_btn = QPushButton(" 📋 Admin Inventory")
        self.report_btn = QPushButton(" 📊 Report")
        self.logout_btn = QPushButton(" ➜ Logout")

        self.home_btn.clicked.connect(self.dash)
        self.inventory_btn.clicked.connect(self.open_inventory)
        self.report_btn.clicked.connect(self.open_reports)
        self.logout_btn.clicked.connect(self.out)

        # Store nav buttons for update_nav_buttons method
        self.nav_buttons = [self.home_btn, self.inventory_btn, self.report_btn]

        for btn in self.nav_buttons + [self.logout_btn]:
            btn.setFixedHeight(35)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1976D2;
                    color: white;
                    font: 11pt 'Times New Roman';
                    border: none;
                    padding: 5px 15px;
                }
                QPushButton:hover { background-color: #42A5F5; }
                QPushButton:pressed { background-color: #1565C0; }
            """)
            tab_layout.addWidget(btn)

        header_layout.addWidget(logo_label)
        header_layout.addLayout(self.title_layout)
        header_layout.addStretch()
        header_layout.addLayout(tab_layout)

        # BODY
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)
        self.main_layout.addWidget(self.header)
        self.main_layout.addWidget(self.content)

        self.setLayout(self.main_layout)

    def update_nav_buttons(self, active_button):
        """Update navigation button styles"""
        for btn in self.nav_buttons:
            if btn == active_button:
                btn.setStyleSheet("""
                    QPushButton {
                        background: white;
                        font: 11pt 'Times New Roman';
                        color: #1976D2;
                        font-weight: bold;
                        border: none;
                        padding: 5px 15px;
                    }
                    QPushButton:hover { background-color: #E3F2FD; }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background: #1976D2;
                        font: 11pt 'Times New Roman';
                        color: white;
                        border: none;
                        padding: 5px 15px;
                    }
                    QPushButton:hover { background-color: #42A5F5; }
                """)

    # HOME
    def dash(self):
        self.update_nav_buttons(self.home_btn)

        self.header_title.setText("Admin Dashboard")
        self.setWindowTitle("Admin Dashboard - Home")

        self.clear_content()

        dash_widget = QWidget()
        dash_layout = QVBoxLayout(dash_widget)
        dash_layout.setSpacing(20)
        dash_layout.setContentsMargins(30, 20, 30, 20)

        welcome_label = QLabel("Welcome to Admin Dashboard")
        welcome_label.setStyleSheet("""
            font: 24pt 'Times New Roman';
            font-weight: bold;
            color: black;
            padding-bottom: 10px;
        """)
        dash_layout.addWidget(welcome_label)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        try:
            df_inventory = self.control.get_inventory_dataframe()

            total_items = len(df_inventory[df_inventory['status'] != 'expired'])
            out_of_stock = len(df_inventory[df_inventory['status'] == 'out of stock'])
            expired = len(df_inventory[df_inventory['status'] == 'expired'])

            stats = {
                'total': total_items,
                'low_stock': len(df_inventory[df_inventory['status'] == 'low_stock']),
                'average_stock': len(df_inventory[df_inventory['status'] == 'average_stock']),
                'avail': len(df_inventory[df_inventory['status'] == 'avail']),
                'expired': expired,
                'out_of_stock': out_of_stock
            }

            self.total_card = self.create_stat_card("Total Items", str(stats['total']), "#2196F3")
            self.outstock_card = self.create_stat_card("Out of Stock", str(stats['out_of_stock']), "#FF9800")
            self.expired_card = self.create_stat_card("Expired", str(stats['expired']), "#F44336")
        except Exception as e:
            print(f"Error loading stats: {e}")
            stats = {
                'total': 0,
                'out_of_stock': 0,
                'expired': 0,
                'low_stock': 0,
                'average_stock': 0,
                'avail': 0
            }
            self.total_card = self.create_stat_card("Total Items", "0", "#2196F3")
            self.outstock_card = self.create_stat_card("Out of Stock", "0", "#FF9800")
            self.expired_card = self.create_stat_card("Expired", "0", "#F44336")

        cards_layout.addWidget(self.total_card)
        cards_layout.addWidget(self.outstock_card)
        cards_layout.addWidget(self.expired_card)

        dash_layout.addLayout(cards_layout)

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)

        # Activity Logs
        self.activity_frame = self.create_activity_logs()
        bottom_layout.addWidget(self.activity_frame, stretch=3)

        # Pie Chart
        self.chart_frame = self.create_pie_chart(stats)
        bottom_layout.addWidget(self.chart_frame, stretch=3)

        dash_layout.addLayout(bottom_layout)

        self.content_layout.addWidget(dash_widget)
        self.load_activity_logs()

    def create_stat_card(self, title, value, color):
        """Create a statistics card widget"""
        container = QFrame()
        container.setFixedHeight(120)
        container.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
        """)

        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        color_strip = QFrame()
        color_strip.setFixedWidth(6)
        color_strip.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 3px;
            }}
        """)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-top-right-radius: 15px;
                border-bottom-right-radius: 15px;
                border-top-left-radius: 0px;
                border-bottom-left-radius: 0px;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 60))
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 20, 20, 15)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            font: 12pt 'Times New Roman';
            color: #616161;
            font-weight: 600;
        """)
        title_label.setTextFormat(Qt.TextFormat.PlainText)

        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            font: 38pt 'Times New Roman';
            font-weight: bold;
            color: {color};
        """)
        value_label.setTextFormat(Qt.TextFormat.PlainText)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addStretch()

        container_layout.addWidget(color_strip)
        container_layout.addWidget(card)

        return container

    def create_activity_logs(self):
        """Create activity logs panel"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 15px;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 60))
        frame.setGraphicsEffect(shadow)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header = QLabel("Recent Activity Logs")
        header.setStyleSheet("""
            font: 12pt 'Times New Roman';
            font-weight: bold;
            color: black;
        """)
        layout.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background: #E3F2FD;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #42A5F5;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #1976D2;
            }
        """)

        logs_widget = QWidget()
        self.logs_layout = QVBoxLayout(logs_widget)
        self.logs_layout.setSpacing(10)
        self.logs_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(logs_widget)
        layout.addWidget(scroll)

        return frame

    def create_pie_chart(self, stats):
        """Create pie chart for inventory distribution"""
        frame = QFrame()
        frame.setMinimumWidth(450)
        frame.setMinimumHeight(400)
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 15px;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 60))
        frame.setGraphicsEffect(shadow)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 30)

        header = QLabel("Inventory Distribution")
        header.setStyleSheet("""
            font: 12pt 'Times New Roman';
            font-weight: bold;
            color: black;
            margin-bottom: 10px;
        """)
        layout.addWidget(header)

        self.series = QPieSeries()

        if stats['avail'] > 0:
            avail_slice = self.series.append(f"Available: {stats['avail']}", stats['avail'])
            avail_slice.setColor(QColor("green"))
            avail_slice.setLabelVisible(True)
            avail_slice.setLabelFont(QFont("Times New Roman", 9))

        if stats['average_stock'] > 0:
            avg_slice = self.series.append(f"Average Stock: {stats['average_stock']}", stats['average_stock'])
            avg_slice.setColor(QColor("#2196F3"))
            avg_slice.setLabelVisible(True)
            avg_slice.setLabelFont(QFont("Times New Roman", 9))

        if stats['low_stock'] > 0:
            low_slice = self.series.append(f"Low Stock: {stats['low_stock']}", stats['low_stock'])
            low_slice.setColor(QColor("purple"))
            low_slice.setLabelVisible(True)
            low_slice.setLabelFont(QFont("Times New Roman", 9))

        if stats['out_of_stock'] > 0:
            out_slice = self.series.append(f"Out of Stock: {stats['out_of_stock']}", stats['out_of_stock'])
            out_slice.setColor(QColor("orange"))
            out_slice.setLabelVisible(True)
            out_slice.setLabelFont(QFont("Times New Roman", 9))

        if stats['expired'] > 0:
            expired_slice = self.series.append(f"Expired: {stats['expired']}", stats['expired'])
            expired_slice.setColor(QColor("red"))
            expired_slice.setLabelVisible(True)
            expired_slice.setLabelFont(QFont("Times New Roman", 9))

        if self.series.count() == 0:
            placeholder = self.series.append("No Data", 1)
            placeholder.setColor(QColor("#E0E0E0"))
            placeholder.setLabelVisible(True)

        # Chart
        chart = QChart()
        chart.addSeries(self.series)
        chart.setTitle("Inventory Status Graph")
        chart.setTitleFont(QFont("Times New Roman", 13, QFont.Weight.Bold))

        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
        chart.legend().setFont(QFont("Times New Roman", 9))
        chart.setMargins(QMargins(10, 10, 10, 60))
        chart.setBackgroundBrush(QColor("#FFFFFF"))
        chart.setAnimationOptions(QChart.AnimationOption.SeriesAnimations)

        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        chart_view.setMinimumHeight(350)

        layout.addWidget(chart_view)
        layout.addStretch()

        return frame

    def load_activity_logs(self):
        """Load and display activity logs"""
        try:
            df_logs = self.control.get_activity_logs_dataframe(limit=15)

            # Clear existing logs
            while self.logs_layout.count():
                item = self.logs_layout.takeAt(0)
                if item.widget():
                    widget = item.widget()
                    widget.setParent(None)
                    widget.deleteLater()

            if not df_logs.empty:
                for idx, row in df_logs.iterrows():
                    log_item = self.create_log_item(row)
                    self.logs_layout.addWidget(log_item)
            else:
                no_logs = QLabel("No recent activity")
                no_logs.setStyleSheet("""
                    color: #9E9E9E; 
                    font: 11pt 'Times New Roman';
                    padding: 20px;
                """)
                no_logs.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.logs_layout.addWidget(no_logs)

        except Exception as e:
            print(f"Error loading activity logs: {e}")

    def create_log_item(self, row):
        """Create a single log item widget"""
        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
        """)

        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        color_strip = QFrame()
        color_strip.setFixedWidth(4)
        strip_color = self.get_action_color(row['actiontype'])
        color_strip.setStyleSheet(f"""
            QFrame {{
                background-color: {strip_color};
                border-radius: 2px;
            }}
        """)

        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #F8F9FA;
                border-top-right-radius: 8px;
                border-bottom-right-radius: 8px;
                border-top-left-radius: 0px;
                border-bottom-left-radius: 0px;
                padding: 10px;
            }
            QFrame:hover {
                background-color: #E3F2FD;
            }
        """)

        layout = QVBoxLayout(frame)
        layout.setSpacing(5)
        layout.setContentsMargins(12, 10, 12, 10)

        action_icon = self.get_action_icon(row['actiontype'])
        action_text = f"{action_icon} <b>{row['username']}</b> ({row['role']}) performed <b>{row['actiontype']}</b>"
        action_label = QLabel(action_text)
        action_label.setStyleSheet("""
            font: 10pt 'Times New Roman'; 
            color: #1565C0;
            font-weight: 500;
        """)

        layout.addWidget(action_label)

        if pd.notna(row['medicineID']):
            details_text = f"Medicine: {row['medicine_name']} (ID: {row['medicineID']})"
            details_label = QLabel(details_text)
            details_label.setStyleSheet("""
                font: 9pt 'Times New Roman'; 
                color: #616161;
                padding-left: 20px;
            """)
            layout.addWidget(details_label)

        # Timestamp
        timestamp_label = QLabel(f"🕐 {self.format_timestamp(row['actiondate'])}")
        timestamp_label.setStyleSheet("""
            font: 8pt 'Times New Roman'; 
            color: #9E9E9E;
        """)
        layout.addWidget(timestamp_label)

        container_layout.addWidget(color_strip)
        container_layout.addWidget(frame)

        return container

    def get_action_color(self, action_type):
        action_colors = {
            'login': '#2196F3',
            'logout': '#9C27B0',
            'add': 'green',
            'alter': 'orange',
        }

        action_lower = str(action_type).lower()
        for key, color in action_colors.items():
            if key in action_lower:
                return color
        return '#2196F3'

    def get_action_icon(self, action_type):
        action_icons = {
            'login': '🔐',
            'logout': '🚪',
            'add': '➕',
            'alter': '✏️',
        }

        action_lower = str(action_type).lower()
        for key, icon in action_icons.items():
            if key in action_lower:
                return icon
        return '📝'

    def format_timestamp(self, timestamp):
        try:
            if isinstance(timestamp, pd.Timestamp):
                dt = timestamp.to_pydatetime()
            elif isinstance(timestamp, str):
                dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
            else:
                dt = timestamp

            now = datetime.now()
            diff = now - dt

            if diff.days == 0:
                if diff.seconds < 60:
                    return "Just now"
                elif diff.seconds < 3600:
                    minutes = diff.seconds // 60
                    return f"{minutes} min ago"
                else:
                    hours = diff.seconds // 3600
                    return f"{hours}h ago"
            elif diff.days == 1:
                return "Yesterday " + dt.strftime("%I:%M %p")
            elif diff.days < 7:
                return f"{diff.days} days ago"
            else:
                return dt.strftime("%b %d, %I:%M %p")
        except:
            return str(timestamp)

    def clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget:
                try:
                    widget.disconnect()
                except:
                    pass
                widget.setParent(None)
                widget.deleteLater()

    # TAB
    def open_inventory(self):
        self.update_nav_buttons(self.inventory_btn)

        self.header_title.setText("Admin Inventory Panel")
        self.setWindowTitle("Admin Dashboard - Admin Inventory")

        self.clear_content()

        # Clean up old widget if exists
        if self.inv is not None:
            self.inv.deleteLater()

        self.inv = AdminInventory()
        self.inv.setWindowFlags(Qt.WindowType.Widget)
        self.content_layout.addWidget(self.inv)

    def open_reports(self):
        self.update_nav_buttons(self.report_btn)

        self.header_title.setText("Admin Report")
        self.setWindowTitle("Admin Dashboard - Report")

        self.clear_content()

        if self.rep is not None:
            self.rep.deleteLater()

        self.rep = AdminReport(control=self.control)
        self.rep.setWindowFlags(Qt.WindowType.Widget)
        self.content_layout.addWidget(self.rep)

    def out(self):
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
            try:
                # Log the logout action
                self.control.log_logout(self.userid)

                self.close()

                self.login_window = LoginView()
                self.login_window.show()

            except Exception as e:
                print(f"Logout error: {e}")
                # Show error message to user
                error_msg = QMessageBox(self)
                error_msg.setIcon(QMessageBox.Icon.Critical)
                error_msg.setWindowTitle("Logout Error")
                error_msg.setText(f"An error occurred during logout:\n\n{str(e)}")
                error_msg.setStyleSheet("""
                       QMessageBox {
                           background-color: #FFEBEE;
                       }
                       QMessageBox QLabel {
                           color: #C62828;
                           font-size: 13px;
                           font-weight: 600;
                       }
                       QMessageBox QPushButton {
                           background-color: #C62828;
                           color: white;
                           border: none;
                           border-radius: 6px;
                           padding: 6px 18px;
                           font-size: 12px;
                           font-weight: 600;
                           min-width: 80px;
                       }
                       QMessageBox QPushButton:hover {
                           background-color: #E53935;
                       }
                       QMessageBox QPushButton:pressed {
                           background-color: #B71C1C;
                       }
                   """)
                error_msg.exec()