# ✅ New Features Added - Referral Type Rules & Auto-Reminders

## 📋 Overview
Two critical features have been implemented to improve referral workflow efficiency and compliance:

1. **Referral Type Source Restrictions** - Rules-based referral type filtering
2. **Auto-Reminder Notifications** - Escalation system for unanswered referrals

---

## 🔹 Feature 1: Referral Type Source Restrictions

### Business Rules Implemented

#### Rule 1: Complete Transfers (Emergency → Other Departments)
- **Source**: Emergency Department ONLY
- **Target**: Any clinical department (Medicine, Surgery, Cardiology, etc.)
- **Behavior**: Full ownership transfers to receiving department after acceptance
- **Use Case**: Emergency stabilizes patient, then transfers to appropriate specialty

#### Rule 2: Joint Care (Non-Emergency Departments)
- **Source**: Any department EXCEPT Emergency
- **Target**: Any other department (excludes source department)
- **Behavior**: Shared responsibility between both departments
- **Use Case**: Complex cases requiring multi-specialty management (e.g., Cardiology + Nephrology)

#### Rule 3: ICU/HDU Transfer (Within Clinical Area)
- **Source**: Any department (Emergency, ICU, HDU, or clinical departments)
- **Target**: ICU or HDU only
- **Behavior**: Escalation of care for critically ill patients
- **Use Case**: Patient deteriorates and needs intensive monitoring

#### Rule 4: Diagnostic Requests (Universal)
- **Source**: ANY department
- **Target**: Radiology, Laboratory, or Pathology
- **Behavior**: Request stays with requesting department
- **Use Case**: Need imaging, lab tests, or pathology analysis

### Implementation Details

**File Modified**: `app/pages/upload_referral.py`

