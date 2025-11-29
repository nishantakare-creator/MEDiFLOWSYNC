"""
Database migration helper to ensure new workflow tables are created
Run this on startup to ensure backward compatibility
"""

import sqlite3
import os


def run_migrations(db_path: str = "database/referral_system.db"):
    """Apply database migrations if tables are missing"""
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if referral_actions table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='referral_actions'")
        if not cursor.fetchone():
            print("Creating referral_actions table...")
            cursor.execute('''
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
            conn.commit()
            print("✓ referral_actions table created")
        
        # Check if followups table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='followups'")
        if not cursor.fetchone():
            print("Creating followups table...")
            cursor.execute('''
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
            conn.commit()
            print("✓ followups table created")
        
        # Check if documents table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='documents'")
        if not cursor.fetchone():
            print("Creating documents table...")
            cursor.execute('''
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
            conn.commit()
            print("✓ documents table created")
        
        # Run urgency system migration
        from app.utils.urgency_migration import run_urgency_migration
        run_urgency_migration(db_path)
        
        print("✓ All migrations completed successfully")
        
    except Exception as e:
        print(f"Migration error: {e}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    # Run migrations when script is executed directly
    run_migrations()
