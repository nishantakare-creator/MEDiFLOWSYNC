# 🚀 Quick Start Guide - Patient Referral Management System

Get up and running in 5 minutes!

## ⚡ Fast Setup

### Step 1: Get Groq API Key (2 minutes)

1. Visit https://console.groq.com
2. Sign up for free
3. Go to "API Keys" section
4. Click "Create API Key"
5. Copy your API key

### Step 2: Configure Environment (1 minute)

1. Open `.env` file in the project root
2. Paste your Groq API key:
   ```
   GROQ_API_KEY=gsk_your_key_here
   ```
3. Save the file

### Step 3: Run Setup (1 minute)

**Windows PowerShell:**
```powershell
.\setup_app.ps1
```

Or manually:
```powershell
pip install -r requirements.txt
python app/utils/init_data.py
```

### Step 4: Start Application (1 minute)

```powershell
streamlit run app/main.py
```

The app will open at: http://localhost:8501

## 🎮 First Login

Use these demo credentials:

| Role | Username | Password |
|------|----------|----------|
| 👨‍⚕️ Doctor | `doctor1` | `doctor123` |
| 👩‍⚕️ PG Resident | `resident1` | `resident123` |
| 👨‍⚕️ Nurse | `nurse1` | `nurse123` |
| 👔 Dept Head | `depthead1` | `head123` |

## 📋 Try These Features

### 1. View Dashboard (30 seconds)
- Login as `doctor1`
- See assigned cases
- Check pending tasks
- View statistics

### 2. Upload a Referral (2 minutes)
- Click "📤 Upload Referral"
- Choose "✍️ Manual Entry" tab
- Fill in patient details:
  - Name: John Smith
  - Department: Cardiology
  - Chief Complaint: Chest pain
- Click "Submit Referral"

### 3. Manage Referral (2 minutes)
- Go to Dashboard
- Click "👁️ View Details" on any referral
- Try:
  - Add a comment
  - Create a task
  - Update status
  - View workflow tracker

### 4. Try Different Roles (3 minutes)

**As Department Head** (`depthead1`):
- See all department referrals
- View analytics
- Reassign cases

**As Nurse** (`nurse1`):
- View task checklist
- Mark tasks complete
- Add clinical notes

**As PG Resident** (`resident1`):
- Create new referrals
- Track your submissions

## 🤖 Test AI Features

### AI-Powered Upload (3 minutes)

1. Login as `resident1`
2. Go to "📤 Upload Referral"
3. Choose "🤖 AI-Powered Upload" tab
4. Upload a medical form image (any medical document)
5. Click "🔍 Process with AI"
6. Watch AI:
   - Extract text with OCR
   - Identify patient info
   - Generate case summary
   - Detect department
   - Assess priority

> **Note:** For best results, use clear images of medical forms with typed or handwritten text.

## 📊 View Reports

1. Login as `depthead1`
2. Click "📈 Reports"
3. See:
   - Referral statistics
   - Department distribution
   - Priority breakdown
   - Timeline charts
4. Export data as CSV

## 💡 Pro Tips

### Navigation
- Use sidebar for main navigation
- Click referral codes to view details
- Use back button to return to dashboard

### Notifications
- Check notification panel (🔔) in sidebar
- Click ✓ to mark notifications as read
- Priority alerts show at bottom of sidebar

### Workflow
- Referrals flow: Created → Accepted → In Progress → Actioned → Closed
- Each status change is logged
- Team gets notified automatically

### Communication
- Use @username in comments to mention team members
- Mentioned users receive notifications
- All comments are visible to team

### Tasks
- Assign tasks to specific team members
- Set priority (High/Medium/Low)
- Track with checklist view
- Get AI task suggestions

## 🔧 Troubleshooting

### App won't start
```powershell
# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Try running directly
streamlit run app/main.py
```

### "No module named 'app'"
```powershell
# Make sure you're in the project root directory
cd "c:\Users\ACER\Downloads\project\medical project\agentic_handoff"
```

### Database errors
```powershell
# Reinitialize database
python app/utils/init_data.py
```

### AI not working
1. Check `.env` file has valid `GROQ_API_KEY`
2. Verify internet connection
3. Check API key at https://console.groq.com

### OCR not working
1. Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
2. Update `TESSERACT_PATH` in `.env` if not at default location

## 📱 What to Try Next

1. **Create Multiple Referrals**
   - Try different departments
   - Test different priorities
   - Practice workflow

2. **Test Role Permissions**
   - Login as different users
   - See what each role can do
   - Understand access control

3. **Use Communication Features**
   - Add comments with @mentions
   - Track conversations
   - Build team collaboration

4. **Explore Analytics**
   - Generate reports
   - View trends
   - Export data

5. **Customize**
   - Add more users
   - Create departments
   - Configure settings

## 📚 Learn More

- **Full Documentation**: See `README_APP.md`
- **Tech Stack**: Streamlit + Groq AI + SQLite
- **Source Code**: Well-commented Python files in `app/`

## 🎯 Common Workflows

### Create & Process Referral
```
Upload → AI Process → Review → Confirm → Assign → Track
```

### Update Status
```
Dashboard → View Details → Update Status → Add Comment → Close
```

### Task Management
```
Create Task → Assign → Notify → Track → Complete
```

## ✅ Success Checklist

- [ ] Installed dependencies
- [ ] Added Groq API key to `.env`
- [ ] Initialized database
- [ ] Started application
- [ ] Logged in successfully
- [ ] Viewed dashboard
- [ ] Created a referral
- [ ] Tried different roles
- [ ] Tested AI features
- [ ] Explored all tabs

## 🚀 You're Ready!

You now have a fully functional AI-powered patient referral management system running locally!

**Next Steps:**
- Explore all features
- Try different user roles
- Test with real medical forms
- Customize for your needs

**Need Help?**
- Check `README_APP.md` for detailed documentation
- Review code comments in source files
- Test with demo data provided

---

**Enjoy your AI-powered referral system! 🏥**
