from flask import Blueprint, request, jsonify
from database import get_connection
from auth_utils import token_required

reservations_bp = Blueprint('reservations', __name__)


@reservations_bp.route('/', methods=['POST'])
@token_required
def create_reservation(current_user_id):
    data = request.get_json()

    guest_name = data.get('guest_name', '').strip()
    date = data.get('date', '').strip()
    time = data.get('time', '').strip()
    guests = data.get('guests')

    if not guest_name or not date or not time or not guests:
        return jsonify({'error': 'guest_name, date, time, and guests are required.'}), 400

    if not isinstance(guests, int) or guests < 1:
        return jsonify({'error': 'guests must be a positive number.'}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO reservations (user_id, guest_name, date, time, guests) VALUES (?, ?, ?, ?, ?)',
        (current_user_id, guest_name, date, time, guests)
    )
    conn.commit()
    reservation_id = cursor.lastrowid
    conn.close()

    return jsonify({
        'message': 'Reservation created successfully!',
        'reservation_id': reservation_id
    }), 201


@reservations_bp.route('/', methods=['GET'])
@token_required
def get_my_reservations(current_user_id):
    conn = get_connection()
    cursor = conn.cursor()
    rows = cursor.execute(
        'SELECT * FROM reservations WHERE user_id = ? ORDER BY date, time',
        (current_user_id,)
    ).fetchall()
    conn.close()

    reservations = [dict(row) for row in rows]
    return jsonify({'reservations': reservations}), 200


@reservations_bp.route('/<int:reservation_id>', methods=['GET'])
@token_required
def get_reservation(current_user_id, reservation_id):
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute(
        'SELECT * FROM reservations WHERE id = ? AND user_id = ?',
        (reservation_id, current_user_id)
    ).fetchone()
    conn.close()

    if not row:
        return jsonify({'error': 'Reservation not found.'}), 404

    return jsonify({'reservation': dict(row)}), 200


@reservations_bp.route('/<int:reservation_id>', methods=['DELETE'])
@token_required
def cancel_reservation(current_user_id, reservation_id):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute(
        'SELECT * FROM reservations WHERE id = ? AND user_id = ?',
        (reservation_id, current_user_id)
    ).fetchone()

    if not row:
        conn.close()
        return jsonify({'error': 'Reservation not found.'}), 404

    cursor.execute('UPDATE reservations SET status = ? WHERE id = ?', ('cancelled', reservation_id))
    conn.commit()
    conn.close()

    return jsonify({'message': f'Reservation {reservation_id} has been cancelled.'}), 200

    ##