"""
Migration: Add 5-Level Urgency/Triage System
Adds urgency_level, urgency_deadline, and urgency_color to referrals table
"""

import sqlite3
import os
from datetime import datetime, timedelta


def run_urgency_migration(db_path: str = "database/referral_system.db"):
    """Add urgency fields to referrals table"""
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        print("\n🚀 Starting Urgency/Triage System Migration...")
        
        # Check if urgency_level column exists
        cursor.execute("PRAGMA table_info(referrals)")
        columns = [col[1] for col in cursor.fetchall()]
        
        migrations_applied = 0
        
        # Add urgency_level column
        if 'urgency_level' not in columns:
            print("  Adding urgency_level column...")
            cursor.execute('''
                ALTER TABLE referrals 
                ADD COLUMN urgency_level TEXT DEFAULT 'Level 5'
            ''')
            conn.commit()
            migrations_applied += 1
            print("  ✓ urgency_level column added")
        
        # Add urgency_deadline column
        if 'urgency_deadline' not in columns:
            print("  Adding urgency_deadline column...")
            cursor.execute('''
                ALTER TABLE referrals 
                ADD COLUMN urgency_deadline DATETIME
            ''')
            conn.commit()
            migrations_applied += 1
            print("  ✓ urgency_deadline column added")
        
        # Add urgency_color column
        if 'urgency_color' not in columns:
            print("  Adding urgency_color column...")
            cursor.execute('''
                ALTER TABLE referrals 
                ADD COLUMN urgency_color TEXT DEFAULT '#00c851'
            ''')
            conn.commit()
            migrations_applied += 1
            print("  ✓ urgency_color column added")
        
        # Add urgency_sla_breach column (tracks if deadline passed)
        if 'urgency_sla_breach' not in columns:
            print("  Adding urgency_sla_breach column...")
            cursor.execute('''
                ALTER TABLE referrals 
                ADD COLUMN urgency_sla_breach INTEGER DEFAULT 0
            ''')
            conn.commit()
            migrations_applied += 1
            print("  ✓ urgency_sla_breach column added")
        
        # Update existing referrals with default urgency level
        print("  Updating existing referrals with default urgency levels...")
        cursor.execute('''
            UPDATE referrals 
            SET urgency_level = CASE 
                WHEN priority = 'Critical' THEN 'Level 1'
                WHEN priority = 'High' THEN 'Level 2'
                WHEN priority = 'Medium' THEN 'Level 3'
                ELSE 'Level 4'
            END,
            urgency_color = CASE 
                WHEN priority = 'Critical' THEN '#ff0000'
                WHEN priority = 'High' THEN '#ff8800'
                WHEN priority = 'Medium' THEN '#ffbb33'
                ELSE '#007bff'
            END
            WHERE urgency_level IS NULL OR urgency_level = 'Level 5'
        ''')
        conn.commit()
        print("  ✓ Existing referrals updated")
        
        if migrations_applied > 0:
            print(f"\n✅ Urgency Migration Complete! {migrations_applied} changes applied")
        else:
            print("\n✅ Urgency system already up to date")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Migration error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    # Run migration when script is executed directly
    run_urgency_migration()
