from flask import Flask, request, jsonify, send_from_directory
from flask_sock import Sock
import os
import shutil
import json

app = Flask(__name__)
sock = Sock(app)

# Directory to store uploaded files
UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route("/")
def home():
    return jsonify({"message": "Welcome to the Flask server!"})

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    file.save(file_path)
    return jsonify({"message": f"File '{file.filename}' uploaded successfully!", "path": file_path})

@app.route('/clear-uploads', methods=['POST'])
def clear_uploads():
    try:
        if os.path.exists(UPLOAD_DIR):
            shutil.rmtree(UPLOAD_DIR)
            os.makedirs(UPLOAD_DIR)  # Recreate the directory after clearing
        return jsonify({"message": "Uploads directory cleared successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@app.route('/list-uploads', methods=['GET'])
def list_uploads():
    try:
        if not os.path.exists(UPLOAD_DIR):
            return jsonify({"files": []}), 200
        files = os.listdir(UPLOAD_DIR)
        return jsonify({"files": files}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get-upload/<filename>', methods=['GET'])
def get_upload(filename):
    try:
        if not os.path.exists(UPLOAD_DIR):
            return jsonify({"error": "Uploads directory does not exist"}), 404
        if filename not in os.listdir(UPLOAD_DIR):
            return jsonify({"error": "File not found"}), 404
        return send_from_directory(UPLOAD_DIR, filename), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@sock.route('/ws')
def websocket_handler(ws):
    while True:
        data = ws.receive()
        if data is None:
            break

        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            ws.send(json.dumps({"error": "Invalid JSON payload"}))
            continue

        command = payload.get("command")
        if command == "hellowrld":
            ws.send(json.dumps({"command": "hellowrld", "message": "Hello world from websocket"}))
        else:
            ws.send(json.dumps({"error": "Unknown command", "received": command}))

if __name__ == "__main__":
    app.run(debug=True)