"""
Patient Referral History Page
Track complete patient journey across all referrals
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager


def patient_history_page():
    """Patient referral history tracking page"""
    
    auth = get_auth_manager()
    db = get_db()
    
    # Check authentication
    if not st.session_state.get('authenticated', False):
        st.error("Please login to access this page")
        return
    
    user = auth.get_current_user()
    if not user:
        st.error("User not found")
        return
    
    st.title("📋 Patient Referral History")
    st.markdown("Track complete patient journey across all referrals")
    
    # Search options
    col1, col2 = st.columns(2)
    
    with col1:
        search_type = st.radio(
            "Search by:",
            ["Patient ID", "Patient Name"],
            horizontal=True
        )
    
    with col2:
        if search_type == "Patient ID":
            search_value = st.text_input("Enter Patient ID", placeholder="e.g., PAT12345")
        else:
            search_value = st.text_input("Enter Patient Name", placeholder="e.g., John Doe")
    
    if st.button("🔍 Search", type="primary"):
        if not search_value:
            st.warning("Please enter a search value")
            return
        
        # Search for patient referrals
        if search_type == "Patient ID":
            referrals = db.get_patient_referral_history(patient_id=search_value)
        else:
            referrals = db.get_patient_referral_history(patient_name=search_value)
        
        if not referrals:
            st.info(f"No referrals found for {search_type}: {search_value}")
            return
        
        # Display patient summary
        st.markdown("---")
        st.subheader(f"Patient: {referrals[0]['patient_name']}")
        
        # Patient details card
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Referrals", len(referrals))
        
        with col2:
            completed = sum(1 for r in referrals if r['status'] == 'Closed')
            st.metric("Completed", completed)
        
        with col3:
            active = sum(1 for r in referrals if r['status'] in ['Created', 'Accepted', 'In Progress'])
            st.metric("Active", active)
        
        with col4:
            departments = set(r['department'] for r in referrals)
            st.metric("Departments", len(departments))
        
        # Display referral timeline
        st.markdown("---")
        st.subheader("📅 Referral Timeline")
        
        # Create timeline visualization
        fig = go.Figure()
        
        for idx, ref in enumerate(referrals):
            status_colors = {
                'Created': '#FFA500',
                'Accepted': '#00CED1',
                'In Progress': '#FFD700',
                'Actioned': '#9370DB',
                'Closed': '#32CD32',
                'Rejected': '#DC143C'
            }
            
            fig.add_trace(go.Scatter(
                x=[ref['created_at']],
                y=[idx],
                mode='markers+text',
                marker=dict(
                    size=20,
                    color=status_colors.get(ref['status'], '#808080'),
                    line=dict(width=2, color='white')
                ),
                text=ref['referral_code'],
                textposition='top center',
                name=ref['status'],
                hovertemplate=f"<b>{ref['referral_code']}</b><br>" +
                             f"Department: {ref['department']}<br>" +
                             f"Status: {ref['status']}<br>" +
                             f"Date: {ref['created_at'][:10]}<br>" +
                             f"Priority: {ref['priority']}<extra></extra>"
            ))
        
        fig.update_layout(
            title="Patient Referral Journey",
            xaxis_title="Date",
            yaxis_title="Referral Number",
            height=400,
            showlegend=False,
            hovermode='closest'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Detailed referral list
        st.markdown("---")
        st.subheader("📊 Detailed Referral History")
        
        for idx, ref in enumerate(referrals, 1):
            with st.expander(f"**{idx}. {ref['referral_code']}** - {ref['department']} ({ref['status']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**Created:** {ref['created_at'][:19]}")
                    st.markdown(f"**Department:** {ref['department']}")
                    st.markdown(f"**Priority:** {ref['priority']}")
                    st.markdown(f"**Status:** {ref['status']}")
                    
                with col2:
                    st.markdown(f"**Patient Age:** {ref.get('patient_age', 'N/A')}")
                    st.markdown(f"**Patient Gender:** {ref.get('patient_gender', 'N/A')}")
                    st.markdown(f"**Created by:** {ref.get('created_by_name', 'Unknown')}")
                    st.markdown(f"**Assigned to:** {ref.get('assigned_to_name', 'Unassigned')}")
                
                # Clinical details
                st.markdown("**Chief Complaint:**")
                st.info(ref.get('chief_complaint', 'N/A'))
                
                st.markdown("**Diagnosis:**")
                st.info(ref.get('diagnosis', 'N/A'))
                
                if ref.get('ai_summary'):
                    st.markdown("**AI Summary:**")
                    st.success(ref['ai_summary'])
                
                # View complete timeline button
                if st.button(f"View Complete Timeline", key=f"timeline_{ref['referral_id']}"):
                    display_referral_timeline(db, ref['referral_id'])
        
        # Export option
        st.markdown("---")
        if st.button("📥 Export Patient History"):
            df = pd.DataFrame(referrals)
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"patient_history_{search_value}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )


def display_referral_timeline(db, referral_id):
    """Display complete timeline for a referral"""
    st.markdown("---")
    st.subheader(f"🕐 Complete Timeline for Referral #{referral_id}")
    
    timeline = db.get_referral_timeline(referral_id)
    
    if not timeline:
        st.info("No timeline data available")
        return
    
    for event in timeline:
        timestamp = datetime.fromisoformat(event['timestamp']).strftime("%Y-%m-%d %H:%M")
        
        if event['type'] == 'action':
            icon = "⚡"
            st.markdown(f"{icon} **{timestamp}** - {event['user']}")
            st.caption(f"Action: {event['action']} - {event['details']}")
        
        elif event['type'] == 'comment':
            icon = "💬"
            st.markdown(f"{icon} **{timestamp}** - {event['user']}")
            st.caption(f"Comment: {event['text']}")
        
        elif event['type'] == 'task':
            icon = "✓" if event['status'] == 'Done' else "📋"
            st.markdown(f"{icon} **{timestamp}** - {event['user']}")
            st.caption(f"Task: {event['task_title']} (Assigned to: {event['assigned_to']}) - Status: {event['status']}")
        
        st.markdown("---")


if __name__ == "__main__":
    patient_history_page()
