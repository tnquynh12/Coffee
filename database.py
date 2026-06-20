import sqlite3

# kết nối database
conn = sqlite3.connect("coffee_shop.db")

# tạo con trỏ để chạy SQL
conn = sqlite3.connect(r"C:\Users\LENOVO\Desktop\py\Coffee\coffee_shop.db")
print("Connected!")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print(cursor.fetchall())