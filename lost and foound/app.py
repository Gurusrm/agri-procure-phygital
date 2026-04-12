import os
import secrets
import socket
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, abort, session
from flask_sqlalchemy import SQLAlchemy
from utils import generate_qr_code

app = Flask(__name__)
# Secure key for session management
app.secret_key = secrets.token_hex(16)
ADMIN_PASSWORD = "admin123"

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'lost_and_found.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Middleware ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Helper to get Local IP ---
def get_local_ip():
    try:
        # Connect to a public DNS server to find the interface used for internet
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

# --- Models ---
class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    secret_marks = db.Column(db.String(200), nullable=False) # Hidden from public
    status = db.Column(db.String(20), default='Lost') # 'Lost' or 'Resolved'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    qr_code_path = db.Column(db.String(200))
    
    # Post-Scan / Resolution details
    claimed_by = db.Column(db.String(100)) # Name/ID of student who claimed it
    resolution_notes = db.Column(db.String(200))

    def __repr__(self):
        return f'<Ticket {self.id} - {self.category}>'

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == ADMIN_PASSWORD:
            session['logged_in'] = True
            flash('Welcome back, Admin.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid password.', 'error')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/student/dashboard')
def student_dashboard():
    return render_template('student_dashboard.html')

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    return render_template('admin_dashboard.html')

@app.route('/admin/claimed_items')
@login_required
def claimed_items():
    # Query for all resolved tickets
    resolved_tickets = Ticket.query.filter_by(status='Resolved').order_by(Ticket.timestamp.desc()).all()
    return render_template('claimed_items.html', tickets=resolved_tickets)

@app.route('/report', methods=['GET', 'POST'])
def report():
    if request.method == 'POST':
        category = request.form.get('category')
        description = request.form.get('description')
        secret_marks = request.form.get('secret_marks')

        if not category or not description or not secret_marks:
            flash('All fields are required!', 'error')
            return redirect(url_for('report'))

        # Create Ticket
        new_ticket = Ticket(
            category=category,
            description=description,
            secret_marks=secret_marks
        )
        db.session.add(new_ticket)
        db.session.commit()

        # Generate QR Code
        # Use Local IP for the Verification URL so phones can access it
        local_ip = get_local_ip()
        
        # If running on standard port 5000
        verification_url = f"https://{local_ip}:5000" + url_for('verify_ticket', ticket_id=new_ticket.id)
        
        qr_filename = f"ticket_{new_ticket.id}.png"
        qr_path = os.path.join('static', 'qr_codes', qr_filename)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(qr_path), exist_ok=True)
        
        generate_qr_code(verification_url, qr_path)

        # Update ticket with QR path relative to static folder
        new_ticket.qr_code_path = f"qr_codes/{qr_filename}"
        db.session.commit()

        return redirect(url_for('view_ticket', ticket_id=new_ticket.id))
    
    return render_template('report.html')

@app.route('/ticket/<int:ticket_id>')
def view_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    return render_template('ticket.html', ticket=ticket)

@app.route('/feed')
def feed():
    # Show only lost items, hide secret marks
    tickets = Ticket.query.filter_by(status='Lost').order_by(Ticket.timestamp.desc()).all()
    return render_template('feed.html', tickets=tickets)

@app.route('/verify/<int:ticket_id>')
@login_required
def verify_ticket(ticket_id):
    # This is the "Security Scan" view
    ticket = Ticket.query.get_or_404(ticket_id)
    return render_template('verify.html', ticket=ticket)

@app.route('/close/<int:ticket_id>', methods=['POST'])
@login_required
def close_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Capture claim details
    ticket.status = 'Resolved'
    ticket.claimed_by = request.form.get('claimed_by', 'Unknown')
    ticket.resolution_notes = request.form.get('resolution_notes', '')
    
    db.session.commit()
    flash(f'Ticket closed. Item claimed by {ticket.claimed_by}.', 'success')
    return redirect(url_for('feed'))

# --- Helper to init DB ---
def init_db():
    with app.app_context():
        db.create_all()

if __name__ == '__main__':
    if not os.path.exists('lost_and_found.db'):
        print("Creating database...")
        init_db()
    
    local_ip = get_local_ip()
    print(f" * Server starting on https://0.0.0.0:5000")
    print(f" * Access from other devices at https://{local_ip}:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True, ssl_context='adhoc')
