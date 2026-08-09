# 🚀 Complete Setup Guide

## Step-by-Step Installation

### 1. System Requirements

**Minimum:**
- Python 3.8+
- 4GB RAM
- 2GB free disk space

**Recommended:**
- Python 3.9+
- 8GB RAM
- GPU (for faster processing)
- 5GB free disk space

### 2. Installation Steps

#### A. Windows

```bash
# 1. Open Command Prompt or PowerShell

# 2. Navigate to project directory
cd path\to\alzheimer_detection

# 3. Create virtual environment
python -m venv venv

# 4. Activate virtual environment
venv\Scripts\activate

# 5. Upgrade pip
python -m pip install --upgrade pip

# 6. Install dependencies
pip install -r requirements.txt

# 7. Verify installation
python -c "import tensorflow as tf; print('TensorFlow version:', tf.__version__)"
```

#### B. Mac/Linux

```bash
# 1. Open Terminal

# 2. Navigate to project directory
cd /path/to/alzheimer_detection

# 3. Create virtual environment
python3 -m venv venv

# 4. Activate virtual environment
source venv/bin/activate

# 5. Upgrade pip
pip install --upgrade pip

# 6. Install dependencies
pip install -r requirements.txt

# 7. Verify installation
python -c "import tensorflow as tf; print('TensorFlow version:', tf.__version__)"
```

### 3. First Run

```bash
# 1. Activate virtual environment (if not already)
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# 2. Navigate to backend
cd backend

# 3. Start the server
python app.py

# You should see:
# 🚀 Starting Alzheimer's Detection Server...
# ✅ Model loaded successfully!
# ✅ Server ready!
# 🌐 Access at: http://localhost:5000
```

### 4. Access the Application

Open your web browser and go to:
```
http://localhost:5000
```

## 🔧 Troubleshooting

### Issue: TensorFlow Installation Fails

**Solution:**
```bash
# Try installing with specific version
pip install tensorflow==2.15.0

# Or for CPU-only version
pip install tensorflow-cpu==2.15.0
```

### Issue: Port 5000 Already in Use

**Solution:**
Edit `backend/app.py` and change the port:
```python
# Line at the end of app.py
app.run(host='0.0.0.0', port=5001, debug=True)  # Changed to 5001
```

### Issue: Module Not Found Error

**Solution:**
```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

### Issue: CORS Errors in Browser

**Solution:**
Already handled with flask-cors, but if issues persist:
```bash
pip install --upgrade flask-cors
```

### Issue: Model Not Loading

**Solution:**
The application will create a default model if none exists. To use your own:
```bash
# Place your model file in: models/alzheimer_model.h5
```

## 📝 Configuration

### Customizing Settings

Edit `backend/app.py` to customize:

```python
# Model path
MODEL_PATH = 'path/to/your/model.h5'

# Output directories
OUTPUT_FOLDER = 'path/to/outputs'

# Class labels (if different)
LABELS = ['Class1', 'Class2', 'Class3', 'Class4']

# Server settings
app.run(host='0.0.0.0', port=5000, debug=False)  # debug=False for production
```

## 🧪 Testing the Installation

### Test 1: Backend Health Check

```bash
# In a new terminal (keep server running)
curl http://localhost:5000/api/health

# Expected response:
# {"status": "healthy", "model_loaded": true, ...}
```

### Test 2: Web Interface

1. Open browser to `http://localhost:5000`
2. You should see the main interface
3. Try uploading a sample MRI image
4. Check if all sections load correctly

### Test 3: Individual Components

```bash
# Test Grad-CAM
cd backend
python -c "from gradcam_module import GradCAM; print('✅ Grad-CAM OK')"

# Test Report Generator
python -c "from report_generator import ClinicalReportGenerator; print('✅ Report Gen OK')"

# Test Risk Assessment
python -c "from risk_assessment import RiskAssessment; print('✅ Risk Assessment OK')"
```

## 📦 Sample Data Setup

### Option 1: Use Kaggle Dataset

1. Visit: https://www.kaggle.com/datasets/tourist55/alzheimers-dataset-4-class-of-images
2. Download and extract
3. Place sample images in `data/test_images/`

### Option 2: Use ADNI Dataset

1. Register at: https://adni.loni.usc.edu/
2. Download approved images
3. Process and place in `data/test_images/`

## 🔐 Security Considerations

### For Development:
- Default settings are fine
- Debug mode is ON

### For Production:
1. Set `debug=False` in app.py
2. Use environment variables for sensitive data
3. Implement authentication
4. Use HTTPS
5. Implement rate limiting

## 📊 Performance Optimization

### CPU-Only Systems:
```bash
# Install CPU-only TensorFlow (smaller, faster install)
pip uninstall tensorflow
pip install tensorflow-cpu
```

### GPU Systems:
```bash
# Install GPU-enabled TensorFlow
pip install tensorflow-gpu==2.15.0

# Verify GPU access
python -c "import tensorflow as tf; print('GPU Available:', tf.config.list_physical_devices('GPU'))"
```

## 🔄 Updating the Application

```bash
# 1. Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Pull latest changes (if using git)
git pull

# 3. Update dependencies
pip install -r requirements.txt --upgrade

# 4. Restart server
cd backend
python app.py
```

## 🗂️ Directory Structure Check

Ensure you have this structure:
```
alzheimer_detection/
├── backend/                    ✅
│   ├── app.py
│   ├── gradcam_module.py
│   ├── report_generator.py
│   ├── metrics_calculator.py
│   └── risk_assessment.py
├── frontend/                   ✅
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/
│       │   └── styles.css
│       └── js/
│           └── main.js
├── models/                     ✅ (created automatically)
├── data/                       ✅
│   ├── test_images/
│   └── sample_data/
├── outputs/                    ✅ (created automatically)
│   ├── reports/
│   └── visualizations/
├── docs/                       ✅
│   └── README.md
├── requirements.txt            ✅
└── SETUP.md                    ✅ (this file)
```

## ✅ Verification Checklist

Before starting development, verify:

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed without errors
- [ ] Server starts without errors
- [ ] Can access http://localhost:5000
- [ ] Can see the main interface
- [ ] All navigation items work
- [ ] Can upload an image
- [ ] Health check endpoint responds

## 🎓 Next Steps

Once setup is complete:

1. **Test with sample data**: Upload a test MRI image
2. **Explore all features**: Try each section
3. **Read documentation**: Check docs/README.md
4. **Review code**: Understand how it works
5. **Customize**: Modify for your needs

## 💡 Tips

- Always activate virtual environment before running
- Keep terminal window open to see logs
- Check console for errors
- Use browser developer tools to debug frontend
- Start with sample images before real data

## 📞 Getting Help

If you encounter issues:

1. Check this troubleshooting guide
2. Review error messages carefully
3. Check server logs in terminal
4. Verify all dependencies are installed
5. Ensure virtual environment is activated

## 🎉 Success!

If you can:
- ✅ Access the web interface
- ✅ Upload and analyze an image
- ✅ See Grad-CAM visualization
- ✅ Generate a PDF report

**You're all set! Happy analyzing! 🧠🔬**

---

*Last Updated: February 2026*
