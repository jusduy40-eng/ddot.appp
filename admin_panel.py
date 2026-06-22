"""
www.ddot - Admin Panel
"""
import sys
import json
import base64
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QTextEdit,
                             QTableWidget, QTableWidgetItem, QMessageBox,
                             QHeaderView, QDialog, QDialogButtonBox, QLineEdit)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

CONFIG_URL = "https://raw.githubusercontent.com/nerx999/www-ddot/main/server_config.json"
GITHUB_API = "https://api.github.com/repos/nerx999/www-ddot/contents/server_config.json"


class AdminPanel(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("www.ddot - Admin Panel")
        self.resize(1000, 700)
        self.token = None
        self.config = None
        self.config_sha = None
        self.init_ui()
    
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Title
        title = QLabel("🔧 www.ddot Admin Panel")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #3b82f6; padding: 10px;")
        layout.addWidget(title)
        
        # Token
        token_group = QLabel("GitHub Token:")
        layout.addWidget(token_group)
        
        token_layout = QHBoxLayout()
        self.token_input = QTextEdit()
        self.token_input.setPlaceholderText("ghp_xxxxxxxxxxxx")
        self.token_input.setMaximumHeight(40)
        token_layout.addWidget(self.token_input)
        
        save_btn = QPushButton("💾 Save")
        save_btn.setFixedWidth(100)
        save_btn.clicked.connect(self.save_token)
        token_layout.addWidget(save_btn)
        
        layout.addLayout(token_layout)
        
        # Tables
        tables_layout = QHBoxLayout()
        
        # Programs
        programs_group = QLabel("📦 Programs")
        programs_group.setFont(QFont("Segoe UI", 14, QFont.Bold))
        
        self.programs_table = QTableWidget()
        self.programs_table.setColumnCount(4)
        self.programs_table.setHorizontalHeaderLabels(["ID", "Name", "Version", "Actions"])
        self.programs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        add_prog_btn = QPushButton("➕ Add Program")
        add_prog_btn.setStyleSheet("background: #10b981; color: white; padding: 10px; border: none; border-radius: 5px;")
        add_prog_btn.clicked.connect(self.add_program)
        
        programs_widget = QWidget()
        programs_layout = QVBoxLayout(programs_widget)
        programs_layout.setContentsMargins(0, 0, 0, 0)
        programs_layout.addWidget(programs_group)
        programs_layout.addWidget(self.programs_table)
        programs_layout.addWidget(add_prog_btn)
        
        tables_layout.addWidget(programs_widget)
        
        # Users
        users_group = QLabel("👥 Users")
        users_group.setFont(QFont("Segoe UI", 14, QFont.Bold))
        
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(2)
        self.users_table.setHorizontalHeaderLabels(["Key", "Actions"])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        add_user_btn = QPushButton("➕ Add User")
        add_user_btn.setStyleSheet("background: #06b6d4; color: white; padding: 10px; border: none; border-radius: 5px;")
        add_user_btn.clicked.connect(self.add_user)
        
        users_widget = QWidget()
        users_layout = QVBoxLayout(users_widget)
        users_layout.setContentsMargins(0, 0, 0, 0)
        users_layout.addWidget(users_group)
        users_layout.addWidget(self.users_table)
        users_layout.addWidget(add_user_btn)
        
        tables_layout.addWidget(users_widget)
        
        layout.addLayout(tables_layout)
        
        # Refresh
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setStyleSheet("background: #f59e0b; color: white; padding: 10px; border: none; border-radius: 5px;")
        refresh_btn.clicked.connect(self.load_data)
        layout.addWidget(refresh_btn)
    
    def save_token(self):
        self.token = self.token_input.toPlainText().strip()
        if self.token:
            QMessageBox.information(self, "Success", "Token saved!")
            self.load_data()
    
    def get_headers(self):
        headers = {'Accept': 'application/vnd.github.v3+json'}
        if self.token:
            headers['Authorization'] = f'token {self.token}'
        return headers
    
    def load_data(self):
        if not self.token:
            QMessageBox.warning(self, "Error", "Enter token first!")
            return
        
        try:
            resp = requests.get(GITHUB_API, headers=self.get_headers())
            if resp.status_code == 200:
                data = resp.json()
                self.config_sha = data['sha']
                content = base64.b64decode(data['content']).decode('utf-8')
                self.config = json.loads(content)
                
                self.populate_programs()
                self.populate_users()
                QMessageBox.information(self, "Success", "Data loaded!")
            else:
                QMessageBox.critical(self, "Error", f"Failed: {resp.status_code}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def populate_programs(self):
        self.programs_table.setRowCount(0)
        for row, prog in enumerate(self.config.get('programs', [])):
            self.programs_table.insertRow(row)
            self.programs_table.setItem(row, 0, QTableWidgetItem(prog.get('id', '')))
            self.programs_table.setItem(row, 1, QTableWidgetItem(prog.get('name', '')))
            self.programs_table.setItem(row, 2, QTableWidgetItem(prog.get('version', '')))
            
            # Actions
            del_btn = QPushButton("🗑️")
            del_btn.clicked.connect(lambda checked, r=row: self.delete_program(r))
            self.programs_table.setCellWidget(row, 3, del_btn)
    
    def populate_users(self):
        self.users_table.setRowCount(0)
        for row, key in enumerate(self.config.get('valid_keys', [])):
            self.users_table.insertRow(row)
            self.users_table.setItem(row, 0, QTableWidgetItem(key))
            
            if not key.startswith("ADMIN-"):
                del_btn = QPushButton("🗑️")
                del_btn.clicked.connect(lambda checked, k=key: self.delete_user(k))
                self.users_table.setCellWidget(row, 1, del_btn)
    
    def save_config(self, msg):
        if not self.config or not self.token:
            return False
        
        content = json.dumps(self.config, indent=2).encode('utf-8')
        data = {
            'message': msg,
            'content': base64.b64encode(content).decode('utf-8'),
            'sha': self.config_sha,
            'branch': 'main'
        }
        
        resp = requests.put(GITHUB_API, headers=self.get_headers(), json=data)
        return resp.status_code in [200, 201]
    
    def add_program(self):
        dialog = ProgramDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            prog = dialog.get_data()
            if 'programs' not in self.config:
                self.config['programs'] = []
            self.config['programs'].append(prog)
            
            if self.save_config(f"Add program: {prog['name']}"):
                QMessageBox.information(self, "Success", "Program added!")
                self.load_data()
            else:
                QMessageBox.critical(self, "Error", "Failed to save")
    
    def delete_program(self, row):
        prog_id = self.programs_table.item(row, 0).text()
        self.config['programs'] = [p for p in self.config['programs'] if p.get('id') != prog_id]
        
        if self.save_config(f"Delete program: {prog_id}"):
            QMessageBox.information(self, "Success", "Program deleted!")
            self.load_data()
    
    def add_user(self):
        key, ok = QDialog.getText(self, "Add User", "Enter key:")
        if ok and key:
            if 'valid_keys' not in self.config:
                self.config['valid_keys'] = []
            self.config['valid_keys'].append(key)
            
            if self.save_config(f"Add user key: {key}"):
                QMessageBox.information(self, "Success", "User added!")
                self.load_data()
    
    def delete_user(self, key):
        self.config['valid_keys'].remove(key)
        if self.save_config(f"Delete user key: {key}"):
            QMessageBox.information(self, "Success", "User deleted!")
            self.load_data()


class ProgramDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Add Program")
        self.setFixedSize(500, 500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("ID (e.g., program_001)")
        layout.addWidget(QLabel("ID:"))
        layout.addWidget(self.id_input)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Name")
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_input)
        
        self.version_input = QLineEdit()
        self.version_input.setPlaceholderText("Version (e.g., 1.0.0)")
        layout.addWidget(QLabel("Version:"))
        layout.addWidget(self.version_input)
        
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(QLabel("Description:"))
        layout.addWidget(self.desc_input)
        
        self.url_input = QTextEdit()
        self.url_input.setMaximumHeight(60)
        layout.addWidget(QLabel("Download URL:"))
        layout.addWidget(self.url_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_data(self):
        return {
            'id': self.id_input.text(),
            'name': self.name_input.text(),
            'version': self.version_input.text(),
            'description': self.desc_input.toPlainText(),
            'download_url': self.url_input.toPlainText(),
            'size_mb': 10,
            'category': 'General',
            'icon': '📦'
        }


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AdminPanel()
    window.show()
    sys.exit(app.exec_())