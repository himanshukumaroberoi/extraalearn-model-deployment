import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)
model = joblib.load("extraalearn_model_v1_0.joblib")

NUMERIC = ["age", "website_visits", "time_spent_on_website", "page_views_per_visit"]
CATEGORICAL = ["current_occupation", "first_interaction", "profile_completed", "last_activity",
               "print_media_type1", "print_media_type2", "digital_media", "educational_channels", "referral"]
FEATURES = NUMERIC + CATEGORICAL


def predict(data):
    """Validate the input and return a prediction and probability for every row."""
    missing = [c for c in FEATURES if c not in data.columns]
    if missing:
        raise ValueError(f"Missing fields: {missing}")
    data = data[FEATURES].copy()
    data[NUMERIC] = data[NUMERIC].apply(pd.to_numeric)
    if data.isnull().any().any():
        raise ValueError("Input contains empty values")
    probabilities = model.predict_proba(data)[:, 1]
    labels = model.predict(data)
    return [
        {"prediction": "Converted" if label == 1 else "Not Converted",
         "conversion_probability": round(float(p), 4)}
        for label, p in zip(labels, probabilities)
    ]


@app.get("/")
def home():
    return "Welcome to the ExtraaLearn Lead Conversion Prediction API"


@app.post("/v1/predict")
def predict_single():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Send one lead as a JSON object"}), 400
    try:
        return jsonify(predict(pd.DataFrame([payload]))[0])
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400


@app.post("/v1/predictbatch")
def predict_batch():
    if "file" not in request.files:
        return jsonify({"error": "Upload a CSV file in the 'file' field"}), 400
    try:
        data = pd.read_csv(request.files["file"])
        predictions = predict(data)
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    ids = data["ID"].astype(str) if "ID" in data.columns else data.index.astype(str)
    return jsonify([{"ID": i, **p} for i, p in zip(ids, predictions)])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7860)
