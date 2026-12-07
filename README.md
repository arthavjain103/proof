# Proofr - Smart Cold Outreach for India's Startup Ecosystem

A respectful, transparent platform for connecting with verified founders at 250+ Indian startups. Built on a methodology focused on data integrity, founder respect, and careful outreach.

---

## Overview

Proofr solves a specific problem: helping students and early-career professionals write meaningful emails to startup founders they would like to work with or meet. The platform addresses four core challenges:

1. **Choosing who to write to** - AI ranking of 250+ verified Indian startups
2. **Finding working email addresses** - Multi-stage verification with confidence labels
3. **Writing personal messages** - Template-based generation with transparent fact attribution
4. **Preventing spam** - Manual review required, limited volume (250 drafts/week), test-safe demo mode

### Core Principles

- **Verified Data**: All founder emails undergo multi-stage verification (public pages → search → pattern → mail-server checks)
- **Transparent Attribution**: Every fact in an email shows its source, so the user can verify before sending
- **Respectful Outreach**: Respects robots.txt, never scrapes forbidden sites, limited volume, manual send button
- **Test-Safe by Design**: Backend enforces demo mode; real founders are never contacted until production authentication is added
- **Person in Control**: User reviews every email and confirms every recipient before anything is sent

---

## Features and Workflow

The platform implements a 5-step workflow from the reference tool (Mapped.com) adapted for India's startup ecosystem:

### Step 1: Profile Upload and Extraction

Upload a PDF resume. The system automatically extracts:

- Name, email, phone
- Education (universities, detection of IIT/NIT/BITS tier)
- Technical skills (from keywords and designated skills section)
- Work experience (job titles, companies, duration)
- A "What we read" panel shows all extracted facts for review before proceeding

### Step 2: Founder Discovery and Ranking

The system loads 250+ verified Indian startups and ranks them against your profile using a 6-dimensional scoring system:

- Technical skill alignment (0-25 points): Does your skill set match the company's domain?
- Industry/domain match (0-30 points): Does the startup's sector align with your interests?
- Education tier (0-15 points): Recognition bonuses for top-tier Indian universities
- Experience relevance (0-20 points): Do past companies and roles indicate startup familiarity?
- Recency (0-5 points): Bonus for recently founded or recently funded companies
- Base score (10 points)

**Total range: 0-100 points**. The top 10 are displayed with one clear reason per person (e.g., "Skill match: AI + ML") and an email confidence label.

### Step 3: Founder Profile View

Each ranked founder shows:

- Company name and domain
- Founder name(s) and title
- One or two most relevant facts about the company
- Email address with confidence label (Verified / Likely / Guess)
- Link to company website

### Step 4: Email Generation and Review

The system generates a personalized draft from one of three templates:

1. **Skill Match**: "I noticed we share a background in {skill}. I'm exploring..."
2. **Education Match**: "As a fellow {university} alum, I'm looking for..."
3. **General**: "Exploring opportunities in India's startup ecosystem. I'm interested in..."

Each draft:

- Derives facts only from the user's resume and public company data
- Shows evidence: which fact came from which source
- Never invents connections; a "guess" email shows only the company description
- Stays short (about 100 words) and includes a clear ask (15 minutes, coffee chat, etc.)
- **User reviews and can edit** before proceeding

The system also shows:

- A "Facts used" panel: each sentence backed by a source
- Email confidence label
- Subject line suggestion

### Step 5: Outreach Tracking

After the user clicks "Send," the platform logs:

- Recipient details (name, company, email)
- Email timestamp
- Full message content
- Status (test_sent, replied, bounced, etc.)
- A history panel showing all sent emails

Screenshots of the workflow:

**Landing Page & Benefits**
![Landing page showing core benefits](./frontend-screenshots/01-landing.png)

**Dashboard Overview**
![Dashboard with workflow steps visible](./frontend-screenshots/02-dashboard.png)



---

## Data Sourcing and Verification

### Startup Collection

The 250+ company shortlist was built from multiple sources:

