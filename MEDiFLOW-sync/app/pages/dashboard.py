"""
Dashboard Page - Role-based views for different users
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager, get_notification_manager


def dashboard_page():
    """Main dashboard with role-based views"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    db = get_db()
    role = st.session_state.role
    user_id = st.session_state.user_id
    
    st.title(f"📊 Dashboard - {role}")
    
    # Role-based routing
    if role == 'Dept Head':
        department_head_dashboard(db, user_id)
    elif role == 'Doctor':
        doctor_dashboard(db, user_id)
    elif role == 'PG Resident':
        pg_resident_dashboard(db, user_id)
    elif role == 'Nursing Staff':
        nursing_dashboard(db, user_id)
    else:
        st.error("Unknown role")


def department_head_dashboard(db, user_id):
    """Dashboard for Department Head"""
    
    department = st.session_state.department
    
    st.markdown(f"### {department} Department Overview")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        time_filter = st.selectbox("Time Period", ["Today", "This Week", "This Month", "All Time"])
    with col2:
        status_filter = st.selectbox("Status", ["All", "Created", "Accepted", "In Progress", "Actioned", "Closed"])
    with col3:
        priority_filter = st.selectbox("Priority", ["All", "Critical", "High", "Medium", "Low"])
    
    # Get statistics
    stats = db.get_dashboard_stats(department=department)
    
    # KPI Cards
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Referrals", stats['referrals']['total'])
    with col2:
        st.metric("Pending", stats['referrals']['created'], delta=None)
    with col3:
        st.metric("In Progress", stats['referrals']['in_progress'])
    with col4:
        st.metric("Completed", stats['referrals']['closed'])
    with col5:
        st.metric("Critical Cases", stats['referrals']['critical'], delta="⚠️" if stats['referrals']['critical'] > 0 else None)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution pie chart
        status_data = {
            'Status': ['Created', 'Accepted', 'In Progress', 'Actioned', 'Closed'],
            'Count': [
                stats['referrals']['created'],
                stats['referrals']['accepted'],
                stats['referrals']['in_progress'],
                stats['referrals']['actioned'],
                stats['referrals']['closed']
            ]
        }
        fig = px.pie(status_data, values='Count', names='Status', title='Referral Status Distribution')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Priority distribution
        referrals = db.get_referrals_by_department(department)
        if referrals:
            df = pd.DataFrame(referrals)
            priority_counts = df['priority'].value_counts()
            fig = px.bar(x=priority_counts.index, y=priority_counts.values, 
                        title='Referrals by Priority',
                        labels={'x': 'Priority', 'y': 'Count'},
                        color=priority_counts.index,
                        color_discrete_map={'Critical': 'red', 'High': 'orange', 'Medium': 'yellow', 'Low': 'green'})
            st.plotly_chart(fig, use_container_width=True)
    
    # Referrals table
    st.markdown("---")
    st.subheader("📋 All Referrals")
    
    # Apply filters
    if status_filter != "All":
        referrals = db.get_referrals_by_department(department, status=status_filter)
    else:
        referrals = db.get_referrals_by_department(department)
    
    if priority_filter != "All":
        referrals = [r for r in referrals if r['priority'] == priority_filter]
    
    if referrals:
        display_referrals_table(db, referrals, show_actions=True, key_prefix="nurse_")
    else:
        st.info("No referrals found")


def doctor_dashboard(db, user_id):
    """Dashboard for Doctors"""
    
    st.markdown("### My Cases")
    
    # Get statistics
    stats = db.get_dashboard_stats(user_id=user_id)
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Assigned Cases", stats['referrals']['total'])
    with col2:
        st.metric("Pending", stats['referrals']['created'] + stats['referrals']['accepted'])
    with col3:
        st.metric("In Progress", stats['referrals']['in_progress'])
    with col4:
        st.metric("Completed", stats['referrals']['closed'])
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["📥 Assigned to Me", "📊 All My Cases", "✅ Tasks"])
    
    with tab1:
        st.subheader("Cases Requiring Action")
        pending_referrals = db.get_referrals_by_user(user_id, status='Accepted')
        pending_referrals += db.get_referrals_by_user(user_id, status='Created')
        
        if pending_referrals:
            display_referrals_table(db, pending_referrals, show_actions=True, key_prefix="pending_")
        else:
            st.success("✓ No pending cases")
    
    with tab2:
        st.subheader("All My Cases")
        all_referrals = db.get_referrals_by_user(user_id)
        
        if all_referrals:
            display_referrals_table(db, all_referrals, show_actions=True, key_prefix="all_")
        else:
            st.info("No cases assigned yet")
    
    with tab3:
        st.subheader("My Tasks")
        tasks = db.get_tasks_by_user(user_id)
        
        if tasks:
            display_tasks_table(db, tasks)
        else:
            st.info("No tasks assigned")


def pg_resident_dashboard(db, user_id):
    """Dashboard for PG Residents"""
    
    st.markdown("### My Work")
    
    # Get statistics
    stats = db.get_dashboard_stats(user_id=user_id)
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("My Referrals", stats['referrals']['total'])
    with col2:
        st.metric("Created", stats['referrals']['created'])
    with col3:
        st.metric("Active", stats['referrals']['in_progress'] + stats['referrals']['accepted'])
    with col4:
        st.metric("Completed", stats['referrals']['closed'])
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2 = st.tabs(["📝 Created by Me", "📋 Assigned to Me"])
    
    with tab1:
        st.subheader("Referrals I Created")
        my_referrals = [r for r in db.get_referrals_by_user(user_id) if r['created_by'] == user_id]
        
        if my_referrals:
            display_referrals_table(db, my_referrals, show_actions=True, key_prefix="resident_created_")
        else:
            st.info("You haven't created any referrals yet")
    
    with tab2:
        st.subheader("Cases Assigned to Me")
        assigned = [r for r in db.get_referrals_by_user(user_id) if r['assigned_to'] == user_id]
        
        if assigned:
            display_referrals_table(db, assigned, show_actions=True, key_prefix="resident_assigned_")
        else:
            st.info("No cases assigned to you")


