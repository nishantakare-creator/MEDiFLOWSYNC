# New Features Implementation

## Overview
Three major features have been added to the Patient Referral Management System:

---

## 1. Patient Referral Delayed Reminder to HOD

### Description
Automatic notification system that alerts the Head of Department (HOD) when referrals remain pending for too long.

### Implementation Details
- **Threshold**: 24 hours (configurable)
- **Check Frequency**: Every 1 hour
- **Target**: Referrals with status 'Created' or 'Accepted'
- **Notification Recipient**: Department HOD

### Files Modified/Created
- `app/utils/db_handler.py` - Added `get_delayed_referrals()` and `notify_hod_delayed_referral()`
- `app/utils/scheduler.py` - NEW - Background scheduler for automated checks
- `app/main.py` - Initialize scheduler on app startup

### Usage
The scheduler runs automatically in the background. HODs receive notifications in their notification panel when referrals exceed the delay threshold.

### Notification Example
```
⚠️ DELAYED: Referral REF-CAR-20251105-001 for John Doe has been pending for 26.5 hours
```

---

## 2. PG Resident: Auto-Notification on Referral Status Changes

### Description
PG Residents who create referrals automatically receive notifications when the referral status changes.

### Trigger Events
1. **Accepted** - Referral is accepted by a doctor
2. **In Progress** - Work has started on the referral
3. **Actioned** - Primary action completed
4. **Closed** - Referral is fully completed
5. **Rejected** - Referral was rejected

### Implementation Details
- **Automatic**: No manual action required
- **Real-time**: Notifications sent immediately on status change
- **Visible**: Appears in notification panel with appropriate icons

### Files Modified
- `app/utils/db_handler.py` - Enhanced `update_referral_status()` method

### Notification Examples
```
✅ Your referral REF-CAR-20251105-001 for John Doe has been ACCEPTED
⏳ Your referral REF-NEU-20251105-002 is now IN PROGRESS
🎯 Your referral REF-ORT-20251105-003 has been ACTIONED
✔️ Your referral REF-CAR-20251105-004 has been COMPLETED/CLOSED
```

---

## 3. PG Resident: Option to Track Patient Referral History

### Description
Comprehensive patient history tracking to view all previous referrals for a patient.

### Features
- **Search Options**:
  - By Patient ID (e.g., PAT12345)
  - By Patient Name (partial matching supported)

- **Visual Timeline**:
  - Interactive Plotly chart showing referral journey
  - Color-coded by status
  - Hover for details

- **Summary Metrics**:
  - Total referrals
  - Completed count
  - Active referrals
  - Departments involved

- **Detailed History**:
  - All referral details
  - AI summaries
  - Clinical information
  - Timeline of actions

- **Export Capability**:
  - Download complete history as CSV
  - Filename includes patient identifier and date

### Implementation Details

### Files Created
- `app/pages/patient_history.py` - NEW - Complete patient history page

### Files Modified
- `app/utils/db_handler.py` - Added:
  - `get_patient_referral_history()` - Search by ID or name
  - `get_referral_timeline()` - Complete action timeline
- `app/main.py` - Added navigation link and route

### Access
Navigate to: **📋 Patient History** from the sidebar

### Usage Flow
1. Select search type (Patient ID or Name)
2. Enter search value
3. Click "🔍 Search"
4. View timeline and detailed history
5. Expand individual referrals for complete details
6. View complete timeline for each referral
7. Export data if needed

---

## 4. BONUS: Request Follow-up Feature

### Description
PG Residents can request follow-up on actioned or closed referrals.

### Implementation Details
- **Availability**: Shown when status is 'Actioned' or 'Closed'
- **User Role**: PG Residents only
- **Action**: 
  - Enter follow-up reason
  - Sends notification to assigned doctor
  - Adds comment to referral thread

### Files Modified
- `app/pages/referral_detail.py` - Added follow-up request section

### Usage
1. Open a referral in 'Actioned' or 'Closed' status
2. Scroll to "🔔 Request Follow-up" section
3. Enter reason for follow-up
4. Click "📨 Send Request"
5. Assigned doctor receives notification

---

## Technical Configuration

### Scheduler Settings
Location: `app/utils/scheduler.py`

```python
check_interval = 3600  # Check every 1 hour (in seconds)
delay_threshold = 24   # Alert after 24 hours (in hours)
```

To modify:
- Change `check_interval` for more/less frequent checks
- Change `delay_threshold` for earlier/later alerts

### Database Schema
No new tables required. Uses existing:
- `notifications` table for all alerts
- `audit_logs` for tracking
- `referrals` table (existing)

---

## Testing the Features

### 1. Test Delayed Reminder
```python
# Manually trigger check (for testing)
from app.utils.scheduler import get_scheduler
from app.utils import get_db

db = get_db()
scheduler = get_scheduler(db)
scheduler._check_delayed_referrals()
```

### 2. Test Auto-Notifications
1. Login as PG Resident (resident1 / resident123)
2. Create a referral
3. Login as Doctor (doctor1 / doctor123)
4. Accept the referral
5. Switch back to PG Resident
6. Check notification panel - should see acceptance notification

### 3. Test Patient History
1. Login as any user
2. Navigate to "📋 Patient History"
3. Search by Patient ID: "PAT001" or Name: "John"
4. View timeline and detailed history

### 4. Test Follow-up Request
1. Login as PG Resident
2. Open a referral in 'Actioned' or 'Closed' status
3. Enter follow-up reason
4. Send request
5. Login as assigned doctor - check notifications

---

## Benefits

### For HODs
- **Proactive Management**: Automatic alerts for delayed cases
- **Better Oversight**: No referrals fall through the cracks
- **Reduced Manual Tracking**: System monitors automatically

### For PG Residents
- **Stay Informed**: Real-time updates on referral progress
- **Better Patient Care**: Access complete patient history instantly
- **Improved Communication**: Easy follow-up requests
- **Reduced Anxiety**: Know status without asking

### For Doctors
- **Follow-up Awareness**: Get notified when follow-up needed
- **Complete Context**: View patient history before decisions
- **Better Continuity**: Track patient journey across visits

---

## Future Enhancements (Potential)

1. **Configurable Delays**: 
   - Different thresholds per department
   - Priority-based escalation

2. **Advanced Analytics**:
   - Average response times
   - Department performance metrics

3. **SMS/Email Integration**:
   - Send critical alerts via SMS
   - Daily digest emails

4. **Patient Portal**:
   - Patients can track their own referrals
   - Appointment scheduling integration

---

## Support

For issues or questions:
- Check notification panel for alerts
- Verify user role permissions
- Check console for scheduler logs
- Review audit logs for action history
