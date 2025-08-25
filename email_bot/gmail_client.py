import os
import base64
import pickle
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict, Any
import logging

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import SCOPES, GMAIL_API_NAME, GMAIL_API_VERSION, GOOGLE_CREDENTIALS_FILE, TOKEN_FILE

logger = logging.getLogger(__name__)

class GmailClient:
    def __init__(self):
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
        creds = None
        
        # Load existing token
        if os.path.exists(TOKEN_FILE):
            try:
                with open(TOKEN_FILE, 'rb') as token:
                    creds = pickle.load(token)
            except Exception as e:
                logger.error(f"Error loading token: {e}")
        
        # If no valid credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    logger.error(f"Error refreshing token: {e}")
                    creds = None
            
            if not creds:
                if not os.path.exists(GOOGLE_CREDENTIALS_FILE):
                    raise FileNotFoundError(
                        f"Credentials file '{GOOGLE_CREDENTIALS_FILE}' not found. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    GOOGLE_CREDENTIALS_FILE, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            try:
                with open(TOKEN_FILE, 'wb') as token:
                    pickle.dump(creds, token)
            except Exception as e:
                logger.error(f"Error saving token: {e}")
        
        try:
            self.service = build(GMAIL_API_NAME, GMAIL_API_VERSION, credentials=creds)
            logger.info("Successfully authenticated with Gmail API")
        except Exception as e:
            logger.error(f"Error building Gmail service: {e}")
            raise
    
    def send_email(self, to: str, subject: str, body: str, 
                   from_email: Optional[str] = None, 
                   attachments: Optional[List[str]] = None) -> bool:
        """Send an email using Gmail API."""
        try:
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            
            if from_email:
                message['from'] = from_email
            
            # Add body
            text_part = MIMEText(body, 'plain')
            message.attach(text_part)
            
            # Add attachments
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(file_path)}'
                        )
                        message.attach(part)
            
            # Encode the message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Send the message
            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': raw_message}
            ).execute()
            
            logger.info(f"Email sent successfully. Message ID: {sent_message['id']}")
            return True
            
        except HttpError as error:
            logger.error(f"Error sending email: {error}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending email: {e}")
            return False
    
    def get_emails(self, max_results: int = 10, query: str = '') -> List[Dict[str, Any]]:
        """Retrieve emails from Gmail."""
        try:
            # Get list of messages
            results = self.service.users().messages().list(
                userId='me', maxResults=max_results, q=query
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me', id=message['id']
                ).execute()
                
                # Extract email details
                headers = msg['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
                
                # Get email body
                body = self._get_email_body(msg['payload'])
                
                emails.append({
                    'id': message['id'],
                    'subject': subject,
                    'sender': sender,
                    'date': date,
                    'body': body,
                    'snippet': msg.get('snippet', '')
                })
            
            return emails
            
        except HttpError as error:
            logger.error(f"Error retrieving emails: {error}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error retrieving emails: {e}")
            return []
    
    def _get_email_body(self, payload: Dict[str, Any]) -> str:
        """Extract email body from payload."""
        if 'body' in payload and payload['body'].get('data'):
            return base64.urlsafe_b64decode(
                payload['body']['data'].encode('utf-8')
            ).decode('utf-8')
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        return base64.urlsafe_b64decode(
                            part['body']['data'].encode('utf-8')
                        ).decode('utf-8')
        
        return ""
    
    def reply_to_email(self, message_id: str, reply_text: str) -> bool:
        """Reply to a specific email."""
        try:
            # Get the original message
            original_message = self.service.users().messages().get(
                userId='me', id=message_id
            ).execute()
            
            # Get headers from original message
            headers = original_message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), '')
            
            # Create reply subject
            if not subject.startswith('Re:'):
                subject = f"Re: {subject}"
            
            # Create reply message
            message = MIMEText(reply_text)
            message['to'] = sender
            message['subject'] = subject
            message['in-reply-to'] = message_id
            
            # Encode and send
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': raw_message}
            ).execute()
            
            logger.info(f"Reply sent successfully. Message ID: {sent_message['id']}")
            return True
            
        except HttpError as error:
            logger.error(f"Error replying to email: {error}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error replying to email: {e}")
            return False
