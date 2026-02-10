import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QGridLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem,
    QFrame, QMessageBox, QSizePolicy, QStackedWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QLineEdit
from api_client import login, download_report
import os
import webbrowser
from api_client import upload_csv, get_history
from charts import MplCanvas


def safe(x):
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.2f}"   
    return str(x)


def qss():
    return """
    QWidget{
      background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                  stop:0 #0a0f14, stop:1 #111923);
      color: #e0f2fe;
      font-family: 'Segoe UI', 'Inter', system-ui, sans-serif;
      font-size: 15px;
    }

    QLabel#Title{
      font-size: 32px;
      font-weight: 900;
      background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                  stop:0 #22d3ee, stop:0.5 #14b8a6, stop:1 #10b981);
      -webkit-background-clip: text;
      color: #22d3ee;
      letter-spacing: -0.5px;
    }

    QLabel#Muted{
      color: #94a3b8;
      font-size: 14px;
    }

    QPushButton{
      background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                  stop:0 #06b6d4, stop:1 #14b8a6);
      border: none;
      padding: 12px 20px;
      border-radius: 12px;
      color: #ffffff;
      font-weight: 600;
      font-size: 14px;
      letter-spacing: 0.3px;
    }
    QPushButton:hover{
      background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                  stop:0 #22d3ee, stop:1 #06b6d4);
    }
    QPushButton:pressed{
      background: #0891b2;
      padding: 13px 20px 11px 20px;
    }
    QPushButton:disabled{
      background: #1e293b;
      color: #475569;
    }

    QPushButton#Secondary{
      background: rgba(6, 182, 212, 0.08);
      border: 2px solid rgba(6, 182, 212, 0.3);
      color: #22d3ee;
      font-weight: 600;
    }
    QPushButton#Secondary:hover{
      border: 2px solid #06b6d4;
      background: rgba(6, 182, 212, 0.15);
      color: #06b6d4;
    }

    QLabel#StatusOk{
      background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                  stop:0 rgba(16, 185, 129, 0.15),
                                  stop:1 rgba(52, 211, 153, 0.15));
      color: #34d399;
      border: 1.5px solid rgba(52, 211, 153, 0.3);
      padding: 12px 16px;
      border-radius: 12px;
      font-weight: 600;
    }

    QLabel#StatusErr{
      background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                  stop:0 rgba(251, 113, 133, 0.15),
                                  stop:1 rgba(253, 164, 175, 0.15));
      color: #fda4af;
      border: 1.5px solid rgba(253, 164, 175, 0.3);
      padding: 12px 16px;
      border-radius: 12px;
      font-weight: 600;
    }

    QFrame#Card{
      background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                  stop:0 rgba(20, 33, 43, 0.5),
                                  stop:1 rgba(13, 18, 24, 0.3));
      border: 1.5px solid rgba(30, 48, 60, 0.5);
      border-radius: 16px;
      backdrop-filter: blur(10px);
    }

    QTableWidget{
      background: rgba(13, 18, 24, 0.6);
      border: 1.5px solid rgba(30, 48, 60, 0.4);
      border-radius: 14px;
      gridline-color: rgba(30, 48, 60, 0.3);
      font-size: 14px;
      selection-background-color: rgba(6, 182, 212, 0.2);
      selection-color: #e0f2fe;
    }
    QTableWidget::item{
      padding: 14px 12px;
      border: none;
    }
    QTableWidget::item:selected{
      background: rgba(6, 182, 212, 0.15);
    }
    QHeaderView::section{
      background: rgba(20, 33, 43, 0.8);
      color: #94a3b8;
      padding: 14px 12px;
      border: none;
      border-bottom: 2px solid rgba(6, 182, 212, 0.3);
      font-weight: 700;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    QTableCornerButton::section{
      background: rgba(20, 33, 43, 0.8);
      border: none;
    }
    """


