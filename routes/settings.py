from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Setting, User

settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')

@settings_bp.route('/maintenance', methods=['GET'])
@jwt_required()
def get_maintenance_mode():
    identity = get_jwt_identity()
    user = User.query.get(identity.get("id"))
    if not user or user.role != "admin":
        return jsonify({"error": "Forbidden"}), 403

    setting = Setting.query.filter_by(key='maintenance_mode').first()
    is_enabled = setting.value == 'true' if setting else False
    return jsonify({"enabled": is_enabled}), 200

@settings_bp.route('/maintenance', methods=['POST'])
@jwt_required()
def set_maintenance_mode():
    identity = get_jwt_identity()
    user = User.query.get(identity.get("id"))
    if not user or user.role != "admin":
        return jsonify({"error": "Forbidden"}), 403

    data = request.get_json()
    enabled = data.get('enabled', False)

    setting = Setting.query.filter_by(key='maintenance_mode').first()
    if not setting:
        setting = Setting(key='maintenance_mode', value='true' if enabled else 'false')
        db.session.add(setting)
    else:
        setting.value = 'true' if enabled else 'false'

    db.session.commit()
    return jsonify({"message": "Maintenance mode updated", "enabled": enabled}), 200

@settings_bp.route('/public/maintenance', methods=['GET'])
def check_maintenance_mode():
    setting = Setting.query.filter_by(key='maintenance_mode').first()
    is_enabled = setting.value == 'true' if setting else False
    return jsonify({"enabled": is_enabled}), 200
