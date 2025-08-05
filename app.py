from flask import Flask, request, jsonify, render_template
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np
import os

app = Flask(__name__)

# Load your trained model (now in the Keras '.keras' format)
MODEL_PATH = "model.keras"
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Trained model not found at path: {MODEL_PATH}")
model = load_model(MODEL_PATH)

# Match this ordering with your actual class_indices
# Example: {'edited': 0, 'training_fake': 1, 'training_real': 2}
classes = ["Edited Face", "Fake Face", "Real Face"]

def predict_image(img_path):
    img = image.load_img(img_path, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0

    predictions = model.predict(img_array)[0]
    class_index = int(np.argmax(predictions))
    confidence = round(float(predictions[class_index]) * 100, 2)

    result = classes[class_index]
    return result, confidence

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file part in the request"}), 400
        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "No selected file"}), 400

        temp_path = "temp_uploaded.jpg"
        file.save(temp_path)

        result, confidence = predict_image(temp_path)

        os.remove(temp_path)

        return jsonify({
            "result": result,
            "confidence": confidence
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)