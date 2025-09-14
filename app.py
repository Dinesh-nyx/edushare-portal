from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session, send_file, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import sqlite3
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///notes_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = '/var/www/notes'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # 'admin' or 'student'
    full_name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with notes
    notes = db.relationship('Note', backref='author_user', lazy=True)

class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(50), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer)
    file_type = db.Column(db.String(50))
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    download_count = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)
    rating_count = db.Column(db.Integer, default=0)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationship with ratings
    ratings = db.relationship('Rating', backref='note', lazy=True)

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    note_id = db.Column(db.Integer, db.ForeignKey('note.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Ensure one rating per user per note
    __table_args__ = (db.UniqueConstraint('note_id', 'user_id', name='unique_user_note_rating'),)

# Authentication decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['username', 'email', 'password', 'full_name', 'role']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    # Validate role
    if data['role'] not in ['admin', 'student']:
        return jsonify({'error': 'Invalid role'}), 400
    
    # Create new user
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password']),
        full_name=data['full_name'],
        role=data['role']
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password are required'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if user and check_password_hash(user.password_hash, data['password']):
        session['user_id'] = user.id
        session['username'] = user.username
        session['role'] = user.role
        session['full_name'] = user.full_name
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'full_name': user.full_name,
                'role': user.role
            }
        }), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/notes', methods=['GET'])
