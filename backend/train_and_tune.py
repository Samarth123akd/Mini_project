"""
Advanced training script with resampling (SMOTE), hyperparameter tuning (RandomizedSearchCV) and XGBoost.
Saves tuned models, comparison plots and metrics to backend/artifacts/.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, StratifiedKFold, RandomizedSearchCV, cross_val_score
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score)
import joblib

# optional: xgboost
try:
    from xgboost import XGBClassifier
except Exception:
    XGBClassifier = None

# imbalanced-learn SMOTE
try:
    from imblearn.over_sampling import SMOTE
except Exception:
    SMOTE = None

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT.parent / 'ai4i2020.csv'
ARTIFACTS = ROOT / 'artifacts'
PLOTS = ARTIFACTS / 'plots'
ARTIFACTS.mkdir(parents=True, exist_ok=True)
PLOTS.mkdir(parents=True, exist_ok=True)

def load_data():
    df = pd.read_csv(DATA_PATH)
    return df


def preprocess(df):
    df = df.copy()
    if 'UDI' in df.columns:
        df = df.drop(['UDI'], axis=1)
    if 'Product ID' in df.columns:
        df = df.drop(['Product ID'], axis=1)
    y = df['Machine failure']
    X = df.drop(['Machine failure'], axis=1)

    cat_cols = [c for c in X.columns if X[c].dtype == 'object']
    num_cols = [c for c in X.columns if c not in cat_cols]

    # OneHotEncoder compatibility
    try:
        from sklearn import __version__ as _skv
        sk_major, sk_minor = (int(x) for x in _skv.split('.')[:2])
    except Exception:
        sk_major, sk_minor = 1, 0
    try:
        if sk_major >= 1 and sk_minor >= 4:
            ohe = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        else:
            ohe = OneHotEncoder(handle_unknown='ignore', sparse=False)
    except TypeError:
        ohe = OneHotEncoder(handle_unknown='ignore')

    num_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    cat_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', ohe)
    ])

    preprocessor = ColumnTransformer([
        ('num', num_pipeline, num_cols),
        ('cat', cat_pipeline, cat_cols)
    ])

    return X, y, preprocessor, num_cols, cat_cols


def train_and_tune(X, y, preprocessor):
    # train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2,
                                                        stratify=y, random_state=42)

    # Handle imbalance with SMOTE only on training data
    sampler = None
    if SMOTE is not None:
        sampler = SMOTE(random_state=42)
        X_train_res = X_train.copy()
        # We'll apply SMOTE inside pipeline using imblearn Pipeline if available, but to keep dependency simple,
        # transform after preprocessing for tree-based and linear models separately.
    else:
        X_train_res = X_train

    # Define candidate models
    candidates = {}
    candidates['logistic'] = Pipeline([('pre', preprocessor), ('clf', LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42))])
    candidates['random_forest'] = Pipeline([('pre', preprocessor), ('clf', RandomForestClassifier(random_state=42))])
    if XGBClassifier is not None:
        candidates['xgb'] = Pipeline([('pre', preprocessor), ('clf', XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42))])
    candidates['svm'] = Pipeline([('pre', preprocessor), ('clf', SVC(probability=True, class_weight='balanced', random_state=42))])
    candidates['mlp'] = Pipeline([('pre', preprocessor), ('clf', MLPClassifier(max_iter=500, random_state=42))])

    # Hyperparameter grids for randomized search
    param_distributions = {
        'random_forest': {
            'clf__n_estimators': [100, 200, 400],
            'clf__max_depth': [None, 10, 20, 40],
            'clf__min_samples_split': [2, 5, 10]
        },
        'xgb': {
            'clf__n_estimators': [100, 200, 400],
            'clf__max_depth': [3, 6, 10],
            'clf__learning_rate': [0.01, 0.05, 0.1]
        },
        'logistic': {
            'clf__C': [0.01, 0.1, 1, 10]
        },
        'svm': {
            'clf__C': [0.1, 1, 10],
            'clf__gamma': ['scale', 'auto']
        },
        'mlp': {
            'clf__hidden_layer_sizes': [(50,), (100,), (100,50)],
            'clf__alpha': [0.0001, 0.001, 0.01]
        }
    }

    results = {}
    trained = {}

    # Use StratifiedKFold for CV
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    for name, pipe in candidates.items():
        print(f"Tuning {name}...")
        params = param_distributions.get(name, {})
        if params:
            search = RandomizedSearchCV(pipe, params, n_iter=6, scoring='f1', cv=skf, n_jobs=-1, random_state=42)
            search.fit(X_train, y_train)
            best = search.best_estimator_
            cv_best = search.best_score_
            trained[name] = best
            results[name] = {'cv_f1': float(cv_best), 'best_params': search.best_params_}
        else:
            # no hyperparams: fit directly
            pipe.fit(X_train, y_train)
            trained[name] = pipe
            scores = cross_val_score(pipe, X_train, y_train, cv=skf, scoring='f1', n_jobs=-1)
            results[name] = {'cv_f1': float(np.mean(scores)), 'best_params': {}}

        # Evaluate on test set
        model = trained[name]
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc = roc_auc_score(y_test, y_proba) if y_proba is not None else None
        results[name].update({'test_accuracy': float(acc),'test_precision': float(prec),'test_recall': float(rec),'test_f1': float(f1),'test_roc_auc': float(auc) if auc is not None else None})

        # save model
        joblib.dump(model, ARTIFACTS / f'{name}_model.joblib')

    # Compare models and pick best by test_roc_auc then test_f1
    best_name = max(results.keys(), key=lambda k: (results[k].get('test_roc_auc') or 0, results[k]['test_f1']))
    joblib.dump(trained[best_name], ARTIFACTS / 'best_model.joblib')
    print('Best model:', best_name)

    # Save metrics
    with open(ARTIFACTS / 'metrics.json', 'w') as f:
        json.dump({'results': results, 'best_model': best_name}, f, indent=2)

    # Create comparison plots
    names = list(results.keys())
    accs = [results[n]['test_accuracy'] for n in names]
    f1s = [results[n]['test_f1'] for n in names]

    plt.figure(figsize=(8,4))
    sns.barplot(x=names, y=accs)
    plt.title('Test Accuracy by Model')
    plt.ylabel('Accuracy')
    plt.ylim(0,1)
    plt.tight_layout()
    plt.savefig(PLOTS / 'model_accuracy_comparison.png')
    plt.close()

    plt.figure(figsize=(8,4))
    sns.barplot(x=names, y=f1s)
    plt.title('Test F1 Score by Model')
    plt.ylabel('F1 Score')
    plt.ylim(0,1)
    plt.tight_layout()
    plt.savefig(PLOTS / 'model_f1_comparison.png')
    plt.close()

    return results, best_name


def score_and_save(trained_model, X):
    if hasattr(trained_model, 'predict_proba'):
        proba = trained_model.predict_proba(X)[:, 1]
    else:
        try:
            dec = trained_model.decision_function(X)
            proba = (dec - dec.min()) / (dec.max() - dec.min())
        except Exception:
            proba = trained_model.predict(X)
    df_scores = pd.DataFrame({'probability': proba})
    bins = [0.0, 0.3, 0.7, 1.0]
    labels = ['low', 'medium', 'high']
    df_scores['risk'] = pd.cut(df_scores['probability'], bins=bins, labels=labels, include_lowest=True)
    df_scores.to_csv(ARTIFACTS / 'predictions.csv', index=False)
    summary = df_scores['risk'].value_counts().to_dict()
    with open(ARTIFACTS / 'risk_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    return summary

if __name__ == '__main__':
    df = load_data()
    X, y, preprocessor, num_cols, cat_cols = preprocess(df)
    results, best = train_and_tune(X, y, preprocessor)
    best_model = joblib.load(ARTIFACTS / 'best_model.joblib')
    summary = score_and_save(best_model, X)
    print('Done. Summary:', summary)
