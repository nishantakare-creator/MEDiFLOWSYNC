"""
Simple test harness for workflow features
Run with: python test_workflow.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.utils.db_handler import get_db
from datetime import datetime, timedelta

def test_workflow_integration():
    """Test new workflow features"""
    
    db = get_db()
    
    print("=" * 60)
    print("WORKFLOW INTEGRATION TEST")
    print("=" * 60)
    
    # Test 1: Create referral action
    print("\n[Test 1] Creating referral action...")
    try:
        # Assume referral_id 1 exists
        action_id = db.create_referral_action(1, 'accept', 1, reason=None)
        if action_id > 0:
            print(f"✓ Action created with ID: {action_id}")
        else:
            print("✗ Failed to create action")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 2: Schedule follow-up
    print("\n[Test 2] Scheduling follow-up...")
    try:
        scheduled_at = (datetime.now() + timedelta(hours=24)).isoformat()
        fu_id = db.create_followup(1, scheduled_at, 1, notes="Auto follow-up test")
        if fu_id > 0:
            print(f"✓ Follow-up created with ID: {fu_id}")
        else:
            print("✗ Failed to create follow-up")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 3: Get followups
    print("\n[Test 3] Retrieving follow-ups...")
    try:
        followups = db.get_followups_by_referral(1)
        print(f"✓ Found {len(followups)} follow-up(s)")
        for fu in followups[:3]:  # Show first 3
            print(f"  - ID: {fu['id']}, Scheduled: {fu['scheduled_at']}, Closed: {fu['closed']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 4: Add document
    print("\n[Test 4] Adding document...")
    try:
        doc_id = db.add_document(1, 'uploads/test_report.pdf', 1, doc_type='Lab Report')
        if doc_id > 0:
            print(f"✓ Document created with ID: {doc_id}")
        else:
            print("✗ Failed to create document")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 5: Get documents
    print("\n[Test 5] Retrieving documents...")
    try:
        docs = db.get_documents_by_referral(1)
        print(f"✓ Found {len(docs)} document(s)")
        for doc in docs[:3]:
            print(f"  - ID: {doc['doc_id']}, Type: {doc['type']}, Path: {doc['file_path']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 6: Get referral actions
    print("\n[Test 6] Retrieving referral actions...")
    try:
        actions = db.get_referral_actions(1)
        print(f"✓ Found {len(actions)} action(s)")
        for act in actions:
            print(f"  - Type: {act['action_type']}, User: {act['full_name']}, Time: {act['timestamp']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


def test_scheduler_logic():
    """Test scheduler follow-up detection"""
    print("\n[SCHEDULER TEST] Checking due follow-ups...")
    
    db = get_db()
    
    try:
        # Query followups due now
        rows = db.cursor.execute('''
            SELECT f.*, r.referral_code FROM followups f
            JOIN referrals r ON f.referral_id = r.referral_id
            WHERE f.closed = 0 AND DATETIME(f.scheduled_at) <= DATETIME('now')
        ''').fetchall()
        
        print(f"✓ Found {len(rows)} due follow-up(s)")
        for row in rows:
            print(f"  - Referral: {row['referral_code']}, Scheduled: {row['scheduled_at']}")
    except Exception as e:
        print(f"✗ Error: {e}")


if __name__ == "__main__":
    print("\n🧪 Running workflow integration tests...\n")
    
    test_workflow_integration()
    test_scheduler_logic()
    
    print("\n✅ All tests completed. Check output above for any failures.\n")
