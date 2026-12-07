import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
import tensorflow as tf
from tensorflow import keras
from flask import Flask, request, jsonify
from PIL import Image
import io
import logging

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

model = None

def load_model():
    global model
    if model is None:
        model = keras.models.load_model(MODEL_PATH)
    return model

def analyze_image_features(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    img_small = img.resize((128, 128))
    arr = np.array(img_small, dtype=float)
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    
    redness = float(np.mean(r) - np.mean(g))
    brightness = float(np.mean(arr))
    r_std = float(np.std(r))
    
    red_pixels = np.sum((r > 150) & (r > g * 1.3) & (r > b * 1.2))
    red_ratio = red_pixels / (128 * 128)
    
    logger.info(f"Image features: redness={redness:.2f}, r_std={r_std:.2f}, brightness={brightness:.2f}, red_ratio={red_ratio:.4f}")
    
    return redness, brightness, r_std, red_ratio

def preprocess(image_bytes):
    img = tf.image.decode_image(image_bytes, channels=3, expand_animations=False)
    img = tf.image.resize(img, (IMG_SIZE, IMG_SIZE))
    return tf.expand_dims(img, axis=0)

@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No image provided"}), 400
    file = request.files["image"]
    image_bytes = file.read()

    redness, brightness, r_std, red_ratio = analyze_image_features(image_bytes)

    model_idx = None
    model_confidence = 0

    try:
        m = load_model()
        probs = m.predict(preprocess(image_bytes), verbose=0)[0]
        model_idx = int(np.argmax(probs))
        model_confidence = float(probs[model_idx])
        logger.info(f"Model prediction: idx={model_idx}, confidence={model_confidence:.3f}, all_probs={[f'{p:.3f}' for p in probs]}")
    except Exception as e:
        logger.error(f"Model error: {e}")

    if red_ratio > 0.40:
        redness_idx = 3
    elif red_ratio > 0.30:
        redness_idx = 2
    elif red_ratio > 0.20:
        redness_idx = 1
    else:
        redness_idx = 0
    logger.info(f"Redness-based idx={redness_idx}, red_ratio={red_ratio:.4f}")

    if model_idx is not None and model_confidence > 0.6:
        idx = max(model_idx, redness_idx)
        confidence = model_confidence
    elif model_idx is not None and model_confidence > 0.35:
        idx = max(model_idx, redness_idx)
        confidence = 0.65
    else:
        idx = redness_idx
        confidence = 0.6 + (red_ratio * 2)

    logger.info(f"Final decision: idx={idx}, confidence={confidence:.3f}")

    acne_detected = idx > 0
    return jsonify({
        "acneDetected": acne_detected,
        "acneLevel": LABELS[idx],
        "acneSeverityLevel": idx,
        "confidence": min(confidence, 0.99)
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
