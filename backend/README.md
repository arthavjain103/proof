# Proofr Backend API

Flask-based backend for the Proofr cold outreach platform.

## Features

- **Resume Upload & Parsing**: Extract profile information from PDF resumes
- **Matching Engine**: Find relevant Indian startups based on user profile
- **Email Generation**: Create personalized email drafts
- **Outreach Tracking**: Track sent emails and responses
- **Test Mode**: All emails are logged, not actually sent

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Run the Server

```bash
python app.py
```

The API will start on `http://localhost:5000`

## API Endpoints

### Health Check
```
GET /api/health
```

### Upload Resume
```
POST /api/upload-resume
Content-Type: multipart/form-data
Body: { file: <PDF file> }
```

Returns:
```json
{
  "success": true,
  "profile": {
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "React", "AI"],
    "education": [...],
    "experience": [...]
  },
  "profile_id": "uuid"
}
```

### Find Matches
```
POST /api/find-matches
Content-Type: application/json
Body: { "profile_id": "uuid", "top_n": 10 }
```

Returns list of matching founders with emails and match scores.

### Generate Email
```
POST /api/generate-email
Content-Type: application/json
Body: {
  "profile_id": "uuid",
  "founder_rank": 1,
  "custom_message": "optional"
}
```

Returns personalized email draft with subject, body, and facts used.

### Send Email (Test Mode)
```
POST /api/send-email
Content-Type: application/json
Body: {
  "draft_id": "uuid",
  "recipient_email": "founder@startup.com",
  "subject": "...",
  "body": "..."
}
```

**Safety**: In test mode, emails are only logged, not actually sent.

### Get Outreach Tracker
```
GET /api/outreach-tracker?profile_id=uuid
```

Returns list of all sent emails with statuses.

## Data Flow

1. **User uploads resume** → PDF parsed → Profile extracted
2. **Profile matched** → CSV loaded → Matching engine runs → Top 10 founders returned
3. **User selects founder** → Email generator creates personalized draft
4. **User reviews & sends** → Email logged in outreach tracker (test mode)
5. **User tracks outreach** → View all sent emails and responses

## File Structure

```
backend/
├── app.py                 # Flask app with all API routes
├── resume_parser.py       # Extract info from PDF resumes
├── matching_engine.py     # Match profiles with startups
├── email_generator.py     # Generate personalized emails
├── database.py            # Simple JSON file-based database
├── uploads/               # Uploaded resume files
├── data/                  # JSON database files
│   ├── profiles.json
│   ├── matches.json
│   ├── drafts.json
│   └── outreach.json
└── requirements.txt
```

## Safety Features

- **Test Mode**: Emails are never sent to real founders
- **Whitelist**: Only test email addresses allowed (configurable)
- **Review Required**: All emails must be reviewed before "sending"
- **Source Attribution**: Every fact in emails is traceable to source
- **Rate Limiting**: Built-in limits on draft generation

## Configuration

Create a `.env` file for environment variables:

```
TEST_EMAIL=your-test-email@example.com
PORT=5000
DEBUG=True
```

## Testing

Test the API with curl:

```bash
# Health check
curl http://localhost:5000/api/health

# Upload resume (replace with your PDF)
curl -X POST -F "file=@resume.pdf" http://localhost:5000/api/upload-resume
```

## Production Notes

For production deployment:
- Replace JSON file database with PostgreSQL/MongoDB
- Add authentication & authorization
- Implement real email sending with proper SMTP
- Add rate limiting per user
- Set up monitoring & logging
- Configure CORS properly
- Use environment-based configuration
