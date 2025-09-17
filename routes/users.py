from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User
import secrets

users_bp = Blueprint('users', __name__, url_prefix='/api/users')

def generate_random_password(length=8):
    return secrets.token_urlsafe(length)[:length]

@users_bp.route('', methods=['GET'])
@jwt_required()
def get_users():
    identity = get_jwt_identity()
    if not identity or identity.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403

    users = User.query.all()
    users_list = [user.to_dict() for user in users]
    return jsonify(users_list), 200

@users_bp.route('/<int:id>/reset-password', methods=['POST'])
@jwt_required()
def reset_password(id):
    identity = get_jwt_identity()
    if not identity or identity.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403

    user = User.query.get_or_404(id)
    new_password = generate_random_password()
    user.set_password(new_password)
    db.session.commit()
    return jsonify({"message": "Password reset successfully", "new_password": new_password}), 200
