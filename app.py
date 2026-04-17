from flask import Flask, render_template, request
import sqlite3
import os

app = Flask(__name__)

# ระบุตำแหน่งไฟล์ฐานข้อมูลให้ชัดเจน
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'cloth.db')

def get_db_connection():
    try:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"เชื่อมต่อฐานข้อมูลไม่ได้: {e}")
        return None

@app.route('/')
def index():
    conn = get_db_connection()
    if conn is None:
        return "Database Connection Error"
    # ตรวจสอบชื่อตาราง 'clothes' จากฐานข้อมูล [cite: 28, 29]
    clothes = conn.execute('SELECT * FROM clothes').fetchall()
    conn.close()
    return render_template('index.html', clothes=clothes)

@app.route('/product/<int:id>')
def product_detail(id):
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM clothes WHERE id = ?', (id,)).fetchone()
    conn.close()
    if product is None:
        return "ไม่พบสินค้า", 404
    return render_template('detail.html', product=product)

@app.route('/order/<int:id>', methods=['POST'])
def order_product(id):
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM clothes WHERE id = ?', (id,)).fetchone()
    if product and product['stock'] > 0:
        new_stock = product['stock'] - 1
        conn.execute('UPDATE clothes SET stock = ? WHERE id = ?', (new_stock, id))
        conn.commit()
        conn.close()
        return f"<h1>สั่งซื้อ {product['name']} สำเร็จ!</h1><a href='/'>กลับหน้าแรก</a>"
    conn.close()
    return "ขออภัย สินค้าหมด", 400

# --- แก้ไขส่วนนี้เพื่อให้รันและเห็น Error ---
if __name__ == '__main__':
    print("Server กำลังเริ่มต้นที่ http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)
