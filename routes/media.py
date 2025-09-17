from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Media, User
from werkzeug.utils import secure_filename
import os

media_bp = Blueprint('media', __name__, url_prefix='/api/media')
ALLOWED = {"png","jpg","jpeg","gif","mp4","webm","mp3"}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED

@media_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_media():
    current_app.logger.info("Upload media request received")
    identity = get_jwt_identity()
    current_app.logger.info(f"User identity: {identity}")
    user = User.query.get(identity.get("id"))
    if not user or user.role != "admin":
        current_app.logger.error("Forbidden: user not admin")
        return jsonify({"error": "Forbidden"}), 403

    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    f = request.files['file']
    if f.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    if f and allowed_file(f.filename):
        filename = secure_filename(f.filename)
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        save_path = os.path.join(upload_folder, filename)
        try:
            f.save(save_path)
            current_app.logger.info(f"File saved successfully: {save_path}")
        except Exception as e:
            current_app.logger.error(f"File save error: {e}")
            return jsonify({"error": "Failed to save file"}), 500

        description = request.form.get('description', '')

        m = Media(filename=filename, filepath=f"/uploads/{filename}", description=description, uploaded_by=user.id)
        db.session.add(m)
        db.session.commit()
        current_app.logger.info(f"Media uploaded successfully: {m.id}")
        return jsonify({"media": m.to_dict()}), 201

    return jsonify({"error": "File type not allowed"}), 400


@media_bp.route('/list', methods=['GET'])
@jwt_required()
def list_media():
    items = Media.query.order_by(Media.created_at.desc()).all()
    return jsonify({"media": [m.to_dict() for m in items]}), 200


@media_bp.route('/public/list', methods=['GET'])
def public_list_media():
    items = Media.query.order_by(Media.created_at.desc()).all()
    return jsonify({"media": [m.to_dict() for m in items]}), 200


@media_bp.route('/<int:media_id>', methods=['DELETE'])
@jwt_required()
def delete_media(media_id):
    identity = get_jwt_identity()
    user = User.query.get(identity.get("id"))
    if not user or user.role != "admin":
        return jsonify({"error": "Forbidden"}), 403

    m = Media.query.get(media_id)
    if not m:
        return jsonify({"error": "Not found"}), 404

    # delete file from disk (optional)
    try:
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], m.filename)
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        current_app.logger.error("Delete file error: %s", e)

    db.session.delete(m)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200
