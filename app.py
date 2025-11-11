import json
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory, render_template
import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(ROOT / 'templates'), static_folder=str(ROOT / 'static'))

MODEL_PATH = ROOT / 'best_model.joblib'
METRICS_PATH = ROOT / 'metrics.json'
RISK_PATH = ROOT / 'risk_summary.json'
DATA_PATH = ROOT / 'ai4i2020.csv'

model = None


def load_model():
    global model
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
    else:
        model = None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/metrics')
def metrics():
    if METRICS_PATH.exists():
        with open(METRICS_PATH) as f:
            return jsonify(json.load(f))
    return jsonify({'error': 'metrics not found'}), 404


@app.route('/risk_summary')
def risk_summary():
    if RISK_PATH.exists():
        with open(RISK_PATH) as f:
            return jsonify(json.load(f))
    return jsonify({'error': 'risk summary not found'}), 404


@app.route('/plots/<path:filename>')
def plots(filename):
    plots_dir = ROOT / 'static' / 'plots'
    return send_from_directory(plots_dir, filename)


@app.route('/predict', methods=['POST'])
def predict():
    """Accepts JSON with feature fields (Type, Air temperature [K], Process temperature [K], Rotational speed [rpm], Torque [Nm], Tool wear [min])"""
    if model is None:
        return jsonify({'error': 'model not loaded'}), 500
    data = request.json
    df = pd.DataFrame([data])
    try:
        proba = model.predict_proba(df)[:, 1][0]
        pred = int(proba >= 0.5)
        return jsonify({'prediction': pred, 'probability': float(proba)})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/data_summary')
def data_summary():
    df = pd.read_csv(DATA_PATH)
    total = len(df)
    machine_types = df['Type'].value_counts().to_dict()
    failure_counts = df['Machine failure'].value_counts().to_dict()
    return jsonify({'total': total, 'machine_types': machine_types, 'failure_counts': failure_counts})


if __name__ == '__main__':
    load_model()
    app.run(debug=True, port=5000)