class Card(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("Card")
        self.setContentsMargins(0, 0, 0, 0)


class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - CSV Analytics")
        self.setFixedSize(520, 480)
        
        # Set background with gradient
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 #0a0f14, stop:1 #111923);
            }
        """)

        lay = QVBoxLayout()
        lay.setContentsMargins(50, 45, 50, 45)
        lay.setSpacing(20)

        # Logo/Icon area
        logo_label = QLabel("🔐")
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("""
            QLabel {
                font-size: 96px;
                margin-bottom: 16px;
            }
        """)
        lay.addWidget(logo_label)

        # Title
        t = QLabel("Welcome Back")
        t.setAlignment(Qt.AlignCenter)
        t.setStyleSheet("""
            QLabel {
                font-size: 48px; 
                font-weight: 900; 
                color: #22d3ee;
                margin-bottom: 8px;
                letter-spacing: -1px;
            }
        """)
        lay.addWidget(t)

        # Subtitle
        subtitle = QLabel("Sign in to access your dashboard")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("""
            QLabel {
                color: #94a3b8; 
                font-size: 15px; 
                margin-bottom: 24px;
                font-weight: 500;
            }
        """)
        lay.addWidget(subtitle)

        # Username field
        user_label = QLabel("Username")
        user_label.setStyleSheet("""
            QLabel {
                color: #e0f2fe;
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 6px;
            }
        """)
        lay.addWidget(user_label)

        self.user = QLineEdit()
        self.user.setPlaceholderText("Enter your username")
        self.user.setMinimumHeight(50)
        self.user.setStyleSheet("""
            QLineEdit {
                padding: 14px 18px; 
                border-radius: 12px; 
                background: rgba(20, 33, 43, 0.6); 
                border: 2px solid rgba(30, 48, 60, 0.5);
                color: #e0f2fe;
                font-size: 15px;
                font-weight: 500;
            }
            QLineEdit:hover {
                border: 2px solid rgba(6, 182, 212, 0.4);
                background: rgba(20, 33, 43, 0.7);
            }
            QLineEdit:focus {
                border: 2px solid #06b6d4;
                background: rgba(20, 33, 43, 0.8);
            }
            QLineEdit::placeholder {
                color: #64748b;
            }
        """)
        lay.addWidget(self.user)

        # Password field
        pwd_label = QLabel("Password")
        pwd_label.setStyleSheet("""
            QLabel {
                color: #e0f2fe;
                font-size: 14px;
                font-weight: 600;
                margin-top: 4px;
                margin-bottom: 6px;
            }
        """)
        lay.addWidget(pwd_label)

        self.pwd = QLineEdit()
        self.pwd.setPlaceholderText("Enter your password")
        self.pwd.setEchoMode(QLineEdit.Password)
        self.pwd.setMinimumHeight(50)
        self.pwd.setStyleSheet("""
            QLineEdit {
                padding: 14px 18px; 
                border-radius: 12px; 
                background: rgba(20, 33, 43, 0.6); 
                border: 2px solid rgba(30, 48, 60, 0.5);
                color: #e0f2fe;
                font-size: 15px;
                font-weight: 500;
            }
            QLineEdit:hover {
                border: 2px solid rgba(6, 182, 212, 0.4);
                background: rgba(20, 33, 43, 0.7);
            }
            QLineEdit:focus {
                border: 2px solid #06b6d4;
                background: rgba(20, 33, 43, 0.8);
            }
            QLineEdit::placeholder {
                color: #64748b;
            }
        """)
        lay.addWidget(self.pwd)

        # Status message
        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("""
            QLabel {
                color: #fda4af; 
                font-size: 14px; 
                font-weight: 600;
                margin-top: 6px;
                padding: 8px;
            }
        """)
        self.status.setMinimumHeight(30)
        lay.addWidget(self.status)

        # Login button - LARGER SIZE WITH VISIBLE TEXT
        btn = QPushButton("Sign In")
        btn.setMinimumHeight(64)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                padding: 20px 40px;
                font-size: 24px;
                font-weight: 800;
                margin-top: 16px;
                background: #06b6d4;
                border: none;
                border-radius: 14px;
                color: #ffffff;
                letter-spacing: 1.5px;
                text-transform: uppercase;
            }
            QPushButton:hover {
                background: #22d3ee;
                transform: scale(1.02);
            }
            QPushButton:pressed {
                background: #0891b2;
                padding: 21px 40px 19px 40px;
            }
        """)
        btn.clicked.connect(self.do_login)
        lay.addWidget(btn)

        self.setLayout(lay)

    def do_login(self):
        u = self.user.text().strip()
        p = self.pwd.text().strip()
        if not u or not p:
            self.status.setText("⚠ Please enter username & password")
            return
        try:
            login(u, p)
            self.accept()
        except Exception as e:
            self.status.setText(f"⚠ {str(e)}")


