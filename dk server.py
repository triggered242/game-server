import os
import json
import time
from werkzeug.utils import secure_filename
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

ADMIN_PASSWORD = "admin123"          # <-- CHANGE YOUR ADMIN PASSWORD
GAMES_DB = "games.json"
COVERS_FOLDER = os.path.join("static", "covers")
GAMES_STORAGE = os.path.join("static", "games")

os.makedirs(COVERS_FOLDER, exist_ok=True)
os.makedirs(GAMES_STORAGE, exist_ok=True)

def load_games():
    if not os.path.exists(GAMES_DB):
        return []
    with open(GAMES_DB, "r") as f:
        return json.load(f)

def save_games(games):
    with open(GAMES_DB, "w") as f:
        json.dump(games, f, indent=4)

@app.route("/")
def home():
    return jsonify({"status": "online", "service": "DK Cloud Game Server on Render"})

@app.route("/api/status")
def api_status():
    return jsonify({
        "games": load_games(),
        "config": {"ram_profile": "789 GB RAM", "fps": 60, "resolution": "1920x1080"},
        "storage": {"profile": "100 TB", "free_gb": 100000}
    })

@app.route("/static/covers/<filename>")
def serve_cover(filename):
    return send_from_directory(COVERS_FOLDER, filename)

@app.route("/static/games/<filename>")
def serve_game(filename):
    return send_from_directory(GAMES_STORAGE, filename)

@app.route("/api/upload_full_game", methods=["POST"])
def api_upload_full_game():
    if request.form.get("password") != ADMIN_PASSWORD:
        return jsonify({"status": "error", "message": "❌ Wrong Admin Password!"}), 403

    name = request.form.get("name", "").strip()
    photo = request.files.get("photo")
    game_file = request.files.get("game_file")
    manual_url = request.form.get("manual_path", "").strip()

    image_url = ""
    if photo and photo.filename:
        photo_name = f"{int(time.time())}_{secure_filename(photo.filename)}"
        photo.save(os.path.join(COVERS_FOLDER, photo_name))
        image_url = f"/static/covers/{photo_name}"

    final_game_url = manual_url
    if game_file and game_file.filename:
        game_name = f"{int(time.time())}_{secure_filename(game_file.filename)}"
        game_file.save(os.path.join(GAMES_STORAGE, game_name))
        final_game_url = f"/static/games/{game_name}"

    if not name or not final_game_url:
        return jsonify({"status": "error", "message": "Missing game name or file/URL"}), 400

    games = load_games()
    games.append({"name": name, "path": final_game_url, "image": image_url})
    save_games(games)

    return jsonify({"status": "ok", "message": f"✅ '{name}' uploaded to Render server!"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
