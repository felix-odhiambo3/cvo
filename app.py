from flask import Flask, send_from_directory, jsonify
from config import DevConfig, ProdConfig
from extensions import db, migrate, bcrypt, jwt
from routes.auth import auth_bp
from routes.media import media_bp
from routes.bookings import bookings_bp
from models import User, Media, Booking  # Import models for migration
from flask_cors import CORS
import os
import logging
from logging.handlers import RotatingFileHandler


def create_app():
    app = Flask(__name__)

    # Pick config based on environment
    if os.getenv("FLASK_ENV") == "production":
        app.config.from_object(ProdConfig)
    else:
        app.config.from_object(DevConfig)

    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": app.config['CORS_ORIGIN']}})

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(media_bp)
    app.register_blueprint(bookings_bp)
    from routes.contacts import contacts_bp
    app.register_blueprint(contacts_bp)
    from routes.events import events_bp
    app.register_blueprint(events_bp)

    # --- Logging setup ---
    if not os.path.exists("logs"):
        os.mkdir("logs")

    file_handler = RotatingFileHandler("logs/flask.log", maxBytes=10240, backupCount=10)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s [in %(pathname)s:%(lineno)d]")
    )
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info("Flask startup")

    # ✅ Health route
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    # Serve uploaded files
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    return app