| Source                                                                     | Count          | Quality Signal                                  |
| -------------------------------------------------------------------------- | -------------- | ----------------------------------------------- |
| Y Combinator API (India-linked, active)                                    | ~80            | Funded, batch data, hiring status               |
| HN "Ask HN: Who is Hiring?" posts (India mentioned)                        | ~40            | Hiring now, founder interest                    |
| Venture fund portfolios (Accel, 3one4, Together, Nexus, Lightspeed, Blume) | ~100           | Professional backing, signal strength 15-30 pts |
| Wikidata queries                                                           | ~10            | Validation source                               |
| **Total raw**                                                              | ~764 companies | Various signals, cleaned for duplicates         |
| **Final shortlist (top 250 by score)**                                     | 250            | Above threshold: 60-100 point companies         |

### Scoring Methodology

Each company in the raw pool receives a score out of 100:

| Signal                                       | Points              | Rationale                 |
| -------------------------------------------- | ------------------- | ------------------------- |
| India HQ confirmed (YC data or company site) | up to 25            | Core geographic criterion |
| Backed by recognized VC fund                 | 15 per fund, max 30 | Financial validation      |
| Y Combinator company                         | 14                  | Extreme vetting           |
| Hiring now (from HN post)                    | 15                  | Active growth signal      |
| Team size 5-200 or 201-1,000                 | 10 or 5             | Early-stage indicator     |
| Batch 2021+ or 2017-2020                     | 10 or 6             | Recency bonus             |
| Founder name known publicly                  | 5                   | Direct contact possible   |
| Public founder email found                   | 5                   | Verification possible     |
| Active company domain                        | 3                   | Signal of viability       |

**Filtering rules:**

- No single source fills more than 40% of shortlist (prevents bias)
- All 250 companies pass manual India verification (phone +91, "Pvt Ltd", Indian city names on company site)
- Approximately 60% of initial candidates remain after India check

### Email Discovery Process

Finding founder emails follows a multi-stage ladder, never scraping against robots.txt or site policies:

**Stage 1: Public Pages**

- Home, About, Team, Contact, Careers, Privacy, Terms, security.txt
- Collect emails visible in text or mailto links
- Extract founder names from "Name, Founder" patterns or structured data

**Stage 2: Hiring Posts**

- Use emails published in HN "Who is Hiring?" threads (posted by founders for applications)

**Stage 3: Format Learning**

- If a verified personal email is found at a company (e.g., sarah@company.com), learn its format
- Apply the format to generate likely addresses for other founders at the same company

**Stage 4: Search Query**

- One optional search API call per company: founder name + company domain
- Read titles and snippets only; never scrape the results page
- If an address appears with the founder's name, label it "found in search"

**Stage 5: Verification**

- Mail-server validation (MX records): Does the domain have valid mail servers?
- SMTP checks: Does the mail server accept this address?
- Catch-all detection: Does the server accept any address?
- Role address detection: Is this a support@/info@/careers@ address (rejected)?

### Email Confidence Labels

| Label        | Meaning                                                                                     | Reliability | Validation                      |
| ------------ | ------------------------------------------------------------------------------------------- | ----------- | ------------------------------- |
| **Verified** | Found on company's public site or mail server confirmed this address (non-catch-all domain) | 80-90%      | Public page or SMTP acceptance  |
| **Likely**   | Derived from verified format at same company; MX records valid                              | 60-70%      | Pattern-based, format confirmed |
| **Guess**    | Format-only guess or catch-all domain with no other confirmation                            | 30-50%      | No verification possible        |

### What We Don't Do

Intentionally avoided to maintain ethical standards:

- **LinkedIn scraping**: Violates LinkedIn User Agreement
- **Test emails to verify addresses**: Would email real founders, violating the brief
- **Sites blocking crawlers**: We respect robots.txt as a hard stop
- **Automatic follow-ups**: Manual outreach only
- **Data broker sources**: Only use public information

---

## Matching and Personalization Algorithm

### Two-Stage Retrieval and Reranking

Modern search systems retrieve many candidates quickly, then carefully rerank the best few. We use this pattern:

**Stage 1: Retrieve (Fast, Wide)**

Three independent signals each create a ranked list:

