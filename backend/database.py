import json
import uuid
from datetime import datetime
from pathlib import Path


class Database:
    """Simple file-based database for demo purposes"""
    
    def __init__(self):
        self.data_dir = Path(__file__).parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        
        self.profiles_file = self.data_dir / "profiles.json"
        self.matches_file = self.data_dir / "matches.json"
        self.drafts_file = self.data_dir / "drafts.json"
        self.outreach_file = self.data_dir / "outreach.json"
        
        # Initialize files if they don't exist
        for file in [self.profiles_file, self.matches_file, self.drafts_file, self.outreach_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_json(self, filepath):
        """Load JSON file"""
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_json(self, filepath, data):
        """Save JSON file"""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def save_user_profile(self, profile):
        """Save user profile and return profile_id"""
        profiles = self._load_json(self.profiles_file)
        
        profile_id = str(uuid.uuid4())
        profile['id'] = profile_id
        profile['created_at'] = datetime.now().isoformat()
        
        profiles[profile_id] = profile
        self._save_json(self.profiles_file, profiles)
        
        return profile_id
    
    def get_user_profile(self, profile_id):
        """Get user profile by ID"""
        profiles = self._load_json(self.profiles_file)
        return profiles.get(profile_id)
    
    def update_user_profile(self, profile_id, updates):
        """Update user profile"""
        profiles = self._load_json(self.profiles_file)
        
        if profile_id in profiles:
            profiles[profile_id].update(updates)
            profiles[profile_id]['updated_at'] = datetime.now().isoformat()
            self._save_json(self.profiles_file, profiles)
            return True
        return False
    
    def save_matches(self, profile_id, matches):
        """Save matches for a profile"""
        all_matches = self._load_json(self.matches_file)
        
        all_matches[profile_id] = {
            "matches": matches,
            "generated_at": datetime.now().isoformat()
        }
        
        self._save_json(self.matches_file, all_matches)
    
    def get_matches(self, profile_id):
        """Get matches for a profile"""
        all_matches = self._load_json(self.matches_file)
        match_data = all_matches.get(profile_id, {})
        return match_data.get('matches', [])
    
    def save_email_draft(self, profile_id, founder_rank, draft):
        """Save email draft and return draft_id"""
        drafts = self._load_json(self.drafts_file)
        
        draft_id = str(uuid.uuid4())
        draft_data = {
            "id": draft_id,
            "profile_id": profile_id,
            "founder_rank": founder_rank,
            "draft": draft,
            "created_at": datetime.now().isoformat()
        }
        
        drafts[draft_id] = draft_data
        self._save_json(self.drafts_file, drafts)
        
        return draft_id
    
    def get_draft(self, draft_id):
        """Get email draft by ID"""
        drafts = self._load_json(self.drafts_file)
        return drafts.get(draft_id)
    
    def save_outreach(self, draft_id, recipient, subject, body, status='sent'):
        """Save outreach record and return outreach_id"""
        outreach_data = self._load_json(self.outreach_file)
        
        # Get draft info
        draft = self.get_draft(draft_id)
        if not draft:
            return None
        
        outreach_id = str(uuid.uuid4())
        
        record = {
            "id": outreach_id,
            "profile_id": draft['profile_id'],
            "draft_id": draft_id,
            "founder_rank": draft['founder_rank'],
            "recipient": recipient,
            "subject": subject,
            "body": body,
            "status": status,
            "sent_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        outreach_data[outreach_id] = record
        self._save_json(self.outreach_file, outreach_data)
        
        return outreach_id
    
    def get_outreach_history(self, profile_id):
        """Get all outreach for a profile"""
        outreach_data = self._load_json(self.outreach_file)
        matches = self.get_matches(profile_id)
        
        # Filter by profile_id and enrich with founder data
        profile_outreach = []
        
        for outreach_id, record in outreach_data.items():
            if record.get('profile_id') == profile_id:
                # Add founder info from matches
                founder_rank = record.get('founder_rank')
                if matches and founder_rank and founder_rank <= len(matches):
                    founder = matches[founder_rank - 1]
                    record['company'] = founder.get('company')
                    record['founder_name'] = founder.get('founders', '').split(',')[0].strip()
                
                profile_outreach.append(record)
        
        # Sort by sent_at (most recent first)
        profile_outreach.sort(key=lambda x: x.get('sent_at', ''), reverse=True)
        
        return profile_outreach
    
    def update_outreach_status(self, outreach_id, status, notes=''):
        """Update outreach status"""
        outreach_data = self._load_json(self.outreach_file)
        
        if outreach_id in outreach_data:
            outreach_data[outreach_id]['status'] = status
            outreach_data[outreach_id]['notes'] = notes
            outreach_data[outreach_id]['updated_at'] = datetime.now().isoformat()
            
            self._save_json(self.outreach_file, outreach_data)
            return True
        
        return False
