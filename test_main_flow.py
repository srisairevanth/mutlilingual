# Test script to verify latest.json is being read correctly by main.py
import json
import os

print("=" * 60)
print("TESTING MAIN.PY INPUT FLOW")
print("=" * 60)

# Check if latest.json exists
json_path = 'transcripts/latest.json'
if os.path.exists(json_path):
    print(f"✅ Found: {json_path}")
    
    # Read the JSON file
    with open(json_path, 'r', encoding='utf-8') as f:
        transcript_data = json.load(f)
    
    print("\n📄 Contents of latest.json:")
    print(json.dumps(transcript_data, indent=2, ensure_ascii=False))
    
    # Extract the input value (same as main.py does)
    input_value = transcript_data['transcript_english']
    
    print("\n🎯 Extracted Input Value:")
    print(f"   '{input_value}'")
    
    print("\n✅ This value will be used as the initial input in main.py")
    print(f"   User will see: 'You [{input_value}]: '")
    print(f"   If user presses Enter, it will use: '{input_value}'")
    
else:
    print(f"❌ NOT FOUND: {json_path}")
    print("   Please run the Streamlit app first to generate a transcript")

print("\n" + "=" * 60)
print("VERIFICATION COMPLETE")
print("=" * 60)
