#!/usr/bin/env python3
"""
Email Bot - A daemon that uses Google APIs to send, receive, and reply to emails.
"""

import argparse
import sys
import signal
import logging
from pathlib import Path

from folder_watcher import EmailBotDaemon
from config import SEND_FOLDER, REPLY_FOLDER, RECEIVED_FOLDER

def signal_handler(signum, frame):
    """Handle interrupt signals gracefully."""
    print("\nReceived interrupt signal. Shutting down...")
    sys.exit(0)

def setup_signal_handlers():
    """Setup signal handlers for graceful shutdown."""
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

def print_status():
    """Print the current status of folders and files."""
    print("\n=== Email Bot Status ===")
    
    for folder_name, folder_path in [
        ("Send", SEND_FOLDER),
        ("Reply", REPLY_FOLDER),
        ("Received", RECEIVED_FOLDER)
    ]:
        print(f"\n{folder_name} Folder: {folder_path}")
        if folder_path.exists():
            files = list(folder_path.glob("*"))
            if files:
                for file_path in files:
                    if file_path.is_file():
                        size = file_path.stat().st_size
                        print(f"  📄 {file_path.name} ({size} bytes)")
                    else:
                        print(f"  📁 {file_path.name}/")
            else:
                print("  (empty)")
        else:
            print("  (does not exist)")

def create_sample_files():
    """Create sample files for testing."""
    print("\n=== Creating Sample Files ===")
    
    # Create sample .eml file for sending
    sample_eml = SEND_FOLDER / "sample_email.eml"
    eml_content = """From: sender@example.com
To: recipient@example.com
Subject: Test Email
Date: Mon, 1 Jan 2024 12:00:00 +0000
Content-Type: text/plain; charset=utf-8

This is a test email body.
"""
    sample_eml.write_text(eml_content)
    print(f"✅ Created sample email: {sample_eml}")
    
    # Create sample reply file
    sample_reply = REPLY_FOLDER / "sample_reply.json"
    reply_content = """{
  "message_id": "sample_message_id_123",
  "reply_text": "This is a sample reply to the email.",
  "created_at": "2024-01-01T12:00:00"
}"""
    sample_reply.write_text(reply_content)
    print(f"✅ Created sample reply: {sample_reply}")

def main():
    """Main entry point with command line interface."""
    parser = argparse.ArgumentParser(
        description="Email Bot - Send, receive, and reply to emails using Google APIs"
    )
    
    parser.add_argument(
        '--status',
        action='store_true',
        help='Show current status of folders and files'
    )
    
    parser.add_argument(
        '--create-samples',
        action='store_true',
        help='Create sample files for testing'
    )
    
    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Run as daemon (default behavior)'
    )
    
    args = parser.parse_args()
    
    # Setup signal handlers
    setup_signal_handlers()
    
    # Handle different commands
    if args.status:
        print_status()
        return
    
    if args.create_samples:
        create_sample_files()
        return
    
    # Default behavior: run as daemon
    print("🚀 Starting Email Bot Daemon...")
    print(f"📁 Send folder: {SEND_FOLDER}")
    print(f"📁 Reply folder: {REPLY_FOLDER}")
    print(f"📁 Received folder: {RECEIVED_FOLDER}")
    print("\n💡 Tips:")
    print("  - Place .eml files in the 'send' folder to send emails")
    print("  - Place .json reply files in the 'reply' folder to reply to emails")
    print("  - Received emails will be saved as .eml files in the 'received' folder")
    print("  - Use Ctrl+C to stop the daemon")
    print("  - Use --status to check folder contents")
    print("  - Use --create-samples to create test files")
    
    try:
        daemon = EmailBotDaemon()
        daemon.run()
    except KeyboardInterrupt:
        print("\n👋 Email Bot stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
