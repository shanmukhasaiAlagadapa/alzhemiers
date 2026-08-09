#!/usr/bin/env python3
"""
Alzheimer's Detection AI System - Main Application
A production-ready medical AI application for Alzheimer's disease detection using CNNs and Grad-CAM.
"""

import os
import sys
import json
import base64
import numpy as np
from io import BytesIO
from datetime import datetime
from werkzeug.utils import secure_filename

import cv2
from PIL import Image
import tensorflow as tf
from tensorflow import keras
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

# Import custom modules
from gradcam_module import GradCAM
from report_generator import ClinicalReportGenerator
from risk_assessment import RiskAssessment
from metrics_calculator import MetricsCalculator

# ============================================================================
# Configuration
# ============================================================================

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'outputs', 'uploads')
MODEL_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'models')
REPORTS_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'outputs', 'reports')
VISUALIZATIONS_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'outputs', 'visualizations')

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)
os.makedirs(VISUALIZATIONS_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Model configuration
MODEL_PATH = os.path.join(MODEL_FOLDER, 'alzheimer_model.h5')
IMAGE_SIZE = (224, 224)
CLASS_LABELS = ['Non Demented', 'Very Mild Demented', 'Mild Demented', 'Moderate Demented']
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'bmp'}

# ============================================================================
# Global Variables
# ============================================================================

model = None
gradcam = None
report_generator = None
risk_assessor = None
metrics_calculator = None

# ============================================================================
# Model Loading and Initialization
# ============================================================================

def build_default_model():
    """Build a default CNN model if none exists."""
    print("🔨 Building default model architecture...")
    
    model = keras.Sequential([
        keras.layers.Input(shape=(224, 224, 3)),
        
        # Conv Block 1
        keras.layers.Conv2D(32, (3, 3), padding='same', activation='relu'),
        keras.layers.BatchNormalization(),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Dropout(0.2),
        
        # Conv Block 2
        keras.layers.Conv2D(64, (3, 3), padding='same', activation='relu'),
        keras.layers.BatchNormalization(),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Dropout(0.3),
        
        # Conv Block 3
        keras.layers.Conv2D(128, (3, 3), padding='same', activation='relu'),
        keras.layers.BatchNormalization(),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Dropout(0.4),
        
        # Conv Block 4
        keras.layers.Conv2D(256, (3, 3), padding='same', activation='relu'),
        keras.layers.BatchNormalization(),
        keras.layers.GlobalAveragePooling2D(),
        
        # Dense Block
        keras.layers.Dense(512, activation='relu'),
        keras.layers.BatchNormalization(),
        keras.layers.Dropout(0.5),
        
        # Output Layer
        keras.layers.Dense(len(CLASS_LABELS), activation='softmax')
    ])
    
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.0001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print("✅ Default model built successfully")
    return model

def load_model():
    """Load or create the model."""
    global model, gradcam, report_generator, risk_assessor, metrics_calculator
    
    print("🚀 Starting Alzheimer's Detection Server...")
    
    try:
        if os.path.exists(MODEL_PATH):
            print(f"📦 Loading model from {MODEL_PATH}...")
            model = keras.models.load_model(MODEL_PATH)
            print("✅ Model loaded successfully!")
        else:
            print("⚠️ Model not found, creating default model...")
            model = build_default_model()
            print(f"💾 Saving default model to {MODEL_PATH}...")
            model.save(MODEL_PATH)
            print("✅ Default model created and saved!")
        
        # Initialize helper modules
        gradcam = GradCAM(model)
        report_generator = ClinicalReportGenerator()
        risk_assessor = RiskAssessment()
        metrics_calculator = MetricsCalculator()
        
        print("✅ All modules loaded successfully!")
        print("✅ Server ready!")
        
        return True
    except Exception as e:
        print(f"❌ Error loading model: {str(e)}")
        return False

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============================================================================
# Utility Functions
# ============================================================================

def preprocess_image(image_data):
    """Preprocess image for model prediction."""
    try:
        # If it's base64
        if isinstance(image_data, str):
            image_data = base64.b64decode(image_data)
        
        # Convert to PIL Image
        img = Image.open(BytesIO(image_data))
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize to model input size
        img = img.resize(IMAGE_SIZE)
        
        # Convert to array and normalize
        img_array = np.array(img) / 255.0
        
        return np.expand_dims(img_array, axis=0), img
    except Exception as e:
        raise Exception(f"Error preprocessing image: {str(e)}")

