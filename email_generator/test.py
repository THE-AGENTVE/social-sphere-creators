#!/usr/bin/env python3
"""
Example usage of the EmailGenerator class.
This script demonstrates how to generate personalized emails for leads.
"""

import os
from dotenv import load_dotenv
from email_generator import EmailGenerator

# Load environment variables
load_dotenv()

def main():
    """Example usage of EmailGenerator."""
    
    # Initialize the email generator
    try:
        generator = EmailGenerator()
        print("✅ EmailGenerator initialized successfully")
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please set your OPENAI_API_KEY environment variable")
        return
    
    # Example lead data
    leads = [
        {
            "lead_bg": "Sarah is a marketing consultant with 8 years of experience in digital marketing. She specializes in social media campaigns and has worked with several tech startups.",
            "email": "sarah@marketingconsultant.com",
            "has_wiki": False
        },
        {
            "lead_bg": "Mike is a software engineer at Google with expertise in machine learning. He has a basic personal website but no comprehensive wiki page.",
            "email": "mike.engineer@gmail.com",
            "has_wiki": True
        },
        {
            "lead_bg": "Lisa is a freelance graphic designer who works with small businesses. She has a portfolio website but no structured wiki or knowledge base.",
            "email": "lisa@designstudio.com",
            "has_wiki": False
        }
    ]
    
    print("\n📧 Generating personalized emails...")
    print("=" * 50)
    
    # Generate emails for each lead
    for i, lead in enumerate(leads, 1):
        print(f"\n🎯 Lead {i}: {lead['email']}")
        print(f"   Background: {lead['lead_bg'][:100]}...")
        print(f"   Has Wiki: {lead['has_wiki']}")
        
        try:
            email_content = generator.generate_email(
                lead_bg=lead['lead_bg'],
                email=lead['email'],
                has_wiki=lead['has_wiki']
            )
            
            print(f"\n📝 Generated Email:")
            print("-" * 30)
            print(email_content)
            print("-" * 30)
            
        except Exception as e:
            print(f"❌ Error generating email: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Email generation complete!")

if __name__ == "__main__":
    main()
