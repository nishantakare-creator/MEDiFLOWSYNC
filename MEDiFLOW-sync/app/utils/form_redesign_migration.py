"""
Database migration for referral form redesign
Adds new fields for Complete Transfer, Diagnostic Request, ICU Transfer workflows
"""

import sqlite3
from datetime import datetime

def run_form_redesign_migration(db_path="database/referral_system.db"):
    """Add new fields to referrals table for enhanced form"""
    
    print("🚀 Starting Referral Form Redesign Migration...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    changes_made = 0
    
    # Check existing columns
    cursor.execute("PRAGMA table_info(referrals)")
    existing_columns = [col[1] for col in cursor.fetchall()]
    
    # Add new columns for enhanced referral workflow
    new_columns = [
        ("source_department", "TEXT"),  # Where patient is currently
        ("target_department", "TEXT"),  # Where patient should go (rename of department)
        ("referral_type", "TEXT"),  # Complete Transfer, Diagnostic Request, ICU Transfer
        
        # For approval workflow
        ("approval_status", "TEXT DEFAULT 'pending'"),  # pending, approved, rejected
        ("approved_by", "INTEGER"),  # Doctor who approved
        ("approved_at", "TIMESTAMP"),
        ("rejection_reason", "TEXT"),
        ("rejected_by", "INTEGER"),
        ("rejected_at", "TIMESTAMP"),
        
        # Reason for Transfer (checkboxes)
        ("reason_diagnostic_opinion", "INTEGER DEFAULT 0"),
        ("reason_therapeutic_intervention", "INTEGER DEFAULT 0"),
        ("reason_bed_icu_requirement", "INTEGER DEFAULT 0"),
        ("reason_continuity_care", "INTEGER DEFAULT 0"),
        ("reason_specialist_review", "INTEGER DEFAULT 0"),
        ("reason_transfer_procedure", "INTEGER DEFAULT 0"),
        ("reason_others", "TEXT"),
        
        # Referring Physician Details
        ("referring_physician_name", "TEXT"),
        ("referring_physician_designation", "TEXT"),  # SR / Consultant / HOD
        ("referring_physician_department", "TEXT"),
        ("referring_physician_contact", "TEXT"),
        ("referring_physician_signature", "TEXT"),  # Digital Auth ID
        
        # Patient Details
        ("hospital_registration_number", "TEXT"),
        ("ward_number", "TEXT"),
        ("bed_number", "TEXT"),
        ("attending_unit", "TEXT"),
        ("date_of_admission", "DATE"),
        
        # Clinical Summary
        ("final_diagnosis", "TEXT"),
        ("provisional_diagnosis", "TEXT"),
        ("pertinent_history", "TEXT"),
        ("significant_clinical_findings", "TEXT"),
        ("investigations_done", "TEXT"),  # with dates
        ("key_reports_attached_lab", "INTEGER DEFAULT 0"),
        ("key_reports_attached_imaging", "INTEGER DEFAULT 0"),
        ("key_reports_attached_ecg", "INTEGER DEFAULT 0"),
        ("treatment_given_so_far", "TEXT"),
        ("current_status", "TEXT"),  # critical/stable/on support
        ("specific_concerns", "TEXT"),
        
        # Comorbidities (checkboxes)
        ("comorbidity_diabetes", "INTEGER DEFAULT 0"),
        ("comorbidity_hypertension", "INTEGER DEFAULT 0"),
        ("comorbidity_heart_disease", "INTEGER DEFAULT 0"),
        ("comorbidity_kidney_disease", "INTEGER DEFAULT 0"),
        ("comorbidity_liver_disease", "INTEGER DEFAULT 0"),
        ("comorbidity_copd", "INTEGER DEFAULT 0"),
        ("comorbidity_others", "TEXT"),
        
        # For Diagnostic Request
        ("diagnostic_tests_requested", "TEXT"),
        ("clinical_indication", "TEXT"),
        ("prerequisites_completed", "TEXT"),  # fasting, consent etc.
        ("patient_status_diagnostic", "TEXT"),  # on support/critical/stable
        ("specific_observation_required", "TEXT"),
        ("ordering_doctor_name", "TEXT"),
        ("ordering_doctor_designation", "TEXT"),
        ("ordering_doctor_contact", "TEXT"),
    ]
    
    for column_name, column_type in new_columns:
        if column_name not in existing_columns:
            try:
                cursor.execute(f"ALTER TABLE referrals ADD COLUMN {column_name} {column_type}")
                print(f"  ✓ Added column: {column_name}")
                changes_made += 1
            except sqlite3.OperationalError as e:
                print(f"  ⚠ Column {column_name} may already exist: {e}")
    
    # Update existing referrals to have 'approved' status if created by Doctor/Dept Head
    cursor.execute("""
        UPDATE referrals
        SET approval_status = 'approved',
            source_department = department,
            target_department = department
        WHERE approval_status IS NULL
    """)
    print("  ✓ Updated existing referrals with default approval status")
    changes_made += 1
    
    conn.commit()
    conn.close()
    
    print(f"✅ Referral Form Redesign Migration Complete! {changes_made} changes applied\n")
    return changes_made


if __name__ == "__main__":
    run_form_redesign_migration()
