"""
Email Bot - A daemon that uses Google APIs to send, receive, and reply to emails.

This package provides a complete email automation solution that watches folders
for .eml files and processes them using Gmail API.
"""

__version__ = "1.0.0"
__author__ = "Email Bot Team"

from .gmail_client import GmailClient
from .email_processor import EmailProcessor
from .folder_watcher import EmailBotDaemon

__all__ = ['GmailClient', 'EmailProcessor', 'EmailBotDaemon']
