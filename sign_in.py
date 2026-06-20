import sys
import sqlite3
from admin import AdminWindow
from manager import ManagerWindow
from staff import StaffWindow
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)
from PyQt6.QtCore import Qt

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "coffee_shop.db")

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Coffee Shop Login")
        self.setFixedSize(420, 500)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #4B2E2B;
                font-family: Arial;
            }

            QLabel {
                color: white;
            }

            QLabel#title {
                font-size: 24px;
                font-weight: 800;
                color: white;
            }

            QLabel#subtitle {
                font-size: 18px;
                color: #D9B08C;
            }

            QLineEdit {
                padding: 10px;
                padding-right: 40px;
                border-radius: 8px;
                background: white;
                color: black;
                font-size: 14px;
            }

            QPushButton {
                background-color: #C68B59;
                color: white;
                padding: 10px;
                border-radius: 8px;
            }

            QPushButton:hover {
                background-color: #A47148;
            }

            QPushButton#eyeBtn {
                background: transparent;
                border: none;
                color: black;
                font-size: 16px;
                padding: 0;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(50, 40, 50, 40)

        title = QLabel("Coffee Shop Management\nSystem")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)

        subtitle = QLabel("Sign in")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Enter username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.eye_btn = QPushButton("◎")
        self.eye_btn.setObjectName("eyeBtn")
        self.eye_btn.setFixedWidth(30)
        self.eye_btn.clicked.connect(self.toggle_password)

        password_layout = QHBoxLayout()
        password_layout.setSpacing(-35)
        password_layout.addWidget(self.password)
        password_layout.addWidget(self.eye_btn)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.check_login)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(20)

        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.username)

        layout.addSpacing(5)

        layout.addWidget(QLabel("Password"))
        layout.addLayout(password_layout)

        layout.addSpacing(20)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def toggle_password(self):
        if self.password.echoMode() == QLineEdit.EchoMode.Password:
            self.password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.eye_btn.setText("◉")
        else:
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
            self.eye_btn.setText("◎")

    def check_login(self):
        username = self.username.text()
        password = self.password.text()

        conn = sqlite3.connect("coffee_shop.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM user WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        cursor.execute("SELECT * FROM user")
        print("All data:", cursor.fetchall())

        print("Input username:", username)
        print("Input password:", password)
        print("Result:", user)

        conn.close()

        #KIỂM TRA ĐIỀU KIỆN ĐĂNG NHẬP
        if user:

            if user[4] != "active":
                QMessageBox.warning(
                    self,
                    "Account Locked",
                    "Tài khoản này đã bị khóa!"
                )
                return
            
            role = user[3]

            if role == "admin":
                self.admin_window = AdminWindow()
                self.admin_window.show()
                self.close()

            elif role == "manager":
                self.manager_window = ManagerWindow(user[0])
                self.manager_window.show()
                self.close()

            elif role == "staff":
                self.staff_window = StaffWindow(user[0])
                self.staff_window.show()
                self.close()
        else:
            QMessageBox.warning(
                self,
                "Error",
                "Sai tài khoản, mật khẩu hoặc tài khoản bị khóa!"
            )


app = QApplication(sys.argv)

from staff import apply_global_style
apply_global_style(app)

window = LoginWindow()
window.show()
sys.exit(app.exec())