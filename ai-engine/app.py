import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import io
import logging

import numpy as np
import tensorflow as tf
from tensorflow import keras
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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, "acne_model_448.keras")
IMG_SIZE = 448

LABELS = [
    "Level 0 - Clear",
    "Level 1 - Mild Acne",
    "Level 2 - Moderate Acne",
    "Level 3 - Severe Acne",
]

# Load the model once at startup so the first request does not time out
model = keras.models.load_model(MODEL_PATH)
logger.info("Model loaded")

def to_array(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((IMG_SIZE, IMG_SIZE))
    return np.asarray(img, dtype=np.float32)

def run_model(x):
    probs = model.predict(np.expand_dims(x, 0), verbose=0)[0]
    return [float(p) for p in probs]

@app.route("/predict", methods=["POST", "OPTIONS"])
def predict():
    if request.method == "OPTIONS":
        return ("", 204)
    if "image" not in request.files:
        return jsonify({"error": "No image provided"}), 400

    try:
        x = to_array(request.files["image"].read())
    except Exception as e:
        logger.error(f"Bad image: {e}")
        return jsonify({"error": "Invalid image"}), 400

    # Try both common preprocessing styles and log them,
    # so we can see which one the model was trained with
    probs_raw = run_model(x)            # pixels 0..255
    probs_norm = run_model(x / 255.0)   # pixels 0..1
    logger.info(f"probs_raw  = {[round(p, 3) for p in probs_raw]}")
    logger.info(f"probs_norm = {[round(p, 3) for p in probs_norm]}")

    mode = os.environ.get("PREPROCESS", "auto")
    if mode == "raw":
        probs = probs_raw
    elif mode == "norm":
        probs = probs_norm
    else:
        probs = probs_raw if max(probs_raw) >= max(probs_norm) else probs_norm

    idx = int(np.argmax(probs))
    confidence = round(float(probs[idx]), 2)
    logger.info(f"mode={mode} -> idx={idx}, confidence={confidence}")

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
