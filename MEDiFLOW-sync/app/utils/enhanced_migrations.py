"""
Enhanced Database Migrations for Workflow System
Adds support for referral types, ownership tracking, and enhanced features
"""

import sqlite3
import os
from pathlib import Path


def get_db_path():
    """Get database path from environment or default"""
    db_path = os.getenv('DATABASE_PATH', 'database/referral_system.db')
    # Create directory if it doesn't exist
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return db_path


def run_enhanced_migrations():
    """
    Run enhanced database migrations for new workflow features
    """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Starting enhanced database migrations...")
    
    # Get existing tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = [row[0] for row in cursor.fetchall()]
    
    migrations_applied = []
    
    # ========================================
    # MIGRATION 1: Add referral_type column to referrals table
    # ========================================
    if 'referrals' in existing_tables:
        # Check if referral_type column exists
        cursor.execute("PRAGMA table_info(referrals)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'referral_type' not in columns:
            print("  → Adding referral_type column to referrals table...")
            cursor.execute("""
                ALTER TABLE referrals 
                ADD COLUMN referral_type TEXT DEFAULT 'Complete Transfer'
            """)
            migrations_applied.append("Added referral_type column")
        
        # Add ownership column
        if 'ownership_department' not in columns:
            print("  → Adding ownership_department column to referrals table...")
            cursor.execute("""
                ALTER TABLE referrals 
                ADD COLUMN ownership_department TEXT
            """)
            migrations_applied.append("Added ownership_department column")
        
        # Add source_department column
        if 'source_department' not in columns:
            print("  → Adding source_department column to referrals table...")
            cursor.execute("""
                ALTER TABLE referrals 
                ADD COLUMN source_department TEXT
            """)
            migrations_applied.append("Added source_department column")
        
        # Add target_department column
        if 'target_department' not in columns:
            print("  → Adding target_department column to referrals table...")
            cursor.execute("""
                ALTER TABLE referrals 
                ADD COLUMN target_department TEXT
            """)
            migrations_applied.append("Added target_department column")
        
        # Add shared_access column for Joint Care
        if 'shared_access_departments' not in columns:
            print("  → Adding shared_access_departments column to referrals table...")
            cursor.execute("""
                ALTER TABLE referrals 
                ADD COLUMN shared_access_departments TEXT
            """)
            migrations_applied.append("Added shared_access_departments column")
        
        # Add escalation tracking
        if 'escalation_level' not in columns:
            print("  → Adding escalation_level column to referrals table...")
            cursor.execute("""
                ALTER TABLE referrals 
                ADD COLUMN escalation_level TEXT DEFAULT 'Ward'
            """)
            migrations_applied.append("Added escalation_level column")
    
    # ========================================
    # MIGRATION 2: Enhanced referral_actions table
    # ========================================
    if 'referral_actions' not in existing_tables:
        print("  → Creating enhanced referral_actions table...")
        cursor.execute("""
            CREATE TABLE referral_actions (
                action_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                action_type TEXT NOT NULL,
                reason TEXT,
                user_id INTEGER NOT NULL,
                department TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        migrations_applied.append("Created referral_actions table")
    else:
        # Add department column if missing
        cursor.execute("PRAGMA table_info(referral_actions)")
        columns = [col[1] for col in cursor.fetchall()]
        if 'department' not in columns:
            print("  → Adding department column to referral_actions table...")
            cursor.execute("""
                ALTER TABLE referral_actions 
                ADD COLUMN department TEXT
            """)
            migrations_applied.append("Added department to referral_actions")
    
    # ========================================
    # MIGRATION 3: Enhanced followups table
    # ========================================
    if 'followups' not in existing_tables:
        print("  → Creating enhanced followups table...")
        cursor.execute("""
            CREATE TABLE followups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                notes TEXT,
                outcome TEXT,
                next_steps TEXT,
                coordination_required TEXT DEFAULT 'No',
                scheduled_at DATETIME,
                completed_at DATETIME,
                closed INTEGER DEFAULT 0,
                created_by INTEGER NOT NULL,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            )
        """)
        migrations_applied.append("Created enhanced followups table")
    else:
        # Add coordination_required column if missing
        cursor.execute("PRAGMA table_info(followups)")
        columns = [col[1] for col in cursor.fetchall()]
        if 'coordination_required' not in columns:
            print("  → Adding coordination_required column to followups table...")
            cursor.execute("""
                ALTER TABLE followups 
                ADD COLUMN coordination_required TEXT DEFAULT 'No'
            """)
            migrations_applied.append("Added coordination_required to followups")
    
    # ========================================
    # MIGRATION 4: Enhanced documents table
    # ========================================
    if 'documents' not in existing_tables:
        print("  → Creating enhanced documents table...")
        cursor.execute("""
            CREATE TABLE documents (
                doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                file_path TEXT NOT NULL,
                file_name TEXT NOT NULL,
                uploaded_by INTEGER NOT NULL,
                upload_department TEXT,
                type TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'Pending Review',
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (uploaded_by) REFERENCES users(user_id)
            )
        """)
        migrations_applied.append("Created enhanced documents table")
    else:
        # Add new columns if missing
        cursor.execute("PRAGMA table_info(documents)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'file_name' not in columns:
            print("  → Adding file_name column to documents table...")
            cursor.execute("""
                ALTER TABLE documents 
                ADD COLUMN file_name TEXT
            """)
            migrations_applied.append("Added file_name to documents")
        
        if 'upload_department' not in columns:
            print("  → Adding upload_department column to documents table...")
            cursor.execute("""
                ALTER TABLE documents 
                ADD COLUMN upload_department TEXT
            """)
            migrations_applied.append("Added upload_department to documents")
        
        if 'status' not in columns:
            print("  → Adding status column to documents table...")
            cursor.execute("""
                ALTER TABLE documents 
                ADD COLUMN status TEXT DEFAULT 'Pending Review'
            """)
            migrations_applied.append("Added status to documents")
    
    # ========================================
    # MIGRATION 5: Joint Care Sign-offs table
    # ========================================
    if 'joint_care_signoffs' not in existing_tables:
        print("  → Creating joint_care_signoffs table...")
        cursor.execute("""
            CREATE TABLE joint_care_signoffs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                department TEXT NOT NULL,
                signed_by INTEGER NOT NULL,
                signed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (signed_by) REFERENCES users(user_id)
            )
        """)
        migrations_applied.append("Created joint_care_signoffs table")
    
    # ========================================
    # MIGRATION 6: Department Colors Configuration table
    # ========================================
    if 'department_colors' not in existing_tables:
        print("  → Creating department_colors table...")
        cursor.execute("""
            CREATE TABLE department_colors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                department TEXT UNIQUE NOT NULL,
                color_hex TEXT NOT NULL,
                color_name TEXT NOT NULL
            )
        """)
        
        # Insert default color mappings
        default_colors = [
            ('Medicine', '#00c851', 'Green'),
            ('Surgery', '#ff4444', 'Red'),
            ('Pediatrics', '#007bff', 'Blue'),
            ('Orthopedics', '#ff8800', 'Orange'),
            ('ICU', '#9933ff', 'Purple'),
            ('HDU', '#9933ff', 'Purple'),
            ('Cardiology', '#00c851', 'Green'),
            ('Neurology', '#007bff', 'Blue'),
            ('Radiology', '#ffbb33', 'Yellow'),
            ('Laboratory', '#ffbb33', 'Yellow'),
            ('Pathology', '#ffbb33', 'Yellow'),
            ('Emergency', '#ff4444', 'Red'),
            ('Pulmonology', '#00c851', 'Green'),
            ('Gastroenterology', '#ff8800', 'Orange'),
            ('Nephrology', '#007bff', 'Blue'),
            ('Endocrinology', '#9933ff', 'Purple'),
            ('Oncology', '#ff4444', 'Red')
        ]
        
        cursor.executemany("""
            INSERT OR IGNORE INTO department_colors (department, color_hex, color_name)
            VALUES (?, ?, ?)
        """, default_colors)
        
        migrations_applied.append("Created department_colors table with defaults")
    
    # ========================================
    # MIGRATION 7: Approval Queue table (for HOD)
    # ========================================
    if 'approval_queue' not in existing_tables:
        print("  → Creating approval_queue table...")
        cursor.execute("""
            CREATE TABLE approval_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                approval_type TEXT NOT NULL,
                requested_by INTEGER NOT NULL,
                requested_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                approved_by INTEGER,
                approved_at DATETIME,
                status TEXT DEFAULT 'Pending',
                notes TEXT,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (requested_by) REFERENCES users(user_id),
                FOREIGN KEY (approved_by) REFERENCES users(user_id)
            )
        """)
        migrations_applied.append("Created approval_queue table")
    
    # ========================================
    # MIGRATION 8: Referral Timeline Events table
    # ========================================
    if 'timeline_events' not in existing_tables:
        print("  → Creating timeline_events table...")
        cursor.execute("""
            CREATE TABLE timeline_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referral_id INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                event_description TEXT NOT NULL,
                event_data TEXT,
                user_id INTEGER,
                department TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (referral_id) REFERENCES referrals(referral_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        migrations_applied.append("Created timeline_events table")
    
    # ========================================
    # MIGRATION 9: Add comments department tracking
    # ========================================
    if 'comments' in existing_tables:
        cursor.execute("PRAGMA table_info(comments)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'department' not in columns:
            print("  → Adding department column to comments table...")
            cursor.execute("""
                ALTER TABLE comments 
                ADD COLUMN department TEXT
            """)
            migrations_applied.append("Added department to comments")
    
    # Commit all changes
    conn.commit()
    
    # Print summary
    print(f"\n✓ Enhanced migrations completed successfully!")
    print(f"  Total migrations applied: {len(migrations_applied)}")
    for migration in migrations_applied:
        print(f"    - {migration}")
    
    conn.close()
    return True


if __name__ == "__main__":
    run_enhanced_migrations()
