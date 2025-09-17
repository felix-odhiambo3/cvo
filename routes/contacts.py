from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Contact
from datetime import datetime

contacts_bp = Blueprint('contacts', __name__, url_prefix='/api/contacts')

@contacts_bp.route('', methods=['POST'])
def create_contact():
    data = request.get_json()
    required_fields = ['name', 'email', 'service']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    contact = Contact(
        name=data['name'],
        phone=data.get('phone'),
        email=data['email'],
        organization=data.get('organization'),
        service=data['service'],
        message=data.get('message'),
        contact_method=data.get('contactMethod'),
        preferred_time=data.get('preferredTime'),
        created_at=datetime.utcnow()
    )
    db.session.add(contact)
    db.session.commit()
    return jsonify({"message": "Contact form submitted successfully"}), 201

@contacts_bp.route('', methods=['GET'])
@jwt_required()
def get_contacts():
    # Only allow admin users to access
    # Assuming user role is stored in JWT identity or can be fetched
    # For simplicity, fetch user role from identity
    identity = get_jwt_identity()
    if not identity or identity.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403

    contacts = Contact.query.order_by(Contact.created_at.desc()).all()
    contacts_list = [contact.to_dict() for contact in contacts]
    return jsonify(contacts_list), 200

@contacts_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_contact(id):
    identity = get_jwt_identity()
    if not identity or identity.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403

    contact = Contact.query.get_or_404(id)
    db.session.delete(contact)
    db.session.commit()
    return jsonify({"message": "Contact deleted successfully"}), 200
