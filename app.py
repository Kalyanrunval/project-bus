from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_123456789'

# Database configuration
db_config = {
    'host': 'database-1.ci9wcy2ossgb.us-east-1.rds.amazonaws.com',
    'user': 'root',  # Change this to your MySQL username
    'password': 'hellobus1234',  # Change this to your MySQL password
    'database': 'bus_booking_system'
}

# Database connection function
def get_db_connection():
    return mysql.connector.connect(**db_config)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first to book tickets!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']
        
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO users (username, email, password, phone) VALUES (%s, %s, %s, %s)",
                         (username, email, hashed_password, phone))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Username or email already exists!', 'danger')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=session.get('username'))

@app.route('/search_buses', methods=['GET', 'POST'])
@login_required
def search_buses():
    buses = []
    if request.method == 'POST':
        source = request.form['source']
        destination = request.form['destination']
        travel_date = request.form['travel_date']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Search for buses on the given date
        cursor.execute("""
            SELECT * FROM buses 
            WHERE source_city = %s AND destination_city = %s 
            AND DATE(departure_time) = %s AND available_seats > 0
            ORDER BY departure_time
        """, (source, destination, travel_date))
        buses = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        if not buses:
            flash('No buses found for this route on the selected date!', 'info')
    
    return render_template('search_buses.html', buses=buses)

@app.route('/book/<int:bus_id>', methods=['GET', 'POST'])
@login_required
def book_ticket(bus_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get bus details
    cursor.execute("SELECT * FROM buses WHERE bus_id = %s", (bus_id,))
    bus = cursor.fetchone()
    
    if not bus:
        flash('Bus not found!', 'danger')
        return redirect(url_for('search_buses'))
    
    if request.method == 'POST':
        seats_to_book = int(request.form['seats'])
        
        if seats_to_book > bus['available_seats']:
            flash(f'Only {bus["available_seats"]} seats available!', 'danger')
        elif seats_to_book <= 0:
            flash('Please select at least 1 seat!', 'danger')
        else:
            total_amount = seats_to_book * bus['fare']
            
            # Create booking
            cursor.execute("""
                INSERT INTO bookings (user_id, bus_id, seats_booked, total_amount)
                VALUES (%s, %s, %s, %s)
            """, (session['user_id'], bus_id, seats_to_book, total_amount))
            
            # Update available seats
            cursor.execute("""
                UPDATE buses SET available_seats = available_seats - %s
                WHERE bus_id = %s
            """, (seats_to_book, bus_id))
            
            conn.commit()
            booking_id = cursor.lastrowid
            
            flash(f'Booking successful! Booking ID: {booking_id}', 'success')
            cursor.close()
            conn.close()
            return redirect(url_for('my_bookings'))
    
    cursor.close()
    conn.close()
    return render_template('book.html', bus=bus)

@app.route('/my_bookings')
@login_required
def my_bookings():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT b.*, bs.bus_name, bs.source_city, bs.destination_city, 
               bs.departure_time, bs.arrival_time, bs.bus_type
        FROM bookings b
        JOIN buses bs ON b.bus_id = bs.bus_id
        WHERE b.user_id = %s
        ORDER BY b.booking_date DESC
    """, (session['user_id'],))
    
    bookings = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/cancel_booking/<int:booking_id>')
@login_required
def cancel_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get booking details
    cursor.execute("SELECT * FROM bookings WHERE booking_id = %s AND user_id = %s", 
                  (booking_id, session['user_id']))
    booking = cursor.fetchone()
    
    if booking:
        # Restore seats
        cursor.execute("UPDATE buses SET available_seats = available_seats + %s WHERE bus_id = %s",
                      (booking['seats_booked'], booking['bus_id']))
        
        # Delete booking
        cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
        conn.commit()
        flash('Booking cancelled successfully!', 'success')
    else:
        flash('Booking not found!', 'danger')
    
    cursor.close()
    conn.close()
    return redirect(url_for('my_bookings'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
