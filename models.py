from datetime import datetime
from extensions import db, bcrypt

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode()

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {"id": self.id, "email": self.email, "role": self.role}


class Media(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(255), nullable=False)  # relative path or URL
    description = db.Column(db.Text, nullable=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    uploader = db.relationship('User', backref='media')

    def to_dict(self):
        return {"id": self.id, "filename": self.filename, "filepath": self.filepath, "description": self.description, "uploaded_by": self.uploaded_by, "created_at": self.created_at.isoformat()}


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    service = db.Column(db.String(255), nullable=False)
    other_service = db.Column(db.Text, nullable=True)
    date = db.Column(db.Date, nullable=True)
    location = db.Column(db.String(255), nullable=True)
    hours = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=False)
    pricing = db.Column(db.String(50), nullable=True)
    contact_method = db.Column(db.String(10), nullable=False)  # 'email' or 'call'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "service": self.service,
            "other_service": self.other_service,
            "date": self.date.isoformat() if self.date else None,
            "location": self.location,
            "hours": self.hours,
            "description": self.description,
            "pricing": self.pricing,
            "contactMethod": self.contact_method,
            "created_at": self.created_at.isoformat()
        }


class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=False)
    organization = db.Column(db.String(255), nullable=True)
    service = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=True)
    contact_method = db.Column(db.String(20), nullable=True)  # 'email', 'phone', 'whatsapp'
    preferred_time = db.Column(db.String(20), nullable=True)  # 'morning', 'afternoon', 'evening', 'anytime'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "organization": self.organization,
            "service": self.service,
            "message": self.message,
            "contactMethod": self.contact_method,
            "preferredTime": self.preferred_time,
            "created_at": self.created_at.isoformat()
        }


class Setting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "updated_at": self.updated_at.isoformat()
        }
