import PyPDF2
import re
from pathlib import Path


class ResumeParser:
    """Extract profile information from PDF resume"""
    
    def __init__(self):
        self.education_keywords = ['university', 'college', 'institute', 'iit', 'nit', 'bits', 'degree', 'bachelor', 'master', 'phd', 'mba']
        self.skill_keywords = ['python', 'java', 'javascript', 'react', 'node', 'aws', 'docker', 'kubernetes', 'ml', 'ai', 'data', 'backend', 'frontend', 'fullstack']
    
    def parse_pdf(self, filepath):
        """Parse PDF and extract structured profile"""
        text = self._extract_text_from_pdf(filepath)
        
        profile = {
            "name": self._extract_name(text),
            "email": self._extract_email(text),
            "phone": self._extract_phone(text),
            "education": self._extract_education(text),
            "skills": self._extract_skills(text),
            "experience": self._extract_experience(text),
            "summary": text[:500]  # First 500 chars as summary
        }
        
        return profile
    
    def _extract_text_from_pdf(self, filepath):
        """Extract all text from PDF"""
        text = ""
        try:
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
        
        return text
    
    def _extract_name(self, text):
        """Extract name from first few lines"""
        lines = text.split('\n')
        # Usually name is in first 3 lines
        for line in lines[:3]:
            line = line.strip()
            if len(line) > 3 and len(line) < 50 and not '@' in line:
                # Basic heuristic: proper name
                words = line.split()
                if 2 <= len(words) <= 4:
                    return line
        return "Unknown"
    
    def _extract_email(self, text):
        """Extract email address"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else None
    
    def _extract_phone(self, text):
        """Extract phone number"""
        phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
        phones = re.findall(phone_pattern, text)
        return phones[0] if phones else None
    
    def _extract_education(self, text):
        """Extract education information"""
        education = []
        lines = text.lower().split('\n')
        
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in self.education_keywords):
                # Take this line and next 2 lines as education block
                edu_block = ' '.join(lines[i:i+3])
                education.append(edu_block.strip())
        
        return education[:3]  # Top 3 education entries
    
    def _extract_skills(self, text):
        """Extract skills"""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.capitalize())
        
        # Also look for skills section
        skills_section_match = re.search(r'skills?:(.*?)(?:\n\n|\n[A-Z])', text, re.IGNORECASE | re.DOTALL)
        if skills_section_match:
            skills_text = skills_section_match.group(1)
            # Extract comma or newline separated skills
            additional_skills = re.split(r'[,\n•]', skills_text)
            additional_skills = [s.strip() for s in additional_skills if s.strip() and len(s.strip()) < 30]
            found_skills.extend(additional_skills[:10])
        
        return list(set(found_skills))[:15]  # Unique, max 15
    
    def _extract_experience(self, text):
        """Extract work experience"""
        experience = []
        
        # Look for experience section
        exp_match = re.search(r'(experience|work history)(.*?)(?:education|skills|projects)', text, re.IGNORECASE | re.DOTALL)
        
        if exp_match:
            exp_text = exp_match.group(2)
            # Split by company patterns (usually have dates)
            # Look for lines with years (2020, 2021, etc.)
            lines = exp_text.split('\n')
            current_job = []
            
            for line in lines:
                line = line.strip()
                if re.search(r'20\d{2}', line) and current_job:
                    # New job entry
                    experience.append(' '.join(current_job))
                    current_job = [line]
                elif line:
                    current_job.append(line)
            
            if current_job:
                experience.append(' '.join(current_job))
        
        return experience[:5]  # Max 5 experiences
