from app import create_app
from extensions import db
from models import User

app = create_app()
with app.app_context():
    u = User(email="admin@example.com", role="admin")
    u.set_password("password123")
    db.session.add(u)
    db.session.commit()
    print("Created admin:", u.email)
