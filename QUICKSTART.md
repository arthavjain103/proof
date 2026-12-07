# 🚀 Proofr - Quick Start Guide

## Complete 5-Step Flow Implementation

Your Proofr platform is now fully integrated with your existing dark theme!

## 🎯 What's Implemented

### **Frontend (React + Your Dark Theme)**
- ✅ **Step 1: Upload Resume** - PDF upload with profile extraction
- ✅ **Step 2: Find Matches** - Ranked list of 250+ founders with match scores
- ✅ **Step 3: Profile View** - Detailed founder info (embedded in matches)
- ✅ **Step 4: Email Generation** - Personalized drafts with facts
- ✅ **Step 5: Outreach Tracker** - Track all sent emails

### **Backend (Flask API)**
- ✅ Resume parsing from PDF
- ✅ Matching engine with scoring
- ✅ Email generation with templates
- ✅ Test-mode sending (logs only)
- ✅ Outreach tracking

## 🏃 Run the Full Stack

### Terminal 1: Backend API

```powershell
cd "c:\Users\Arthav jain\Downloads\proofr\backend"
pip install -r requirements.txt
python app.py
```

**Backend runs on:** http://localhost:5000

### Terminal 2: Frontend

```powershell
cd "c:\Users\Arthav jain\Downloads\proofr\gofro"
npm run dev
```

**Frontend runs on:** http://localhost:5173

## 📱 Test the Complete Flow

### 1. Open Frontend
Navigate to: http://localhost:5173

### 2. Go to Console
Click "Console" in the navbar → You'll see the Proofr Dashboard

### 3. Upload Resume
- Click "1. Upload Resume" in sidebar
- Upload a PDF resume (create a test one if needed)
- Profile is extracted automatically
- You'll be redirected to matches

### 4. View Matches
- See 10 ranked founders
- Match scores, reasons, email confidence
- Click "Generate Email" on any founder

### 5. Review Email
- See personalized draft
- Facts used are shown transparently
- Edit if needed
- Click "Send Email (Test)"

### 6. Track Outreach
- Automatically redirected to tracker
- See all sent emails
- Status tracking

## 🎨 Your Dark Theme Preserved

All pages use your existing CSS:
- Dark gradient background
- Accent color: `--accent` (teal)
- Card styling from `index.css`
- Stat cards, buttons, badges
- Same typography (Inter + JetBrains Mono)

## 📊 Sidebar Navigation

Updated to show Proofr workflow:
1. **Dashboard** - Overview and quick start
2. **1. Upload Resume** - Upload PDF
3. **2. Find Matches** - View ranked founders
4. **3. Track Outreach** - See sent emails
5. Email template, Monitoring, Queues (kept for future use)

## 🔄 Data Flow

```
User uploads resume.pdf
    ↓
Backend extracts: name, skills, education, experience
    ↓
Matching engine scores 250+ startups from CSV
    ↓
Top 10 returned with:
  - Match score (0-100)
  - Reasons (skill match, education, industry)
  - Email confidence (Verified/Likely/Guess)
    ↓
User selects founder → Email generated
    ↓
3 templates: skill match, education match, general
    ↓
Facts shown: skill, company, founder name (with sources)
    ↓
User reviews + edits → "Sends" (test mode - logged only)
    ↓
Outreach tracker shows all emails + status
```

## 🎯 Key Features

### Profile Extraction
- Name, email, phone
- Education (universities detected)
- Skills (technical keywords + skills section)
- Experience (job history)

### Matching Algorithm
- **Skill matching** (15 pts): User skills vs company domain
- **Industry alignment** (20 pts): AI, Fintech, SaaS, etc.
- **Education** (10 pts): IIT, NIT, etc. detection
- **Experience** (15 pts): Startup background keywords
- **Location bonus** (5 pts): India-based implicit

### Email Templates
1. **Skill Match**: "noticed we share a background in {skill}"
2. **Education Match**: "As a fellow {university} alum"
3. **General**: "exploring opportunities in India's startup ecosystem"

### Confidence Labels
- **Verified** ✅: Found in web search snippets
- **Likely** 🔵: Pattern matches verified format
- **Guess** ⚠️: Pattern-only, no verification

## 🔒 Safety Features

- ✅ **Test mode only** - Real founders never emailed
- ✅ **Facts attribution** - Every fact shows source
- ✅ **Manual review** - User must review before sending
- ✅ **Confidence labels** - Clear email reliability
- ✅ **250 drafts/week limit** (per methodology)

## 📂 File Structure

```
proofr/
├── backend/
│   ├── app.py              # Flask API (8 endpoints)
│   ├── resume_parser.py    # PDF → Profile
│   ├── matching_engine.py  # Profile → Matches
│   ├── email_generator.py  # Founder → Draft
│   ├── database.py         # JSON file storage
│   └── data/               # profiles.json, matches.json, etc.
│
├── gofro/                  # Your existing frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx       # Updated
│   │   │   ├── ProofrUpload.jsx    # NEW
│   │   │   ├── ProofrMatches.jsx   # NEW
│   │   │   ├── ProofrEmail.jsx     # NEW
│   │   │   └── ProofrTracker.jsx   # NEW
│   │   ├── components/
│   │   │   ├── Sidebar.jsx         # Updated
│   │   │   └── [all your existing components]
│   │   └── App.jsx                 # Updated routes
│   └── index.css                   # Your theme (unchanged)
│
└── serper_filtered_emails.csv     # 250+ startups
```

## 🎬 Demo Script

1. **Start both servers** (backend + frontend)
2. **Open** http://localhost:5173/console
3. **Upload** a test resume PDF
4. **Wait** ~2-3 seconds for extraction
5. **See** profile details (name, skills, education)
6. **Auto-redirect** to matches page
7. **View** 10 ranked founders with scores
8. **Click** "Generate Email" on #1 match
9. **Review** personalized draft with facts
10. **Click** "Send Email (Test)"
11. **See** success message
12. **Go to** tracker
13. **View** sent email in outreach list

## 🐛 Troubleshooting

### Backend not connecting
- Check: `python app.py` is running
- Check: Port 5000 is not in use
- Check: `serper_filtered_emails.csv` exists

### Frontend errors
- Check: `npm run dev` is running
- Check: Port 5173 is not in use
- Check: Browser console for errors

### No matches found
- Check: Resume has extractable skills
- Check: Backend logs for matching scores
- Check: CSV file loaded correctly

### CORS errors
- Backend already has CORS enabled
- If issues persist, check Flask-CORS setup

## 📈 Next Steps

### For Production:
1. Replace JSON database with PostgreSQL
2. Add user authentication (JWT)
3. Implement real SMTP email sending
4. Add rate limiting per user
5. Set up monitoring & logging
6. Deploy to cloud (backend + frontend)

### For Demo:
Everything works as-is! Just make sure:
- Backend running on 5000
- Frontend running on 5173
- Test PDF resume ready

## 🎉 You're Ready!

Your complete Proofr platform is now live with your dark theme intact. The 5-step workflow from the methodology doc is fully implemented!

**Start Testing:** http://localhost:5173/console
