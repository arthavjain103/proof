import random


class EmailGenerator:
    """Generate personalized email drafts"""
    
    def __init__(self):
        self.templates = {
            "skill_match": """Hi {founder_name},

I'm {user_name}, and I've been following {company}'s work in {domain}. I noticed we share a background in {skill}, and I'm particularly excited about how you're approaching {area}.

I'd love to learn more about what you're building and explore how my experience in {user_expertise} could add value to your team.

Would you be open to a quick 15-minute conversation?

Best regards,
{user_name}""",
            
            "education_match": """Hi {founder_name},

I'm {user_name}, and I recently came across {company}. As a fellow {university} alum, I'm impressed by what you're building in the {domain} space.

Given my background in {skill}, I believe I could contribute meaningfully to your mission. I'd appreciate the opportunity to learn more about your team and discuss potential ways to collaborate.

Would you have 15 minutes for a quick chat?

Best,
{user_name}""",
            
            "general": """Hi {founder_name},

I'm {user_name}, and I've been exploring opportunities in India's startup ecosystem. {company} caught my attention because of your work in {domain}.

With my experience in {skill} and passion for {area}, I believe I could add value to what you're building. I'd love to hear more about your journey and explore how I might contribute.

Would you be open to a brief conversation?

Looking forward to connecting,
{user_name}"""
        }
    
    def generate(self, user_profile, founder_data, custom_message=''):
        """Generate personalized email"""
        
        # Extract names
        user_name = user_profile.get('name', 'User')
        founders = founder_data.get('founders', '')
        founder_name = founders.split(',')[0].strip()  # First founder
        
        company = founder_data.get('company', 'your company')
        domain = founder_data.get('domain', 'this space')
        
        # Extract user expertise
        skills = user_profile.get('skills', [])
        primary_skill = skills[0] if skills else 'technology'
        
        # Determine best template based on match reasons
        reasons = founder_data.get('reasons', [])
        reason_text = ' '.join(reasons).lower()
        
        if 'education' in reason_text:
            template_key = 'education_match'
            # Extract university
            education = user_profile.get('education', [])
            university = "our alma mater"
            if education:
                for edu in education:
                    if 'iit' in edu.lower():
                        university = "IIT"
                        break
                    elif 'nit' in edu.lower():
                        university = "NIT"
                        break
        elif 'skill' in reason_text.lower():
            template_key = 'skill_match'
            university = None
        else:
            template_key = 'general'
            university = None
        
        # Select template
        template = self.templates[template_key]
        
        # Determine area of interest from company/domain
        area_keywords = {
            'ai': 'AI and automation',
            'payment': 'fintech and payments',
            'health': 'healthcare technology',
            'education': 'edtech',
            'ecommerce': 'e-commerce',
        }
        
        area = 'innovation'
        for keyword, area_name in area_keywords.items():
            if keyword in company.lower() or keyword in domain.lower():
                area = area_name
                break
        
        # Fill template
        email_body = template.format(
            founder_name=founder_name,
            user_name=user_name,
            company=company,
            domain=area,
            skill=primary_skill,
            area=area,
            user_expertise=', '.join(skills[:2]) if len(skills) > 1 else primary_skill,
            university=university
        )
        
        # Add custom message if provided
        if custom_message:
            paragraphs = email_body.split('\n\n')
            # Insert custom message before the closing
            paragraphs.insert(-2, custom_message)
            email_body = '\n\n'.join(paragraphs)
        
        # Generate subject
        subject_templates = [
            f"Quick chat about {company}?",
            f"Exploring opportunities at {company}",
            f"Fellow {primary_skill} enthusiast reaching out",
            f"Would love to connect about {company}"
        ]
        
        subject = random.choice(subject_templates)
        
        # Facts used (for transparency)
        facts_used = [
            {"fact": f"User skill: {primary_skill}", "source": "Resume"},
            {"fact": f"Company: {company}", "source": "Startup database"},
            {"fact": f"Founder: {founder_name}", "source": "Public data"},
        ]
        
        if university and template_key == 'education_match':
            facts_used.append({"fact": f"Education: {university}", "source": "Resume"})
        
        return {
            "subject": subject,
            "body": email_body,
            "recipient": founder_data.get('primary_email'),
            "recipient_name": founder_name,
            "facts_used": facts_used,
            "template_used": template_key
        }
