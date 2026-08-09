/**
 * Alzheimer's Detection System - Frontend JavaScript
 * Handles UI interactions, API calls, and data management
 */

// ============================================================================
// Global State
// ============================================================================

const AppState = {
    currentSection: 'analyze',
    selectedImage: null,
    analysisResults: null,
    isLoading: false
};

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

function initializeApp() {
    setupEventListeners();
    checkSystemHealth();
    loadMetrics();
}

// ============================================================================
// Event Listeners Setup
// ============================================================================

function setupEventListeners() {
    // Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', handleNavigation);
    });
    
    // Upload area
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.addEventListener('click', () => {
        document.getElementById('imageInput').click();
    });
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.background = 'rgba(25, 118, 210, 0.2)';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.background = 'rgba(21, 101, 192, 0.05)';
    });
    
    uploadArea.addEventListener('drop', handleImageDrop);
    
    // Image input
    document.getElementById('imageInput').addEventListener('change', handleImageSelect);
    
    // Analyze button
    document.getElementById('analyzeBtn').addEventListener('click', analyzeImage);
}

// ============================================================================
// Navigation
// ============================================================================

function handleNavigation(e) {
    e.preventDefault();
    
    // Update active nav item
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    e.currentTarget.classList.add('active');
    
    // Update active section
    const section = e.currentTarget.getAttribute('data-section');
    AppState.currentSection = section;
    
    document.querySelectorAll('.content-section').forEach(sec => {
        sec.classList.remove('active');
    });
    document.getElementById(section).classList.add('active');
    
    // Load section-specific data
    if (section === 'metrics') {
        loadMetrics();
    }
}

// ============================================================================
// Image Handling
// ============================================================================

function handleImageDrop(e) {
    e.preventDefault();
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleImageFile(files[0]);
    }
}

function handleImageSelect(e) {
    if (e.target.files.length > 0) {
        handleImageFile(e.target.files[0]);
    }
}

function handleImageFile(file) {
    if (!isValidImageFile(file)) {
        showToast('Please select a valid image file (JPG, PNG, GIF, BMP)', 'error');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = (e) => {
        AppState.selectedImage = e.target.result;
        displayImagePreview(e.target.result);
    };
    reader.readAsDataURL(file);
}

function isValidImageFile(file) {
    const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/bmp'];
    return validTypes.includes(file.type) && file.size < 50 * 1024 * 1024;
}

function displayImagePreview(imageData) {
    const preview = document.getElementById('imagePreview');
    preview.innerHTML = `
        <div class="preview-item">
            <img src="${imageData}" alt="Preview">
        </div>
    `;
}

// ============================================================================
// Analysis
// ============================================================================

async function analyzeImage() {
    if (!AppState.selectedImage) {
        showToast('Please select an MRI image first', 'error');
        return;
    }
    
    setLoading(true);
    
    try {
        // Prepare data
        const base64Image = AppState.selectedImage.split(',')[1];
        
        const requestBody = {
            image: base64Image
        };
        
        // Call API
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });
        
        if (!response.ok) {
            throw new Error('Analysis failed');
        }
        
        const results = await response.json();
        AppState.analysisResults = results;
        
        // Display results
        displayAnalysisResults(results);
        
        showToast('Analysis completed successfully', 'success');
    } catch (error) {
        console.error('Error:', error);
        showToast('Error analyzing image: ' + error.message, 'error');
    } finally {
        setLoading(false);
    }
}

