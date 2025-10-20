from google import genai
from dotenv import load_dotenv
import os

class AIService:
    def __init__(self):
        load_dotenv()  # Load your .env file
        self.client = genai.Client()
        self.model = "gemini-2.0-flash-exp"
    
    # Analyze the email content and see if I applied for this internship
    def analyze_internship_email(self, email_content):
        prompt = f"""
         Analyze this email and determine if I applied for an internship or job.
   
        Email content: {email_content}
        
        Respond with:
        Application: Yes/No
        Company: [company name]
        Position: [position title]
        """
        # Call Gemini API to analyze the email content
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            return response.text
        except Exception as e:
            print(f"Error analyzing internship email: {e}")
            return "Error analyzing internship email"
    
    def count_applications(self, emails_data):
        # Count total internship applications
        total_applications = 0
        companies = set()  # Use set to avoid duplicates
        
        for email_data in emails_data:
            analysis = email_data.get('analysis', '')
            
            # Check if this email is an application
            if "Application: Yes" in analysis:
                total_applications += 1
                
                # Extract company name if mentioned
                if "Company:" in analysis:
                    company = analysis.split("Company:")[1].split("\n")[0].strip()
                    if company and company != "N/A":
                        companies.add(company)
        
        return {
            'total_applications': total_applications,
            'unique_companies': len(companies),
            'companies': list(companies)
        }
