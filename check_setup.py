"""
Setup checker and fixer for the Predictive Maintenance project.
Run this to verify everything is configured correctly.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / 'backend'
ARTIFACTS = BACKEND / 'artifacts'
PLOTS = ARTIFACTS / 'plots'
FRONTEND = ROOT / 'frontend'

def check_file(path, description):
    """Check if a file exists and report status"""
    exists = path.exists()
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {path.relative_to(ROOT)}")
    return exists

def check_dir(path, description):
    """Check if a directory exists and report status"""
    exists = path.exists() and path.is_dir()
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {path.relative_to(ROOT)}")
    return exists

def main():
    print("=" * 70)
    print("PREDICTIVE MAINTENANCE SETUP CHECKER")
    print("=" * 70)
    
    all_ok = True
    
    # Check directories
    print("\n📁 Directory Structure:")
    check_dir(BACKEND, "Backend directory")
    check_dir(ARTIFACTS, "Artifacts directory")
    check_dir(PLOTS, "Plots directory")
    check_dir(FRONTEND, "Frontend directory")
    
    # Check data file
    print("\n📊 Data Files:")
    data_file = ROOT / 'ai4i2020.csv'
    if not check_file(data_file, "Dataset (ai4i2020.csv)"):
        print("   ⚠ WARNING: Dataset not found!")
        print("   Please download the AI4I 2020 Predictive Maintenance Dataset")
        print("   from: https://archive.ics.uci.edu/ml/datasets/AI4I+2020+Predictive+Maintenance+Dataset")
        all_ok = False
    
    # Check model files
    print("\n🤖 Model Files:")
    best_model = ARTIFACTS / 'best_model.joblib'
    if not check_file(best_model, "Best model"):
        print("   ℹ Run: python backend/train_and_tune.py")
        all_ok = False
    
    # Check metrics files
    print("\n📈 Metrics Files:")
    metrics_file = ARTIFACTS / 'metrics.json'
    risk_file = ARTIFACTS / 'risk_summary.json'
    
    if not check_file(metrics_file, "Metrics"):
        all_ok = False
    if not check_file(risk_file, "Risk summary"):
        all_ok = False
    
    # Check frontend files
    print("\n🎨 Frontend Files:")
    check_file(FRONTEND / 'index.html', "HTML file")
    check_file(FRONTEND / 'static' / 'css' / 'styles.css', "CSS file")
    check_file(FRONTEND / 'static' / 'js' / 'dashboard.js', "JavaScript file")
    
    # Check backend
    print("\n⚙️ Backend Files:")
    check_file(BACKEND / 'app.py', "Flask app")
    check_file(BACKEND / 'train_and_tune.py', "Training script")
    
    # Summary
    print("\n" + "=" * 70)
    if all_ok:
        print("✓ ALL CHECKS PASSED!")
        print("\nYou can now run the application:")
        print("  python backend/app.py")
    else:
        print("⚠ SOME ISSUES FOUND")
        print("\nPlease fix the issues above before running the application.")
        print("\nQuick setup steps:")
        print("1. Ensure ai4i2020.csv is in the project root")
        print("2. Run: python backend/train_and_tune.py")
        print("3. Run: python backend/app.py")
    print("=" * 70)
    
    return 0 if all_ok else 1

if __name__ == '__main__':
    sys.exit(main())