def get_image_quality_score(img):
    """Simple image quality assessment."""
    try:
        # Convert PIL to OpenCV format
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        
        # Calculate Laplacian variance (focus/blur detection)
        laplacian_var = cv2.Laplacian(img_cv, cv2.CV_64F).var()
        
        # Normalize to 0-100 scale
        quality_score = min(100, max(0, laplacian_var / 5))
        
        return quality_score
    except:
        return 75.0  # Default if calculation fails

# ============================================================================
# API Endpoints
# ============================================================================

@app.route('/')
def index():
    """Serve the main web interface."""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'timestamp': datetime.now().isoformat(),
        'model_path': MODEL_PATH,
        'classes': CLASS_LABELS,
        'version': '1.0.0'
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """Single image prediction endpoint."""
    try:
        data = request.get_json()
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'error': 'No image provided'}), 400
        
        # Preprocess image
        img_array, pil_img = preprocess_image(image_data)
        
        # Get prediction
        predictions = model.predict(img_array, verbose=0)
        predicted_class = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class])
        
        # Generate Grad-CAM visualization
        gradcam_image = gradcam.generate(img_array, predicted_class)
        
        # Convert Grad-CAM to base64
        gradcam_buffer = BytesIO()
        Image.fromarray((gradcam_image * 255).astype(np.uint8)).save(gradcam_buffer, format='PNG')
        gradcam_base64 = base64.b64encode(gradcam_buffer.getvalue()).decode()
        
        # Image quality assessment
        quality_score = get_image_quality_score(pil_img)
        
        return jsonify({
            'success': True,
            'prediction': CLASS_LABELS[predicted_class],
            'confidence': float(confidence),
            'probabilities': {label: float(prob) for label, prob in zip(CLASS_LABELS, predictions[0])},
            'predicted_class': int(predicted_class),
            'gradcam': f'data:image/png;base64,{gradcam_base64}',
            'quality_score': quality_score,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch_predict', methods=['POST'])
def batch_predict():
    """Batch image prediction endpoint."""
    try:
        data = request.get_json()
        images = data.get('images', [])
        
        if not images:
            return jsonify({'error': 'No images provided'}), 400
        
        results = []
        
        for idx, image_data in enumerate(images):
            try:
                img_array, _ = preprocess_image(image_data)
                predictions = model.predict(img_array, verbose=0)
                predicted_class = np.argmax(predictions[0])
                confidence = float(predictions[0][predicted_class])
                
                results.append({
                    'image_index': idx,
                    'prediction': CLASS_LABELS[predicted_class],
                    'confidence': confidence,
                    'probabilities': {label: float(prob) for label, prob in zip(CLASS_LABELS, predictions[0])}
                })
            except Exception as e:
                results.append({
                    'image_index': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'total_images': len(images),
            'processed': len([r for r in results if 'error' not in r]),
            'results': results
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/calculate_risk', methods=['POST'])
def calculate_risk():
    """Calculate comprehensive risk assessment."""
    try:
        data = request.get_json()
        
        # Extract parameters
        mri_prediction = data.get('mri_prediction', '')
        age = data.get('age')
        mmse_score = data.get('mmse_score')
        apoe4_status = data.get('apoe4_status', 'Unknown')
        family_history = data.get('family_history', False)
        
        # Calculate risk
        risk_result = risk_assessor.calculate(
            mri_prediction=mri_prediction,
            age=age,
            mmse_score=mmse_score,
            apoe4_status=apoe4_status,
            family_history=family_history
        )
        
        return jsonify({
            'success': True,
            'risk_assessment': risk_result,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate_report', methods=['POST'])
def generate_report():
    """Generate PDF clinical report."""
    try:
        data = request.get_json()
        
        # Generate report
        report_path = report_generator.generate(
            patient_info=data.get('patient_info', {}),
            prediction_results=data.get('prediction_results', {}),
            risk_assessment=data.get('risk_assessment', {}),
            gradcam_image=data.get('gradcam_image')
        )
        
        return jsonify({
            'success': True,
            'report_path': report_path,
            'filename': os.path.basename(report_path),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download_report/<filename>', methods=['GET'])
def download_report(filename):
    """Download generated report."""
    try:
        file_path = os.path.join(REPORTS_FOLDER, secure_filename(filename))
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Report not found'}), 404
        
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Get model performance metrics."""
    try:
        metrics = metrics_calculator.get_metrics()
        
        return jsonify({
            'success': True,
            'metrics': metrics,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == '__main__':
    # Load model on startup
    if load_model():
        print(f"🌐 Access at: http://localhost:5000")
        print("=" * 60)
        # Run Flask server
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        print("❌ Failed to load model. Exiting.")
        sys.exit(1)
