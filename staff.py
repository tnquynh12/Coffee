import sqlite3
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QHBoxLayout, QListWidget, QStackedWidget,
    QTableWidget, QTableWidgetItem, QGridLayout,
    QDialog, QListWidgetItem, QApplication,
    QSizePolicy, QMessageBox, QAbstractItemView,
    QRadioButton, QCheckBox, QButtonGroup
)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QScrollArea

# ================= DATABASE =================
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "coffee_shop.db")


def get_products():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        SELECT prd_id, prd_name, is_available
        FROM products
        ORDER BY category, prd_name
    """)

    data = cur.fetchall()

    conn.close()
    return data


def get_tables():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        SELECT table_id, name, status
        FROM tables
        ORDER BY table_id
    """)

    data = cur.fetchall()

    conn.close()
    return data


def get_sizes(product_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        SELECT s.size_id,
               s.size_name,
               ps.price
        FROM product_sizes ps
        JOIN sizes s
            ON ps.size_id = s.size_id
        WHERE ps.product_id = ?
    """, (product_id,))

    data = cur.fetchall()

    conn.close()
    return data


def get_toppings(product_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        SELECT t.topping_id,
               t.topping_name,
               t.price
        FROM product_toppings pt
        JOIN toppings t
            ON pt.topping_id = t.topping_id
        WHERE pt.product_id = ?
    """, (product_id,))

    data = cur.fetchall()

    conn.close()
    return data


