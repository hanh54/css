import sqlite3

conn = sqlite3.connect('quanlyphim.db')
cursor = conn.cursor()

# Tạo bảng phim
cursor.execute('''
CREATE TABLE IF NOT EXISTS phim (
    ma_phim TEXT PRIMARY KEY,
    ten_phim TEXT NOT NULL,
    mo_ta TEXT NOT NULL,
    thoi_luong INTEGER NOT NULL,
    ngay_khoi_chieu TEXT NOT NULL
)
''')

conn.commit()
conn.close()

print("Đã tạo bảng 'phim' trong cơ sở dữ liệu quanlyphim.db")