class Dashboard(QWidget):
  
    def download_report_file(self):
      try:
          self.set_status("📊 Generating report...", ok=True)
          save_path = os.path.join(os.getcwd(), "report.pdf")
          download_report(save_path)
          self.set_status("✅ Report downloaded successfully", ok=True)
          webbrowser.open(save_path)
      except Exception as e:
          self.set_status(f"❌ Report failed: {e}", ok=False)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("CSV Analytics Dashboard")
        self.resize(1500, 900)

        self.file_path = None

        root = QHBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --------- Left Sidebar with Tabs ---------
        sidebar = QFrame()
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                          stop:0 #0d1218, stop:1 #0a0f14);
                border-right: 2px solid rgba(6, 182, 212, 0.2);
            }
        """)
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Logo/Title in sidebar
        logo_section = QFrame()
        logo_section.setStyleSheet("background: transparent; padding: 24px;")
        logo_layout = QVBoxLayout(logo_section)
        logo_layout.setContentsMargins(20, 24, 20, 24)
        
        logo_icon = QLabel("📊")
        logo_icon.setStyleSheet("font-size: 42px; background: transparent;")
        logo_icon.setAlignment(Qt.AlignCenter)
        
        logo_title = QLabel("CSV Analytics")
        logo_title.setStyleSheet("""
            font-size: 22px;
            font-weight: 900;
            color: #22d3ee;
            background: transparent;
            letter-spacing: -0.3px;
        """)
        logo_title.setAlignment(Qt.AlignCenter)
        
        logo_sub = QLabel("Data Insights")
        logo_sub.setStyleSheet("""
            font-size: 13px;
            color: #64748b;
            background: transparent;
            margin-top: 4px;
        """)
        logo_sub.setAlignment(Qt.AlignCenter)
        
        logo_layout.addWidget(logo_icon)
        logo_layout.addWidget(logo_title)
        logo_layout.addWidget(logo_sub)
        
        sidebar_layout.addWidget(logo_section)

        # Vertical tabs
        self.tab_buttons = []
        tabs_container = QFrame()
        tabs_container.setStyleSheet("background: transparent;")
        tabs_layout = QVBoxLayout(tabs_container)
        tabs_layout.setContentsMargins(12, 12, 12, 12)
        tabs_layout.setSpacing(8)

        tab_data = [
            ("🏠", "Home", 0),
            ("📊", "Analytics", 1),
            ("📋", "History", 2)
        ]

        for icon, text, index in tab_data:
            btn = QPushButton(f"{icon}  {text}")
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    padding: 18px 24px;
                    border-radius: 12px;
                    background: transparent;
                    color: #94a3b8;
                    font-size: 16px;
                    font-weight: 600;
                    border: none;
                    border-left: 3px solid transparent;
                }
                QPushButton:hover {
                    background: rgba(6, 182, 212, 0.12);
                    color: #e0f2fe;
                    border-left: 3px solid rgba(6, 182, 212, 0.5);
                }
                QPushButton:checked {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                              stop:0 rgba(6, 182, 212, 0.25),
                                              stop:1 rgba(20, 184, 166, 0.15));
                    color: #22d3ee;
                    border-left: 4px solid #22d3ee;
                    font-weight: 700;
                }
            """)
            btn.clicked.connect(lambda checked, i=index: self.switch_tab(i))
            tabs_layout.addWidget(btn)
            self.tab_buttons.append(btn)

        tabs_layout.addStretch()
        sidebar_layout.addWidget(tabs_container)

        # --------- Main Content Area ---------
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(32, 28, 32, 28)
        content_layout.setSpacing(24)

        # Header
        header = QHBoxLayout()
        header.setSpacing(16)

        title_wrap = QVBoxLayout()
        title_wrap.setSpacing(6)

        self.title = QLabel("Dashboard Overview")
        self.title.setStyleSheet("""
            font-size: 28px;
            font-weight: 900;
            color: #e0f2fe;
            letter-spacing: -0.5px;
        """)

        self.sub = QLabel("Monitor your data in real-time")
        self.sub.setObjectName("Muted")

        title_wrap.addWidget(self.title)
        title_wrap.addWidget(self.sub)
        header.addLayout(title_wrap, 1)

        self.choose_btn = QPushButton("📁 Choose CSV")
        self.choose_btn.setObjectName("Secondary")
        self.choose_btn.setMinimumWidth(140)
        header.addWidget(self.choose_btn)

        self.upload_btn = QPushButton("⬆ Upload")
        self.upload_btn.setMinimumWidth(120)
        header.addWidget(self.upload_btn)

        self.report_btn = QPushButton("📥 Report")
        self.report_btn.setMinimumWidth(120)
        self.report_btn.clicked.connect(self.download_report_file)
        header.addWidget(self.report_btn)

        content_layout.addLayout(header)

        # Status
        self.status = QLabel("")
        self.status.setVisible(False)
        content_layout.addWidget(self.status)

        # --------- Stacked Widget for Tab Content ---------
        self.stacked = QStackedWidget()

        # HOME TAB
        home_widget = QWidget()
        home_layout = QVBoxLayout(home_widget)
        home_layout.setContentsMargins(0, 0, 0, 0)
        home_layout.setSpacing(24)

        # Latest Summary card (KPIs)
        self.latest_card = Card()
        latest_layout = QVBoxLayout(self.latest_card)
        latest_layout.setContentsMargins(28, 24, 28, 24)
        latest_layout.setSpacing(20)

        latest_header = QHBoxLayout()
        self.latest_title = QLabel("📊 Latest Summary")
        self.latest_title.setStyleSheet("""
            font-weight: 700; 
            font-size: 18px;
            color: #22d3ee;
        """)

        self.latest_file = QLabel("No uploads yet")
        self.latest_file.setObjectName("Muted")

        latest_header.addWidget(self.latest_title)
        latest_header.addStretch()
        latest_header.addWidget(self.latest_file)
        latest_layout.addLayout(latest_header)

        # KPI GRID (2x2)
        self.kpi_grid = QGridLayout()
        self.kpi_grid.setContentsMargins(0, 12, 0, 0)
        self.kpi_grid.setHorizontalSpacing(24)
        self.kpi_grid.setVerticalSpacing(24)

        self.kpi_total = self.make_kpi("Total Equipment", "-", "📦", "#22d3ee")
        self.kpi_flow = self.make_kpi("Avg Flowrate", "-", "💧", "#2dd4bf")
        self.kpi_pressure = self.make_kpi("Avg Pressure", "-", "⚡", "#34d399")
        self.kpi_temp = self.make_kpi("Avg Temperature", "-", "🌡️", "#c4b5fd")

        self.kpi_grid.addWidget(self.kpi_total, 0, 0)
        self.kpi_grid.addWidget(self.kpi_flow, 0, 1)
        self.kpi_grid.addWidget(self.kpi_pressure, 1, 0)
        self.kpi_grid.addWidget(self.kpi_temp, 1, 1)

        latest_layout.addLayout(self.kpi_grid, 1)
        home_layout.addWidget(self.latest_card)

        # ANALYTICS TAB
        analytics_widget = QWidget()
        analytics_layout = QVBoxLayout(analytics_widget)
        analytics_layout.setContentsMargins(0, 0, 0, 0)
        analytics_layout.setSpacing(28)

        # Mini stats row at top
        mini_stats_layout = QHBoxLayout()
        mini_stats_layout.setSpacing(20)
        
        # Create mini stat cards
        self.mini_stat1 = self.make_mini_stat("📈", "Total Uploads", "0", "#22d3ee")
        self.mini_stat2 = self.make_mini_stat("⚙️", "Equipment Types", "0", "#2dd4bf")
        self.mini_stat3 = self.make_mini_stat("🔄", "Latest Upload", "N/A", "#34d399")
        
        mini_stats_layout.addWidget(self.mini_stat1)
        mini_stats_layout.addWidget(self.mini_stat2)
        mini_stats_layout.addWidget(self.mini_stat3)
        
        analytics_layout.addLayout(mini_stats_layout)

        # Charts in grid (now with better spacing and design)
        charts_grid = QGridLayout()
        charts_grid.setSpacing(28)

        # Doughnut chart card - Enhanced design
        self.bar_card = Card()
        bar_layout = QVBoxLayout(self.bar_card)
        bar_layout.setContentsMargins(32, 28, 32, 28)
        bar_layout.setSpacing(20)

        # Header with icon
        bar_header = QHBoxLayout()
        bar_icon = QLabel("📊")
        bar_icon.setStyleSheet("""
            QLabel {
                font-size: 32px;
            }
        """)
        
        bar_title = QLabel("Equipment Distribution")
        bar_title.setStyleSheet("""
            QLabel {
                font-weight: 700; 
                font-size: 20px;
                color: #e0f2fe;
            }
        """)
        
        bar_header.addWidget(bar_icon)
        bar_header.addWidget(bar_title)
        bar_header.addStretch()
        bar_layout.addLayout(bar_header)
        
        # Subtitle
        bar_subtitle = QLabel("Breakdown by equipment type")
        bar_subtitle.setStyleSheet("""
            QLabel {
                color: #94a3b8;
                font-size: 13px;
                margin-bottom: 8px;
            }
        """)
        bar_layout.addWidget(bar_subtitle)

        self.bar_canvas = MplCanvas()
        bar_layout.addWidget(self.bar_canvas, 1)

        # Line chart card - Enhanced design
        self.line_card = Card()
        line_layout = QVBoxLayout(self.line_card)
        line_layout.setContentsMargins(32, 28, 32, 28)
        line_layout.setSpacing(20)

        # Header with icon
        line_header = QHBoxLayout()
        line_icon = QLabel("📈")
        line_icon.setStyleSheet("""
            QLabel {
                font-size: 32px;
            }
        """)
        
        line_title = QLabel("Performance Trends")
        line_title.setStyleSheet("""
            QLabel {
                font-weight: 700; 
                font-size: 20px;
                color: #e0f2fe;
            }
        """)
        
        line_header.addWidget(line_icon)
        line_header.addWidget(line_title)
        line_header.addStretch()
        line_layout.addLayout(line_header)
        
        # Subtitle
        line_subtitle = QLabel("Average metrics over time")
        line_subtitle.setStyleSheet("""
            QLabel {
                color: #94a3b8;
                font-size: 13px;
                margin-bottom: 8px;
            }
        """)
        line_layout.addWidget(line_subtitle)

        self.line_canvas = MplCanvas()
        line_layout.addWidget(self.line_canvas, 1)

        charts_grid.addWidget(self.bar_card, 0, 0)
        charts_grid.addWidget(self.line_card, 0, 1)
        analytics_layout.addLayout(charts_grid)

        # HISTORY TAB
        history_widget = QWidget()
        history_layout = QVBoxLayout(history_widget)
        history_layout.setContentsMargins(0, 0, 0, 0)
        history_layout.setSpacing(24)

        self.history_card = Card()
        history_card_layout = QVBoxLayout(self.history_card)
        history_card_layout.setContentsMargins(32, 28, 32, 28)
        history_card_layout.setSpacing(24)

        # Header with icon and info
        history_header = QHBoxLayout()
        history_icon = QLabel("📜")
        history_icon.setStyleSheet("""
            QLabel {
                font-size: 32px;
            }
        """)
        
        htitle = QLabel("Upload History")
        htitle.setStyleSheet("""
            QLabel {
                font-weight: 700; 
                font-size: 20px;
                color: #e0f2fe;
            }
        """)
        
        history_header.addWidget(history_icon)
        history_header.addWidget(htitle)
        history_header.addStretch()
        
        # Add a count badge
        self.history_count = QLabel("0 uploads")
        self.history_count.setStyleSheet("""
            QLabel {
                background: rgba(6, 182, 212, 0.15);
                color: #22d3ee;
                padding: 6px 14px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: 600;
                border: 1px solid rgba(6, 182, 212, 0.3);
            }
        """)
        history_header.addWidget(self.history_count)
        
        history_card_layout.addLayout(history_header)
        
        # Subtitle
        history_subtitle = QLabel("Complete record of all CSV uploads")
        history_subtitle.setStyleSheet("""
            QLabel {
                color: #94a3b8;
                font-size: 13px;
                margin-bottom: 4px;
            }
        """)
        history_card_layout.addWidget(history_subtitle)
        
        # Statistics bar
        stats_bar = QHBoxLayout()
        stats_bar.setSpacing(16)
        stats_bar.setContentsMargins(0, 12, 0, 12)
        
        # Stat items
        stat_items = [
            ("📊", "Total Files", "0", "#22d3ee"),
            ("📈", "Avg Equipment", "0", "#2dd4bf"),
            ("💧", "Avg Flow", "0", "#34d399"),
        ]
        
        for icon, label, val, color in stat_items:
            stat_widget = QFrame()
            stat_widget.setStyleSheet(f"""
                QFrame {{
                    background: rgba(20, 33, 43, 0.4);
                    border-radius: 10px;
                    padding: 12px 16px;
                    border: 1px solid rgba(30, 48, 60, 0.4);
                }}
            """)
            
            stat_layout = QHBoxLayout(stat_widget)
            stat_layout.setContentsMargins(8, 8, 8, 8)
            stat_layout.setSpacing(10)
            
            icon_lbl = QLabel(icon)
            icon_lbl.setStyleSheet(f"""
                QLabel {{
                    font-size: 24px;
                    color: {color};
                }}
            """)
            
            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)
            
            val_lbl = QLabel(val)
            val_lbl.setObjectName(f"stat_{label.replace(' ', '_')}")
            val_lbl.setStyleSheet(f"""
                QLabel {{
                    font-weight: 700;
                    font-size: 18px;
                    color: {color};
                }}
            """)
            
            label_lbl = QLabel(label)
            label_lbl.setStyleSheet("""
                QLabel {
                    font-size: 11px;
                    color: #94a3b8;
                    font-weight: 500;
                }
            """)
            
            text_layout.addWidget(val_lbl)
            text_layout.addWidget(label_lbl)
            
            stat_layout.addWidget(icon_lbl)
            stat_layout.addLayout(text_layout)
            
            stats_bar.addWidget(stat_widget)
            
            # Store reference to update later
            if "Total" in label:
                self.hist_total_files = val_lbl
            elif "Equipment" in label:
                self.hist_avg_equipment = val_lbl
            elif "Flow" in label:
                self.hist_avg_flow = val_lbl
        
        stats_bar.addStretch()
        history_card_layout.addLayout(stats_bar)

        # Enhanced table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Filename", "Uploaded At", "Total Equipment", "Avg Flowrate"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                alternate-background-color: rgba(13, 18, 24, 0.4);
                border: none;
            }
            QTableWidget::item {
                padding: 16px 12px;
                border-bottom: 1px solid rgba(30, 48, 60, 0.2);
            }
            QTableWidget::item:selected {
                background: rgba(6, 182, 212, 0.2);
                color: #e0f2fe;
            }
        """)
        self.table.verticalHeader().setDefaultSectionSize(60)
        self.table.verticalHeader().setVisible(False)
        self.table.setCornerButtonEnabled(False)
        self.table.setShowGrid(False)

        history_card_layout.addWidget(self.table)
        history_layout.addWidget(self.history_card)

        # Add all tabs to stacked widget
        self.stacked.addWidget(home_widget)
        self.stacked.addWidget(analytics_widget)
        self.stacked.addWidget(history_widget)

        content_layout.addWidget(self.stacked, 1)

        # Add sidebar and content to root
        root.addWidget(sidebar)
        root.addWidget(content_area, 1)

        self.setLayout(root)

        # Hooks
        self.choose_btn.clicked.connect(self.pick_file)
        self.upload_btn.clicked.connect(self.do_upload)

        # Set initial tab
        self.tab_buttons[0].setChecked(True)
        self.switch_tab(0)

        self.load_data()

    def switch_tab(self, index):
        """Switch between tabs"""
        for i, btn in enumerate(self.tab_buttons):
            btn.setChecked(i == index)
        
        self.stacked.setCurrentIndex(index)
        
        # Update title based on tab
        titles = ["Dashboard Overview", "Analytics & Insights", "Upload History"]
        subtitles = ["Monitor your data in real-time", "Visualize equipment distribution and trends", "View all uploaded CSV files"]
        
        self.title.setText(titles[index])
        self.sub.setText(subtitles[index])

    def make_kpi(self, label, value, icon, accent_color):
        """Create a modern card-style KPI display with icon"""
        box = QFrame()
        box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        box.setMinimumHeight(140)

        box.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 rgba(20, 33, 43, 0.7),
                                            stop:1 rgba(13, 18, 24, 0.5));
                border-radius: 16px;
                border: 1.5px solid rgba(30, 48, 60, 0.6);
            }}
        """)

        lay = QVBoxLayout(box)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(8)

        # Icon and label row
        top_row = QHBoxLayout()
        top_row.setSpacing(10)
        
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"""
            font-size: 28px;
            background: transparent;
            color: {accent_color};
        """)
        
        title = QLabel(label)
        title.setStyleSheet(f"""
            font-weight: 600; 
            color: #94a3b8; 
            font-size: 13px;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            background: transparent;
        """)
        
        top_row.addWidget(icon_lbl)
        top_row.addWidget(title)
        top_row.addStretch()
        
        lay.addLayout(top_row)

        # Value with accent color
        value_lbl = QLabel(value)
        value_lbl.setAlignment(Qt.AlignLeft)
        value_lbl.setStyleSheet(f"""
            font-weight: 900; 
            font-size: 42px; 
            color: {accent_color};
            background: transparent;
            margin-top: 8px;
        """)

        lay.addWidget(value_lbl)
        lay.addStretch()

        box._value_label = value_lbl
        return box

    def make_mini_stat(self, icon, label, value, color):
        """Create a compact mini stat card for Analytics tab"""
        box = QFrame()
        box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        box.setMinimumHeight(100)
        
        box.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 rgba(20, 33, 43, 0.6),
                                            stop:1 rgba(13, 18, 24, 0.4));
                border-radius: 14px;
                border: 1.5px solid rgba(30, 48, 60, 0.5);
            }}
        """)
        
        lay = QVBoxLayout(box)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(6)
        
        # Icon
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"""
            QLabel {{
                font-size: 32px;
                color: {color};
            }}
        """)
        lay.addWidget(icon_lbl)
        
        # Value
        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(f"""
            QLabel {{
                font-weight: 800;
                font-size: 24px;
                color: {color};
            }}
        """)
        lay.addWidget(value_lbl)
        
        # Label
        label_lbl = QLabel(label)
        label_lbl.setStyleSheet("""
            QLabel {
                font-weight: 500;
                font-size: 12px;
                color: #94a3b8;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
        """)
        lay.addWidget(label_lbl)
        
        box._value_label = value_lbl
        return box

    def set_status(self, text, ok=True):
        self.status.setText(text)
        self.status.setObjectName("StatusOk" if ok else "StatusErr")
        self.status.setVisible(True)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

    def pick_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select CSV", "", "CSV Files (*.csv)")
        if path:
            self.file_path = path
            filename = path.split('\\')[-1] if '\\' in path else path.split('/')[-1]
            self.set_status(f"✅ Selected: {filename}", ok=True)

    def do_upload(self):
        if not self.file_path:
            QMessageBox.warning(self, "Missing file", "Please choose a CSV file first.")
            return

        try:
            self.choose_btn.setDisabled(True)
            self.upload_btn.setDisabled(True)
            self.upload_btn.setText("⏳ Uploading...")
            self.set_status("⏳ Uploading...", ok=True)

            upload_csv(self.file_path)
            self.file_path = None

            self.set_status("✅ Uploaded successfully", ok=True)
            self.load_data()

        except Exception as e:
            self.set_status(f"❌ Upload failed: {e}", ok=False)

        finally:
            self.upload_btn.setText("⬆ Upload")
            self.choose_btn.setDisabled(False)
            self.upload_btn.setDisabled(False)

    def load_data(self):
        try:
            data = get_history()

            if not data:
                self.latest_file.setText("No uploads yet")
                self.kpi_total._value_label.setText("-")
                self.kpi_flow._value_label.setText("-")
                self.kpi_pressure._value_label.setText("-")
                self.kpi_temp._value_label.setText("-")
                self.table.setRowCount(0)
                self.history_count.setText("0 uploads")
                # Analytics mini stats
                self.mini_stat1._value_label.setText("0")
                self.mini_stat2._value_label.setText("0")
                self.mini_stat3._value_label.setText("N/A")
                # History stats bar
                self.hist_total_files.setText("0")
                self.hist_avg_equipment.setText("0")
                self.hist_avg_flow.setText("0")
                self.bar_canvas.clear("Equipment Distribution")
                self.line_canvas.clear("Averages Trend (Last 5)")
                return

            latest = data[0]
            s = latest.get("summary", {}) or {}

            self.latest_file.setText(latest.get("filename", ""))
            self.kpi_total._value_label.setText(safe(s.get("total_equipment")))
            self.kpi_flow._value_label.setText(safe(s.get("avg_flowrate")))
            self.kpi_pressure._value_label.setText(safe(s.get("avg_pressure")))
            self.kpi_temp._value_label.setText(safe(s.get("avg_temperature")))

            # Update history count badge
            upload_count = len(data)
            self.history_count.setText(f"{upload_count} upload{'s' if upload_count != 1 else ''}")
            
            # Update Analytics mini stats
            self.mini_stat1._value_label.setText(str(upload_count))
            dist = s.get("type_distribution", {}) or {}
            self.mini_stat2._value_label.setText(str(len(dist)))
            self.mini_stat3._value_label.setText(latest.get("filename", "N/A")[:15] + "..." if len(latest.get("filename", "")) > 15 else latest.get("filename", "N/A"))
            
            # Update History stats bar
            self.hist_total_files.setText(str(upload_count))
            # Calculate average equipment across all uploads
            total_equipment = sum(item.get("summary", {}).get("total_equipment", 0) for item in data if item.get("summary", {}).get("total_equipment"))
            avg_equipment = total_equipment / upload_count if upload_count > 0 else 0
            self.hist_avg_equipment.setText(f"{avg_equipment:.1f}")
            # Calculate average flow across all uploads
            total_flow = sum(item.get("summary", {}).get("avg_flowrate", 0) for item in data if item.get("summary", {}).get("avg_flowrate"))
            avg_flow = total_flow / upload_count if upload_count > 0 else 0
            self.hist_avg_flow.setText(f"{avg_flow:.2f}")

            self.table.setRowCount(len(data))
            for r, item in enumerate(data):
                summ = item.get("summary", {}) or {}
                self.table.setItem(r, 0, QTableWidgetItem(str(item.get("filename", ""))))
                self.table.setItem(r, 1, QTableWidgetItem(str(item.get("uploaded_at", ""))))
                self.table.setItem(r, 2, QTableWidgetItem(str(summ.get("total_equipment", "-"))))
                self.table.setItem(r, 3, QTableWidgetItem(str(summ.get("avg_flowrate", "-"))))

            # Use doughnut chart instead of bar chart
            self.bar_canvas.doughnut(list(dist.keys()), list(dist.values()), title="Equipment Distribution")

            ordered = list(reversed(data))
            xlabels = [f"#{i+1}" for i in range(len(ordered))]
            flow = [it.get("summary", {}).get("avg_flowrate") for it in ordered]
            pressure = [it.get("summary", {}).get("avg_pressure") for it in ordered]
            temp = [it.get("summary", {}).get("avg_temperature") for it in ordered]

            self.line_canvas.lines(
                xlabels,
                {"Flow": flow, "Pressure": pressure, "Temp": temp},
                title="Averages Trend"
            )

        except Exception as e:
            self.set_status(f"❌ Failed to load history: {e}", ok=False)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(qss())

    dlg = LoginDialog()
    if dlg.exec_() != QDialog.Accepted:
        sys.exit(0)

    w = Dashboard()
    w.show()
    sys.exit(app.exec_())