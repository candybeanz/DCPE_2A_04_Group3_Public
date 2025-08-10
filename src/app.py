import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, jsonify   
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
import bcrypt
import os




# Flask app setup
app = Flask(__name__, static_folder='static')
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
        
        if user and verify(password, user[2]):  # user[2] is the hashed password
            user_obj = User(user[0], user[1], user[3])
            login_user(user_obj)
            conn.close()
            return redirect(url_for('customer_dashboard'))
        
        # Try AdminUsers table
        cursor.execute("SELECT * FROM AdminUsers WHERE username = %s", (username,))
        admin = cursor.fetchone()
        
        if admin and verify(password, admin[2]):  # admin[2] is the hashed password
            admin_obj = AdminUser(admin[0], admin[1], admin[3])
            login_user(admin_obj)
            conn.close()
            return redirect(url_for('admin_dashboard'))

        conn.close()
        return redirect(url_for('incorrect_login'))  # Redirect to error page if login fails

    return render_template('login.html')

@app.route('/incorrect_login')
def incorrect_login():
    return render_template('incorrect_login.html')



# Customer dashboard
@app.route('/customer')
@login_required
def customer_dashboard():
    if current_user.role != 'customer':
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Drinks")
    drinks = cursor.fetchall()
    conn.close()
    return render_template('customer_dashboard.html', drinks=drinks)

@app.route('/purchase/<int:drink_id>')
@login_required
def purchase_drink(drink_id):
    if current_user.role != 'customer':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Drinks WHERE drink_id = %s", (drink_id,))
    drink = cursor.fetchone()
    
    if not drink or drink['quantity'] <= 0:
        return redirect(url_for('customer_dashboard'))  # Go back if the drink is out of stock
    
    # Proceed to the payment page
    return render_template('pay.html', drink=drink)



@app.route('/api/purchase', methods=['POST'])
def api_purchase():
    data = request.get_json(silent=True) or {}
    drink_id = data.get('drink_id')

    if not drink_id:
        return jsonify(ok=False, error="missing_drink_id"), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

   
    cursor.execute("""
        UPDATE Drinks
        SET quantity = quantity - 1
        WHERE drink_id = %s AND quantity > 0
    """, (drink_id,))
    conn.commit()

    if cursor.rowcount == 0:

        cursor.execute("SELECT quantity FROM Drinks WHERE drink_id = %s", (drink_id,))
        row = cursor.fetchone()
        remaining = row['quantity'] if row else 0
        conn.close()
        return jsonify(ok=False, error="out_of_stock", remaining=remaining), 409

    
    cursor.execute("""
        SELECT Drinks.*, DrinkImages.qrcode_url
        FROM Drinks
        LEFT JOIN DrinkImages ON Drinks.drink_id = DrinkImages.drink_id
        WHERE Drinks.drink_id = %s
    """, (drink_id,))
    drink = cursor.fetchone()
    conn.close()
    return jsonify(ok=True, drink=drink)






@app.route('/pay/<int:drink_id>', methods=['POST'])
@login_required
def pay_for_drink(drink_id):
    if current_user.role != 'customer':
        return redirect(url_for('login'))
    
    # Use dictionary=True to return rows as dictionaries
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)  # Ensure results are dictionaries
    
    cursor.execute("""
    SELECT Drinks.*, DrinkImages.qrcode_url
    FROM Drinks
    LEFT JOIN DrinkImages ON Drinks.drink_id = DrinkImages.drink_id
    WHERE Drinks.drink_id = %s
""", (drink_id,))

    drink = cursor.fetchone()  # Fetch one row (it will be a dictionary now)
    
    if drink and drink['quantity'] > 0:
        # Decrease the quantity by 1
        cursor.execute("UPDATE Drinks SET quantity = quantity - 1 WHERE drink_id = %s", (drink_id,))
        conn.commit()
        conn.close()
        return render_template('confirmation.html', drink=drink)
    
    conn.close()
    return redirect(url_for('customer_dashboard'))  # Redirect if something goes wrong


    




# Admin dashboard
@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    if current_user.role != 'Technician':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        # Admin updating drink qty
        drink_id = request.form['drink_id']
        new_qty = int(request.form['qty'])
        cursor.execute("UPDATE Drinks SET quantity = %s WHERE drink_id = %s", (new_qty, drink_id))
        conn.commit()

    cursor.execute("SELECT * FROM Drinks")
    drinks = cursor.fetchall()
    conn.close()
    
    # Placeholder for getting temp and camera images from RPi
    temp = 25.0  # Example temp
    image_directory = '/home/pi/ET0735/Grp3/Kester2/static/images/' 
    last_five_images = get_last_five_images(image_directory)

    images = [f'images/{img}' for img in last_five_images]


    # Add the images to the list for Flask to serve them
   

    return render_template('admin_dashboard.html', drinks=drinks, temp=temp, images=images)


def get_last_five_images(image_directory):
    images = [f for f in os.listdir(image_directory) if f.endswith('.jpg')]
    images.sort(key=lambda x: os.path.getmtime(os.path.join(image_directory, x)), reverse=True)
    return images[:5]

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
