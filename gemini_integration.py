# -*- coding: utf-8 -*-
"""
Gemini Integration Module
This module provides helper functions to send transcribed text to Google's Gemini API
"""

import os
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

def prepare_transcript_for_gemini(transcript_data: Dict) -> Dict:
    """
    Prepare the transcript data in a format ready for Gemini API.
    
    Args:
        transcript_data: Dictionary containing transcript, detected_language, etc.
    
    Returns:
        Dictionary formatted for Gemini API
    """
    return {
        "text": transcript_data.get('text', ''),
        "metadata": {
            "source": "whisper-large-v3",
            "detected_language": transcript_data.get('detected_language'),
            "language_name": transcript_data.get('language_name'),
            "confidence": transcript_data.get('language_probability', 0.0)
        }
    }

def send_to_gemini(transcript: str, detected_language: str, api_key: Optional[str] = None) -> Dict:
    """
    Send transcribed text to Gemini API for response generation.
    
    Args:
        transcript: The transcribed text
        detected_language: The detected language code
        api_key: Gemini API key (optional, can be set via environment variable)
    
    Returns:
        Dictionary containing Gemini's response
    """
    try:
        # Import Google Generative AI library
        import google.generativeai as genai
        
        # Get API key from parameter or environment
        api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if not api_key:
            logger.error("Gemini API key not provided")
            return {
                'success': False,
                'error': 'API key not provided. Set GEMINI_API_KEY environment variable.'
            }
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Create model instance
        model = genai.GenerativeModel('gemini-pro')
        
        # Create prompt with context
        prompt = f"""
        The following text was transcribed from speech in {detected_language}:
        
        "{transcript}"
        
        Please provide a helpful response or analysis of this transcribed text.
        """
        
        # Generate response
        response = model.generate_content(prompt)
        
        return {
            'success': True,
            'response': response.text,
            'model': 'gemini-pro'
        }
        
    except ImportError:
        logger.error("google-generativeai library not installed")
        return {
            'success': False,
            'error': 'Please install: pip install google-generativeai'
        }
    except Exception as e:
        logger.error(f"Gemini API error: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }

def create_conversation_context(transcript: str, detected_language: str) -> str:
    """
    Create a conversation context string for Gemini.
    
    Args:
        transcript: The transcribed text
        detected_language: The detected language code
    
    Returns:
        Formatted context string
    """
    return f"[Language: {detected_language}] User said: {transcript}"

# Example usage
if __name__ == "__main__":
    # Example transcript data
    example_data = {
        'text': 'Hello, how are you today?',
        'detected_language': 'en',
        'language_name': 'English',
        'language_probability': 0.95
    }
    
    # Prepare for Gemini
    gemini_input = prepare_transcript_for_gemini(example_data)
    print("Prepared for Gemini:")
    print(gemini_input)
