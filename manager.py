from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from staff import StaffWindow
import sqlite3
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem
import os
from staff import apply_global_style

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "coffee_shop.db")

class ManagerWindow(StaffWindow):

    def __init__(self, user_id):

        super().__init__(user_id)

        self.setWindowTitle("Manager Dashboard")

        # BUILD PAGE
        self.build_menu_page()
        self.build_revenue_page()
        self.load_revenue()

        # SIDEBAR
        self.sidebar.addItems([
            "Menu Status",
            "Revenue"
        ])

        # STACK
        self.stack.addWidget(self.menu_page)
        self.stack.addWidget(self.revenue_page)


    def switch_page(self, index):

        page_name = self.sidebar.item(index).text()

        if page_name == "Order":
            self.stack.setCurrentWidget(self.order_page)

        elif page_name == "History":
            self.stack.setCurrentWidget(self.history_page)
            self.load_history()

        elif page_name == "Menu Status":
            self.stack.setCurrentWidget(self.menu_page)
            self.load_menu()

        elif page_name == "Revenue":
            self.stack.setCurrentWidget(self.revenue_page)
            self.load_revenue()

    def create_revenue_widget(self):
        widget = QWidget()
        layout = QVBoxLayout()

        figure = Figure(figsize=(8, 5))
        canvas = FigureCanvas(figure)

        layout.addWidget(canvas)
        widget.setLayout(layout)

        self.revenue_figure = figure
        self.revenue_canvas = canvas
        self.ax = self.revenue_figure.add_subplot(111)

        return widget
    
    
    def build_revenue_page(self):

        self.revenue_page = self.create_revenue_widget()


    def load_revenue(self):

        with sqlite3.connect(DB) as conn:

            cur = conn.cursor()

            cur.execute("""
                SELECT
                    DATE(created_at),
                    SUM(total_price)
                FROM orders
                WHERE created_at >= date('now', '-6 day')
                GROUP BY DATE(created_at)
                ORDER BY DATE(created_at)
            """)

            data = cur.fetchall()

        days = []
        revenues = []

        for day, revenue in data:

            days.append(day)

            revenues.append(revenue if revenue else 0)

        self.ax.clear()

        self.ax.bar(days, revenues)

        self.ax.set_title("Revenue Last 7 Days")
        self.ax.set_xlabel("Day")
        self.ax.set_ylabel("Revenue")
        self.revenue_canvas.draw()


import sys
from PyQt6.QtWidgets import QApplication

if __name__ == "__main__":
    app = QApplication(sys.argv)

    apply_global_style(app)

    window = ManagerWindow(user_id=2)
    window.show()

    sys.exit(app.exec())