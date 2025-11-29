"""
Create dummy doctor users for the 5 key departments
"""

import sqlite3
import hashlib

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_dummy_doctors(db_path="database/referral_system.db"):
    """Create doctor users for Emergency, Medicine, Surgery, Radiology, Pathology"""
    
    print("🏥 Creating Dummy Doctor Users...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    dummy_doctors = [
        {
            "username": "emergency_doctor",
            "password": hash_password("emergency123"),
            "full_name": "Dr. Emergency Smith",
            "role": "Doctor",
            "department": "Emergency",
            "email": "emergency.doctor@hospital.com",
            "phone": "555-0001"
        },
        {
            "username": "medicine_doctor",
            "password": hash_password("medicine123"),
            "full_name": "Dr. Medicine Johnson",
            "role": "Doctor",
            "department": "Medicine",
            "email": "medicine.doctor@hospital.com",
            "phone": "555-0002"
        },
        {
            "username": "surgery_doctor",
            "password": hash_password("surgery123"),
            "full_name": "Dr. Surgery Williams",
            "role": "Doctor",
            "department": "Surgery",
            "email": "surgery.doctor@hospital.com",
            "phone": "555-0003"
        },
        {
            "username": "radiology_doctor",
            "password": hash_password("radiology123"),
            "full_name": "Dr. Radiology Brown",
            "role": "Doctor",
            "department": "Radiology",
            "email": "radiology.doctor@hospital.com",
            "phone": "555-0004"
        },
        {
            "username": "pathology_doctor",
            "password": hash_password("pathology123"),
            "full_name": "Dr. Pathology Davis",
            "role": "Doctor",
            "department": "Pathology",
            "email": "pathology.doctor@hospital.com",
            "phone": "555-0005"
        }
    ]
    
    created_count = 0
    
    for doctor in dummy_doctors:
        try:
            cursor.execute("""
                INSERT INTO users (username, password, full_name, role, department, email, phone, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (doctor["username"], doctor["password"], doctor["full_name"], 
                  doctor["role"], doctor["department"], doctor["email"], doctor["phone"]))
            
            print(f"  ✓ Created: {doctor['full_name']} ({doctor['username']}) - {doctor['department']}")
            created_count += 1
        except sqlite3.IntegrityError:
            print(f"  ℹ User {doctor['username']} already exists, skipping")
    
    conn.commit()
    conn.close()
    
    print(f"\n✅ Dummy Doctor Creation Complete! {created_count} new doctors created")
    print("\n🔑 Login Credentials:")
    print("=" * 60)
    for doctor in dummy_doctors:
        dept_short = doctor['username'].split('_')[0]
        print(f"  {doctor['department']:12} | {doctor['username']:20} | {dept_short}123")
    print("=" * 60)
    
    return created_count


if __name__ == "__main__":
    create_dummy_doctors()