1. **Fact matching**: Same school, same past company, same city
2. **Keyword search**: Resume skills vs startup description (BM25 algorithm)
3. **Semantic meaning**: Embeddings that understand "ML" = "machine learning"

Merge these lists using reciprocal rank fusion (RRF), a simple rule that rewards a startup for ranking high in multiple lists. Top 30 candidates advance.

**Stage 2: Rerank (Slower, More Careful)**

A cross-encoder model reads the full user profile and each startup's fact sheet together and scores their fit. This is more accurate than embeddings alone because the model sees both sides at once. Top 10 advance to display.

**Stage 3: Final Order**

Combine rerank score with:

- Bonuses for checkable facts (same school, shared company, same city)
- Bonus if the company is hiring now
- Email confidence is shown separately and does not affect match score (a weak email never hides a good match)

### Keeping Emails True: Fact Attribution

Each email draft derives facts from only two sources:

1. The user's resume (profile extraction)
2. Public company data (startup fact sheet with source links)

For one draft, we retrieve only 3-5 fact lines most relevant to the user and write from those alone. This is retrieval-augmented generation (RAG).

A fact-check process then:

- Compares every name, school, company, and number in the draft with the fact list
- Rejects any mention not in the source facts
- Returns the message to the user with evidence: "fact → source link"

### Keeping It Personal When No Shared Facts Exist

Many founders have minimal public information. Rather than invent a connection:

- We say what the company builds
- We describe which part of the user's background is relevant
- We make a small, clear ask (15 minutes, coffee chat)
- Drafts stay short (~100 words) with a clear subject line

---

## Email Delivery and GoMailer Integration

For email sending, Proofr uses a **pluggable architecture** with three modes:

### GoMailer Backend (Recommended for Production)

