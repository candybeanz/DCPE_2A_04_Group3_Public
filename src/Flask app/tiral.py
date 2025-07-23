import mysql.connector
from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
import bcrypt

# Flask app setup
app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this!

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host='mysql-vending123.alwaysdata.net',
        user='423246',
        password='xttgByQA24Qc6nP',
        database='vending123_db'
    )

# User classes
class User(UserMixin):
    def __init__(self, user_id, username, role):
        self.id =f"user_{user_id}"
        self.username = username
        self.role = role

class AdminUser(UserMixin):
    def __init__(self, admin_id, username, role):
        self.id = f"admin_{admin_id}"
        self.username = username
        self.role = role

# Bcrypt password check
def verify(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

# Flask-Login user loader (for both users)
@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    if user_id.startswith("user_"):
        actual_id = user_id.replace("user_", "")
        cursor.execute("SELECT * FROM Users WHERE user_id = %s", (actual_id,))
        user = cursor.fetchone()
        conn.close()
        if user:
            return User(user[0], user[1], user[3])
    elif user_id.startswith("admin_"):
        actual_id = user_id.replace("admin_", "")
        cursor.execute("SELECT * FROM AdminUsers WHERE admin_id = %s", (actual_id,))
        admin = cursor.fetchone()
        conn.close()
        if admin:
            return AdminUser(admin[0], admin[1], admin[3])
    else:
        conn.close()
        return None



# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        # Try Users table
        cursor.execute("SELECT * FROM Users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if user and verify(password, user[2]):
            user_obj = User(user[0], user[1], user[3])
            login_user(user_obj)
            conn.close()
            return redirect(url_for('customer_dashboard'))
        # Try AdminUsers table
        cursor.execute("SELECT * FROM AdminUsers WHERE username = %s", (username,))
        admin = cursor.fetchone()
        if admin and verify(password, admin[2]):
            admin_obj = AdminUser(admin[0], admin[1], admin[3])
            login_user(admin_obj)
            conn.close()
            return redirect(url_for('admin_dashboard'))

        conn.close()
        return 'Incorrect username or password', 401

    return render_template('login.html')

# Customer dashboard
@app.route('/customer')
@login_required
def customer_dashboard():
    if current_user.role != 'customer':
        return redirect(url_for('login'))
    return render_template('customer_dashboard.html')

# Admin dashboard
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'Technician':
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html')

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
