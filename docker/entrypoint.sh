# #!/bin/bash
# set -e

# echo "🚀 Starting Social Sphere Creators..."

# # Create necessary directories
# mkdir -p /app/logs
# mkdir -p /app/email_bot/credentials
# mkdir -p /app/email_bot/processed_emails
# mkdir -p /app/email_bot/watched_folder

# # Check if required environment variables are set
# if [ -z "$OPENAI_API_KEY" ]; then
#     echo "❌ ERROR: OPENAI_API_KEY environment variable is required"
#     exit 1
# fi

# # Check if we're running the email bot service
# if [ "$1" = "email-bot" ]; then
#     if [ -z "$GMAIL_CLIENT_ID" ] || [ -z "$GMAIL_CLIENT_SECRET" ] || [ -z "$GMAIL_REFRESH_TOKEN" ]; then
#         echo "❌ ERROR: Gmail API credentials are required for email-bot service"
#         echo "Please set GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, and GMAIL_REFRESH_TOKEN"
#         exit 1
#     fi
#     echo "✅ Gmail credentials configured"
# fi

# echo "✅ Environment check passed"
# echo "📧 Starting service: $1"

# # Execute the passed command
# exec "$@"
