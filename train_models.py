import os
import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, roc_curve, confusion_matrix, classification_report)
import joblib

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "ai4i2020.csv"
OUT_DIR = ROOT / "static" / "plots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def load_data():
    df = pd.read_csv(DATA_PATH)
    return df

def preprocess(df):
    df = df.copy()
    # Drop identifier columns
    if 'UDI' in df.columns:
        df = df.drop(['UDI'], axis=1)
    if 'Product ID' in df.columns:
        df = df.drop(['Product ID'], axis=1)

    # Target
    target_col = 'Machine failure'
    y = df[target_col]
    X = df.drop([target_col], axis=1)

    # Categorical: Type
    cat_cols = [c for c in X.columns if X[c].dtype == 'object']
    num_cols = [c for c in X.columns if c not in cat_cols]

    # Build preprocessor
    num_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    # handle sklearn OneHotEncoder API across versions (sparse vs sparse_output)
    try:
        from sklearn import __version__ as _skv
        sk_major, sk_minor = (int(x) for x in _skv.split('.')[:2])
    except Exception:
        sk_major, sk_minor = 1, 0
    # scikit-learn >=1.4 uses sparse_output, earlier versions use sparse
    try:
        if sk_major >= 1 and sk_minor >= 4:
            ohe = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        else:
            ohe = OneHotEncoder(handle_unknown='ignore', sparse=False)
    except TypeError:
        # fallback
        ohe = OneHotEncoder(handle_unknown='ignore')

    cat_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', ohe)
    ])
    preprocessor = ColumnTransformer([
        ('num', num_pipeline, num_cols),
        ('cat', cat_pipeline, cat_cols)
    ])
    return X, y, preprocessor, num_cols, cat_cols


def train_and_evaluate(X, y, preprocessor):
    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2,
                                                        stratify=y, random_state=42)

    # Models to try
    models = {
        'logistic': LogisticRegression(max_iter=1000, random_state=42),
        'random_forest': RandomForestClassifier(n_estimators=200, random_state=42),
        'gbm': GradientBoostingClassifier(n_estimators=200, random_state=42),
        'mlp': MLPClassifier(hidden_layer_sizes=(50, ), max_iter=500, random_state=42),
        'svm': SVC(probability=True, random_state=42)
    }

    results = {}
    trained_models = {}

    for name, model in models.items():
        print(f"Training {name}...")
        pipe = Pipeline([
            ('pre', preprocessor),
            ('clf', model)
        ])
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        y_proba = pipe.predict_proba(X_test)[:, 1] if hasattr(pipe, 'predict_proba') else None

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc = roc_auc_score(y_test, y_proba) if y_proba is not None else None

        results[name] = {
            'accuracy': float(acc),
            'precision': float(prec),
            'recall': float(rec),
            'f1': float(f1),
            'roc_auc': float(auc) if auc is not None else None
        }
        trained_models[name] = pipe

        # Save ROC curve
        if y_proba is not None:
            fpr, tpr, _ = roc_curve(y_test, y_proba)
            plt.figure()
            plt.plot(fpr, tpr, label=f'{name} (AUC={auc:.3f})')
            plt.plot([0, 1], [0, 1], 'k--')
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.title(f'ROC Curve - {name}')
            plt.legend(loc='lower right')
            plt.grid(True)
            plt.tight_layout()
            plt.savefig(OUT_DIR / f'roc_{name}.png')
            plt.close()

        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(4, 3))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title(f'Confusion Matrix - {name}')
        plt.xlabel('Pred')
        plt.ylabel('True')
        plt.tight_layout()
        plt.savefig(OUT_DIR / f'cm_{name}.png')
        plt.close()

    # Select best model by roc_auc (fallback to f1)
    best_name = None
    best_score = -1
    for name, m in results.items():
        score = m.get('roc_auc') if m.get('roc_auc') is not None else m.get('f1')
        if score is not None and score > best_score:
            best_score = score
            best_name = name

    if best_name is None:
        best_name = max(results.keys(), key=lambda k: results[k]['f1'])

    best_model = trained_models[best_name]

    # Save model
    joblib.dump(best_model, ROOT / 'best_model.joblib')

    # Save metrics
    with open(ROOT / 'metrics.json', 'w') as f:
        json.dump({'results': results, 'best_model': best_name}, f, indent=2)

    print(f"Best model: {best_name}")

    return best_model, results, best_name


def score_full_dataset(model, X, df_index=None):
    # Predict probabilities for full dataset
    if hasattr(model, 'predict_proba'):
        proba = model.predict_proba(X)[:, 1]
    else:
        # use decision_function or predict
        try:
            dec = model.decision_function(X)
            proba = (dec - dec.min()) / (dec.max() - dec.min())
        except Exception:
            proba = model.predict(X)

    df_scores = pd.DataFrame({'probability': proba})
    # Risk bins
    bins = [0.0, 0.3, 0.7, 1.0]
    labels = ['low', 'medium', 'high']
    df_scores['risk'] = pd.cut(df_scores['probability'], bins=bins, labels=labels, include_lowest=True)

    # Save summary
    summary = df_scores['risk'].value_counts().to_dict()
    with open(ROOT / 'risk_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)

    # Save predictions
    df_scores.to_csv(ROOT / 'predictions.csv', index=False)
    return df_scores, summary


if __name__ == '__main__':
    df = load_data()
    print('Loaded', df.shape)
    X, y, preprocessor, num_cols, cat_cols = preprocess(df)
    best_model, results, best_name = train_and_evaluate(X, y, preprocessor)

    # Score full dataset
    df_features = X
    df_scores, summary = score_full_dataset(best_model, df_features)
    print('Risk summary:', summary)
    print('Metrics saved to metrics.json, model saved to best_model.joblib')
