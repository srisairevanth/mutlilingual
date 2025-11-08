# main.py
import json
import os
from pathlib import Path
from back.agrobot_chat import get_agro_response
from back.tts_engine import text_to_speech

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent
TRANSCRIPT_FILE = SCRIPT_DIR / 'transcripts' / 'latest.json'

def read_latest_transcript():
    """Read the latest transcript from JSON file"""
    try:
        with open(TRANSCRIPT_FILE, 'r', encoding='utf-8') as f:
            transcript_data = json.load(f)
            return transcript_data['transcript_english']
    except Exception as e:
        print(f"⚠️ Could not read transcript: {e}")
        return None

print("🌾 AgroBot Voice Assistant 🌱")
print("Ask about crops, soil, irrigation, or pest management.")
print("Type 'exit' to quit.\n")

# Choose language for voice
print("Available languages: hi (Hindi), te (Telugu), ta (Tamil), en (English)")
language = input("🎙️ Choose output voice language [default=en]: ").strip() or "en"

# Track the last processed transcript to avoid duplicates
last_transcript = None
first_run = True

while True:
    # Read the latest transcript from file on each iteration
    current_transcript = read_latest_transcript()
    
    # Use the transcript automatically if it's new and different from last time
    if first_run and current_transcript:
        user_input = current_transcript
        print(f"\n👨‍🌾 You (from latest.json): {user_input}")
        last_transcript = current_transcript
        first_run = False
    elif current_transcript and current_transcript != last_transcript:
        # New transcript detected
        print(f"\n🔔 New transcript detected: {current_transcript}")
        use_new = input("Use this transcript? (y/n) [y]: ").strip().lower()
        if use_new in ['', 'y', 'yes']:
            user_input = current_transcript
            print(f"👨‍🌾 You: {user_input}")
            last_transcript = current_transcript
        else:
            user_input = input("\n👨‍🌾 You: ")
    else:
        # No new transcript, ask for manual input
        user_input = input("\n👨‍🌾 You: ")

    if user_input.lower() in ["exit", "quit"]:
        print("🤖 AgroBot: Goodbye! Wishing you a good harvest 🌾")
        break

    # Get Gemini response
    response_text = get_agro_response(user_input)
    print(f"🤖 AgroBot: {response_text}")

    # Speak it aloud
    text_to_speech(response_text, lang_code=language)
