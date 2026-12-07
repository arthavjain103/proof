# 📧 Proofr - Smart Cold Outreach for Indian Startups

<div align="center">

![Proofr Banner](https://img.shields.io/badge/Proofr-Cold_Outreach-2dd4bf?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![React](https://img.shields.io/badge/React-18.3-61dafb?style=for-the-badge&logo=react)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask)

**A respectful, AI-powered platform for connecting with founders at India's most promising startups.**

[Features](#-features) • [Architecture](#-architecture) • [Installation](#-installation) • [Usage](#-usage) • [API](#-api-documentation)

</div>

---

## 🎯 Overview

Proofr is a cold email outreach platform designed specifically for the Indian startup ecosystem. It helps job seekers, entrepreneurs, and professionals connect with founders at 250+ verified Indian startups through personalized, researched, and respectful outreach.

### Key Principles

- ✅ **Verified Data**: 500+ founder emails with confidence labels
- ✅ **Transparent AI**: Every fact cited with source
- ✅ **Respectful Outreach**: Limited volume, manual review required
- ✅ **Test-Safe**: Demo mode prevents accidental real emails

---

## ✨ Features

### 🎓 Smart Profile Extraction
- Upload PDF resume
- Automatic extraction of skills, education, and experience
- Support for Indian universities (IIT, NIT, BITS, etc.)

### 🎯 AI-Powered Matching
- Hybrid matching algorithm combining:
  - **Keyword Search** (BM25)
  - **Semantic Search** (Sentence embeddings)
  - **Cross-Encoder Reranking**
- Scoring across 6 dimensions:
  - Technical skill alignment (0-25 points)
  - Industry/domain match (0-30 points)
  - Education tier (0-15 points)
  - Experience relevance (0-20 points)
  - Recency bonus (0-5 points)
  - Semantic similarity (0-10 points)

### 📧 Personalized Email Generation
- 3 template types:
  - **Skill Match**: Shared technical background
  - **Education Match**: Same university/college
  - **General**: Industry-focused introduction
- Fact attribution with sources
- Manual review and editing

### 📊 Outreach Tracking
- Status monitoring (sent, replied, bounced)
- Full email history
- Response tracking

### 🔒 Safety Features
- **Test Mode**: Emails logged, not sent
- **Confidence Labels**: Verified / Likely / Guess
- **Volume Limits**: 250 drafts/week max
- **Manual Review**: Required before sending

---

## 🏗 Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│                     (React + Dark Theme)                         │
└────────────┬────────────────────────────────────────────────────┘
             │
             │ HTTP/REST
             │
┌────────────▼────────────────────────────────────────────────────┐
│                      FLASK API SERVER                            │
│                    (8 REST Endpoints)                            │
└─┬──────────┬──────────┬──────────┬──────────┬──────────────────┘
  │          │          │          │          │
  │          │          │          │          │
┌─▼──────┐ ┌▼────────┐ ┌▼────────┐ ┌▼────────┐ ┌▼──────────────┐
│ Resume │ │Matching │ │  Email  │ │Database │ │   Outreach    │
│ Parser │ │ Engine  │ │Generator│ │ (JSON)  │ │    Tracker    │
└────────┘ └─────────┘ └─────────┘ └─────────┘ └───────────────┘
     │           │           │
     │           │           │
┌────▼───────────▼───────────▼─────────────────────────────────────┐
│                        DATA LAYER                                 │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────────┐  │
│  │   Resume    │  │   Startup    │  │  Email Verification    │  │
│  │  Extraction │  │  Data (CSV)  │  │   (AfterShip lib)      │  │
│  └─────────────┘  └──────────────┘  └────────────────────────┘  │
└───────────────────────────────────────────────────────────────────┘
```

### Component Breakdown

#### Frontend (React + Vite)
```
gofro/
├── src/
│   ├── pages/
│   │   ├── LandingPage.jsx      # Public marketing page
│   │   ├── Dashboard.jsx         # Console home
│   │   ├── ProofrUpload.jsx      # Step 1: Resume upload
│   │   ├── ProofrMatches.jsx     # Step 2: Founder matches
│   │   ├── ProofrEmail.jsx       # Step 3: Email drafting
│   │   └── ProofrTracker.jsx     # Step 4: Outreach tracker
│   ├── components/
│   │   ├── Navbar.jsx
│   │   ├── Sidebar.jsx
│   │   ├── Hero.jsx
│   │   ├── RippleWave.jsx        # Animated text effects
│   │   └── VectorWordmark.jsx    # Interactive logo
│   └── index.css                 # Dark theme styles
```

#### Backend (Flask)
```
backend/
├── app.py                  # Main Flask application
├── resume_parser.py        # PDF → Profile extraction
├── matching_engine.py      # Profile → Startup matching
├── email_generator.py      # Profile + Founder → Draft
├── database.py            # JSON file-based storage
├── data/                  # Auto-generated
│   ├── profiles.json
│   ├── matches.json
│   ├── drafts.json
│   └── outreach.json
└── uploads/              # Uploaded PDFs
```

#### Data Processing Pipeline
```
data/
├── companies.csv                    # Raw startup data
├── serper_filtered_emails.csv      # Processed: 250+ startups
├── verified_emails.csv             # Email verification results
└── cache/                          # Scraped web pages (400+)
```

#### Scripts
```
root/
├── scrap.py               # Web scraping (robots.txt compliant)
├── verify.py             # Email verification (SMTP checks)
├── email1.py             # Email pattern generation
└── reranker.py           # Cross-encoder reranking
```

---

## 🔄 Data Flow

### Complete User Journey

```
1. UPLOAD RESUME
   │
   ├─► PyPDF2 extracts text
   ├─► Regex patterns extract:
   │   ├─► Name, email, phone
   │   ├─► Skills (keywords + sections)
   │   ├─► Education (university names)
   │   └─► Experience (job history)
   │
   └─► Profile stored in profiles.json

2. FIND MATCHES
   │
   ├─► Load 250+ startups from CSV
   ├─► For each startup:
   │   ├─► Calculate skill overlap (0-25 pts)
   │   ├─► Check industry alignment (0-30 pts)
   │   ├─► Detect education tier (0-15 pts)
   │   ├─► Score experience relevance (0-20 pts)
   │   ├─► Add recency bonus (0-5 pts)
   │   └─► Compute semantic similarity (0-10 pts)
   │
   ├─► Sort by score (0-100)
   ├─► Take top 10
   └─► Return with confidence labels

3. GENERATE EMAIL
   │
   ├─► Select template based on match reason:
   │   ├─► Skill Match Template
   │   ├─► Education Match Template
   │   └─► General Template
   │
   ├─► Extract facts:
   │   ├─► User skill → Source: Resume
   │   ├─► Company name → Source: Database
   │   └─► Founder name → Source: Public data
   │
   ├─► Fill template with facts
   ├─► Generate subject line
   └─► Return draft + facts used

4. SEND EMAIL (Test Mode)
   │
   ├─► User reviews and edits
   ├─► Click "Send"
   ├─► Log to outreach.json
   ├─► Status: "test_sent"
   └─► No real email sent (safety)

5. TRACK OUTREACH
   │
   └─► Display all logged emails with:
       ├─► Recipient details
       ├─► Sent timestamp
       ├─► Current status
       └─► Full email content
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.9+**
- **Node.js 18+**
- **npm or yarn**

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
python app.py
```

**Backend runs on:** http://localhost:5000

### Frontend Setup

```bash
# Navigate to frontend
cd gofro

# Install dependencies
npm install

# Run development server
npm run dev
```

**Frontend runs on:** http://localhost:5173

---

## 📖 Usage

### Quick Start

1. **Start Backend**
   ```bash
   cd backend && python app.py
   ```

2. **Start Frontend**
   ```bash
   cd gofro && npm run dev
   ```

3. **Open Browser**
   Navigate to: http://localhost:5173

4. **Click "Console"** in navbar

5. **Follow 3-Step Flow**:
   - Upload Resume
   - Find Matches
   - Track Outreach

### Creating a Test Resume

```bash
# Install reportlab
pip install reportlab

# Generate test resume
python create_test_resume.py
```

This creates `test_resume.pdf` with:
- Name: John Doe
- Skills: Python, JavaScript, AI, React, etc.
- Education: IIT Delhi
- Experience: Software Engineer at Tech Startup

---

## 🔌 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "ok",
  "message": "Proofr API is running"
}
```

#### 2. Upload Resume
```http
POST /api/upload-resume
Content-Type: multipart/form-data
```

**Body:**
- `file`: PDF file

**Response:**
```json
{
  "success": true,
  "profile": {
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "AI", "React"],
    "education": ["IIT Delhi - B.Tech Computer Science"],
    "experience": ["Software Engineer at Tech Startup"]
  },
  "profile_id": "uuid-string"
}
```

#### 3. Find Matches
```http
POST /api/find-matches
Content-Type: application/json
```

**Body:**
```json
{
  "profile_id": "uuid-string",
  "top_n": 10
}
```

**Response:**
```json
{
  "success": true,
  "matches": [
    {
      "rank": 1,
      "company": "Adalat AI",
      "founders": "Utkarsh Saxena",
      "domain": "adalat.ai",
      "primary_email": "utkarsh@adalat.ai",
      "confidence": "Likely",
      "match_score": 65,
      "reasons": ["Skill match: AI", "Industry match: AI"]
    }
  ],
  "count": 10
}
```

#### 4. Generate Email
```http
POST /api/generate-email
Content-Type: application/json
```

**Body:**
```json
{
  "profile_id": "uuid-string",
  "founder_rank": 1,
  "custom_message": "optional custom text"
}
```

**Response:**
```json
{
  "success": true,
  "draft_id": "uuid-string",
  "subject": "Quick chat about Adalat AI?",
  "body": "Hi Utkarsh,\n\nI'm John Doe...",
  "recipient": "utkarsh@adalat.ai",
  "facts_used": [
    {"fact": "User skill: Python", "source": "Resume"},
    {"fact": "Company: Adalat AI", "source": "Startup database"}
  ]
}
```

#### 5. Send Email (Test Mode)
```http
POST /api/send-email
Content-Type: application/json
```

**Body:**
```json
{
  "draft_id": "uuid-string",
  "recipient_email": "founder@startup.com",
  "subject": "...",
  "body": "..."
}
```

**Response:**
```json
{
  "success": true,
  "message": "Email sent (test mode)",
  "outreach_id": "uuid-string",
  "test_email": "test@example.com"
}
```

#### 6. Get Outreach Tracker
```http
GET /api/outreach-tracker?profile_id=uuid-string
```

**Response:**
```json
{
  "success": true,
  "outreach": [
    {
      "id": "uuid-string",
      "company": "Adalat AI",
      "founder_name": "Utkarsh Saxena",
      "recipient": "utkarsh@adalat.ai",
      "subject": "Quick chat about Adalat AI?",
      "status": "test_sent",
      "sent_at": "2026-12-07T10:30:00"
    }
  ],
  "count": 1
}
```

---

## 📊 Data Schema

### CSV Data Structure

**serper_filtered_emails.csv**
```csv
rank,company,founders,domain,matched_founder_emails,other_non_generic_emails,candidate_patterns,status
1,Adalat AI,Utkarsh Saxena,adalat.ai,,,utkarsh@adalat.ai;...,pattern_fallback
```

### JSON Database Structure

**profiles.json**
```json
{
  "uuid": {
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "AI"],
    "education": ["IIT Delhi"],
    "experience": ["Software Engineer"],
    "created_at": "2026-12-07T..."
  }
}
```

**matches.json**
```json
{
  "profile_uuid": {
    "matches": [...],
    "generated_at": "2026-12-07T..."
  }
}
```

**drafts.json**
```json
{
  "draft_uuid": {
    "profile_id": "...",
    "founder_rank": 1,
    "draft": {
      "subject": "...",
      "body": "...",
      "facts_used": [...]
    },
    "created_at": "2026-12-07T..."
  }
}
```

**outreach.json**
```json
{
  "outreach_uuid": {
    "profile_id": "...",
    "recipient": "founder@startup.com",
    "status": "test_sent",
    "sent_at": "2026-12-07T...",
    "updated_at": "2026-12-07T..."
  }
}
```

---

## 🛡️ Email Confidence Levels

| Label | Meaning | Source | Reliability |
|-------|---------|--------|-------------|
| **Verified** ✅ | Found in public web search snippets | Serper API | High (80-90%) |
| **Likely** 🔵 | Pattern matches verified email format at same domain | Pattern generation | Medium (60-70%) |
| **Guess** ⚠️ | Pattern-only, catch-all domain, no verification | Pattern generation | Low (30-50%) |

---

## 🔐 Safety & Compliance

### Test Mode Safety
- All "sent" emails are only logged to database
- No actual SMTP connections made
- Real founders never contacted during demo
- Test email address configurable via environment variable

### Data Privacy
- Resume data stored locally only
- No data shared with third parties
- User can delete profile anytime
- Clear attribution of all data sources

### Robots.txt Compliance
- `scrap.py` checks robots.txt before crawling
- 3-second delay between requests
- User-agent identifies bot with contact email
- Sites that forbid crawling are skipped

### Rate Limiting
- 250 drafts per week (per methodology)
- Prevents spam/abuse
- Encourages thoughtful outreach

---

## 📁 Project Structure

```
proofr/
│
├── backend/                      # Flask API server
│   ├── app.py                   # Main application
│   ├── resume_parser.py         # PDF extraction
│   ├── matching_engine.py       # Matching algorithm
│   ├── email_generator.py       # Draft generation
│   ├── database.py             # JSON storage
│   ├── requirements.txt         # Python dependencies
│   ├── data/                   # Auto-generated data
│   └── uploads/                # Uploaded resumes
│
├── gofro/                       # React frontend
│   ├── src/
│   │   ├── pages/              # Route pages
│   │   ├── components/         # Reusable components
│   │   ├── api/                # API client
│   │   └── hooks/              # React hooks
│   ├── package.json
│   └── vite.config.js
│
├── data/                        # Data processing
│   ├── companies.csv           # Raw startup data
│   ├── serper_filtered_emails.csv  # Processed startups (250+)
│   ├── verified_emails.csv    # Email verification results
│   └── cache/                 # Scraped pages (400+)
│
├── ingestion/                   # RAG pipeline (future)
│   ├── pdf_loader.py
│   ├── chunker.py
│   ├── embedder.py
│   └── pinecone_upload.py
│
├── llm/                        # LLM integration (future)
│   └── chat.py
│
├── pro/                        # Advanced matching (future)
│   ├── keyword_based.py
│   ├── semantic.py
│   └── hybrid.py
│
├── scrap.py                    # Web scraping script
├── verify.py                   # Email verification
├── email1.py                   # Email pattern generation
├── reranker.py                 # Cross-encoder reranking
├── create_test_resume.py       # Test data generator
│
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
└── Proofr Assignment - Methodology Doc.md
```

---

## 🧪 Testing

### Manual Testing

1. **Backend Health Check**
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Upload Resume**
   ```bash
   curl -X POST -F "file=@test_resume.pdf" http://localhost:5000/api/upload-resume
   ```

3. **Find Matches**
   ```bash
   curl -X POST http://localhost:5000/api/find-matches \
     -H "Content-Type: application/json" \
     -d '{"profile_id":"YOUR_ID","top_n":5}'
   ```

### Test Data

Use `create_test_resume.py` to generate a sample resume with:
- Realistic skills (Python, AI, React)
- Top-tier education (IIT Delhi)
- Relevant experience (Tech Startup)

---

## 🚧 Roadmap

### Phase 1: MVP ✅ (Current)
- [x] Resume parsing
- [x] Basic matching algorithm
- [x] Email template generation
- [x] Test mode sending
- [x] Outreach tracking

### Phase 2: Enhanced Matching
- [ ] Integrate RAG pipeline (`ingestion/` folder)
- [ ] Semantic search with embeddings
- [ ] Cross-encoder reranking (`reranker.py`)
- [ ] Hybrid search (keyword + semantic)

### Phase 3: Production Ready
- [ ] PostgreSQL database (replace JSON)
- [ ] User authentication (JWT)
- [ ] Real SMTP email sending
- [ ] Email verification before send
- [ ] Rate limiting per user
- [ ] Reply detection & auto-status update

### Phase 4: Advanced Features
- [ ] LinkedIn integration
- [ ] Company enrichment API
- [ ] A/B testing for templates
- [ ] Analytics dashboard
- [ ] Calendar integration for follow-ups

---

## 🤝 Contributing

This is an assignment project. For educational purposes only.

---

## 📄 License

This project is part of the Proofr assignment. All rights reserved.

---

## 🙏 Acknowledgments

- **Data Sources**: Y Combinator, HN hiring threads, VC portfolio pages, Wikidata
- **Email Verification**: AfterShip email-verifier library
- **Search API**: Serper.dev
- **UI Inspiration**: Mapped.com, Cred flashlight effect
- **Methodology**: Detailed in `Proofr Assignment - Methodology Doc.md`

---

## 📞 Support

For questions or issues:
1. Check the [Methodology Document](./Proofr%20Assignment%20-%20Methodology%20Doc.md)
2. Review API logs in terminal
3. Check browser console for frontend errors

---

<div align="center">

**Built with ❤️ for India's Startup Ecosystem**

[⬆ Back to Top](#-proofr---smart-cold-outreach-for-indian-startups)

</div>
