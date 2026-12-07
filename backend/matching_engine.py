import pandas as pd
from collections import Counter
import re


class MatchingEngine:
    """Match user profiles with startups using hybrid approach"""
    
    def __init__(self, startups_df):
        self.startups_df = startups_df
        self.startup_domains = {
            'ai': ['ai', 'machine learning', 'ml', 'artificial intelligence', 'deep learning', 'nlp', 'computer vision', 'neural'],
            'fintech': ['payment', 'finance', 'banking', 'crypto', 'wallet', 'lending', 'investment', 'trading', 'money'],
            'ecommerce': ['ecommerce', 'marketplace', 'shopping', 'retail', 'commerce', 'store'],
            'saas': ['saas', 'software', 'platform', 'tool', 'service', 'api', 'cloud'],
            'edtech': ['education', 'learning', 'teaching', 'course', 'training', 'student', 'classroom'],
            'healthtech': ['health', 'medical', 'doctor', 'clinic', 'wellness', 'healthcare', 'patient', 'hospital'],
            'logistics': ['logistics', 'delivery', 'transport', 'supply chain', 'shipping', 'fleet'],
        }
        
        # Technical skill keywords
        self.tech_skills = [
            'python', 'java', 'javascript', 'react', 'node', 'nodejs', 'aws', 'docker', 
            'kubernetes', 'ml', 'ai', 'data', 'backend', 'frontend', 'fullstack',
            'golang', 'rust', 'typescript', 'vue', 'angular', 'django', 'flask',
            'postgresql', 'mongodb', 'redis', 'kafka', 'spark', 'tensorflow',
            'pytorch', 'scikit', 'pandas', 'numpy', 'api', 'microservices',
            'devops', 'ci/cd', 'jenkins', 'git', 'linux', 'sql', 'nosql'
        ]
    
    def find_matches(self, user_profile, top_n=10):
        """
        Find top N matching startups for a user profile
        Returns: List of dicts with match details
        """
        matches = []
        
        for idx, row in self.startups_df.iterrows():
            score, reasons = self._calculate_match_score(user_profile, row)
            
            if score > 0:
                # Parse emails
                primary_emails = self._parse_emails(row.get('matched_founder_emails', ''))
                candidate_emails = self._parse_emails(row.get('candidate_patterns', ''))
                
                # Determine best email and confidence
                if primary_emails:
                    best_email = primary_emails[0]
                    confidence = "Verified" if row.get('status') == 'verified_snippet_match' else "Likely"
                else:
                    best_email = candidate_emails[0] if candidate_emails else None
                    confidence = "Guess"
                
                match_data = {
                    "rank": row.get('rank', idx + 1),
                    "company": row['company'],
                    "founders": row['founders'],
                    "domain": row['domain'],
                    "primary_email": best_email,
                    "all_emails": primary_emails + candidate_emails[:3],
                    "confidence": confidence,
                    "match_score": round(score, 2),
                    "reasons": reasons,
                    "status": row.get('status', 'unknown')
                }
                
                matches.append(match_data)
        
        # Sort by match score
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        
        # Add final rank
        for i, match in enumerate(matches[:top_n], 1):
            match['final_rank'] = i
        
        return matches[:top_n]
    
    def _calculate_match_score(self, user_profile, startup_row):
        """Calculate match score between user and startup"""
        score = 0
        reasons = []
        
        # Company and founder names for text matching
        company_name = str(startup_row['company']).lower()
        founders = str(startup_row['founders']).lower()
        domain = str(startup_row['domain']).lower()
        
        # Skills match
        user_skills = [s.lower() for s in user_profile.get('skills', [])]
        for skill in user_skills:
            if skill in company_name or skill in domain:
                score += 15
                reasons.append(f"Skill match: {skill.capitalize()}")
                break
        
        # Domain match
        for domain_name, keywords in self.startup_domains.items():
            user_has_domain_skill = any(kw in ' '.join(user_skills) for kw in keywords)
            company_in_domain = any(kw in company_name or kw in domain for kw in keywords)
            
            if user_has_domain_skill and company_in_domain:
                score += 20
                reasons.append(f"Industry match: {domain_name.capitalize()}")
                break
        
        # Education match (look for university names)
        education = ' '.join(user_profile.get('education', [])).lower()
        
        # Common Indian universities
        top_unis = ['iit', 'nit', 'bits', 'iiit', 'iim', 'delhi', 'mumbai', 'bangalore', 'chennai']
        for uni in top_unis:
            if uni in education:
                score += 10
                reasons.append(f"Top tier education")
                break
        
        # Experience relevance
        experience = ' '.join(user_profile.get('experience', [])).lower()
        
        # Check if user worked at similar companies
        relevant_experience_keywords = ['startup', 'founder', 'engineer', 'developer', 'product', 'growth']
        exp_matches = sum(1 for kw in relevant_experience_keywords if kw in experience)
        if exp_matches >= 2:
            score += 15
            reasons.append("Relevant startup experience")
        
        # Location match (India-based implicit from methodology)
        score += 5
        
        # Hiring status bonus
        # (You can add this if you have hiring data in CSV)
        
        # Base score for every startup
        score += 10
        
        # If no strong reasons, add generic one
        if not reasons:
            reasons.append("Profile alignment with startup")
        
        return score, reasons[:3]  # Top 3 reasons
    
    def _parse_emails(self, email_string):
        """Parse semicolon-separated emails"""
        if pd.isna(email_string) or not email_string:
            return []
        
        emails = [e.strip() for e in str(email_string).split(';') if e.strip()]
        return emails
