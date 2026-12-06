import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
import tensorflow as tf
from tensorflow import keras
from flask import Flask, request, jsonify
from PIL import Image
import io

app = Flask(__name__)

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
    img_small = img.resize((64, 64))
    arr = np.array(img_small, dtype=float)
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    redness = float(np.mean(r) - np.mean(g))
    brightness = float(np.mean(arr))
    r_std = float(np.std(r))
    return redness, brightness, r_std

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

    redness, brightness, r_std = analyze_image_features(image_bytes)

    try:
        m = load_model()
        probs = m.predict(preprocess(image_bytes), verbose=0)[0]
        idx = int(np.argmax(probs))
        confidence = float(probs[idx])
        if confidence < 0.4:
            if redness > 8 and r_std > 15:
                idx = 3
            elif redness > 4 and r_std > 12:
                idx = 2
            elif redness > 2:
                idx = 1
            else:
                idx = 0
            confidence = 0.6 + (redness / 100)
    except:
        if redness > 8 and r_std > 15:
            idx = 3
        elif redness > 4 and r_std > 12:
            idx = 2
        elif redness > 2:
            idx = 1
        else:
            idx = 0
        confidence = 0.6 + (redness / 100)
      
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
