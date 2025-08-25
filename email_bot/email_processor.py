import os
import email
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging

from email_validator import validate_email, EmailNotValidError

logger = logging.getLogger(__name__)

class EmailProcessor:
    def __init__(self, gmail_client):
        self.gmail_client = gmail_client
    
    def parse_eml_file(self, eml_file_path: str) -> Optional[Dict[str, Any]]:
        """Parse an .eml file and extract email information."""
        try:
            with open(eml_file_path, 'r', encoding='utf-8') as file:
                eml_content = file.read()
            
            # Parse the email
            msg = email.message_from_string(eml_content)
            
            # Extract basic information
            subject = msg.get('Subject', 'No Subject')
            to_email = msg.get('To', '')
            from_email = msg.get('From', '')
            date = msg.get('Date', '')
            
            # Extract body
            body = self._extract_body(msg)
            
            # Extract attachments
            attachments = self._extract_attachments(msg, eml_file_path)
            
            return {
                'subject': subject,
                'to': to_email,
                'from': from_email,
                'date': date,
                'body': body,
                'attachments': attachments,
                'original_file': eml_file_path
            }
            
        except Exception as e:
            logger.error(f"Error parsing EML file {eml_file_path}: {e}")
            return None
    
    def _extract_body(self, msg) -> str:
        """Extract email body from message."""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode('utf-8')
                        break
                    except UnicodeDecodeError:
                        try:
                            body = part.get_payload(decode=True).decode('latin-1')
                            break
                        except:
                            continue
        else:
            try:
                body = msg.get_payload(decode=True).decode('utf-8')
            except UnicodeDecodeError:
                try:
                    body = msg.get_payload(decode=True).decode('latin-1')
                except:
                    body = "Unable to decode email body"
        
        return body
    
    def _extract_attachments(self, msg, eml_file_path: str) -> List[str]:
        """Extract attachments from email message."""
        attachments = []
        base_dir = Path(eml_file_path).parent
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_maintype() == 'multipart':
                    continue
                if part.get('Content-Disposition') is None:
                    continue
                
                filename = part.get_filename()
                if filename:
                    # Save attachment
                    attachment_path = base_dir / filename
                    try:
                        with open(attachment_path, 'wb') as f:
                            f.write(part.get_payload(decode=True))
                        attachments.append(str(attachment_path))
                        logger.info(f"Saved attachment: {attachment_path}")
                    except Exception as e:
                        logger.error(f"Error saving attachment {filename}: {e}")
        
        return attachments
    
    def send_email_from_eml(self, eml_file_path: str) -> bool:
        """Send an email from an .eml file."""
        email_data = self.parse_eml_file(eml_file_path)
        if not email_data:
            return False
        
        # Validate email addresses
        try:
            validate_email(email_data['to'])
        except EmailNotValidError as e:
            logger.error(f"Invalid recipient email: {e}")
            return False
        
        # Send the email
        success = self.gmail_client.send_email(
            to=email_data['to'],
            subject=email_data['subject'],
            body=email_data['body'],
            attachments=email_data['attachments']
        )
        
        if success:
            logger.info(f"Successfully sent email from {eml_file_path}")
            # Move file to processed folder or delete
            self._move_to_processed(eml_file_path)
        else:
            logger.error(f"Failed to send email from {eml_file_path}")
        
        return success
    
    def save_received_email(self, email_data: Dict[str, Any], output_dir: str) -> str:
        """Save a received email as .eml file."""
        try:
            # Create email message
            msg = email.mime.multipart.MIMEMultipart()
            msg['Subject'] = email_data['subject']
            msg['From'] = email_data['sender']
            msg['To'] = 'me'
            msg['Date'] = email_data['date']
            
            # Add body
            text_part = email.mime.text.MIMEText(email_data['body'], 'plain')
            msg.attach(text_part)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_subject = "".join(c for c in email_data['subject'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_subject = safe_subject[:50]  # Limit length
            filename = f"{timestamp}_{safe_subject}.eml"
            
            # Save file
            output_path = Path(output_dir) / filename
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(msg.as_string())
            
            logger.info(f"Saved received email: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error saving received email: {e}")
            return ""
    
    def process_reply_file(self, reply_file_path: str) -> bool:
        """Process a reply file and send the reply."""
        try:
            with open(reply_file_path, 'r', encoding='utf-8') as f:
                reply_data = json.load(f)
            
            message_id = reply_data.get('message_id')
            reply_text = reply_data.get('reply_text')
            
            if not message_id or not reply_text:
                logger.error(f"Invalid reply file format: {reply_file_path}")
                return False
            
            # Send reply
            success = self.gmail_client.reply_to_email(message_id, reply_text)
            
            if success:
                logger.info(f"Successfully sent reply from {reply_file_path}")
                self._move_to_processed(reply_file_path)
            else:
                logger.error(f"Failed to send reply from {reply_file_path}")
            
            return success
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in reply file {reply_file_path}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error processing reply file {reply_file_path}: {e}")
            return False
    
    def _move_to_processed(self, file_path: str):
        """Move processed file to a processed subfolder."""
        try:
            file_path = Path(file_path)
            processed_dir = file_path.parent / "processed"
            processed_dir.mkdir(exist_ok=True)
            
            new_path = processed_dir / file_path.name
            file_path.rename(new_path)
            logger.info(f"Moved {file_path} to {new_path}")
        except Exception as e:
            logger.error(f"Error moving file {file_path}: {e}")
    
    def create_reply_template(self, message_id: str, reply_text: str, output_path: str):
        """Create a reply template file."""
        try:
            reply_data = {
                'message_id': message_id,
                'reply_text': reply_text,
                'created_at': datetime.now().isoformat()
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(reply_data, f, indent=2)
            
            logger.info(f"Created reply template: {output_path}")
            
        except Exception as e:
            logger.error(f"Error creating reply template: {e}")
