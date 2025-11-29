# 🏥 Complete User Guide - AI-Powered Patient Referral Management System

## 📚 Table of Contents
1. [Getting Started](#getting-started)
2. [Login & User Roles](#login--user-roles)
3. [Dashboard Overview](#dashboard-overview)
4. [All Features Explained](#all-features-explained)
5. [Workflow Guide](#workflow-guide)
6. [Tips & Best Practices](#tips--best-practices)

---

## 🚀 Getting Started

### Step 1: Start the Application
```powershell
# Navigate to project folder
cd "c:\Users\ACER\Downloads\project\medical project\agentic_handoff"

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Start the application
streamlit run app/main.py
```

The app will open automatically in your browser at: **http://localhost:8501**

### Step 2: Login
Use one of these default accounts:

| Username | Password | Role | Department |
|----------|----------|------|------------|
| doctor1 | doctor123 | Doctor | Medicine |
| resident1 | resident123 | PG Resident | Surgery |
| nurse1 | nurse123 | Nursing Staff | Emergency |
| depthead1 | head123 | Dept Head | Medicine |

---

## 👥 Login & User Roles

### 🔹 Doctor
**Access to**:
- Dashboard with statistics
- Active Referrals (all non-closed cases)
- My Patients (cases you own)
- Upload Referral (create new cases)
- Patient History (search & view)
- Notifications
- Settings

**Capabilities**:
- Create referrals
- Accept/Decline referrals
- Add comments and notes
- Upload documents
- Schedule follow-ups
- Close cases

### 🔹 PG Resident (Postgraduate Resident)
**Same as Doctor** - Full access to clinical features

**Additional**:
- Often assigned as primary contact for cases
- Receives follow-up reminders
- Can coordinate with seniors

### 🔹 Nursing Staff
**Limited Access**:
- Dashboard (read-only statistics)
- Active Referrals (view only)
- My Patients (view assigned cases)
- Notifications
- Settings

**Capabilities**:
- View referral details
- Add nursing notes
- Check patient status
- Monitor priority cases

### 🔹 Department Head (HOD)
**Full Access + Administrative**:
- All Doctor features
- Analytics Dashboard
- Approval Queue
- Department performance metrics
- Delayed referral alerts

**Special Powers**:
- Approve critical decisions
- Override referral status
- View department-wide statistics
- Receive escalation notifications

---

## 📊 Dashboard Overview

### Main Statistics Cards
1. **Total Referrals** - All cases in the system
2. **Pending Action** - Cases waiting for response
3. **My Patients** - Cases assigned to you
4. **Critical Cases** - High-priority urgent referrals

### Priority Distribution Chart
Visual breakdown of cases by priority:
- 🔴 Critical
- 🟠 High
- 🟡 Medium
- 🟢 Low

### Recent Referrals Table
Shows last 10 referrals with:
- Reference Code (e.g., MED-2025-001)
- Patient Name
- Department
- Priority Badge
- Status Indicator
- Quick Action Buttons

---

## 🎯 All Features Explained

### 1️⃣ **Upload Referral** 📤

#### Two Upload Methods:

#### A. 🤖 AI-Powered Upload (Recommended)
**Use when**: You have scanned documents, handwritten notes, or patient forms

**How it works**:
1. Click **"Upload Referral"** in sidebar
2. Select **"AI-Powered Upload"** tab
3. Upload images (JPG/PNG) or PDFs
4. Click **"Process with AI"**

**What happens**:
- 📝 **OCR Extraction**: Tesseract reads text from images (even handwriting!)
- 🤖 **AI Analysis**: OpenAI GPT analyzes the case
- 🏥 **Auto-Detection**: Suggests appropriate department
- ⚠️ **Priority Assessment**: Determines urgency level
- 📋 **Case Summary**: Creates structured summary

**You'll see**:
- Extracted patient information
- AI-generated summary
- Suggested department & priority
- Confidence score with reasoning

5. Review and edit the extracted information
6. Confirm and submit

**Benefits**:
- Saves 5-10 minutes per referral
- Reduces data entry errors
- Consistent formatting
- Smart department routing

#### B. ✍️ Manual Entry
**Use when**: You're entering information directly

**Steps**:
1. Select **"Manual Entry"** tab
2. Fill out the form:

**🏥 Source Information** (NEW Feature!)
- **Source Department**: Where patient is currently located
- **Referral Type**: *Filtered based on source department*
  - **Emergency** can create: Complete Transfer, Diagnostic Request
  - **Other Depts** can create: Joint Care, Diagnostic Request, ICU Transfer

**Referral Types Explained**:

| Type | When to Use | What Happens |
|------|-------------|--------------|
| **Complete Transfer** 🔄 | Emergency → Other Dept | Ownership fully transfers after acceptance |
| **Joint Care** 🤝 | Between Clinical Depts | Both departments share patient management |
| **Diagnostic Request** 🔬 | Any → Radiology/Lab | Request tests, ownership stays with requester |
| **ICU/HDU Transfer** 🚨 | Any → ICU/HDU | Escalate critically ill patient to intensive care |

**👤 Patient Information**:
- Name, Age, Gender
- Patient ID
- Contact Number

**🎯 Referral Target**:
- Target Department (filtered by type)
- Priority (Low/Medium/High/Critical)
- Vitals (BP, HR, Temp)

**📋 Clinical Details**:
- Chief Complaint (main reason)
- Symptoms
- Diagnosis/Impression
- Assign to specific doctor (optional)

3. Click **"Submit Referral"**

**Result**: 
- Referral created with unique code (e.g., SUR-2025-042)
- Notifications sent to target department
- Timeline event logged

---

### 2️⃣ **Active Referrals** 📋

**Purpose**: View all ongoing referrals that need attention

**Features**:
- **Statistics Bar**: Total Active, Critical Count, Pending Action, In Progress
- **Multi-Filter System**:
  - Status: Created, Accepted, In Progress, Actioned
  - Priority: Critical, High, Medium, Low
  - Type: Complete Transfer, Joint Care, etc.

**Referral Cards Show**:
- Patient Name & ID
- Status Badge (color-coded)
- Source → Target Departments
- Priority Indicator
- Age, Gender
- Created Date
- Quick "View" button

**Color-Coded Status**:
- ⚪ Gray - Created (new)
- 🔵 Blue - Sent/Referred
- 🟢 Green - Accepted
- 🟡 Yellow - In Progress
- 🔴 Red - Declined
- 🟣 Purple - Follow-Up Scheduled
- ⚫ Black - Closed

**How to Use**:
1. Apply filters to find specific cases
2. Click any card to expand details
3. Click "View" to go to detailed page
4. Use search to find patient by name

---

### 3️⃣ **My Patients** 👥

**Purpose**: Manage patients under your department's ownership

**What You See**:
- **Statistics**: Total Patients, Critical Count, Joint Care Count, Transfers
- **Search Bar**: Find by name or patient ID
- **Sort Options**: Most Recent, Priority, Patient Name

**Patient Cards Include**:
- Full patient details
- Referral type badge
- Status and priority
- Escalation level (if ICU/HDU)
- Timeline summary (last 3 events)
- **Quick Actions**:
  - 👁️ View Details
  - 🔄 Update Status
  - 📝 Add Note
  - ⬇️ De-escalate (for ICU/HDU patients)

**Joint Care Indicator**:
- Shows when multiple departments share patient
- Both departments see patient in their "My Patients"

**How to Use**:
1. Review your active patient list
2. Click cards to see timeline
3. Use quick actions for common tasks
4. De-escalate ICU patients when stable

---

### 4️⃣ **Patient History** 📚

**Purpose**: Search and view all referrals in the system

**Search Options**:
- Patient Name
- Referral Code (e.g., MED-2025-001)
- Department
- Status

**View Options**:
- Table view with all referrals
- Detailed view for specific case
- Filter by date range
- Export to Excel/CSV

**Information Shown**:
- Complete referral history
- All actions taken
- Comments and notes
- Documents attached
- Timeline of events

---

### 5️⃣ **Referral Detail Page** 🔍

**Accessed by**: Clicking any referral from Dashboard, Active Referrals, or My Patients

**What You'll See**:

#### Top Section: Patient Info Card
- Patient Name, Age, Gender, ID
- Contact Number
- Referral Code & Status Badge
- Priority Indicator
- Created Date & Time

#### Workflow Timeline (Visual Arrow Flow)
Shows the referral journey:
```
🏥 Referring Dept → 📤 Referred Dept → 📋 Action Taken → 🔔 Follow-Up → ✅ Closed
```
- Active stages highlighted in color
- Department names shown
- Current stage emphasized

#### Clinical Information
- **Chief Complaint**: Why patient referred
- **Symptoms**: List of symptoms
- **Diagnosis**: Working diagnosis
- **Vitals**: BP, HR, Temperature, etc.
- **AI Summary**: (if AI-powered upload used)

#### 3-Button Action System
Depending on status, you'll see:

**If Status = "Created" or "Sent":**
- **✅ Accept & Proceed**: Accept referral, schedule 24-hour follow-up
- **👀 Seen & Await Consultant**: Mark as seen, await senior decision
- **❌ Decline**: Reject referral (must provide reason)

**If Status = "Accepted" or "In Progress":**
- **📝 Mark as Actioned**: Indicate initial management completed
- **✅ Close Case**: Finalize and close the referral

**Special Actions**:
- **Joint Care Sign-Off**: For joint care cases, both departments must sign off
- **Escalate/De-escalate**: For ICU/HDU transfers

#### Comments Section
- **Add Comment**: Post updates or notes
- **Department Color-Coded**: Each department has unique color
  - 🟢 Green = Medicine
  - 🔴 Red = Surgery
  - 🔵 Blue = Pediatrics
  - 🟠 Orange = Orthopedics
  - 🟣 Purple = ICU/HDU
- **Timestamp & Author**: Shows who commented when
- **Thread View**: All comments in chronological order

#### Documents & Attachments
- **Upload Files**: PDF, images, lab reports
- **View Uploaded Docs**: Download or preview
- **File Metadata**: Upload date, uploaded by, file size

#### Follow-ups Section
- **Schedule Follow-up**: Set date & time for next check
- **View Pending Follow-ups**: List of scheduled checks
- **Add Follow-up Notes**: Document follow-up findings
- **Mark Complete**: Close follow-up task

#### Audit Trail
- Every action logged with timestamp
- User who performed action
- Details of what changed
- Immutable record for compliance

---

### 6️⃣ **Notifications** 🔔 (NEW!)

**Purpose**: Stay informed about referral updates and reminders

**Notification Types**:

#### 🆕 New Referral
- Triggered when: Referral sent to your department
- Message: "New Complete Transfer: MED-2025-042 - John Doe"

#### ⚠️ Unanswered Reminder (NEW!)
- Triggered when: Referral not answered for 2+ hours
- Message: "REMINDER: Unanswered Joint Care 🟡 Ref: SUR-2025-015 | Patient: Jane Smith | From: Medicine → Surgery | ⏰ Waiting: 3 hours | Please review urgently!"
- Frequency: Every 2 hours
- Recipients: All doctors in target department

#### 🚨 HOD Escalation (NEW!)
- Triggered when: Critical/High priority unanswered for 4+ hours
- Message: "ESCALATION: Critical Priority Referral Unanswered! Ref: ICU-2025-008 | ⏰ Waiting: 5 hours | Immediate attention required!"
- Recipients: Department Head

#### 📅 Follow-Up Due
- Triggered when: Scheduled follow-up time reached
- Message: "Follow-up due for MED-2025-042 (Patient: John Doe). Please add follow-up note."

#### 🔄 Status Update
- Triggered when: Referral status changes
- Message: "Referral SUR-2025-015 has been Accepted by Dr. Smith"

#### 💬 New Comment
- Triggered when: Someone adds comment to your referral
- Message: "New comment on MED-2025-042 by Dr. Johnson"

**How to Use**:
1. Click **"Notifications"** in sidebar
2. View list of all notifications
3. Unread notifications highlighted
4. Click notification to jump to referral
5. Mark individual or all as read

**Notification Panel (Sidebar)**:
- Shows unread count badge
- Last 3 recent notifications
- Quick link to full notifications page

---

### 7️⃣ **Analytics** 📈 (HOD Only)

**Purpose**: Department-level insights and performance metrics

**Metrics Shown**:
- **Average Response Time**: Time from creation to first action
- **Pending Referrals**: Currently awaiting action
- **Completed This Month**: Cases closed in current month
- **Critical Cases**: Active high-priority referrals

**Delay Detection**:
- Identifies referrals waiting 24+ hours
- Shows patient name, referral code, hours waiting
- Department involved

**Charts & Graphs**:
- Referral volume over time
- Department distribution
- Priority breakdown
- Status distribution

**Export Options**:
- Download as CSV
- Generate PDF report
- Email to stakeholders

---

### 8️⃣ **Approvals** ✅ (HOD Only)

**Purpose**: Review and approve critical decisions

**What Requires Approval**:
- High-cost procedures
- Inter-facility transfers
- Complex multi-specialty cases
- Administrative exceptions

**Approval Queue**:
- List of pending requests
- Requestor name
- Request type
- Justification/Notes
- Action buttons: Approve/Reject

**Workflow**:
1. HOD reviews request details
2. Checks clinical justification
3. Approves or rejects with notes
4. Requestor receives notification

---

### 9️⃣ **Diagnostics Queue** 🔬 (Radiology/Lab/Path Only)

**Purpose**: Manage diagnostic requests from clinical departments

**For**: Radiology, Laboratory, Pathology staff

**Features**:
- **Filter by Status**: Pending, In Progress, Completed
- **Request Details**: What test/imaging requested, clinical indication
- **Patient Info**: Demographics and relevant history
- **Upload Results**: Attach reports, images, findings
- **Notify Requester**: Send notification when complete

**Workflow**:
1. View incoming diagnostic requests
2. Prioritize based on urgency
3. Perform test/procedure
4. Upload results/report
5. Mark as completed
6. Requesting department receives notification

---

### 🔟 **Settings** ⚙️

**Purpose**: Manage your account and preferences

**Options**:
- **Profile Information**: Update name, contact, email
- **Change Password**: Security settings
- **Notification Preferences**: Choose what alerts to receive
- **Display Settings**: Theme, language (if available)
- **Department Assignment**: View your assigned department

---

## 🔄 Workflow Guide

### Scenario 1: Emergency Complete Transfer

**Step-by-Step**:

1. **Emergency PG Resident** creates referral:
   - Go to Upload Referral
   - Source: Emergency
   - Type: Complete Transfer
   - Target: Surgery
   - Priority: High
   - Enter patient details & chief complaint
   - Submit

2. **Surgery Resident** receives notification:
   - Checks Active Referrals or Dashboard
   - Opens referral detail page
   - Reviews patient information
   - Clicks **"Accept & Proceed"**

3. **Automatic Actions**:
   - Status changes to "Accepted"
   - Ownership transfers to Surgery
   - 24-hour follow-up scheduled
   - Emergency team notified of acceptance
   - Patient appears in Surgery's "My Patients"

4. **Surgery Team** provides care:
   - Adds comments with management plan
   - Uploads lab results, imaging
   - Updates status to "Actioned" after initial management

5. **Follow-up**:
   - After 24h, Surgery receives follow-up reminder
   - Resident adds follow-up note
   - Marks follow-up complete

6. **Closure**:
   - When patient stable and care complete
   - Senior clicks "Close Case"
   - Status changes to "Closed"
   - Audit trail preserved

---

### Scenario 2: Joint Care Between Departments

**Step-by-Step**:

1. **Medicine Doctor** creates referral:
   - Source: Medicine
   - Type: Joint Care / Co-Management
   - Target: Cardiology
   - Priority: Medium
   - Reason: "Diabetic patient with new-onset chest pain"
   - Submit

2. **Cardiology Receives**:
   - Gets notification
   - Accepts joint care
   - Both Medicine and Cardiology see patient in "My Patients"

3. **Shared Management**:
   - **Medicine** manages diabetes, fluids
   - **Cardiology** manages cardiac workup
   - Both teams add comments (color-coded)
   - Both upload relevant documents

4. **Communication**:
   - Comments section shows thread
   - Green comments = Medicine input
   - Red comments = Cardiology input
   - Clear ownership of each decision

5. **Sign-off Requirement**:
   - Before closing, both departments must sign off
   - Medicine signs off: "Diabetes controlled"
   - Cardiology signs off: "Cardiac etiology ruled out"
   - System checks both sign-offs present

6. **Closure**:
   - Only after both sign-offs can case be closed
   - Final summary generated
   - Both departments notified

---

### Scenario 3: ICU Escalation

**Step-by-Step**:

1. **Medicine Resident** notices deterioration:
   - Patient in ward becoming unstable
   - Creates referral
   - Source: Medicine
   - Type: ICU / HDU Transfer
   - Target: ICU
   - Priority: Critical
   - Vitals: "BP 80/40, HR 130, SpO2 85%"
   - Submit

2. **ICU Receives** (FAST!):
   - Critical priority = Immediate notification
   - ICU Senior reviews
   - Accepts immediately

3. **Transfer Process**:
   - Ownership transfers to ICU
   - Escalation level set to "ICU"
   - Medicine team can still view (shared access)
   - ICU manages acute phase

4. **De-escalation**:
   - Patient stabilizes after 48 hours
   - ICU can click "De-escalate" button
   - Escalation level changes to "Ward"
   - Can transfer back to Medicine or continue ICU care

5. **Follow-up**:
   - ICU adds daily progress notes
   - Documents ventilation, medications
   - Updates Medicine team via comments

6. **Closure**:
   - Patient discharged from ICU to ward or home
   - Case closed with summary
   - Timeline shows complete journey

---

### Scenario 4: Diagnostic Request

**Step-by-Step**:

1. **Surgery Resident** needs imaging:
   - Source: Surgery
   - Type: Diagnostic Request
   - Target: Radiology
   - Priority: Medium
   - Clinical indication: "R/O appendicitis"
   - Submit

2. **Radiology Technician** receives:
   - Views in Diagnostics Queue
   - Schedules CT scan
   - Updates status to "In Progress"

3. **Scan Performed**:
   - Patient undergoes CT scan
   - Radiologist reviews images

4. **Report Upload**:
   - Radiologist uploads report (PDF)
   - Adds comment: "Findings: Acute appendicitis confirmed"
   - Marks as "Actioned"

5. **Surgery Notified**:
   - Receives notification: "Radiology results available"
   - Opens referral
   - Downloads report
   - Proceeds with surgery planning

6. **Closure**:
   - Surgery closes diagnostic request
   - Original referral remains active until surgery complete

---

## 💡 Tips & Best Practices

### For All Users:

1. **Check Notifications Regularly**
   - At least every 2-3 hours during shifts
   - Critical cases generate immediate alerts

2. **Use Proper Priority Levels**
   - Critical = Life-threatening, needs immediate attention
   - High = Urgent, within 1-2 hours
   - Medium = Important, same day
   - Low = Routine, can wait 24-48h

3. **Add Comments Frequently**
   - Document all important discussions
   - Update progress regularly
   - Helps with handoffs between shifts

4. **Upload Documents**
   - Attach lab results, imaging reports
   - Upload consent forms if needed
   - Helps other teams make decisions

5. **Follow Naming Conventions**
   - Use patient ID consistently
   - Clear, concise comments
   - Professional language

### For Emergency Department:

1. **Use Complete Transfer for Admissions**
   - Emergency stabilizes, other dept admits
   - Clear handoff of responsibility

2. **Set Accurate Priority**
   - Critical cases trigger faster responses
   - Don't overuse Critical priority

3. **Include Vitals & Interventions**
   - What was done in Emergency
   - Current vital signs
   - Medications given

### For Clinical Departments:

1. **Respond Quickly**
   - 2-hour reminder system active
   - HOD notified at 4 hours for critical cases

2. **Use Joint Care When Appropriate**
   - Complex patients needing multiple specialties
   - Better than multiple separate referrals

3. **Document Follow-ups**
   - Use follow-up feature for scheduled checks
   - System will remind you

### For Department Heads:

1. **Monitor Analytics Weekly**
   - Check average response times
   - Identify bottlenecks
   - Address delayed referrals

2. **Review Approval Queue Daily**
   - Don't let requests pile up
   - Provide clear approval/rejection notes

3. **Address Escalations Promptly**
   - HOD escalations mean serious delays
   - Investigate root cause
   - Provide feedback to team

### For Nursing Staff:

1. **Keep Doctors Informed**
   - Add nursing notes to referrals
   - Update vitals in comments
   - Flag concerning changes

2. **Monitor Patient Location**
   - Check "My Patients" for your ward
   - Ensure patients are where system says

3. **Assist with Follow-ups**
   - Remind doctors of due follow-ups
   - Help coordinate care

---

## 🎓 Advanced Features

### Timeline Events
Every action creates timeline event:
- Referral created
- Status changed
- Comment added
- Document uploaded
- Follow-up scheduled
- Sign-off recorded
- Case closed

**Use**: Audit trail, compliance, quality review

### Department Colors
Comments color-coded by department:
- Instant visual identification
- Easier to track multi-department discussions
- Improves communication clarity

### Shared Access (Joint Care)
- Multiple departments see same patient
- Coordinated care without duplicates
- Both teams have full access

### Escalation Levels
- Ward → ICU → HDU tracking
- De-escalation when stable
- Clear patient acuity indicator

### Auto-Reminders
- Background system checks hourly
- No missed referrals
- Graduated escalation (doctors → HOD)

---

## 🆘 Troubleshooting

### "I can't see my referral"
- Check which page you're on
- Use Patient History to search
- Verify filters in Active Referrals
- May be closed (check status)

### "Notification not received"
- Check Notifications page directly
- Refresh browser
- Verify you're assigned to that department
- Check spam prevention (2-hour minimum)

### "Can't accept referral"
- Verify referral status (must be Created/Sent)
- Check if already accepted by colleague
- Ensure you're in target department
- Refresh page

### "Upload failed"
- Check file size (max 10MB usually)
- Supported formats: JPG, PNG, PDF
- Try smaller file or compress
- Check internet connection

### "AI not working"
- Verify OpenAI API key configured
- Check API usage limits
- Use Manual Entry as backup
- Contact admin for API issues

---

## 📞 Support & Help

### Getting Help:
1. Check this user guide first
2. Review FAQ in NEW_FEATURES_ADDED.md
3. Contact IT support for technical issues
4. Contact HOD for workflow questions

### Reporting Issues:
- Document what happened
- Include referral code if relevant
- Screenshot helpful
- Note time of occurrence

### Feature Requests:
- Discuss with Department Head
- Submit through proper channels
- Include use case and benefits

---

## 🎯 Quick Reference Card

### Common Tasks:

| Task | Steps |
|------|-------|
| Create Referral | Upload Referral → Choose method → Fill form → Submit |
| Accept Referral | Active Referrals → Open referral → Accept & Proceed |
| Add Comment | Open referral → Comments section → Type → Post |
| Upload Document | Open referral → Documents → Upload Files |
| Schedule Follow-up | Open referral → Follow-ups → Add Follow-up |
| Check Notifications | Click Notifications in sidebar |
| Search Patient | Patient History → Enter name/code → Search |
| Close Case | Open referral → Close Case button → Confirm |

### Keyboard Shortcuts:
- `Ctrl + R` - Refresh page
- `Ctrl + F` - Find on page
- `Esc` - Close modals

---

## 🎉 You're Ready!

You now have complete knowledge of all features. Start using the system:

1. **Login** with your credentials
2. **Explore Dashboard** to see overview
3. **Try creating** a test referral
4. **Practice accepting** referrals
5. **Add comments** to get comfortable
6. **Check notifications** regularly

**Remember**: 
- The system is designed to help you, not hinder
- Don't hesitate to explore features
- All actions are logged for safety
- You can't break anything by clicking around!

---

**Version**: 2.1  
**Last Updated**: November 17, 2025  
**For Questions**: Contact your Department Head or IT Support

**Happy Referral Managing! 🏥**
