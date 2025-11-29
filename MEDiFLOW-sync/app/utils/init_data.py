"""
Initialize database with sample users and data
Run this script once to set up the system with test data
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from app.utils.db_handler import DatabaseHandler
from app.utils.auth import AuthManager
from datetime import datetime, timedelta


def initialize_sample_data():
    """Create sample users and referrals for testing"""
    
    print("Initializing database with sample data...")
    
    db = DatabaseHandler()
    auth = AuthManager()
    
    # Create sample users
    print("\nCreating sample users...")
    
    users_data = [
        # Doctors
        {
            'username': 'doctor1',
            'password': auth.hash_password('doctor123'),
            'full_name': 'Dr. Sarah Johnson',
            'role': 'Doctor',
            'department': 'Cardiology',
            'email': 'sarah.johnson@hospital.com',
            'phone': '555-0101'
        },
        {
            'username': 'doctor2',
            'password': auth.hash_password('doctor123'),
            'full_name': 'Dr. Michael Chen',
            'role': 'Doctor',
            'department': 'Neurology',
            'email': 'michael.chen@hospital.com',
            'phone': '555-0102'
        },
        {
            'username': 'doctor3',
            'password': auth.hash_password('doctor123'),
            'full_name': 'Dr. Emily Rodriguez',
            'role': 'Doctor',
            'department': 'Orthopedics',
            'email': 'emily.rodriguez@hospital.com',
            'phone': '555-0103'
        },
        
        # PG Residents
        {
            'username': 'resident1',
            'password': auth.hash_password('resident123'),
            'full_name': 'Dr. James Smith',
            'role': 'PG Resident',
            'department': 'Cardiology',
            'email': 'james.smith@hospital.com',
            'phone': '555-0201'
        },
        {
            'username': 'resident2',
            'password': auth.hash_password('resident123'),
            'full_name': 'Dr. Priya Patel',
            'role': 'PG Resident',
            'department': 'Neurology',
            'email': 'priya.patel@hospital.com',
            'phone': '555-0202'
        },
        
        # Nursing Staff
        {
            'username': 'nurse1',
            'password': auth.hash_password('nurse123'),
            'full_name': 'Nurse Jennifer Williams',
            'role': 'Nursing Staff',
            'department': 'Cardiology',
            'email': 'jennifer.williams@hospital.com',
            'phone': '555-0301'
        },
        {
            'username': 'nurse2',
            'password': auth.hash_password('nurse123'),
            'full_name': 'Nurse Robert Brown',
            'role': 'Nursing Staff',
            'department': 'Neurology',
            'email': 'robert.brown@hospital.com',
            'phone': '555-0302'
        },
        {
            'username': 'nurse3',
            'password': auth.hash_password('nurse123'),
            'full_name': 'Nurse Lisa Anderson',
            'role': 'Nursing Staff',
            'department': 'Orthopedics',
            'email': 'lisa.anderson@hospital.com',
            'phone': '555-0303'
        },
        
        # Department Heads
        {
            'username': 'depthead1',
            'password': auth.hash_password('head123'),
            'full_name': 'Dr. David Thompson',
            'role': 'Dept Head',
            'department': 'Cardiology',
            'email': 'david.thompson@hospital.com',
            'phone': '555-0401'
        },
        {
            'username': 'depthead2',
            'password': auth.hash_password('head123'),
            'full_name': 'Dr. Maria Garcia',
            'role': 'Dept Head',
            'department': 'Neurology',
            'email': 'maria.garcia@hospital.com',
            'phone': '555-0402'
        }
    ]
    
    user_ids = {}
    for user_data in users_data:
        user_id = db.create_user(**user_data)
        if user_id > 0:
            user_ids[user_data['username']] = user_id
            print(f"✓ Created user: {user_data['full_name']} ({user_data['role']})")
        else:
            print(f"✗ User already exists: {user_data['username']}")
    
    # Create sample referrals
    print("\nCreating sample referrals...")
    
    referrals_data = [
        {
            'patient_name': 'John Doe',
            'patient_age': 58,
            'patient_gender': 'Male',
            'patient_id': 'PAT001',
            'contact_number': '555-1234',
            'vitals': 'BP: 160/95, HR: 88, Temp: 98.6F, RR: 18, SpO2: 96%',
            'diagnosis': 'Suspected Acute Coronary Syndrome',
            'symptoms': 'Chest pain radiating to left arm, shortness of breath, sweating',
            'chief_complaint': 'Severe chest pain for 2 hours',
            'department': 'Cardiology',
            'priority': 'Critical',
            'created_by': user_ids.get('resident1', 1),
            'ai_summary': ' 58-year-old male presenting with acute chest pain radiating to left arm, associated with dyspnea and diaphoresis. Vitals show elevated BP. Working diagnosis: Acute Coronary Syndrome. Requires immediate cardiology evaluation and ECG.',
            'assigned_to': user_ids.get('doctor1', 1)
        },
        {
            'patient_name': 'Mary Johnson',
            'patient_age': 72,
            'patient_gender': 'Female',
            'patient_id': 'PAT002',
            'contact_number': '555-5678',
            'vitals': 'BP: 140/85, HR: 76, Temp: 99.1F, RR: 20',
            'diagnosis': 'Possible Stroke',
            'symptoms': 'Sudden onset left-sided weakness, facial droop, slurred speech',
            'chief_complaint': 'Left side weakness since morning',
            'department': 'Neurology',
            'priority': 'Critical',
            'created_by': user_ids.get('resident2', 2),
            'ai_summary': '72-year-old female with acute onset left-sided weakness, facial asymmetry, and dysarthria. Symptoms started approximately 4 hours ago. High suspicion for acute cerebrovascular accident. Urgent neurology consult and CT brain required.',
            'assigned_to': user_ids.get('doctor2', 2)
        },
        {
            'patient_name': 'Robert Smith',
            'patient_age': 45,
            'patient_gender': 'Male',
            'patient_id': 'PAT003',
            'contact_number': '555-9012',
            'vitals': 'BP: 130/80, HR: 72, Temp: 98.4F',
            'diagnosis': 'Fracture of right tibia',
            'symptoms': 'Pain, swelling, and deformity of right leg following fall',
            'chief_complaint': 'Right leg injury after fall from ladder',
            'department': 'Orthopedics',
            'priority': 'High',
            'created_by': user_ids.get('resident1', 1),
            'ai_summary': '45-year-old male with right lower leg injury following mechanical fall from height. Clinical examination reveals pain, swelling, and deformity suggesting tibial fracture. X-ray confirms fracture. Requires orthopedic consultation for management.',
            'assigned_to': user_ids.get('doctor3', 3)
        },
        {
            'patient_name': 'Jennifer Lee',
            'patient_age': 35,
            'patient_gender': 'Female',
            'patient_id': 'PAT004',
            'contact_number': '555-3456',
            'vitals': 'BP: 118/75, HR: 88, Temp: 98.6F, RR: 16',
            'diagnosis': 'Migraine with aura',
            'symptoms': 'Severe headache, visual disturbances, nausea',
            'chief_complaint': 'Severe headache with visual changes',
            'department': 'Neurology',
            'priority': 'Medium',
            'created_by': user_ids.get('resident2', 2),
            'ai_summary': '35-year-old female with classic migraine presentation including severe unilateral headache, visual aura, photophobia, and nausea. Vital signs stable. Patient has history of similar episodes. Requires neurology evaluation for migraine management.',
            'assigned_to': user_ids.get('doctor2', 2)
        },
        {
            'patient_name': 'Michael Brown',
            'patient_age': 62,
            'patient_gender': 'Male',
            'patient_id': 'PAT005',
            'contact_number': '555-7890',
            'vitals': 'BP: 145/90, HR: 92, Temp: 98.9F, SpO2: 94%',
            'diagnosis': 'Congestive Heart Failure exacerbation',
            'symptoms': 'Shortness of breath, bilateral leg swelling, fatigue',
            'chief_complaint': 'Worsening shortness of breath',
            'department': 'Cardiology',
            'priority': 'High',
            'created_by': user_ids.get('resident1', 1),
            'ai_summary': '62-year-old male with known CHF presenting with acute exacerbation. Reports progressive dyspnea, orthopnea, and bilateral lower extremity edema. Elevated BP and tachycardia noted. Requires cardiology consultation for diuresis and heart failure management.',
            'assigned_to': user_ids.get('doctor1', 1)
        }
    ]
    
    for ref_data in referrals_data:
        ref_id, ref_code = db.create_referral(**ref_data)
        print(f"✓ Created referral: {ref_code} for {ref_data['patient_name']}")
        
        # Create some sample tasks
        if ref_data['priority'] in ['Critical', 'High']:
            db.create_task(
                referral_id=ref_id,
                task_title='Initial Assessment',
                task_description='Complete initial patient assessment and vital signs',
                task_type='Vitals',
                assigned_to=ref_data['assigned_to'],
                created_by=ref_data['created_by'],
                priority='High'
            )
            print(f"  ✓ Created task: Initial Assessment")
        
        # Add a sample comment
        db.add_comment(
            referral_id=ref_id,
            user_id=ref_data['created_by'],
            comment_text=f"Patient referred for {ref_data['diagnosis']}. Please evaluate urgently."
        )
        print(f"  ✓ Added comment")
    
    print("\n" + "="*50)
    print("Sample data initialization complete!")
    print("="*50)
    print("\nYou can now login with:")
    print("  Doctor: doctor1 / doctor123")
    print("  PG Resident: resident1 / resident123")
    print("  Nurse: nurse1 / nurse123")
    print("  Dept Head: depthead1 / head123")
    print("\n")
    
    db.close()


if __name__ == "__main__":
    initialize_sample_data()
