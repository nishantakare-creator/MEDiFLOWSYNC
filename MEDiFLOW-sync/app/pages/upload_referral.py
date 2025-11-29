"""
Upload Referral Page - Redesigned for Complete Transfer, Diagnostic Request, ICU Transfer
Based on handwritten form format with comprehensive fields
"""

import streamlit as st
from datetime import datetime, date
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager


def upload_referral_page():
    """Main upload referral page with redesigned forms"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    st.title("📤 Create New Referral")
    st.markdown("Complete the referral form based on the type of request")
    
    db = get_db()
    user = db.get_user_by_id(st.session_state.user_id)
    
    # Initialize session state for dynamic form updates
    if 'referral_type' not in st.session_state:
        st.session_state.referral_type = "Complete Transfer"
    if 'source_department' not in st.session_state:
        st.session_state.source_department = "Emergency"
    
    # ===== STEP 1: Source Department & Referral Type (Outside form for dynamic updates) =====
    st.markdown("## 📋 Referral Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🏥 Source Department")
        # Restricted to 5 departments only
        source_department = st.selectbox(
            "Current Patient Location *",
            ["Emergency", "Medicine", "Surgery", "Radiology", "Pathology"],
            key="source_dept_selector",
            help="Where is the patient currently located?"
        )
        st.session_state.source_department = source_department
    
    with col2:
        st.markdown("### 📝 Referral Type")
        # Only 3 types: Complete Transfer, Diagnostic Request, ICU Transfer
        referral_type = st.selectbox(
            "Type of Request *",
            ["Complete Transfer", "Diagnostic Request", "ICU Transfer"],
            key="referral_type_selector",
            help="Select the type of referral"
        )
        st.session_state.referral_type = referral_type
    
    # Show type description
    type_descriptions = {
        "Complete Transfer": "🔄 **Complete Transfer**: Full transfer of patient care from one department to another",
        "Diagnostic Request": "🔬 **Diagnostic Request**: Request for diagnostic tests or imaging (Radiology/Pathology only)",
        "ICU Transfer": "🚨 **ICU Transfer**: Escalation to Intensive Care Unit for critical patients"
    }
    st.info(type_descriptions[referral_type])
    
    st.markdown("---")
    
    # Main form with conditional rendering
    with st.form("referral_form"):
        
        # ===== CONDITIONAL FORM RENDERING =====
        if referral_type == "Diagnostic Request":
            # DIAGNOSTIC REQUEST FORM
            st.markdown("### 🔬 Diagnostic Request Form")
            st.caption("Complete the form for diagnostic test/imaging request")
            referral_data = render_diagnostic_request_form(source_department)
        else:
            # COMPLETE TRANSFER or ICU TRANSFER FORM (similar structure)
            form_title = "🔄 Complete Transfer Form" if referral_type == "Complete Transfer" else "🚨 ICU Transfer Form"
            st.markdown(f"### {form_title}")
            st.caption("Complete all sections for comprehensive patient transfer")
            referral_data = render_transfer_form(source_department, referral_type)
        
        # Submit button
        st.markdown("---")
        col1, col2, col3 = st.columns([2, 1, 1])
        with col2:
            submit = st.form_submit_button("✅ Submit Referral", type="primary", use_container_width=True)
        with col3:
            cancel = st.form_submit_button("❌ Cancel", use_container_width=True)
        
        if cancel:
            st.rerun()
        
        if submit:
            # Validate and create referral
            if referral_data and validate_referral_data(referral_data, referral_type):
                try:
                    ref_id, ref_code = create_referral_from_data(
                        db, 
                        referral_data, 
                        source_department, 
                        referral_type,
                        user
                    )
                    
                    st.success(f"✅ Referral Created Successfully!")
                    st.success(f"📋 Reference Code: **{ref_code}**")
                    
                    # Show approval status for PG Residents
                    if user['role'] == 'PG Resident':
                        st.info(f"ℹ️ Referral sent to {source_department} doctor for approval before forwarding to target department")
                        st.warning("⏳ Status: **Pending Doctor Review**")
                    
                    st.balloons()
                    
                except Exception as e:
                    st.error(f"❌ Error creating referral: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
            else:
                st.error("❌ Please fill in all required fields marked with *")


def render_transfer_form(source_department, referral_type):
    """
    Render Complete Transfer or ICU Transfer form
    Based on handwritten form layout with all comprehensive fields
    """
    
    referral_data = {}
    
    # ===== SECTION 1: REASON FOR TRANSFER =====
    st.markdown("## 1️⃣ Reason for Transfer")
    st.caption("Select all that apply")
    
    col1, col2 = st.columns(2)
    
    with col1:
        referral_data['reason_diagnostic_opinion'] = st.checkbox("🔍 Diagnostic Opinion")
        referral_data['reason_therapeutic_intervention'] = st.checkbox("💊 Therapeutic/Surgical Intervention")
        referral_data['reason_bed_icu_requirement'] = st.checkbox("🛏️ Bed/ICU Requirement")
        referral_data['reason_continuity_care'] = st.checkbox("🔄 Continuity of Care")
    
    with col2:
        referral_data['reason_specialist_review'] = st.checkbox("👨‍⚕️ Specialist Review")
        referral_data['reason_transfer_procedure'] = st.checkbox("🏥 Transfer for Procedure")
        referral_data['reason_others_checked'] = st.checkbox("📝 Others (specify)")
    
    # Always show text input, but only use value if checkbox is checked
    reason_others_text = st.text_input(
        "Please specify other reason (if Others is checked)", 
        key="reason_others",
        placeholder="Enter reason if you selected 'Others' above"
    )
    referral_data['reason_others'] = reason_others_text if referral_data['reason_others_checked'] else None
    
    st.markdown("---")
    
    # ===== SECTION 2: REFERRING PHYSICIAN DETAILS =====
    st.markdown("## 2️⃣ Referring Physician Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        referral_data['referring_physician_name'] = st.text_input("Physician Name *", key="ref_phys_name")
        referral_data['referring_physician_designation'] = st.selectbox(
            "Designation *",
            ["SR (Senior Resident)", "Consultant", "HOD (Head of Department)"],
            key="ref_phys_designation"
        )
    
    with col2:
        referral_data['referring_physician_department'] = st.text_input(
            "Department", 
            value=source_department, 
            disabled=True,
            key="ref_phys_dept"
        )
        referral_data['referring_physician_contact'] = st.text_input(
            "Contact Number *", 
            placeholder="555-1234",
            key="ref_phys_contact"
        )
    
    referral_data['referring_physician_signature'] = st.text_input(
        "Digital Auth ID / Signature *",
        placeholder="Enter your authorization ID",
        key="ref_phys_sig"
    )
    
    st.markdown("---")
    
    # ===== SECTION 3: PATIENT DETAILS =====
    st.markdown("## 3️⃣ Patient Details")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        referral_data['patient_name'] = st.text_input("Patient Name *", placeholder="John Doe", key="pat_name")
        referral_data['patient_age'] = st.number_input("Age *", min_value=0, max_value=120, value=30, key="pat_age")
        referral_data['patient_gender'] = st.selectbox("Gender/Sex *", ["Male", "Female", "Other"], key="pat_gender")
    
    with col2:
        referral_data['hospital_registration_number'] = st.text_input(
            "Hospital/Registration Number *", 
            placeholder="HRN12345",
            key="hosp_reg"
        )
        referral_data['patient_id'] = st.text_input("Patient ID", placeholder="PAT12345", key="pat_id")
        referral_data['ward_number'] = st.text_input("Ward No.", placeholder="Ward 5", key="ward_no")
    
    with col3:
        referral_data['bed_number'] = st.text_input("Bed No.", placeholder="Bed 12", key="bed_no")
        referral_data['attending_unit'] = st.text_input("Attending Unit", placeholder="Unit 3", key="att_unit")
        referral_data['date_of_admission'] = st.date_input("Date of Admission", value=date.today(), key="admission_date")
    
    # Vitals
    col1, col2 = st.columns(2)
    with col1:
        tpr = st.text_input("TPR (Temperature, Pulse, Respiration)", placeholder="98.6°F, 72 bpm, 18/min", key="tpr")
    with col2:
        bp = st.text_input("BP (Blood Pressure)", placeholder="120/80 mmHg", key="bp")
    
    referral_data['vitals'] = f"TPR: {tpr}, BP: {bp}"
    
    st.markdown("---")
    
    # ===== SECTION 4: TARGET DEPARTMENT & URGENCY =====
    st.markdown("## 4️⃣ Target Department & Urgency")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Target department based on referral type
        if referral_type == "ICU Transfer":
            referral_data['target_department'] = "ICU"
            st.info("🚨 Target: **Intensive Care Unit (ICU)**")
        else:
            # Complete Transfer - restricted to 5 departments
            referral_data['target_department'] = st.selectbox(
                "Receiving Department *",
                ["Emergency", "Medicine", "Surgery", "Radiology", "Pathology"],
                key="target_dept"
            )
    
    with col2:
        # Priority
        referral_data['priority'] = st.selectbox(
            "Priority *",
            ["Low", "Medium", "High", "Critical"],
            index=1,
            key="priority"
        )
    
    # Urgency Level (5-level system)
    from app.utils.urgency_utils import get_urgency_select_options, get_urgency_config
    
    urgency_options = get_urgency_select_options()
    urgency_labels = [label for _, label in urgency_options]
    urgency_keys = [key for key, _ in urgency_options]
    
    urgency_selection = st.selectbox(
        "🚨 Urgency/Triage Level *",
        range(len(urgency_labels)),
        format_func=lambda x: urgency_labels[x],
        index=2,  # Default to Level 3
        help="Level 1 = Life-threatening (immediate), Level 5 = Non-urgent (minor)",
        key="urgency_level"
    )
    
    referral_data['urgency_level'] = urgency_keys[urgency_selection]
    urgency_config = get_urgency_config(referral_data['urgency_level'])
    
    # Display urgency info
    st.markdown(f"""
    <div style='background: {urgency_config['color']}; color: white; padding: 12px; border-radius: 8px; margin: 10px 0;'>
        <strong>{urgency_config['icon']} {urgency_config['name']}</strong> - Response: {urgency_config['response_time_minutes']} min
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ===== SECTION 5: CLINICAL SUMMARY =====
    st.markdown("## 5️⃣ Clinical Summary")
    
    referral_data['chief_complaint'] = st.text_area(
        "Chief Complaint *",
        placeholder="Primary reason for presentation",
        height=80,
        key="chief_complaint"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        referral_data['final_diagnosis'] = st.text_area(
            "Final Diagnosis",
            placeholder="Confirmed diagnosis if available",
            height=80,
            key="final_diag"
        )
        referral_data['provisional_diagnosis'] = st.text_area(
            "Provisional Diagnosis *",
            placeholder="Working diagnosis",
            height=80,
            key="prov_diag"
        )
    
    with col2:
        referral_data['pertinent_history'] = st.text_area(
            "Pertinent History / Complaints *",
            placeholder="Relevant medical history and presenting complaints",
            height=160,
            key="pert_history"
        )
    
    referral_data['significant_clinical_findings'] = st.text_area(
        "Significant Clinical Findings *",
        placeholder="Key examination findings",
        height=100,
        key="clin_findings"
    )
    
    referral_data['investigations_done'] = st.text_area(
        "Investigations Done (with dates) *",
        placeholder="List all investigations performed with dates\ne.g., CBC (22/11/2025), X-ray Chest (22/11/2025)",
        height=100,
        key="investigations"
    )
    
    # Key Reports Attached
    st.markdown("### 📎 Key Reports Attached")
    col1, col2, col3 = st.columns(3)
    with col1:
        referral_data['key_reports_attached_lab'] = st.checkbox("🧪 Lab Reports", key="lab_reports")
    with col2:
        referral_data['key_reports_attached_imaging'] = st.checkbox("📷 Imaging Reports", key="imaging_reports")
    with col3:
        referral_data['key_reports_attached_ecg'] = st.checkbox("📈 ECG Reports", key="ecg_reports")
    
    referral_data['treatment_given_so_far'] = st.text_area(
        "Treatment Given So Far *",
        placeholder="Medications, procedures, interventions already done",
        height=100,
        key="treatment"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        referral_data['current_status'] = st.selectbox(
            "Current Patient Status *",
            ["Stable", "Critical", "On Ventilator Support", "On Inotropic Support", "Hemodynamically Unstable"],
            key="current_status"
        )
    
    with col2:
        referral_data['specific_concerns'] = st.text_area(
            "Specific Concerns / Observations",
            placeholder="Any specific concerns or observations",
            height=80,
            key="specific_concerns"
        )
    
    st.markdown("---")
    
    # ===== SECTION 6: KNOWN COMORBIDITIES =====
    st.markdown("## 6️⃣ Known Comorbidities")
    st.caption("Select all that apply")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        referral_data['comorbidity_diabetes'] = st.checkbox("🩸 Diabetes Mellitus", key="comorbid_dm")
        referral_data['comorbidity_hypertension'] = st.checkbox("💉 Hypertension", key="comorbid_htn")
    
    with col2:
        referral_data['comorbidity_heart_disease'] = st.checkbox("❤️ Heart Disease", key="comorbid_heart")
        referral_data['comorbidity_kidney_disease'] = st.checkbox("🫘 Kidney Disease", key="comorbid_kidney")
    
    with col3:
        referral_data['comorbidity_liver_disease'] = st.checkbox("🫁 Liver Disease", key="comorbid_liver")
        referral_data['comorbidity_copd'] = st.checkbox("🫁 COPD", key="comorbid_copd")
    
    referral_data['comorbidity_others_checked'] = st.checkbox("📝 Other Comorbidities", key="comorbid_others_check")
    
    # Always show text input, but only use value if checkbox is checked
    comorbid_others_text = st.text_input(
        "Specify other comorbidities (if Other Comorbidities is checked)",
        placeholder="e.g., Asthma, Epilepsy, etc.",
        key="comorbid_others_text"
    )
    referral_data['comorbidity_others'] = comorbid_others_text if referral_data['comorbidity_others_checked'] else None
    
    return referral_data


def render_diagnostic_request_form(source_department):
    """
    Render Diagnostic Request form
    Based on handwritten diagnostic request format
    """
    
    referral_data = {}
    
    # ===== SECTION 1: TARGET DEPARTMENT (Radiology or Pathology only) =====
    st.markdown("## 1️⃣ Diagnostic Department")
    
    referral_data['target_department'] = st.selectbox(
        "Request To *",
        ["Radiology", "Pathology"],
        help="Diagnostic requests can only be sent to Radiology or Pathology"
    )
    
    st.markdown("---")
    
    # ===== SECTION 2: PATIENT DETAILS (Simplified) =====
    st.markdown("## 2️⃣ Patient Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        referral_data['patient_name'] = st.text_input("Patient Name *", placeholder="John Doe", key="diag_pat_name")
        referral_data['patient_age'] = st.number_input("Age *", min_value=0, max_value=120, value=30, key="diag_pat_age")
    
    with col2:
        referral_data['patient_gender'] = st.selectbox("Gender *", ["Male", "Female", "Other"], key="diag_pat_gender")
        referral_data['hospital_registration_number'] = st.text_input("Hospital Registration No. *", placeholder="HRN12345", key="diag_hosp_reg")
    
    with col3:
        referral_data['patient_id'] = st.text_input("Patient ID", placeholder="PAT12345", key="diag_pat_id")
        referral_data['ward_number'] = st.text_input("Ward/Bed No.", placeholder="Ward 5, Bed 12", key="diag_ward")
    
    st.markdown("---")
    
    # ===== SECTION 3: DIAGNOSTIC REQUEST DETAILS =====
    st.markdown("## 3️⃣ Diagnostic Request Details")
    
    referral_data['diagnostic_tests_requested'] = st.text_area(
        "Test(s) Requested *",
        placeholder="Specify the diagnostic tests/imaging required\ne.g., CT Scan Abdomen, Complete Blood Count, Liver Function Tests",
        height=100,
        key="diag_tests"
    )
    
    referral_data['clinical_indication'] = st.text_area(
        "Clinical Indication *",
        placeholder="Why is this test needed? What are you looking for?\ne.g., Suspected appendicitis, Evaluate renal function",
        height=100,
        key="diag_indication"
    )
    
    referral_data['pertinent_history'] = st.text_area(
        "Brief Clinical History",
        placeholder="Relevant patient history",
        height=80,
        key="diag_history"
    )
    
    referral_data['prerequisites_completed'] = st.text_area(
        "Pre-requisites Completed",
        placeholder="e.g., Fasting completed, Consent obtained, Contrast allergy ruled out",
        height=80,
        key="diag_prereq"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        referral_data['patient_status_diagnostic'] = st.selectbox(
            "Patient Status *",
            ["Stable", "Critical", "On Support (Ventilator/Inotropes)", "Requires Portable Imaging"],
            key="diag_patient_status"
        )
    
    with col2:
        referral_data['priority'] = st.selectbox(
            "Priority *",
            ["Routine", "Urgent", "Stat (Immediate)"],
            index=0,
            key="diag_priority"
        )
    
    # Specific observation checkbox
    specific_obs_check = st.checkbox("📝 Specific Observation Required", key="diag_spec_obs_check")
    if specific_obs_check:
        referral_data['specific_observation_required'] = st.text_area(
            "Specify observations needed",
            placeholder="e.g., Look for fluid collections, Measure lesion size, etc.",
            height=60,
            key="diag_spec_obs"
        )
    else:
        referral_data['specific_observation_required'] = None
    
    st.markdown("---")
    
    # ===== SECTION 4: ORDERING DOCTOR DETAILS =====
    st.markdown("## 4️⃣ Ordering Doctor Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        referral_data['ordering_doctor_name'] = st.text_input("Doctor Name *", placeholder="Dr. Smith", key="order_doc_name")
        referral_data['ordering_doctor_designation'] = st.selectbox(
            "Designation *",
            ["SR (Senior Resident)", "Consultant", "HOD"],
            key="order_doc_desig"
        )
    
    with col2:
        referral_data['ordering_doctor_contact'] = st.text_input("Contact Number *", placeholder="555-1234", key="order_doc_contact")
        referral_data['referring_physician_department'] = st.text_input("Department", value=source_department, disabled=True, key="order_doc_dept")
    
    referral_data['referring_physician_signature'] = st.text_input(
        "Digital Auth ID / Signature *",
        placeholder="Enter your authorization ID",
        key="order_doc_sig"
    )
    
    # Set urgency level for diagnostic (default to Level 4)
    referral_data['urgency_level'] = 'Level 4'
    
    return referral_data


def validate_referral_data(data, referral_type):
    """Validate required fields based on referral type"""
    
    required_fields = ['patient_name', 'target_department']
    
    if referral_type == "Diagnostic Request":
        required_fields.extend([
            'diagnostic_tests_requested',
            'clinical_indication',
            'ordering_doctor_name',
            'ordering_doctor_contact'
        ])
    else:
        required_fields.extend([
            'referring_physician_name',
            'referring_physician_contact',
            'referring_physician_signature',
            'chief_complaint',
            'provisional_diagnosis',
            'pertinent_history',
            'significant_clinical_findings',
            'investigations_done',
            'treatment_given_so_far'
        ])
    
    for field in required_fields:
        if not data.get(field):
            st.error(f"❌ Required field missing: {field.replace('_', ' ').title()}")
            return False
    
    return True


def create_referral_from_data(db, data, source_department, referral_type, user):
    """Create referral in database from form data"""
    
    from app.utils.urgency_utils import calculate_urgency_deadline, get_urgency_config
    
    # Calculate urgency deadline
    urgency_level = data.get('urgency_level', 'Level 5')
    urgency_config = get_urgency_config(urgency_level)
    urgency_deadline = calculate_urgency_deadline(urgency_level)
    urgency_deadline_str = urgency_deadline.strftime("%Y-%m-%d %H:%M:%S")
    
    # Determine approval status
    # PG Residents need approval, Doctors/HODs are auto-approved
    if user['role'] == 'PG Resident':
        approval_status = 'pending'
    else:
        approval_status = 'approved'
    
    # Create referral using database handler
    # Note: We need to update create_referral method to accept all new fields
    ref_id, ref_code = db.cursor.execute('''
        INSERT INTO referrals (
            referral_code, source_department, target_department, referral_type,
            patient_name, patient_age, patient_gender, patient_id, hospital_registration_number,
            ward_number, bed_number, attending_unit, date_of_admission, vitals,
            urgency_level, urgency_color, urgency_deadline, priority, department,
            chief_complaint, final_diagnosis, provisional_diagnosis, pertinent_history,
            significant_clinical_findings, investigations_done,
            key_reports_attached_lab, key_reports_attached_imaging, key_reports_attached_ecg,
            treatment_given_so_far, current_status, specific_concerns,
            reason_diagnostic_opinion, reason_therapeutic_intervention, reason_bed_icu_requirement,
            reason_continuity_care, reason_specialist_review, reason_transfer_procedure, reason_others,
            referring_physician_name, referring_physician_designation, referring_physician_department,
            referring_physician_contact, referring_physician_signature,
            comorbidity_diabetes, comorbidity_hypertension, comorbidity_heart_disease,
            comorbidity_kidney_disease, comorbidity_liver_disease, comorbidity_copd, comorbidity_others,
            diagnostic_tests_requested, clinical_indication, prerequisites_completed,
            patient_status_diagnostic, specific_observation_required,
            ordering_doctor_name, ordering_doctor_designation, ordering_doctor_contact,
            approval_status, created_by, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        db._generate_referral_code(data['target_department']),
        source_department,
        data['target_department'],
        referral_type,
        data['patient_name'],
        data.get('patient_age'),
        data.get('patient_gender'),
        data.get('patient_id'),
        data.get('hospital_registration_number'),
        data.get('ward_number'),
        data.get('bed_number'),
        data.get('attending_unit'),
        data.get('date_of_admission'),
        data.get('vitals'),
        urgency_level,
        urgency_config['color'],
        urgency_deadline_str,
        data.get('priority', 'Medium'),
        data['target_department'],  # Keep for backwards compatibility
        data.get('chief_complaint'),
        data.get('final_diagnosis'),
        data.get('provisional_diagnosis'),
        data.get('pertinent_history'),
        data.get('significant_clinical_findings'),
        data.get('investigations_done'),
        1 if data.get('key_reports_attached_lab') else 0,
        1 if data.get('key_reports_attached_imaging') else 0,
        1 if data.get('key_reports_attached_ecg') else 0,
        data.get('treatment_given_so_far'),
        data.get('current_status'),
        data.get('specific_concerns'),
        1 if data.get('reason_diagnostic_opinion') else 0,
        1 if data.get('reason_therapeutic_intervention') else 0,
        1 if data.get('reason_bed_icu_requirement') else 0,
        1 if data.get('reason_continuity_care') else 0,
        1 if data.get('reason_specialist_review') else 0,
        1 if data.get('reason_transfer_procedure') else 0,
        data.get('reason_others'),
        data.get('referring_physician_name'),
        data.get('referring_physician_designation'),
        data.get('referring_physician_department', source_department),
        data.get('referring_physician_contact'),
        data.get('referring_physician_signature'),
        1 if data.get('comorbidity_diabetes') else 0,
        1 if data.get('comorbidity_hypertension') else 0,
        1 if data.get('comorbidity_heart_disease') else 0,
        1 if data.get('comorbidity_kidney_disease') else 0,
        1 if data.get('comorbidity_liver_disease') else 0,
        1 if data.get('comorbidity_copd') else 0,
        data.get('comorbidity_others'),
        data.get('diagnostic_tests_requested'),
        data.get('clinical_indication'),
        data.get('prerequisites_completed'),
        data.get('patient_status_diagnostic'),
        data.get('specific_observation_required'),
        data.get('ordering_doctor_name'),
        data.get('ordering_doctor_designation'),
        data.get('ordering_doctor_contact'),
        approval_status,
        user['user_id'],
        'Pending Approval' if approval_status == 'pending' else 'Created'
    )).lastrowid, db._generate_referral_code(data['target_department'])
    
    db.conn.commit()
    
    # Send notifications
    if approval_status == 'pending':
        # Notify source department doctor for approval
        source_doctors = db.get_users_by_role('Doctor', source_department)
        for doctor in source_doctors:
            db.create_notification(
                user_id=doctor['user_id'],
                referral_id=ref_id,
                task_id=None,
                notification_type='APPROVAL_REQUIRED',
                message=f"📋 Referral {ref_code} from PG Resident {user['full_name']} requires your approval"
            )
    else:
        # Auto-approved, notify target department
        target_doctors = db.get_users_by_role('Doctor', data['target_department'])
        for doctor in target_doctors[:1]:  # Notify first doctor
            db.create_notification(
                user_id=doctor['user_id'],
                referral_id=ref_id,
                task_id=None,
                notification_type='NEW_REFERRAL',
                message=f"📋 New {referral_type}: {ref_code} - {data['patient_name']}"
            )
    
    # Add audit log
    db.add_audit_log(
        ref_id,
        user['user_id'],
        "REFERRAL_CREATED",
        f"Referral {ref_code} created - Type: {referral_type}, Status: {approval_status}"
    )
    
    return ref_id, ref_code


if __name__ == "__main__":
    upload_referral_page()
