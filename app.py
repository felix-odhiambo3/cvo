import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from config import DevConfig, ProdConfig
from extensions import db, migrate, bcrypt, jwt

# Import blueprints
from routes.auth import auth_bp
from routes.media import media_bp
from routes.bookings import bookings_bp
from routes.contacts import contacts_bp
from routes.events import events_bp

# Import models for migrations
from models import User, Media, Booking


def create_app():
    # ✅ Tell Flask where to find built React files
    app = Flask(__name__, static_folder="../chipukizi_frontend/dist", static_url_path="/")

    # --- Config ---
    if os.getenv("FLASK_ENV") == "production":
        app.config.from_object(ProdConfig)
    else:
        app.config.from_object(DevConfig)

    # --- Enable CORS for API routes ---
    CORS(app, resources={r"/api/*": {"origins": app.config.get("CORS_ORIGIN", "*")}})

    # --- Initialize extensions ---
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # --- Register blueprints ---
    app.register_blueprint(auth_bp)
    app.register_blueprint(media_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(contacts_bp)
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

    # --- API health check ---
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    # --- Serve uploads ---
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # --- Serve React frontend ---
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_react(path):
        if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
            return send_from_directory(app.static_folder, path)
        else:
            return send_from_directory(app.static_folder, "index.html")

    return app
