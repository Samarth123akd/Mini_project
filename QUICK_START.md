# Quick Start Guide

## 🚀 Run the Application

```bash
cd backend
python app.py
```

Then open http://localhost:5000 in your browser!

## 📁 Project Structure

```
mini_prjct/
├── backend/
│   ├── app.py                    # Main Flask application ⭐
│   ├── train_and_tune.py         # Model training script
│   └── artifacts/
│       ├── best_model.joblib     # Trained ML model
│       ├── metrics.json          # Model performance data
│       ├── risk_summary.json     # Risk distribution
│       └── plots/                # Diagnostic images
├── frontend/
│   ├── index.html                # Dashboard UI ⭐
│   └── static/
│       ├── css/styles.css        # Modern styling ⭐
│       └── js/dashboard.js       # Interactive features ⭐
├── ai4i2020.csv                  # Training dataset
├── requirements.txt              # Python dependencies
├── check_setup.py                # Setup verification tool
└── QUICK_START.md                # This file
```

## 🔑 Key Files (Modified/Created)

### Modified Files:
1. **`backend/app.py`** - Enhanced with CORS, better error handling, health checks
2. **`frontend/index.html`** - Completely redesigned with modern UI
3. **`frontend/static/css/styles.css`** - New gradient design system
4. **`frontend/static/js/dashboard.js`** - Enhanced with visual predictions
5. **`requirements.txt`** - Added flask-cors

### New Files:
1. **`check_setup.py`** - Verifies project configuration
2. **`PROJECT_IMPROVEMENTS.md`** - Detailed change documentation
3. **`QUICK_START.md`** - This quick reference guide

## 🎯 What Works Now

✅ Backend and Frontend are properly integrated
✅ Frontend fetches data from trained ML model
✅ Modern, stylish, gradient-based design
✅ Interactive risk predictions with visual feedback
✅ Model performance metrics displayed beautifully
✅ Diagnostic plots and charts
✅ Responsive layout for all screen sizes
✅ Error handling and loading states

## 🎨 Design Highlights

- **Purple-blue gradient** background
- **Interactive stat cards** that lift on hover
- **Animated status indicator** 
- **Color-coded risk levels** (green/yellow/red)
- **Chart.js visualizations**
- **SVG icons** throughout
- **Professional typography** with Inter font

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Find and kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Model Not Found
```bash
cd backend
python train_and_tune.py
```

### Missing Dependencies
```bash
pip install -r requirements.txt
```

### Check Everything is OK
```bash
python check_setup.py
```

## 📊 API Testing

Test endpoints with curl or browser:

```bash
# Health check
http://localhost:5000/api/health

# Get metrics
http://localhost:5000/api/metrics

# Get risk summary
http://localhost:5000/api/risk_summary

# Get data summary
http://localhost:5000/api/data_summary
```

## 🎮 Using the Dashboard

1. **View Stats** - See total machines, healthy, at-risk, critical counts
2. **Risk Distribution** - Interactive pie chart showing risk levels
3. **Model Metrics** - Compare performance of different ML models
4. **Make Predictions** - Enter machine parameters and get instant risk assessment
5. **View Diagnostics** - See ROC curves and confusion matrices

## 💡 Tips

- The prediction tool shows results with **color-coded risk levels**
- Hover over stat cards to see **lift animation**
- The status dot **pulses** to show system is active
- All charts are **interactive** (hover to see details)
- The page is **fully responsive** (try resizing!)

---

**Enjoy your new AI Predictive Maintenance Dashboard! 🎉**
