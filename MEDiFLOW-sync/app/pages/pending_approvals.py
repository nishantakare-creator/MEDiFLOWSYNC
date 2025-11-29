"""
Pending Approvals Page - For doctors to approve/reject PG Resident referrals
"""

import streamlit as st
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager


def pending_approvals_page():
    """Display referrals pending doctor approval"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    db = get_db()
    user = db.get_user_by_id(st.session_state.user_id)
    
    st.title("✅ Pending Approvals")
    st.markdown("Review and approve referrals created by PG Residents in your department")
    
    # Only doctors can access this page
    if user['role'] not in ['Doctor', 'Dept Head']:
        st.error("❌ Access Denied: Only Doctors and Department Heads can approve referrals")
        return
    
    # Get pending referrals from user's department
    pending_referrals = db.cursor.execute('''
        SELECT r.*, u.full_name as created_by_name, u.role as creator_role
        FROM referrals r
        LEFT JOIN users u ON r.created_by = u.user_id
        WHERE r.approval_status = 'pending'
        AND r.source_department = ?
        AND u.role = 'PG Resident'
        ORDER BY r.created_at DESC
    ''', (user['department'],)).fetchall()
    
    pending_referrals = [dict(row) for row in pending_referrals]
    
    # Statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Pending Approvals", len(pending_referrals))
    
    with col2:
        urgent = len([r for r in pending_referrals if r['priority'] in ['Critical', 'High']])
        st.metric("Urgent", urgent, delta="⚠️" if urgent > 0 else None)
    
    with col3:
        today = len([r for r in pending_referrals if r['created_at'].startswith(datetime.now().strftime('%Y-%m-%d'))])
        st.metric("Today", today)
    
    st.markdown("---")
    
    # Display pending referrals
    if not pending_referrals:
        st.info("✅ No pending approvals at this time")
        return
    
    for referral in pending_referrals:
        display_approval_card(db, referral, user)


def display_approval_card(db, referral, approving_user):
    """Display referral card with approve/reject actions"""
    
    # Priority colors
    priority_colors = {
        'Critical': '#ff0000',
        'High': '#ff8800',
        'Medium': '#ffbb33',
        'Low': '#00c851'
    }
    
    priority_color = priority_colors.get(referral['priority'], '#808080')
    
    # Create card
    with st.container():
        st.markdown(f"""
        <div style='border-left: 5px solid {priority_color}; padding: 15px; background: #f8f9fa; border-radius: 5px; margin-bottom: 15px;'>
            <h3 style='margin: 0; color: #333;'>{referral['referral_code']}</h3>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.markdown(f"**Patient:** {referral['patient_name']}")
            st.markdown(f"**Age/Gender:** {referral['patient_age']} yrs, {referral['patient_gender']}")
            st.markdown(f"**Created By:** {referral['created_by_name']} (PG Resident)")
        
        with col2:
            st.markdown(f"**Type:** {referral['referral_type']}")
            st.markdown(f"**From:** {referral['source_department']} → **To:** {referral['target_department']}")
            st.markdown(f"**Priority:** ⚠️ {referral['priority']}")
        
        with col3:
            st.markdown(f"**Created:** {referral['created_at'][:16]}")
            st.markdown(f"**Urgency:** {referral.get('urgency_level', 'N/A')}")
        
        # Clinical information
        with st.expander(f"📋 View Clinical Details - {referral['referral_code']}", expanded=False):
            
            if referral['referral_type'] == 'Diagnostic Request':
                # Diagnostic request details
                st.markdown("### Diagnostic Request")
                st.markdown(f"**Tests Requested:** {referral.get('diagnostic_tests_requested', 'N/A')}")
                st.markdown(f"**Clinical Indication:** {referral.get('clinical_indication', 'N/A')}")
                st.markdown(f"**Patient Status:** {referral.get('patient_status_diagnostic', 'N/A')}")
                st.markdown(f"**Ordering Doctor:** {referral.get('ordering_doctor_name', 'N/A')}")
            else:
                # Transfer details
                st.markdown("### Transfer Details")
                
                # Reason for transfer
                st.markdown("**Reason for Transfer:**")
                reasons = []
                if referral.get('reason_diagnostic_opinion'): reasons.append("🔍 Diagnostic Opinion")
                if referral.get('reason_therapeutic_intervention'): reasons.append("💊 Therapeutic Intervention")
                if referral.get('reason_bed_icu_requirement'): reasons.append("🛏️ Bed/ICU Requirement")
                if referral.get('reason_continuity_care'): reasons.append("🔄 Continuity of Care")
                if referral.get('reason_specialist_review'): reasons.append("👨‍⚕️ Specialist Review")
                if referral.get('reason_transfer_procedure'): reasons.append("🏥 Transfer for Procedure")
                if referral.get('reason_others'): reasons.append(f"📝 Others: {referral['reason_others']}")
                
                for reason in reasons:
                    st.markdown(f"- {reason}")
                
                st.markdown("---")
                
                # Clinical summary
                st.markdown("### Clinical Summary")
                st.markdown(f"**Chief Complaint:** {referral.get('chief_complaint', 'N/A')}")
                st.markdown(f"**Provisional Diagnosis:** {referral.get('provisional_diagnosis', 'N/A')}")
                st.markdown(f"**History:** {referral.get('pertinent_history', 'N/A')}")
                st.markdown(f"**Clinical Findings:** {referral.get('significant_clinical_findings', 'N/A')}")
                st.markdown(f"**Investigations:** {referral.get('investigations_done', 'N/A')}")
                st.markdown(f"**Treatment Given:** {referral.get('treatment_given_so_far', 'N/A')}")
                st.markdown(f"**Current Status:** {referral.get('current_status', 'N/A')}")
                
                # Comorbidities
                comorbidities = []
                if referral.get('comorbidity_diabetes'): comorbidities.append("Diabetes")
                if referral.get('comorbidity_hypertension'): comorbidities.append("Hypertension")
                if referral.get('comorbidity_heart_disease'): comorbidities.append("Heart Disease")
                if referral.get('comorbidity_kidney_disease'): comorbidities.append("Kidney Disease")
                if referral.get('comorbidity_liver_disease'): comorbidities.append("Liver Disease")
                if referral.get('comorbidity_copd'): comorbidities.append("COPD")
                if referral.get('comorbidity_others'): comorbidities.append(referral['comorbidity_others'])
                
                if comorbidities:
                    st.markdown(f"**Comorbidities:** {', '.join(comorbidities)}")
                
                st.markdown("---")
                
                # Referring physician
                st.markdown("### Referring Physician")
                st.markdown(f"**Name:** {referral.get('referring_physician_name', 'N/A')}")
                st.markdown(f"**Designation:** {referral.get('referring_physician_designation', 'N/A')}")
                st.markdown(f"**Contact:** {referral.get('referring_physician_contact', 'N/A')}")
        
        # Approval actions
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            if st.button(f"✅ Approve", key=f"approve_{referral['referral_id']}", type="primary", use_container_width=True):
                approve_referral(db, referral, approving_user)
                st.rerun()
        
        with col2:
            if st.button(f"❌ Reject", key=f"reject_{referral['referral_id']}", type="secondary", use_container_width=True):
                st.session_state[f'show_reject_form_{referral["referral_id"]}'] = True
        
        # Reject form (shown when reject button clicked)
        if st.session_state.get(f'show_reject_form_{referral["referral_id"]}', False):
            with st.form(f"reject_form_{referral['referral_id']}"):
                st.markdown("#### Reason for Rejection")
                rejection_reason = st.text_area(
                    "Please provide a reason for rejecting this referral *",
                    placeholder="Explain why this referral cannot be approved",
                    height=100
                )
                
                col1, col2 = st.columns(2)
                with col1:
                    submit_reject = st.form_submit_button("Confirm Rejection", type="primary", use_container_width=True)
                with col2:
                    cancel_reject = st.form_submit_button("Cancel", use_container_width=True)
                
                if cancel_reject:
                    st.session_state[f'show_reject_form_{referral["referral_id"]}'] = False
                    st.rerun()
                
                if submit_reject:
                    if not rejection_reason:
                        st.error("❌ Rejection reason is required")
                    else:
                        reject_referral(db, referral, approving_user, rejection_reason)
                        st.session_state[f'show_reject_form_{referral["referral_id"]}'] = False
                        st.rerun()
        
        st.markdown("---")


