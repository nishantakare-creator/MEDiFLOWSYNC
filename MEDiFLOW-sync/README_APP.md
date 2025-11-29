# 🏥 AI-Powered Patient Referral Management System

A full-stack Streamlit web application for managing hospital patient referrals with AI-powered OCR, automated routing, and comprehensive workflow tracking.

## ✨ Features

### 🤖 AI-Powered Processing
- **OCR Text Extraction**: Extract text from handwritten and typed medical forms using Tesseract OCR
- **AI Case Summarization**: Automatic case summary generation using Groq API (LLaMA 3-70B)
- **Smart Department Routing**: AI automatically detects the appropriate department based on case details
- **Intelligent Task Suggestions**: AI suggests relevant tasks based on diagnosis and symptoms

### 👥 Role-Based Access Control
- **Doctor**: View assigned cases, update status, manage patient care
- **PG Resident**: Create referrals, track created cases, assist with patient management
- **Nursing Staff**: Task checklist management, vital monitoring, patient care tasks
- **Department Head**: Complete overview, analytics, team management, reassignment

### 🔄 Workflow Management
- **Visual Workflow Tracker**: Track referral progress through stages (Created → Accepted → In Progress → Actioned → Closed)
- **Status Timeline**: Interactive timeline visualization of all referral activities
- **Automated Notifications**: Real-time alerts for assignments, mentions, and status changes
- **Audit Trail**: Complete log of all actions and changes

### 💬 Communication & Collaboration
- **Comment System**: Discussion thread for each referral
- **@Mentions**: Tag team members to get their attention
- **Task Assignment**: Assign and track specific tasks to team members
- **Activity Feed**: See all recent updates at a glance

