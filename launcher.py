"""
www.ddot - Ultimate Program Launcher
Professional Edition - Clean & Modern
Version 3.0.0
"""
import sys
import os
import json
import threading
import requests
from datetime import datetime
from pathlib import Path

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QLineEdit,
                             QFrame, QScrollArea, QProgressBar, QMessageBox,
                             QCheckBox, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor, QLinearGradient, QBrush, QPalette


# ============================================================
# CONFIGURATION
# ============================================================
CONFIG_URL = "https://raw.githubusercontent.com/YOUR_USERNAME/www-ddot/main/server_config.json"
VERSION = "3.0.0"
APP_DIR = Path(__file__).parent
CONFIG_FILE = APP_DIR / "ddot_user.json"
PROGRAMS_DIR = APP_DIR / "programs"


# ============================================================
# PROFESSIONAL THEME
# ============================================================
class Theme:
    # Background Colors
    BG_PRIMARY = "#0a0e14"
    BG_SECONDARY = "#151b26"
    BG_TERTIARY = "#1f2937"
    BG_CARD_START = "#1a1f2e"
    BG_CARD_END = "#0f1419"
    
    # Accent Colors
    ACCENT = "#3b82f6"
    ACCENT_LIGHT = "#60a5fa"
    ACCENT_DARK = "#1e40af"
    
    # Status Colors
    SUCCESS = "#10b981"
    SUCCESS_LIGHT = "#34d399"
    WARNING = "#f59e0b"
    DANGER = "#ef4444"
    INFO = "#06b6d4"
    
    # Text Colors
    TEXT_PRIMARY = "#f1f5f9"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"
    
    # Borders
    BORDER_COLOR = "rgba(59, 130, 246, 0.3)"
    BORDER_HOVER = "rgba(59, 130, 246, 0.6)"