function displayAnalysisResults(results) {
    const container = document.getElementById('resultsContainer');
    
    if (!results.success) {
        container.innerHTML = '<div class="card"><p>Error: ' + results.error + '</p></div>';
        return;
    }
    
    const diagnosis = results.prediction;
    const confidence = results.confidence;
    const probabilities = results.probabilities;
    const gradcam = results.gradcam;
    const quality = results.quality_score;
    
    // Determine diagnosis color
    let badgeClass = 'non-demented';
    if (diagnosis.includes('Very Mild')) badgeClass = 'very-mild';
    else if (diagnosis.includes('Mild')) badgeClass = 'mild';
    else if (diagnosis.includes('Moderate')) badgeClass = 'moderate';
    
    let resultsHTML = `
        <div class="results-grid">
            <div class="result-card">
                <h4>Diagnosis</h4>
                <span class="diagnosis-badge ${badgeClass}">${diagnosis}</span>
            </div>
            
            <div class="result-card">
                <h4>Confidence Score</h4>
                <div class="result-value">${(confidence * 100).toFixed(1)}%</div>
                <div class="confidence-meter">
                    <div class="meter-bar">
                        <div class="meter-fill" style="width: ${confidence * 100}%"></div>
                    </div>
                </div>
            </div>
            
            <div class="result-card">
                <h4>Image Quality</h4>
                <div class="result-value">${quality.toFixed(1)}%</div>
                <div class="result-subtitle">Assessment Quality</div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 20px;">
            <h3>📊 Probability Distribution</h3>
            <div>
    `;
    
    for (const [label, prob] of Object.entries(probabilities)) {
        const percentage = (prob * 100).toFixed(1);
        resultsHTML += `
            <div class="prob-item">
                <div class="prob-label">${label}</div>
                <div class="prob-bar">
                    <div class="prob-fill" style="width: ${prob * 100}%"></div>
                </div>
                <div class="prob-value">${percentage}%</div>
            </div>
        `;
    }
    
    resultsHTML += `
            </div>
        </div>
    `;
    
    // Add Grad-CAM visualization
    if (gradcam) {
        resultsHTML += `
            <div class="card" style="margin-top: 20px;">
                <h3>🎨 Visual Explanation (Grad-CAM)</h3>
                <p style="margin-bottom: 15px; color: var(--text-secondary); font-size: 13px;">
                    The heatmap shows which regions of the MRI influenced the AI's decision.
                    Red/yellow areas = higher attention | Blue/green areas = lower attention
                </p>
                <div class="visualization-container">
                    <img src="${gradcam}" alt="Grad-CAM Visualization">
                </div>
            </div>
        `;
    }
    
    // Add risk assessment if patient info provided
    const age = document.getElementById('patientAge').value;
    const mmseScore = document.getElementById('mmseScore').value;
    
    if (age || mmseScore) {
        resultsHTML += `
            <div class="card" style="margin-top: 20px;">
                <h3>⚠️ Risk Assessment</h3>
                <button class="btn btn-primary" onclick="calculateRisk('${diagnosis}')">
                    <i class="fas fa-calculator"></i> Calculate Risk
                </button>
            </div>
        `;
    }
    
    // Add PDF report button
    resultsHTML += `
        <button class="btn btn-secondary" style="margin-top: 20px;" onclick="generateReport('${diagnosis}')">
            <i class="fas fa-file-pdf"></i> Generate PDF Report
        </button>
    `;
    
    container.innerHTML = resultsHTML;
}

async function calculateRisk(diagnosis) {
    const age = document.getElementById('patientAge').value;
    const mmseScore = document.getElementById('mmseScore').value;
    const apoe4 = document.getElementById('apoe4Status').value;
    const familyHistory = document.getElementById('familyHistory').checked;
    
    if (!age && !mmseScore) {
        showToast('Please enter age or MMSE score for risk assessment', 'error');
        return;
    }
    
    setLoading(true);
    
    try {
        const response = await fetch('/api/calculate_risk', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                mri_prediction: diagnosis,
                age: age ? parseInt(age) : null,
                mmse_score: mmseScore ? parseInt(mmseScore) : null,
                apoe4_status: apoe4,
                family_history: familyHistory
            })
        });
        
        if (!response.ok) throw new Error('Risk calculation failed');
        
        const result = await response.json();
        displayRiskAssessment(result.risk_assessment);
        
        showToast('Risk assessment completed', 'success');
    } catch (error) {
        showToast('Error calculating risk: ' + error.message, 'error');
    } finally {
        setLoading(false);
    }
}

function displayRiskAssessment(riskData) {
    const riskScore = riskData.risk_score;
    const riskLevel = riskData.risk_level;
    
    let riskClass = 'low';
    if (riskLevel === 'Moderate') riskClass = 'moderate';
    else if (riskLevel === 'High') riskClass = 'high';
    else if (riskLevel === 'Very High') riskClass = 'very-high';
    
    let html = `
        <div class="risk-gauge">
            <div class="risk-circle ${riskClass}">
                ${riskScore.toFixed(0)}%
            </div>
            <h4>Risk Level: ${riskLevel}</h4>
            <p style="color: var(--text-secondary); font-size: 13px;">${riskData.clinical_interpretation}</p>
        </div>
    `;
    
    // Add results to container
    const container = document.getElementById('resultsContainer');
    const card = document.createElement('div');
    card.className = 'card';
    card.style.marginTop = '20px';
    card.innerHTML = html;
    container.appendChild(card);
}

