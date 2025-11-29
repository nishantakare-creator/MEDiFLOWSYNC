"""
OCR Reader for extracting text from patient forms (typed and handwritten)
Uses pytesseract and OpenCV for image preprocessing
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image
import os
import signal
from typing import Dict, List, Tuple
import re


class OCRReader:
    def __init__(self, tesseract_path: str = None):
        """Initialize OCR reader with tesseract path"""
        if tesseract_path and os.path.exists(tesseract_path):
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        elif os.name == 'nt':  # Windows
            default_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            if os.path.exists(default_path):
                pytesseract.pytesseract.tesseract_cmd = default_path
    
    def preprocess_image(self, image: np.ndarray, enhance: bool = True) -> np.ndarray:
        """
        Preprocess image for better OCR results
        
        Args:
            image: Input image as numpy array
            enhance: Whether to apply enhancement techniques
        
        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        if not enhance:
            return gray
        
        # Apply denoising
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Apply adaptive thresholding for better contrast
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Dilation and erosion to remove noise
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.dilate(thresh, kernel, iterations=1)
        processed = cv2.erode(processed, kernel, iterations=1)
        
        return processed
    
    def extract_text_from_image(self, image_path: str, enhance: bool = True) -> str:
        """
        Extract text from image file
        
        Args:
            image_path: Path to image file or uploaded file object
            enhance: Whether to apply image enhancement
        
        Returns:
            Extracted text
        """
        try:
            # Read image
            if isinstance(image_path, str):
                image = cv2.imread(image_path)
            else:
                # Handle uploaded file object (Streamlit UploadedFile)
                # Reset file pointer to beginning
                image_path.seek(0)
                image = Image.open(image_path)
                image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            if image is None:
                print("Error: Could not read image")
                return ""
            
            print(f"Image loaded successfully, shape: {image.shape}")
            
            # Preprocess
            print("Preprocessing image...")
            processed = self.preprocess_image(image, enhance)
            print(f"Preprocessing complete, shape: {processed.shape}")
            
            # Perform OCR with custom config for better accuracy
            print("Starting OCR extraction with pytesseract...")
            custom_config = r'--oem 3 --psm 6'
            
            # Add timeout to prevent hanging
            import signal
            def timeout_handler(signum, frame):
                raise TimeoutError("OCR extraction timed out")
            
            # Set 30 second timeout for OCR
            if os.name != 'nt':  # signal.alarm doesn't work on Windows
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(30)
            
            try:
                text = pytesseract.image_to_string(processed, config=custom_config, timeout=30)
                print(f"OCR extraction complete, extracted {len(text)} characters")
            finally:
                if os.name != 'nt':
                    signal.alarm(0)  # Cancel the alarm
            
            return text.strip()
        
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            import traceback
            traceback.print_exc()
            return ""
    
    def extract_text_from_multiple_images(self, image_paths: List) -> str:
        """
        Extract text from multiple images and combine
        
        Args:
            image_paths: List of image paths or file objects
        
        Returns:
            Combined extracted text
        """
        all_text = []
        
        for idx, image_path in enumerate(image_paths):
            text = self.extract_text_from_image(image_path)
            if text:
                all_text.append(f"--- Page {idx + 1} ---\n{text}")
        
        return "\n\n".join(all_text)
    
    def extract_patient_info(self, text: str) -> Dict[str, str]:
        """
        Extract structured patient information from OCR text
        
        Args:
            text: Extracted OCR text
        
        Returns:
            Dictionary with extracted patient information
        """
        info = {
            'patient_name': '',
            'patient_age': '',
            'patient_gender': '',
            'patient_id': '',
            'contact_number': '',
            'vitals': '',
            'diagnosis': '',
            'symptoms': '',
            'chief_complaint': '',
            'department': ''
        }
        
        # Normalize text
        text_lower = text.lower()
        
        # Extract patient name
        name_patterns = [
            r'patient\s*name\s*:?\s*([A-Za-z\s\.]+)',
            r'name\s*:?\s*([A-Za-z\s\.]+)',
            r'patient\s*:?\s*([A-Za-z\s\.]+)'
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['patient_name'] = match.group(1).strip()[:50]
                break
        
        # Extract age
        age_patterns = [
            r'age\s*:?\s*(\d+)',
            r'(\d+)\s*years?',
            r'(\d+)\s*yrs?'
        ]
        for pattern in age_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                age = int(match.group(1))
                if 0 < age < 120:
                    info['patient_age'] = str(age)
                    break
        
        # Extract gender
        if re.search(r'\b(male|m)\b', text_lower) and not re.search(r'\bfemale\b', text_lower):
            info['patient_gender'] = 'Male'
        elif re.search(r'\b(female|f)\b', text_lower):
            info['patient_gender'] = 'Female'
        
        # Extract patient ID
        id_patterns = [
            r'patient\s*id\s*:?\s*([A-Z0-9\-]+)',
            r'id\s*:?\s*([A-Z0-9\-]+)',
            r'mrn\s*:?\s*([A-Z0-9\-]+)'
        ]
        for pattern in id_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['patient_id'] = match.group(1).strip()
                break
        
        # Extract contact number
        phone_patterns = [
            r'phone\s*:?\s*([\d\-\+\(\)\s]{10,})',
            r'contact\s*:?\s*([\d\-\+\(\)\s]{10,})',
            r'mobile\s*:?\s*([\d\-\+\(\)\s]{10,})',
            r'\b(\d{10})\b'
        ]
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                info['contact_number'] = match.group(1).strip()[:20]
                break
        
        # Extract vitals
        vitals_parts = []
        
        # Blood pressure
        bp_match = re.search(r'bp\s*:?\s*(\d+/\d+)', text, re.IGNORECASE)
        if bp_match:
            vitals_parts.append(f"BP: {bp_match.group(1)}")
        
        # Heart rate / Pulse
        hr_match = re.search(r'(?:pulse|hr|heart\s*rate)\s*:?\s*(\d+)', text, re.IGNORECASE)
        if hr_match:
            vitals_parts.append(f"HR: {hr_match.group(1)}")
        
        # Temperature
        temp_match = re.search(r'(?:temp|temperature)\s*:?\s*([\d\.]+)', text, re.IGNORECASE)
        if temp_match:
            vitals_parts.append(f"Temp: {temp_match.group(1)}")
        
        # Respiratory rate
        rr_match = re.search(r'(?:rr|respiratory\s*rate)\s*:?\s*(\d+)', text, re.IGNORECASE)
        if rr_match:
            vitals_parts.append(f"RR: {rr_match.group(1)}")
        
        # SpO2
        spo2_match = re.search(r'(?:spo2|oxygen|o2)\s*:?\s*(\d+)', text, re.IGNORECASE)
        if spo2_match:
            vitals_parts.append(f"SpO2: {spo2_match.group(1)}")
        
        if vitals_parts:
            info['vitals'] = ", ".join(vitals_parts)
        
        # Extract diagnosis
        diag_patterns = [
            r'diagnosis\s*:?\s*([^\n]{10,100})',
            r'provisional\s*diagnosis\s*:?\s*([^\n]{10,100})',
            r'impression\s*:?\s*([^\n]{10,100})'
        ]
        for pattern in diag_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['diagnosis'] = match.group(1).strip()
                break
        
        # Extract symptoms
        symptom_patterns = [
            r'symptoms?\s*:?\s*([^\n]{10,200})',
            r'complaints?\s*:?\s*([^\n]{10,200})',
            r'presenting\s*complaints?\s*:?\s*([^\n]{10,200})'
        ]
        for pattern in symptom_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['symptoms'] = match.group(1).strip()
                break
        
        # Extract chief complaint
        cc_patterns = [
            r'chief\s*complaint\s*:?\s*([^\n]{10,150})',
            r'c/o\s*:?\s*([^\n]{10,150})'
        ]
        for pattern in cc_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['chief_complaint'] = match.group(1).strip()
                break
        
        # Detect department based on keywords
        info['department'] = self.detect_department(text)
        
        return info
    
    def detect_department(self, text: str) -> str:
        """
        Auto-detect department based on text content
        
        Args:
            text: Medical text
        
        Returns:
            Department name
        """
        text_lower = text.lower()
        
        departments = {
            'Cardiology': ['heart', 'cardiac', 'ecg', 'echo', 'bp', 'chest pain', 'palpitation', 'hypertension'],
            'Neurology': ['brain', 'neuro', 'seizure', 'stroke', 'headache', 'paralysis', 'ct brain', 'mri brain'],
            'Orthopedics': ['bone', 'fracture', 'joint', 'ortho', 'spine', 'x-ray', 'trauma', 'pain'],
            'Pulmonology': ['lung', 'respiratory', 'breathing', 'cough', 'asthma', 'copd', 'chest', 'pneumonia'],
            'Gastroenterology': ['stomach', 'abdomen', 'gastro', 'liver', 'digestive', 'nausea', 'vomiting', 'diarrhea'],
            'Nephrology': ['kidney', 'renal', 'dialysis', 'urinary', 'creatinine', 'urea'],
            'Endocrinology': ['diabetes', 'thyroid', 'hormone', 'sugar', 'insulin', 'endocrine'],
            'Oncology': ['cancer', 'tumor', 'malignancy', 'chemo', 'oncology', 'biopsy'],
            'Pediatrics': ['child', 'pediatric', 'infant', 'baby', 'vaccination'],
            'Emergency': ['emergency', 'trauma', 'accident', 'urgent', 'critical', 'icu']
        }
        
        scores = {}
        for dept, keywords in departments.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[dept] = score
        
        if scores:
            return max(scores, key=scores.get)
        
        return 'General Medicine'
    
    def extract_and_structure(self, image_paths: List) -> Dict:
        """
        Complete extraction pipeline: OCR + structured extraction
        
        Args:
            image_paths: List of image paths or file objects
        
        Returns:
            Dictionary with raw text and structured information
        """
        # Extract raw text
        raw_text = self.extract_text_from_multiple_images(image_paths)
        
        # Extract structured information
        structured_info = self.extract_patient_info(raw_text)
        
        return {
            'raw_text': raw_text,
            'structured_info': structured_info
        }


# Helper function to get OCR reader instance
def get_ocr_reader():
    """Get OCR reader instance with tesseract path from env"""
    tesseract_path = os.getenv('TESSERACT_PATH')
    return OCRReader(tesseract_path)
