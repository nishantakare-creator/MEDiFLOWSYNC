"""
Notifications utility for task alerts and reminders
"""

from datetime import datetime, timedelta
from typing import List, Dict
import streamlit as st


class NotificationManager:
    """Manage notifications and alerts for users"""
    
    @staticmethod
    def check_overdue_tasks(db, user_id: int) -> List[Dict]:
        """
        Check for overdue tasks assigned to user
        
        Args:
            db: Database handler instance
            user_id: User ID
        
        Returns:
            List of overdue tasks
        """
        tasks = db.get_tasks_by_user(user_id, status='Pending')
        overdue_tasks = []
        
        now = datetime.now()
        
        for task in tasks:
            if task['due_date']:
                try:
                    due_date = datetime.fromisoformat(task['due_date'])
                    if due_date < now:
                        overdue_tasks.append(task)
                except:
                    continue
        
        return overdue_tasks
    
    @staticmethod
    def check_pending_referrals(db, department: str = None, user_id: int = None) -> List[Dict]:
        """
        Check for pending referrals
        
        Args:
            db: Database handler instance
            department: Department filter
            user_id: User ID filter
        
        Returns:
            List of pending referrals
        """
        if user_id:
            referrals = db.get_referrals_by_user(user_id, status='Created')
        elif department:
            referrals = db.get_referrals_by_department(department, status='Created')
        else:
            referrals = db.get_all_referrals(status='Created')
        
        return referrals
    
    @staticmethod
    def get_notification_badge_count(db, user_id: int) -> int:
        """
        Get count of unread notifications
        
        Args:
            db: Database handler instance
            user_id: User ID
        
        Returns:
            Count of unread notifications
        """
        notifications = db.get_user_notifications(user_id, unread_only=True)
        return len(notifications)
    
    @staticmethod
    def display_notification_toast(message: str, icon: str = "ℹ️"):
        """
        Display a toast notification
        
        Args:
            message: Notification message
            icon: Icon to display
        """
        st.toast(f"{icon} {message}", icon=icon)
    
    @staticmethod
    def create_task_reminder(db, task_id: int, user_id: int):
        """
        Create reminder for a task
        
        Args:
            db: Database handler instance
            task_id: Task ID
            user_id: User ID to remind
        """
        # This would integrate with scheduling system in production
        # For now, we'll create a notification
        db.create_notification(
            user_id=user_id,
            referral_id=None,
            task_id=task_id,
            notification_type="REMINDER",
            message="Task reminder: Please complete your assigned task"
        )
    
    @staticmethod
    def send_assignment_notification(db, referral_id: int, assigned_to: int, assigned_by: int):
        """
        Send notification when referral is assigned
        
        Args:
            db: Database handler instance
            referral_id: Referral ID
            assigned_to: User being assigned
            assigned_by: User doing the assignment
        """
        referral = db.get_referral_by_id(referral_id)
        assigner = db.get_user_by_id(assigned_by)
        
        message = f"{assigner['full_name']} assigned you referral {referral['referral_code']}"
        
        db.create_notification(
            user_id=assigned_to,
            referral_id=referral_id,
            task_id=None,
            notification_type="ASSIGNMENT",
            message=message
        )
    
    @staticmethod
    def send_status_update_notification(db, referral_id: int, old_status: str, new_status: str, updated_by: int):
        """
        Send notification when referral status changes
        
        Args:
            db: Database handler instance
            referral_id: Referral ID
            old_status: Previous status
            new_status: New status
            updated_by: User who updated
        """
        referral = db.get_referral_by_id(referral_id)
        updater = db.get_user_by_id(updated_by)
        
        # Notify creator and assignee
        recipients = [referral['created_by']]
        if referral['assigned_to'] and referral['assigned_to'] != updated_by:
            recipients.append(referral['assigned_to'])
        
        message = f"{updater['full_name']} updated referral {referral['referral_code']} status to {new_status}"
        
        for recipient in recipients:
            if recipient != updated_by:  # Don't notify the person who made the update
                db.create_notification(
                    user_id=recipient,
                    referral_id=referral_id,
                    task_id=None,
                    notification_type="STATUS_UPDATE",
                    message=message
                )
    
    @staticmethod
    def display_notification_panel(db, user_id: int):
        """
        Display notification panel in sidebar
        
        Args:
            db: Database handler instance
            user_id: User ID
        """
        notifications = db.get_user_notifications(user_id, unread_only=False)
        unread_count = sum(1 for n in notifications if n['is_read'] == 0)
        
        with st.sidebar:
            st.markdown("---")
            st.subheader(f"🔔 Notifications ({unread_count})")
            
            if not notifications:
                st.info("No notifications")
                return
            
            # Display recent notifications (limit to 5)
            for notif in notifications[:5]:
                icon = "🔴" if notif['is_read'] == 0 else "✅"
                
                with st.container():
                    col1, col2 = st.columns([0.9, 0.1])
                    
                    with col1:
                        st.markdown(f"{icon} {notif['message']}")
                        st.caption(notif['created_at'])
                    
                    with col2:
                        if notif['is_read'] == 0:
                            if st.button("✓", key=f"mark_read_{notif['notification_id']}"):
                                db.mark_notification_read(notif['notification_id'])
                                st.rerun()
            
            if len(notifications) > 5:
                st.caption(f"+ {len(notifications) - 5} more notifications")
            
            if unread_count > 0:
                if st.button("Mark All as Read"):
                    db.mark_all_notifications_read(user_id)
                    st.rerun()
    
    @staticmethod
    def get_priority_alerts(db, user_id: int, role: str) -> List[str]:
        """
        Get priority alerts for user based on role
        
        Args:
            db: Database handler instance
            user_id: User ID
            role: User role
        
        Returns:
            List of alert messages
        """
        alerts = []
        
        # Check overdue tasks
        overdue = NotificationManager.check_overdue_tasks(db, user_id)
        if overdue:
            alerts.append(f"⚠️ You have {len(overdue)} overdue task(s)")
        
        # Check pending assignments
        pending_tasks = db.get_tasks_by_user(user_id, status='Pending')
        if len(pending_tasks) > 5:
            alerts.append(f"📋 You have {len(pending_tasks)} pending tasks")
        
        # Role-specific alerts
        if role == 'Dept Head':
            pending_refs = db.get_all_referrals(status='Created')
            if len(pending_refs) > 10:
                alerts.append(f"🏥 {len(pending_refs)} referrals waiting for assignment")
        
        return alerts


def get_notification_manager():
    """Get notification manager instance"""
    return NotificationManager()
