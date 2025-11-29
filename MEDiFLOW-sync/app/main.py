"""
Main Application - AI-Powered Patient Referral Management System
Streamlit multi-page application with role-based access
"""

import streamlit as st
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path to enable imports
app_dir = Path(__file__).parent
project_root = app_dir.parent
sys.path.insert(0, str(project_root))

from app.utils import get_db, get_auth_manager, get_notification_manager

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Patient Referral System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .stButton>button {
        border-radius: 5px;
    }
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.875rem;
    }
    .priority-critical {
        background-color: #ff4444;
        color: white;
    }
    .priority-high {
        background-color: #ff8800;
        color: white;
    }
    .priority-medium {
        background-color: #ffbb33;
        color: black;
    }
    .priority-low {
        background-color: #00c851;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point"""
    
    # Run database migrations first
    if 'migrations_run' not in st.session_state:
        from app.utils.migrations import run_migrations
        run_migrations()
        st.session_state.migrations_run = True
    
    # Initialize authentication
    auth = get_auth_manager()
    auth.initialize_session()
    
    # Initialize database
    db = get_db()
    
    # Initialize and start background scheduler for delayed referral notifications
    if 'scheduler_started' not in st.session_state:
        try:
            from app.utils.scheduler import get_scheduler
            scheduler = get_scheduler(db)
            scheduler.start()
            st.session_state.scheduler_started = True
        except Exception as e:
            print(f"Scheduler initialization error: {e}")
    
    # Check authentication
    if not auth.is_authenticated():
        # Show login page
        auth.display_login_page(db)
        return
    
    # User is authenticated - show main app
    display_main_app(db, auth)


def display_main_app(db, auth):
    """Display main application with navigation"""
    
    # Sidebar
    with st.sidebar:
        st.markdown("# 🏥 Medical Referral")
        st.markdown("### AI-Powered System")
        st.markdown("---")
        
        # User info
        auth.display_user_info()
        
        # Navigation
        st.markdown("---")
        st.markdown("### 📍 Navigation")
        
        # Role-based navigation - NEW MENU STRUCTURE
        role = st.session_state.role
        
        # Updated pages structure
        pages = {
            "📊 Dashboard": "dashboard",
            "📋 Active Referrals": "active_referrals",
            "👥 My Patients": "my_patients",
            "📤 Upload Referral": "upload_referral",
            "🤖 AI Upload": "ai_upload",
            "📋 Patient History": "patient_history",
            "🔔 Notifications": "notifications",
            "⚙️ Settings": "settings"
        }
        
        # Filter pages based on role
        if role == 'Nursing Staff':
            # Nurses don't need upload and patient history
            pages = {
                "📊 Dashboard": "dashboard",
                "📋 Active Referrals": "active_referrals",
                "👥 My Patients": "my_patients",
                "🔔 Notifications": "notifications",
                "⚙️ Settings": "settings"
            }
        elif role == 'Dept Head':
            # HOD gets additional analytics
            pages = {
                "📊 Dashboard": "dashboard",
                "📋 Active Referrals": "active_referrals",
                "👥 My Patients": "my_patients",
                "📤 Upload Referral": "upload_referral",
                "📋 Patient History": "patient_history",
                "✅ Pending Approvals": "pending_approvals",
                "📈 Analytics": "hod_analytics",
                "🔔 Notifications": "notifications",
                "⚙️ Settings": "settings"
            }
        elif role == 'Doctor':
            # Doctors get pending approvals page
            pages = {
                "📊 Dashboard": "dashboard",
                "📋 Active Referrals": "active_referrals",
                "👥 My Patients": "my_patients",
                "📤 Upload Referral": "upload_referral",
                "📋 Patient History": "patient_history",
                "✅ Pending Approvals": "pending_approvals",
                "🔔 Notifications": "notifications",
                "⚙️ Settings": "settings"
            }
        
        # Navigation buttons
        for page_name, page_id in pages.items():
            if st.button(page_name, use_container_width=True, key=f"nav_{page_id}"):
                st.session_state.current_page = page_id
                st.rerun()
        
        # Notifications
        notif_manager = get_notification_manager()
        notif_manager.display_notification_panel(db, st.session_state.user_id)
        
        # Alerts
        st.markdown("---")
        alerts = notif_manager.get_priority_alerts(db, st.session_state.user_id, role)
        if alerts:
            st.markdown("### ⚠️ Alerts")
            for alert in alerts:
                st.warning(alert)
    
    # Main content area
    current_page = st.session_state.get('current_page', 'dashboard')
    
    # Route to appropriate page
    if current_page == 'dashboard':
        from app.pages.dashboard import dashboard_page
        dashboard_page()
    
    elif current_page == 'active_referrals':
        from app.pages.active_referrals import active_referrals_page
        active_referrals_page()
    
    elif current_page == 'my_patients':
        from app.pages.my_patients import my_patients_page
        my_patients_page()
    
    elif current_page == 'upload_referral':
        from app.pages.upload_referral import upload_referral_page
        upload_referral_page()
    
    elif current_page == 'ai_upload':
        from app.pages.ai_upload import ai_powered_upload_page
        ai_powered_upload_page()
    
    elif current_page == 'patient_history':
        from app.pages.patient_history import patient_history_page
        patient_history_page()
    
    elif current_page == 'pending_approvals':
        from app.pages.pending_approvals import pending_approvals_page
        pending_approvals_page()
    
    elif current_page == 'referral_detail':
        from app.pages.referral_detail import referral_detail_page
        referral_detail_page()
    
    elif current_page == 'notifications':
        display_notifications_page(db)
    
    elif current_page == 'hod_analytics':
        display_hod_analytics_page(db)
    
    elif current_page == 'approvals':
        display_approvals_page(db)
    
    elif current_page == 'diagnostics_queue':
        display_diagnostics_queue_page(db)
    
    elif current_page == 'all_referrals':
        display_all_referrals_page(db)
    
    elif current_page == 'reports':
        display_reports_page(db)
    
    elif current_page == 'settings':
        display_settings_page(db)
    
    else:
        st.error("Page not found")


def display_notifications_page(db):
    """Display notifications page"""
    st.title("🔔 Notifications")
    
    notif_manager = get_notification_manager()
    notifications = notif_manager.get_notifications(db, st.session_state.user_id, limit=50)
    
    if not notifications:
        st.info("No notifications")
    else:
        for notif in notifications:
            with st.container():
                col1, col2 = st.columns([4, 1])
                with col1:
                    icon = "🔴" if not notif['is_read'] else "✅"
                    st.markdown(f"{icon} {notif['message']}")
                    st.caption(notif['created_at'][:16])
                with col2:
                    if notif['referral_id']:
                        if st.button("View", key=f"notif_{notif['notification_id']}"):
                            st.session_state.current_page = 'referral_detail'
                            st.session_state.selected_referral_id = notif['referral_id']
                            notif_manager.mark_as_read(db, notif['notification_id'])
                            st.rerun()
                st.markdown("---")


def display_hod_analytics_page(db):
    """HOD Analytics Dashboard"""
    st.title("📈 Department Analytics")
    
    user = db.get_user_by_id(st.session_state.user_id)
    department = user['department']
    
    # Get statistics
    active_refs = db.get_active_referrals(department=department)
    pending_approvals = db.get_pending_approvals(department=department)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Active Referrals", len(active_refs))
    with col2:
        pending = len([r for r in active_refs if r['status'] == 'Created'])
        st.metric("Pending Action", pending, delta="⚠️" if pending > 5 else None)
    with col3:
        st.metric("Pending Approvals", len(pending_approvals))
    with col4:
        critical = len([r for r in active_refs if r['priority'] == 'Critical'])
        st.metric("Critical Cases", critical, delta="🚨" if critical > 0 else None)
    
    st.markdown("---")
    
    # Time delays analysis
    st.subheader("⏱️ Time Delays & Bottlenecks")
    
    import pandas as pd
    from datetime import datetime, timedelta
    
    delays = []
    for ref in active_refs:
        if ref['status'] == 'Created':
            created = datetime.fromisoformat(ref['created_at'])
            hours_pending = (datetime.now() - created).total_seconds() / 3600
            if hours_pending > 24:
                delays.append({
                    'Referral': ref['referral_code'],
                    'Patient': ref['patient_name'],
                    'Hours Pending': round(hours_pending, 1),
                    'Priority': ref['priority']
                })
    
    if delays:
        st.warning(f"⚠️ {len(delays)} referrals delayed > 24 hours")
        df = pd.DataFrame(delays)
        st.dataframe(df, use_container_width=True)
    else:
        st.success("✓ No significant delays detected")


def display_approvals_page(db):
    """Approvals queue for HOD"""
    st.title("✅ Approval Queue")
    
    user = db.get_user_by_id(st.session_state.user_id)
    approvals = db.get_pending_approvals(department=user['department'])
    
    if not approvals:
        st.info("No pending approvals")
    else:
        for approval in approvals:
            with st.expander(f"**{approval['approval_type']}** - {approval['patient_name']}", expanded=True):
                st.markdown(f"**Referral:** {approval['referral_code']}")
                st.markdown(f"**Requested by:** {approval['requester_name']}")
                st.markdown(f"**Requested at:** {approval['requested_at'][:16]}")
                
                if approval.get('notes'):
                    st.info(approval['notes'])
                
                col1, col2 = st.columns(2)
                with col1:
                    notes = st.text_area("Approval Notes", key=f"notes_{approval['id']}")
                with col2:
                    st.markdown("")
                    st.markdown("")
                    if st.button("✅ Approve", key=f"approve_{approval['id']}", type="primary"):
                        db.approve_request(approval['id'], st.session_state.user_id, notes)
                        st.success("Approved!")
                        st.rerun()


def display_diagnostics_queue_page(db):
    """Diagnostics queue page for Radiology/Lab/Pathology"""
    st.title("🔬 Diagnostics Queue")
    
    user = db.get_user_by_id(st.session_state.user_id)
    queue = db.get_diagnostics_queue(user['department'])
    
    st.metric("Pending Requests", len(queue))
    st.markdown("---")
    
    if not queue:
        st.info("No pending diagnostic requests")
    else:
        for item in queue:
            with st.expander(f"**{item['referral_code']}** - {item['patient_name']}", expanded=False):
                st.markdown(f"**From:** {item.get('source_department', 'N/A')}")
                st.markdown(f"**Priority:** {item['priority']}")
                st.markdown(f"**Chief Complaint:** {item.get('chief_complaint', 'N/A')}")
                
                if st.button("📋 View Full Details", key=f"view_diag_{item['referral_id']}"):
                    st.session_state.current_page = 'referral_detail'
                    st.session_state.selected_referral_id = item['referral_id']
                    st.rerun()


def display_all_referrals_page(db):
    """Display all referrals with filters"""
    
    st.title("📋 All Referrals")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        department_filter = st.selectbox("Department", 
            ["All"] + ["Cardiology", "Neurology", "Orthopedics", "Pulmonology",
                      "Gastroenterology", "Nephrology", "Endocrinology", "Oncology",
                      "Emergency", "General Medicine", "Pediatrics", "Surgery"])
    
    with col2:
        status_filter = st.selectbox("Status",
            ["All", "Created", "Accepted", "In Progress", "Actioned", "Closed"])
    
    with col3:
        priority_filter = st.selectbox("Priority",
            ["All", "Critical", "High", "Medium", "Low"])
    
    with col4:
        sort_by = st.selectbox("Sort By",
            ["Newest First", "Oldest First", "Priority", "Patient Name"])
    
    st.markdown("---")
    
    # Get referrals with filters
    if st.session_state.role == 'Dept Head':
        referrals = db.get_referrals_by_department(
            st.session_state.department,
            status=None if status_filter == "All" else status_filter
        )
    else:
        referrals = db.get_all_referrals(
            status=None if status_filter == "All" else status_filter,
            department=None if department_filter == "All" else department_filter
        )
    
    # Apply priority filter
    if priority_filter != "All":
        referrals = [r for r in referrals if r['priority'] == priority_filter]
    
    # Sort
    if sort_by == "Newest First":
        referrals = sorted(referrals, key=lambda x: x['created_at'], reverse=True)
    elif sort_by == "Oldest First":
        referrals = sorted(referrals, key=lambda x: x['created_at'])
    elif sort_by == "Priority":
        priority_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
        referrals = sorted(referrals, key=lambda x: priority_order.get(x['priority'], 4))
    elif sort_by == "Patient Name":
        referrals = sorted(referrals, key=lambda x: x['patient_name'])
    
    # Display count
    st.markdown(f"### Found {len(referrals)} referral(s)")
    
    # Display referrals
    if referrals:
        from app.pages.dashboard import display_referrals_table
        display_referrals_table(db, referrals, show_actions=True)
    else:
        st.info("No referrals found with the selected filters")


def display_reports_page(db):
    """Display reports and analytics"""
    
    st.title("📈 Reports & Analytics")
    
    import pandas as pd
    import plotly.express as px
    
    # Time period selector
    col1, col2 = st.columns([1, 3])
    
    with col1:
        time_period = st.selectbox("Time Period", 
            ["Last 7 Days", "Last 30 Days", "Last 3 Months", "All Time"])
    
    st.markdown("---")
    
    # Get all referrals
    all_referrals = db.get_all_referrals()
    
    if not all_referrals:
        st.info("No referrals to generate reports")
        return
    
    df = pd.DataFrame(all_referrals)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Referrals", len(df))
    
    with col2:
        st.metric("Active Cases", len(df[df['status'].isin(['Created', 'Accepted', 'In Progress'])]))
    
    with col3:
        st.metric("Completed", len(df[df['status'] == 'Closed']))
    
    with col4:
        completion_rate = (len(df[df['status'] == 'Closed']) / len(df) * 100) if len(df) > 0 else 0
        st.metric("Completion Rate", f"{completion_rate:.1f}%")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Referrals by department
        dept_counts = df['department'].value_counts()
        fig = px.bar(x=dept_counts.index, y=dept_counts.values,
                    title='Referrals by Department',
                    labels={'x': 'Department', 'y': 'Count'},
                    color=dept_counts.values,
                    color_continuous_scale='Blues')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Status distribution
        status_counts = df['status'].value_counts()
        fig = px.pie(values=status_counts.values, names=status_counts.index,
                    title='Referral Status Distribution')
        st.plotly_chart(fig, use_container_width=True)
    
    # Priority distribution
    col1, col2 = st.columns(2)
    
    with col1:
        priority_counts = df['priority'].value_counts()
        fig = px.bar(x=priority_counts.index, y=priority_counts.values,
                    title='Referrals by Priority',
                    labels={'x': 'Priority', 'y': 'Count'},
                    color=priority_counts.index,
                    color_discrete_map={'Critical': 'red', 'High': 'orange', 'Medium': 'yellow', 'Low': 'green'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Referrals over time
        df['created_date'] = pd.to_datetime(df['created_at']).dt.date
        daily_counts = df.groupby('created_date').size().reset_index(name='count')
        fig = px.line(daily_counts, x='created_date', y='count',
                     title='Referrals Over Time',
                     labels={'created_date': 'Date', 'count': 'Number of Referrals'})
        st.plotly_chart(fig, use_container_width=True)
    
    # Export options
    st.markdown("---")
    st.markdown("### 📥 Export Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Export as CSV", use_container_width=True):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"referrals_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("Export Summary Report", use_container_width=True):
            st.info("Summary report generation coming soon!")
    
    with col3:
        if st.button("Export PDF Report", use_container_width=True):
            st.info("PDF export coming soon!")


def display_settings_page(db):
    """Display settings page"""
    
    st.title("⚙️ Settings")
    
    tab1, tab2, tab3 = st.tabs(["👤 Profile", "🔔 Notifications", "ℹ️ About"])
    
    with tab1:
        st.subheader("User Profile")
        
        user = st.session_state.user
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Username:** {user['username']}")
            st.markdown(f"**Full Name:** {user['full_name']}")
            st.markdown(f"**Role:** {user['role']}")
        
        with col2:
            st.markdown(f"**Department:** {user.get('department', 'N/A')}")
            st.markdown(f"**Email:** {user.get('email', 'N/A')}")
            st.markdown(f"**Phone:** {user.get('phone', 'N/A')}")
        
        st.markdown("---")
        st.info("Profile editing feature coming soon!")
    
    with tab2:
        st.subheader("Notification Preferences")
        
        st.checkbox("Email notifications", value=True)
        st.checkbox("Task reminders", value=True)
        st.checkbox("Status update alerts", value=True)
        st.checkbox("Mention notifications", value=True)
        
        if st.button("Save Preferences"):
            st.success("Preferences saved!")
    
    with tab3:
        st.subheader("About the System")
        
        st.markdown("""
        ### 🏥 AI-Powered Patient Referral Management System
        
        **Version:** 1.0.0
        
        **Features:**
        - 🤖 AI-powered OCR and case analysis
        - 📊 Role-based dashboards
        - 🔄 Visual workflow tracking
        - 💬 Team communication
        - ✅ Task management
        - 📈 Analytics and reporting
        
        **Tech Stack:**
        - Frontend: Streamlit
        - AI: Groq API (LLaMA 3-70B)
        - OCR: Tesseract
        - Database: SQLite
        - Visualization: Plotly
        
        **Support:** For issues or questions, contact your system administrator.
        """)


if __name__ == "__main__":
    main()