# ============================================================
# MODERN WIDGETS
# ============================================================
class GradientButton(QPushButton):
    """Professional Button with Gradient"""
    def __init__(self, text, color=Theme.ACCENT, parent=None):
        super().__init__(text, parent)
        self.color = color
        self.setCursor(Qt.PointingHandCursor)
        self.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.setFixedHeight(48)
        self.apply_style()
        self.setup_shadow()
    
    def apply_style(self):
        gradient = f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {self.color}, stop:1 {Theme.ACCENT_DARK});
        """
        self.setStyleSheet(f"""
            QPushButton {{
                {gradient}
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.ACCENT_LIGHT}, stop:1 {self.color});
            }}
            QPushButton:pressed {{
                background: {Theme.ACCENT_DARK};
            }}
            QPushButton:disabled {{
                background: {Theme.BG_TERTIARY};
                color: {Theme.TEXT_MUTED};
            }}
        """)
    
    def setup_shadow(self):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 100))
        self.setGraphicsEffect(shadow)


class ModernCard(QFrame):
    """Professional Card with Glass Effect"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(130)
        self.apply_style()
        self.setup_shadow()
    
    def apply_style(self):
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {Theme.BG_CARD_START}, stop:1 {Theme.BG_CARD_END});
                border: 1px solid {Theme.BORDER_COLOR};
                border-radius: 15px;
            }}
            QFrame:hover {{
                border: 1px solid {Theme.BORDER_HOVER};
            }}
        """)
    
    def setup_shadow(self):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)


class GradientLabel(QLabel):
    """Label with Gradient Text"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.setStyleSheet(f"""
            QLabel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.ACCENT}, stop:1 {Theme.INFO});
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                color: transparent;
            }}
        """)


# ============================================================
# USER MANAGER
# ============================================================
class UserManager:
    def __init__(self):
        self.user_key = None
        self.username = None
        self.is_admin = False
        self.remember_me = False
        self.load()
    
    def load(self):
        try:
            if CONFIG_FILE.exists():
                data = json.loads(CONFIG_FILE.read_text(encoding='utf-8'))
                self.user_key = data.get('user_key', '')
                self.username = data.get('username', '')
                self.is_admin = data.get('is_admin', False)
                self.remember_me = data.get('remember_me', False)
        except:
            pass
    
    def save(self):
        try:
            data = {
                'user_key': self.user_key,
                'username': self.username,
                'is_admin': self.is_admin,
                'remember_me': self.remember_me
            }
            CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding='utf-8')
        except:
            pass
    
    def logout(self):
        self.user_key = None
        self.username = None
        self.is_admin = False
        if CONFIG_FILE.exists():
            CONFIG_FILE.unlink()


# ============================================================
# SERVER MANAGER
# ============================================================
class ServerManager:
    def __init__(self):
        self.config = None
        self.programs = []
        self.valid_keys = []
        self.last_sync = None
    
    def fetch_config(self):
        try:
            timestamp = int(datetime.now().timestamp())
            url = f"{CONFIG_URL}?t={timestamp}"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                self.config = resp.json()
                self.programs = self.config.get('programs', [])
                self.valid_keys = self.config.get('valid_keys', [])
                self.last_sync = datetime.now()
                return True, ""
            return False, f"Server error: {resp.status_code}"
        except Exception as e:
            return False, str(e)


# ============================================================
# LOGIN SCREEN
# ============================================================
class LoginScreen(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("www.ddot - Login")
        self.setFixedSize(600, 700)
        self.user_manager = UserManager()
        self.server = ServerManager()
        self.success = False
        self.init_ui()
        
        if self.user_manager.user_key and self.user_manager.remember_me:
            self.key_input.setText(self.user_manager.user_key)
            QTimer.singleShot(500, self.do_login)
    
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(20)
        
        # Logo Section
        logo_container = QWidget()
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setAlignment(Qt.AlignCenter)
        
        logo = QLabel("www.ddot")
        logo.setFont(QFont("Segoe UI", 48, QFont.Bold))
        logo.setStyleSheet(f"""
            QLabel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.ACCENT}, stop:1 {Theme.INFO});
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                color: transparent;
            }}
        """)
        logo_layout.addWidget(logo)
        
        subtitle = QLabel("Ultimate Program Launcher")
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
        subtitle.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(subtitle)
        
        layout.addWidget(logo_container)
        layout.addSpacing(20)
        
        # Status Indicator
        self.status = QLabel("Connecting to server...")
        self.status.setFont(QFont("Segoe UI", 11))
        self.status.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)
        
        layout.addSpacing(30)
        
        # Input Card
        input_card = QFrame()
        input_card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {Theme.BG_CARD_START}, stop:1 {Theme.BG_CARD_END});
                border: 1px solid {Theme.BORDER_COLOR};
                border-radius: 15px;
                padding: 30px;
            }}
        """)
        input_layout = QVBoxLayout(input_card)
        input_layout.setSpacing(15)
        
        # Key Label
        key_label = QLabel("User Key")
        key_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        key_label.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        input_layout.addWidget(key_label)
        
        # Key Input
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("DDOT-XXXX-XXXX-XXXX")
        self.key_input.setFixedHeight(50)
        self.key_input.setFont(QFont("Consolas", 12))
        self.key_input.setStyleSheet(f"""
            QLineEdit {{
                background: {Theme.BG_TERTIARY};
                border: 2px solid {Theme.BG_TERTIARY};
                border-radius: 10px;
                padding: 15px;
                color: {Theme.TEXT_PRIMARY};
            }}
            QLineEdit:focus {{
                border: 2px solid {Theme.ACCENT};
            }}
        """)
        input_layout.addWidget(self.key_input)
        
        # Remember Me
        self.remember_cb = QCheckBox("Remember me")
        self.remember_cb.setChecked(self.user_manager.remember_me)
        self.remember_cb.setStyleSheet(f"""
            QCheckBox {{
                color: {Theme.TEXT_SECONDARY};
                spacing: 10px;
                font-size: 12px;
            }}
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 5px;
                border: 2px solid {Theme.ACCENT};
            }}
            QCheckBox::indicator:checked {{
                background-color: {Theme.ACCENT};
            }}
        """)
        input_layout.addWidget(self.remember_cb)
        
        layout.addWidget(input_card)
        
        # Error Label
        self.error = QLabel("")
        self.error.setFont(QFont("Segoe UI", 10))
        self.error.setStyleSheet(f"color: {Theme.DANGER};")
        self.error.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error)
        
        # Login Button
        self.login_btn = GradientButton("LOGIN", Theme.ACCENT)
        self.login_btn.setFixedHeight(55)
        self.login_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.login_btn.clicked.connect(self.do_login)
        layout.addWidget(self.login_btn)
        
        # Footer
        footer = QLabel(f"Version {VERSION} - Secure & Fast")
        footer.setFont(QFont("Segoe UI", 9))
        footer.setStyleSheet(f"color: {Theme.TEXT_MUTED};")
        footer.setAlignment(Qt.AlignCenter)
        layout.addWidget(footer)
        
        # Fetch config
        threading.Thread(target=self.fetch_config, daemon=True).start()
    
    def fetch_config(self):
        ok, msg = self.server.fetch_config()
        if ok:
            QTimer.singleShot(0, lambda: self.status.setText(
                f"Connected - {len(self.server.programs)} programs available"))
            QTimer.singleShot(0, lambda: self.status.setStyleSheet(
                f"color: {Theme.SUCCESS};"))
        else:
            QTimer.singleShot(0, lambda: self.status.setText(msg))
            QTimer.singleShot(0, lambda: self.status.setStyleSheet(
                f"color: {Theme.DANGER};"))
    
    def do_login(self):
        key = self.key_input.text().strip()
        if not key:
            self.error.setText("Please enter your user key")
            return
        
        self.login_btn.setEnabled(False)
        self.login_btn.setText("Verifying...")
        self.error.setText("")
        
        def verify():
            ok, msg = self.server.fetch_config()
            if not ok:
                QTimer.singleShot(0, lambda: self.login_failed(msg))
                return
            
            if key not in self.server.valid_keys:
                QTimer.singleShot(0, lambda: self.login_failed("Invalid user key"))
                return
            
            self.user_manager.user_key = key
            self.user_manager.username = f"User_{key[-6:]}"
            self.user_manager.is_admin = key.startswith("ADMIN-")
            self.user_manager.remember_me = self.remember_cb.isChecked()
            self.user_manager.save()
            
            QTimer.singleShot(0, self.login_success)
        
        threading.Thread(target=verify, daemon=True).start()
    
    def login_failed(self, msg):
        self.error.setText(msg)
        self.login_btn.setEnabled(True)
        self.login_btn.setText("LOGIN")
    
    def login_success(self):
        self.success = True
        self.close()


