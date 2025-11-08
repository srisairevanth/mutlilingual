#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example: Using Transcribed Text with Gemini AI

This script demonstrates how to use the transcribed text from the STT app
with Google's Gemini AI for response generation.
"""

import os
from gemini_integration import send_to_gemini, prepare_transcript_for_gemini

def example_basic_usage():
    """Basic example of sending transcript to Gemini"""
    
    # Example transcript data (this would come from your STT app)
    transcript_data = {
        'text': 'నమస్కారం, మీరు ఎలా ఉన్నారు?',  # Telugu: "Hello, how are you?"
        'detected_language': 'te',
        'language_name': 'Telugu',
        'language_probability': 0.95
    }
    
    print("=" * 60)
    print("Example 1: Basic Gemini Integration")
    print("=" * 60)
    
    # Prepare data for Gemini
    gemini_input = prepare_transcript_for_gemini(transcript_data)
    print(f"\nTranscript: {gemini_input['text']}")
    print(f"Language: {gemini_input['metadata']['language_name']}")
    print(f"Confidence: {gemini_input['metadata']['confidence']:.2%}")
    
    # Send to Gemini (requires API key)
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        result = send_to_gemini(
            transcript=transcript_data['text'],
            detected_language=transcript_data['detected_language'],
            api_key=api_key
        )
        
        if result['success']:
            print(f"\nGemini Response:\n{result['response']}")
        else:
            print(f"\nError: {result['error']}")
    else:
        print("\n⚠️  Set GEMINI_API_KEY environment variable to test Gemini integration")

def example_multilingual_conversation():
    """Example of handling multilingual conversation"""
    
    print("\n" + "=" * 60)
    print("Example 2: Multilingual Conversation")
    print("=" * 60)
    
    # Simulate multiple transcripts in different languages
    transcripts = [
        {
            'text': 'Hello, I need help with my account',
            'detected_language': 'en',
            'language_name': 'English',
            'language_probability': 0.98
        },
        {
            'text': 'मुझे अपने खाते में समस्या है',  # Hindi: "I have a problem with my account"
            'detected_language': 'hi',
            'language_name': 'Hindi',
            'language_probability': 0.92
        },
        {
            'text': 'నా ఖాతాలో సమస్య ఉంది',  # Telugu: "There is a problem in my account"
            'detected_language': 'te',
            'language_name': 'Telugu',
            'language_probability': 0.89
        }
    ]
    
    for i, transcript in enumerate(transcripts, 1):
        print(f"\n--- Transcript {i} ---")
        print(f"Language: {transcript['language_name']} ({transcript['language_probability']:.1%})")
        print(f"Text: {transcript['text']}")
        
        # Prepare for Gemini
        gemini_data = prepare_transcript_for_gemini(transcript)
        print(f"Ready for Gemini: ✓")

def example_streamlit_integration():
    """Example of how to integrate with Streamlit app"""
    
    print("\n" + "=" * 60)
    print("Example 3: Streamlit Integration Pattern")
    print("=" * 60)
    
    code_example = '''
# In your Streamlit app (app.py)

import streamlit as st
from gemini_integration import send_to_gemini

# After transcription is complete
if result['success']:
    # Store in session state
    st.session_state['transcript'] = result['text']
    st.session_state['detected_language'] = result['detected_language']
    
    # Add a button to send to Gemini
    if st.button("🤖 Send to Gemini AI"):
        with st.spinner("Generating response..."):
            gemini_result = send_to_gemini(
                transcript=st.session_state['transcript'],
                detected_language=st.session_state['detected_language'],
                api_key=st.secrets.get('GEMINI_API_KEY')  # Store in .streamlit/secrets.toml
            )
            
            if gemini_result['success']:
                st.success("Response from Gemini:")
                st.write(gemini_result['response'])
            else:
                st.error(f"Error: {gemini_result['error']}")
    '''
    
    print(code_example)

def example_api_format():
    """Example of API-ready format"""
    
    print("\n" + "=" * 60)
    print("Example 4: API-Ready JSON Format")
    print("=" * 60)
    
    import json
    
    # Example transcript
    transcript_data = {
        'text': 'This is a test transcription',
        'detected_language': 'en',
        'language_name': 'English',
        'language_probability': 0.97
    }
    
    # Format for API
    api_payload = {
        "transcript": transcript_data['text'],
        "metadata": {
            "source": "whisper-large-v3",
            "language": {
                "code": transcript_data['detected_language'],
                "name": transcript_data['language_name'],
                "confidence": transcript_data['language_probability']
            }
        },
        "timestamp": "2024-01-01T12:00:00Z",
        "model": "large-v3"
    }
    
    print("\nJSON Payload for API:")
    print(json.dumps(api_payload, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    print("\n🎤 Multilingual STT + Gemini AI Integration Examples\n")
    
    # Run examples
    example_basic_usage()
    example_multilingual_conversation()
    example_streamlit_integration()
    example_api_format()
    
    print("\n" + "=" * 60)
    print("✅ All examples completed!")
    print("=" * 60)
    print("\nTo use Gemini integration:")
    print("1. Install: pip install google-generativeai")
    print("2. Get API key from: https://makersuite.google.com/app/apikey")
    print("3. Set environment variable: export GEMINI_API_KEY='your-key'")
    print("4. Or add to .streamlit/secrets.toml for Streamlit app")
    print()
