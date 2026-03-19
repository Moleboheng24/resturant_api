from flask import Blueprint, request, jsonify
from database import get_connection
from auth_utils import generate_token
import hashlib

auth_bp = Blueprint('auth', __name__)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not name or not email or not password:
        return jsonify({'error': 'Name, email, and password are required.'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters.'}), 400

    conn = get_connection()
    cursor = conn.cursor()

    existing = cursor.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
    if existing:
        conn.close()
        return jsonify({'error': 'An account with this email already exists.'}), 409

    hashed = hash_password(password)
    cursor.execute('INSERT INTO users (name, email, password) VALUES (?, ?, ?)', (name, email, hashed))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    token = generate_token(user_id)
    return jsonify({
        'message': f'Welcome, {name}! Your account has been created.',
        'token': token
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400

    conn = get_connection()
    cursor = conn.cursor()
    user = cursor.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()

    if not user or user['password'] != hash_password(password):
        return jsonify({'error': 'Invalid email or password.'}), 401

    token = generate_token(user['id'])
    return jsonify({
        'message': f'Welcome back, {user["name"]}!',
        'token': token
    }), 200
# ```

# ---

# ### Your folder should now look like this:
# ```
# restaurant-api/
# ├── database.py
# ├── auth_utils.py
# ├── routes/
# │   ├── __init__.py
# │   └── auth.py
# └── restaurant.db