def approve_referral(db, referral, approving_user):
    """Approve a referral and forward to target department"""
    
    # Update referral status
    db.cursor.execute('''
        UPDATE referrals
        SET approval_status = 'approved',
            approved_by = ?,
            approved_at = CURRENT_TIMESTAMP,
            status = 'Created'
        WHERE referral_id = ?
    ''', (approving_user['user_id'], referral['referral_id']))
    
    db.conn.commit()
    
    # Notify target department
    target_doctors = db.get_users_by_role('Doctor', referral['target_department'])
    for doctor in target_doctors[:1]:  # Notify first doctor
        db.create_notification(
            user_id=doctor['user_id'],
            referral_id=referral['referral_id'],
            task_id=None,
            notification_type='NEW_REFERRAL',
            message=f"📋 New {referral['referral_type']}: {referral['referral_code']} - {referral['patient_name']} (Approved by Dr. {approving_user['full_name']})"
        )
    
    # Notify creator (PG Resident)
    db.create_notification(
        user_id=referral['created_by'],
        referral_id=referral['referral_id'],
        task_id=None,
        notification_type='REFERRAL_APPROVED',
        message=f"✅ Your referral {referral['referral_code']} has been approved by Dr. {approving_user['full_name']} and forwarded to {referral['target_department']}"
    )
    
    # Add audit log
    db.add_audit_log(
        referral['referral_id'],
        approving_user['user_id'],
        "REFERRAL_APPROVED",
        f"Referral approved by Dr. {approving_user['full_name']} and forwarded to {referral['target_department']}"
    )
    
    st.success(f"✅ Referral {referral['referral_code']} approved and forwarded to {referral['target_department']}")


def reject_referral(db, referral, rejecting_user, reason):
    """Reject a referral with reason"""
    
    # Update referral status
    db.cursor.execute('''
        UPDATE referrals
        SET approval_status = 'rejected',
            rejected_by = ?,
            rejected_at = CURRENT_TIMESTAMP,
            rejection_reason = ?,
            status = 'Rejected'
        WHERE referral_id = ?
    ''', (rejecting_user['user_id'], reason, referral['referral_id']))
    
    db.conn.commit()
    
    # Notify creator (PG Resident)
    db.create_notification(
        user_id=referral['created_by'],
        referral_id=referral['referral_id'],
        task_id=None,
        notification_type='REFERRAL_REJECTED',
        message=f"❌ Your referral {referral['referral_code']} was rejected by Dr. {rejecting_user['full_name']}. Reason: {reason}"
    )
    
    # Add audit log
    db.add_audit_log(
        referral['referral_id'],
        rejecting_user['user_id'],
        "REFERRAL_REJECTED",
        f"Referral rejected by Dr. {rejecting_user['full_name']}. Reason: {reason}"
    )
    
    st.warning(f"❌ Referral {referral['referral_code']} rejected. PG Resident has been notified.")


if __name__ == "__main__":
    pending_approvals_page()
