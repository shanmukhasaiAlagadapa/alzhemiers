"""
Clinical Report Generator
Creates professional PDF reports with analysis results, visualizations, and recommendations.
"""

import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

class ClinicalReportGenerator:
    """Generate professional clinical PDF reports."""
    
    def __init__(self):
        """Initialize report generator."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Section heading
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#0d47a1'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Normal text
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12
        ))
        
        # Risk text
        self.styles.add(ParagraphStyle(
            name='RiskText',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_LEFT,
            spaceAfter=6
        ))
    
    def generate(self, patient_info, prediction_results, risk_assessment=None, gradcam_image=None):
        """
        Generate a comprehensive clinical report.
        
        Args:
            patient_info: Dictionary with patient information
            prediction_results: Dictionary with prediction results
            risk_assessment: Dictionary with risk assessment data
            gradcam_image: Base64 encoded Grad-CAM image
        
        Returns:
            Path to generated PDF report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"clinical_report_{timestamp}.pdf"
        report_path = os.path.join(
            os.path.dirname(__file__), 
            '..', 'outputs', 'reports', 
            report_filename
        )
        
        # Create PDF
        doc = SimpleDocTemplate(report_path, pagesize=letter)
        story = []
        
        # Add sections
        story.extend(self._create_header(patient_info))
        story.append(Spacer(1, 0.3*inch))
        
        story.extend(self._create_patient_info(patient_info))
        story.append(Spacer(1, 0.2*inch))
        
        story.extend(self._create_prediction_section(prediction_results))
        story.append(Spacer(1, 0.2*inch))
        
        if gradcam_image:
            story.extend(self._create_gradcam_section(gradcam_image))
            story.append(Spacer(1, 0.2*inch))
        
        if risk_assessment:
            story.extend(self._create_risk_assessment_section(risk_assessment))
            story.append(Spacer(1, 0.2*inch))
        
        story.extend(self._create_recommendations_section(prediction_results, risk_assessment))
        story.append(Spacer(1, 0.3*inch))
        
        story.extend(self._create_disclaimer())
        
        # Build PDF
        doc.build(story)
        
        return report_path
    
    def _create_header(self, patient_info):
        """Create report header."""
        elements = []
        
        # Hospital header
        header_data = [
            ['🏥 ALZHEIMER\'S DETECTION CENTER', 'Report Date: ' + datetime.now().strftime("%Y-%m-%d %H:%M")],
        ]
        
        header_table = Table(header_data, colWidths=[4*inch, 2.5*inch])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e3f2fd')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#0d47a1')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
        ]))
        
        elements.append(header_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # Title
        elements.append(Paragraph("Clinical Diagnostic Report", self.styles['CustomTitle']))
        elements.append(Paragraph("AI-Assisted Alzheimer's Disease Assessment", self.styles['Normal']))
        
        return elements
    
    def _create_patient_info(self, patient_info):
        """Create patient information section."""
        elements = []
        elements.append(Paragraph("Patient Information", self.styles['SectionHeading']))
        
        patient_data = [
            ['Field', 'Value'],
            ['Patient ID', patient_info.get('patient_id', 'N/A')],
            ['Name', patient_info.get('name', 'N/A')],
            ['Age', str(patient_info.get('age', 'N/A'))],
            ['Gender', patient_info.get('gender', 'N/A')],
            ['Examination Date', datetime.now().strftime("%Y-%m-%d")],
        ]
        
        table = Table(patient_data, colWidths=[2*inch, 4.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f5f5f5'), colors.white]),
        ]))
        
        elements.append(table)
        return elements
    
    def _create_prediction_section(self, prediction_results):
        """Create MRI analysis results section."""
        elements = []
        elements.append(Paragraph("MRI Analysis Results", self.styles['SectionHeading']))
        
        prediction = prediction_results.get('prediction', 'N/A')
        confidence = prediction_results.get('confidence', 0)
        
        # Main prediction with color coding
        color_map = {
            'Non Demented': colors.HexColor('#4caf50'),
            'Very Mild Demented': colors.HexColor('#ff9800'),
            'Mild Demented': colors.HexColor('#ff5722'),
            'Moderate Demented': colors.HexColor('#c62828'),
        }
        
        prediction_color = color_map.get(prediction, colors.black)
        
        prediction_data = [
            ['Diagnosis', f'<font color="{prediction_color.hexval()}" size=14><b>{prediction}</b></font>'],
            ['Confidence Score', f'{confidence:.1%}'],
        ]
        
        pred_table = Table(prediction_data, colWidths=[2*inch, 4.5*inch])
        pred_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#eceff1')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        elements.append(pred_table)
        
        # Probability distribution
        elements.append(Spacer(1, 0.15*inch))
        elements.append(Paragraph("Probability Distribution", self.styles['Normal']))
        
        probabilities = prediction_results.get('probabilities', {})
        prob_data = [['Classification', 'Probability']]
        
        for label, prob in probabilities.items():
            prob_data.append([label, f'{prob:.1%}'])
        
        prob_table = Table(prob_data, colWidths=[3*inch, 3.5*inch])
        prob_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d47a1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#e8eaf6'), colors.white]),
        ]))
        
        elements.append(prob_table)
        
        return elements
    
    def _create_gradcam_section(self, gradcam_image):
        """Create Grad-CAM visualization section."""
        elements = []
        elements.append(Paragraph("Visual Explanation (Grad-CAM)", self.styles['SectionHeading']))
        
        explanation = Paragraph(
            "The image below shows which regions of the MRI scan influenced the AI's decision. "
            "Red/yellow areas represent higher attention regions, while blue/green areas represent lower attention. "
            "This visualization provides transparency into the model's reasoning.",
            self.styles['CustomNormal']
        )
        elements.append(explanation)
        elements.append(Spacer(1, 0.1*inch))
        
        # Note: In production, save the actual image file and reference it
        elements.append(Paragraph("(Grad-CAM visualization would be displayed here)", self.styles['Normal']))
        
        return elements
    
    def _create_risk_assessment_section(self, risk_assessment):
        """Create risk assessment section."""
        elements = []
        elements.append(Paragraph("Comprehensive Risk Assessment", self.styles['SectionHeading']))
        
        risk_score = risk_assessment.get('risk_score', 0)
        risk_level = risk_assessment.get('risk_level', 'Unknown')
        
        # Risk level color coding
        risk_colors = {
            'Low': colors.HexColor('#4caf50'),
            'Moderate': colors.HexColor('#ff9800'),
            'High': colors.HexColor('#ff5722'),
            'Very High': colors.HexColor('#c62828'),
        }
        
        risk_color = risk_colors.get(risk_level, colors.black)
        
        risk_data = [
            ['Risk Score', f'{risk_score:.0f}%'],
            ['Risk Level', f'<font color="{risk_color.hexval()}"><b>{risk_level}</b></font>'],
        ]
        
        risk_table = Table(risk_data, colWidths=[2*inch, 4.5*inch])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fce4ec')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        elements.append(risk_table)
        
        # Risk factors breakdown
        if 'factors' in risk_assessment:
            elements.append(Spacer(1, 0.15*inch))
            elements.append(Paragraph("Risk Factors Breakdown", self.styles['Normal']))
            
            factors = risk_assessment['factors']
            factors_data = [['Factor', 'Contribution']]
            
            for factor, contribution in factors.items():
                factors_data.append([factor, f'{contribution:.1%}'])
            
            factors_table = Table(factors_data, colWidths=[3*inch, 3.5*inch])
            factors_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e91e63')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8bbd0'), colors.white]),
            ]))
            
            elements.append(factors_table)
        
        return elements
    
    def _create_recommendations_section(self, prediction_results, risk_assessment=None):
        """Create clinical recommendations section."""
        elements = []
        elements.append(Paragraph("Clinical Recommendations", self.styles['SectionHeading']))
        
        prediction = prediction_results.get('prediction', '')
        
        recommendations = {
            'Non Demented': [
                'Continue regular cognitive screening every 2 years',
                'Maintain healthy lifestyle with regular exercise',
                'Ensure adequate sleep and social engagement',
                'Follow-up MRI not indicated at this time'
            ],
            'Very Mild Demented': [
                'Schedule follow-up appointment in 6 months',
                'Consider neuropsychological testing',
                'Begin cognitive rehabilitation therapy',
                'Repeat MRI in 12 months to monitor progression'
            ],
            'Mild Demented': [
                'Urgent neurological consultation recommended',
                'Initiate pharmacological intervention discussion',
                'Consider memory care program enrollment',
                'Repeat MRI in 6 months for progression monitoring'
            ],
            'Moderate Demented': [
                'Immediate specialist consultation required',
                'Advanced diagnostic workup indicated',
                'Comprehensive care plan development needed',
                'Aggressive therapeutic intervention consideration'
            ]
        }
        
        recs = recommendations.get(prediction, ['Consult with healthcare provider for personalized recommendations'])
        
        for i, rec in enumerate(recs, 1):
            rec_text = Paragraph(f'{i}. {rec}', self.styles['RiskText'])
            elements.append(rec_text)
        
        return elements
    
    def _create_disclaimer(self):
        """Create medical disclaimer section."""
        elements = []
        
        disclaimer_text = """
        <b>IMPORTANT DISCLAIMER:</b><br/>
        This report represents an AI-assisted analysis and should not be considered a definitive diagnosis. 
        Results must be interpreted by qualified medical professionals in conjunction with clinical examination, 
        patient history, and additional diagnostic testing. This analysis is intended to support clinical decision-making 
        and should not be used as the sole basis for treatment decisions. Always consult with qualified healthcare providers 
        for proper diagnosis and treatment recommendations.<br/><br/>
        <i>Report generated on {}</i>
        """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        elements.append(Paragraph(disclaimer_text, self.styles['Normal']))
        
        return elements
