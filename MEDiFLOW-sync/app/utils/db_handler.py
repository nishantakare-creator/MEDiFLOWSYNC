"""
Database handler for the Patient Referral Management System
Manages SQLite database operations for users, referrals, tasks, comments, and audit logs
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import json


class DatabaseHandler:
    def __init__(self, db_path: str = "database/referral_system.db"):
        """Initialize database connection and create tables if they don't exist"""
        self.db_path = db_path
        
        # Ensure database directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
        
    def connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.conn.cursor()
        
    def create_tables(self):
        """Create all necessary tables"""
        
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Doctor', 'PG Resident', 'Nursing Staff', 'Dept Head')),
                department TEXT,
                email TEXT,
                phone TEXT,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Referrals table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS referrals (
                referral_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_code TEXT UNIQUE NOT NULL,
                patient_name TEXT NOT NULL,
                patient_age INTEGER,
                patient_gender TEXT,
                patient_id TEXT,
                contact_number TEXT,
                vitals TEXT,
                diagnosis TEXT,
                symptoms TEXT,
                chief_complaint TEXT,
                department TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium' CHECK(priority IN ('Low', 'Medium', 'High', 'Critical')),
                status TEXT DEFAULT 'Created' CHECK(status IN ('Created', 'Accepted', 'In Progress', 'Actioned', 'Closed', 'Rejected')),
                created_by INTEGER NOT NULL,
                assigned_to INTEGER,
                ai_summary TEXT,
                ocr_extracted_text TEXT,
                image_paths TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                closed_at TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users(user_id),
                FOREIGN KEY (assigned_to) REFERENCES users(user_id)
            )
        ''')
        
        # Tasks table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                task_title TEXT NOT NULL,
                task_description TEXT,
                task_type TEXT CHECK(task_type IN ('Medication', 'Vitals', 'Dressing', 'Lab Test', 'Imaging', 'Consultation', 'Other')),
                assigned_to INTEGER,
                created_by INTEGER NOT NULL,
                status TEXT DEFAULT 'Pending' CHECK(status IN ('Pending', 'In Progress', 'Done', 'Cancelled')),
                priority TEXT DEFAULT 'Medium' CHECK(priority IN ('Low', 'Medium', 'High')),
                due_date TIMESTAMP,
                completed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (assigned_to) REFERENCES users(user_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            )
        ''')
        
        # Comments table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                comment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                comment_text TEXT NOT NULL,
                mentioned_users TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Audit logs table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Notifications table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                referral_id INTEGER,
                task_id INTEGER,
                notification_type TEXT,
                message TEXT NOT NULL,
                is_read INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (task_id) REFERENCES tasks(task_id)
            )
        ''')

        # Referral actions table (tracks accept/decline/seen actions)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS referral_actions (
                action_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                action_type TEXT NOT NULL,
                reason TEXT,
                user_id INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')

        # Followups table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS followups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                notes TEXT,
                outcome TEXT,
                next_steps TEXT,
                scheduled_at TIMESTAMP,
                closed INTEGER DEFAULT 0,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            )
        ''')

        # Documents / Reports table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_by INTEGER,
                type TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (uploaded_by) REFERENCES users(user_id)
            )
        ''')
        
        self.conn.commit()
    
    # ==================== USER OPERATIONS ====================
    
    def create_user(self, username: str, password: str, full_name: str, role: str, 
                   department: str = None, email: str = None, phone: str = None) -> int:
        """Create a new user"""
        try:
            self.cursor.execute('''
                INSERT INTO users (username, password, full_name, role, department, email, phone)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (username, password, full_name, role, department, email, phone))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            return -1  # Username already exists
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data"""
        self.cursor.execute('''
            SELECT * FROM users WHERE username = ? AND password = ? AND is_active = 1
        ''', (username, password))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        self.cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_users_by_role(self, role: str, department: str = None) -> List[Dict]:
        """Get all users by role and optionally department"""
        if department:
            self.cursor.execute('''
                SELECT * FROM users WHERE role = ? AND department = ? AND is_active = 1
            ''', (role, department))
        else:
            self.cursor.execute('''
                SELECT * FROM users WHERE role = ? AND is_active = 1
            ''', (role,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_all_users(self) -> List[Dict]:
        """Get all active users"""
        self.cursor.execute('SELECT * FROM users WHERE is_active = 1')
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ==================== REFERRAL OPERATIONS ====================
    
    def create_referral(self, patient_name: str, department: str, created_by: int,
                       patient_age: int = None, patient_gender: str = None,
                       patient_id: str = None, contact_number: str = None,
                       vitals: str = None, diagnosis: str = None, symptoms: str = None,
                       chief_complaint: str = None, priority: str = 'Medium',
                       urgency_level: str = 'Level 5', urgency_color: str = '#00c851',
                       urgency_deadline: str = None,
                       ai_summary: str = None, ocr_text: str = None,
                       image_paths: List[str] = None, assigned_to: int = None) -> Tuple[int, str]:
        """Create a new referral with urgency level"""
        
        # Generate unique referral code
        referral_code = self._generate_referral_code(department)
        
        # Convert image paths list to JSON string
        image_paths_json = json.dumps(image_paths) if image_paths else None
        
        self.cursor.execute('''
            INSERT INTO referrals (
                referral_code, patient_name, patient_age, patient_gender, patient_id,
                contact_number, vitals, diagnosis, symptoms, chief_complaint,
                department, priority, urgency_level, urgency_color, urgency_deadline,
                created_by, assigned_to, ai_summary,
                ocr_extracted_text, image_paths
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (referral_code, patient_name, patient_age, patient_gender, patient_id,
              contact_number, vitals, diagnosis, symptoms, chief_complaint,
              department, priority, urgency_level, urgency_color, urgency_deadline,
              created_by, assigned_to, ai_summary,
              ocr_text, image_paths_json))
        
        self.conn.commit()
        referral_id = self.cursor.lastrowid
        
        # Log the creation
        self.add_audit_log(referral_id, created_by, "REFERRAL_CREATED",
                          f"Referral {referral_code} created for patient {patient_name} with {urgency_level}")
        
        return referral_id, referral_code
    
    def _generate_referral_code(self, department: str) -> str:
        """Generate unique referral code"""
        dept_code = department[:3].upper()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Get count for today
        self.cursor.execute('''
            SELECT COUNT(*) as count FROM referrals 
            WHERE DATE(created_at) = DATE('now')
        ''')
        count = self.cursor.fetchone()['count'] + 1
        
        return f"REF-{dept_code}-{timestamp}-{count:03d}"
    
    def get_referral_by_id(self, referral_id: int) -> Optional[Dict]:
        """Get referral by ID with creator and assignee names"""
        self.cursor.execute('''
            SELECT r.*, 
                   u1.full_name as created_by_name,
                   u2.full_name as assigned_to_name
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            LEFT JOIN users u2 ON r.assigned_to = u2.user_id
            WHERE r.referral_id = ?
        ''', (referral_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_referrals_by_department(self, department: str, status: str = None) -> List[Dict]:
        """Get all referrals for a department"""
        if status:
            self.cursor.execute('''
                SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE r.department = ? AND r.status = ?
                ORDER BY r.created_at DESC
            ''', (department, status))
        else:
            self.cursor.execute('''
                SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE r.department = ?
                ORDER BY r.created_at DESC
            ''', (department,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_referrals_by_user(self, user_id: int, status: str = None) -> List[Dict]:
        """Get referrals assigned to or created by a user"""
        if status:
            self.cursor.execute('''
                SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE (r.assigned_to = ? OR r.created_by = ?) AND r.status = ?
                ORDER BY r.created_at DESC
            ''', (user_id, user_id, status))
        else:
            self.cursor.execute('''
                SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE r.assigned_to = ? OR r.created_by = ?
                ORDER BY r.created_at DESC
            ''', (user_id, user_id))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_all_referrals(self, status: str = None, department: str = None) -> List[Dict]:
        """Get all referrals with optional filters"""
        query = '''
            SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            LEFT JOIN users u2 ON r.assigned_to = u2.user_id
            WHERE 1=1
        '''
        params = []
        
        if status:
            query += " AND r.status = ?"
            params.append(status)
        
        if department:
            query += " AND r.department = ?"
            params.append(department)
        
        query += " ORDER BY r.created_at DESC"
        
        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_referral_status(self, referral_id: int, status: str, user_id: int) -> bool:
        """Update referral status and notify relevant users"""
        try:
            # Get referral details before update
            referral = self.get_referral(referral_id)
            if not referral:
                return False
            
            # Update status
            self.cursor.execute('''
                UPDATE referrals 
                SET status = ?, updated_at = CURRENT_TIMESTAMP,
                    closed_at = CASE WHEN ? = 'Closed' THEN CURRENT_TIMESTAMP ELSE closed_at END
                WHERE referral_id = ?
            ''', (status, status, referral_id))
            self.conn.commit()
            
            # Log the status change
            self.add_audit_log(referral_id, user_id, "STATUS_UPDATED",
                             f"Status changed to {status}")
            
            # Auto-notify PG Resident who created the referral about status changes
            if referral['created_by'] != user_id:
                creator = self.get_user_by_id(referral['created_by'])
                if creator and creator['role'] == 'PG Resident':
                    status_messages = {
                        'Accepted': f"✅ Your referral {referral['referral_code']} for {referral['patient_name']} has been ACCEPTED",
                        'In Progress': f"⏳ Your referral {referral['referral_code']} is now IN PROGRESS",
                        'Actioned': f"🎯 Your referral {referral['referral_code']} has been ACTIONED",
                        'Closed': f"✔️ Your referral {referral['referral_code']} has been COMPLETED/CLOSED",
                        'Rejected': f"❌ Your referral {referral['referral_code']} has been REJECTED"
                    }
                    
                    message = status_messages.get(status, f"Status updated to {status} for referral {referral['referral_code']}")
                    self.create_notification(
                        referral['created_by'],
                        referral_id,
                        None,
                        "STATUS_UPDATE",
                        message
                    )
            
            return True
        except Exception as e:
            print(f"Error updating referral status: {e}")
            return False
    
    def assign_referral(self, referral_id: int, assigned_to: int, assigned_by: int) -> bool:
        """Assign referral to a user"""
        try:
            self.cursor.execute('''
                UPDATE referrals 
                SET assigned_to = ?, updated_at = CURRENT_TIMESTAMP
                WHERE referral_id = ?
            ''', (assigned_to, referral_id))
            self.conn.commit()
            
            # Get assignee name
            assignee = self.get_user_by_id(assigned_to)
            
            # Log the assignment
            self.add_audit_log(referral_id, assigned_by, "REFERRAL_ASSIGNED",
                             f"Referral assigned to {assignee['full_name']}")
            
            # Create notification
            self.create_notification(
                assigned_to, referral_id, None, "ASSIGNMENT",
                f"You have been assigned a new referral"
            )
            
            return True
        except Exception as e:
            print(f"Error assigning referral: {e}")
            return False
    
    # ==================== TASK OPERATIONS ====================
    
    def create_task(self, referral_id: int, task_title: str, created_by: int,
                   task_description: str = None, task_type: str = 'Other',
                   assigned_to: int = None, priority: str = 'Medium',
                   due_date: str = None) -> int:
        """Create a new task"""
        self.cursor.execute('''
            INSERT INTO tasks (
                referral_id, task_title, task_description, task_type,
                assigned_to, created_by, priority, due_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (referral_id, task_title, task_description, task_type,
              assigned_to, created_by, priority, due_date))
        
        self.conn.commit()
        task_id = self.cursor.lastrowid
        
        # Log task creation
        self.add_audit_log(referral_id, created_by, "TASK_CREATED",
                          f"Task '{task_title}' created")
        
        # Notify assigned user
        if assigned_to:
            self.create_notification(
                assigned_to, referral_id, task_id, "TASK_ASSIGNED",
                f"New task assigned: {task_title}"
            )
        
        return task_id
    
    def get_tasks_by_referral(self, referral_id: int) -> List[Dict]:
        """Get all tasks for a referral"""
        self.cursor.execute('''
            SELECT t.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
            FROM tasks t
            LEFT JOIN users u1 ON t.created_by = u1.user_id
            LEFT JOIN users u2 ON t.assigned_to = u2.user_id
            WHERE t.referral_id = ?
            ORDER BY t.created_at DESC
        ''', (referral_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_tasks_by_user(self, user_id: int, status: str = None) -> List[Dict]:
        """Get tasks assigned to a user"""
        if status:
            self.cursor.execute('''
                SELECT t.*, u.full_name as created_by_name, r.referral_code, r.patient_name
                FROM tasks t
                LEFT JOIN users u ON t.created_by = u.user_id
                LEFT JOIN referrals r ON t.referral_id = r.referral_id
                WHERE t.assigned_to = ? AND t.status = ?
                ORDER BY t.due_date ASC, t.created_at DESC
            ''', (user_id, status))
        else:
            self.cursor.execute('''
                SELECT t.*, u.full_name as created_by_name, r.referral_code, r.patient_name
                FROM tasks t
                LEFT JOIN users u ON t.created_by = u.user_id
                LEFT JOIN referrals r ON t.referral_id = r.referral_id
                WHERE t.assigned_to = ?
                ORDER BY t.due_date ASC, t.created_at DESC
            ''', (user_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_task_status(self, task_id: int, status: str, user_id: int) -> bool:
        """Update task status"""
        try:
            completed_at = datetime.now() if status == 'Done' else None
            
            self.cursor.execute('''
                UPDATE tasks 
                SET status = ?, 
                    completed_at = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE task_id = ?
            ''', (status, completed_at, task_id))
            self.conn.commit()
            
            # Get task details for logging
            self.cursor.execute('SELECT referral_id, task_title FROM tasks WHERE task_id = ?', (task_id,))
            task = dict(self.cursor.fetchone())
            
            # Log the update
            self.add_audit_log(task['referral_id'], user_id, "TASK_UPDATED",
                             f"Task '{task['task_title']}' status changed to {status}")
            
            return True
        except Exception as e:
            print(f"Error updating task status: {e}")
            return False
    
    # ==================== COMMENT OPERATIONS ====================
    
    def add_comment(self, referral_id: int, user_id: int, comment_text: str,
                   mentioned_users: List[str] = None) -> int:
        """Add a comment to a referral"""
        mentioned_json = json.dumps(mentioned_users) if mentioned_users else None
        
        self.cursor.execute('''
            INSERT INTO comments (referral_id, user_id, comment_text, mentioned_users)
            VALUES (?, ?, ?, ?)
        ''', (referral_id, user_id, comment_text, mentioned_json))
        
        self.conn.commit()
        comment_id = self.cursor.lastrowid
        
        # Notify mentioned users
        if mentioned_users:
            user = self.get_user_by_id(user_id)
            for mentioned_username in mentioned_users:
                self.cursor.execute('SELECT user_id FROM users WHERE username = ?', (mentioned_username,))
                mentioned_row = self.cursor.fetchone()
                if mentioned_row:
                    self.create_notification(
                        mentioned_row['user_id'], referral_id, None, "MENTION",
                        f"{user['full_name']} mentioned you in a comment"
                    )
        
        return comment_id
    
    def get_comments_by_referral(self, referral_id: int) -> List[Dict]:
        """Get all comments for a referral"""
        self.cursor.execute('''
            SELECT c.*, u.full_name, u.role
            FROM comments c
            JOIN users u ON c.user_id = u.user_id
            WHERE c.referral_id = ?
            ORDER BY c.created_at ASC
        ''', (referral_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ==================== AUDIT LOG OPERATIONS ====================
    
    def add_audit_log(self, referral_id: int, user_id: int, action: str,
                     details: str = None, ip_address: str = None) -> int:
        """Add an audit log entry"""
        self.cursor.execute('''
            INSERT INTO audit_logs (referral_id, user_id, action, details, ip_address)
            VALUES (?, ?, ?, ?, ?)
        ''', (referral_id, user_id, action, details, ip_address))
        
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_audit_logs_by_referral(self, referral_id: int) -> List[Dict]:
        """Get audit logs for a referral"""
        self.cursor.execute('''
            SELECT a.*, u.full_name, u.role
            FROM audit_logs a
            JOIN users u ON a.user_id = u.user_id
            WHERE a.referral_id = ?
            ORDER BY a.created_at DESC
        ''', (referral_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ==================== NOTIFICATION OPERATIONS ====================
    
    def create_notification(self, user_id: int, referral_id: int, task_id: int,
                          notification_type: str, message: str) -> int:
        """Create a notification"""
        self.cursor.execute('''
            INSERT INTO notifications (user_id, referral_id, task_id, notification_type, message)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, referral_id, task_id, notification_type, message))
        
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_user_notifications(self, user_id: int, unread_only: bool = False) -> List[Dict]:
        """Get notifications for a user"""
        if unread_only:
            self.cursor.execute('''
                SELECT * FROM notifications
                WHERE user_id = ? AND is_read = 0
                ORDER BY created_at DESC
            ''', (user_id,))
        else:
            self.cursor.execute('''
                SELECT * FROM notifications
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT 50
            ''', (user_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def mark_notification_read(self, notification_id: int) -> bool:
        """Mark a notification as read"""
        try:
            self.cursor.execute('''
                UPDATE notifications SET is_read = 1 WHERE notification_id = ?
            ''', (notification_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error marking notification as read: {e}")
            return False
    
    def mark_all_notifications_read(self, user_id: int) -> bool:
        """Mark all notifications as read for a user"""
        try:
            self.cursor.execute('''
                UPDATE notifications SET is_read = 1 WHERE user_id = ?
            ''', (user_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error marking all notifications as read: {e}")
            return False

    # ==================== REFERRAL ACTIONS & FOLLOWUPS ====================

    def create_referral_action(self, referral_id: int, action_type: str, user_id: int, reason: str = None) -> int:
        """Record an action (Accept / Decline / Seen) taken on a referral"""
        try:
            self.cursor.execute('''
                INSERT INTO referral_actions (referral_id, action_type, reason, user_id)
                VALUES (?, ?, ?, ?)
            ''', (referral_id, action_type, reason, user_id))
            self.conn.commit()

            # Add to audit logs
            self.add_audit_log(referral_id, user_id, f"ACTION_{action_type.upper()}", reason)
            return self.cursor.lastrowid
        except Exception as e:
            print(f"Error creating referral action: {e}")
            return -1

    def get_referral_actions(self, referral_id: int) -> List[Dict]:
        """Get actions for a referral"""
        self.cursor.execute('''
            SELECT ra.*, u.full_name FROM referral_actions ra
            JOIN users u ON ra.user_id = u.user_id
            WHERE ra.referral_id = ?
            ORDER BY ra.timestamp ASC
        ''', (referral_id,))
        return [dict(row) for row in self.cursor.fetchall()]

    def create_followup(self, referral_id: int, scheduled_at: str, created_by: int, notes: str = None) -> int:
        """Schedule a follow-up for a referral"""
        try:
            self.cursor.execute('''
                INSERT INTO followups (referral_id, notes, scheduled_at, created_by)
                VALUES (?, ?, ?, ?)
            ''', (referral_id, notes, scheduled_at, created_by))
            self.conn.commit()
            fu_id = self.cursor.lastrowid
            # Audit
            self.add_audit_log(referral_id, created_by, 'FOLLOWUP_SCHEDULED', f"Follow-up scheduled at {scheduled_at}")
            return fu_id
        except Exception as e:
            print(f"Error creating followup: {e}")
            return -1

    def get_followups_by_referral(self, referral_id: int) -> List[Dict]:
        """Retrieve followups for a referral"""
        self.cursor.execute('''
            SELECT f.*, u.full_name as created_by_name
            FROM followups f
            LEFT JOIN users u ON f.created_by = u.user_id
            WHERE f.referral_id = ?
            ORDER BY f.scheduled_at ASC
        ''', (referral_id,))
        return [dict(row) for row in self.cursor.fetchall()]

    def mark_followup_closed(self, followup_id: int, user_id: int, outcome: str = None, next_steps: str = None) -> bool:
        """Mark a followup as closed with notes"""
        try:
            self.cursor.execute('''
                UPDATE followups SET closed = 1, outcome = ?, next_steps = ?, created_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (outcome, next_steps, followup_id))
            self.conn.commit()
            # Log
            self.add_audit_log(None, user_id, 'FOLLOWUP_CLOSED', f"Followup {followup_id} closed: {outcome}")
            return True
        except Exception as e:
            print(f"Error closing followup: {e}")
            return False

    # ==================== DOCUMENTS / REPORTS ====================

    def add_document(self, referral_id: int, file_path: str, uploaded_by: int, doc_type: str = None) -> int:
        """Add a document (report) related to a referral"""
        try:
            self.cursor.execute('''
                INSERT INTO documents (referral_id, file_path, uploaded_by, type)
                VALUES (?, ?, ?, ?)
            ''', (referral_id, file_path, uploaded_by, doc_type))
            self.conn.commit()
            doc_id = self.cursor.lastrowid
            # Audit
            self.add_audit_log(referral_id, uploaded_by, 'DOCUMENT_UPLOADED', f"Document {file_path} uploaded")
            return doc_id
        except Exception as e:
            print(f"Error adding document: {e}")
            return -1

    def get_documents_by_referral(self, referral_id: int) -> List[Dict]:
        """Get all documents for a referral"""
        self.cursor.execute('''
            SELECT d.*, u.full_name as uploaded_by_name
            FROM documents d
            LEFT JOIN users u ON d.uploaded_by = u.user_id
            WHERE d.referral_id = ?
            ORDER BY d.timestamp DESC
        ''', (referral_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ==================== STATISTICS ====================
    
    def get_dashboard_stats(self, department: str = None, user_id: int = None) -> Dict:
        """Get dashboard statistics"""
        stats = {}
        
        if department:
            # Department-level stats
            self.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'Created' THEN 1 ELSE 0 END) as created,
                    SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) as accepted,
                    SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress,
                    SUM(CASE WHEN status = 'Actioned' THEN 1 ELSE 0 END) as actioned,
                    SUM(CASE WHEN status = 'Closed' THEN 1 ELSE 0 END) as closed,
                    SUM(CASE WHEN priority = 'Critical' THEN 1 ELSE 0 END) as critical
                FROM referrals
                WHERE department = ?
            ''', (department,))
            stats['referrals'] = dict(self.cursor.fetchone())
        elif user_id:
            # User-level stats
            self.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'Created' THEN 1 ELSE 0 END) as created,
                    SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) as accepted,
                    SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress,
                    SUM(CASE WHEN status = 'Actioned' THEN 1 ELSE 0 END) as actioned,
                    SUM(CASE WHEN status = 'Closed' THEN 1 ELSE 0 END) as closed
                FROM referrals
                WHERE assigned_to = ? OR created_by = ?
            ''', (user_id, user_id))
            stats['referrals'] = dict(self.cursor.fetchone())
            
            # Task stats
            self.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending,
                    SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress,
                    SUM(CASE WHEN status = 'Done' THEN 1 ELSE 0 END) as done
                FROM tasks
                WHERE assigned_to = ?
            ''', (user_id,))
            stats['tasks'] = dict(self.cursor.fetchone())
        else:
            # Global stats
            self.cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'Created' THEN 1 ELSE 0 END) as created,
                    SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) as accepted,
                    SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress,
                    SUM(CASE WHEN status = 'Actioned' THEN 1 ELSE 0 END) as actioned,
                    SUM(CASE WHEN status = 'Closed' THEN 1 ELSE 0 END) as closed,
                    SUM(CASE WHEN priority = 'Critical' THEN 1 ELSE 0 END) as critical
                FROM referrals
            ''')
            stats['referrals'] = dict(self.cursor.fetchone())
        
        return stats
    
    # ==================== NEW FEATURES ====================
    
    def get_delayed_referrals(self, hours_threshold: int = 24) -> List[Dict]:
        """
        Get referrals that have been pending for more than specified hours
        Used for sending delayed reminders to HOD
        """
        self.cursor.execute(f'''
            SELECT r.*, 
                   u1.full_name as created_by_name,
                   u2.full_name as assigned_to_name,
                   ROUND((JULIANDAY('now') - JULIANDAY(r.created_at)) * 24, 2) as hours_pending
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            LEFT JOIN users u2 ON r.assigned_to = u2.user_id
            WHERE r.status IN ('Created', 'Accepted')
              AND (JULIANDAY('now') - JULIANDAY(r.created_at)) * 24 > ?
            ORDER BY r.created_at ASC
        ''', (hours_threshold,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def notify_hod_delayed_referral(self, referral_id: int, department: str) -> bool:
        """Send notification to HOD about delayed referral"""
        try:
            # Get HOD for the department
            self.cursor.execute('''
                SELECT user_id FROM users 
                WHERE role = 'Dept Head' AND department = ? AND is_active = 1
                LIMIT 1
            ''', (department,))
            
            hod = self.cursor.fetchone()
            if not hod:
                return False
            
            # Get referral details
            referral = self.get_referral_by_id(referral_id)
            if not referral:
                return False
            
            hours_pending = round((datetime.now() - datetime.fromisoformat(referral['created_at'])).total_seconds() / 3600, 1)
            
            # Create notification
            message = f"⚠️ DELAYED: Referral {referral['referral_code']} for {referral['patient_name']} has been pending for {hours_pending} hours"
            self.create_notification(
                hod['user_id'], 
                referral_id, 
                None, 
                "DELAYED_REFERRAL",
                message
            )
            
            return True
        except Exception as e:
            print(f"Error notifying HOD: {e}")
            return False
    
    def get_patient_referral_history(self, patient_id: str = None, patient_name: str = None) -> List[Dict]:
        """
        Track patient referral history by patient ID or name
        Used by PG residents to view complete patient journey
        """
        if patient_id:
            self.cursor.execute('''
                SELECT r.*, 
                       u1.full_name as created_by_name,
                       u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE r.patient_id = ?
                ORDER BY r.created_at DESC
            ''', (patient_id,))
        elif patient_name:
            self.cursor.execute('''
                SELECT r.*, 
                       u1.full_name as created_by_name,
                       u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE LOWER(r.patient_name) LIKE LOWER(?)
                ORDER BY r.created_at DESC
            ''', (f'%{patient_name}%',))
        else:
            return []
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_referral_timeline(self, referral_id: int) -> List[Dict]:
        """Get complete timeline of a referral including all actions and comments"""
        timeline = []
        
        # Get audit logs
        self.cursor.execute('''
            SELECT a.*, u.full_name 
            FROM audit_logs a
            LEFT JOIN users u ON a.user_id = u.user_id
            WHERE a.referral_id = ?
            ORDER BY a.created_at ASC
        ''', (referral_id,))
        
        for log in self.cursor.fetchall():
            timeline.append({
                'type': 'action',
                'timestamp': log['created_at'],
                'user': log['full_name'],
                'action': log['action'],
                'details': log['details']
            })
        
        # Get comments
        self.cursor.execute('''
            SELECT c.*, u.full_name 
            FROM comments c
            LEFT JOIN users u ON c.user_id = u.user_id
            WHERE c.referral_id = ?
            ORDER BY c.created_at ASC
        ''', (referral_id,))
        
        for comment in self.cursor.fetchall():
            timeline.append({
                'type': 'comment',
                'timestamp': comment['created_at'],
                'user': comment['full_name'],
                'text': comment['comment_text']
            })
        
        # Get tasks
        self.cursor.execute('''
            SELECT t.*, 
                   u1.full_name as created_by_name,
                   u2.full_name as assigned_to_name
            FROM tasks t
            LEFT JOIN users u1 ON t.created_by = u1.user_id
            LEFT JOIN users u2 ON t.assigned_to = u2.user_id
            WHERE t.referral_id = ?
            ORDER BY t.created_at ASC
        ''', (referral_id,))
        
        for task in self.cursor.fetchall():
            timeline.append({
                'type': 'task',
                'timestamp': task['created_at'],
                'user': task['created_by_name'],
                'task_title': task['task_title'],
                'status': task['status'],
                'assigned_to': task['assigned_to_name']
            })
        
        # Sort by timestamp
        timeline.sort(key=lambda x: x['timestamp'])
        return timeline
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def __del__(self):
        """Destructor to ensure connection is closed"""
        self.close()
    
    # ============================================
    # ENHANCED WORKFLOW METHODS
    # ============================================
    
    def get_department_color(self, department: str) -> Dict:
        """Get color configuration for a department"""
        self.cursor.execute("""
            SELECT color_hex, color_name 
            FROM department_colors 
            WHERE department = ?
        """, (department,))
        
        result = self.cursor.fetchone()
        if result:
            return {'hex': result['color_hex'], 'name': result['color_name']}
        return {'hex': '#808080', 'name': 'Gray'}  # Default
    
    def get_all_department_colors(self) -> Dict:
        """Get all department color mappings"""
        self.cursor.execute("SELECT department, color_hex, color_name FROM department_colors")
        colors = {}
        for row in self.cursor.fetchall():
            colors[row['department']] = {
                'hex': row['color_hex'],
                'name': row['color_name']
            }
        return colors
    
    def update_referral_ownership(self, referral_id: int, new_owner_dept: str, user_id: int):
        """Transfer referral ownership to a new department"""
        self.cursor.execute("""
            UPDATE referrals 
            SET ownership_department = ?, updated_at = CURRENT_TIMESTAMP
            WHERE referral_id = ?
        """, (new_owner_dept, referral_id))
        self.conn.commit()
        
        # Add timeline event
        self.add_timeline_event(
            referral_id=referral_id,
            event_type='ownership_transfer',
            event_description=f'Ownership transferred to {new_owner_dept}',
            user_id=user_id,
            department=new_owner_dept
        )
        
        # Audit log
        self.add_audit_log(
            referral_id=referral_id,
            user_id=user_id,
            action='OWNERSHIP_TRANSFER',
            details=f'Transferred ownership to {new_owner_dept}'
        )
    
    def add_shared_access(self, referral_id: int, department: str, user_id: int):
        """Add shared access for Joint Care referrals"""
        # Get current shared departments
        self.cursor.execute("""
            SELECT shared_access_departments FROM referrals WHERE referral_id = ?
        """, (referral_id,))
        result = self.cursor.fetchone()
        
        shared_depts = []
        if result and result['shared_access_departments']:
            shared_depts = json.loads(result['shared_access_departments'])
        
        if department not in shared_depts:
            shared_depts.append(department)
            
        self.cursor.execute("""
            UPDATE referrals 
            SET shared_access_departments = ?, updated_at = CURRENT_TIMESTAMP
            WHERE referral_id = ?
        """, (json.dumps(shared_depts), referral_id))
        self.conn.commit()
        
        # Add timeline event
        self.add_timeline_event(
            referral_id=referral_id,
            event_type='shared_access_granted',
            event_description=f'Shared access granted to {department}',
            user_id=user_id,
            department=department
        )
    
    def add_joint_care_signoff(self, referral_id: int, department: str, user_id: int, notes: str = None):
        """Record sign-off from a department for Joint Care referral"""
        self.cursor.execute("""
            INSERT INTO joint_care_signoffs (referral_id, department, signed_by, notes)
            VALUES (?, ?, ?, ?)
        """, (referral_id, department, user_id, notes))
        self.conn.commit()
        
        # Add timeline event
        self.add_timeline_event(
            referral_id=referral_id,
            event_type='joint_care_signoff',
            event_description=f'{department} signed off on Joint Care',
            user_id=user_id,
            department=department
        )
        
        return self.cursor.lastrowid
    
    def get_joint_care_signoffs(self, referral_id: int) -> List[Dict]:
        """Get all sign-offs for a Joint Care referral"""
        self.cursor.execute("""
            SELECT jcs.*, u.full_name 
            FROM joint_care_signoffs jcs
            LEFT JOIN users u ON jcs.signed_by = u.user_id
            WHERE jcs.referral_id = ?
            ORDER BY jcs.signed_at DESC
        """, (referral_id,))
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def check_joint_care_completion(self, referral_id: int) -> bool:
        """Check if all required departments have signed off on Joint Care referral"""
        # Get shared access departments
        self.cursor.execute("""
            SELECT source_department, target_department, shared_access_departments 
            FROM referrals WHERE referral_id = ?
        """, (referral_id,))
        ref = self.cursor.fetchone()
        
        if not ref:
            return False
        
        required_depts = {ref['source_department'], ref['target_department']}
        
        # Get sign-offs
        self.cursor.execute("""
            SELECT DISTINCT department FROM joint_care_signoffs WHERE referral_id = ?
        """, (referral_id,))
        signed_depts = {row['department'] for row in self.cursor.fetchall()}
        
        return required_depts.issubset(signed_depts)
    
    def update_escalation_level(self, referral_id: int, new_level: str, user_id: int):
        """Update escalation level (Ward, ICU, HDU)"""
        self.cursor.execute("""
            UPDATE referrals 
            SET escalation_level = ?, updated_at = CURRENT_TIMESTAMP
            WHERE referral_id = ?
        """, (new_level, referral_id))
        self.conn.commit()
        
        # Add timeline event
        self.add_timeline_event(
            referral_id=referral_id,
            event_type='escalation_change',
            event_description=f'Escalation level changed to {new_level}',
            user_id=user_id
        )
        
        # Audit log
        self.add_audit_log(
            referral_id=referral_id,
            user_id=user_id,
            action='ESCALATION_CHANGE',
            details=f'Changed escalation level to {new_level}'
        )
    
    def add_timeline_event(self, referral_id: int, event_type: str, event_description: str,
                          user_id: int = None, department: str = None, event_data: Dict = None):
        """Add an event to the referral timeline"""
        self.cursor.execute("""
            INSERT INTO timeline_events 
            (referral_id, event_type, event_description, event_data, user_id, department)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (referral_id, event_type, event_description, 
              json.dumps(event_data) if event_data else None, user_id, department))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_referral_timeline(self, referral_id: int) -> List[Dict]:
        """Get complete timeline for a referral"""
        self.cursor.execute("""
            SELECT te.*, u.full_name 
            FROM timeline_events te
            LEFT JOIN users u ON te.user_id = u.user_id
            WHERE te.referral_id = ?
            ORDER BY te.timestamp ASC
        """, (referral_id,))
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def create_approval_request(self, referral_id: int, approval_type: str, 
                               requested_by: int, notes: str = None):
        """Create an approval request for HOD"""
        self.cursor.execute("""
            INSERT INTO approval_queue 
            (referral_id, approval_type, requested_by, notes)
            VALUES (?, ?, ?, ?)
        """, (referral_id, approval_type, requested_by, notes))
        self.conn.commit()
        
        # Notify HOD
        ref = self.get_referral_by_id(referral_id)
        hod_users = self.get_users_by_role_and_department('Dept Head', ref['department'])
        
        for hod in hod_users:
            self.create_notification(
                user_id=hod['user_id'],
                referral_id=referral_id,
                notification_type='APPROVAL_REQUEST',
                message=f'Approval request for {approval_type}: {ref["referral_code"]}'
            )
        
        return self.cursor.lastrowid
    
    def approve_request(self, approval_id: int, approved_by: int, notes: str = None):
        """Approve a pending request"""
        self.cursor.execute("""
            UPDATE approval_queue 
            SET status = 'Approved', approved_by = ?, approved_at = CURRENT_TIMESTAMP, notes = ?
            WHERE id = ?
        """, (approved_by, notes, approval_id))
        self.conn.commit()
        
        # Get approval details
        self.cursor.execute("""
            SELECT * FROM approval_queue WHERE id = ?
        """, (approval_id,))
        approval = dict(self.cursor.fetchone())
        
        # Notify requester
        self.create_notification(
            user_id=approval['requested_by'],
            referral_id=approval['referral_id'],
            notification_type='APPROVAL_GRANTED',
            message=f'Your {approval["approval_type"]} request has been approved'
        )
        
        return True
    
    def get_pending_approvals(self, department: str = None) -> List[Dict]:
        """Get all pending approval requests"""
        if department:
            self.cursor.execute("""
                SELECT aq.*, r.referral_code, r.patient_name, u.full_name as requester_name
                FROM approval_queue aq
                JOIN referrals r ON aq.referral_id = r.referral_id
                JOIN users u ON aq.requested_by = u.user_id
                WHERE aq.status = 'Pending' AND r.department = ?
                ORDER BY aq.requested_at DESC
            """, (department,))
        else:
            self.cursor.execute("""
                SELECT aq.*, r.referral_code, r.patient_name, u.full_name as requester_name
                FROM approval_queue aq
                JOIN referrals r ON aq.referral_id = r.referral_id
                JOIN users u ON aq.requested_by = u.user_id
                WHERE aq.status = 'Pending'
                ORDER BY aq.requested_at DESC
            """)
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_my_patients(self, user_id: int) -> List[Dict]:
        """Get all patients currently under user's care (ownership)"""
        user = self.get_user_by_id(user_id)
        
        self.cursor.execute("""
            SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            LEFT JOIN users u2 ON r.assigned_to = u2.user_id
            WHERE r.ownership_department = ? AND r.status NOT IN ('Closed', 'Rejected')
            ORDER BY r.created_at DESC
        """, (user['department'],))
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_active_referrals(self, user_id: int = None, department: str = None) -> List[Dict]:
        """Get all active (non-closed) referrals"""
        if department:
            self.cursor.execute("""
                SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE (r.department = ? OR r.ownership_department = ? OR r.target_department = ?)
                AND r.status NOT IN ('Closed', 'Rejected')
                ORDER BY 
                    CASE r.priority 
                        WHEN 'Critical' THEN 1 
                        WHEN 'High' THEN 2 
                        WHEN 'Medium' THEN 3 
                        WHEN 'Low' THEN 4 
                    END,
                    r.created_at DESC
            """, (department, department, department))
        else:
            self.cursor.execute("""
                SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name
                FROM referrals r
                LEFT JOIN users u1 ON r.created_by = u1.user_id
                LEFT JOIN users u2 ON r.assigned_to = u2.user_id
                WHERE r.status NOT IN ('Closed', 'Rejected')
                ORDER BY 
                    CASE r.priority 
                        WHEN 'Critical' THEN 1 
                        WHEN 'High' THEN 2 
                        WHEN 'Medium' THEN 3 
                        WHEN 'Low' THEN 4 
                    END,
                    r.created_at DESC
            """)
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_diagnostics_queue(self, department: str) -> List[Dict]:
        """Get diagnostic requests for Radiology/Lab/Pathology"""
        self.cursor.execute("""
            SELECT r.*, u1.full_name as created_by_name
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            WHERE r.referral_type = 'Diagnostic Request' 
            AND r.target_department = ?
            AND r.status NOT IN ('Closed', 'Rejected')
            ORDER BY r.created_at DESC
        """, (department,))
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_referral_with_type(self, referral_id: int, referral_type: str, 
                                  source_dept: str, target_dept: str, user_id: int):
        """Update referral with type and department tracking"""
        # Set initial ownership
        if referral_type == 'Complete Transfer':
            ownership = source_dept  # Will transfer after acceptance
        elif referral_type == 'Joint Care':
            ownership = source_dept  # Shared ownership
        elif referral_type == 'Diagnostic Request':
            ownership = source_dept  # Ownership stays with requester
        elif referral_type == 'ICU/HDU Transfer':
            ownership = source_dept  # Will transfer after acceptance
        else:
            ownership = source_dept
        
        self.cursor.execute("""
            UPDATE referrals 
            SET referral_type = ?, 
                source_department = ?, 
                target_department = ?,
                ownership_department = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE referral_id = ?
        """, (referral_type, source_dept, target_dept, ownership, referral_id))
        self.conn.commit()
        
        # Add timeline event
        self.add_timeline_event(
            referral_id=referral_id,
            event_type='referral_created',
            event_description=f'{referral_type} from {source_dept} to {target_dept}',
            user_id=user_id,
            department=source_dept
        )
    
    # ==================== URGENCY LEVEL OPERATIONS ====================
    
    def update_urgency_sla_breach(self, referral_id: int, is_breached: bool = True):
        """Mark referral as SLA breached"""
        self.cursor.execute("""
            UPDATE referrals 
            SET urgency_sla_breach = ?
            WHERE referral_id = ?
        """, (1 if is_breached else 0, referral_id))
        self.conn.commit()
    
    def get_overdue_urgent_referrals(self, department: str = None) -> List[Dict]:
        """Get all referrals that have breached their urgency deadline"""
        query = """
            SELECT r.*, u1.full_name as created_by_name
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            WHERE r.status NOT IN ('Closed', 'Rejected')
            AND r.urgency_deadline IS NOT NULL
            AND datetime(r.urgency_deadline) < datetime('now')
            AND r.urgency_sla_breach = 0
        """
        
        if department:
            query += " AND (r.department = ? OR r.target_department = ?)"
            self.cursor.execute(query, (department, department))
        else:
            self.cursor.execute(query)
        
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_referrals_sorted_by_urgency(self, department: str = None, status: str = None) -> List[Dict]:
        """Get referrals sorted by urgency level (highest first) then created_at"""
        query = """
            SELECT r.*, u1.full_name as created_by_name, u2.full_name as assigned_to_name,
                   CASE r.urgency_level
                       WHEN 'Level 1' THEN 1
                       WHEN 'Level 2' THEN 2
                       WHEN 'Level 3' THEN 3
                       WHEN 'Level 4' THEN 4
                       WHEN 'Level 5' THEN 5
                       ELSE 6
                   END as urgency_priority
            FROM referrals r
            LEFT JOIN users u1 ON r.created_by = u1.user_id
            LEFT JOIN users u2 ON r.assigned_to = u2.user_id
            WHERE 1=1
        """
        
        params = []
        if department:
            query += " AND (r.department = ? OR r.target_department = ?)"
            params.extend([department, department])
        
        if status:
            query += " AND r.status = ?"
            params.append(status)
        
        query += " ORDER BY urgency_priority ASC, r.created_at DESC"
        
        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]


# Initialize global database instance
def get_db():
    """Get database instance"""
    db_path = os.getenv("DATABASE_PATH", "database/referral_system.db")
    return DatabaseHandler(db_path)
