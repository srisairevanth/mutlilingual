# Test script to verify all imports work
print("Testing imports...")

try:
    print("1. Testing json import...")
    import json
    print("   ✅ json imported")
    
    print("2. Testing dotenv import...")
    from dotenv import load_dotenv
    print("   ✅ dotenv imported")
    
    print("3. Testing gtts import...")
    from gtts import gTTS
    print("   ✅ gtts imported")
    
    print("4. Testing deep_translator import...")
    from deep_translator import GoogleTranslator
    print("   ✅ deep_translator imported")
    
    print("5. Testing reading latest.json...")
    with open('transcripts/latest.json', 'r', encoding='utf-8') as f:
        transcript_data = json.load(f)
        input_value = transcript_data['transcript_english']
    print(f"   ✅ Read transcript: '{input_value}'")
    
    print("\n✅ ALL IMPORTS SUCCESSFUL!")
    print("\n⚠️  Next step: Create .env file with GOOGLE_API_KEY to run main.py")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
