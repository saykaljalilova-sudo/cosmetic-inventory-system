
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import qrcode
import os

app = Flask(__name__)

DB_NAME = 'inventory.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            brand TEXT,
            price REAL,
            quantity INTEGER,
            qr_path TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM products")
    products = cur.fetchall()
    conn.close()
    return render_template('index.html', products=products)

@app.route('/add', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        brand = request.form['brand']
        price = request.form['price']
        quantity = request.form['quantity']

        qr_data = f"{name} | {brand} | {category}"
        img = qrcode.make(qr_data)

        qr_filename = f"{name.replace(' ', '_')}.png"
        qr_path = os.path.join('static', qr_filename)
        img.save(qr_path)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute('''
            INSERT INTO products (name, category, brand, price, quantity, qr_path)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, category, brand, price, quantity, qr_path))

        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    return render_template('add.html')

@app.route('/delete/<int:product_id>')
def delete_product(product_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

import os

init_db()

if name == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
