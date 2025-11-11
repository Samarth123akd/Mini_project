# Predictive Maintenance Mini Project

This project demonstrates an end-to-end predictive maintenance workflow on `ai4i2020.csv`.

Project layout
- `backend/` - training, hyperparameter tuning, model artifacts and backend API
- `frontend/` - static dashboard (HTML/JS/CSS)
- `ai4i2020.csv` - dataset

Requirements
- Python 3.8+

Quick start (PowerShell)

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1) Train & tune models (creates artifacts under backend/artifacts)
python backend/train_and_tune.py

# 2) Start the backend server (serves API and frontend)
python backend/app.py
```

Open http://127.0.0.1:5000 in your browser.

What this adds compared to the simple prototype
- SMOTE resampling (if `imbalanced-learn` is available) to address class imbalance
- Hyperparameter tuning (RandomizedSearchCV) for RandomForest, XGBoost (if available), Logistic, SVM, MLP
- Model comparison plots (accuracy and F1) saved in `backend/artifacts/plots`
- Backend API under `backend/app.py` that serves metrics, risk summary and prediction endpoint
- Frontend files in `frontend/` (clean UI, model comparison section)

Notes & suggestions
- The dataset is pre-recorded (offline). The pipeline scores the whole dataset and saves predictions.
- Because failures are rare, metrics should be interpreted carefully: prefer ROC-AUC and F1 over raw accuracy.
- Next improvements: more extensive hyperparameter search, feature engineering, per-machine historical views, scheduling retraining.

If you want, I can now run the new tuning script live and start the backend server here — say "Run training and start server" and I'll run both and report results.