def set_table_status(table_id, status):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        UPDATE tables
        SET status = ?
        WHERE table_id = ?
    """, (status, table_id))

    conn.commit()
    conn.close()


def toggle_product(prd_id, current):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    new_state = 0 if current == 1 else 1

    cur.execute("""
        UPDATE products
        SET is_available = ?
        WHERE prd_id = ?
    """, (new_state, prd_id))

    conn.commit()
    conn.close()

class ProductOptionDialog(QDialog):

    def __init__(self, product_name, sizes, toppings):
        super().__init__()

        self.setWindowTitle(product_name)

        self.selected_price = 0
        self.selected_size = None
        self.selected_toppings = []

        layout = QVBoxLayout()

        # SIZE
        self.size_group = QButtonGroup(self)

        if sizes:
            layout.addWidget(QLabel("Size"))

            for size_id, size_name, price in sizes:

                radio = QRadioButton(
                    f"{size_name} - {price:,}đ"
                )

                radio.setStyleSheet("""
                QRadioButton{
                    color:#FFF8F0;
                }

                QRadioButton::indicator{
                    width:18px;
                    height:18px;
                    border-radius:9px;
                }

                QRadioButton::indicator:unchecked{
                    border:2px solid white;
                }

                QRadioButton::indicator:checked{
                    background:#C68B59;
                    border:2px solid white;
                }
                """)

                radio.setStyleSheet("""
                QRadioButton{
                    color: #FFF8F0;
                    background: transparent;
                }

                QRadioButton::indicator{
                    width:18px;
                    height:18px;
                    border:2px solid white;
                    border-radius:9px;
                    background: transparent;
                }

                QRadioButton::indicator:checked{
                    border:2px solid white;
                    border-radius:9px;
                    background: white;
                }
                """)

                radio.price = price
                radio.size_id = size_id

                self.size_group.addButton(radio)
                layout.addWidget(radio)

        # TOPPING
        self.topping_boxes = []

        if toppings:
            layout.addWidget(QLabel("Topping"))

            for tid, tname, tprice in toppings:

                cb = QCheckBox(
                    f"{tname} (+{tprice:,}đ)"
                )

                cb.setStyleSheet("""
                QCheckBox{
                    color:#FFF8F0;
                    background:transparent;
                }

                QCheckBox::indicator{
                    width:18px;
                    height:18px;
                    border:2px solid white;
                    border-radius:4px;
                    background:transparent;
                }

                QCheckBox::indicator:checked{
                    background:white;
                    border:2px solid white;
                }
                """)

                cb.topping_id = tid
                cb.topping_price = tprice

                self.topping_boxes.append(cb)

                layout.addWidget(cb)

        btn = QPushButton("Thêm vào bill")
        btn.clicked.connect(self.accept)

        layout.addWidget(btn)


        self.setLayout(layout)


# ================= MAIN WINDOW =================
class StaffWindow(QWidget):
    def __init__(self, user_id=None):
        super().__init__()

        self.user_id = user_id
        # lưu bill tạm
        self.table_bills = {}

        self.setWindowTitle("Staff Dashboard")
        self.resize(1200, 700)

        self.init_ui()
        self.sidebar.setCurrentRow(0)

    def init_ui(self):
        layout = QHBoxLayout()

        # ===== SIDEBAR =====
        self.sidebar = QListWidget()
        self.sidebar.addItems(["Order", "History"])
        self.sidebar.setFixedWidth(200)
        self.sidebar.currentRowChanged.connect(self.switch_page)

        # ===== STACK =====
        self.stack = QStackedWidget()

        self.build_order_page()
        self.build_history_page()
        self.build_order_detail_page()

        self.stack.addWidget(self.order_page)
        self.stack.addWidget(self.history_page)
        self.stack.addWidget(self.order_detail_page)

        layout.addWidget(self.sidebar)
        layout.addWidget(self.stack)

        self.setLayout(layout)

    # ================= SWITCH PAGE =================
    def switch_page(self, index):

        page_name = self.sidebar.item(index).text()

        if page_name == "Order":
            self.stack.setCurrentWidget(self.order_page)

        elif page_name == "History":
            self.stack.setCurrentWidget(self.history_page)
            self.load_history()


    # ================= ORDER PAGE =================
    def build_order_page(self):
        self.order_page = QWidget()
        layout = QVBoxLayout()

        # GRID FULL AREA
        grid = QGridLayout()
        cols = 4

        # danh sách bàn
        tables = ["Take away"] + [f"Bàn {i}" for i in range(1, 24)] 

        # tạo grid full
        for index, name in enumerate(tables):
            row = index // cols
            col = index % cols
            grid.addWidget(self.create_table_btn(name), row, col)

        # xoá spacing để không bị hở
        grid.setSpacing(10)
        grid.setContentsMargins(10, 10, 10, 10)

        layout.addLayout(grid)
        self.order_page.setLayout(layout)


    def create_table_btn(self, name):
        btn = QPushButton(name)

        # tự co giãn theo màn hình
        btn.setMinimumSize(150, 120)
        btn.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        btn.clicked.connect(lambda: self.open_table(name))

        return btn

    def get_product_sizes(self, product_id):

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    ps.size_id,
                    s.size_name,
                    ps.price
                FROM product_sizes ps
                JOIN sizes s
                ON ps.size_id = s.size_id
                WHERE ps.product_id = ?
            """, (product_id,))

            return cur.fetchall()
        
    def get_product_toppings(self, product_id):

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    t.topping_id,
                    t.topping_name,
                    t.price
                FROM product_toppings pt
                JOIN toppings t
                ON pt.topping_id = t.topping_id
                WHERE pt.product_id = ?
            """, (product_id,))

            return cur.fetchall()

    def open_table(self, table_name):
        self.current_table = table_name
        self.stack.setCurrentWidget(self.order_detail_page)

    def add_to_bill(self, prd_id, name):

        sizes = self.get_product_sizes(prd_id)
        toppings = self.get_product_toppings(prd_id)

        if not sizes and not toppings:

            price = 20000   # tạm thời hoặc lấy giá gốc từ DB

            self.current_bill.append(
                (prd_id, name, price)
            )

            row = self.bill_table.rowCount()
            self.bill_table.insertRow(row)

            self.bill_table.setItem(
                row, 0,
                QTableWidgetItem(name)
            )

            self.bill_table.setItem(
                row, 1,
                QTableWidgetItem(f"{price:,}")
            )

            total = sum(item[2] for item in self.current_bill)

            self.total_label.setText(
                f"Total: {total:,}đ"
            )

            return

        dialog = ProductOptionDialog(
            name,
            sizes,
            toppings
        )

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        # SIZE
        price = 0
        size_text = ""

        selected = dialog.size_group.checkedButton()

        if selected:
            price += selected.price
            size_text = selected.text().split("-")[0].strip()

        # TOPPING
        topping_names = []

        for cb in dialog.topping_boxes:

            if cb.isChecked():

                price += cb.topping_price

                topping_names.append(
                    cb.text().split("(")[0].strip()
                )

        display_name = name

        if size_text:
            display_name += f" [{size_text}]"

        if topping_names:
            display_name += "\n+ " + ", ".join(topping_names)

        self.current_bill.append(
            (prd_id, display_name, price)
        )

        row = self.bill_table.rowCount()
        self.bill_table.insertRow(row)

        self.bill_table.setItem(
            row, 0,
            QTableWidgetItem(display_name)
        )

        self.bill_table.setItem(
            row, 1,
            QTableWidgetItem(f"{price:,}")
        )

        total = sum(item[2] for item in self.current_bill)

        self.total_label.setText(
            f"Total: {total:,}đ"
        )

    def remove_selected_item(self):
        row = self.bill_table.currentRow()

        if row >= 0:
            self.bill_table.removeRow(row)
            del self.current_bill[row]

            total = sum(item[2] for item in self.current_bill)
            self.total_label.setText(f"Total: {total:,}đ")



    # ================= HISTORY =================
    def build_history_page(self):
        self.history_page = QWidget()
        layout = QVBoxLayout()

        title = QLabel("HISTORY")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(
            ["Time", "Table", "Total", "Staff"]
        )

        layout.addWidget(title)
        layout.addWidget(self.history_table)

        self.history_page.setLayout(layout)
        self.load_history()

    def load_history(self):

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    o.created_at,
                    t.name,
                    o.total_price,
                    u.username
                FROM orders o
                JOIN tables t ON o.table_id = t.table_id
                JOIN user u ON o.user_id = u.user_id
                ORDER BY o.order_id DESC
            """)

            data = cur.fetchall()

        self.history_table.setRowCount(len(data))

        for row, (time, table, total, staff) in enumerate(data):

            self.history_table.setItem(
                row, 0,
                QTableWidgetItem(str(time))
            )

            self.history_table.setItem(
                row, 1,
                QTableWidgetItem(str(table))
            )

            self.history_table.setItem(
                row, 2,
                QTableWidgetItem(f"{int(total):,}")
            )

            self.history_table.setItem(
                row, 3,
                QTableWidgetItem(str(staff))
            )
    # ================= MENU STATUS =================
    def build_menu_page(self):
        self.menu_page = QWidget()
        layout = QVBoxLayout()

        title = QLabel("MENU STATUS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.menu_table = QTableWidget()
        self.menu_table.setColumnCount(4)
        self.menu_table.setHorizontalHeaderLabels(
            ["ID", "Tên món", "Giá", "Trạng thái"]
        )

        layout.addWidget(title)
        layout.addWidget(self.menu_table)

        self.menu_page.setLayout(layout)

        self.load_menu()
    def build_order_detail_page(self):
        self.order_detail_page = QWidget()
        main_layout = QHBoxLayout()

        # LEFT = menu items
        self.products_grid = QGridLayout()

        products = get_products()

        for index, (prd_id, name, status) in enumerate(products):
            if status == 1:
                btn = QPushButton()

                btn.setText(
                    name.replace(" Full Topping", "\nFull Topping")
                )
                btn.setFixedSize(150, 100)
                btn.clicked.connect(
                    lambda _, pid=prd_id, pname=name: self.add_to_bill(pid, pname)
                )

                row = index // 3
                col = index % 3
                self.products_grid.addWidget(btn, row, col)

        left_widget = QWidget()
        left_widget.setLayout(self.products_grid)

        scroll = QScrollArea()
        scroll.setWidget(left_widget)
        scroll.setWidgetResizable(True)

        # RIGHT = bill
        right_layout = QVBoxLayout()

        self.bill_table = QTableWidget()
        self.bill_table.setColumnCount(2)
        self.bill_table.setHorizontalHeaderLabels(["Món", "Giá"])
        self.bill_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.bill_table.setStyleSheet("""
            QTableWidget::item:selected{
            background:#D9D9D9;
            color:black;
            }
        """)
        self.total_label = QLabel("Total: 0đ")

        self.remove_btn = QPushButton("Xóa món")
        self.remove_btn.clicked.connect(self.remove_selected_item)

        self.pay_btn = QPushButton("Thanh toán")
        self.pay_btn.clicked.connect(self.pay_bill)

        self.cancel_btn = QPushButton("Hủy")
        self.cancel_btn.clicked.connect(self.cancel_bill)

        right_layout.addWidget(self.bill_table)
        right_layout.addWidget(self.remove_btn)
        right_layout.addWidget(self.total_label)
        right_layout.addWidget(self.pay_btn)
        right_layout.addWidget(self.cancel_btn)

        right_widget = QWidget()
        right_widget.setLayout(right_layout)

        main_layout.addWidget(scroll, 3)
        main_layout.addWidget(right_widget, 2)

        self.order_detail_page.setLayout(main_layout)

        self.current_bill = []
    def load_menu(self):
        data = get_products()
        self.menu_table.setRowCount(len(data))

        for row, (prd_id, name, status) in enumerate(data):
            self.menu_table.setItem(row, 0, QTableWidgetItem(str(prd_id)))
            self.menu_table.setItem(row, 1, QTableWidgetItem(name))
            self.menu_table.setItem(row, 2, QTableWidgetItem("-"))

            btn = QPushButton("Còn" if status == 1 else "Hết")
            btn.clicked.connect(
                lambda _, pid=prd_id, st=status: self.toggle_and_reload(pid, st)
            )

            self.menu_table.setCellWidget(row, 3, btn)

    def toggle_and_reload(self, pid, status):
        toggle_product(pid, status)
        self.load_menu()

    def pay_bill(self):

        if not self.current_bill:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Bill đang trống"
            )
            return

        total = sum(item[2] for item in self.current_bill)

        with sqlite3.connect(DB) as conn:

            cur = conn.cursor()

            # lấy table_id
            cur.execute("""
                SELECT table_id
                FROM tables
                WHERE name = ?
            """, (self.current_table,))

            table_id = cur.fetchone()[0]

            # user hiện tại
            user_id = self.user_id

            # tạo order
            cur.execute("""
                INSERT INTO orders
                (
                    user_id,
                    table_id,
                    total_price,
                    created_at,
                    status
                )
                VALUES
                (
                    ?, ?, ?,
                    datetime('now', '+7 hours'),
                    'paid'
                )
            """,
            (
                user_id,
                table_id,
                total
            ))

            order_id = cur.lastrowid

            # lưu từng món
            for prd_id, name, price in self.current_bill:

                cur.execute("""
                    INSERT INTO order_items
                    (
                        order_id,
                        product_id,
                        quantity,
                        subtotal,
                        unit_price
                    )
                    VALUES
                    (
                        ?, ?, ?, ?, ?
                    )
                """,
                (
                    order_id,
                    prd_id,
                    1,
                    price,
                    price
                ))

            conn.commit()

        QMessageBox.information(
            self,
            "Thành công",
            "Thanh toán thành công"
        )

        self.bill_table.setRowCount(0)
        self.current_bill.clear()

        self.total_label.setText("Total: 0đ")

        self.load_history()


    def cancel_bill(self):

        reply = QMessageBox.question(
            self,
            "Xác nhận",
            "Hủy hóa đơn?"
        )

        if reply == QMessageBox.StandardButton.Yes:

            self.bill_table.setRowCount(0)

            self.current_bill.clear()

            self.total_label.setText("Total: 0đ")