#### Changes Made:
1. **Source Department Selection First**: User must select source department before referral type
2. **Dynamic Type Filtering**: Available referral types filtered based on source department
3. **Visual Guidance**: Context-specific help text and captions
4. **Validation**: Prevents invalid combinations (e.g., Emergency can't create Joint Care)

#### UI Flow:
```
Step 1: Select Source Department (Current Patient Location)
   ↓
Step 2: See filtered Referral Types based on source
   - Emergency → Complete Transfer, Diagnostic Request
   - ICU/HDU → Joint Care, Diagnostic, ICU Transfer
   - Other Depts → Joint Care, Diagnostic, ICU Transfer
   ↓
Step 3: Select Target Department (filtered by type)
   - Complete Transfer → Clinical departments only
   - Joint Care → Exclude source department
   - ICU Transfer → ICU or HDU only
   - Diagnostic → Radiology, Lab, Pathology only
```

### Examples

**Example 1: Emergency Transfer**
- Source: `Emergency`
- Available Types: `Complete Transfer`, `Diagnostic Request`
- Target (if Complete Transfer): `Medicine, Surgery, Cardiology, etc.`
- Caption: "🚑 Transferring from Emergency to Surgery"

**Example 2: Joint Care**
- Source: `Cardiology`
- Available Types: `Joint Care`, `Diagnostic Request`, `ICU Transfer`
- Target (if Joint Care): `All departments except Cardiology`
- Caption: "🤝 Joint management between Cardiology and Nephrology"

**Example 3: ICU Escalation**
- Source: `Medicine`
- Available Types: `Joint Care`, `Diagnostic Request`, `ICU Transfer`
- Target (if ICU Transfer): `ICU` or `HDU`
- Caption: "🏥 Escalating care from Medicine to intensive unit"

---

## 🔹 Feature 2: Auto-Reminder Notifications & Escalation

### Notification System

#### Automatic Reminder Schedule

**Level 1: Initial Reminder (2 hours)**
- **Trigger**: Referral status = `Created` or `Sent` for 2+ hours
- **Recipients**: All Doctors in target department
- **Frequency**: Every 2 hours (no spam - checks last reminder timestamp)
- **Message Format**:
  ```
  ⚠️ REMINDER: Unanswered [Type] [Priority Emoji]
  Ref: [Code] | Patient: [Name]
  From: [Source] → To: [Target]
  ⏰ Waiting: [Hours] hours | Please review urgently!
  ```

**Level 2: HOD Escalation (4 hours for Critical/High)**
- **Trigger**: Critical or High priority referral unanswered for 4+ hours
- **Recipients**: Department Head of target department
- **Message Format**:
  ```
  🚨 ESCALATION: [Priority] Priority Referral Unanswered!
  Ref: [Code] | Patient: [Name]
  From: [Source] → To: [Target]
  ⏰ Waiting: [Hours] hours | Immediate attention required!
  ```

### Implementation Details

**File Modified**: `app/utils/scheduler.py`

#### New Components:

1. **Threshold Configuration**:
   ```python
   self.unanswered_threshold = 2  # Send reminder after 2 hours
   ```

2. **New Method**: `_check_unanswered_referrals()`
   - Runs every hour (background thread)
   - Queries all unanswered referrals (Created/Sent status)
   - Calculates waiting time
   - Sends graduated notifications

3. **Spam Prevention**:
   - Checks last reminder timestamp
   - Only sends if 2+ hours since last reminder
   - Prevents notification flooding

4. **Priority Indicators**:
   - 🔴 Critical
   - 🟡 High
   - 🟢 Medium/Low

### Notification Types

| Type | Trigger | Recipients | Frequency |
|------|---------|------------|-----------|
| `UNANSWERED_REMINDER` | 2+ hours waiting | Target dept doctors | Every 2 hours |
| `HOD_ESCALATION` | 4+ hours (Critical/High) | Department Head | Once at 4h mark |
| `DELAYED_REFERRAL` | 24+ hours waiting | Department Head | Once per 24h |

### Example Scenarios

#### Scenario 1: Routine Referral
- T+0h: Referral created (Medicine → Surgery)
- T+2h: ⚠️ Reminder sent to Surgery doctors
- T+3h: Doctor accepts referral → Notifications stop

#### Scenario 2: Critical Referral Delayed
- T+0h: **Critical** referral created (Emergency → ICU)
- T+2h: ⚠️ Reminder sent to ICU doctors
- T+4h: 🚨 **Escalation** to ICU Department Head
- T+4h: ⚠️ Another reminder to ICU doctors
- T+5h: ICU doctor accepts → Notifications stop

#### Scenario 3: Extended Delay
- T+0h: Referral created
- T+2h, T+4h, T+6h...: Reminders every 2 hours
- T+24h: HOD receives delayed referral notification
- T+48h: Another HOD notification (existing feature)

---

## 🔧 Configuration Options

### Adjustable Parameters (in `scheduler.py`)

```python
# Change reminder frequency (default: 2 hours)
self.unanswered_threshold = 2

# Change HOD escalation time (critical/high priority)
# Currently hardcoded at 4 hours in _check_unanswered_referrals()

# Change scheduler check interval (default: 1 hour)
self.check_interval = 3600  # seconds
```

### To Disable Auto-Reminders
Comment out this line in `scheduler.py`:
```python
# self._check_unanswered_referrals()  # Disabled
```

---

## 📊 Database Tables Used

### Notifications Table
- `notification_type`: `'UNANSWERED_REMINDER'` or `'HOD_ESCALATION'`
- `referral_id`: Link to referral
- `user_id`: Recipient
- `message`: Full notification text
- `created_at`: Timestamp for spam prevention

### Referrals Table Columns Used
- `status`: Filter for Created/Sent
- `created_at`: Calculate waiting time
- `priority`: Determine escalation rules
- `source_department`, `target_department`: Display in notifications
- `referral_type`: Include in reminder message

---

## ✅ Testing Checklist

### Test 1: Referral Type Restrictions
- [ ] Emergency dept can ONLY create Complete Transfer or Diagnostic
- [ ] Non-Emergency depts can create Joint Care, Diagnostic, ICU Transfer
- [ ] Joint Care excludes source department from target list
- [ ] ICU Transfer only shows ICU/HDU as target
- [ ] Complete Transfer shows all clinical depts (no Emergency in target)

### Test 2: Auto-Reminders (Manual Testing)
Since scheduler runs hourly, you can manually trigger by:
1. Create referral and leave unanswered
2. Wait 2+ hours OR manually adjust `created_at` in database:
   ```sql
   UPDATE referrals SET created_at = datetime('now', '-3 hours') 
   WHERE referral_id = [ID];
   ```
3. Wait for next scheduler run (every hour) OR restart app to trigger
4. Check Notifications panel for reminder

### Test 3: Priority Escalation
- [ ] Critical priority → HOD notified at 4 hours
- [ ] High priority → HOD notified at 4 hours
- [ ] Medium/Low → Only doctors notified (no HOD escalation before 24h)

### Test 4: Spam Prevention
- [ ] Same referral doesn't get multiple reminders within 2 hours
- [ ] After acceptance, no more reminders sent

---

## 🎯 Benefits

### For Doctors
- ✅ Clear rules prevent invalid referral types
- ✅ Automatic reminders ensure no referrals missed
- ✅ Visual guidance improves form completion accuracy

### For Department Heads
- ✅ Automatic escalation for critical cases
- ✅ Visibility into delayed referrals
- ✅ Reduced need for manual follow-up

### For Patients
- ✅ Faster response times
- ✅ Appropriate care pathways
- ✅ Reduced risk of missed critical referrals

---

## 📝 Notes

- **Scheduler runs every hour**: Reminders may take up to 1 hour to trigger
- **Background thread**: Scheduler runs independently of user sessions
- **Database connection**: Uses existing DatabaseHandler instance
- **No additional dependencies**: Uses standard Python threading

---

## 🚀 Future Enhancements (Optional)

1. **Configurable Thresholds**: Add UI settings page for reminder timings
2. **SMS/Email Notifications**: Integrate external notification services
3. **Real-time Notifications**: Add WebSocket support for instant alerts
4. **Analytics Dashboard**: Track average response times by department
5. **Custom Escalation Rules**: Allow HOD to set department-specific rules

---

## 📞 Support

If you experience issues:
1. Check `Streamlit` terminal for scheduler logs
2. Verify database has `target_department` column in referrals table
3. Ensure migrations were run (`enhanced_migrations.py`)
4. Check notification panel shows new notification types

---

**Last Updated**: November 17, 2025  
**Version**: 2.0  
**Status**: ✅ Production Ready
