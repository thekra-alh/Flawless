import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, "acne_model_448.keras")

# Settings you can change from Render > Environment (no code edit needed)
# PREPROCESS: "tf" = pixels -1..1 (MobileNetV2), "norm" = 0..1, "raw" = 0..255
PREPROCESS = os.environ.get("PREPROCESS", "raw")
IMG_SIZE = int(os.environ.get("IMG_SIZE", "448"))

LABELS = [
    "Level 0 - Clear",
    "Level 1 - Mild Acne",
    "Level 2 - Moderate Acne",
    "Level 3 - Severe Acne",
]

model = None

def get_model():
    # Load TensorFlow inside the worker, otherwise it hangs
    global model
    if model is None:
        from tensorflow import keras
        model = keras.models.load_model(MODEL_PATH)
        logger.info(f"Model input shape = {model.input_shape}")
        logger.info(f"Model loaded (PREPROCESS={PREPROCESS}, IMG_SIZE={IMG_SIZE})")
    return model

def to_array(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((IMG_SIZE, IMG_SIZE))
    x = np.asarray(img, dtype=np.float32)
    if PREPROCESS == "tf":
        x = x / 127.5 - 1.0
    elif PREPROCESS == "norm":
        x = x / 255.0
    return x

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

    try:
        probs = get_model().predict(np.expand_dims(x, 0), verbose=0)[0]
    except Exception as e:
        logger.error(f"Model error: {e}")
        return jsonify({"error": "Model failed"}), 500

    logger.info(f"probs = {[round(float(p), 3) for p in probs]}")

    idx = int(np.argmax(probs))
    confidence = round(float(probs[idx]), 2)

    return jsonify({
        "acneDetected": idx > 0,
        "acneLevel": LABELS[idx],
        "acneSeverityLevel": idx,
        "confidence": confidence,
    })

@app.route("/health", methods=["GET"])
def health():
    m = get_model()
    return jsonify({"status": "ok", "model": "ready", "input_shape": str(m.input_shape),
                    "preprocess": PREPROCESS, "img_size": IMG_SIZE})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
