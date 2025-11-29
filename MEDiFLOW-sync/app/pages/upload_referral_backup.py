"""
Upload Referral Page - Image upload, OCR processing, AI analysis
"""

import streamlit as st
from datetime import datetime
import os
import tempfile
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_ocr_reader, get_ai_agent, get_auth_manager


def upload_referral_page():
    """Main upload referral page"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    st.title("📤 Upload Patient Referral")
    st.markdown("Upload patient forms (typed or handwritten) for AI-powered processing")
    
    db = get_db()
    
    # Create tabs for manual and automated upload
    tab1, tab2 = st.tabs(["🤖 AI-Powered Upload", "✍️ Manual Entry"])
    
    with tab1:
        st.subheader("Upload Medical Forms")
        st.info("📸 Upload patient forms, prescriptions, or referral documents. The AI will extract and analyze the information.")
        
        # Initialize session state for processing flag
        if 'processing_complete' not in st.session_state:
            st.session_state.processing_complete = False
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Upload images (JPG, PNG) or PDFs",
            type=['jpg', 'jpeg', 'png', 'pdf'],
            accept_multiple_files=True,
            help="You can upload multiple images of the same patient's documents",
            key="file_uploader_ai"
        )
        
        if uploaded_files:
            st.success(f"✓ {len(uploaded_files)} file(s) uploaded")
            
            # Display thumbnails
            cols = st.columns(min(len(uploaded_files), 4))
            for idx, file in enumerate(uploaded_files):
                with cols[idx % 4]:
                    st.image(file, caption=file.name, width=300)
            
            st.markdown("---")
            
            # Process button - use unique key to prevent re-running
            if st.button("🔍 Process with AI", type="primary", key="process_ai_btn"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    # Initialize OCR and AI
                    status_text.text("Initializing OCR and AI modules...")
                    progress_bar.progress(10)
                    ocr = get_ocr_reader()
                    ai = get_ai_agent()
                    progress_bar.progress(20)
                    
                    # Step 1: OCR Extraction
                    status_text.text("📝 Step 1/3: Extracting text from images...")
                    progress_bar.progress(30)
                    
                    try:
                        ocr_result = ocr.extract_and_structure(uploaded_files)
                        raw_text = ocr_result['raw_text']
                        patient_info = ocr_result['structured_info']
                        progress_bar.progress(60)
                        status_text.text("✓ OCR extraction completed!")
                    except Exception as ocr_error:
                        progress_bar.empty()
                        status_text.empty()
                        st.error(f"❌ OCR Error: {str(ocr_error)}")
                        st.warning("Tesseract might not be installed or configured correctly.")
                        st.info("You can still create a referral using the manual form below.")
                        st.stop()
                    
                    # Display OCR results
                    with st.expander("📄 OCR Extracted Text", expanded=False):
                        st.text_area("Raw Text", raw_text, height=200, key="ocr_text_display")
                    
                    # Step 2: AI Analysis
                    status_text.text("🤖 Step 2/3: AI analyzing case and detecting department...")
                    progress_bar.progress(70)
                    
                    try:
                        ai_result = ai.generate_referral_summary(patient_info, raw_text)
                        
                        # Update patient info with AI results
                        patient_info['department'] = ai_result['department']
                        patient_info['priority'] = ai_result['priority']
                        progress_bar.progress(90)
                        status_text.text("✓ AI analysis completed!")
                    except Exception as ai_error:
                        error_message = str(ai_error)
                        
                        # Check if it's a rate limit error
                        if "rate_limit_exceeded" in error_message or "429" in error_message:
                            st.error("⚠️ Groq API Rate Limit Exceeded!")
                            st.warning("You've reached your daily token limit (100,000 tokens/day)")
                            st.info("**Solutions:**\n"
                                  "1. Wait until tomorrow for the limit to reset\n"
                                  "2. Upgrade to Dev Tier at https://console.groq.com/settings/billing\n"
                                  "3. Use the manual form below to create referral without AI")
                            
                            # Use OCR data with defaults
                            ai_result = {
                                'department': 'General Medicine',
                                'priority': 'Medium',
                                'summary': f"OCR Extracted Information:\n\n{raw_text[:500]}...",
                                'suggested_tasks': []
                            }
                            progress_bar.progress(90)
                            status_text.text("⚠️ AI skipped due to rate limit - using OCR data only")
                    
                    # Step 3: Display Results
                    progress_bar.progress(100)
                    status_text.text("✅ Step 3/3: Processing complete!")
                    
                    # Store in session state for confirmation
                    st.session_state.pending_referral = {
                        'patient_info': patient_info,
                        'ai_result': ai_result,
                        'raw_text': raw_text,
                        'files': uploaded_files
                    }
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()
                    st.success("✅ Processing complete! Please review and confirm below.")
                    st.rerun()
                
                except Exception as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ Unexpected error: {str(e)}")
                    st.exception(e)  # Show full traceback
                    st.error("Please check if Tesseract OCR is installed and GROQ_API_KEY is set in .env file")
        
        # Show confirmation form if processing is done
        if 'pending_referral' in st.session_state:
            display_confirmation_form(db)
    
    with tab2:
        st.subheader("Manual Referral Entry")
        st.info("Enter patient information manually")
        
        with st.form("manual_referral_form"):
            # ===== STEP 1: Source Department Selection (Must be first) =====
            st.markdown("#### 🏥 Source Information")
            col_s1, col_s2 = st.columns(2)
            
            with col_s1:
                source_department = st.selectbox("Source Department (Current Location) *", [
                    "Emergency", "Medicine", "Surgery", "Cardiology", "Neurology", 
                    "Orthopedics", "Pulmonology", "Gastroenterology", "Nephrology", 
                    "Endocrinology", "Oncology", "General Medicine", "Pediatrics", "ICU", "HDU"
                ], help="Select where the patient is currently located")
            
            with col_s2:
                # ===== NEW: Referral Type Selection - FILTERED BY SOURCE =====
                # Rule: Complete Transfers are almost from Emergency to other departments
                # Rule: Joint care is between departments other than Emergency
                # Rule: ICU transfer is within one department for escalation
                
                if source_department == "Emergency":
                    # Emergency can do Complete Transfers or Diagnostic Requests
                    available_types = [
                        "Complete Transfer",
                        "Diagnostic Request"
                    ]
                    type_help = "🚑 Emergency Dept: Complete Transfers or Diagnostic Requests only"
                elif source_department in ["ICU", "HDU"]:
                    # ICU/HDU can do Joint Care, Diagnostic, or transfer within ICU/HDU
                    available_types = [
                        "Joint Care / Co-Management",
                        "Diagnostic Request",
                        "ICU / HDU Transfer"
                    ]
                    type_help = "🏥 ICU/HDU: Joint Care, Diagnostics, or ICU transfers"
                else:
                    # Other departments: Joint Care, Diagnostic, or ICU escalation
                    available_types = [
                        "Joint Care / Co-Management",
                        "Diagnostic Request",
                        "ICU / HDU Transfer"
                    ]
                    type_help = "🏥 Non-Emergency: Joint Care, Diagnostics, or ICU escalation"
                
                referral_type = st.selectbox(
                    "Select Referral Type *",
                    available_types,
                    help=type_help
                )
            
            # Show explanation based on type
            type_info = {
                "Complete Transfer": "🔄 **Complete Transfer**: Full ownership moves to receiving department after acceptance (Emergency → Other Depts)",
                "Joint Care / Co-Management": "🤝 **Joint Care**: Shared responsibility between departments (Non-Emergency only)",
                "Diagnostic Request": "🔬 **Diagnostic Request**: Request for tests/imaging from Radiology/Lab/Pathology",
                "ICU / HDU Transfer": "🚨 **ICU/HDU Transfer**: Escalation of care within clinical area to intensive unit"
            }
            st.info(type_info[referral_type])
            
            st.markdown("---")
            st.markdown("#### 👤 Patient Information")
            
            col1, col2 = st.columns(2)
            
            with col1:
                patient_name = st.text_input("Patient Name *", placeholder="John Doe")
                patient_age = st.number_input("Age", min_value=0, max_value=120, value=30)
                patient_gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            
            with col2:
                patient_id = st.text_input("Patient ID", placeholder="PAT12345")
                contact_number = st.text_input("Contact Number", placeholder="555-1234")
            
            st.markdown("---")
            st.markdown("#### 🎯 Referral Target")
            
            with col2:
                # Target Department based on referral type
                if referral_type == "Diagnostic Request":
                    department = st.selectbox("Target Department (Diagnostic) *", [
                        "Radiology", "Laboratory", "Pathology"
                    ])
                elif referral_type == "ICU / HDU Transfer":
                    # ICU transfer within same department for escalation
                    department = st.selectbox("Target Department (Intensive Care) *", [
                        "ICU", "HDU"
                    ])
                    st.caption(f"🏥 Escalating care from {source_department} to intensive unit")
                elif referral_type == "Complete Transfer":
                    # Emergency can transfer to any department except Emergency
                    department = st.selectbox("Target Department (Receiving) *", [
                        "Medicine", "Surgery", "Cardiology", "Neurology", "Orthopedics", 
                        "Pulmonology", "Gastroenterology", "Nephrology", "Endocrinology", 
                        "Oncology", "General Medicine", "Pediatrics", "ICU", "HDU"
                    ])
                    st.caption(f"🚑 Transferring from {source_department} to {department}")
                else:
                    # Joint Care - between non-emergency departments
                    all_depts = [
                        "Medicine", "Surgery", "Cardiology", "Neurology", "Orthopedics", 
                        "Pulmonology", "Gastroenterology", "Nephrology", "Endocrinology", 
                        "Oncology", "General Medicine", "Pediatrics", "ICU", "HDU"
                    ]
                    # Remove source department from target options
                    available_depts = [d for d in all_depts if d != source_department]
                    department = st.selectbox("Target Department (Joint Care Partner) *", available_depts)
                    st.caption(f"🤝 Joint management between {source_department} and {department}")
                
                priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
                vitals = st.text_input("Vitals", placeholder="BP: 120/80, HR: 72, Temp: 98.6")
            
            st.markdown("---")
            st.markdown("#### 🚨 Urgency/Triage Level *")
            st.caption("Select the appropriate triage priority based on patient condition")
            
            # Import urgency utilities
            from app.utils.urgency_utils import get_urgency_select_options, get_urgency_config, calculate_urgency_deadline, calculate_follow_up_time
            
            # Get urgency options
            urgency_options = get_urgency_select_options()
            urgency_labels = [label for _, label in urgency_options]
            urgency_keys = [key for key, _ in urgency_options]
            
            urgency_selection = st.selectbox(
                "Urgency Level",
                range(len(urgency_labels)),
                format_func=lambda x: urgency_labels[x],
                help="Level 1 = Life-threatening (immediate), Level 5 = Non-urgent (minor)"
            )
            
            urgency_level = urgency_keys[urgency_selection]
            urgency_config = get_urgency_config(urgency_level)
            
            # Display urgency info with color coding
            st.markdown(f"""
            <div style='background: {urgency_config['color']}; color: white; padding: 15px; border-radius: 10px; margin: 10px 0;'>
                <h4 style='margin: 0; color: white;'>{urgency_config['icon']} {urgency_config['name']}</h4>
                <p style='margin: 5px 0 0 0;'><strong>Response Time:</strong> {urgency_config['response_time_minutes']} minutes</p>
                <p style='margin: 5px 0 0 0;'><strong>Follow-up:</strong> {urgency_config['follow_up_minutes']} minutes after acceptance</p>
                {f"<p style='margin: 5px 0 0 0; font-weight: bold;'>⚠️ AUTO-ESCALATE: Direct notification to consultant</p>" if urgency_config['auto_escalate'] else ""}
                {f"<p style='margin: 5px 0 0 0; font-weight: bold;'>🚨 BYPASS ACCEPTANCE: Immediate action required</p>" if urgency_config['bypass_acceptance'] else ""}
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            chief_complaint = st.text_area("Chief Complaint *", placeholder="Main reason for referral")
            symptoms = st.text_area("Symptoms", placeholder="List of symptoms")
            diagnosis = st.text_area("Diagnosis/Impression", placeholder="Working diagnosis")
            
            # Get available doctors in target department
            doctors = db.get_users_by_role('Doctor', department)
            doctor_options = {f"{d['full_name']}": d['user_id'] for d in doctors}
            doctor_options["Unassigned"] = None
            
            assigned_to_name = st.selectbox("Assign to Doctor (Target Dept)", list(doctor_options.keys()))
            
            submit = st.form_submit_button("Submit Referral", type="primary")
            
            if submit:
                if not patient_name or not department or not chief_complaint or not source_department:
                    st.error("Please fill in all required fields (*)")
                else:
                    try:
                        assigned_to = doctor_options[assigned_to_name]
                        
                        # Calculate urgency deadline and follow-up time
                        urgency_deadline = calculate_urgency_deadline(urgency_level)
                        urgency_deadline_str = urgency_deadline.strftime("%Y-%m-%d %H:%M:%S")
                        
                        ref_id, ref_code = db.create_referral(
                            patient_name=patient_name,
                            patient_age=patient_age,
                            patient_gender=patient_gender,
                            patient_id=patient_id,
                            contact_number=contact_number,
                            vitals=vitals,
                            diagnosis=diagnosis,
                            symptoms=symptoms,
                            chief_complaint=chief_complaint,
                            department=department,
                            priority=priority,
                            urgency_level=urgency_level,
                            urgency_color=urgency_config['color'],
                            urgency_deadline=urgency_deadline_str,
                            created_by=st.session_state.user_id,
                            assigned_to=assigned_to
                        )
                        
                        # Update with referral type and department tracking
                        db.update_referral_with_type(
                            referral_id=ref_id,
                            referral_type=referral_type,
                            source_dept=source_department,
                            target_dept=department,
                            user_id=st.session_state.user_id
                        )
                        
                        # Handle specific referral type logic
                        if referral_type == "Joint Care / Co-Management":
                            # Add shared access for both departments
                            db.add_shared_access(ref_id, department, st.session_state.user_id)
                            st.info(f"✓ Shared access granted to {department} for joint care")
                        
                        # Send notifications based on urgency level
                        from app.utils.urgency_utils import get_urgency_notification_message, should_flash_alert
                        
                        notification_message = get_urgency_notification_message(urgency_level, ref_code, patient_name)
                        notification_type = 'URGENT_REFERRAL' if should_flash_alert(urgency_level) else 'NEW_REFERRAL'
                        
                        # For Level 1 & 2: Notify ALL doctors and HOD immediately
                        if urgency_level in ['Level 1', 'Level 2']:
                            target_users = db.get_users_by_role('Doctor', department)
                            for user in target_users:
                                db.create_notification(
                                    user_id=user['user_id'],
                                    referral_id=ref_id,
                                    task_id=None,
                                    notification_type=notification_type,
                                    message=notification_message
                                )
                            
                            # Notify Department Head for Level 1 & 2
                            hod_users = db.get_users_by_role('Dept Head', department)
                            for hod in hod_users:
                                db.create_notification(
                                    user_id=hod['user_id'],
                                    referral_id=ref_id,
                                    task_id=None,
                                    notification_type='HOD_URGENT',
                                    message=f"🚨 HOD ALERT: {notification_message}"
                                )
                            
                            # For Level 1: Auto-schedule immediate follow-up
                            if urgency_level == 'Level 1':
                                follow_up_time = calculate_follow_up_time(urgency_level)
                                db.cursor.execute('''
                                    INSERT INTO followups (referral_id, scheduled_at, notes, created_by)
                                    VALUES (?, ?, ?, ?)
                                ''', (ref_id, follow_up_time.strftime("%Y-%m-%d %H:%M:%S"), 
                                      f"Auto-scheduled follow-up for Level 1 (Immediate) case - 30 min", 
                                      st.session_state.user_id))
                                db.conn.commit()
                        else:
                            # Regular notification for Level 3-5
                            target_users = db.get_users_by_role('Doctor', department)
                            for user in target_users[:1]:  # Notify first doctor
                                db.create_notification(
                                    user_id=user['user_id'],
                                    referral_id=ref_id,
                                    task_id=None,
                                    notification_type=notification_type,
                                    message=notification_message
                                )
                        
                        st.success(f"✓ {referral_type} created successfully!")
                        st.success(f"📋 Reference: {ref_code}")
                        st.info(f"🏥 From: {source_department} → To: {department}")
                        
                        # Show urgency confirmation
                        st.markdown(f"""
                        <div style='background: {urgency_config['color']}; color: white; padding: 10px; border-radius: 5px; margin: 10px 0;'>
                            {urgency_config['icon']} <strong>Urgency: {urgency_config['name']}</strong> - Response needed within {urgency_config['response_time_minutes']} minutes
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if urgency_level in ['Level 1', 'Level 2']:
                            st.warning(f"🚨 High priority notification sent to all {department} doctors and Department Head!")
                        
                        st.balloons()
                        
                        # Clear form
                        st.session_state.pop('pending_referral', None)
                        
                    except Exception as e:
                        st.error(f"Error creating referral: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())


def display_confirmation_form(db):
    """Display confirmation form with extracted and AI-analyzed data"""
    
    st.markdown("---")
    st.subheader("📋 Review & Confirm Referral")
    
    pending = st.session_state.pending_referral
    patient_info = pending['patient_info']
    ai_result = pending['ai_result']
    
    # Display AI Analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🤖 AI Analysis")
        st.markdown(f"**Department:** {ai_result['department']}")
        st.markdown(f"**Priority:** {ai_result['priority']}")
        st.markdown(f"**Confidence:** {ai_result['confidence']}")
        
        with st.expander("AI Reasoning"):
            st.write(ai_result['reasoning'])
        
        with st.expander("Case Summary"):
            st.write(ai_result['case_summary'])
    
    with col2:
        st.markdown("### 📊 Extracted Information")
        st.markdown(f"**Name:** {patient_info.get('patient_name', 'N/A')}")
        st.markdown(f"**Age:** {patient_info.get('patient_age', 'N/A')}")
        st.markdown(f"**Gender:** {patient_info.get('patient_gender', 'N/A')}")
        st.markdown(f"**Patient ID:** {patient_info.get('patient_id', 'N/A')}")
        st.markdown(f"**Contact:** {patient_info.get('contact_number', 'N/A')}")
        st.markdown(f"**Vitals:** {patient_info.get('vitals', 'N/A')}")
    
    st.markdown("---")
    
    # Editable form
    with st.form("confirm_referral_form"):
        st.markdown("### Edit Information (if needed)")
        
        col1, col2 = st.columns(2)
        
        with col1:
            patient_name = st.text_input("Patient Name *", value=patient_info.get('patient_name', ''))
            patient_age = st.number_input("Age", min_value=0, max_value=120, 
                                         value=int(patient_info.get('patient_age', 0)) if patient_info.get('patient_age') else 0)
            patient_gender = st.selectbox("Gender", ["Male", "Female", "Other"],
                                         index=["Male", "Female", "Other"].index(patient_info.get('patient_gender', 'Male')) if patient_info.get('patient_gender') in ["Male", "Female", "Other"] else 0)
            patient_id = st.text_input("Patient ID", value=patient_info.get('patient_id', ''))
            contact = st.text_input("Contact", value=patient_info.get('contact_number', ''))
        
        with col2:
            department = st.selectbox("Department *", [
                "Cardiology", "Neurology", "Orthopedics", "Pulmonology",
                "Gastroenterology", "Nephrology", "Endocrinology", "Oncology",
                "Emergency", "General Medicine", "Pediatrics", "Surgery"
            ], index=["Cardiology", "Neurology", "Orthopedics", "Pulmonology",
                     "Gastroenterology", "Nephrology", "Endocrinology", "Oncology",
                     "Emergency", "General Medicine", "Pediatrics", "Surgery"].index(ai_result['department']) if ai_result['department'] in [
                "Cardiology", "Neurology", "Orthopedics", "Pulmonology",
                "Gastroenterology", "Nephrology", "Endocrinology", "Oncology",
                "Emergency", "General Medicine", "Pediatrics", "Surgery"] else 0)
            
            priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"],
                                   index=["Low", "Medium", "High", "Critical"].index(ai_result['priority']) if ai_result['priority'] in ["Low", "Medium", "High", "Critical"] else 1)
            
            vitals = st.text_input("Vitals", value=patient_info.get('vitals', ''))
            
            # Get doctors in selected department
            doctors = db.get_users_by_role('Doctor', department)
            doctor_options = {f"{d['full_name']}": d['user_id'] for d in doctors}
            doctor_options["Unassigned"] = None
            
            assigned_to_name = st.selectbox("Assign to Doctor", list(doctor_options.keys()))
        
        chief_complaint = st.text_area("Chief Complaint", 
                                       value=patient_info.get('chief_complaint', ''))
        symptoms = st.text_area("Symptoms", value=patient_info.get('symptoms', ''))
        diagnosis = st.text_area("Diagnosis", value=patient_info.get('diagnosis', ''))
        
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("✅ Confirm & Create Referral", type="primary")
        with col2:
            cancel = st.form_submit_button("❌ Cancel")
        
        if cancel:
            st.session_state.pop('pending_referral', None)
            st.rerun()
        
        if submit:
            if not patient_name or not department:
                st.error("Patient name and department are required")
            else:
                try:
                    assigned_to = doctor_options[assigned_to_name]
                    
                    # Create referral
                    ref_id, ref_code = db.create_referral(
                        patient_name=patient_name,
                        patient_age=patient_age,
                        patient_gender=patient_gender,
                        patient_id=patient_id,
                        contact_number=contact,
                        vitals=vitals,
                        diagnosis=diagnosis,
                        symptoms=symptoms,
                        chief_complaint=chief_complaint,
                        department=department,
                        priority=priority,
                        created_by=st.session_state.user_id,
                        assigned_to=assigned_to,
                        ai_summary=ai_result['case_summary'],
                        ocr_text=pending['raw_text']
                    )
                    
                    st.success(f"🎉 Referral created successfully!")
                    st.success(f"Reference Code: **{ref_code}**")
                    st.balloons()
                    
                    # Clear pending referral
                    st.session_state.pop('pending_referral', None)
                    
                    # Show referral details
                    with st.expander("📄 Referral Details"):
                        st.json({
                            'Referral Code': ref_code,
                            'Patient': patient_name,
                            'Department': department,
                            'Priority': priority,
                            'Created At': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                
                except Exception as e:
                    st.error(f"Error creating referral: {str(e)}")


if __name__ == "__main__":
    upload_referral_page()
