"""
Quick script to create a test PDF resume for testing Proofr
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch

def create_test_resume():
    filename = "test_resume.pdf"
    
    # Create PDF
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    y_position = height - 1*inch
    
    # Name
    c.setFont("Helvetica-Bold", 20)
    c.drawString(1*inch, y_position, "John Doe")
    y_position -= 0.3*inch
    
    # Contact
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, y_position, "john.doe@example.com | +91-9876543210")
    y_position -= 0.5*inch
    
    # Skills Section
    c.setFont("Helvetica-Bold", 14)
    c.drawString(1*inch, y_position, "SKILLS")
    y_position -= 0.25*inch
    
    c.setFont("Helvetica", 10)
    skills = "Python, JavaScript, React, Node.js, AI, Machine Learning, Docker, AWS, SQL, MongoDB"
    c.drawString(1*inch, y_position, skills)
    y_position -= 0.5*inch
    
    # Education Section
    c.setFont("Helvetica-Bold", 14)
    c.drawString(1*inch, y_position, "EDUCATION")
    y_position -= 0.25*inch
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1*inch, y_position, "IIT Delhi")
    y_position -= 0.2*inch
    
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, y_position, "Bachelor of Technology in Computer Science, 2018-2022")
    y_position -= 0.5*inch
    
    # Experience Section
    c.setFont("Helvetica-Bold", 14)
    c.drawString(1*inch, y_position, "EXPERIENCE")
    y_position -= 0.25*inch
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1*inch, y_position, "Software Engineer - Tech Startup Inc.")
    y_position -= 0.2*inch
    
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, y_position, "2022 - Present | Bangalore, India")
    y_position -= 0.2*inch
    
    c.drawString(1*inch, y_position, "• Built scalable backend systems using Python and Node.js")
    y_position -= 0.15*inch
    
    c.drawString(1*inch, y_position, "• Developed ML models for customer recommendation engine")
    y_position -= 0.15*inch
    
    c.drawString(1*inch, y_position, "• Led team of 3 engineers on payment integration project")
    y_position -= 0.5*inch
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1*inch, y_position, "Full Stack Developer Intern - Fintech Solutions")
    y_position -= 0.2*inch
    
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, y_position, "2021 - 2022 | Remote")
    y_position -= 0.2*inch
    
    c.drawString(1*inch, y_position, "• Developed React frontend for banking dashboard")
    y_position -= 0.15*inch
    
    c.drawString(1*inch, y_position, "• Implemented REST APIs for payment processing")
    y_position -= 0.5*inch
    
    # Projects
    c.setFont("Helvetica-Bold", 14)
    c.drawString(1*inch, y_position, "PROJECTS")
    y_position -= 0.25*inch
    
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1*inch, y_position, "AI Chatbot for Healthcare")
    y_position -= 0.2*inch
    
    c.setFont("Helvetica", 10)
    c.drawString(1*inch, y_position, "Built NLP-powered chatbot using Python and TensorFlow for patient queries")
    
    c.save()
    print(f"✅ Created {filename}")
    print(f"📍 Location: {filename}")
    print("🚀 Use this to test Proofr resume upload!")

if __name__ == "__main__":
    try:
        create_test_resume()
    except ImportError:
        print("❌ Error: reportlab not installed")
        print("Install with: pip install reportlab")
        print("\nAlternatively, create a simple PDF resume manually with:")
        print("- Name")
        print("- Email")
        print("- Skills (Python, JavaScript, AI, etc.)")
        print("- Education (IIT, NIT, or any university)")
        print("- Experience (1-2 jobs)")