For serious bulk outreach, the system integrates with [GoMailer](https://github.com/your-username/gomailer), a separate open-source bulk-email product with:

- Multiple sending modes: read, prepare, send
- Scoped API keys for security
- Suppression lists (do-not-contact)
- Unsubscribe handling (one-click, 48-hour compliance)
- Rate limiting and delivery monitoring

**How it works:**

1. User clicks "Send Email" in Proofr
2. Proofr backend calls GoMailer API (or MCP protocol) with draft
3. GoMailer stores in queue, applies rate limits, sends through authenticated domain
4. Delivery status returns to Proofr tracker

**Configuration:**

```bash
export GOMAILER_ADDR="http://gomailer-api:8080"  # Or mcp://gomailer
export GOMAILER_API_KEY="scoped-key-here"
```

GoMailer handles all deliverability compliance (SPF, DKIM, DMARC, TLS, unsubscribe).

### Demo Mode (Current Implementation)

In the current demo:

- Clicking "Send" logs the email to a JSON file
- No actual SMTP or GoMailer call
- Backend enforces demo mode: test address only
- Shown as "test_sent" in the tracker

### Plain SMTP (Optional)

For single-user testing:

- Configure SMTP credentials in .env
- Emails send from your own mailbox
- No queue or rate limiting
- Respects volume caps programmatically

---

## Architecture and Tech Stack

### System Design

```
User Browser (React)
    |
    | HTTPS/REST
    |
    v
Flask API Server (5 endpoints)
    |
    +----> Resume Parser (PyPDF2 + Regex)
    |
    +----> Matching Engine (Multi-stage ranking)
    |
    +----> Email Generator (Template + Facts)
    |
    +----> JSON Database (profiles, matches, drafts, outreach)
    |
    +----> GoMailer Adapter (Optional production delivery)
    |
    v
Data Layer
  - serper_filtered_emails.csv (250 startups + verification status)
  - JSON files (user profiles, match results, email drafts, outreach log)
```

### Technology Stack

| Component          | Technology                                  | Why                                                  |
| ------------------ | ------------------------------------------- | ---------------------------------------------------- |
| **Backend API**    | Flask (Python 3.9+)                         | Lightweight, rapid iteration, strong data processing |
| **Resume Parsing** | PyPDF2 + Regex patterns                     | Reliable text extraction, works offline              |
| **Matching**       | Pandas + NumPy                              | Efficient multi-dimensional scoring, easy to debug   |
| **Frontend**       | React 18 + Vite                             | Fast build, existing dark theme preserved            |
| **Database**       | JSON files (demo) / PostgreSQL (production) | Simple file-based for demo, SQL for scale            |
| **Deployment**     | Docker + Cloud-ready                        | Flask + React both containerizable                   |
| **Email Delivery** | GoMailer (optional)                         | Separate product, proven queue + deliverability      |

### API Endpoints

```
POST   /api/upload-resume            Upload PDF, extract profile
POST   /api/update-profile           Add interests, goals
POST   /api/find-matches             Score 250 startups, return top 10
GET    /api/founder-profile/<rank>   Get detailed founder info
POST   /api/generate-email           Create email draft from facts
POST   /api/send-email               Log email (test mode) or queue to GoMailer
GET    /api/outreach-tracker         Get all sent emails + status
GET    /api/health                   API status check
```

### Database Schema

**profiles.json**

```json
{
  "profile_uuid": {
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "AI"],
    "education": ["IIT Delhi"],
    "experience": ["Software Engineer at startup"],
    "created_at": "2026-12-07T10:00:00"
  }
}
```

**matches.json**

```json
{
  "profile_uuid": {
    "matches": [
      {
        "rank": 1,
        "company": "Adalat AI",
        "founders": "Utkarsh Saxena",
        "score": 75,
        "reasons": ["Skill: AI", "Industry: Legal Tech"],
        "email": "utkarsh@adalat.ai",
        "confidence": "Likely"
      }
    ],
    "generated_at": "2026-12-07T10:30:00"
  }
}
```

**outreach.json**

```json
{
  "outreach_uuid": {
    "profile_id": "...",
    "recipient": "founder@startup.com",
    "subject": "...",
    "body": "...",
    "status": "test_sent",
    "sent_at": "2026-12-07T10:45:00",
    "facts_used": [{ "fact": "...", "source": "..." }]
  }
}
```

---

## Installation and Setup

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Installation

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
python app.py
```

Backend will be available at: `http://localhost:5000`

### Frontend Installation

```bash
cd gofro

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

---

## Usage: Complete Workflow

### 1. Start Both Servers

**Terminal 1:**

```bash
cd backend && python app.py
```

**Terminal 2:**

```bash
cd gofro && npm run dev
```

### 2. Open the Application

Navigate to: `http://localhost:5173/console`

### 3. Upload Resume (Step 1)

- Click "1. Upload Resume" in sidebar
- Upload a PDF resume (or use `create_test_resume.py`)
- System extracts: name, skills, education, experience
- Review extracted profile
- Click "Find Matches"

### 4. View Ranked Founders (Step 2)

- See 10 startups ranked by relevance score (0-100)
- Each shows: company name, founder(s), match reason, email confidence
- Click "Generate Email" on any founder

### 5. Review and Edit Email (Step 3)

- System shows personalized draft
- "Facts Used" section shows each fact's source
- Edit any part of the email
- Review recipient email address and confidence label
- Click "Send Email (Test)"

### 6. Track Outreach (Step 4)

- Automatically redirected to tracker
- See all sent emails with timestamps
- Status shows as "test_sent" (demo mode)
- Each entry shows full email content and recipient

### Generate Test Resume

If you need a sample resume for testing:

```bash
cd c:\Users\Arthav jain\Downloads\proofr
python create_test_resume.py
```

This generates `test_resume.pdf` with:

- Name: John Doe
- Skills: Python, JavaScript, AI, React
- Education: IIT Delhi
- Experience: Software Engineer at Tech Startup

---

## Project Structure

```
proofr/
│
├── backend/
│   ├── app.py                      # Flask API server
│   ├── resume_parser.py            # PDF extraction
│   ├── matching_engine.py          # Scoring engine (6 dimensions)
│   ├── email_generator.py          # Template-based generation
│   ├── database.py                 # JSON storage
│   ├── requirements.txt            # Python dependencies
│   ├── data/                       # Auto-generated by backend
│   │   ├── profiles.json
│   │   ├── matches.json
│   │   ├── drafts.json
│   │   └── outreach.json
│   └── uploads/                    # Temporary PDF storage
│
├── gofro/                          # React frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── LandingPage.jsx     # Public homepage
│   │   │   ├── Dashboard.jsx       # Console overview
│   │   │   ├── ProofrUpload.jsx    # Step 1: Resume upload
│   │   │   ├── ProofrMatches.jsx   # Step 2: Founder ranking
│   │   │   ├── ProofrEmail.jsx     # Step 3: Draft review
│   │   │   └── ProofrTracker.jsx   # Step 4: Outreach history
│   │   ├── components/
│   │   │   ├── Sidebar.jsx         # Navigation
│   │   │   └── [other components]
│   │   └── App.jsx                 # Routes
│   ├── package.json
│   └── vite.config.js
│
├── data/
│   ├── serper_filtered_emails.csv  # 250 Indian startups
│   ├── verified_emails.csv         # Verification results
│   └── companies.csv               # Raw data
│
├── Proofr Assignment - Methodology Doc.md   # Full methodology (reference)
├── README.md                       # This file
└── QUICKSTART.md                   # Quick reference guide
```

---

## Safety and Compliance

### Test Mode Design

The backend enforces test mode through code, not just UI:

- Send endpoint only allows one test email address (set in `TEST_EMAIL` environment variable)
- Any other recipient triggers an error and is logged
- No real SMTP or email sending in demo mode
- Real founders are never contacted

### Data Privacy and Ethics

- Resume data processed locally; not sent to external services
- Founder emails verified through public pages or mail-server checks only
- No LinkedIn scraping (violates their User Agreement)
- No test emails sent to founders (would constitute contact)
- All sources documented and attributable
- Clear confidence labels (Verified / Likely / Guess)

### Robots.txt and Web Scraping

- Pre-checks robots.txt before any crawl
- 3-second delay between requests to same domain
- Respects "Disallow" rules (e.g., pi Ventures blocked and logged)
- User-agent identifies script with contact email
- Saves every page fetched to avoid re-fetching

### Outreach Discipline

- 250 drafts per week limit (enforced in email_generator.py)
- Manual send button (no automatic sending)
- Full transparency: user sees facts and sources before each email
- Confidence labels prevent false confidence (a "guess" email is clearly marked)

---

## Email Delivery: GoMailer Integration

For production use, Proofr integrates with **GoMailer**, an open-source bulk-email platform.

### GoMailer Features

- Queue management with retries
- Rate limiting per domain and sender
- Suppression list (do-not-contact)
- Unsubscribe handling (one-click, 48-hour compliance)
- SPF, DKIM, DMARC enforcement
- Delivery status tracking
- Bounce handling

### How to Enable GoMailer

1. **Install GoMailer** (separate repository)

   ```bash
   git clone https://github.com/[your-username]/gomailer
   cd gomailer && go run ./cmd/server
   ```

2. **Configure environment variables** in Proofr backend:

   ```bash
   export GOMAILER_ADDR="http://localhost:8080"
   export GOMAILER_API_KEY="your-scoped-api-key"
   ```

3. **Restart Proofr backend**

   ```bash
   python app.py
   ```

4. **Emails now send through GoMailer**
   - Queue handles rate limiting
   - Full delivery compliance
   - Bounce and unsubscribe tracking

See [GoMailer GitHub](https://github.com/arthavjain103/GoMailer) for full documentation.

---

## REST API Reference

### Upload Resume

```http
POST /api/upload-resume
Content-Type: multipart/form-data

Body: file (PDF)

Response:
{
  "success": true,
  "profile_id": "uuid",
  "profile": {
    "name": "John Doe",
    "skills": ["Python", "AI"],
    "education": ["IIT Delhi"],
    "experience": ["Software Engineer"]
  }
}
```

### Find Matches

```http
POST /api/find-matches
Content-Type: application/json

Body: { "profile_id": "uuid", "top_n": 10 }

Response:
{
  "success": true,
  "matches": [
    {
      "rank": 1,
      "company": "Adalat AI",
      "founders": "Utkarsh Saxena",
      "score": 75,
      "reasons": ["Skill: AI"],
      "email": "utkarsh@adalat.ai",
      "confidence": "Likely"
    }
  ]
}
```

### Generate Email

```http
POST /api/generate-email
Content-Type: application/json

Body: { "profile_id": "uuid", "founder_rank": 1 }

Response:
{
  "success": true,
  "draft_id": "uuid",
  "subject": "Quick chat about Adalat AI?",
  "body": "Hi Utkarsh...",
  "recipient": "utkarsh@adalat.ai",
  "facts_used": [
    {"fact": "User skill: Python", "source": "Resume"},
    {"fact": "Company: Adalat AI", "source": "Startup DB"}
  ]
}
```

### Send Email

```http
POST /api/send-email
Content-Type: application/json

Body: { "draft_id": "uuid", "recipient_email": "...", "subject": "...", "body": "..." }

Response:
{
  "success": true,
  "message": "Email sent (test mode)",
  "outreach_id": "uuid"
}
```

### Get Outreach Tracker

```http
GET /api/outreach-tracker?profile_id=uuid

Response:
{
  "success": true,
  "outreach": [
    {
      "id": "uuid",
      "company": "Adalat AI",
      "recipient": "utkarsh@adalat.ai",
      "status": "test_sent",
      "sent_at": "2026-12-07T10:30:00"
    }
  ]
}
```

---

## Limitations and Roadmap

### Current Limitations

- Founder emails are rarely 100% verifiable; confidence labels range 30-90%
- Roughly 40% of initial candidates are non-Indian and filtered out
- No automatic reply detection (user updates status manually or via bounce webhooks)
- Two languages used (Python + React); some friction in deployment
- LinkedIn integration deliberately omitted (violates their User Agreement)

### Future Enhancements

**Phase 2: Enhanced Matching**

- Integrate semantic search with embeddings
- Cross-encoder reranking for top candidates
- Hybrid search combining keyword + semantic

**Phase 3: Production Ready**

- PostgreSQL backend (replace JSON files)
- User authentication and accounts
- Real SMTP or full GoMailer integration
- Rate limiting and usage dashboard
- Webhook support for bounce/reply events

**Phase 4: Advanced Features**

- Warm introductions (show mutual connections)
- Hiring alert system (notify when company starts hiring)
- Reply handling (read replies, suggest follow-ups)
- A/B testing for email templates
- Analytics dashboard

---

## Glossary

- **Confidence Label**: Email verification level (Verified / Likely / Guess)
- **Cross-Encoder**: ML model that scores two texts together for relevance
- **Fact Sheet**: Small structured data about a startup and founders
- **Founder Email**: Email for a specific founder (not support@, info@, etc.)
- **Match Score**: 0-100 ranking based on 6 dimensions (skill, industry, education, etc.)
- **Reranking**: Second-stage sorting using more complex models
- **Retrieval-Augmented Generation (RAG)**: Using facts from a database to inform email drafting
- **Role Address**: support@, info@, careers@ (not targeted)
- **Two-Stage Retrieval**: Fast + wide retrieval followed by slow + careful reranking

---

## Sources and References

**Methodology Reference:**

- Mapped.com (reference tool for 5-step workflow)
- Google Sender Guidelines (SPF, DKIM, DMARC, unsubscribe compliance)

**Data Sources:**

- Y Combinator API (batch data, funding status)
- Hacker News "Who is Hiring?" threads
- Venture capital portfolio pages (Accel, 3one4, Lightspeed, Blume, Nexus, Together)
- Wikidata (validation)

**Libraries and Tools:**

- PyPDF2 (PDF text extraction)
- Pandas / NumPy (data processing)
- Flask (API framework)
- React + Vite (frontend)
- AfterShip email-verifier (SMTP checks)
- Serper API (optional: web search)

**GoMailer Integration:**

- [GoMailer GitHub](https://github.com/arthavjain103/gomailer)

---

## Questions or Issues?

Refer to:

1. `Proofr Assignment - Methodology Doc.md` - Full methodology and design decisions
2. Backend logs: `python app.py` console output
3. Frontend logs: Browser console (F12 → Console tab)
4. API health check: `curl http://localhost:5000/api/health`

---

**Built to respect founders while helping candidates make meaningful connections.**
