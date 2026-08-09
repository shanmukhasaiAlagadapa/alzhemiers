"""
Risk Assessment Module
Multi-factor risk assessment for Alzheimer's disease.
"""

class RiskAssessment:
    """Calculate comprehensive risk assessment based on multiple factors."""
    
    # Risk weights (must sum to 1.0)
    WEIGHTS = {
        'mri_result': 0.30,      # 30% - MRI classification
        'age': 0.25,             # 25% - Age factor
        'mmse_score': 0.30,      # 30% - Cognitive testing
        'apoe4_status': 0.10,    # 10% - Genetic factors
        'family_history': 0.05   # 5% - Family history
    }
    
    # MRI classification to risk mapping
    MRI_RISK_MAP = {
        'Non Demented': 0.05,
        'Very Mild Demented': 0.35,
        'Mild Demented': 0.65,
        'Moderate Demented': 0.95
    }
    
    # MMSE score ranges (lower is worse)
    # MMSE: 30 = Normal, <24 = Cognitive impairment
    MMSE_THRESHOLDS = {
        'normal': {'range': (24, 30), 'risk': 0.10},
        'mild_impairment': {'range': (18, 23), 'risk': 0.45},
        'moderate_impairment': {'range': (0, 17), 'risk': 0.85}
    }
    
    def __init__(self):
        """Initialize risk assessor."""
        pass
    
    def calculate(self, mri_prediction, age=None, mmse_score=None, 
                 apoe4_status='Unknown', family_history=False):
        """
        Calculate comprehensive risk assessment.
        
        Args:
            mri_prediction: MRI classification (string)
            age: Patient age (int, optional)
            mmse_score: Mini-Mental State Exam score (int 0-30, optional)
            apoe4_status: APOE4 genetic status (Unknown/Homozygous/Heterozygous)
            family_history: Family history of Alzheimer's (bool)
        
        Returns:
            Dictionary with risk assessment results
        """
        
        # Initialize risk factors
        risk_factors = {}
        
        # 1. MRI-based risk (30%)
        mri_risk = self._calculate_mri_risk(mri_prediction)
        risk_factors['mri_result'] = mri_risk
        
        # 2. Age-based risk (25%)
        age_risk = self._calculate_age_risk(age) if age else None
        if age_risk is not None:
            risk_factors['age'] = age_risk
        
        # 3. MMSE-based cognitive risk (30%)
        mmse_risk = self._calculate_mmse_risk(mmse_score) if mmse_score is not None else None
        if mmse_risk is not None:
            risk_factors['mmse_score'] = mmse_risk
        
        # 4. Genetic risk (10%)
        genetic_risk = self._calculate_genetic_risk(apoe4_status)
        risk_factors['apoe4_status'] = genetic_risk
        
        # 5. Family history risk (5%)
        family_risk = 0.30 if family_history else 0.05
        risk_factors['family_history'] = family_risk
        
        # Calculate weighted risk score
        risk_score = self._calculate_weighted_risk(risk_factors)
        
        # Determine risk level
        risk_level = self._get_risk_level(risk_score)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(risk_score, risk_level, mri_prediction)
        
        # Calculate active factors
        active_factors = {k: v for k, v in risk_factors.items() if v is not None}
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'factors': active_factors,
            'factor_details': {
                'mri_risk': mri_risk,
                'age_risk': age_risk,
                'mmse_risk': mmse_risk,
                'genetic_risk': genetic_risk,
                'family_history_risk': family_risk
            },
            'recommendations': recommendations,
            'clinical_interpretation': self._get_clinical_interpretation(risk_level, mri_prediction)
        }
    
    def _calculate_mri_risk(self, mri_prediction):
        """Calculate risk based on MRI classification."""
        return self.MRI_RISK_MAP.get(mri_prediction, 0.50)
    
    def _calculate_age_risk(self, age):
        """
        Calculate risk based on age.
        Alzheimer's risk increases with age, especially after 65.
        """
        if age is None:
            return None
        
        if age < 40:
            return 0.05
        elif age < 50:
            return 0.10
        elif age < 60:
            return 0.20
        elif age < 70:
            return 0.40
        elif age < 80:
            return 0.60
        else:  # 80+
            return 0.80
    
    def _calculate_mmse_risk(self, mmse_score):
        """Calculate cognitive risk based on MMSE score."""
        if mmse_score is None:
            return None
        
        # Normalize MMSE score (0-30)
        mmse_score = max(0, min(30, mmse_score))
        
        if mmse_score >= 24:
            return 0.10  # Normal
        elif mmse_score >= 18:
            return 0.45  # Mild cognitive impairment
        elif mmse_score >= 11:
            return 0.70  # Moderate cognitive impairment
        else:
            return 0.90  # Severe cognitive impairment
    
    def _calculate_genetic_risk(self, apoe4_status):
        """Calculate genetic risk based on APOE4 status."""
        risk_map = {
            'Homozygous': 0.45,       # ε4/ε4 - Very high risk
            'Heterozygous': 0.25,     # ε4/ε3 or ε4/ε2 - Increased risk
            'Negative': 0.08,         # No ε4 allele - Lower risk
            'Unknown': 0.15            # Default/Unknown
        }
        return risk_map.get(apoe4_status, 0.15)
    
    def _calculate_weighted_risk(self, risk_factors):
        """Calculate final risk score using weighted average."""
        total_weight = 0
        weighted_sum = 0
        
        for factor, risk_value in risk_factors.items():
            if risk_value is not None:
                weight = self.WEIGHTS.get(factor, 0)
                weighted_sum += risk_value * weight
                total_weight += weight
        
        # Normalize by total weight used
        if total_weight > 0:
            risk_score = (weighted_sum / total_weight) * 100
        else:
            risk_score = 50  # Default if no factors
        
        # Clamp to 0-100
        return max(0, min(100, risk_score))
    
    def _get_risk_level(self, risk_score):
        """Convert numerical risk score to categorical level."""
        if risk_score < 20:
            return 'Low'
        elif risk_score < 40:
            return 'Moderate'
        elif risk_score < 70:
            return 'High'
        else:
            return 'Very High'
    
    def _generate_recommendations(self, risk_score, risk_level, mri_prediction):
        """Generate clinical recommendations based on risk."""
        recommendations = []
        
        # MRI-based recommendations
        mri_recs = {
            'Non Demented': [
                'Continue regular cognitive screening every 2 years',
                'Maintain healthy lifestyle with regular exercise and cognitive engagement',
                'Ensure 7-9 hours of sleep daily'
            ],
            'Very Mild Demented': [
                'Schedule follow-up appointment in 6 months',
                'Consider neuropsychological evaluation',
                'Implement cognitive training programs',
                'Repeat MRI in 12 months'
            ],
            'Mild Demented': [
                'Urgent neurology consultation recommended',
                'Consider medication therapy (cholinesterase inhibitors)',
                'Enroll in cognitive rehabilitation programs',
                'Repeat MRI in 6 months'
            ],
            'Moderate Demented': [
                'Immediate specialist consultation required',
                'Comprehensive geriatric assessment needed',
                'Advanced pharmacotherapy consideration',
                'Plan for long-term care coordination'
            ]
        }
        
        recommendations.extend(mri_recs.get(mri_prediction, []))
        
        # Risk level based recommendations
        if risk_level == 'Very High':
            recommendations.extend([
                'Urgent medical evaluation required',
                'Consider advanced neuroimaging (PET, fMRI)',
                'Biomarker testing (CSF or blood-based markers)',
                'Initiate comprehensive care planning'
            ])
        elif risk_level == 'High':
            recommendations.extend([
                'Accelerated follow-up schedule (3-6 months)',
                'Specialist evaluation strongly recommended',
                'Medication therapy consideration',
                'Family counseling and support program enrollment'
            ])
        elif risk_level == 'Moderate':
            recommendations.extend([
                'Regular follow-up every 6-12 months',
                'Lifestyle modification emphasis',
                'Cognitive activity increase',
                'Consider preventive interventions'
            ])
        
        return list(dict.fromkeys(recommendations))  # Remove duplicates
    
    def _get_clinical_interpretation(self, risk_level, mri_prediction):
        """Get detailed clinical interpretation."""
        interpretations = {
            'Low': (
                'The assessment indicates a low risk profile for Alzheimer\'s disease. '
                'Continued monitoring and maintenance of cognitive health through lifestyle measures is recommended.'
            ),
            'Moderate': (
                'The assessment indicates a moderate risk profile. Regular follow-up examinations and '
                'consideration of preventive strategies are recommended.'
            ),
            'High': (
                'The assessment indicates a high risk profile. Close medical follow-up and '
                'specialist consultation are strongly recommended to monitor for disease progression.'
            ),
            'Very High': (
                'The assessment indicates a very high risk profile requiring immediate specialist evaluation. '
                'Comprehensive diagnostic workup and consideration of advanced therapeutic interventions are warranted.'
            )
        }
        
        base_interpretation = interpretations.get(risk_level, 'Unable to generate interpretation')
        
        # Add MRI-specific note
        if mri_prediction == 'Moderate Demented':
            base_interpretation += ' Imaging findings are consistent with advanced neurodegeneration.'
        elif mri_prediction == 'Mild Demented':
            base_interpretation += ' Imaging shows significant changes consistent with dementia.'
        elif mri_prediction == 'Very Mild Demented':
            base_interpretation += ' Imaging shows subtle changes that warrant close monitoring.'
        
        return base_interpretation
