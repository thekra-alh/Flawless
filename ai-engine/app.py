import os
import io
import logging

import numpy as np
from flask import Flask, request, jsonify
from PIL import Image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp

LABELS = [
    "Level 0 - Clear",
    "Level 1 - Mild Acne",
    "Level 2 - Moderate Acne",
    "Level 3 - Severe Acne",
]

def analyze_image(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((128, 128))
    arr = np.array(img, dtype=float)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    red_pixels = np.sum((r > 150) & (r > g * 1.3) & (r > b * 1.2))
    return float(red_pixels / (128 * 128))

@app.route("/predict", methods=["POST", "OPTIONS"])
def predict():
    if request.method == "OPTIONS":
        return ("", 204)
    if "image" not in request.files:
        return jsonify({"error": "No image provided"}), 400

    try:
        red_ratio = analyze_image(request.files["image"].read())
    except Exception as e:
        logger.error(f"Bad image: {e}")
        return jsonify({"error": "Invalid image"}), 400

    if red_ratio > 0.40:
        idx = 3
    elif red_ratio > 0.30:
        idx = 2
    elif red_ratio > 0.20:
        idx = 1
    else:
        idx = 0

    confidence = round(0.70 + idx * 0.06, 2)
    logger.info(f"red_ratio={red_ratio:.4f} -> idx={idx}")

    return jsonify({
        "acneDetected": idx > 0,
        "acneLevel": LABELS[idx],
        "acneSeverityLevel": idx,
        "confidence": confidence,
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
