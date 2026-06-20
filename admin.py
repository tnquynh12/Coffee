from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QLabel,
    QStackedWidget,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QDialog,
    QLineEdit,
    QComboBox,
    QMessageBox
)
from matplotlib.ticker import FuncFormatter
from PyQt6.QtWidgets import QScrollArea
from PyQt6.QtCore import Qt
import sqlite3
import sys
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "coffee_shop.db")


# ==========================
# PAGE PLACEHOLDER
# ==========================

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("contentPage")

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Dashboard"))
        self.setLayout(layout)


class AddUserDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add User")
        self.resize(300, 200)

        layout = QVBoxLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")

        self.role_box = QComboBox()
        self.role_box.addItems(["manager", "staff"])

        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.accept)

        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.username_input)

        layout.addWidget(QLabel("Password"))
        layout.addWidget(self.password_input)

        layout.addWidget(QLabel("Role"))
        layout.addWidget(self.role_box)

        layout.addWidget(self.add_btn)

        self.setLayout(layout)


class AccountPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("contentPage")

        self.init_ui()
        self.load_users()

    def init_ui(self):
        layout = QVBoxLayout()

        # ===== BUTTONS =====
        btn_layout = QHBoxLayout()

        self.add_btn = QPushButton("Add User")
        self.reset_btn = QPushButton("Reset Password")
        self.lock_btn = QPushButton("Lock")
        self.unlock_btn = QPushButton("Unlock")

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.reset_btn)
        btn_layout.addWidget(self.lock_btn)
        btn_layout.addWidget(self.unlock_btn)

        # ===== TABLE =====
        self.table = QTableWidget()

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "ID", "Username", "Password", "Role", "Status"
        ])
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "ID", "Username", "Password", "Role", "Status"
        ])

        layout.addLayout(btn_layout)
        layout.addWidget(self.table)

        self.setLayout(layout)

        # connect
        self.add_btn.clicked.connect(self.add_user)
        self.reset_btn.clicked.connect(self.reset_password)
        self.lock_btn.clicked.connect(self.lock_user)
        self.unlock_btn.clicked.connect(self.unlock_user)

    def load_users(self):
        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            cur.execute("SELECT * FROM user")
            users = cur.fetchall()

        self.table.setRowCount(len(users))

        for row, user in enumerate(users):
            for col, value in enumerate(user):
                self.table.setItem(
                    row, col, QTableWidgetItem(str(value))
                )


    def get_selected_user_id(self):
        selected = self.table.selectedItems()

        if not selected:
            QMessageBox.warning(
             self,
                "Warning",
                "Please select a user first!"
            )
            return None

        row = selected[0].row()
        user_id = self.table.item(row, 0)

        if user_id is None:
            return None

        return int(user_id.text())

    def add_user(self):
        dialog = AddUserDialog()

        if dialog.exec():
            username = dialog.username_input.text()
            password = dialog.password_input.text()
            role = dialog.role_box.currentText()

            conn = sqlite3.connect(DB)
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO user (username, password, role, status)
                VALUES (?, ?, ?, 'active')
            """, (username, password, role))

            conn.commit()
            conn.close()

            self.load_users()

    def reset_password(self):
        user_id = self.get_selected_user_id()

        if not user_id:
            return

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            cur.execute("""
                UPDATE user
                SET password = ?
                WHERE user_id = ?
            """, ("123", user_id))

        QMessageBox.information(
            self,
            "Success",
            "Password reset to 123"
        )

        self.load_users()
        QMessageBox.information(
            self,
            "Success",
            "Password reset successfully"
        )

    def lock_user(self):
        user_id = self.get_selected_user_id()
        if user_id is None:
            return

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE user
                SET status = ?
                WHERE user_id = ?
            """, ("inactive", user_id))

        QMessageBox.information(
            self,
            "Success",
            "User locked"
    )

        self.load_users()

    def unlock_user(self):
        user_id = self.get_selected_user_id()
        if not user_id:
            return

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE user
                SET status = ?
                WHERE user_id = ?
            """, ("active", user_id))

        QMessageBox.information(
            self,
            "Success",
            "User unlocked"
    )

        self.load_users()
class AddProductDialog(QDialog):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Add Product")

        layout = QVBoxLayout()

        self.name_input = QLineEdit()

        self.category_input = QLineEdit()

        self.size_box = QComboBox()
        self.size_box.addItems([
            "No Size",
            "M/L Size"
        ])

        self.price_m = QLineEdit()
        self.price_m.setPlaceholderText("Price M")

        self.price_l = QLineEdit()
        self.price_l.setPlaceholderText("Price L")

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)

        layout.addWidget(QLabel("Product Name"))
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("Category"))
        layout.addWidget(self.category_input)

        layout.addWidget(QLabel("Size"))
        layout.addWidget(self.size_box)

        layout.addWidget(self.price_m)
        layout.addWidget(self.price_l)

        layout.addWidget(save_btn)

        self.setLayout(layout)


class MenuPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("contentPage")

        layout = QVBoxLayout()

        title = QLabel("Menu Management")

        self.table = QTableWidget()

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Category", "Status"
        ])

        add_btn = QPushButton("Add Product")
        add_btn.clicked.connect(self.add_product)

        toggle_btn = QPushButton("Hide / Show")
        toggle_btn.clicked.connect(self.toggle_product)

        delete_btn = QPushButton("Delete Product")
        delete_btn.clicked.connect(self.delete_product)

        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(add_btn)
        layout.addWidget(toggle_btn)
        layout.addWidget(delete_btn)

        self.setLayout(layout)

        self.load_products()
    
    def load_products(self):
        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM products")
            data = cur.fetchall()

        self.table.setRowCount(len(data))

        for row, product in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(str(product[0])))
            self.table.setItem(row, 1, QTableWidgetItem(product[1]))
            self.table.setItem(row, 2, QTableWidgetItem(product[2]))

            status = "Visible" if product[3] == 1 else "Hidden"
            self.table.setItem(row, 3, QTableWidgetItem(status))

    #Lấy product đang chọn
    def get_selected_product_id(self):
        selected = self.table.selectedItems()

        if not selected:
            QMessageBox.warning(
                self,
                "Warning",
                "Please select a product!"
            )
            return None

        row = selected[0].row()
        return int(self.table.item(row, 0).text())
    
    #Ẩn/hiện món
    def toggle_product(self):
        product_id = self.get_selected_product_id()

        if not product_id:
            return

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            cur.execute("""
                SELECT is_available
                FROM products
                WHERE prd_id=?
            """, (product_id,))

            current = cur.fetchone()[0]
            new_status = 0 if current == 1 else 1

            cur.execute("""
                UPDATE products
                SET is_available=?
                WHERE prd_id=?
            """, (new_status, product_id))

        QMessageBox.information(
            self,
            "Success",
            "Product updated"
        )

        self.load_products()

    #Xóa món
    def delete_product(self):
        product_id = self.get_selected_product_id()

        if not product_id:
            return

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()
            cur.execute("""
                DELETE FROM products
                WHERE prd_id=?
            """, (product_id,))

        QMessageBox.information(
            self,
            "Success",
            "Product deleted"
        )

        self.load_products()

    def add_product(self):

        dialog = AddProductDialog()

        if not dialog.exec():
            return

        name = dialog.name_input.text()
        category = dialog.category_input.text()

        with sqlite3.connect(DB) as conn:

            cur = conn.cursor()

            cur.execute("""
                INSERT INTO products
                (
                    prd_name,
                    category,
                    is_available
                )
                VALUES (?, ?, 1)
            """,
            (
                name,
                category
            ))

            product_id = cur.lastrowid

            if dialog.size_box.currentText() == "M/L Size":

                price_m = int(dialog.price_m.text() or 0)
                price_l = int(dialog.price_l.text() or 0)

                cur.execute("""
                    INSERT INTO product_sizes
                    (
                        product_id,
                        size_id,
                        price
                    )
                    VALUES (?, 1, ?)
                """,
                (
                    product_id,
                    price_m
                ))

                cur.execute("""
                    INSERT INTO product_sizes
                    (
                        product_id,
                        size_id,
                        price
                    )
                    VALUES (?, 2, ?)
                """,
                (
                    product_id,
                    price_l
                ))

        self.load_products()



# ==========================
# ADMIN WINDOW
# ==========================
class RevenuePage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("contentPage")

        scroll = QScrollArea()

        container = QWidget()
        layout = QVBoxLayout(container)

        # ===== Chart 1 =====
        self.figure = plt.figure(figsize=(8, 5))
        self.canvas = FigureCanvas(self.figure)

        # ===== Chart 2 =====
        self.figure2 = plt.figure(figsize=(8, 5))
        self.canvas2 = FigureCanvas(self.figure2)

        self.canvas.setMinimumHeight(600)
        self.canvas2.setMinimumHeight(600)

        layout.addWidget(QLabel("Daily Revenue"))
        layout.addWidget(self.canvas)


        layout.addWidget(QLabel("Weekly Revenue"))
        layout.addWidget(self.canvas2)
        layout.addStretch()

        # ép chiều cao để hiện scrollbar
        #container.setMinimumHeight(2500)

        scroll.setWidget(container)
        scroll.setWidgetResizable(True)

        main_layout = QVBoxLayout()
        main_layout.addWidget(scroll)

        self.setLayout(main_layout)

        self.load()

    def load(self):

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            # ==================
            # BIỂU ĐỒ THEO NGÀY
            # ==================
            cur.execute("""
                SELECT
                    DATE(created_at),
                    COALESCE(SUM(total_price),0)
                FROM orders
                GROUP BY DATE(created_at)
                ORDER BY DATE(created_at)
            """)
            data = cur.fetchall()

            # ==================
            # BIỂU ĐỒ 3 THÁNG
            # ==================
            cur.execute("""
                SELECT
                    strftime('%Y-%m', created_at) AS month,
                    SUM(total_price) AS total
                FROM orders
                WHERE created_at >= '2026-04-01'
                AND created_at < '2026-07-01'
                GROUP BY month
                ORDER BY month
            """)
            monthly_data = cur.fetchall()
            
            # ==================
            # BIỂU ĐỒ THEO TUẦN
            # ==================
            cur.execute("""
            SELECT
                strftime('%w', created_at) AS weekday,
                SUM(total_price)
            FROM orders
            WHERE created_at >= '2026-06-01'
            AND created_at < '2026-06-30'
            GROUP BY weekday
            ORDER BY weekday
            """)

            weekly_data = cur.fetchall()

        # ==================
        # VẼ CHART 1
        # ==================
        self.figure.clear()

        ax = self.figure.add_subplot(111)

        if data:
            days = [d[0] for d in data]
            values = [d[1] for d in data]

            ax.bar(days, values)

            ax.yaxis.set_major_formatter(
                FuncFormatter(lambda x, p: f"{int(x):,}")
            )

            ax.tick_params(axis='x', rotation=45)

        else:
            ax.text(
                0.5,
                0.5,
                "No Data",
                ha="center",
                va="center"
            )

        self.figure.subplots_adjust(bottom=0.25)
        self.canvas.draw()

        # ==================
        # VẼ CHART 2
        # ==================
        self.figure2.clear()

        ax3 = self.figure2.add_subplot(111)

        days_name = {
            '1': 'Mon',
            '2': 'Tue',
            '3': 'Wed',
            '4': 'Thu',
            '5': 'Fri',
            '6': 'Sat',
            '0': 'Sun'
        }

        labels = []
        values3 = []

        for day, total in weekly_data:
            labels.append(days_name.get(day, day))
            values3.append(total)

        ax3.bar(labels, values3)

        ax3.set_title("Current Week Revenue")

        ax3.yaxis.set_major_formatter(
            FuncFormatter(lambda x, p: f"{int(x):,}")
        )

        self.figure2.tight_layout()

        self.canvas2.draw()


class AdminWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Admin Dashboard")
        self.resize(1300, 750)

        self.init_ui()

    def init_ui(self):

        main_layout = QHBoxLayout()

        # ========= SIDEBAR =========
        self.sidebar = QListWidget()

        self.sidebar.addItems([
            "Accounts",
            "Menu",
            "Revenue"
        ])

        self.sidebar.setFixedWidth(220)

        # ========= STACK =========
        self.stack = QStackedWidget()

        self.stack.addWidget(AccountPage())
        self.stack.addWidget(MenuPage())
        self.stack.addWidget(RevenuePage())

        self.sidebar.currentRowChanged.connect(
            self.stack.setCurrentIndex
        )

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stack)

        self.setLayout(main_layout)

        self.sidebar.setCurrentRow(0)

    # ==========================
    # Set màu
    # ==========================

def apply_style(app):

        app.setStyleSheet("""
        QWidget{
            background:#4B2E2B;
            color:#FFF8F0;
            font-size:14px;
        }

        QListWidget{
            background:#3b241f;
            border:none;
        }

        QListWidget::item{
            padding:12px;
        }

        QListWidget::item:selected{
            background:#C68B59;
        }

        QWidget#contentPage{
            background:white;
            color:black;
        }
                        
        QTableWidget{
            background:white;
            color:black;
            gridline-color:#ddd;
        }

        QTableWidget::item:selected{
            background:#D9D9D9;
            color:black;
        }

        QTableWidget::item:hover{
            background:#F5F5F5;
        }

        QPushButton{
            border:1px solid #ccc;
            padding:8px;
        }

        QPushButton:hover{
            background:#f2f2f2;
        }

        QLabel{
            background:transparent;
            font-size:18px;
            font-weight:bold;
        }
        """)




# ==========================
# RUN
# ==========================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    apply_style(app)

    window = AdminWindow()
    window.show()

    sys.exit(app.exec())