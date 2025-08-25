import os
import openai
from typing import Optional
import json


class EmailGenerator:
    """
    A class to generate personalized emails based on lead information.
    Uses LLM to create sales emails for leads with or without wiki pages.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the EmailGenerator with OpenAI API key.
        
        Args:
            api_key (str, optional): OpenAI API key. If not provided, will look for OPENAI_API_KEY env var.
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        openai.api_key = self.api_key
    
    def generate_email(self, lead_bg: str, email: str, has_wiki: bool) -> str:
        """
        Generate a personalized email based on lead information.
        
        Args:
            lead_bg (str): Background information about the lead
            email (str): Lead's email address
            has_wiki (bool): Whether the lead has a wiki page (True) or not (False)
        
        Returns:
            str: Generated personalized email content
        """
        if has_wiki:
            prompt = self._create_wiki_improvement_prompt(lead_bg, email)
        else:
            prompt = self._create_wiki_creation_prompt(lead_bg, email)
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional sales representative for a wiki creation and improvement service. Write compelling, personalized emails that are concise, professional, and focused on value proposition."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            raise Exception(f"Failed to generate email: {str(e)}")
    
    def _create_wiki_improvement_prompt(self, lead_bg: str, email: str) -> str:
        """
        Create a prompt for generating an email about improving existing wiki pages.
        
        Args:
            lead_bg (str): Lead's background information
            email (str): Lead's email address
        
        Returns:
            str: Formatted prompt for LLM
        """
        return f"""
        Generate a professional sales email for a lead who already has a wiki page and might benefit from improvements.
        
        Lead Background: {lead_bg}
        Lead Email: {email}
        
        The email should:
        1. Acknowledge that they already have a wiki page
        2. Highlight potential improvements and benefits
        3. Offer specific value propositions
        4. Include a clear call-to-action
        5. Be personalized based on their background
        6. Be professional but friendly in tone
        7. Keep it concise (under 200 words)
        
        Format the email with proper subject line and body.
        """
    
    def _create_wiki_creation_prompt(self, lead_bg: str, email: str) -> str:
        """
        Create a prompt for generating an email about creating new wiki pages.
        
        Args:
            lead_bg (str): Lead's background information
            email (str): Lead's email address
        
        Returns:
            str: Formatted prompt for LLM
        """
        return f"""
        Generate a professional sales email for a lead who doesn't have a wiki page yet.
        
        Lead Background: {lead_bg}
        Lead Email: {email}
        
        The email should:
        1. Introduce the concept of having a personal/professional wiki page
        2. Explain the benefits and value proposition
        3. Address potential pain points they might have
        4. Offer specific solutions based on their background
        5. Include a clear call-to-action
        6. Be personalized based on their background
        7. Be professional but friendly in tone
        8. Keep it concise (under 200 words)
        
        Format the email with proper subject line and body.
        """
    
    def generate_batch_emails(self, leads_data: list) -> list:
        """
        Generate emails for multiple leads in batch.
        
        Args:
            leads_data (list): List of dictionaries containing lead information
                Each dict should have: {'lead_bg': str, 'email': str, 'has_wiki': bool}
        
        Returns:
            list: List of dictionaries with generated emails
                Each dict contains: {'email': str, 'generated_content': str, 'has_wiki': bool}
        """
        results = []
        
        for lead in leads_data:
            try:
                generated_email = self.generate_email(
                    lead['lead_bg'],
                    lead['email'],
                    lead['has_wiki']
                )
                
                results.append({
                    'email': lead['email'],
                    'generated_content': generated_email,
                    'has_wiki': lead['has_wiki'],
                    'status': 'success'
                })
                
            except Exception as e:
                results.append({
                    'email': lead['email'],
                    'generated_content': None,
                    'has_wiki': lead['has_wiki'],
                    'status': 'error',
                    'error': str(e)
                })
        
        return results
