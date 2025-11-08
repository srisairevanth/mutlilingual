#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Script: Access JSON Output from Backend

This script demonstrates how to access the JSON output programmatically
from the transcription function.
"""

import json
from faster_whisper import WhisperModel
from pathlib import Path

# Import the transcription function from app.py
import sys
sys.path.append(str(Path(__file__).parent))

def test_json_output(audio_file_path: str):
    """
    Test function to see JSON output from transcription
    
    Args:
        audio_file_path: Path to an audio file
    """
    print("=" * 60)
    print("Testing JSON Output from Backend")
    print("=" * 60)
    
    # Load the model
    print("\n1. Loading Whisper model...")
    model = WhisperModel("small", device="cpu", compute_type="int8")
    print("   ✓ Model loaded")
    
    # Import the transcription function
    from app import transcribe_audio_with_detection
    
    # Transcribe the audio
    print(f"\n2. Transcribing: {audio_file_path}")
    result = transcribe_audio_with_detection(
        audio_path=audio_file_path,
        model=model,
        beam_size=5,
        best_of=5
    )
    
    # Check if successful
    if result['success']:
        print("   ✓ Transcription successful")
        
        # Create JSON output
        json_output = {
            "transcript_original": result['text'],
            "transcript_english": result['text_english'],
            "detected_language": result['detected_language'],
            "language_name": result['language_name'],
            "confidence": result['language_probability'],
            "model": "whisper-large-v3"
        }
        
        # Display JSON
        print("\n3. JSON Output:")
        print("-" * 60)
        print(json.dumps(json_output, indent=2, ensure_ascii=False))
        print("-" * 60)
        
        # Save to file
        output_file = "transcript_output.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_output, f, indent=2, ensure_ascii=False)
        print(f"\n4. JSON saved to: {output_file}")
        
        # Access individual fields
        print("\n5. Accessing Individual Fields:")
        print(f"   - Original Text: {result['text']}")
        print(f"   - English Text: {result['text_english']}")
        print(f"   - Language: {result['language_name']} ({result['detected_language']})")
        print(f"   - Confidence: {result['language_probability']:.2%}")
        
    else:
        print(f"   ✗ Error: {result['error']}")

def access_from_session_state_example():
    """
    Example: How to access JSON from Streamlit session state
    """
    print("\n" + "=" * 60)
    print("Accessing from Streamlit Session State")
    print("=" * 60)
    
    code = '''
# In your Streamlit app (app.py), after transcription:

import streamlit as st
import json

# The data is already in session state
if 'transcript' in st.session_state:
    # Create JSON output
    json_output = {
        "transcript_original": st.session_state['transcript'],
        "transcript_english": st.session_state['transcript_english'],
        "detected_language": st.session_state['detected_language'],
        "language_name": st.session_state['language_name']
    }
    
    # Print to console (visible in terminal where Streamlit is running)
    print("JSON Output:")
    print(json.dumps(json_output, indent=2, ensure_ascii=False))
    
    # Or save to file
    with open('output.json', 'w', encoding='utf-8') as f:
        json.dump(json_output, f, indent=2, ensure_ascii=False)
    
    # Or send to API
    import requests
    response = requests.post(
        'https://your-api.com/endpoint',
        json=json_output
    )
'''
    print(code)

def direct_function_call_example():
    """
    Example: Direct function call to get JSON
    """
    print("\n" + "=" * 60)
    print("Direct Function Call Example")
    print("=" * 60)
    
    code = '''
from app import transcribe_audio_with_detection
from faster_whisper import WhisperModel

# Load model
model = WhisperModel("large-v3", device="cpu", compute_type="int8")

# Transcribe
result = transcribe_audio_with_detection(
    audio_path="your_audio.wav",
    model=model,
    beam_size=5,
    best_of=5
)

# Access JSON data
if result['success']:
    json_data = {
        "transcript_original": result['text'],
        "transcript_english": result['text_english'],
        "detected_language": result['detected_language'],
        "language_name": result['language_name'],
        "confidence": result['language_probability'],
        "model": "whisper-large-v3"
    }
    
    # Use the JSON data
    print(json_data)
'''
    print(code)

if __name__ == "__main__":
    print("\n🎤 JSON Output Access Examples\n")
    
    # Show examples
    access_from_session_state_example()
    direct_function_call_example()
    
    # Test with actual file if provided
    import sys
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        if Path(audio_file).exists():
            test_json_output(audio_file)
        else:
            print(f"\n⚠️  File not found: {audio_file}")
    else:
        print("\n" + "=" * 60)
        print("Usage:")
        print("=" * 60)
        print("python test_json_output.py <path_to_audio_file>")
        print("\nExample:")
        print("python test_json_output.py sample.wav")
        print()
