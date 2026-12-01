from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash,check_password_hash
app = Flask(__name__)
DB = Path(__file__).with_name('foodrescue.db')

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS food (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, quantity TEXT NOT NULL, location TEXT NOT NULL, contact TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, status TEXT NOT NULL DEFAULT 'Available')''')
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL)
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS food_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL
            )
        """)
@app.get('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')
@app.get('/api/food')
def list_food():
    with connect() as db:
        rows = db.execute('SELECT id,name,quantity,location,status FROM food ORDER BY id DESC').fetchall()
    return jsonify([dict(row) for row in rows])

@app.post('/api/food')
def add_food():
    data = request.get_json(silent=True) or {}
    fields = ['name', 'quantity', 'location', 'contact']
    if any(not isinstance(data.get(k), str) or not data[k].strip() or len(data[k]) > 120 for k in fields):
        return jsonify(error='Complete all fields (max 120 characters each).'), 400
    with connect() as db:
        db.execute('INSERT INTO food (name,quantity,location,contact) VALUES (?,?,?,?)', tuple(data[k].strip() for k in fields))
    return jsonify(message='Food listing added'), 201

@app.post('/api/food/<int:food_id>/request')
def request_food(food_id):
    data = request.get_json(silent=True) or {}
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    if not name or not phone:
        return jsonify(error="Name and phone number required"), 400
    with connect() as db:
        result = db.execute("UPDATE food SET status='Requested' WHERE id=? AND status='Available'", (food_id,))
        if result.rowcount:
            db.execute("INSERT INTO food_requests (food_id, name, phone) VALUES (?, ?, ?)", (food_id, name, phone))
    if not result.rowcount:
        return jsonify(error='Listing not found or already requested'), 409
    return jsonify(message='Request recorded. Please coordinate collection through the organizer.')
@app.route('/register', methods=['GET', 'POST'])
def register_user():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        try:
            with connect() as db:
                db.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, password)
                )
            return "Registration successful!"
        except sqlite3.IntegrityError:
            return "Email already registered!"

    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        with connect() as db:
            user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user['password'], password):
            return redirect('/')
        return "Invalid email or password!"            
    return render_template('login.html')     
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
