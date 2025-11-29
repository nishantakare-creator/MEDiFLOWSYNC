"""
Background scheduler for automated notifications
Handles delayed referral reminders to HOD
"""

import threading
import time
from datetime import datetime
from typing import Optional


class ReferralScheduler:
    """Background scheduler for automated tasks"""
    
    def __init__(self, db_handler):
        self.db = db_handler
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.check_interval = 3600  # Check every hour
        self.delay_threshold = 24  # Alert HOD after 24 hours
        self.unanswered_threshold = 2  # Send reminder after 2 hours for unanswered referrals
        
    def start(self):
        """Start the background scheduler"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
            print("✓ Referral scheduler started")
    
    def stop(self):
        """Stop the background scheduler"""
        self.running = False
        if self.thread:
            self.thread.join()
    
    def _run(self):
        """Main scheduler loop"""
        while self.running:
            try:
                self._check_delayed_referrals()
                self._check_due_followups()
                self._check_unanswered_referrals()  # NEW: Auto-reminder feature
            except Exception as e:
                print(f"Scheduler error: {e}")
            
            # Sleep for the check interval
            time.sleep(self.check_interval)
    
    def _check_delayed_referrals(self):
        """Check for delayed referrals and notify HOD"""
        try:
            delayed_referrals = self.db.get_delayed_referrals(self.delay_threshold)
            
            for referral in delayed_referrals:
                # Check if HOD was already notified (avoid spam)
                # Check if notification was sent in last 24 hours
                last_notification = self.db.cursor.execute('''
                    SELECT created_at FROM notifications
                    WHERE referral_id = ? AND notification_type = 'DELAYED_REFERRAL'
                    ORDER BY created_at DESC LIMIT 1
                ''', (referral['referral_id'],)).fetchone()
                
                # If no notification or last notification was more than 24 hours ago
                if not last_notification or self._hours_since(last_notification['created_at']) > 24:
                    success = self.db.notify_hod_delayed_referral(
                        referral['referral_id'],
                        referral['department']
                    )
                    
                    if success:
                        print(f"✓ HOD notified about delayed referral: {referral['referral_code']}")
        
        except Exception as e:
            print(f"Error checking delayed referrals: {e}")

    def _check_due_followups(self):
        """Check followups scheduled and notify assigned PGs"""
        try:
            # Find followups that are scheduled in the past or now and not closed
            rows = self.db.cursor.execute('''
                SELECT f.*, r.referral_id, r.referral_code, r.patient_name, r.created_by, r.assigned_to
                FROM followups f
                JOIN referrals r ON f.referral_id = r.referral_id
                WHERE f.closed = 0 AND DATETIME(f.scheduled_at) <= DATETIME('now')
            ''').fetchall()

            for f in rows:
                # Notify the assigned PG (prefer assigned_to, else created_by)
                target_user = f['assigned_to'] if f['assigned_to'] else f['created_by']
                if target_user:
                    message = f"🔔 Follow-up due for {f['referral_code']} (Patient: {f['patient_name']}). Please add follow-up note."
                    self.db.create_notification(target_user, f['referral_id'], None, 'FOLLOWUP_DUE', message)
                    print(f"✓ Follow-up notification sent for referral {f['referral_code']}")
                    # Optionally mark followup as notified by adding an audit log
                    self.db.add_audit_log(f['referral_id'], target_user, 'FOLLOWUP_TRIGGERED', f"Follow-up triggered for followup id {f['id']}")
        except Exception as e:
            print(f"Error checking followups: {e}")
    
    def _hours_since(self, timestamp_str: str) -> float:
        """Calculate hours since a timestamp"""
        timestamp = datetime.fromisoformat(timestamp_str)
        delta = datetime.now() - timestamp
        return delta.total_seconds() / 3600
    
    def _check_unanswered_referrals(self):
        """Check for unanswered referrals and send auto-reminders"""
        try:
            # Find referrals that are Created or Sent for more than threshold hours
            unanswered_referrals = self.db.cursor.execute('''
                SELECT r.referral_id, r.referral_code, r.patient_name, r.priority,
                       r.target_department, r.source_department, r.referral_type,
                       r.created_at, r.status
                FROM referrals r
                WHERE r.status IN ('Created', 'Sent')
                AND (JULIANDAY('now') - JULIANDAY(r.created_at)) * 24 >= ?
            ''', (self.unanswered_threshold,)).fetchall()
            
            for ref in unanswered_referrals:
                # Check if reminder was already sent in last 2 hours
                last_reminder = self.db.cursor.execute('''
                    SELECT created_at FROM notifications
                    WHERE referral_id = ? AND notification_type = 'UNANSWERED_REMINDER'
                    ORDER BY created_at DESC LIMIT 1
                ''', (ref['referral_id'],)).fetchone()
                
                # Only send reminder if no reminder sent in last 2 hours
                if not last_reminder or self._hours_since(last_reminder['created_at']) >= 2:
                    # Get all users in target department
                    target_users = self.db.get_users_by_role('Doctor', ref['target_department'])
                    
                    hours_waiting = (datetime.now() - datetime.fromisoformat(ref['created_at'])).total_seconds() / 3600
                    priority_emoji = "🔴" if ref['priority'] == 'Critical' else "🟡" if ref['priority'] == 'High' else "🟢"
                    
                    # Send reminder to all doctors in target department
                    for user in target_users:
                        message = (f"⚠️ REMINDER: Unanswered {ref['referral_type']} {priority_emoji}\n"
                                 f"Ref: {ref['referral_code']} | Patient: {ref['patient_name']}\n"
                                 f"From: {ref['source_department']} → To: {ref['target_department']}\n"
                                 f"⏰ Waiting: {int(hours_waiting)} hours | Please review urgently!")
                        
                        self.db.create_notification(
                            user_id=user['user_id'],
                            referral_id=ref['referral_id'],
                            task_id=None,
                            notification_type='UNANSWERED_REMINDER',
                            message=message
                        )
                    
                    # Also notify HOD if critical/high priority and waiting > 4 hours
                    if ref['priority'] in ['Critical', 'High'] and hours_waiting >= 4:
                        hod_users = self.db.get_users_by_role('Dept Head', ref['target_department'])
                        for hod in hod_users:
                            message = (f"🚨 ESCALATION: {ref['priority']} Priority Referral Unanswered!\n"
                                     f"Ref: {ref['referral_code']} | Patient: {ref['patient_name']}\n"
                                     f"From: {ref['source_department']} → To: {ref['target_department']}\n"
                                     f"⏰ Waiting: {int(hours_waiting)} hours | Immediate attention required!")
                            
                            self.db.create_notification(
                                user_id=hod['user_id'],
                                referral_id=ref['referral_id'],
                                task_id=None,
                                notification_type='HOD_ESCALATION',
                                message=message
                            )
                    
                    print(f"✓ Auto-reminder sent for unanswered referral: {ref['referral_code']} (waiting {int(hours_waiting)}h)")
        
        except Exception as e:
            print(f"Error checking unanswered referrals: {e}")


# Global scheduler instance
_scheduler_instance = None

def get_scheduler(db_handler):
    """Get or create scheduler instance"""
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = ReferralScheduler(db_handler)
    return _scheduler_instance
