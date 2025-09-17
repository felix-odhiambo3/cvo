from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Booking, User
from datetime import datetime

bookings_bp = Blueprint('bookings', __name__, url_prefix='/api')

@bookings_bp.route('/bookings', methods=['POST'])
def create_booking():
    current_app.logger.info(f"Booking request data: {request.get_json()}")
    data = request.get_json()
    if not data:
        current_app.logger.error("No data provided in booking request")
        return jsonify({'error': 'No data provided'}), 400

    required_fields = ['name', 'email', 'phone', 'service', 'description', 'contactMethod']
    for field in required_fields:
        if field not in data or not data[field]:
            current_app.logger.error(f"Missing required field: {field}")
            return jsonify({'error': f'{field} is required'}), 400

    try:
        booking = Booking(
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            service=data['service'],
            other_service=data.get('otherService'),
            date=datetime.strptime(data['date'], '%Y-%m-%d').date() if data.get('date') and data['date'] else None,
            location=data.get('location'),
            hours=int(data['hours']) if data.get('hours') and data['hours'] else None,
            description=data['description'],
            pricing=data.get('pricing'),
            contact_method=data['contactMethod']
        )
        db.session.add(booking)
        db.session.commit()
        current_app.logger.info(f"Booking created successfully with ID: {booking.id}")
        return jsonify({'message': 'Booking submitted successfully', 'id': booking.id}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to create booking: {str(e)}", exc_info=True)
        return jsonify({'error': 'Failed to create booking', 'details': str(e)}), 500

@bookings_bp.route('/bookings', methods=['GET'])
@jwt_required()
def get_bookings():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if not user or user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return jsonify([b.to_dict() for b in bookings]), 200