### 📊 Analytics & Reporting
- **Dashboard Statistics**: Real-time metrics and KPIs
- **Visual Analytics**: Charts for status, priority, and department distribution
- **Trend Analysis**: Track referral patterns over time
- **Export Options**: Download data as CSV or generate PDF reports

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Tesseract OCR installed on your system
- Groq API key (free at https://console.groq.com)

### Installation

1. **Clone the repository**
```powershell
cd "c:\Users\ACER\Downloads\project\medical project\agentic_handoff"
```

2. **Install dependencies**
```powershell
pip install -r requirements.txt
```

3. **Install Tesseract OCR**

**Windows:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install to default location: `C:\Program Files\Tesseract-OCR\`

**Mac:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

4. **Set up environment variables**

Create a `.env` file in the project root:

```env
# Copy from .env.example
GROQ_API_KEY=your_groq_api_key_here
DATABASE_PATH=database/referral_system.db
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Get your Groq API key:
1. Visit https://console.groq.com
2. Sign up for a free account
3. Navigate to API Keys section
4. Create a new API key
5. Copy and paste into `.env` file

5. **Initialize the database with sample data**

```powershell
python app/utils/init_data.py
```

This creates:
- Sample users for all roles
- Demo referrals with different priorities
- Sample tasks and comments

6. **Run the application**

```powershell
streamlit run app/main.py
```

The application will open in your browser at `http://localhost:8501`

## 👤 Demo Users

Use these credentials to test different roles:

### Doctor
- **Username:** `doctor1`
- **Password:** `doctor123`
- **Department:** Cardiology

### PG Resident
- **Username:** `resident1`
- **Password:** `resident123`
- **Department:** Cardiology

### Nursing Staff
- **Username:** `nurse1`
- **Password:** `nurse123`
- **Department:** Cardiology

### Department Head
- **Username:** `depthead1`
- **Password:** `head123`
- **Department:** Cardiology

## 📁 Project Structure

```
agentic_handoff/
├── app/
│   ├── main.py                 # Main Streamlit application
│   ├── pages/
│   │   ├── dashboard.py        # Role-based dashboards
│   │   ├── upload_referral.py  # Upload and process forms
│   │   └── referral_detail.py  # Detailed referral view
│   └── utils/
│       ├── __init__.py
│       ├── db_handler.py       # Database operations
│       ├── ocr_reader.py       # OCR text extraction
│       ├── ai_agent.py         # AI processing with Groq
│       ├── auth.py             # Authentication
│       ├── notifications.py    # Notification system
│       └── init_data.py        # Sample data initialization
├── database/
│   └── referral_system.db      # SQLite database (auto-created)
├── .env                        # Environment variables (create this)
├── .env.example                # Environment template
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🔧 Technology Stack

- **Frontend/UI**: Streamlit 1.28.0
- **AI Models**: Groq API with LLaMA 3.1-70B
- **OCR Engine**: pytesseract + OpenCV
- **Database**: SQLite
- **Visualization**: Plotly
- **Authentication**: Role-based with SHA-256 hashing

## 📖 Usage Guide

### 1. Upload a Referral (AI-Powered)

1. Navigate to "📤 Upload Referral"
2. Upload patient form images (JPG, PNG)
3. Click "🔍 Process with AI"
4. Review extracted information and AI analysis
5. Edit if needed and confirm

### 2. Manual Referral Entry

1. Navigate to "📤 Upload Referral"
2. Switch to "✍️ Manual Entry" tab
3. Fill in patient details
4. Select department and priority
5. Assign to doctor
6. Submit

### 3. View Dashboard

- **Dashboard** shows role-specific overview
- Filter by status, department, priority
- View statistics and charts
- Quick access to pending items

### 4. Manage Referral

1. Click "👁️ View Details" on any referral
2. **Patient Info**: View complete patient details
3. **Workflow**: Track progress through stages
4. **Comments**: Add comments, mention team members
5. **Tasks**: Create and manage tasks
6. **Audit Log**: View complete history

### 5. Update Status

Doctors and Department Heads can update referral status:
- ✅ Accept Referral
- ▶️ Start Progress
- 🎯 Mark Actioned
- ✔️ Close Referral

### 6. Task Management

- Create tasks for team members
- Assign to doctors or nursing staff
- Track completion with checklist
- Get AI-suggested tasks

### 7. Generate Reports

1. Navigate to "📈 Reports"
2. Select time period
3. View analytics charts
4. Export data as CSV

## 🔐 Security Features

- Password hashing with SHA-256
- Role-based access control
- Session management
- Audit logging for all actions
- User activity tracking

## 📊 Database Schema

The system uses SQLite with the following tables:

- **users**: User accounts and roles
- **referrals**: Patient referral records
- **tasks**: Assigned tasks and checklist items
- **comments**: Discussion and communication
- **audit_logs**: Complete activity history
- **notifications**: User notifications

## 🔍 Troubleshooting

### OCR Not Working

1. Verify Tesseract is installed: `tesseract --version`
2. Check TESSERACT_PATH in `.env` file
3. Ensure images are clear and readable

### AI Processing Fails

1. Verify GROQ_API_KEY is set correctly
2. Check internet connection
3. Verify API key is valid at https://console.groq.com

### Database Errors

1. Delete `database/referral_system.db`
2. Run `python app/utils/init_data.py` again

### Import Errors

1. Ensure all dependencies are installed:
   ```powershell
   pip install -r requirements.txt --upgrade
   ```

## 🎯 Key Workflows

### Creating a Referral
```
Upload Form → OCR Extract → AI Analyze → Review → Confirm → Assign → Notify
```

### Processing a Referral
```
Created → Accepted → In Progress → Actioned → Closed
      ↓         ↓           ↓            ↓         ↓
  Notifications at each stage
```

### Task Management
```
Create Task → Assign → Notify → Track → Complete → Update Status
```

## 🚀 Advanced Features

### AI Capabilities
- Case summarization with medical context
- Department detection with confidence scoring
- Priority assessment based on symptoms
- Task suggestion engine
- Medical entity extraction

### Workflow Features
- Multi-stage status tracking
- Automatic assignment logic
- Overdue task detection
- Status change notifications
- Timeline visualization

### Reporting
- Real-time dashboards
- Historical trend analysis
- Department-wise analytics
- Completion rate tracking
- Export to CSV/PDF

## 📝 Future Enhancements

- [ ] Email notifications
- [ ] SMS alerts for critical cases
- [ ] Integration with hospital EHR systems
- [ ] Mobile app for nurses
- [ ] Advanced scheduling
- [ ] Telemedicine integration
- [ ] Multi-language support
- [ ] DICOM image viewer
- [ ] Lab results integration

## 🤝 Support

For issues, questions, or feature requests:
1. Check troubleshooting section
2. Review sample data and demo credentials
3. Verify all dependencies are installed correctly

## 📄 License

This project is for educational and demonstration purposes.

## 🙏 Acknowledgments

- **Groq** for providing fast LLaMA 3 API
- **Tesseract OCR** for text extraction capabilities
- **Streamlit** for the excellent web framework
- **Plotly** for interactive visualizations

---

**Built with ❤️ using Streamlit, AI, and modern web technologies**
