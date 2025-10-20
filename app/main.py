from services.gmail_service import GmailService
from services.ai_service import AIService

def main():
    print("Starting Internship Application Tracker...")
    
    # Initialize services
    print("Connecting to Gmail...")
    gmail = GmailService()
    
    print("Initializing AI service...")
    ai = AIService()
    
    # Search for internship-related emails
    print("Searching for internship application emails...")
    emails = gmail.search_internship_emails(max_results=10)
    print(f"Found {len(emails)} potential application emails")
    
    if not emails:
        print("No emails found. Make sure you have the credentials.json file set up.")
        return
    
    # Analyze each email with AI
    print("Analyzing emails with AI...")
    analyzed_emails = []
    
    for i, email in enumerate(emails[:5]):  # Limit to first 5 for testing
        print(f"Analyzing email {i+1}/{min(5, len(emails))}...")
        
        # Get full email content
        email_content = gmail.get_email_content(email['id'])
        if email_content:
            # Check subject and skip if it's a job alert
            subject = ""
            for header in email_content['payload'].get('headers', []):
                if header['name'] == 'Subject':
                    subject = header['value']
                    break
            
            if "linkedin job alert" in subject.lower() or "job alert" in subject.lower():
                print(f"Skipping job alert: {subject}")
                continue
            # Extract text content (simplified)
            text_content = ""
            if 'payload' in email_content:
                payload = email_content['payload']
                if 'parts' in payload:
                    for part in payload['parts']:
                        if part['mimeType'] == 'text/plain':
                            if 'data' in part['body']:
                                import base64
                                text_content = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                                break
            
            # Analyze with AI
            analysis = ai.analyze_internship_email(text_content)
            
            analyzed_emails.append({
                'email_id': email['id'],
                'analysis': analysis
            })
            
            # Show the analysis
            print(f"Analysis: {analysis}")
            print("-" * 50)
    
    # Count applications
    print("Counting applications...")
    stats = ai.count_applications(analyzed_emails)
    
    # Display results
    print("\n" + "="*50)
    print("INTERNSHIP APPLICATION SUMMARY")
    print("="*50)
    print(f"Total Applications: {stats['total_applications']}")
    print(f"Unique Companies: {stats['unique_companies']}")
    print(f"Companies: {', '.join(stats['companies']) if stats['companies'] else 'None found'}")

if __name__ == "__main__":
    main()
