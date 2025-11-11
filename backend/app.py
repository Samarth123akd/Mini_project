from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'artifacts'
FRONTEND = ROOT.parent / 'frontend'

app = Flask(__name__, static_folder=str(FRONTEND / 'static'), template_folder=str(FRONTEND))
CORS(app)  # Enable CORS for all routes

MODEL_PATH = ART / 'best_model.joblib'
METRICS_PATH = ART / 'metrics.json'
RISK_PATH = ART / 'risk_summary.json'
DATA_PATH = ROOT.parent / 'ai4i2020.csv'

model = None

try:
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        print(f'✓ Model loaded successfully from {MODEL_PATH}')
    else:
        print(f'⚠ Warning: Model not found at {MODEL_PATH}')
        print(f'  Please run: python backend/train_and_tune.py')
except Exception as e:
    print(f'✗ Error loading model: {e}')

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return send_from_directory(FRONTEND, 'index.html')

@app.route('/api/metrics')
def metrics():
    """Get model performance metrics"""
    if METRICS_PATH.exists():
        return send_from_directory(ART, 'metrics.json')
    return jsonify({'error': 'Metrics not found. Please train the model first.'}), 404

@app.route('/api/risk_summary')
def risk_summary():
    """Get risk distribution summary"""
    if RISK_PATH.exists():
        return send_from_directory(ART, 'risk_summary.json')
    return jsonify({'error': 'Risk summary not found. Please train the model first.'}), 404

@app.route('/api/data_summary')
def data_summary():
    """Get dataset summary statistics"""
    try:
        if not DATA_PATH.exists():
            return jsonify({'error': f'Data file not found at {DATA_PATH}'}), 404
        
        df = pd.read_csv(DATA_PATH)
        total = len(df)
        machine_types = df['Type'].value_counts().to_dict()
        failure_counts = df['Machine failure'].value_counts().to_dict()
        
        return jsonify({
            'total': total,
            'machine_types': machine_types,
            'failure_counts': failure_counts
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/plots/<path:filename>')
def plots(filename):
    """Serve diagnostic plots"""
    plots_dir = ART / 'plots'
    if not plots_dir.exists():
        return jsonify({'error': 'Plots directory not found. Please train the model first.'}), 404
    return send_from_directory(plots_dir, filename)

@app.route('/api/predict', methods=['POST'])
def predict():
    """Make failure prediction for a single machine"""
    if model is None:
        return jsonify({
            'error': 'Model not loaded. Please train the model first by running: python backend/train_and_tune.py'
        }), 500
    
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Convert to DataFrame
        df = pd.DataFrame([data])
        
        # Make prediction
        proba = model.predict_proba(df)[:, 1][0]
        pred = int(proba >= 0.5)
        
        return jsonify({
            'prediction': pred,
            'probability': float(proba),
            'risk_level': 'high' if proba >= 0.7 else 'medium' if proba >= 0.3 else 'low'
        })
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 400

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None,
        'model_path': str(MODEL_PATH),
        'artifacts_exist': {
            'metrics': METRICS_PATH.exists(),
            'risk_summary': RISK_PATH.exists(),
            'data': DATA_PATH.exists()
        }
    })

@app.route('/api/predictions')
def get_predictions():
    """Get machine predictions with probabilities"""
    predictions_path = ART / 'predictions.csv'
    if not predictions_path.exists():
        return jsonify({'error': 'Predictions file not found. Please train the model first.'}), 404
    
    try:
        import pandas as pd
        
        # Load predictions
        df_pred = pd.read_csv(predictions_path)
        
        # Load original data to get Product IDs and other features
        df_data = pd.read_csv(DATA_PATH)
        
        # Combine predictions with original data
        df_combined = df_data.copy()
        df_combined['probability'] = df_pred['probability']
        df_combined['risk'] = df_pred['risk']
        
        # Convert to list of dictionaries
        predictions = df_combined.to_dict('records')
        
        return jsonify({
            'total': len(predictions),
            'predictions': predictions
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print('\n' + '='*60)
    print(' AI PREDICTIVE MAINTENANCE SYSTEM')
    print('='*60)
    print(f'\nModel Status: {"✓ Loaded" if model else "✗ Not Loaded"}')
    print(f'Artifacts Path: {ART}')
    print(f'Frontend Path: {FRONTEND}')
    print(f'\nStarting server on http://localhost:5000')
    print('\nPress Ctrl+C to stop the server\n')
    app.run(debug=True, port=5000, host='0.0.0.0')
