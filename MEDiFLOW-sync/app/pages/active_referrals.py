"""
Active Referrals Page - View all active (non-closed) referrals
Sorted by urgency level (highest priority first)
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager
from app.utils.urgency_utils import sort_referrals_by_urgency, get_urgency_badge_html


def active_referrals_page():
    """Display all active referrals"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    st.title("📋 Active Referrals")
    st.markdown("View all ongoing referrals (excluding closed and rejected)")
    
    db = get_db()
    user = db.get_user_by_id(st.session_state.user_id)
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.multiselect(
            "Filter by Status",
            ["Created", "Accepted", "In Progress", "Actioned"],
            default=["Created", "Accepted", "In Progress"]
        )
    
    with col2:
        priority_filter = st.multiselect(
            "Filter by Priority",
            ["Critical", "High", "Medium", "Low"],
            default=["Critical", "High", "Medium", "Low"]
        )
    
    with col3:
        type_filter = st.multiselect(
            "Filter by Type",
            ["Complete Transfer", "Joint Care / Co-Management", "Diagnostic Request", "ICU / HDU Transfer"],
            default=["Complete Transfer", "Joint Care / Co-Management", "Diagnostic Request", "ICU / HDU Transfer"]
        )
    
    st.markdown("---")
    
    # Get active referrals sorted by urgency
    if user['role'] == 'Dept Head':
        referrals = db.get_referrals_sorted_by_urgency(department=user['department'])
    else:
        referrals = db.get_referrals_sorted_by_urgency(department=user['department'])
    
    # Filter out closed and rejected
    referrals = [r for r in referrals if r['status'] not in ['Closed', 'Rejected']]
    
    # Apply filters
    referrals = [r for r in referrals if r['status'] in status_filter]
    referrals = [r for r in referrals if r['priority'] in priority_filter]
    referrals = [r for r in referrals if r.get('referral_type', 'Complete Transfer') in type_filter]
    
    # Display statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Active", len(referrals))
    
    with col2:
        critical = len([r for r in referrals if r['priority'] == 'Critical'])
        st.metric("Critical", critical, delta="🚨" if critical > 0 else None)
    
    with col3:
        pending = len([r for r in referrals if r['status'] == 'Created'])
        st.metric("Pending Action", pending)
    
    with col4:
        in_progress = len([r for r in referrals if r['status'] == 'In Progress'])
        st.metric("In Progress", in_progress)
    
    st.markdown("---")
    
    # Display referrals
    if not referrals:
        st.info("No active referrals found matching the filters")
    else:
        # Group by status
        status_groups = {}
        for ref in referrals:
            status = ref['status']
            if status not in status_groups:
                status_groups[status] = []
            status_groups[status].append(ref)
        
        # Display each group
        for status, refs in status_groups.items():
            with st.expander(f"**{status}** ({len(refs)} referrals)", expanded=(status in ['Created', 'Critical'])):
                for ref in refs:
                    display_referral_card(ref, db)


def display_referral_card(ref, db):
    """Display a referral card with urgency badge and timer"""
    
    # Import urgency utilities
    from app.utils.urgency_utils import get_time_remaining, is_deadline_breached
    
    # Color mapping for status
    status_colors = {
        'Created': '#808080',
        'Accepted': '#00c851',
        'In Progress': '#ffbb33',
        'Actioned': '#007bff',
        'Closed': '#000000',
        'Rejected': '#ff4444'
    }
    
    # Priority indicators
    priority_icons = {
        'Critical': '🚨',
        'High': '⚠️',
        'Medium': '📋',
        'Low': '📝'
    }
    
    status_color = status_colors.get(ref['status'], '#808080')
    priority_icon = priority_icons.get(ref['priority'], '📋')
    
    # Get department color
    dept_color = db.get_department_color(ref.get('target_department', ref['department']))
    
    # Get urgency info
    urgency_level = ref.get('urgency_level', 'Level 5')
    urgency_color = ref.get('urgency_color', '#00c851')
    urgency_deadline_str = ref.get('urgency_deadline')
    
    # Parse deadline if exists
    urgency_deadline = None
    if urgency_deadline_str:
        try:
            urgency_deadline = datetime.strptime(urgency_deadline_str, "%Y-%m-%d %H:%M:%S")
        except:
            pass
    
    # Check if overdue
    is_overdue = False
    time_str = ""
    if urgency_deadline:
        is_overdue, time_str = get_time_remaining(urgency_deadline)
    
    # Card container with flash effect for overdue Level 1 & 2
    flash_style = ""
    if is_overdue and urgency_level in ['Level 1', 'Level 2']:
        flash_style = """
        <style>
        @keyframes flash {
            0%, 100% { background-color: #ffffff; }
            50% { background-color: #ffe6e6; }
        }
        .flash-alert {
            animation: flash 2s infinite;
            border: 3px solid #ff0000 !important;
        }
        </style>
        """
    
    st.markdown(flash_style, unsafe_allow_html=True)
    
    # Card container
    card_class = "flash-alert" if (is_overdue and urgency_level in ['Level 1', 'Level 2']) else ""
    
    with st.container():
        # Add border styling
        if is_overdue and urgency_level in ['Level 1', 'Level 2']:
            st.markdown(f"<div class='{card_class}' style='padding: 10px; border-radius: 10px; margin-bottom: 15px;'>", unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
        
        with col1:
            st.markdown(f"### {priority_icon} {ref['patient_name']}")
            st.markdown(f"**{ref['referral_code']}**")
            st.caption(f"Type: {ref.get('referral_type', 'Complete Transfer')}")
            
            # Show urgency badge
            urgency_badge = get_urgency_badge_html(urgency_level, show_time=True, deadline=urgency_deadline)
            st.markdown(urgency_badge, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"<div style='background-color: {status_color}; color: white; padding: 5px 10px; border-radius: 5px; text-align: center;'>{ref['status']}</div>", unsafe_allow_html=True)
            st.caption(f"Priority: {ref['priority']}")
            
            if is_overdue:
                st.markdown(f"<div style='background: #ff0000; color: white; padding: 5px; border-radius: 5px; text-align: center; font-weight: bold;'>🚨 SLA BREACH</div>", unsafe_allow_html=True)
        
        with col3:
            if ref.get('source_department') and ref.get('target_department'):
                st.markdown(f"**From:** {ref['source_department']}")
                st.markdown(f"**To:** <span style='color: {dept_color['hex']};'>{ref['target_department']}</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"**Dept:** <span style='color: {dept_color['hex']};'>{ref['department']}</span>", unsafe_allow_html=True)
        
        with col4:
            if st.button("👁️ View", key=f"view_{ref['referral_id']}"):
                st.session_state.current_page = 'referral_detail'
                st.session_state.selected_referral_id = ref['referral_id']
                st.rerun()
        
        # Additional info
        col1, col2 = st.columns(2)
        with col1:
            st.caption(f"📅 Created: {ref['created_at'][:16]}")
            st.caption(f"👤 By: {ref.get('created_by_name', 'Unknown')}")
        
        with col2:
            if ref.get('assigned_to_name'):
                st.caption(f"👨‍⚕️ Assigned: {ref['assigned_to_name']}")
            if ref.get('chief_complaint'):
                st.caption(f"💬 {ref['chief_complaint'][:50]}...")
        
        st.markdown("---")


if __name__ == "__main__":
    active_referrals_page()
