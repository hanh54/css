from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import re

app = Flask(__name__)
app.secret_key = 'your_secret_key'


# Lớp Phim
class Phim:
    def __init__(self, ma_phim, ten_phim, mo_ta, thoi_luong, ngay_khoi_chieu):
        self.ma_phim = ma_phim
        self.ten_phim = ten_phim
        self.mo_ta = mo_ta
        self.thoi_luong = thoi_luong
        self.ngay_khoi_chieu = ngay_khoi_chieu


# ================= VALIDATION =================
def kiem_tra_ma_phim(ma_phim):
    # Mã phim phải có cả chữ và số
    return bool(re.match(r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]+$", ma_phim))


def kiem_tra_thoi_luong(thoi_luong):
    # Thời lượng phim tối thiểu 30 phút, tối đa 300 phút
    return 30 <= thoi_luong <= 300


def kiem_tra_mo_ta(mo_ta):
    # Mô tả ít nhất 50 ký tự
    return len(mo_ta) >= 50


def get_db_connection():
    conn = sqlite3.connect('quanlyphim.db')
    conn.row_factory = sqlite3.Row
    return conn


# ================= ROUTES =================
@app.route('/')
def index():
    conn = get_db_connection()
    phims = conn.execute('SELECT * FROM phim').fetchall()
    conn.close()
    return render_template('index.html', phims=phims)


# Thêm phim
@app.route('/add', methods=['GET', 'POST'])
def add_movie():
    if request.method == 'POST':
        ma_phim = request.form['ma_phim']
        ten_phim = request.form['ten_phim']
        mo_ta = request.form['mo_ta']
        thoi_luong = request.form['thoi_luong']
        ngay_khoi_chieu = request.form['ngay_khoi_chieu']

        conn = get_db_connection()
        existing_movie = conn.execute('SELECT * FROM phim WHERE ma_phim = ?', (ma_phim,)).fetchone()
        if existing_movie:
            flash('Mã phim đã tồn tại!')
        else:
            if not kiem_tra_ma_phim(ma_phim):
                flash('Mã phim không hợp lệ (phải chứa cả chữ và số)!')
            elif not kiem_tra_thoi_luong(int(thoi_luong)):
                flash('Thời lượng phim phải từ 30 đến 300 phút!')
            elif not kiem_tra_mo_ta(mo_ta):
                flash('Mô tả phim phải có ít nhất 50 ký tự!')
            else:
                try:
                    conn.execute(
                        'INSERT INTO phim (ma_phim, ten_phim, mo_ta, thoi_luong, ngay_khoi_chieu) VALUES (?, ?, ?, ?, ?)',
                        (ma_phim, ten_phim, mo_ta, thoi_luong, ngay_khoi_chieu))
                    conn.commit()
                    flash('Phim đã được thêm thành công!')
                    return redirect(url_for('index'))
                except Exception as e:
                    flash(f'Đã xảy ra lỗi khi thêm phim: {str(e)}')

        conn.close()
    return render_template('add.html')


# Sửa phim
@app.route('/edit/<ma_phim>', methods=['GET', 'POST'])
def edit_movie(ma_phim):
    conn = get_db_connection()
    phim = conn.execute('SELECT * FROM phim WHERE ma_phim = ?', (ma_phim,)).fetchone()

    if not phim:
        flash(" Không tìm thấy phim cần sửa!")
        conn.close()
        return redirect(url_for('index'))

    if request.method == 'POST':
        ten_phim = request.form['ten_phim'] or phim['ten_phim']
        mo_ta = request.form['mo_ta'] or phim['mo_ta']
        thoi_luong = request.form['thoi_luong'] or phim['thoi_luong']
        ngay_khoi_chieu = request.form['ngay_khoi_chieu'] or phim['ngay_khoi_chieu']

        if kiem_tra_thoi_luong(int(thoi_luong)) and kiem_tra_mo_ta(mo_ta):
            conn.execute('UPDATE phim SET ten_phim=?, mo_ta=?, thoi_luong=?, ngay_khoi_chieu=? WHERE ma_phim=?',
                         (ten_phim, mo_ta, thoi_luong, ngay_khoi_chieu, ma_phim))
            conn.commit()
            flash('Thông tin phim đã được cập nhật!')
            conn.close()
            return redirect(url_for('index'))
        else:
            flash('Thông tin phim không hợp lệ!')

    conn.close()
    return render_template('edit.html', phim=phim)


# Xóa phim
@app.route('/delete', methods=['GET', 'POST'])
def delete_movie():
    if request.method == 'POST':
        ma_phim = request.form['ma_phim']

        conn = get_db_connection()
        phim = conn.execute('SELECT * FROM phim WHERE ma_phim = ?', (ma_phim,)).fetchone()

        if phim:
            conn.execute('DELETE FROM phim WHERE ma_phim = ?', (ma_phim,))
            conn.commit()
            flash('Phim đã được xóa thành công!')
        else:
            flash('Không tìm thấy mã phim này!')

        conn.close()
        return redirect(url_for('index'))

    return render_template('delete.html')


# Tìm kiếm phim
@app.route("/search", methods=["GET", "POST"])
def search_movie():
    if request.method == "POST":
        ma_phim = request.form.get("ma_phim")
        conn = get_db_connection()
        phim = conn.execute("SELECT * FROM phim WHERE ma_phim = ?", (ma_phim,)).fetchone()
        conn.close()

        if phim:
            return render_template("search_result.html",
                                   phim=Phim(phim['ma_phim'], phim['ten_phim'], phim['mo_ta'], phim['thoi_luong'],
                                             phim['ngay_khoi_chieu']))
        else:
            return render_template("search_result.html", phim=None)

    return render_template("search.html")


if __name__ == '__main__':
    app.run(debug=True)
