import os
from pathlib import Path

# Base directory for the email bot
BASE_DIR = Path(__file__).parent.absolute()

# Folder paths
SEND_FOLDER = BASE_DIR / "send"
REPLY_FOLDER = BASE_DIR / "reply"
RECEIVED_FOLDER = BASE_DIR / "received"

# Create folders if they don't exist
for folder in [SEND_FOLDER, REPLY_FOLDER, RECEIVED_FOLDER]:
    folder.mkdir(exist_ok=True)

# Google API settings
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

# Gmail API settings
GMAIL_API_NAME = 'gmail'
GMAIL_API_VERSION = 'v1'

# Email processing settings
POLL_INTERVAL = 30  # seconds
MAX_EMAIL_SIZE = 25 * 1024 * 1024  # 25MB
SUPPORTED_ATTACHMENT_TYPES = ['.pdf', '.doc', '.docx', '.txt', '.jpg', '.jpeg', '.png']

# Logging settings
LOG_LEVEL = 'INFO'
LOG_FILE = BASE_DIR / 'email_bot.log'

# Environment variables
GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json')
TOKEN_FILE = os.getenv('TOKEN_FILE', 'token.json')
