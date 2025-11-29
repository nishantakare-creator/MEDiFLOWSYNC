# AI-Powered Patient Referral Management System
## Complete Project Documentation

---

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [How This Project Was Built](#how-this-project-was-built)
3. [Technology Stack](#technology-stack)
4. [System Architecture](#system-architecture)
5. [Features](#features)
6. [Installation Guide](#installation-guide)
7. [How to Use](#how-to-use)
8. [User Roles & Permissions](#user-roles--permissions)
9. [Database Schema](#database-schema)
10. [API Integration](#api-integration)
11. [Troubleshooting](#troubleshooting)

---

## 🎯 Project Overview

### What is This System?
The **AI-Powered Patient Referral Management System** is a comprehensive web-based application designed to streamline the process of managing patient referrals in healthcare facilities. It automates referral tracking, uses AI for intelligent analysis, and provides role-based dashboards for different medical staff.

### Problem It Solves
- **Manual Referral Tracking**: Eliminates paper-based referral systems
- **Communication Gaps**: Ensures all stakeholders are notified automatically
- **Delayed Response**: Alerts HODs about pending referrals
- **Lost Context**: Maintains complete patient history across referrals
- **Inefficient Handoffs**: Streamlines doctor-to-doctor communication

### Target Users
- **Doctors**: Accept and action referrals
- **PG Residents**: Create referrals, track patient history
- **Nursing Staff**: Monitor and update referral status
- **Department Heads**: Oversee department referrals, get delayed alerts

---

## 🏗️ How This Project Was Built (From Scratch)

### Step 1: Requirements Analysis
**Duration**: Planning Phase

**Activities**:
- Identified core workflows in medical referral process
- Defined user roles and their specific needs
- Listed required features for each role
- Determined technology stack based on requirements

**Decisions Made**:
- Use Streamlit for rapid UI development
- SQLite for lightweight, portable database
- Groq API (LLaMA 3-70B) for AI-powered analysis
- Tesseract OCR for handwritten referral extraction

---

### Step 2: Database Design
**Duration**: Day 1

**Process**:
1. Created Entity-Relationship Diagram (ERD)
2. Defined 6 core tables:
   - `users` - User accounts and authentication
   - `referrals` - Patient referral records
   - `tasks` - Action items for referrals
   - `comments` - Communication thread
   - `audit_logs` - Complete activity tracking
   - `notifications` - Alert system

3. Implemented in `app/utils/db_handler.py` (667 lines)

**Key Features**:
- Foreign key relationships for data integrity
- Timestamp tracking for all records
- Status enumerations for validation
- Automatic audit logging

---

### Step 3: Authentication System
**Duration**: Day 1

**Implementation** (`app/utils/auth.py` - 184 lines):
1. **Password Security**:
   - SHA-256 hashing with salt
   - No plain-text password storage

2. **Session Management**:
   - Streamlit session state for authentication
   - User role-based access control
   - Auto-logout functionality

3. **User Interface**:
   - Login form with validation
   - User info display in sidebar
   - Change password functionality

---

### Step 4: Core Database Operations
**Duration**: Day 1-2

**Implementation** (`app/utils/db_handler.py`):

**User Operations** (10+ functions):
- `create_user()` - New user registration
- `authenticate_user()` - Login validation
- `get_users_by_role()` - Role-based queries
- `update_user_password()` - Password changes

**Referral Operations** (15+ functions):
- `create_referral()` - New referral with auto-generated code
- `get_referral()` - Fetch single referral with joins
- `get_referrals_by_user()` - User-specific referrals
- `update_referral_status()` - Status changes with auto-notifications
- `assign_referral()` - Assignment with notifications

**Task Operations** (8+ functions):
- `create_task()` - New tasks for referrals
- `get_tasks_by_user()` - User task list
- `update_task_status()` - Task completion tracking

**Notification System** (5+ functions):
- `create_notification()` - Generate alerts
- `get_user_notifications()` - Fetch user notifications
- `mark_notification_read()` - Read status tracking

---

### Step 5: AI Integration
**Duration**: Day 2

**Implementation** (`app/utils/ai_agent.py` - 400+ lines):

**Groq API Setup**:
```python
from groq import Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
model = "llama-3.1-70b-versatile"
```

**AI Functions Developed**:

1. **Case Summarization** (`summarize_case()`):
   - Input: Raw referral text
   - Output: 150-200 word clinical summary
   - Extracts: Key symptoms, diagnosis, urgency

2. **Department Detection** (`detect_department()`):
   - Input: Patient symptoms/diagnosis
   - Output: Appropriate department with confidence score
   - Supports: 12 medical departments

3. **Priority Assessment** (`analyze_urgency()`):
   - Input: Patient vitals, symptoms
   - Output: Priority level (Critical/High/Medium/Low)
   - Reasoning: AI-generated explanation

4. **Task Suggestions** (`suggest_tasks()`):
   - Input: Referral details
   - Output: Recommended action items
   - Categories: Medication, Vitals, Lab Tests, etc.

5. **Summary Generation** (`generate_referral_summary()`):
   - Comprehensive referral overview
   - For quick doctor review

---

### Step 6: OCR Integration
**Duration**: Day 2

**Implementation** (`app/utils/ocr_reader.py` - 300+ lines):

**Image Preprocessing Pipeline**:
```python
1. Convert to grayscale
2. Apply denoising filters
3. Contrast enhancement
4. Adaptive thresholding
5. Edge detection
```

**Text Extraction**:
- Tesseract OCR with custom configuration
- Supports handwritten and typed text
- Language: English with medical terminology

**Medical Form Parsing**:
- Regex patterns for:
  - Patient name
  - Age and gender
  - Vital signs (BP, HR, Temp)
  - Diagnosis keywords
  - Department indicators

**Department Detection**:
- Keyword matching for specialties
- Fallback to "General Medicine"

---

### Step 7: Frontend Development
**Duration**: Day 3-4

**Main Application** (`app/main.py` - 416 lines):

**Features**:
- Multi-page navigation
- Role-based routing
- Custom CSS styling
- Session state management
- Background scheduler initialization

**Page Structure**:
```
app/
├── main.py (Entry point)
└── pages/
    ├── dashboard.py (Role-based dashboards)
    ├── upload_referral.py (AI-powered upload)
    ├── referral_detail.py (Detailed view)
    └── patient_history.py (History tracking)
```

---

### Step 8: Dashboard Development
**Duration**: Day 3

**Implementation** (`app/pages/dashboard.py` - 380+ lines):

**Dashboard Types Created**:

1. **Nursing Staff Dashboard**:
   - All department referrals
   - Priority-based filtering
   - Quick status overview

2. **Doctor Dashboard**:
   - Assigned cases tab
   - All cases view
   - Active tasks section

3. **PG Resident Dashboard**:
   - Created referrals
   - Assigned cases
   - Task tracking

4. **Department Head Dashboard**:
   - Department-wide statistics
   - Delayed referral alerts
   - Performance metrics

**Visualizations**:
- Plotly charts for metrics
- Status distribution pie charts
- Priority breakdown
- Timeline graphs

---

### Step 9: Upload & OCR Page
**Duration**: Day 3

**Implementation** (`app/pages/upload_referral.py` - 304 lines):

**Workflow**:
1. **Image Upload**:
   - Support for PNG, JPG, JPEG
   - File size validation
   - Preview display

2. **OCR Processing**:
   - Automatic text extraction
   - Field auto-population
   - Manual edit capability

3. **AI Analysis**:
   - Department suggestion
   - Priority assessment
   - AI-generated summary

4. **Form Submission**:
   - Validation checks
   - Database storage
   - Automatic notifications

---

### Step 10: Referral Detail Page
**Duration**: Day 4

**Implementation** (`app/pages/referral_detail.py` - 550+ lines):

**Tabs Implemented**:

1. **Patient Info Tab**:
   - Demographics
   - Clinical details
   - AI summary
   - Vitals display

2. **Workflow Tab**:
   - Visual progress tracker
   - Status update buttons
   - Reassignment option
   - Follow-up request (NEW)

3. **Comments Tab**:
   - Threaded discussions
   - @mention support
   - Real-time updates

4. **Tasks Tab**:
   - Kanban-style view
   - Task creation
   - Status updates
   - Due date tracking

5. **Audit Log Tab**:
   - Complete activity history
   - User actions
   - Timestamp tracking

---

### Step 11: Advanced Features (Recent)
**Duration**: Day 5-6

**1. Background Scheduler** (`app/utils/scheduler.py` - NEW):
- Runs every hour
- Checks for delayed referrals (>24 hours)
- Auto-notifies HODs
- Thread-based background execution

**2. Patient History Tracking** (`app/pages/patient_history.py` - NEW):
- Search by Patient ID or Name
- Interactive timeline visualization
- Complete referral history
- CSV export capability
- Timeline view for each referral

**3. Auto-Notifications**:
- Enhanced `update_referral_status()`
- Real-time status change notifications
- PG Resident alerts on referral updates
- Follow-up request system

---

### Step 12: Testing & Refinement
**Duration**: Ongoing

**Testing Activities**:

1. **Unit Testing**:
   - Database operations
   - Authentication flows
   - AI function responses

2. **Integration Testing**:
   - OCR → AI pipeline
   - Notification delivery
   - Status update workflows

3. **User Testing**:
   - Sample data creation (10 users, 5 referrals)
   - Role-based access verification
   - UI/UX refinements

4. **Bug Fixes**:
   - Duplicate widget IDs (fixed with unique keys)
   - Import path issues (fixed with sys.path)
   - Bytecode cache (cleared __pycache__)

---

### Step 13: Documentation
**Duration**: Day 6

**Documentation Created**:
- README files
- API documentation
- Setup guides
- Quickstart tutorials
- Feature documentation
- This comprehensive guide

---

## 💻 Technology Stack

### Frontend
- **Streamlit 1.28.0**: Web framework
  - Why: Rapid development, Python-native, great for data apps
  - Features: Multi-page apps, session state, widgets

- **Plotly 5.17.0**: Interactive visualizations
  - Why: Beautiful charts, interactive, medical-friendly colors
  - Usage: Timeline graphs, metrics, status distributions

### Backend
- **Python 3.10**: Core language
  - Why: Rich ecosystem, easy AI integration, widely adopted

- **SQLite**: Database
  - Why: Lightweight, no server needed, perfect for deployment
  - Location: `database/referral_system.db`

### AI & ML
- **Groq API**: LLM provider
  - Model: LLaMA 3.1-70B-Versatile
  - Why: Fast inference, high quality, cost-effective
  - Use cases: Summarization, department detection, priority analysis

- **Tesseract OCR**: Text extraction
  - Why: Open-source, supports handwriting, multi-language
  - Configuration: Custom medical dictionary

- **OpenCV 4.8.1**: Image preprocessing
  - Why: Powerful image manipulation, enhances OCR accuracy
  - Techniques: Denoising, thresholding, edge detection

### Utilities
- **Pandas 2.1.3**: Data manipulation
- **Python-dotenv 1.0.0**: Environment variable management
- **Pydantic**: Data validation
- **ReportLab**: PDF generation (future)
- **FPDF2**: PDF reports (future)

---

## 🏛️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACE                        │
│                   (Streamlit Frontend)                   │
│  ┌──────────┬──────────┬──────────┬──────────────────┐ │
│  │Dashboard │ Upload   │ Referral │ Patient History  │ │
│  │  Page    │   Page   │  Detail  │      Page        │ │
│  └──────────┴──────────┴──────────┴──────────────────┘ │
└─────────────────────────────────────────────────────────┘
                          │
                          ↓
┌─────────────────────────────────────────────────────────┐
│                  APPLICATION LAYER                       │
│  ┌──────────────┬───────────────┬──────────────────┐   │
│  │   Auth       │  Notification │   Background     │   │
│  │  Manager     │    Manager    │   Scheduler      │   │
│  └──────────────┴───────────────┴──────────────────┘   │
└─────────────────────────────────────────────────────────┘
                          │
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   BUSINESS LOGIC                         │
│  ┌──────────────┬───────────────┬──────────────────┐   │
│  │  Database    │   AI Agent    │   OCR Reader     │   │
│  │   Handler    │               │                  │   │
│  └──────────────┴───────────────┴──────────────────┘   │
└─────────────────────────────────────────────────────────┘
                          │
         ┌────────────────┼────────────────┐
         ↓                ↓                ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   SQLite     │  │   Groq API   │  │  Tesseract   │
│   Database   │  │  (LLaMA 3)   │  │     OCR      │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Data Flow

**Referral Creation Flow**:
```
1. User uploads image/enters data
   ↓
2. OCR extracts text (if image)
   ↓
3. AI analyzes and suggests department/priority
   ↓
4. User reviews and submits
   ↓
5. Database stores referral
   ↓
6. Notifications sent to assigned user
   ↓
7. Audit log created
   ↓
8. Dashboard updates in real-time
```

**Status Update Flow**:
```
1. Doctor updates referral status
   ↓
2. Database transaction (status + timestamp)
   ↓
3. Audit log entry created
   ↓
4. Check if creator is PG Resident
   ↓
5. Send auto-notification to creator
   ↓
6. UI refreshes (st.rerun())
```

**Delayed Referral Check Flow**:
```
[Background Thread - Every Hour]
   ↓
1. Query referrals > 24 hours old
   ↓
2. Filter by status (Created/Accepted)
   ↓
3. Check last notification timestamp
   ↓
4. If >24h since last alert:
   - Find department HOD
   - Create notification
   - Log action
```

---

## ✨ Features

### Core Features

#### 1. **Role-Based Authentication** 🔐
- Secure login with SHA-256 password hashing
- 4 user roles: Doctor, PG Resident, Nursing Staff, Dept Head
- Session-based access control
- Password change functionality

#### 2. **AI-Powered Referral Creation** 🤖
- **OCR Text Extraction**:
  - Upload handwritten/typed referral images
  - Automatic field population
  - Support for PNG/JPG/JPEG formats
  
- **AI Analysis**:
  - Department detection with 12 specialties
  - Priority assessment (Critical/High/Medium/Low)
  - Case summarization (150-200 words)
  - Task suggestions

- **Manual Entry**:
  - Form-based input
  - Real-time validation
  - Auto-save drafts

#### 3. **Comprehensive Dashboards** 📊
- **Nursing Staff**:
  - All department referrals
  - Priority filtering
  - Quick actions

- **Doctors**:
  - Assigned cases (pending & all)
  - Active tasks
  - Performance metrics

- **PG Residents**:
  - Created referrals
  - Assigned cases
  - Task tracking

- **Department Heads**:
  - Department statistics
  - Team performance
  - Delayed alerts

**Visualizations**:
- Status distribution pie charts
- Priority breakdown graphs
- Referral trends
- Department workload

#### 4. **Referral Detail Management** 📄
- **5 Tabbed Sections**:
  1. **Patient Info**: Demographics, vitals, diagnosis
  2. **Workflow**: Status tracker, action buttons
  3. **Comments**: Threaded discussions, @mentions
  4. **Tasks**: Kanban board, task management
  5. **Audit Log**: Complete activity history

- **Status Management**:
  - Visual workflow tracker
  - One-click status updates
  - Reassignment capability
  - Timeline visualization

#### 5. **Task Management** ✅
- **Kanban View**:
  - Pending, In Progress, Done columns
  - Drag-and-drop (visual only)
  
- **Task Types**:
  - Medication
  - Vitals monitoring
  - Dressing changes
  - Lab tests
  - Imaging
  - Consultations
  - Other

- **Features**:
  - Due date tracking
  - Priority levels
  - Assignment to team members
  - Completion tracking

#### 6. **Communication System** 💬
- **Comments**:
  - Threaded discussions
  - @mention notifications
  - Timestamp tracking
  - User attribution

- **Notifications**:
  - Real-time alerts
  - Notification panel in sidebar
  - Unread count badge
  - Mark as read functionality

---

### Advanced Features (NEW)

#### 7. **Delayed Referral Alerts** 🚨
- **Automatic Monitoring**:
  - Background scheduler runs hourly
  - Checks referrals >24 hours old
  - Status filter: Created/Accepted

- **HOD Notifications**:
  - Alert message with patient details
  - Hours pending information
  - Referral code and department
  - 24-hour notification cooldown

- **Configuration**:
  ```python
  check_interval = 3600  # 1 hour
  delay_threshold = 24   # 24 hours
  ```

#### 8. **Auto-Notifications for PG Residents** 🔔
- **Trigger Events**:
  - Referral Accepted ✅
  - In Progress ⏳
  - Actioned 🎯
  - Completed ✔️
  - Rejected ❌

- **Features**:
  - Real-time delivery
  - Status-specific messages
  - No action required
  - Visible in notification panel

#### 9. **Patient Referral History Tracking** 📋
- **Search Options**:
  - By Patient ID (exact match)
  - By Patient Name (partial match)

- **Visual Timeline**:
  - Interactive Plotly chart
  - Color-coded by status
  - Hover for details
  - Chronological ordering

- **Summary Metrics**:
  - Total referrals
  - Completed count
  - Active referrals
  - Departments visited

- **Detailed View**:
  - Expandable referral cards
  - Clinical information
  - AI summaries
  - Complete timeline (actions, comments, tasks)

- **Export**:
  - Download as CSV
  - All referral data
  - Timestamped filename

#### 10. **Follow-up Request System** 🔄
- **Availability**: PG Residents only
- **Status**: Actioned or Closed referrals
- **Process**:
  1. Enter follow-up reason
  2. Send request
  3. Notification to assigned doctor
  4. Comment added to referral

- **Use Cases**:
  - Post-discharge monitoring
  - Lab result review
  - Medication adjustment
  - Complication checks

---

### Additional Features

#### 11. **Audit Trail** 📝
- Complete activity logging
- User action tracking
- Timestamp precision
- IP address recording (ready)
- Change history

#### 12. **Reports & Analytics** 📈
- Department performance
- Referral statistics
- Response time metrics
- User activity reports
- Export capabilities

#### 13. **Settings & Preferences** ⚙️
- User profile management
- Password changes
- Notification preferences
- Display settings

---

## 📥 Installation Guide

### Prerequisites
- **Python 3.10** or higher
- **pip** (Python package manager)
- **Tesseract OCR** installed on system
- **Git** (optional, for cloning)

### System Requirements
- **OS**: Windows 10/11, Linux, macOS
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 500MB for application + dependencies
- **Internet**: Required for AI API calls

---

### Step-by-Step Installation

#### 1. Clone or Download Project
```powershell
# Option A: Clone with Git
git clone <repository-url>
cd agentic_handoff

# Option B: Download ZIP and extract
# Navigate to extracted folder
cd agentic_handoff
```

#### 2. Install Tesseract OCR

**Windows**:
```powershell
# Download installer from:
# https://github.com/UB-Mannheim/tesseract/wiki

# Install to default location:
# C:\Program Files\Tesseract-OCR

# Add to PATH or update code with path
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt update
sudo apt install tesseract-ocr
```

**macOS**:
```bash
brew install tesseract
```

#### 3. Create Virtual Environment (Recommended)
```powershell
# Create virtual environment
python -m venv venv

# Activate it
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Windows CMD:
.\venv\Scripts\activate.bat

# Linux/macOS:
source venv/bin/activate
```

#### 4. Install Python Dependencies
```powershell
# Install all required packages
pip install -r requirements.txt

# If you encounter errors, install individually:
pip install streamlit==1.28.0
pip install groq==0.4.0
pip install pytesseract==0.3.10
pip install opencv-python==4.8.1.78
pip install plotly==5.17.0
pip install pandas==2.1.3
pip install python-dotenv==1.0.0
pip install pydantic>=2.6.3
pip install Pillow>=10.3.0
```

#### 5. Configure Environment Variables
```powershell
# Create .env file in project root
# Copy from .env.example:
cp .env.example .env

# Edit .env file:
notepad .env  # Windows
# OR
nano .env     # Linux/macOS

# Add your Groq API key:
GROQ_API_KEY=your_actual_groq_api_key_here
DATABASE_PATH=database/referral_system.db
```

**Get Groq API Key**:
1. Visit: https://console.groq.com
2. Sign up/login
3. Navigate to API Keys
4. Create new key
5. Copy and paste in .env file

#### 6. Initialize Database with Sample Data
```powershell
python app/utils/init_data.py
```

**Expected Output**:
```
Initializing database with sample data...

Creating sample users...
✓ Created user: Dr. Sarah Johnson (Doctor)
✓ Created user: Dr. Michael Chen (Doctor)
...

Creating sample referrals...
✓ Created referral: REF-CAR-20251105-001 for John Doe
...

Sample data initialization complete!

Login credentials:
  Doctor: doctor1 / doctor123
  PG Resident: resident1 / resident123
  Nurse: nurse1 / nurse123
  Dept Head: depthead1 / head123
```

#### 7. Run the Application
```powershell
streamlit run app/main.py
```

**Expected Output**:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

#### 8. Access the Application
- Open browser
- Navigate to: **http://localhost:8501**
- Login with sample credentials

---

### Troubleshooting Installation

**Issue: ModuleNotFoundError: No module named 'app'**
```
Solution: Make sure you're running from project root directory
cd agentic_handoff
streamlit run app/main.py
```

**Issue: Tesseract not found**
```
Solution (Windows): 
1. Install Tesseract
2. Add to PATH or set in code:
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

**Issue: Groq API errors**
```
Solution:
1. Check .env file has correct GROQ_API_KEY
2. Verify API key is active at console.groq.com
3. Check internet connection
```

**Issue: Port 8501 already in use**
```
Solution:
streamlit run app/main.py --server.port 8502
```

**Issue: Database locked**
```
Solution:
1. Close all other instances of the app
2. Delete database/referral_system.db
3. Run init_data.py again
```

---

## 📖 How to Use

### Getting Started

#### First Login
1. **Open Application**: http://localhost:8501
2. **Login Page**: You'll see the AI-Powered Patient Referral System login
3. **Use Sample Credentials**:
   - Username: `doctor1`
   - Password: `doctor123`
4. **Click Login**

#### Understanding the Interface

**Sidebar (Left)**:
- User information
- Navigation menu
- Notifications panel
- Priority alerts

**Main Area (Right)**:
- Current page content
- Interactive forms
- Data visualizations
- Action buttons

---

### User Workflows

#### 🏥 **For Nursing Staff**

**1. View All Department Referrals**
```
1. Login as nurse1 / nurse123
2. Dashboard shows all referrals
3. Use filters:
   - Priority: Critical/High/Medium/Low/All
4. View details by clicking "👁️ View Details"
```

**2. Monitor Referral Status**
```
1. Check status badges:
   - 🆕 Created (new)
   - ✅ Accepted (doctor accepted)
   - ⏳ In Progress (being handled)
   - 🎯 Actioned (action taken)
   - ✔️ Closed (completed)
2. Filter by status if needed
```

---

#### 👨‍⚕️ **For Doctors**

**1. Accept New Referrals**
```
1. Login as doctor1 / doctor123
2. Go to Dashboard
3. Tab: "📥 Assigned to Me"
4. Click "👁️ View Details" on a referral
5. Review patient information
6. Click "✅ Accept Referral"
```

**2. Work on Referrals**
```
1. Open accepted referral
2. Workflow Tab:
   - Click "▶️ Start Progress" to begin
   - Review all details
   - Add comments for team
3. Tasks Tab:
   - Create tasks for team members
   - Assign to PG residents/nurses
   - Set due dates
4. Update status:
   - "🎯 Mark Actioned" when done
   - "✔️ Close Referral" when complete
```

**3. Manage Tasks**
```
1. Dashboard → "✅ Tasks" tab
2. View pending tasks
3. Click "▶️ Start" to begin task
4. Update status when complete
```

**4. Communicate with Team**
```
1. Open referral detail
2. Comments Tab
3. Type message
4. Use @username to mention someone
5. Click "Add Comment"
```

---

#### 🎓 **For PG Residents**

**1. Create a Referral (Manual)**
```
1. Login as resident1 / resident123
2. Click "📤 Upload Referral"
3. Fill form:
   - Patient Information:
     * Name, Age, Gender
     * Patient ID, Contact
   - Clinical Details:
     * Chief Complaint
     * Diagnosis
     * Symptoms
     * Vitals (BP, HR, Temp, SpO2)
   - Referral Info:
     * Department
     * Priority
4. Click "AI Suggest Department" for help
5. Review AI Summary
6. Click "Submit Referral"
```

**2. Upload Referral with OCR**
```
1. Navigate to "📤 Upload Referral"
2. Click "Browse files"
3. Select image of handwritten/typed referral
4. Click "🔍 Extract Text with OCR"
5. Wait for processing
6. Review extracted information
7. Edit any incorrect fields
8. Click "🤖 Analyze with AI"
9. Review AI suggestions
10. Submit referral
```

**3. Track Your Referrals**
```
1. Dashboard → "📝 Created by Me" tab
2. View all referrals you created
3. Check status of each
4. Click to view details
5. Monitor notifications for updates
```

**4. Search Patient History** 📋
```
1. Navigate to "📋 Patient History"
2. Choose search type:
   - Patient ID
   - Patient Name
3. Enter search value:
   - ID: PAT001
   - Name: John Doe
4. Click "🔍 Search"
5. View:
   - Summary metrics
   - Interactive timeline
   - Detailed history
6. Expand referrals for details
7. View complete timeline
8. Export as CSV if needed
```

**5. Request Follow-up** 🔄
```
1. Open a closed/actioned referral you created
2. Scroll to "🔔 Request Follow-up"
3. Enter reason:
   - "Patient needs BP check in 3 days"
   - "Review lab results when available"
4. Click "📨 Send Request"
5. Assigned doctor gets notification
```

**6. Monitor Notifications** 🔔
```
1. Check sidebar notification panel
2. You'll receive auto-notifications when:
   - ✅ Your referral is accepted
   - ⏳ It's in progress
   - 🎯 Action is taken
   - ✔️ It's completed
   - ❌ It's rejected
3. Click notification to view details
4. Mark as read when done
```

---

#### 👔 **For Department Heads**

**1. Monitor Department Performance**
```
1. Login as depthead1 / head123
2. Dashboard shows:
   - Total referrals
   - By status breakdown
   - By priority distribution
   - Active cases
3. Review statistics
```

**2. Handle Delayed Alerts** 🚨
```
1. Check notifications for delayed referrals:
   "⚠️ DELAYED: Referral REF-XXX has been pending for 26.5 hours"
2. Click notification
3. Review referral details
4. Take action:
   - Reassign to another doctor
   - Update priority
   - Contact team members
```

**3. Reassign Referrals**
```
1. Open delayed/problematic referral
2. Workflow Tab
3. Scroll to "🔄 Reassign Referral"
4. Select new doctor from dropdown
5. Click "Update Assignment"
6. New doctor gets notification
```

**4. Oversee Team Activity**
```
1. Dashboard → All referrals view
2. Filter by status/priority
3. Review audit logs for accountability
4. Monitor response times
```

---

### Common Tasks

#### Change Password
```
1. Sidebar → User Info section
2. Click "Change Password"
3. Enter current password
4. Enter new password
5. Confirm new password
6. Click "Update Password"
```

#### View Notifications
```
1. Sidebar → Notifications panel
2. See unread count badge
3. Click to expand notifications
4. Read messages
5. Click "Mark All Read" if desired
```

#### Filter Referrals
```
1. Any referral list view
2. Use filter controls:
   - Department dropdown
   - Status dropdown
   - Priority dropdown
3. Click "Apply Filters"
4. Results update automatically
```

#### Export Data
```
1. Patient History page
2. Search for patient
3. Click "📥 Export Patient History"
4. Click "Download CSV"
5. File saved with format:
   patient_history_<name>_YYYYMMDD.csv
```

#### Add Comments
```
1. Open referral detail
2. Comments Tab
3. Type in text area
4. Mention team: @doctor1
5. Click "Add Comment"
6. Mentioned users get notification
```

#### Create Tasks
```
1. Referral Detail → Tasks Tab
2. Click "➕ Add New Task"
3. Fill form:
   - Task Title
   - Description
   - Type (Medication/Vitals/Lab/etc)
   - Priority
   - Assign To
   - Due Date
4. Click "Create Task"
```

---

### Best Practices

#### For All Users
1. **Check Notifications Daily**: Stay updated on your referrals
2. **Use Comments**: Communicate clearly with team
3. **Update Status Promptly**: Keep workflow current
4. **Review Audit Logs**: Verify actions when needed
5. **Logout When Done**: Security best practice

#### For PG Residents
1. **Use OCR for Handwritten Referrals**: Faster data entry
2. **Let AI Suggest Department**: More accurate routing
3. **Track Patient History**: Better continuity of care
4. **Request Follow-up When Needed**: Don't let patients fall through
5. **Monitor Your Referrals**: Check status regularly

#### For Doctors
1. **Accept Referrals Quickly**: Reduce wait times
2. **Create Tasks for Team**: Delegate effectively
3. **Add Clinical Notes**: Document decisions
4. **Close Completed Cases**: Keep dashboard clean
5. **Respond to Follow-up Requests**: Patient care priority

#### For HODs
1. **Review Delayed Alerts**: Take quick action
2. **Monitor Department Metrics**: Track performance
3. **Reassign Overloaded Doctors**: Balance workload
4. **Check Audit Logs**: Ensure accountability
5. **Provide Feedback**: Improve team processes

---

## 👥 User Roles & Permissions

### Permission Matrix

| Feature | Nursing Staff | Doctor | PG Resident | Dept Head |
|---------|--------------|--------|-------------|-----------|
| **View Dashboard** | ✅ | ✅ | ✅ | ✅ |
| **Create Referral** | ❌ | ✅ | ✅ | ✅ |
| **Upload OCR Referral** | ❌ | ✅ | ✅ | ✅ |
| **Accept Referral** | ❌ | ✅ | ❌ | ✅ |
| **Update Status** | ✅ (Limited) | ✅ | ✅ (Limited) | ✅ |
| **Close Referral** | ❌ | ✅ | ❌ | ✅ |
| **Reassign Referral** | ❌ | ✅ | ❌ | ✅ |
| **Create Tasks** | ✅ | ✅ | ✅ | ✅ |
| **Update Tasks** | ✅ | ✅ | ✅ | ✅ |
| **Add Comments** | ✅ | ✅ | ✅ | ✅ |
| **View Patient History** | ✅ | ✅ | ✅ | ✅ |
| **Request Follow-up** | ❌ | ❌ | ✅ | ❌ |
| **Receive Delayed Alerts** | ❌ | ❌ | ❌ | ✅ |
| **Receive Status Notifications** | ❌ | ✅ | ✅ (Auto) | ✅ |
| **View Audit Logs** | ✅ | ✅ | ✅ | ✅ |
| **Export Data** | ✅ | ✅ | ✅ | ✅ |

### Sample User Credentials

| Username | Password | Role | Department |
|----------|----------|------|------------|
| doctor1 | doctor123 | Doctor | Cardiology |
| doctor2 | doctor123 | Doctor | Neurology |
| doctor3 | doctor123 | Doctor | Orthopedics |
| resident1 | resident123 | PG Resident | General Medicine |
| resident2 | resident123 | PG Resident | Emergency |
| nurse1 | nurse123 | Nursing Staff | General |
| nurse2 | nurse123 | Nursing Staff | ICU |
| nurse3 | nurse123 | Nursing Staff | Emergency |
| depthead1 | head123 | Dept Head | Cardiology |
| depthead2 | head123 | Dept Head | Neurology |

---

## 🗄️ Database Schema

### Tables Overview

#### 1. **users** Table
```sql
user_id              INTEGER PRIMARY KEY
username             TEXT UNIQUE
password             TEXT (SHA-256 hashed)
full_name            TEXT
role                 TEXT (Doctor/PG Resident/Nursing Staff/Dept Head)
department           TEXT
email                TEXT
phone                TEXT
is_active            INTEGER (0/1)
created_at           TIMESTAMP
```

#### 2. **referrals** Table
```sql
referral_id          INTEGER PRIMARY KEY
referral_code        TEXT UNIQUE (REF-XXX-YYYYMMDDHHMMSS-NNN)
patient_name         TEXT
patient_age          INTEGER
patient_gender       TEXT
patient_id           TEXT
contact_number       TEXT
vitals               TEXT (JSON)
diagnosis            TEXT
symptoms             TEXT
chief_complaint      TEXT
department           TEXT
priority             TEXT (Low/Medium/High/Critical)
status               TEXT (Created/Accepted/In Progress/Actioned/Closed/Rejected)
created_by           INTEGER (FK → users)
assigned_to          INTEGER (FK → users)
ai_summary           TEXT
ocr_extracted_text   TEXT
image_paths          TEXT (JSON)
created_at           TIMESTAMP
updated_at           TIMESTAMP
closed_at            TIMESTAMP
```

#### 3. **tasks** Table
```sql
task_id              INTEGER PRIMARY KEY
referral_id          INTEGER (FK → referrals)
task_title           TEXT
task_description     TEXT
task_type            TEXT (Medication/Vitals/Dressing/Lab Test/Imaging/Consultation/Other)
assigned_to          INTEGER (FK → users)
created_by           INTEGER (FK → users)
status               TEXT (Pending/In Progress/Done/Cancelled)
priority             TEXT (Low/Medium/High)
due_date             TIMESTAMP
completed_at         TIMESTAMP
created_at           TIMESTAMP
updated_at           TIMESTAMP
```

#### 4. **comments** Table
```sql
comment_id           INTEGER PRIMARY KEY
referral_id          INTEGER (FK → referrals)
user_id              INTEGER (FK → users)
comment_text         TEXT
mentioned_users      TEXT (JSON array)
created_at           TIMESTAMP
```

#### 5. **audit_logs** Table
```sql
log_id               INTEGER PRIMARY KEY
referral_id          INTEGER (FK → referrals)
user_id              INTEGER (FK → users)
action               TEXT
details              TEXT
ip_address           TEXT
created_at           TIMESTAMP
```

#### 6. **notifications** Table
```sql
notification_id      INTEGER PRIMARY KEY
user_id              INTEGER (FK → users)
referral_id          INTEGER (FK → referrals)
task_id              INTEGER (FK → tasks)
notification_type    TEXT (ASSIGNMENT/STATUS_UPDATE/DELAYED_REFERRAL/FOLLOW_UP_REQUEST)
message              TEXT
is_read              INTEGER (0/1)
created_at           TIMESTAMP
```

### Relationships
```
users (1) ──< (many) referrals (created_by)
users (1) ──< (many) referrals (assigned_to)
referrals (1) ──< (many) tasks
referrals (1) ──< (many) comments
users (1) ──< (many) tasks (assigned_to)
users (1) ──< (many) tasks (created_by)
users (1) ──< (many) comments
users (1) ──< (many) audit_logs
users (1) ──< (many) notifications
```

---

## 🔌 API Integration

### Groq API (LLaMA 3-70B)

#### Configuration
```python
from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
model = "llama-3.1-70b-versatile"
```

#### Functions

**1. Summarize Case**
```python
def summarize_case(case_text: str) -> str:
    """
    Generate concise clinical summary
    Input: Raw referral text
    Output: 150-200 word summary
    """
```

**2. Detect Department**
```python
def detect_department(symptoms: str, diagnosis: str) -> Dict:
    """
    Suggest appropriate department
    Returns: {
        'department': str,
        'confidence': float,
        'reasoning': str
    }
    """
```

**3. Analyze Urgency**
```python
def analyze_urgency(vitals: str, symptoms: str) -> Dict:
    """
    Assess priority level
    Returns: {
        'priority': str,
        'reasoning': str
    }
    """
```

#### Rate Limits
- Check Groq documentation for current limits
- Implement retry logic for failed requests
- Cache results when appropriate

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Login Problems
**Symptom**: Can't login with credentials

**Solutions**:
- Check username/password spelling
- Verify database is initialized
- Run: `python app/utils/init_data.py`
- Check console for errors

#### 2. OCR Not Working
**Symptom**: "Tesseract not found" error

**Solutions**:
- Install Tesseract OCR
- Windows: Add to PATH
- Update pytesseract path in code
- Restart application

#### 3. AI Functions Failing
**Symptom**: "API key error" or timeout

**Solutions**:
- Check .env file has GROQ_API_KEY
- Verify API key is valid
- Test internet connection
- Check Groq service status

#### 4. Database Errors
**Symptom**: "Database is locked" or corruption

**Solutions**:
- Close all app instances
- Delete database file
- Re-run init_data.py
- Check file permissions

#### 5. Notifications Not Showing
**Symptom**: No notifications in panel

**Solutions**:
- Check user role (some notifications role-specific)
- Refresh page (st.rerun())
- Verify notification creation in code
- Check database notifications table

#### 6. Scheduler Not Running
**Symptom**: No delayed alerts for HOD

**Solutions**:
- Check console for scheduler start message
- Verify scheduler initialization in main.py
- Check for thread errors
- Restart application

#### 7. Page Not Found
**Symptom**: "Page not found" error

**Solutions**:
- Check navigation routing in main.py
- Verify page file exists
- Check import paths
- Clear browser cache

#### 8. Slow Performance
**Symptom**: UI lags or freezes

**Solutions**:
- Reduce data fetch size
- Optimize database queries
- Clear old notifications
- Use pagination for large datasets
- Check system resources

---

## 📞 Support & Maintenance

### Regular Maintenance

**Daily**:
- Monitor application logs
- Check for failed API calls
- Review delayed referrals

**Weekly**:
- Archive old notifications
- Backup database
- Review audit logs
- Check disk space

**Monthly**:
- Update dependencies
- Review user feedback
- Optimize database
- Generate usage reports

### Backup Procedure
```powershell
# Backup database
copy database\referral_system.db database\backup\referral_system_YYYYMMDD.db

# Automated backup script (create backup.ps1):
$date = Get-Date -Format "yyyyMMdd"
Copy-Item "database\referral_system.db" "database\backup\referral_system_$date.db"
```

### Update Procedure
```powershell
# 1. Backup current installation
# 2. Pull latest changes
git pull origin main

# 3. Update dependencies
pip install -r requirements.txt --upgrade

# 4. Run migrations (if any)
# Check for migration scripts

# 5. Restart application
streamlit run app/main.py
```

---

## 🚀 Future Enhancements

### Planned Features
1. **SMS/Email Notifications**
2. **Mobile App Integration**
3. **Voice Notes for Referrals**
4. **Advanced Analytics Dashboard**
5. **Patient Portal**
6. **Integration with HIS/EMR**
7. **Multi-language Support**
8. **Telemedicine Integration**
9. **Automated Report Generation**
10. **Machine Learning Predictions**

---

## 📄 License & Credits

### Technology Credits
- **Streamlit**: Open-source app framework
- **Groq**: LLM API provider
- **Tesseract**: OCR engine
- **SQLite**: Database engine
- **Plotly**: Visualization library

### Project Information
- **Version**: 1.0.0
- **Last Updated**: November 5, 2025
- **Built with**: ❤️ and ☕

---

## 📚 Additional Resources

### Documentation
- Streamlit Docs: https://docs.streamlit.io
- Groq API Docs: https://console.groq.com/docs
- Tesseract Wiki: https://github.com/tesseract-ocr/tesseract/wiki
- Python Docs: https://docs.python.org/3/

### Learning Resources
- Streamlit Tutorials
- AI/ML Best Practices
- Healthcare IT Standards
- Database Optimization

---

**End of Documentation**

For questions or support, please refer to the troubleshooting section or check the application logs for detailed error messages.
