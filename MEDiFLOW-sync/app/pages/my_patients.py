"""
My Patients Page - View patients currently under your department's care
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager


def my_patients_page():
    """Display patients under user's ownership/care"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    st.title("👥 My Patients")
    st.markdown("Patients currently under your department's care")
    
    db = get_db()
    user = db.get_user_by_id(st.session_state.user_id)
    
    # Get patients under ownership
    patients = db.get_my_patients(st.session_state.user_id)
    
    # Display statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Patients", len(patients))
    
    with col2:
        critical = len([p for p in patients if p['priority'] == 'Critical'])
        st.metric("Critical", critical, delta="🚨" if critical > 0 else None)
    
    with col3:
        joint_care = len([p for p in patients if p.get('referral_type') == 'Joint Care / Co-Management'])
        st.metric("Joint Care", joint_care)
    
    with col4:
        transfers = len([p for p in patients if p.get('referral_type') in ['Complete Transfer', 'ICU / HDU Transfer']])
        st.metric("Transfers", transfers)
    
    st.markdown("---")
    
    # Quick filters
    col1, col2 = st.columns(2)
    with col1:
        search = st.text_input("🔍 Search by patient name or ID", "")
    with col2:
        sort_by = st.selectbox("Sort by", ["Most Recent", "Priority", "Patient Name"])
    
    # Filter patients
    if search:
        patients = [p for p in patients if 
                   search.lower() in p['patient_name'].lower() or 
                   search.lower() in (p.get('patient_id', '') or '').lower()]
    
    # Sort patients
    if sort_by == "Most Recent":
        patients = sorted(patients, key=lambda x: x['created_at'], reverse=True)
    elif sort_by == "Priority":
        priority_order = {'Critical': 1, 'High': 2, 'Medium': 3, 'Low': 4}
        patients = sorted(patients, key=lambda x: priority_order.get(x['priority'], 5))
    elif sort_by == "Patient Name":
        patients = sorted(patients, key=lambda x: x['patient_name'])
    
    st.markdown("---")
    
    # Display patients
    if not patients:
        st.info("No patients currently under your department's care")
    else:
        for patient in patients:
            display_patient_card(patient, db, user)


def display_patient_card(patient, db, user):
    """Display patient card with quick actions"""
    
    # Status colors
    status_colors = {
        'Created': '#808080',
        'Accepted': '#00c851',
        'In Progress': '#ffbb33',
        'Actioned': '#007bff'
    }
    
    # Priority icons
    priority_icons = {
        'Critical': '🚨',
        'High': '⚠️',
        'Medium': '📋',
        'Low': '📝'
    }
    
    status_color = status_colors.get(patient['status'], '#808080')
    priority_icon = priority_icons.get(patient['priority'], '📋')
    
    # Department color
    dept_color = db.get_department_color(user['department'])
    
    with st.expander(f"{priority_icon} **{patient['patient_name']}** - {patient['referral_code']}", expanded=False):
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.markdown(f"**Patient ID:** {patient.get('patient_id', 'N/A')}")
            st.markdown(f"**Age/Gender:** {patient.get('patient_age', 'N/A')} / {patient.get('patient_gender', 'N/A')}")
            st.markdown(f"**Contact:** {patient.get('contact_number', 'N/A')}")
            st.markdown(f"**Type:** {patient.get('referral_type', 'Complete Transfer')}")
        
        with col2:
            st.markdown(f"**Status:** <span style='background-color: {status_color}; color: white; padding: 3px 8px; border-radius: 5px;'>{patient['status']}</span>", unsafe_allow_html=True)
            st.markdown(f"**Priority:** {patient['priority']}")
            st.markdown(f"**Department:** <span style='color: {dept_color['hex']};'>{patient.get('ownership_department', user['department'])}</span>", unsafe_allow_html=True)
            
            if patient.get('escalation_level'):
                st.markdown(f"**Location:** {patient['escalation_level']}")
        
        with col3:
            if st.button("👁️ View Details", key=f"view_patient_{patient['referral_id']}"):
                st.session_state.current_page = 'referral_detail'
                st.session_state.selected_referral_id = patient['referral_id']
                st.rerun()
        
        # Chief Complaint
        if patient.get('chief_complaint'):
            st.markdown("**Chief Complaint:**")
            st.info(patient['chief_complaint'])
        
        # Quick Actions for doctors
        if user['role'] in ['Doctor', 'Dept Head']:
            st.markdown("**Quick Actions:**")
            action_col1, action_col2, action_col3 = st.columns(3)
            
            with action_col1:
                if patient['status'] in ['Created', 'Accepted']:
                    if st.button("✅ Update Status", key=f"update_{patient['referral_id']}"):
                        st.session_state.current_page = 'referral_detail'
                        st.session_state.selected_referral_id = patient['referral_id']
                        st.rerun()
            
            with action_col2:
                if st.button("💬 Add Note", key=f"note_{patient['referral_id']}"):
                    st.session_state.current_page = 'referral_detail'
                    st.session_state.selected_referral_id = patient['referral_id']
                    st.session_state.scroll_to = 'comments'
                    st.rerun()
            
            with action_col3:
                if patient.get('referral_type') == 'ICU / HDU Transfer':
                    if patient.get('escalation_level') in ['ICU', 'HDU']:
                        if st.button("⬇️ De-escalate", key=f"deesc_{patient['referral_id']}"):
                            db.update_escalation_level(patient['referral_id'], 'Ward', user['user_id'])
                            st.success("Patient de-escalated to Ward")
                            st.rerun()
        
        # Timeline summary
        st.markdown("**Timeline:**")
        timeline = db.get_referral_timeline(patient['referral_id'])
        if timeline:
            recent_events = timeline[-3:]  # Last 3 events
            for event in recent_events:
                st.caption(f"🕐 {event['timestamp'][:16]} - {event['event_description']}")
        
        st.markdown("---")


if __name__ == "__main__":
    my_patients_page()