async function generateReport(diagnosis) {
    if (!AppState.analysisResults) {
        showToast('No analysis results to generate report from', 'error');
        return;
    }
    
    setLoading(true);
    
    try {
        const patientInfo = {
            patient_id: document.getElementById('patientId').value || 'N/A',
            name: document.getElementById('patientName').value || 'N/A',
            age: document.getElementById('patientAge').value || 'N/A',
            gender: document.getElementById('patientGender').value || 'N/A'
        };
        
        const response = await fetch('/api/generate_report', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_info: patientInfo,
                prediction_results: AppState.analysisResults,
                risk_assessment: {},
                gradcam_image: AppState.analysisResults.gradcam
            })
        });
        
        if (!response.ok) throw new Error('Report generation failed');
        
        const result = await response.json();
        
        // Download report
        window.location.href = `/api/download_report/${result.filename}`;
        
        showToast('Report generated successfully', 'success');
    } catch (error) {
        showToast('Error generating report: ' + error.message, 'error');
    } finally {
        setLoading(false);
    }
}

// ============================================================================
// Metrics and Dashboard
// ============================================================================

async function loadMetrics() {
    try {
        const response = await fetch('/api/metrics');
        if (!response.ok) throw new Error('Failed to load metrics');
        
        const data = await response.json();
        if (data.success) {
            displayMetrics(data.metrics);
        }
    } catch (error) {
        console.error('Error loading metrics:', error);
    }
}

function displayMetrics(metrics) {
    const container = document.getElementById('metricsContainer');
    
    let html = `
        <div class="grid">
            <div class="result-card">
                <h4>Overall Accuracy</h4>
                <div class="result-value">${(metrics.overall.accuracy * 100).toFixed(1)}%</div>
            </div>
            
            <div class="result-card">
                <h4>Total Samples</h4>
                <div class="result-value">${metrics.overall.total_samples}</div>
            </div>
            
            <div class="result-card">
                <h4>Training Time</h4>
                <div class="result-value">${metrics.overall.training_time}</div>
            </div>
        </div>
        
        <div class="card" style="margin-top: 20px;">
            <h3>Per-Class Performance</h3>
            <table style="width: 100%; border-collapse: collapse;">
                <thead>
                    <tr style="border-bottom: 2px solid var(--border);">
                        <th style="text-align: left; padding: 10px;">Class</th>
                        <th style="text-align: center; padding: 10px;">Precision</th>
                        <th style="text-align: center; padding: 10px;">Recall</th>
                        <th style="text-align: center; padding: 10px;">F1-Score</th>
                        <th style="text-align: center; padding: 10px;">Support</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    for (const [className, classMetrics] of Object.entries(metrics.per_class)) {
        html += `
            <tr style="border-bottom: 1px solid var(--border);">
                <td style="padding: 10px;">${className}</td>
                <td style="text-align: center; padding: 10px;">${(classMetrics.precision * 100).toFixed(1)}%</td>
                <td style="text-align: center; padding: 10px;">${(classMetrics.recall * 100).toFixed(1)}%</td>
                <td style="text-align: center; padding: 10px;">${(classMetrics.f1_score * 100).toFixed(1)}%</td>
                <td style="text-align: center; padding: 10px;">${classMetrics.support}</td>
            </tr>
        `;
    }
    
    html += `
                </tbody>
            </table>
        </div>
    `;
    
    if (metrics.summary.recommendations && metrics.summary.recommendations.length > 0) {
        html += `
            <div class="card" style="margin-top: 20px;">
                <h3>📋 Recommendations</h3>
        `;
        
        metrics.summary.recommendations.forEach(rec => {
            html += `<p style="margin-bottom: 10px;"><i class="fas fa-check" style="color: var(--success);"></i> ${rec}</p>`;
        });
        
        html += `</div>`;
    }
    
    container.innerHTML = html;
}

// ============================================================================
// System Health Check
// ============================================================================

async function checkSystemHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        const statusEl = document.getElementById('systemStatus');
        if (data.status === 'healthy' && data.model_loaded) {
            statusEl.innerHTML = '<span class="status-dot"></span><span class="status-text">System Healthy</span>';
        } else {
            statusEl.innerHTML = '<span class="status-dot" style="background: var(--warning);"></span><span class="status-text">Model Loading</span>';
        }
    } catch (error) {
        console.error('Health check failed:', error);
        const statusEl = document.getElementById('systemStatus');
        statusEl.innerHTML = '<span class="status-dot" style="background: var(--danger);"></span><span class="status-text">Offline</span>';
    }
}

// ============================================================================
// Utility Functions
// ============================================================================

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast show ${type}`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 4000);
}

function setLoading(isLoading) {
    AppState.isLoading = isLoading;
    const spinner = document.getElementById('loadingSpinner');
    const btn = document.getElementById('analyzeBtn');
    
    if (isLoading) {
        spinner.classList.remove('hidden');
        btn.disabled = true;
    } else {
        spinner.classList.add('hidden');
        btn.disabled = false;
    }
}
