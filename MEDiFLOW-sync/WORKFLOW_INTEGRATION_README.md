# Referral Workflow Integration - Quick Start Guide

## Overview
This update implements a dynamic referral workflow engine with department-to-department routing, action tracking, follow-up management, and diagnostic report submission.

## New Features

### 1. **Referral Action Tracking**
- Accept & Proceed
- Seen & Await Consultant Decision  
- Decline (with mandatory reason)
- Auto-schedule follow-up when accepted (24-48 hrs configurable)

### 2. **Follow-Up Management**
- Automatic trigger after acceptance
- Notification to assigned PG when due
- Add outcome/intervention notes
- Option to close referral after follow-up
- Track multiple followups per referral

### 3. **Diagnostics Upload (Radiology/Lab/Pathology)**
- Upload reports (PDF/Image)
- Auto-attach to referral
- Update status to "Report Submitted"

### 4. **Visual Workflow Tracker**
- Color-coded status badges:
  - Created: Gray
  - Accepted: Green
  - Seen/Awaiting: Yellow
  - Declined: Red
  - Follow-Up: Blue
  - Closed: Black
- Timeline view with audit trail

### 5. **Role-Based Dashboards**
- Referring Doctor/PG: Pending tasks, follow-ups, closed cases
- Receiving Department: Incoming cases, accept/decline options
- Diagnostics: Upload & track reports
- HOD/Admin: Monitor workflow, delays, department counts

## Database Changes

### New Tables:
1. **referral_actions**: Tracks Accept/Decline/Seen actions
2. **followups**: Manages scheduled follow-ups with notes and outcomes
3. **documents**: Stores diagnostic reports and attachments

### Migration
Migrations run automatically on app startup. Existing data is preserved.

## API Endpoints (FastAPI)

Run FastAPI server separately or integrate with main app:

```bash
# Install FastAPI dependencies
pip install fastapi uvicorn python-multipart websockets

# Run API server
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

### Endpoints:
- `POST /api/referral/{referral_id}/action` - Record action (accept/decline/seen)
- `POST /api/referral/{referral_id}/followup` - Schedule follow-up
- `POST /api/referral/{referral_id}/upload_report` - Upload diagnostic report
- `WS /ws/notifications` - WebSocket for real-time updates

## Running the Application

### 1. Start Streamlit App
```bash
streamlit run app/main.py
```

### 2. (Optional) Start FastAPI Server
```bash
uvicorn app.api:app --reload --port 8000
```

## Usage Workflow

### For Receiving Department (Doctor/HOD):
1. View incoming referral on dashboard
2. Click referral to open detail page
3. Use action buttons:
   - **Accept & Proceed**: Accepts and auto-schedules 24hr follow-up
   - **Seen & Await**: Marks as seen, status → In Progress
   - **Decline**: Requires reason text, status → Rejected

### For PG Resident:
1. Monitor notifications for follow-up triggers
2. Open referral when follow-up is due
3. Add follow-up notes:
   - Outcome / Intervention Done
   - Next Steps
   - Option to close referral

### For Diagnostics Departments:
1. Open assigned referral
2. Scroll to "Upload Diagnostic Report" section
3. Upload PDF/Image report
4. Report auto-attaches to referral, status → Actioned

### For Admins/HODs:
1. View dashboard for department summary
2. Check delayed referrals (auto-notified after 24hrs)
3. Monitor workflow status across departments

## Configuration

### Scheduler Settings
Edit `app/utils/scheduler.py`:
- `check_interval`: How often to check (default: 3600s = 1hr)
- `delay_threshold`: Hours before HOD notification (default: 24)

### Follow-Up Timing
Default: 24 hours after acceptance.  
Customize in `app/pages/referral_detail.py` (line ~170):
```python
scheduled_at = (datetime.now() + timedelta(hours=24)).isoformat()
```

### Status Color Mapping
Defined in `app/pages/referral_detail.py` (`display_workflow_tracker` function):
```python
color_map = {
    'Created': '#808080',
    'Accepted': '#00c851',
    'Awaiting': '#ffbb33',
    'Declined': '#ff4444',
    # ...
}
```

## Testing Checklist

- [ ] Create referral via OCR upload
- [ ] Accept referral → verify follow-up scheduled
- [ ] Decline referral → check reason recorded
- [ ] Wait for follow-up trigger (or manually set past time in DB)
- [ ] Add follow-up note and close referral
- [ ] Upload diagnostic report from radiology user
- [ ] Check workflow badges update correctly
- [ ] Verify notifications sent to PG on status changes
- [ ] Test HOD delayed referral alerts (24+ hours pending)

## Troubleshooting

### Migrations not running
Run manually:
```bash
python app/utils/migrations.py
```

### Scheduler not starting
Check terminal for "✓ Referral scheduler started" message.
If missing, restart Streamlit.

### FastAPI import errors
```bash
pip install fastapi uvicorn python-multipart websockets
```

### File upload path issues
Create uploads directory:
```bash
mkdir -p uploads/reports
```

## File Structure
```
app/
├── main.py                   # Updated with migration call
├── api.py                    # NEW: FastAPI endpoints
├── utils/
│   ├── db_handler.py         # Updated with new methods
│   ├── scheduler.py          # Updated with followup checks
│   └── migrations.py         # NEW: Migration script
└── pages/
    └── referral_detail.py    # Updated UI with actions, followups, uploads
```

## Next Steps

1. **Real-time Updates**: Connect WebSocket client in Streamlit for live updates
2. **Email Notifications**: Integrate SMTP for follow-up/delay emails
3. **Analytics Dashboard**: Add workflow metrics and bottleneck analysis
4. **Mobile View**: Optimize UI for mobile responsiveness

## Support
For issues or questions, check:
- `PROJECT_DOCUMENTATION.md` for full system details
- Terminal logs for scheduler/migration messages
- Streamlit app logs for UI errors
