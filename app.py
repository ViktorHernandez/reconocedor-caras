import base64
import os

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request

from recognition import FaceDetectionError, detect_faces

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}

def allowed_file(file):
    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    return extension in ALLOWED_EXTENSIONS and file.mimetype in ALLOWED_MIME_TYPES

def image_to_data_url(image):
    success, encoded = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if not success:
        raise FaceDetectionError("No se pudo generar la imagen de resultado.")
    data = base64.b64encode(encoded.tobytes()).decode("ascii")
    return f"data:image/jpeg;base64,{data}"

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/api/detect")
def detect():
    file = request.files.get("image")
    if file is None or not file.filename:
        return jsonify({"error": "Selecciona una imagen."}), 400

    if not allowed_file(file):
        return jsonify({"error": "Formato no permitido. Usa JPG, JPEG, PNG o WEBP."}), 415

    payload = file.read()
    if not payload:
        return jsonify({"error": "El archivo esta vacio."}), 400

    image_array = np.frombuffer(payload, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    if image is None:
        return jsonify({"error": "El archivo no contiene una imagen valida."}), 400

    try:
        result, count = detect_faces(image)
        return jsonify({
            "faces_detected": count,
            "image": image_to_data_url(result)
        })
    except FaceDetectionError as error:
        return jsonify({"error": str(error)}), 500

@app.errorhandler(413)
def request_too_large(_):
    return jsonify({"error": "La imagen supera el limite de 8 MB."}), 413

@app.errorhandler(500)
def internal_error(_):
    return jsonify({"error": "Ocurrio un error interno."}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