def get_notes():
    # Get query parameters
    search = request.args.get('search', '')
    subject = request.args.get('subject', '')
    semester = request.args.get('semester', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    
    # Build query
    query = Note.query
    
    if search:
        query = query.filter(
            db.or_(
                Note.title.contains(search),
                Note.description.contains(search),
                User.full_name.contains(search)
            )
        )
    
    if subject:
        query = query.filter(Note.subject == subject)
    
    if semester:
        query = query.filter(Note.semester == int(semester))
    
    # Join with User table for author information
    query = query.join(User, Note.author_id == User.id)
    
    # Pagination
    notes = query.order_by(Note.upload_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Format response
    notes_data = []
    for note in notes.items:
        notes_data.append({
            'id': note.id,
            'title': note.title,
            'subject': note.subject,
            'semester': note.semester,
            'description': note.description,
            'author': note.author_user.full_name,
            'upload_date': note.upload_date.isoformat(),
            'download_count': note.download_count,
            'rating': note.rating,
            'rating_count': note.rating_count,
            'file_type': note.file_type,
            'file_size': note.file_size
        })
    
    return jsonify({
        'notes': notes_data,
        'total': notes.total,
        'pages': notes.pages,
        'current_page': page,
        'has_next': notes.has_next,
        'has_prev': notes.has_prev
    })

@app.route('/api/notes', methods=['POST'])
@login_required
def upload_note():
    # Check if file is present
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Get form data
    title = request.form.get('title')
    subject = request.form.get('subject')
    semester = request.form.get('semester')
    description = request.form.get('description', '')
    
    # Validate required fields
    if not all([title, subject, semester]):
        return jsonify({'error': 'Title, subject, and semester are required'}), 400
    
    # Validate file type
    allowed_extensions = {'.pdf', '.doc', '.docx', '.txt', '.ppt', '.pptx'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        return jsonify({'error': 'File type not allowed'}), 400
    
    # Secure filename and create file path
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    
    # Save file
    file.save(file_path)
    
    # Create note record
    note = Note(
        title=title,
        subject=subject,
        semester=int(semester),
        description=description,
        filename=filename,
        file_path=file_path,
        file_size=os.path.getsize(file_path),
        file_type=file_ext[1:].upper(),
        author_id=session['user_id']
    )
    
    db.session.add(note)
    db.session.commit()
    
    return jsonify({
        'message': 'Note uploaded successfully',
        'note_id': note.id
    }), 201

@app.route('/api/notes/<int:note_id>/download', methods=['GET'])
def download_note(note_id):
    note = Note.query.get_or_404(note_id)
    
    # Increment download count
    note.download_count += 1
    db.session.commit()
    
    # Check if file exists
    if not os.path.exists(note.file_path):
        abort(404)
    
    return send_file(
        note.file_path,
        as_attachment=True,
        download_name=note.filename
    )

@app.route('/api/notes/<int:note_id>/rate', methods=['POST'])
@login_required
def rate_note(note_id):
    data = request.get_json()
    rating_value = data.get('rating')
    
    if not rating_value or not (1 <= rating_value <= 5):
        return jsonify({'error': 'Rating must be between 1 and 5'}), 400
    
    note = Note.query.get_or_404(note_id)
    
    # Check if user already rated this note
    existing_rating = Rating.query.filter_by(
        note_id=note_id, 
        user_id=session['user_id']
    ).first()
    
    if existing_rating:
        # Update existing rating
        old_rating = existing_rating.rating
        existing_rating.rating = rating_value
        
        # Update note's average rating
        total_rating = (note.rating * note.rating_count) - old_rating + rating_value
        note.rating = total_rating / note.rating_count
    else:
        # Create new rating
        rating = Rating(
            note_id=note_id,
            user_id=session['user_id'],
            rating=rating_value
        )
        db.session.add(rating)
        
        # Update note's average rating
        total_rating = (note.rating * note.rating_count) + rating_value
        note.rating_count += 1
        note.rating = total_rating / note.rating_count
    
    db.session.commit()
    
    return jsonify({
        'message': 'Rating submitted successfully',
        'average_rating': round(note.rating, 1),
        'rating_count': note.rating_count
    })

@app.route('/api/user/notes', methods=['GET'])
@login_required
def get_user_notes():
    notes = Note.query.filter_by(author_id=session['user_id']).order_by(Note.upload_date.desc()).all()
    
    notes_data = []
    for note in notes:
        notes_data.append({
            'id': note.id,
            'title': note.title,
            'subject': note.subject,
            'semester': note.semester,
            'description': note.description,
            'upload_date': note.upload_date.isoformat(),
            'download_count': note.download_count,
            'rating': note.rating,
            'rating_count': note.rating_count,
            'file_type': note.file_type
        })
    
    return jsonify({'notes': notes_data})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    total_notes = Note.query.count()
    total_users = User.query.count()
    total_downloads = db.session.query(db.func.sum(Note.download_count)).scalar() or 0
    
    # Get subject counts
    subject_counts = db.session.query(
        Note.subject, 
        db.func.count(Note.id)
    ).group_by(Note.subject).all()
    
    subjects = {subject: count for subject, count in subject_counts}
    
    return jsonify({
        'total_notes': total_notes,
        'total_users': total_users,
        'total_downloads': total_downloads,
        'subjects': subjects
    })

@app.route('/api/user/profile', methods=['GET'])
@login_required
def get_user_profile():
    user = User.query.get(session['user_id'])
    user_notes = Note.query.filter_by(author_id=user.id).all()
    
    total_uploads = len(user_notes)
    total_downloads = sum(note.download_count for note in user_notes)
    avg_rating = sum(note.rating for note in user_notes) / len(user_notes) if user_notes else 0
    
    return jsonify({
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'created_at': user.created_at.isoformat()
        },
        'stats': {
            'total_uploads': total_uploads,
            'total_downloads': total_downloads,
            'average_rating': round(avg_rating, 1)
        }
    })

# Admin routes
@app.route('/api/admin/users', methods=['GET'])
@admin_required
def get_all_users():
    users = User.query.all()
    users_data = []
    
    for user in users:
        users_data.append({
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'created_at': user.created_at.isoformat(),
            'notes_count': len(user.notes)
        })
    
    return jsonify({'users': users_data})

@app.route('/api/admin/notes', methods=['DELETE'])
@admin_required
def delete_note():
    data = request.get_json()
    note_id = data.get('note_id')
    
    if not note_id:
        return jsonify({'error': 'Note ID is required'}), 400
    
    note = Note.query.get_or_404(note_id)
    
    # Delete file from filesystem
    if os.path.exists(note.file_path):
        os.remove(note.file_path)
    
    # Delete from database
    db.session.delete(note)
    db.session.commit()
    
    return jsonify({'message': 'Note deleted successfully'})

# Initialize database
def create_tables():
    with app.app_context():
        db.create_all()
        
        # Create default admin user if it doesn't exist
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@edushare.com',
                password_hash=generate_password_hash('admin123'),
                full_name='System Administrator',
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: username='admin', password='admin123'")

# Initialize database when app starts
create_tables()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
