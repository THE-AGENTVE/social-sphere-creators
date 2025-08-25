import time
import os
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import logging
import threading

from config import SEND_FOLDER, REPLY_FOLDER, RECEIVED_FOLDER, POLL_INTERVAL
from gmail_client import GmailClient
from email_processor import EmailProcessor

logger = logging.getLogger(__name__)

class EmailFileHandler(FileSystemEventHandler):
    def __init__(self, email_processor: EmailProcessor):
        self.email_processor = email_processor
        self.processing_files = set()
        self.lock = threading.Lock()
    
    def on_created(self, event):
        if event.is_directory:
            return
        
        file_path = event.src_path
        if file_path in self.processing_files:
            return
        
        # Wait a moment for file to be fully written
        time.sleep(1)
        
        with self.lock:
            if file_path in self.processing_files:
                return
            self.processing_files.add(file_path)
        
        try:
            self._process_file(file_path)
        finally:
            with self.lock:
                self.processing_files.discard(file_path)
    
    def _process_file(self, file_path: str):
        """Process a file based on its location."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return
        
        # Process based on folder
        if file_path.parent == SEND_FOLDER:
            if file_path.suffix.lower() == '.eml':
                logger.info(f"Processing send file: {file_path}")
                self.email_processor.send_email_from_eml(str(file_path))
            else:
                logger.warning(f"Non-EML file in send folder: {file_path}")
        
        elif file_path.parent == REPLY_FOLDER:
            if file_path.suffix.lower() == '.json':
                logger.info(f"Processing reply file: {file_path}")
                self.email_processor.process_reply_file(str(file_path))
            else:
                logger.warning(f"Non-JSON file in reply folder: {file_path}")
        
        else:
            logger.debug(f"Ignoring file in unknown location: {file_path}")

class EmailBotDaemon:
    def __init__(self):
        self.gmail_client = None
        self.email_processor = None
        self.observer = None
        self.running = False
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration."""
        from config import LOG_LEVEL, LOG_FILE
        
        logging.basicConfig(
            level=getattr(logging, LOG_LEVEL),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(LOG_FILE),
                logging.StreamHandler()
            ]
        )
    
    def initialize(self):
        """Initialize the email bot components."""
        try:
            logger.info("Initializing Email Bot Daemon...")
            
            # Initialize Gmail client
            self.gmail_client = GmailClient()
            
            # Initialize email processor
            self.email_processor = EmailProcessor(self.gmail_client)
            
            logger.info("Email Bot Daemon initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Email Bot Daemon: {e}")
            return False
    
    def start_watching(self):
        """Start watching the folders for new files."""
        if not self.initialize():
            return False
        
        try:
            # Create observer
            self.observer = Observer()
            
            # Create event handler
            event_handler = EmailFileHandler(self.email_processor)
            
            # Schedule watching for each folder
            self.observer.schedule(event_handler, str(SEND_FOLDER), recursive=False)
            self.observer.schedule(event_handler, str(REPLY_FOLDER), recursive=False)
            self.observer.schedule(event_handler, str(RECEIVED_FOLDER), recursive=False)
            
            # Start the observer
            self.observer.start()
            self.running = True
            
            logger.info("Started watching folders:")
            logger.info(f"  Send folder: {SEND_FOLDER}")
            logger.info(f"  Reply folder: {REPLY_FOLDER}")
            logger.info(f"  Received folder: {RECEIVED_FOLDER}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start folder watching: {e}")
            return False
    
    def stop_watching(self):
        """Stop watching folders."""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.running = False
            logger.info("Stopped watching folders")
    
    def fetch_new_emails(self):
        """Fetch new emails from Gmail and save them to the received folder."""
        try:
            if not self.gmail_client:
                return
            
            # Get recent emails
            emails = self.gmail_client.get_emails(max_results=10)
            
            for email_data in emails:
                # Save email to received folder
                self.email_processor.save_received_email(
                    email_data, str(RECEIVED_FOLDER)
                )
            
            if emails:
                logger.info(f"Fetched {len(emails)} new emails")
            
        except Exception as e:
            logger.error(f"Error fetching new emails: {e}")
    
    def run(self):
        """Main run loop for the daemon."""
        if not self.start_watching():
            return
        
        try:
            logger.info("Email Bot Daemon is running. Press Ctrl+C to stop.")
            
            # Initial email fetch
            self.fetch_new_emails()
            
            while self.running:
                try:
                    # Fetch new emails periodically
                    self.fetch_new_emails()
                    
                    # Sleep for the configured interval
                    time.sleep(POLL_INTERVAL)
                    
                except KeyboardInterrupt:
                    logger.info("Received interrupt signal")
                    break
                except Exception as e:
                    logger.error(f"Error in main loop: {e}")
                    time.sleep(5)  # Wait before retrying
        
        finally:
            self.stop_watching()
            logger.info("Email Bot Daemon stopped")

def main():
    """Main entry point for the email bot daemon."""
    daemon = EmailBotDaemon()
    daemon.run()

if __name__ == "__main__":
    main()
