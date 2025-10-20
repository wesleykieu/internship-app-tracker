from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import os


class GmailService:
    # Read only access to the Gmail API
    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

    def __init__(self):
        self.service = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API"""
        creds = None
        if os.path.exists("token.json"):
            creds = Credentials.from_authorized_user_file("token.json", self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    "credentials.json", self.SCOPES
                )
                creds = flow.run_local_server(port=0)
            with open("token.json", "w") as token:
                token.write(creds.to_json())
        
        self.service = build("gmail", "v1", credentials=creds)
    
    def search_emails(self, query="", max_results=10): 
        """Search for emails in the user's mailbox"""
        try: 
            results = self.service.users().messages().list(
                userId="me",
                q=query,
                maxResults=max_results
            ).execute()
            return results.get("messages", [])
        except HttpError as error:
            print(f"Error searching emails: {error}")
            return []
    
    def get_email_content(self, message_id):
        """Get the content of an email"""
        try:
            message = self.service.users().messages().get(
                userId="me",
                id=message_id,
                format="full"
            ).execute()
            return message
        except HttpError as error:
            print(f"Error getting email content: {error}")
            return None
    def search_internship_emails(self, max_results=10):
        """Search for emails related to internship applications"""
        search_queries = [
            "internship application",
            "job application", 
            "position applied",
            "thank you for applying",
            "application received"
        ]
        
        all_emails = []
        for query in search_queries:
            emails = self.search_emails(query, max_results)
            all_emails.extend(emails)
        
        # Remove duplicates
        unique_emails = []
        seen_ids = set()
        for email in all_emails:
            if email['id'] not in seen_ids:
                unique_emails.append(email)
                seen_ids.add(email['id'])
        
        # Filter out job alerts
        filtered_emails = []
        for email in unique_emails:
            email_content = self.get_email_content(email['id'])
            if email_content:
                # Get subject from headers
                subject = ""
                for header in email_content['payload'].get('headers', []):
                    if header['name'] == 'Subject':
                        subject = header['value']
                        break
                
                # Skip if it's a job alert
                if "linkedin job alert" in subject.lower():
                    continue
                    
            filtered_emails.append(email)
        
        return filtered_emails