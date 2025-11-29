"""
AI-Powered Referral Upload - Using Gemini 2.5 Pro Vision for OCR and Auto-Fill
Upload a medical referral form image and let AI extract and submit the referral
"""

import streamlit as st
from datetime import datetime, date
import sys
from pathlib import Path
from PIL import Image
import io

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager, get_ai_agent


def ai_powered_upload_page():
    """AI-powered referral upload with image OCR and auto-submission"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    st.title("🤖 AI-Powered Referral Upload")
    st.markdown("Upload a medical referral form image and let Gemini 2.5 Pro extract and fill the form automatically")
    
    db = get_db()
    user = db.get_user_by_id(st.session_state.user_id)
    ai = get_ai_agent()
    
    # Instructions
    with st.expander("📖 How to Use", expanded=True):
        st.markdown("""
        ### Steps:
        1. **Upload Image**: Take a photo or scan of the completed referral form
        2. **AI Extracts Data**: Gemini 2.5 Pro will read the form and extract all information
        3. **Review & Edit**: Check the extracted data and make any corrections
        4. **Submit**: Approve and submit the referral
        
        ### Supported Formats:
        - 📄 JPG, PNG, JPEG, WEBP
        - 📋 Handwritten or printed forms
        - 🔬 Complete Transfer, Diagnostic Request, ICU Transfer forms
        
        ### Tips:
        - Ensure image is clear and well-lit
        - All text should be legible
        - Avoid shadows or glare
        """)
    
    st.markdown("---")
    
    # Step 1: Upload Images
    st.markdown("## 📤 Step 1: Upload Referral Form Images")
    
    uploaded_files = st.file_uploader(
        "Choose image files",
        type=['jpg', 'jpeg', 'png', 'webp'],
        accept_multiple_files=True,
        help="Upload multiple clear photos or scans of referral forms"
    )
    
    if uploaded_files and len(uploaded_files) > 0:
        st.success(f"✅ {len(uploaded_files)} image(s) uploaded successfully!")
        
        # Display all uploaded images in a grid
        st.markdown("### 📷 Uploaded Images")
        
        # Show images in rows of 3
        for i in range(0, len(uploaded_files), 3):
            cols = st.columns(3)
            for j, col in enumerate(cols):
                if i + j < len(uploaded_files):
                    with col:
                        uploaded_file = uploaded_files[i + j]
                        image = Image.open(uploaded_file)
                        st.image(image, caption=f"{i+j+1}. {uploaded_file.name}", use_column_width=True)
                        st.caption(f"Size: {uploaded_file.size / 1024:.2f} KB | {image.size[0]}x{image.size[1]}px")
        
        st.markdown("---")
        
        # Step 2: Extract Data with AI
        st.markdown("## 🤖 Step 2: AI Data Extraction")
        st.info(f"📊 Processing {len(uploaded_files)} form(s). Each form will be extracted and can be submitted individually.")
        
        if st.button("🚀 Extract Data from All Images", type="primary"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            extracted_forms = []
            
            for idx, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"🔍 Processing image {idx + 1} of {len(uploaded_files)}: {uploaded_file.name}")
                progress_bar.progress((idx + 1) / len(uploaded_files))
                
                try:
                    # Extract data using Gemini vision
                    extracted_data = ai.extract_form_data_from_image(uploaded_file)
                    
                    if extracted_data:
                        extracted_forms.append({
                            'filename': uploaded_file.name,
                            'data': extracted_data,
                            'image': uploaded_file
                        })
                
                except Exception as e:
                    st.warning(f"⚠️ Failed to extract from {uploaded_file.name}: {str(e)}")
            
            progress_bar.empty()
            status_text.empty()
            
            if extracted_forms:
                st.success(f"✅ Successfully extracted data from {len(extracted_forms)} form(s)!")
                st.session_state.extracted_forms = extracted_forms
                st.session_state.show_review = True
            else:
                st.error("❌ Could not extract data from any images. Please try with clearer images.")
        
        # Step 3: Review and Edit Extracted Data
        if st.session_state.get('show_review', False) and st.session_state.get('extracted_forms'):
            st.markdown("---")
            st.markdown("## 📝 Step 3: Review & Submit Extracted Forms")
            st.info(f"Review and submit each of the {len(st.session_state.extracted_forms)} extracted form(s) below.")
            
            extracted_forms = st.session_state.extracted_forms
            
            # Process each form
            for form_idx, form_data in enumerate(extracted_forms):
                st.markdown(f"### 📋 Form {form_idx + 1}: {form_data['filename']}")
                
                # Show thumbnail
                col1, col2 = st.columns([1, 4])
                with col1:
                    image = Image.open(form_data['image'])
                    st.image(image, use_column_width=True)
                
                with col2:
                    extracted_data = form_data['data']
                    
                    # Quick preview
                    st.markdown(f"""
                    **Patient:** {extracted_data.get('patient_name', 'N/A')}  
                    **Type:** {extracted_data.get('referral_type', 'N/A')}  
                    **From:** {extracted_data.get('source_department', 'N/A')} → **To:** {extracted_data.get('target_department', 'N/A')}
                    """)
                
                # Create individual form for each extracted data
                with st.form(f"review_form_{form_idx}"):
                    extracted_data = form_data['data']
                    # Referral Type and Departments
                    st.markdown("### 📋 Referral Information")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        referral_type = st.selectbox(
                            "Referral Type *",
                            ["Complete Transfer", "Diagnostic Request", "ICU Transfer"],
                            index=["Complete Transfer", "Diagnostic Request", "ICU Transfer"].index(
                                extracted_data.get('referral_type', 'Complete Transfer')
                            ) if extracted_data.get('referral_type') in ["Complete Transfer", "Diagnostic Request", "ICU Transfer"] else 0
                        )
                    
                    with col2:
                        source_dept_options = ["Emergency", "Medicine", "Surgery", "Radiology", "Pathology"]
                        source_department = st.selectbox(
                            "Source Department *",
                            source_dept_options,
                            index=source_dept_options.index(extracted_data.get('source_department', 'Emergency'))
                            if extracted_data.get('source_department') in source_dept_options else 0
                        )
                    
                    with col3:
                        if referral_type == "Diagnostic Request":
                            target_dept_options = ["Radiology", "Pathology"]
                        else:
                            target_dept_options = ["Emergency", "Medicine", "Surgery", "Radiology", "Pathology", "ICU"]
                        
                        target_department = st.selectbox(
                            "Target Department *",
                            target_dept_options,
                            index=target_dept_options.index(extracted_data.get('target_department', target_dept_options[0]))
                            if extracted_data.get('target_department') in target_dept_options else 0
                        )
                    
                    st.markdown("---")
                    
                    # Patient Details
                    st.markdown("### 👤 Patient Information")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        patient_name = st.text_input("Patient Name *", value=extracted_data.get('patient_name', ''))
                        patient_age = st.number_input("Age *", min_value=0, max_value=120, value=int(extracted_data.get('patient_age', 0)) if extracted_data.get('patient_age') else 0)
                    
                    with col2:
                        patient_gender = st.selectbox("Gender *", ["Male", "Female", "Other"], 
                                                     index=["Male", "Female", "Other"].index(extracted_data.get('patient_gender', 'Male'))
                                                     if extracted_data.get('patient_gender') in ["Male", "Female", "Other"] else 0)
                        patient_id = st.text_input("Patient ID", value=extracted_data.get('patient_id', ''))
                    
                    with col3:
                        hospital_reg = st.text_input("Hospital Reg No. *", value=extracted_data.get('hospital_registration_number', ''))
                        ward_bed = st.text_input("Ward/Bed No.", value=f"{extracted_data.get('ward_number', '')} / {extracted_data.get('bed_number', '')}")
                    
                    vitals = st.text_input("Vitals (TPR, BP)", value=extracted_data.get('vitals', ''))
                    
                    st.markdown("---")
                    
                    # Clinical Information
                    st.markdown("### 🏥 Clinical Information")
                    
                    chief_complaint = st.text_area("Chief Complaint *", value=extracted_data.get('chief_complaint', ''), height=80)
                    provisional_diagnosis = st.text_area("Provisional Diagnosis *", value=extracted_data.get('provisional_diagnosis', ''), height=80)
                    pertinent_history = st.text_area("Pertinent History *", value=extracted_data.get('pertinent_history', ''), height=100)
                    clinical_findings = st.text_area("Clinical Findings *", value=extracted_data.get('significant_clinical_findings', ''), height=100)
                    investigations = st.text_area("Investigations Done *", value=extracted_data.get('investigations_done', ''), height=100)
                    treatment = st.text_area("Treatment Given *", value=extracted_data.get('treatment_given_so_far', ''), height=100)
                    current_status = st.text_area("Current Status", value=extracted_data.get('current_status', ''), height=60)
                    
                    st.markdown("---")
                    
                    # Referring Physician
                    st.markdown("### 👨‍⚕️ Referring Physician Details")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        physician_name = st.text_input("Physician Name *", value=extracted_data.get('referring_physician_name', ''))
                        physician_designation = st.selectbox("Designation *", ["SR (Senior Resident)", "Consultant", "HOD"],
                                                            index=0 if not extracted_data.get('referring_physician_designation') else
                                                            (["SR", "Consultant", "HOD"].index(extracted_data.get('referring_physician_designation'))
                                                             if extracted_data.get('referring_physician_designation') in ["SR", "Consultant", "HOD"] else 0))
                    
                    with col2:
                        physician_contact = st.text_input("Contact Number *", value=extracted_data.get('referring_physician_contact', ''))
                        physician_signature = st.text_input("Digital Auth ID *", value=extracted_data.get('referring_physician_signature', ''))
                    
                    st.markdown("---")
                    
                    # Priority
                    priority = st.selectbox("Priority *", ["Low", "Medium", "High", "Critical"],
                                          index=["Low", "Medium", "High", "Critical"].index(extracted_data.get('priority', 'Medium'))
                                          if extracted_data.get('priority') in ["Low", "Medium", "High", "Critical"] else 1)
                    
                    st.markdown("---")
                    
                    # Submit buttons
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col2:
                        submit = st.form_submit_button(f"✅ Submit Form {form_idx + 1}", type="primary")
                    with col3:
                        skip = st.form_submit_button("⏭️ Skip")
                    
                    if skip:
                        st.info(f"⏭️ Skipped Form {form_idx + 1}")
                    
                    elif submit:
                        # Validate required fields
                        if not all([patient_name, patient_age, hospital_reg, chief_complaint, provisional_diagnosis,
                                   pertinent_history, clinical_findings, investigations, treatment,
                                   physician_name, physician_contact, physician_signature]):
                            st.error("❌ Please fill in all required fields marked with *")
                        else:
                            try:
                                # Create referral data dictionary
                                from app.utils.urgency_utils import calculate_urgency_deadline, get_urgency_config
                                
                                urgency_level = 'Level 4'  # Default
                                urgency_config = get_urgency_config(urgency_level)
                                urgency_deadline = calculate_urgency_deadline(urgency_level)
                                
                                # Determine approval status
                                if user['role'] == 'PG Resident':
                                    approval_status = 'pending'
                                else:
                                    approval_status = 'approved'
                                
                                # Generate referral code
                                ref_code = db._generate_referral_code(target_department)
                                
                                # Insert into database
                                ref_id = db.cursor.execute('''
                                    INSERT INTO referrals (
                                        referral_code, source_department, target_department, referral_type,
                                        patient_name, patient_age, patient_gender, patient_id, hospital_registration_number,
                                        ward_number, vitals, urgency_level, urgency_color, urgency_deadline, priority, department,
                                        chief_complaint, provisional_diagnosis, pertinent_history,
                                        significant_clinical_findings, investigations_done, treatment_given_so_far,
                                        current_status, referring_physician_name, referring_physician_designation,
                                        referring_physician_department, referring_physician_contact, referring_physician_signature,
                                        approval_status, created_by, status
                                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                ''', (
                                    ref_code, source_department, target_department, referral_type,
                                    patient_name, patient_age, patient_gender, patient_id, hospital_reg,
                                    ward_bed, vitals, urgency_level, urgency_config['color'], urgency_deadline.strftime("%Y-%m-%d %H:%M:%S"),
                                    priority, target_department, chief_complaint, provisional_diagnosis, pertinent_history,
                                    clinical_findings, investigations, treatment, current_status,
                                    physician_name, physician_designation, source_department, physician_contact, physician_signature,
                                    approval_status, user['user_id'], 'Pending Approval' if approval_status == 'pending' else 'Created'
                                )).lastrowid
                                
                                db.conn.commit()
                                
                                # Send notifications
                                if approval_status == 'pending':
                                    source_doctors = db.get_users_by_role('Doctor', source_department)
                                    for doctor in source_doctors:
                                        db.create_notification(
                                            user_id=doctor['user_id'],
                                            referral_id=ref_id,
                                            task_id=None,
                                            notification_type='APPROVAL_REQUIRED',
                                            message=f"📋 AI-Extracted Referral {ref_code} from {user['full_name']} requires approval"
                                        )
                                else:
                                    target_doctors = db.get_users_by_role('Doctor', target_department)
                                    for doctor in target_doctors[:1]:
                                        db.create_notification(
                                            user_id=doctor['user_id'],
                                            referral_id=ref_id,
                                            task_id=None,
                                            notification_type='NEW_REFERRAL',
                                            message=f"📋 New AI-Processed Referral: {ref_code} - {patient_name}"
                                        )
                                
                                st.success(f"✅ Form {form_idx + 1} - Referral Created Successfully!")
                                st.success(f"📋 Reference Code: **{ref_code}**")
                                
                            except Exception as e:
                                st.error(f"❌ Error creating referral for Form {form_idx + 1}: {str(e)}")
                                import traceback
                                st.code(traceback.format_exc())
                
                st.markdown("---")
            
            # After all forms processed
            if st.button("🔄 Process More Images"):
                st.session_state.show_review = False
                st.session_state.extracted_forms = None
                st.rerun()


if __name__ == "__main__":
    ai_powered_upload_page()