# ============================================================
# MAIN LAUNCHER
# ============================================================
class MainLauncher(QMainWindow):
    def __init__(self, user_manager, server):
        super().__init__()
        self.user = user_manager
        self.server = server
        self.setWindowTitle(f"www.ddot - {user_manager.username}")
        self.resize(1100, 750)
        self.init_ui()
        self.refresh_programs()
        
        # Auto-refresh
        self.timer = QTimer()
        self.timer.timeout.connect(self.auto_refresh)
        self.timer.start(15000)
    
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Modern Header
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.BG_SECONDARY}, stop:1 {Theme.BG_PRIMARY});
                border-bottom: 1px solid {Theme.BORDER_COLOR};
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 0, 30, 0)
        
        # Logo
        logo = QLabel("www.ddot")
        logo.setFont(QFont("Segoe UI", 28, QFont.Bold))
        logo.setStyleSheet(f"""
            QLabel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.ACCENT}, stop:1 {Theme.INFO});
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                color: transparent;
            }}
        """)
        header_layout.addWidget(logo)
        
        # Admin Badge
        if self.user.is_admin:
            badge = QLabel("ADMIN")
            badge.setFont(QFont("Segoe UI", 10, QFont.Bold))
            badge.setStyleSheet(f"""
                QLabel {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {Theme.WARNING}, stop:1 {Theme.DANGER});
                    color: white;
                    padding: 8px 20px;
                    border-radius: 8px;
                }}
            """)
            header_layout.addWidget(badge)
        
        header_layout.addStretch()
        
        # User Info
        user_info = QLabel(self.user.username)
        user_info.setFont(QFont("Segoe UI", 12))
        user_info.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        header_layout.addWidget(user_info)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        refresh_btn = GradientButton("Refresh", Theme.INFO)
        refresh_btn.setFixedWidth(120)
        refresh_btn.clicked.connect(self.refresh_programs)
        btn_layout.addWidget(refresh_btn)
        
        logout_btn = QPushButton("Logout")
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.setFixedWidth(100)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {Theme.DANGER};
                border: 2px solid {Theme.DANGER};
                border-radius: 8px;
                padding: 8px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {Theme.DANGER};
                color: white;
            }}
        """)
        logout_btn.clicked.connect(self.do_logout)
        btn_layout.addWidget(logout_btn)
        
        header_layout.addLayout(btn_layout)
        layout.addWidget(header)
        
        # Status Bar
        self.status = QLabel("")
        self.status.setFont(QFont("Segoe UI", 10))
        self.status.setStyleSheet(f"""
            QLabel {{
                background: {Theme.BG_SECONDARY};
                color: {Theme.TEXT_SECONDARY};
                padding: 10px 30px;
                border-bottom: 1px solid {Theme.BORDER_COLOR};
            }}
        """)
        layout.addWidget(self.status)
        
        # Content Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet(f"""
            QScrollArea {{
                background: {Theme.BG_PRIMARY};
                border: none;
            }}
            QScrollBar:vertical {{
                background: {Theme.BG_SECONDARY};
                width: 12px;
                border-radius: 6px;
            }}
            QScrollBar::handle:vertical {{
                background: {Theme.ACCENT};
                border-radius: 6px;
                min-height: 20px;
            }}
        """)
        
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(30, 30, 30, 30)
        self.content_layout.setSpacing(20)
        self.scroll.setWidget(self.content)
        layout.addWidget(self.scroll)
    
    def auto_refresh(self):
        def worker():
            old_count = len(self.server.programs)
            ok, _ = self.server.fetch_config()
            if ok and len(self.server.programs) != old_count:
                QTimer.singleShot(0, self.render_programs)
                QTimer.singleShot(0, lambda: self.status.setText(
                    f"Auto-synced - {len(self.server.programs)} programs"))
        threading.Thread(target=worker, daemon=True).start()
    
    def refresh_programs(self):
        self.status.setText("Syncing with server...")
        def worker():
            ok, msg = self.server.fetch_config()
            if ok:
                QTimer.singleShot(0, self.render_programs)
                time_str = datetime.now().strftime("%H:%M:%S")
                QTimer.singleShot(0, lambda: self.status.setText(
                    f"Synced - {len(self.server.programs)} programs - Last update: {time_str}"))
            else:
                QTimer.singleShot(0, lambda: self.status.setText(msg))
        threading.Thread(target=worker, daemon=True).start()
    
    def render_programs(self):
        # Clear
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        if not self.server.programs:
            label = QLabel("No programs available")
            label.setFont(QFont("Segoe UI", 16))
            label.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
            label.setAlignment(Qt.AlignCenter)
            self.content_layout.addWidget(label)
            return
        
        # Group by category
        categories = {}
        for prog in self.server.programs:
            cat = prog.get('category', 'Other')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(prog)
        
        for cat, programs in categories.items():
            # Category Header
            cat_header = QLabel(cat)
            cat_header.setFont(QFont("Segoe UI", 18, QFont.Bold))
            cat_header.setStyleSheet(f"""
                QLabel {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {Theme.ACCENT}, stop:1 {Theme.INFO});
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    padding: 10px 0;
                }}
            """)
            self.content_layout.addWidget(cat_header)
            
            # Programs
            for prog in programs:
                self.create_program_card(prog)
    
    def create_program_card(self, prog):
        card = ModernCard()
        layout = QHBoxLayout(card)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(20)
        
        # Icon
        icon = QLabel(prog.get('icon', ''))
        icon.setFont(QFont("Segoe UI", 48))
        icon.setAlignment(Qt.AlignCenter)
        icon.setFixedWidth(80)
        layout.addWidget(icon)
        
        # Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)
        
        # Title Row
        title_row = QHBoxLayout()
        title_row.setSpacing(15)
        
        name = QLabel(prog.get('name', 'Unknown'))
        name.setFont(QFont("Segoe UI", 16, QFont.Bold))
        name.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        title_row.addWidget(name)
        
        version = QLabel(f"v{prog.get('version', '1.0')}")
        version.setFont(QFont("Segoe UI", 11))
        version.setStyleSheet(f"color: {Theme.ACCENT};")
        title_row.addWidget(version)
        
        size = QLabel(f"- {prog.get('size_mb', 0)} MB")
        size.setFont(QFont("Segoe UI", 11))
        size.setStyleSheet(f"color: {Theme.TEXT_MUTED};")
        title_row.addWidget(size)
        
        title_row.addStretch()
        info_layout.addLayout(title_row)
        
        # Description
        desc = QLabel(prog.get('description', ''))
        desc.setFont(QFont("Segoe UI", 11))
        desc.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
        desc.setWordWrap(True)
        info_layout.addWidget(desc)
        
        layout.addLayout(info_layout, stretch=1)
        
        # Install Button
        btn = GradientButton("Install", Theme.SUCCESS)
        btn.setFixedWidth(120)
        btn.clicked.connect(lambda: self.install_program(prog))
        layout.addWidget(btn)
        
        self.content_layout.addWidget(card)
    
    def install_program(self, prog):
        url = prog.get('download_url', '')
        if not url:
            QMessageBox.warning(self, "Error", "No download URL available")
            return
        
        name = prog.get('name', 'Program')
        version = prog.get('version', '1.0')
        
        reply = QMessageBox.question(self, "Confirm Installation",
            f"Install {name} v{version}?\n\n"
            f"Size: {prog.get('size_mb', 0)} MB",
            QMessageBox.Yes | QMessageBox.No)
        
        if reply != QMessageBox.Yes:
            return
        
        dialog = InstallDialog(self, prog)
        dialog.exec_()
    
    def do_logout(self):
        reply = QMessageBox.question(self, "Logout", 
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.user.logout()
            self.close()
            sys.exit(0)


# ============================================================
# INSTALL DIALOG
# ============================================================
class InstallDialog(QDialog):
    def __init__(self, parent, prog):
        super().__init__(parent)
        self.prog = prog
        self.setWindowTitle(f"Installing {prog.get('name', 'Program')}")
        self.setFixedSize(550, 300)
        self.init_ui()
        QTimer.singleShot(100, self.start_install)
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Title
        title = QLabel(f"Installing {self.prog.get('name', 'Program')}...")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        layout.addWidget(title)
        
        # Status
        self.status = QLabel("Preparing installation...")
        self.status.setFont(QFont("Segoe UI", 11))
        self.status.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
        layout.addWidget(self.status)
        
        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setFixedHeight(12)
        self.progress.setStyleSheet(f"""
            QProgressBar {{
                background: {Theme.BG_TERTIARY};
                border: none;
                border-radius: 6px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Theme.SUCCESS}, stop:1 {Theme.INFO});
                border-radius: 6px;
            }}
        """)
        layout.addWidget(self.progress)
        
        # Detail
        self.detail = QLabel("")
        self.detail.setFont(QFont("Consolas", 10))
        self.detail.setStyleSheet(f"color: {Theme.TEXT_MUTED};")
        self.detail.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.detail)
        
        # Close Button
        self.close_btn = QPushButton("Close")
        self.close_btn.setEnabled(False)
        self.close_btn.setFixedHeight(40)
        self.close_btn.setStyleSheet(f"""
            QPushButton {{
                background: {Theme.SUCCESS};
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {Theme.SUCCESS_LIGHT};
            }}
            QPushButton:disabled {{
                background: {Theme.BG_TERTIARY};
                color: {Theme.TEXT_MUTED};
            }}
        """)
        self.close_btn.clicked.connect(self.close)
        layout.addWidget(self.close_btn)
    
    def start_install(self):
        def worker():
            try:
                prog_id = self.prog.get('id', 'unknown')
                url = self.prog.get('download_url', '')
                version = self.prog.get('version', '1.0')
                name = self.prog.get('name', 'Program')
                
                # Create directory
                prog_dir = PROGRAMS_DIR / prog_id
                prog_dir.mkdir(parents=True, exist_ok=True)
                
                # Download
                filename = url.split('/')[-1]
                if not filename.endswith('.exe'):
                    filename = f"{prog_id}.exe"
                filepath = prog_dir / filename
                
                QTimer.singleShot(0, lambda: self.status.setText("Downloading..."))
                
                resp = requests.get(url, stream=True, timeout=60)
                total = int(resp.headers.get('content-length', 0))
                downloaded = 0
                
                with open(filepath, 'wb') as f:
                    for chunk in resp.iter_content(8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            if total > 0:
                                pct = int((downloaded / total) * 100)
                                QTimer.singleShot(0, lambda p=pct: self.progress.setValue(p))
                                mb = downloaded / 1048576
                                total_mb = total / 1048576
                                QTimer.singleShot(0, lambda d=mb, t=total_mb: 
                                    self.detail.setText(f"{d:.1f} MB / {t:.1f} MB"))
                
                # Save info
                info_file = prog_dir / "info.json"
                info_file.write_text(json.dumps({
                    'version': version,
                    'path': str(filepath),
                    'installed_at': datetime.now().isoformat()
                }, indent=2), encoding='utf-8')
                
                QTimer.singleShot(0, lambda: self.success(name, version))
                
            except Exception as e:
                QTimer.singleShot(0, lambda: self.fail(str(e)))
        
        threading.Thread(target=worker, daemon=True).start()
    
    def success(self, name, version):
        self.status.setText("Installation complete!")
        self.status.setStyleSheet(f"color: {Theme.SUCCESS};")
        self.progress.setValue(100)
        self.detail.setText(f"{name} v{version} is ready to use!")
        self.close_btn.setEnabled(True)
        self.parent().refresh_programs()
    
    def fail(self, msg):
        self.status.setText("Installation failed")
        self.status.setStyleSheet(f"color: {Theme.DANGER};")
        self.detail.setText(msg)
        self.close_btn.setEnabled(True)


# ============================================================
# MAIN ENTRY POINT
# ============================================================
def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Modern Palette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(Theme.BG_PRIMARY))
    palette.setColor(QPalette.WindowText, QColor(Theme.TEXT_PRIMARY))
    palette.setColor(QPalette.Base, QColor(Theme.BG_SECONDARY))
    palette.setColor(QPalette.Text, QColor(Theme.TEXT_PRIMARY))
    palette.setColor(QPalette.Button, QColor(Theme.BG_SECONDARY))
    palette.setColor(QPalette.ButtonText, QColor(Theme.TEXT_PRIMARY))
    app.setPalette(palette)
    
    # Login
    login = LoginScreen()
    login.show()
    app.exec_()
    
    if not login.success:
        sys.exit(0)
    
    # Main Launcher
    launcher = MainLauncher(login.user_manager, login.server)
    launcher.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()