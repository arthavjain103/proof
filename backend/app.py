from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
import json
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.resume_parser import ResumeParser
from backend.matching_engine import MatchingEngine
from backend.email_generator import EmailGenerator
from backend.database import Database

app = Flask(__name__)
CORS(app)

# Initialize components
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)

# Load startup data
CSV_PATH = Path(__file__).parent.parent / "serper_filtered_emails.csv"
startups_df = pd.read_csv(CSV_PATH)

# Initialize services
resume_parser = ResumeParser()
matching_engine = MatchingEngine(startups_df)
email_generator = EmailGenerator()
db = Database()


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "ok", "message": "Proofr API is running"})


@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """
    Upload resume and extract user profile
    Returns: { profile: {name, education, skills, experience, interests}, profile_id }
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not file.filename.endswith('.pdf'):
            return jsonify({"error": "Only PDF files are supported"}), 400
        
        # Save file
        filename = f"{os.urandom(16).hex()}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Parse resume
        profile = resume_parser.parse_pdf(filepath)
        
        # Save to database
        profile_id = db.save_user_profile(profile)
        
        return jsonify({
            "success": True,
            "profile": profile,
            "profile_id": profile_id
        })
    
    except Exception as e:
        print(f"Error in upload_resume: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/update-profile', methods=['POST'])
def update_profile():
    """
    Update user profile with additional answers
    Body: { profile_id, interests, goals, additional_info }
    """
    try:
        data = request.json
        profile_id = data.get('profile_id')
        
        if not profile_id:
            return jsonify({"error": "profile_id is required"}), 400
        
        # Update profile in database
        db.update_user_profile(profile_id, data)
        
        return jsonify({
            "success": True,
            "message": "Profile updated successfully"
        })
    
    except Exception as e:
        print(f"Error in update_profile: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/find-matches', methods=['POST'])
def find_matches():
    """
    Find matching founders for a user profile
    Body: { profile_id, top_n: 10 }
    Returns: [ { rank, company, founders, emails, match_score, reason, confidence } ]
    """
    try:
        data = request.json
        profile_id = data.get('profile_id')
        top_n = data.get('top_n', 10)
        
        if not profile_id:
            return jsonify({"error": "profile_id is required"}), 400
        
        # Get user profile
        profile = db.get_user_profile(profile_id)
        if not profile:
            return jsonify({"error": "Profile not found"}), 404
        
        # Run matching engine
        matches = matching_engine.find_matches(profile, top_n=top_n)
        
        # Save matches to database
        db.save_matches(profile_id, matches)
        
        return jsonify({
            "success": True,
            "matches": matches,
            "count": len(matches)
        })
    
    except Exception as e:
        print(f"Error in find_matches: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/founder-profile/<int:rank>', methods=['GET'])
def get_founder_profile(rank):
    """
    Get detailed founder profile
    Returns: { company, founders, domain, description, emails, background }
    """
    try:
        profile_id = request.args.get('profile_id')
        if not profile_id:
            return jsonify({"error": "profile_id is required"}), 400
        
        # Get matches for this profile
        matches = db.get_matches(profile_id)
        if not matches or rank > len(matches):
            return jsonify({"error": "Founder not found"}), 404
        
        founder_data = matches[rank - 1]
        
        # Enrich with additional data if available
        # This could fetch from external APIs or cached data
        
        return jsonify({
            "success": True,
            "founder": founder_data
        })
    
    except Exception as e:
        print(f"Error in get_founder_profile: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/generate-email', methods=['POST'])
def generate_email():
    """
    Generate personalized email draft
    Body: { profile_id, founder_rank, custom_message }
    Returns: { subject, body, facts_used }
    """
    try:
        data = request.json
        profile_id = data.get('profile_id')
        founder_rank = data.get('founder_rank')
        custom_message = data.get('custom_message', '')
        
        if not profile_id or not founder_rank:
            return jsonify({"error": "profile_id and founder_rank are required"}), 400
        
        # Get user profile and matches
        profile = db.get_user_profile(profile_id)
        matches = db.get_matches(profile_id)
        
        if not matches or founder_rank > len(matches):
            return jsonify({"error": "Founder not found"}), 404
        
        founder = matches[founder_rank - 1]
        
        # Generate email
        email_draft = email_generator.generate(profile, founder, custom_message)
        
        # Save draft
        draft_id = db.save_email_draft(profile_id, founder_rank, email_draft)
        
        return jsonify({
            "success": True,
            "draft_id": draft_id,
            **email_draft
        })
    
    except Exception as e:
        print(f"Error in generate_email: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/send-email', methods=['POST'])
def send_email():
    """
    Send email (test mode - only logs, doesn't actually send)
    Body: { draft_id, recipient_email, subject, body }
    """
    try:
        data = request.json
        draft_id = data.get('draft_id')
        
        if not draft_id:
            return jsonify({"error": "draft_id is required"}), 400
        
        # In test mode, just log the email
        # SAFETY: Real implementation should check recipient whitelist
        test_email = os.getenv('TEST_EMAIL', 'test@example.com')
        
        # Save to outreach tracker
        outreach_id = db.save_outreach(
            draft_id=draft_id,
            recipient=data.get('recipient_email'),
            subject=data.get('subject'),
            body=data.get('body'),
            status='test_sent'
        )
        
        print(f"[TEST MODE] Email logged with ID: {outreach_id}")
        print(f"To: {test_email}")
        print(f"Subject: {data.get('subject')}")
        
        return jsonify({
            "success": True,
            "message": "Email sent (test mode)",
            "outreach_id": outreach_id,
            "test_email": test_email
        })
    
    except Exception as e:
        print(f"Error in send_email: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/outreach-tracker', methods=['GET'])
def get_outreach_tracker():
    """
    Get outreach tracker for a user
    Query: profile_id
    Returns: [ { founder, company, email_sent_at, status, reply } ]
    """
    try:
        profile_id = request.args.get('profile_id')
        if not profile_id:
            return jsonify({"error": "profile_id is required"}), 400
        
        outreach_list = db.get_outreach_history(profile_id)
        
        return jsonify({
            "success": True,
            "outreach": outreach_list,
            "count": len(outreach_list)
        })
    
    except Exception as e:
        print(f"Error in get_outreach_tracker: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/update-outreach-status', methods=['POST'])
def update_outreach_status():
    """
    Update outreach status
    Body: { outreach_id, status, notes }
    """
    try:
        data = request.json
        outreach_id = data.get('outreach_id')
        status = data.get('status')
        
        if not outreach_id or not status:
            return jsonify({"error": "outreach_id and status are required"}), 400
        
        db.update_outreach_status(outreach_id, status, data.get('notes', ''))
        
        return jsonify({
            "success": True,
            "message": "Status updated"
        })
    
    except Exception as e:
        print(f"Error in update_outreach_status: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("🚀 Proofr API Server Starting...")
    print(f"📊 Loaded {len(startups_df)} startups from CSV")
    app.run(debug=True, host='0.0.0.0', port=5000)
