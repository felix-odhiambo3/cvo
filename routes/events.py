from flask import Blueprint, request, jsonify
from extensions import db
from models import User
from datetime import datetime

events_bp = Blueprint('events', __name__, url_prefix='/api/events')

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'date': self.date.isoformat(),
            'location': self.location,
            'created_at': self.created_at.isoformat()
        }

@events_bp.route('/', methods=['GET'])
def get_events():
    events = Event.query.order_by(Event.date.asc()).all()
    return jsonify([event.to_dict() for event in events])

@events_bp.route('/', methods=['POST'])
def add_event():
    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    date_str = data.get('date')
    location = data.get('location')

    if not title or not date_str:
        return jsonify({'error': 'Title and date are required'}), 400

    try:
        date = datetime.fromisoformat(date_str)
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400

    event = Event(title=title, description=description, date=date, location=location)
    db.session.add(event)
    db.session.commit()
    return jsonify(event.to_dict()), 201

@events_bp.route('/<int:event_id>', methods=['PUT'])
def update_event(event_id):
    event = Event.query.get_or_404(event_id)
    data = request.get_json()
    event.title = data.get('title', event.title)
    event.description = data.get('description', event.description)
    date_str = data.get('date')
    if date_str:
        try:
            event.date = datetime.fromisoformat(date_str)
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    event.location = data.get('location', event.location)
    db.session.commit()
    return jsonify(event.to_dict())

@events_bp.route('/<int:event_id>', methods=['DELETE'])
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    return jsonify({'message': 'Event deleted'})
