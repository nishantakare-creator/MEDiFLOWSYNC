"""
AI Agent for patient referral processing using Google's Gemini 2.5 Pro
Gemini 2.5 Pro with advanced vision capabilities for OCR and medical document processing
"""

import os
from typing import Dict, List, Optional, Union
import json
import google.generativeai as genai
from PIL import Image
import io


class GeminiAgent:
    def __init__(self, api_key: str = None):
        """Initialize AI agent with Google Gemini 2.0 Flash"""
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        
        if not self.api_key:
            raise ValueError("Google API key not found. Set GOOGLE_API_KEY in environment.")
        
        # Configure Google Gemini API
        genai.configure(api_key=self.api_key)
        
        # Use Gemini 2.5 Pro for advanced medical analysis and vision capabilities
        self.model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Vision model for OCR and image analysis
        self.vision_model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Configure safety settings for medical content
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            }
        ]
        
        # Generation config
        self.generation_config = {
            'temperature': 0.2,  # Lower for medical accuracy
            'top_p': 0.8,
            'top_k': 40,
            'max_output_tokens': 8192,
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


    def extract_form_data_from_image(self, image_file) -> Dict:
        """
        Extract referral form data from uploaded medical document image using Gemini Vision
        
        Args:
            image_file: Uploaded image file (PIL Image or file path)
        
        Returns:
            Dictionary with extracted form fields
        """
        try:
            # Load image
            if isinstance(image_file, str):
                image = Image.open(image_file)
            else:
                image = Image.open(image_file)
            
            prompt = """You are a medical document OCR specialist. Extract ALL information from this medical referral form image.

Extract and structure the following information in JSON format:

{
    "referral_type": "Complete Transfer | Diagnostic Request | ICU Transfer",
    "source_department": "Department name",
    "target_department": "Department name",
    
    "patient_name": "Full name",
    "patient_age": "Age in years",
    "patient_gender": "Male | Female | Other",
    "patient_id": "Patient ID if visible",
    "hospital_registration_number": "Registration number",
    "ward_number": "Ward number",
    "bed_number": "Bed number",
    "attending_unit": "Unit name",
    "date_of_admission": "YYYY-MM-DD format",
    
    "vitals": "TPR and BP if visible",
    "priority": "Low | Medium | High | Critical",
    
    "chief_complaint": "Main complaint",
    "provisional_diagnosis": "Diagnosis",
    "pertinent_history": "Medical history",
    "significant_clinical_findings": "Clinical findings",
    "investigations_done": "Tests and investigations",
    "treatment_given_so_far": "Treatment details",
    "current_status": "Patient status",
    "specific_concerns": "Any concerns",
    
    "referring_physician_name": "Doctor name",
    "referring_physician_designation": "SR | Consultant | HOD",
    "referring_physician_contact": "Contact number",
    "referring_physician_signature": "Signature/ID",
    
    "reason_diagnostic_opinion": true/false,
    "reason_therapeutic_intervention": true/false,
    "reason_bed_icu_requirement": true/false,
    "reason_continuity_care": true/false,
    "reason_specialist_review": true/false,
    "reason_transfer_procedure": true/false,
    "reason_others": "Text if applicable",
    
    "comorbidity_diabetes": true/false,
    "comorbidity_hypertension": true/false,
    "comorbidity_heart_disease": true/false,
    "comorbidity_kidney_disease": true/false,
    "comorbidity_liver_disease": true/false,
    "comorbidity_copd": true/false,
    "comorbidity_others": "Text if applicable",
    
    "diagnostic_tests_requested": "Tests for diagnostic requests",
    "clinical_indication": "Indication for tests",
    "prerequisites_completed": "Pre-requisites",
    "patient_status_diagnostic": "Stable | Critical | On Support | Requires Portable Imaging",
    "specific_observation_required": "Observations needed"
}

IMPORTANT:
- Extract exact text from the form
- Use null for fields not visible in image
- Be accurate with medical terminology
- Preserve all clinical details
- Map department names to: Emergency, Medicine, Surgery, Radiology, Pathology, ICU
- Return ONLY valid JSON, no additional text"""

            response = self.vision_model.generate_content(
                [prompt, image],
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            # Parse JSON response
            try:
                response_text = response.text.strip()
            except Exception as e:
                print(f"Error getting response text: {e}")
                # Check if response was blocked by safety filters
                if hasattr(response, 'prompt_feedback'):
                    print(f"Prompt feedback: {response.prompt_feedback}")
                if hasattr(response, 'candidates') and response.candidates:
                    print(f"Finish reason: {response.candidates[0].finish_reason}")
                    # Try to get partial content
                    if response.candidates[0].content and response.candidates[0].content.parts:
                        try:
                            response_text = response.candidates[0].content.parts[0].text
                            print(f"Extracted partial content: {len(response_text)} chars")
                        except:
                            return {}
                    else:
                        return {}
                else:
                    return {}
            
            # Extract JSON from markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            # Clean up common JSON issues
            response_text = response_text.replace("\n", " ").replace("\r", "")
            
            try:
                extracted_data = json.loads(response_text)
                return extracted_data
            except json.JSONDecodeError as e:
                print(f"JSON parsing error: {e}")
                print(f"Response text: {response_text[:500]}...")
                
                # Try to repair truncated JSON by closing it
                try:
                    # Find where JSON ends and try to close it
                    if response_text.strip() and response_text.strip()[0] == '{':
                        # Count open/close braces
                        open_braces = response_text.count('{')
                        close_braces = response_text.count('}')
                        
                        if open_braces > close_braces:
                            # Add missing closing braces
                            repaired = response_text.rstrip() + '}' * (open_braces - close_braces)
                            print(f"Attempting to repair JSON with {open_braces - close_braces} closing braces...")
                            extracted_data = json.loads(repaired)
                            print("✓ Successfully repaired and parsed truncated JSON")
                            return extracted_data
                except Exception as repair_error:
                    print(f"JSON repair failed: {repair_error}")
                
                return {}
        
        except Exception as e:
            print(f"Error extracting form data from image: {e}")
            return {}


# Backward compatibility aliases
AIAgent = GeminiAgent
MedGemmaAgent = GeminiAgent


# Singleton instance
_ai_agent_instance = None

def get_ai_agent() -> GeminiAgent:
    """
    Get or create singleton AI agent instance
    
    Returns:
        GeminiAgent instance
    """
    global _ai_agent_instance
    
    if _ai_agent_instance is None:
        _ai_agent_instance = GeminiAgent()
    
    return _ai_agent_instance
