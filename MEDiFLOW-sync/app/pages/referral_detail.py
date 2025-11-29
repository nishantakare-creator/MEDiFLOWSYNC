"""
Referral Detail Page - View and manage individual referrals
Includes workflow tracking, comments, tasks, and status updates
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path
import os

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from app.utils import get_db, get_auth_manager, get_ai_agent


def referral_detail_page():
    """Detailed view of a single referral"""
    
    auth = get_auth_manager()
    auth.require_authentication()
    
    db = get_db()
    
    # Get referral ID from session state or query params
    referral_id = st.session_state.get('selected_referral')
    
    if not referral_id:
        st.warning("No referral selected")
        if st.button("← Go to Dashboard"):
            st.switch_page("app/pages/dashboard.py")
        return
    
    # Load referral
    referral = db.get_referral_by_id(referral_id)
    
    if not referral:
        st.error("Referral not found")
        return
    
    # Header
    st.title(f"📋 Referral Details")
    
    # Back button
    if st.button("← Back to Dashboard"):
        st.session_state.pop('selected_referral', None)
        st.switch_page("app/pages/dashboard.py")
    
    # Priority badge
    priority_colors = {
        'Critical': '🔴',
        'High': '🟠',
        'Medium': '🟡',
        'Low': '🟢'
    }
    
    st.markdown(f"## {priority_colors.get(referral['priority'], '⚪')} {referral['referral_code']}")
    st.markdown(f"**Status:** {referral['status']} | **Priority:** {referral['priority']}")
    
    st.markdown("---")
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📄 Patient Info", "🔄 Workflow", "💬 Comments", "✅ Tasks", "📊 Audit Log"])
    
    with tab1:
        display_patient_info(db, referral)
    
    with tab2:
        display_workflow_tracker(db, referral)
    
    with tab3:
        display_comments_section(db, referral)
    
    with tab4:
        display_tasks_section(db, referral)
    
    with tab5:
        display_audit_log(db, referral)


def display_patient_info(db, referral):
    """Display patient information"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 👤 Patient Demographics")
        st.markdown(f"**Name:** {referral['patient_name']}")
        st.markdown(f"**Age:** {referral.get('patient_age', 'N/A')}")
        st.markdown(f"**Gender:** {referral.get('patient_gender', 'N/A')}")
        st.markdown(f"**Patient ID:** {referral.get('patient_id', 'N/A')}")
        st.markdown(f"**Contact:** {referral.get('contact_number', 'N/A')}")
        
        st.markdown("---")
        
        st.markdown("### 🏥 Referral Information")
        st.markdown(f"**Department:** {referral['department']}")
        st.markdown(f"**Created By:** {referral.get('created_by_name', 'Unknown')}")
        st.markdown(f"**Assigned To:** {referral.get('assigned_to_name', 'Unassigned')}")
        st.markdown(f"**Created At:** {referral['created_at']}")
        st.markdown(f"**Last Updated:** {referral['updated_at']}")
    
    with col2:
        st.markdown("### 🩺 Clinical Information")
        
        with st.expander("📌 Chief Complaint", expanded=True):
            st.write(referral.get('chief_complaint', 'N/A'))
        
        with st.expander("🔍 Symptoms"):
            st.write(referral.get('symptoms', 'N/A'))
        
        with st.expander("💊 Diagnosis"):
            st.write(referral.get('diagnosis', 'N/A'))
        
        with st.expander("❤️ Vitals"):
            st.write(referral.get('vitals', 'N/A'))
        
        if referral.get('ai_summary'):
            with st.expander("🤖 AI Case Summary"):
                st.info(referral['ai_summary'])
        
        if referral.get('ocr_extracted_text'):
            with st.expander("📄 OCR Extracted Text"):
                st.text_area("", referral['ocr_extracted_text'], height=200, disabled=True)

    # Diagnostics upload (Radiology / Lab / Pathology departments)
    user_dept = st.session_state.get('department')
    diagnostics_depts = ['Radiology', 'Lab', 'Pathology']
    if user_dept in diagnostics_depts and st.session_state.role in ['Doctor', 'Dept Head']:
        st.markdown("---")
        st.markdown("### 🗂️ Upload Diagnostic Report")
        uploaded_report = st.file_uploader("Upload report (PDF / Image)", type=['pdf', 'jpg', 'jpeg', 'png'], key='diag_upload')
        report_type = st.selectbox("Report Type", ['Imaging', 'Lab Report', 'Pathology Report'], key='diag_type')
        if uploaded_report and st.button("Upload Report", key='upload_report_btn'):
            # Save to uploads and register document
            uploads_dir = 'uploads/reports'
            os.makedirs(uploads_dir, exist_ok=True)
            filename = f"ref_{referral['referral_id']}_{int(datetime.utcnow().timestamp())}_{uploaded_report.name}"
            path = os.path.join(uploads_dir, filename)
            with open(path, 'wb') as f:
                f.write(uploaded_report.getbuffer())
            db.add_document(referral['referral_id'], path, st.session_state.user_id, doc_type=report_type)
            db.update_referral_status(referral['referral_id'], 'Actioned', st.session_state.user_id)
            st.success("Report uploaded and attached to referral")
            st.rerun()
    
    # Action buttons
    st.markdown("---")
    st.markdown("### ⚡ Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    current_status = referral['status']
    user_role = st.session_state.role
    
    # Receiving Department action buttons (Accept & Proceed, Seen & Await Consultant Decision, Decline)
    with col1:
        if user_role in ['Doctor', 'Dept Head'] and current_status in ['Created', 'Sent', 'Accepted']:
            if st.button("✅ Accept & Proceed", key="accept_proceed", use_container_width=True):
                # Record action
                db.create_referral_action(referral['referral_id'], 'accept', st.session_state.user_id)
                db.update_referral_status(referral['referral_id'], 'Accepted', st.session_state.user_id)
                # Schedule follow-up in 24 hours (default)
                from datetime import timedelta, datetime as _dt
                scheduled_at = (_dt.now() + timedelta(hours=24)).isoformat()
                db.create_followup(referral['referral_id'], scheduled_at, st.session_state.user_id, notes='Auto follow-up after acceptance')
                st.success("Referral accepted and follow-up scheduled (24 hrs)")
                st.rerun()

    with col2:
        if user_role in ['Doctor', 'PG Resident', 'Dept Head'] and current_status in ['Created', 'Accepted']:
            if st.button("👀 Seen & Await Consultant Decision", key="seen_await", use_container_width=True):
                db.create_referral_action(referral['referral_id'], 'seen', st.session_state.user_id)
                db.update_referral_status(referral['referral_id'], 'In Progress', st.session_state.user_id)
                st.info("Marked as seen. Awaiting consultant decision")
                st.rerun()

    with col3:
        if user_role in ['Doctor', 'Dept Head'] and current_status in ['Created', 'Accepted', 'In Progress']:
            decline_reason = st.text_input("Decline reason", key="decline_reason_input")
            if st.button("❌ Decline Referral", key="decline_btn", use_container_width=True):
                if not decline_reason:
                    st.warning("Please enter a reason for declining the referral")
                else:
                    db.create_referral_action(referral['referral_id'], 'decline', st.session_state.user_id, reason=decline_reason)
                    db.update_referral_status(referral['referral_id'], 'Rejected', st.session_state.user_id)
                    st.success("Referral declined")
                    st.rerun()

    with col4:
        # Existing status transitions like actioned/close
        if current_status == 'In Progress' and user_role in ['Doctor', 'PG Resident', 'Dept Head']:
            if st.button("🎯 Mark Actioned", use_container_width=True):
                db.update_referral_status(referral['referral_id'], 'Actioned', st.session_state.user_id)
                st.success("Referral actioned!")
                st.rerun()

        if current_status in ['Actioned', 'In Progress'] and user_role in ['Doctor', 'Dept Head']:
            if st.button("✔️ Close Referral", use_container_width=True):
                db.update_referral_status(referral['referral_id'], 'Closed', st.session_state.user_id)
                st.success("Referral closed!")
                st.balloons()
                st.rerun()
    
    # Follow-up Management Section (for PG Residents / Doctors)
    if user_role in ['PG Resident', 'Doctor', 'Dept Head']:
        st.markdown("---")
        st.markdown("### 🔔 Follow-Up Management")
        
        # Show existing followups
        followups = db.get_followups_by_referral(referral['referral_id'])
        if followups:
            st.markdown("#### Open Follow-Ups:")
            for fu in followups:
                if fu['closed'] == 0:
                    st.info(f"📅 Scheduled: {fu['scheduled_at'][:16]} | {fu['notes'] or 'No notes'}")
                    
                    # Allow closing followup
                    with st.expander("Complete Follow-Up"):
                        outcome_input = st.text_area(f"Outcome / Intervention Done", key=f"fu_outcome_{fu['id']}")
                        next_steps_input = st.text_area(f"Next Steps / Further coordination", key=f"fu_next_{fu['id']}")
                        close_referral = st.checkbox("Close Referral after follow-up", key=f"fu_close_{fu['id']}")
                        
                        if st.button(f"Submit Follow-Up Note", key=f"fu_submit_{fu['id']}"):
                            db.mark_followup_closed(fu['id'], st.session_state.user_id, outcome=outcome_input, next_steps=next_steps_input)
                            if close_referral:
                                db.update_referral_status(referral['referral_id'], 'Closed', st.session_state.user_id)
                            st.success("✓ Follow-up completed!")
                            st.rerun()
        
        # Request new follow-up
        st.markdown("#### Request New Follow-Up:")
        col1, col2 = st.columns([3, 1])
        with col1:
            follow_up_reason = st.text_area(
                "Follow-up reason:",
                placeholder="e.g., Patient requires re-evaluation after 3 days, vitals need monitoring...",
                key="follow_up_reason_new"
            )
            followup_hours = st.number_input("Schedule follow-up after (hours):", min_value=1, max_value=168, value=24, key="followup_hrs")
        
        with col2:
            st.write("")
            st.write("")
            if st.button("� Schedule Follow-Up", type="primary", key="schedule_followup_btn"):
                if follow_up_reason:
                    scheduled_at = (datetime.now() + timedelta(hours=followup_hours)).isoformat()
                    db.create_followup(referral['referral_id'], scheduled_at, st.session_state.user_id, notes=follow_up_reason)
                    st.success(f"✓ Follow-up scheduled in {followup_hours} hours!")
                    st.rerun()
                else:
                    st.warning("Please provide a reason for follow-up")
    
    # Reassignment
    if user_role in ['Dept Head', 'Doctor']:
        st.markdown("---")
        st.markdown("### 🔄 Reassign Referral")
        
        doctors = db.get_users_by_role('Doctor', referral['department'])
        doctor_options = {f"{d['full_name']}": d['user_id'] for d in doctors}
        
        current_assignee = referral.get('assigned_to_name', 'Unassigned')
        selected_doctor = st.selectbox("Assign to:", list(doctor_options.keys()), 
                                       index=list(doctor_options.keys()).index(current_assignee) if current_assignee in doctor_options.keys() else 0)
        
        if st.button("Update Assignment"):
            new_assignee_id = doctor_options[selected_doctor]
            if db.assign_referral(referral['referral_id'], new_assignee_id, st.session_state.user_id):
                st.success(f"Referral reassigned to {selected_doctor}")
                st.rerun()


def display_workflow_tracker(db, referral):
    """Display visual workflow tracker"""
    
    st.markdown("### 🔄 Referral Workflow Status")
    
    # Workflow stages with color mapping
    stages = ['Created', 'Sent', 'Accepted', 'Awaiting', 'Declined', 'Follow-Up', 'Closed']
    current_status = referral['status']

    color_map = {
        'Created': '#808080',      # gray
        'Sent': '#808080',         # gray
        'Accepted': '#00c851',     # green
        'Awaiting': '#ffbb33',     # yellow
        'Declined': '#ff4444',     # red
        'In Progress': '#ffbb33',  # yellow
        'Actioned': '#007bff',     # blue
        'Follow-Up': '#007bff',    # blue
        'Closed': '#000000',       # black
        'Rejected': '#ff4444'      # red
    }
    
    # Build status badges
    badge_html = "<div style='display:flex; gap:10px; flex-wrap:wrap'>"
    
    for stage in stages:
        # Check if stage is active
        is_active = False
        if stage == current_status:
            is_active = True
        elif stage == 'Follow-Up':
            # Check if there are open followups
            followups = db.get_followups_by_referral(referral['referral_id'])
            if any(f['closed'] == 0 for f in followups):
                is_active = True
        elif stage == 'Awaiting' and current_status == 'In Progress':
            is_active = True
        elif stage == 'Declined' and current_status == 'Rejected':
            is_active = True
        
        color = color_map.get(stage, '#808080')
        bg_color = color if is_active else '#e0e0e0'
        text_color = 'white' if is_active else '#666666'
        
        badge_html += f"<span style='background:{bg_color};color:{text_color};padding:8px 16px;border-radius:20px;font-weight:bold;font-size:0.9em'>{stage}</span>"
    
    badge_html += "</div>"
    st.markdown(badge_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Timeline visualization with Plotly
    st.markdown("### 📅 Timeline")
    
    audit_logs = db.get_audit_logs_by_referral(referral['referral_id'])
    
    if audit_logs:
        # Create timeline
        fig = go.Figure()
        
        dates = []
        events = []
        users = []
        
        for log in reversed(audit_logs):  # Reverse to show oldest first
            dates.append(log['created_at'])
            events.append(log['action'].replace('_', ' ').title())
            users.append(log['full_name'])
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=list(range(len(dates))),
            mode='markers+lines+text',
            marker=dict(size=12, color='blue'),
            text=events,
            textposition='top center',
            hovertemplate='<b>%{text}</b><br>By: %{customdata}<br>%{x}<extra></extra>',
            customdata=users,
            name='Events'
        ))
        
        fig.update_layout(
            title='Referral Timeline',
            xaxis_title='Date & Time',
            yaxis_title='',
            showlegend=False,
            height=400,
            yaxis=dict(showticklabels=False)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No timeline data available")
    
    # Status history
    st.markdown("### 📜 Status History")
    
    status_logs = [log for log in audit_logs if 'STATUS' in log['action'] or 'CREATED' in log['action']]
    
    if status_logs:
        for log in status_logs:
            col1, col2, col3 = st.columns([2, 3, 2])
            with col1:
                st.markdown(f"**{log['created_at'][:19]}**")
            with col2:
                st.markdown(f"{log['details']}")
            with col3:
                st.markdown(f"*by {log['full_name']}*")
    else:
        st.info("No status changes recorded")


def display_comments_section(db, referral):
    """Display and manage comments"""
    
    st.markdown("### 💬 Discussion & Comments")
    
    # Add new comment
    with st.form("add_comment_form"):
        comment_text = st.text_area("Add a comment", placeholder="Type your comment here... Use @username to mention someone")
        submit = st.form_submit_button("💬 Post Comment", type="primary")
        
        if submit and comment_text:
            # Extract mentions
            mentions = []
            words = comment_text.split()
            for word in words:
                if word.startswith('@'):
                    mentions.append(word[1:])
            
            db.add_comment(referral['referral_id'], st.session_state.user_id, comment_text, mentions)
            st.success("Comment added!")
            st.rerun()
    
    st.markdown("---")
    
    # Display comments
    comments = db.get_comments_by_referral(referral['referral_id'])
    
    if comments:
        st.markdown("### 📝 Comments History")
        
        for comment in reversed(comments):  # Show newest first
            with st.container():
                col1, col2 = st.columns([0.2, 0.8])
                
                with col1:
                    # Avatar placeholder
                    st.markdown(f"### 👤")
                    st.caption(comment['role'])
                
                with col2:
                    st.markdown(f"**{comment['full_name']}**")
                    st.markdown(comment['comment_text'])
                    st.caption(f"🕒 {comment['created_at']}")
                
                st.markdown("---")
    else:
        st.info("No comments yet. Be the first to comment!")


def display_tasks_section(db, referral):
    """Display and manage tasks"""
    
    st.markdown("### ✅ Tasks & Checklist")
    
    # Add new task
    if st.session_state.role in ['Doctor', 'Dept Head', 'PG Resident']:
        with st.expander("➕ Add New Task"):
            with st.form("add_task_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    task_title = st.text_input("Task Title *")
                    task_type = st.selectbox("Task Type", 
                                            ['Medication', 'Vitals', 'Lab Test', 'Imaging', 
                                             'Consultation', 'Dressing', 'Other'])
                
                with col2:
                    priority = st.selectbox("Priority", ['High', 'Medium', 'Low'])
                    
                    # Get users to assign
                    nurses = db.get_users_by_role('Nursing Staff', referral['department'])
                    doctors = db.get_users_by_role('Doctor', referral['department'])
                    assignable_users = nurses + doctors
                    
                    user_options = {f"{u['full_name']} ({u['role']})": u['user_id'] for u in assignable_users}
                    user_options["Unassigned"] = None
                    
                    assign_to = st.selectbox("Assign to", list(user_options.keys()))
                
                task_description = st.text_area("Description")
                due_date = st.date_input("Due Date")
                
                submit = st.form_submit_button("Add Task", type="primary")
                
                if submit and task_title:
                    assigned_user_id = user_options[assign_to]
                    db.create_task(
                        referral_id=referral['referral_id'],
                        task_title=task_title,
                        task_description=task_description,
                        task_type=task_type,
                        assigned_to=assigned_user_id,
                        created_by=st.session_state.user_id,
                        priority=priority,
                        due_date=str(due_date) if due_date else None
                    )
                    st.success("Task created!")
                    st.rerun()
    
    st.markdown("---")
    
    # Display tasks
    tasks = db.get_tasks_by_referral(referral['referral_id'])
    
    if tasks:
        # Group by status
        pending = [t for t in tasks if t['status'] == 'Pending']
        in_progress = [t for t in tasks if t['status'] == 'In Progress']
        done = [t for t in tasks if t['status'] == 'Done']
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"### 📋 Pending ({len(pending)})")
            for task in pending:
                display_task_card(db, task)
        
        with col2:
            st.markdown(f"### ⏳ In Progress ({len(in_progress)})")
            for task in in_progress:
                display_task_card(db, task)
        
        with col3:
            st.markdown(f"### ✅ Done ({len(done)})")
            for task in done:
                display_task_card(db, task)
    else:
        st.info("No tasks created yet")
        
        # AI task suggestions
        if st.button("🤖 Get AI Task Suggestions"):
            with st.spinner("AI generating task suggestions..."):
                try:
                    ai = get_ai_agent()
                    suggested_tasks = ai.suggest_tasks(dict(referral))
                    
                    st.success(f"AI suggested {len(suggested_tasks)} tasks")
                    
                    for task in suggested_tasks:
                        with st.container():
                            st.markdown(f"**{task['title']}** ({task['type']})")
                            st.caption(task['description'])
                            
                            if st.button(f"Add '{task['title']}'", key=f"add_{task['title']}"):
                                db.create_task(
                                    referral_id=referral['referral_id'],
                                    task_title=task['title'],
                                    task_description=task['description'],
                                    task_type=task['type'],
                                    created_by=st.session_state.user_id,
                                    priority=task.get('priority', 'Medium')
                                )
                                st.rerun()
                            st.markdown("---")
                
                except Exception as e:
                    st.error(f"Error getting AI suggestions: {str(e)}")


def display_task_card(db, task):
    """Display individual task card"""
    
    with st.container():
        priority_icon = "🔴" if task['priority'] == 'High' else "🟡" if task['priority'] == 'Medium' else "🟢"
        
        st.markdown(f"{priority_icon} **{task['task_title']}**")
        if task['task_description']:
            st.caption(task['task_description'])
        
        st.caption(f"Type: {task['task_type']}")
        
        if task.get('assigned_to_name'):
            st.caption(f"Assigned: {task['assigned_to_name']}")
        
        if task.get('due_date'):
            st.caption(f"Due: {task['due_date'][:10]}")
        
        # Status update buttons
        if task['assigned_to'] == st.session_state.user_id or st.session_state.role in ['Doctor', 'Dept Head']:
            if task['status'] != 'Done':
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("▶️", key=f"progress_{task['task_id']}", help="In Progress"):
                        db.update_task_status(task['task_id'], 'In Progress', st.session_state.user_id)
                        st.rerun()
                with col2:
                    if st.button("✅", key=f"done_{task['task_id']}", help="Complete"):
                        db.update_task_status(task['task_id'], 'Done', st.session_state.user_id)
                        st.rerun()
        
        st.markdown("---")


def display_audit_log(db, referral):
    """Display audit log"""
    
    st.markdown("### 📊 Audit Trail")
    
    logs = db.get_audit_logs_by_referral(referral['referral_id'])
    
    if logs:
        for log in logs:
            col1, col2, col3, col4 = st.columns([2, 2, 3, 2])
            
            with col1:
                st.markdown(f"**{log['created_at'][:19]}**")
            
            with col2:
                st.markdown(f"*{log['full_name']}*")
            
            with col3:
                st.markdown(f"{log['action'].replace('_', ' ')}")
            
            with col4:
                if log['details']:
                    st.caption(log['details'][:50])
            
            st.markdown("---")
    else:
        st.info("No audit logs available")


if __name__ == "__main__":
    referral_detail_page()