# ================= ORDER DIALOG =================
class MenuDialog(QDialog):
    def __init__(self, table_name, parent=None):
        super().__init__(parent)
        self.table_name = table_name
        self.setWindowTitle(f"Order - {table_name}")
        self.resize(500, 600)

        self.bill = []

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.list_widget = QListWidget()

        for prd_id, name, status in get_products():
            if status == 1:
                item = QListWidgetItem(name)
                item.setData(Qt.ItemDataRole.UserRole, (prd_id, name))
                self.list_widget.addItem(item)

        self.list_widget.itemDoubleClicked.connect(self.add_item)

        self.bill_label = QLabel("Total: 0đ")

        layout.addWidget(QLabel(f"Bàn: {self.table_name}"))
        layout.addWidget(self.list_widget)
        layout.addWidget(self.bill_label)

        self.setLayout(layout)

    def add_item(self, item):
        prd_id, name = item.data(Qt.ItemDataRole.UserRole)
        self.bill.append(0)

        total = sum(self.bill)
        self.bill_label.setText(f"Total: {total:,}đ")


# ================= STYLE GLOBAL =================
def apply_global_style(app):
    app.setStyleSheet("""
        QWidget {
            background-color: #4B2E2B;
            color: #FFF8F0;
            font-size: 14px;
        }

        QListWidget {
            background-color: #3b241f;
            border: none;
        }

        QListWidget::item {
            padding: 10px;
        }

        QListWidget::item:selected {
            background-color: #C68B59;
        }

        QPushButton {
            background-color: #D9B08C;
            color: #4B2E2B;
            padding: 6px;
            border-radius: 8px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #C68B59;
        }

        QTableWidget {
            background-color: #FFF8F0;
            color: black;
            border-radius: 10px;
        }
    """)


# ================= RUN =================
if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    apply_global_style(app)

    window = StaffWindow(3)
    window.show()

    sys.exit(app.exec())