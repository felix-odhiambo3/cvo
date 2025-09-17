from flask import Blueprint, request, jsonify, current_app
from extensions import db
from models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

auth_bp = Blueprint('auth', __name__, url_prefix='/api')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    current_app.logger.info(f"Login request data: {data}")
    email = data.get('email')
    password = data.get('password')
    current_app.logger.info(f"Email: {email}, Password: {'*' * len(password) if password else None}")
    if not email or not password:
        current_app.logger.error("Missing email or password")
        return jsonify({"error": "Email and password required"}), 400

    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        current_app.logger.info(f"Login successful for user: {user.id}")
        # identity can be any json-serializable value; we'll include id & role
        access_token = create_access_token(identity={"id": user.id, "role": user.role})
        return jsonify({"token": access_token, "user": user.to_dict()}), 200

    current_app.logger.error("Invalid credentials")
    return jsonify({"error": "Invalid credentials"}), 401


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    identity = get_jwt_identity()  # will be {"id": .., "role": ..}
    user = User.query.get(identity.get("id"))
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": user.to_dict()}), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    current_app.logger.info("Registration request received")
    data = request.get_json() or {}
    current_app.logger.info(f"Request data: {data}")
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        current_app.logger.error("Missing email or password")
        return jsonify({"error": "Email and password required"}), 400

    if User.query.filter_by(email=email).first():
        current_app.logger.error(f"User already exists: {email}")
        return jsonify({"error": "Email already registered"}), 400

    current_app.logger.info(f"Creating user: {email}")
    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    current_app.logger.info(f"User created successfully with ID: {user.id}")

    # Generate JWT token for auto-login after registration
    access_token = create_access_token(identity={"id": user.id, "role": user.role})
    current_app.logger.info(f"JWT token generated for user: {user.id}")

    response_data = {
        "message": "User registered successfully",
        "token": access_token,
        "user": user.to_dict()
    }
    current_app.logger.info(f"Sending response: {response_data}")
    return jsonify(response_data), 201
