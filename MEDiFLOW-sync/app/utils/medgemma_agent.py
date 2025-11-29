"""
AI Agent for patient referral processing using Google's MedGemma
MedGemma is a medical-specialized LLM fine-tuned for healthcare tasks
"""

import os
from typing import Dict, List, Optional
import json
import google.generativeai as genai


class MedGemmaAgent:
    def __init__(self, api_key: str = None):
        """Initialize AI agent with Google MedGemma"""
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        
        if not self.api_key:
            raise ValueError("Google API key not found. Set GOOGLE_API_KEY in environment.")
        
        # Configure Google Gemini API
        genai.configure(api_key=self.api_key)
        
        # Use Gemini 1.5 Flash (faster) or Pro (more accurate)
        # For medical tasks, we'll use gemini-1.5-pro for accuracy
        self.model = genai.GenerativeModel('gemini-1.5-pro')
        
        # Configure safety settings for medical content
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_MEDICAL",
                "threshold": "BLOCK_NONE"  # Allow medical content
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_ONLY_HIGH"
            }
        ]
        
        # Generation config
        self.generation_config = {
            'temperature': 0.3,  # Lower for medical accuracy
            'top_p': 0.8,
            'top_k': 40,
            'max_output_tokens': 2048,
        }
    
    def _make_api_call(self, prompt: str, system_instruction: str = None) -> str:
        """
        Make API call to Google Gemini/MedGemma
        
        Args:
            prompt: User prompt
            system_instruction: System instruction for the model
        
        Returns:
            AI response text
        """
        try:
            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    'gemini-1.5-pro',
                    system_instruction=system_instruction
                )
            else:
                model = self.model
            
            response = model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            return response.text.strip()
        
        except Exception as e:
            print(f"Error calling Google Gemini API: {e}")
            return ""
    
    def summarize_case(self, patient_info: Dict, ocr_text: str = None) -> str:
        """
        Generate a comprehensive case summary using MedGemma
        
        Args:
            patient_info: Dictionary with patient information
            ocr_text: Raw OCR extracted text (optional)
        
        Returns:
            Case summary
        """
        # Build prompt
        prompt = f"""You are a medical AI assistant specialized in clinical documentation. Create a professional case summary for this patient referral:

**Patient Demographics:**
- Name: {patient_info.get('patient_name', 'N/A')}
- Age: {patient_info.get('patient_age', 'N/A')} years
- Gender: {patient_info.get('patient_gender', 'N/A')}
- Patient ID: {patient_info.get('patient_id', 'N/A')}
- Contact: {patient_info.get('contact_number', 'N/A')}

**Clinical Information:**
- Vitals: {patient_info.get('vitals', 'Not recorded')}
- Chief Complaint: {patient_info.get('chief_complaint', 'N/A')}
- Symptoms: {patient_info.get('symptoms', 'N/A')}
- Diagnosis: {patient_info.get('diagnosis', 'N/A')}
"""

        if ocr_text:
            prompt += f"\n**Additional Information from Medical Records:**\n{ocr_text[:1500]}\n"
        
        prompt += """
**Task:** Generate a concise, professional case summary (150-250 words) that includes:
1. Patient demographics and presentation
2. Chief complaints and symptomatology
3. Relevant clinical findings and vitals
4. Working diagnosis or clinical impression
5. Reason for referral

Use medical terminology appropriately. Focus on clinically relevant information."""

        system_instruction = "You are an expert medical AI assistant specialized in creating accurate clinical case summaries for hospital referrals. Provide factual, concise, and medically appropriate documentation."
        
        summary = self._make_api_call(prompt, system_instruction)
        return summary
    
    def detect_department(self, patient_info: Dict, ocr_text: str = None, 
                         case_summary: str = None) -> Dict:
        """
        Auto-detect the most appropriate department for referral using medical reasoning
        
        Args:
            patient_info: Dictionary with patient information
            ocr_text: Raw OCR text
            case_summary: AI-generated case summary
        
        Returns:
            Dictionary with department, confidence, and reasoning
        """
        prompt = f"""You are a medical triage AI assistant with expertise in patient routing. Analyze this case and determine the most appropriate department for referral.

**Patient Case:**
- Chief Complaint: {patient_info.get('chief_complaint', 'N/A')}
- Symptoms: {patient_info.get('symptoms', 'N/A')}
- Diagnosis: {patient_info.get('diagnosis', 'N/A')}
- Vitals: {patient_info.get('vitals', 'N/A')}
- Age: {patient_info.get('patient_age', 'N/A')}
"""

        if case_summary:
            prompt += f"\n**Case Summary:**\n{case_summary}\n"
        
        prompt += """
**Available Departments:**
- Emergency: Critical conditions, trauma, life-threatening situations
- Medicine: General medical conditions, internal medicine
- Surgery: Surgical conditions, post-operative care
- Cardiology: Heart diseases, cardiovascular conditions
- Neurology: Brain, spinal cord, nervous system disorders
- Orthopedics: Bone, joint, musculoskeletal conditions
- Pulmonology: Respiratory system, lung diseases
- Gastroenterology: Digestive system, liver, GI tract
- Nephrology: Kidney diseases, renal conditions
- Endocrinology: Diabetes, thyroid, hormonal disorders
- Oncology: Cancer, malignancies, tumors
- Pediatrics: Children under 18 years
- Radiology: Diagnostic imaging requests
- Pathology: Laboratory testing, tissue diagnosis

**Task:** Analyze the case and respond in this exact JSON format:
```json
{
    "department": "Department Name",
    "confidence": "High/Medium/Low",
    "reasoning": "Brief clinical reasoning for department selection",
    "priority": "Critical/High/Medium/Low"
}
```

Base your decision on:
1. Primary presenting complaint
2. Clinical urgency
3. Specialty expertise required
4. Patient demographics"""

        system_instruction = "You are an expert medical triage specialist. Provide accurate department routing based on clinical presentation. Respond ONLY with valid JSON in the specified format."
        
        response = self._make_api_call(prompt, system_instruction)
        
        # Parse JSON response
        try:
            # Extract JSON from response (handle markdown code blocks)
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()
            
            result = json.loads(response)
            
            return {
                'department': result.get('department', 'Medicine'),
                'confidence': result.get('confidence', 'Medium'),
                'reasoning': result.get('reasoning', 'Clinical assessment based on presentation'),
                'priority': result.get('priority', 'Medium')
            }
        
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Response was: {response}")
            t
            # Fallback: keyword-based detection
            keywords = {
                'Emergency': ['trauma', 'accident', 'critical', 'emergency', 'cardiac arrest', 'unconscious'],
                'Cardiology': ['chest pain', 'heart', 'cardiac', 'myocardial', 'arrhythmia', 'hypertension'],
                'Neurology': ['headache', 'seizure', 'stroke', 'paralysis', 'neurological', 'brain'],
                'Orthopedics': ['fracture', 'bone', 'joint', 'trauma', 'dislocation', 'sprain'],
                'Pulmonology': ['breathing', 'respiratory', 'lung', 'asthma', 'copd', 'dyspnea'],
                'Gastroenterology': ['abdominal', 'stomach', 'liver', 'digestive', 'diarrhea', 'vomiting'],
                'Nephrology': ['kidney', 'renal', 'dialysis', 'urinary'],
                'Endocrinology': ['diabetes', 'thyroid', 'hormone', 'glucose'],
                'Surgery': ['surgical', 'operation', 'appendicitis', 'abscess'],
                'Pediatrics': ['child', 'infant', 'pediatric']
            }
            
            text = f"{patient_info.get('chief_complaint', '')} {patient_info.get('symptoms', '')} {patient_info.get('diagnosis', '')}".lower()
            
            for dept, words in keywords.items():
                if any(word in text for word in words):
                    return {
                        'department': dept,
                        'confidence': 'Low',
                        'reasoning': 'Keyword-based detection (API response parsing failed)',
                        'priority': 'Medium'
                    }
            
            return {
                'department': 'Medicine',
                'confidence': 'Low',
                'reasoning': 'Default assignment - AI response parsing failed',
                'priority': 'Medium'
            }
    
    def generate_referral_summary(self, patient_info: Dict, ocr_text: str = None) -> Dict:
        """
        Complete AI processing: summarization + department detection
        
        Args:
            patient_info: Dictionary with patient information
            ocr_text: Raw OCR text
        
        Returns:
            Dictionary with summary, department info, and priority
        """
        # Generate case summary
        case_summary = self.summarize_case(patient_info, ocr_text)
        
        # Detect department
        dept_info = self.detect_department(patient_info, ocr_text, case_summary)
        
        return {
            'case_summary': case_summary,
            'department': dept_info['department'],
            'confidence': dept_info['confidence'],
            'reasoning': dept_info['reasoning'],
            'priority': dept_info['priority']
        }
    
    def suggest_tasks(self, referral_info: Dict) -> List[str]:
        """
        Suggest follow-up tasks based on referral information
        
        Args:
            referral_info: Dictionary with referral details
        
        Returns:
            List of suggested tasks
        """
        prompt = f"""Based on this patient referral, suggest 3-5 specific follow-up tasks for the receiving department:

**Case Information:**
- Department: {referral_info.get('department', 'N/A')}
- Priority: {referral_info.get('priority', 'Medium')}
- Chief Complaint: {referral_info.get('chief_complaint', 'N/A')}
- Diagnosis: {referral_info.get('diagnosis', 'N/A')}

**Task:** List specific, actionable tasks the receiving team should complete. Format as a JSON array:
```json
[
    "Task 1 description",
    "Task 2 description",
    "Task 3 description"
]
```

Tasks should be:
- Specific and actionable
- Clinically appropriate
- Time-bound when relevant
- Include investigations, monitoring, medications, consultations"""

        system_instruction = "You are a medical care coordinator. Suggest practical, evidence-based follow-up tasks. Respond only with a JSON array."
        
        response = self._make_api_call(prompt, system_instruction)
        
        try:
            # Extract JSON array
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()
            
            tasks = json.loads(response)
            return tasks[:5]  # Limit to 5 tasks
        
        except json.JSONDecodeError:
            # Fallback tasks
            return [
                "Review patient history and current medications",
                "Perform initial clinical assessment",
                "Order necessary diagnostic tests",
                "Develop treatment plan",
                "Schedule follow-up consultation"
            ]


# Backward compatibility alias
AIAgent = MedGemmaAgent