def nursing_dashboard(db, user_id):
    """Dashboard for Nursing Staff"""
    
    st.markdown("### My Tasks & Checklists")
    
    # Get statistics
    stats = db.get_dashboard_stats(user_id=user_id)
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Tasks", stats['tasks']['total'])
    with col2:
        st.metric("Pending", stats['tasks']['pending'])
    with col3:
        st.metric("In Progress", stats['tasks']['in_progress'])
    with col4:
        st.metric("Completed", stats['tasks']['done'])
    
    st.markdown("---")
    
    # Task checklist
    st.subheader("📋 Task Checklist")
    
    tasks = db.get_tasks_by_user(user_id, status='Pending')
    in_progress_tasks = db.get_tasks_by_user(user_id, status='In Progress')
    
    if tasks or in_progress_tasks:
        all_tasks = tasks + in_progress_tasks
        
        for task in all_tasks:
            with st.container():
                col1, col2, col3, col4 = st.columns([0.5, 3, 1.5, 1])
                
                with col1:
                    # Checkbox
                    completed = st.checkbox("", key=f"task_{task['task_id']}", 
                                          value=task['status'] == 'Done')
                    if completed and task['status'] != 'Done':
                        db.update_task_status(task['task_id'], 'Done', user_id)
                        st.rerun()
                
                with col2:
                    priority_icon = "🔴" if task['priority'] == 'High' else "🟡" if task['priority'] == 'Medium' else "🟢"
                    st.markdown(f"{priority_icon} **{task['task_title']}**")
                    if task['task_description']:
                        st.caption(task['task_description'])
                    st.caption(f"Patient: {task.get('patient_name', 'N/A')} | Ref: {task.get('referral_code', 'N/A')}")
                
                with col3:
                    st.markdown(f"*{task['task_type']}*")
                    if task['due_date']:
                        st.caption(f"Due: {task['due_date'][:10]}")
                
                with col4:
                    if task['status'] != 'Done':
                        if st.button("▶️ Start", key=f"start_{task['task_id']}"):
                            db.update_task_status(task['task_id'], 'In Progress', user_id)
                            st.rerun()
                
                st.markdown("---")
    else:
        st.success("✓ All tasks completed!")
    
    # Show completed tasks
    with st.expander("✅ Completed Tasks"):
        completed_tasks = db.get_tasks_by_user(user_id, status='Done')
        if completed_tasks:
            display_tasks_table(db, completed_tasks)
        else:
            st.info("No completed tasks yet")


def display_referrals_table(db, referrals, show_actions=False, key_prefix=""):
    """Display referrals in a table with actions"""
    
    # Create a unique base for this table instance using the object id
    table_id = f"{key_prefix}{id(referrals)}"
    
    for idx, ref in enumerate(referrals):
        with st.container():
            # Header row
            col1, col2, col3, col4 = st.columns([2, 1.5, 1, 1.5])
            
            with col1:
                priority_color = {
                    'Critical': '🔴',
                    'High': '🟠',
                    'Medium': '🟡',
                    'Low': '🟢'
                }
                st.markdown(f"### {priority_color.get(ref['priority'], '⚪')} {ref['patient_name']}")
                st.caption(f"Ref: {ref['referral_code']} | ID: {ref.get('patient_id', 'N/A')}")
            
            with col2:
                st.markdown(f"**Department:** {ref['department']}")
                st.caption(f"Priority: {ref['priority']}")
            
            with col3:
                status_color = {
                    'Created': '🆕',
                    'Accepted': '✅',
                    'In Progress': '⏳',
                    'Actioned': '🎯',
                    'Closed': '✔️',
                    'Rejected': '❌'
                }
                st.markdown(f"**Status:** {status_color.get(ref['status'], '')} {ref['status']}")
            
            with col4:
                if show_actions:
                    if st.button("👁️ View Details", key=f"{table_id}_view_{idx}"):
                        st.session_state.selected_referral = ref['referral_id']
                        st.switch_page("app/pages/referral_detail.py")
            
            # Details row
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Chief Complaint:** {ref.get('chief_complaint', 'N/A')}")
                st.markdown(f"**Diagnosis:** {ref.get('diagnosis', 'N/A')}")
            
            with col2:
                st.markdown(f"**Created by:** {ref.get('created_by_name', 'Unknown')}")
                st.markdown(f"**Assigned to:** {ref.get('assigned_to_name', 'Unassigned')}")
                st.caption(f"Created: {ref['created_at'][:19]}")
            
            st.markdown("---")


def display_tasks_table(db, tasks):
    """Display tasks in a table"""
    
    df_data = []
    for task in tasks:
        df_data.append({
            'Task': task['task_title'],
            'Type': task['task_type'],
            'Priority': task['priority'],
            'Status': task['status'],
            'Patient': task.get('patient_name', 'N/A'),
            'Due Date': task.get('due_date', 'N/A')[:10] if task.get('due_date') else 'N/A',
            'Created': task['created_at'][:10]
        })
    
    if df_data:
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    dashboard_page()
