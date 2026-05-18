from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'palmnet_secret_key'


# Initialize Database
def init_db():
    conn = sqlite3.connect('collection.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS collections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shop_name TEXT,
            date TEXT,
            amount REAL,
            payment_type TEXT
        )
    ''')
    conn.commit()
    conn.close()


# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == '....':
            session['logged_in'] = True
            return redirect('/')
        else:
            return "Invalid Credentials"

    return render_template('login.html')


# Logout Route
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect('/login')


# Home Page
@app.route('/', methods=['GET'])
def index():
    if not session.get('logged_in'):
        return redirect('/login')

    selected_date = request.args.get('date')

    conn = sqlite3.connect('collection.db')
    c = conn.cursor()

    if selected_date:
        c.execute("SELECT * FROM collections WHERE date=?", (selected_date,))
        data = c.fetchall()

        c.execute("SELECT SUM(amount) FROM collections WHERE date=?", (selected_date,))
        total = c.fetchone()[0]
        monthly_total = None
    else:
        c.execute("SELECT * FROM collections")
        data = c.fetchall()

        c.execute("SELECT SUM(amount) FROM collections")
        total = c.fetchone()[0]

        c.execute("""
            SELECT SUM(amount) FROM collections 
            WHERE strftime('%m', date) = strftime('%m', 'now')
        """)
        monthly_total = c.fetchone()[0]

    conn.close()

    return render_template('index.html',
                           data=data,
                           total=total,
                           monthly_total=monthly_total,
                           selected_date=selected_date)


# Add Collection
@app.route('/add', methods=['POST'])
def add():
    if not session.get('logged_in'):
        return redirect('/login')

    shop = request.form['shop']
    date = request.form['date']
    amount = request.form['amount']
    payment = request.form['payment']

    conn = sqlite3.connect('collection.db')
    c = conn.cursor()
    c.execute("INSERT INTO collections (shop_name, date, amount, payment_type) VALUES (?, ?, ?, ?)",
              (shop, date, amount, payment))
    conn.commit()
    conn.close()

    return redirect('/')


# Delete Collection
@app.route('/delete/<int:id>')
def delete(id):
    if not session.get('logged_in'):
        return redirect('/login')

    conn = sqlite3.connect('collection.db')
    c = conn.cursor()
    c.execute("DELETE FROM collections WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/')


import os

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
