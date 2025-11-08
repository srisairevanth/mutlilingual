# Backend JSON Output Access Guide

## 📍 Where to Find JSON Output

### 1. **In the Streamlit UI** (Frontend)

After transcription completes, look for the expandable section:
- **Location**: Below the transcript text area
- **Label**: "📋 View JSON Output (for API integration)"
- **Action**: Click to expand and view formatted JSON

### 2. **In Terminal/Console** (Backend Logs)

The application logs JSON data to the console where Streamlit is running.

**To see logs:**
```bash
# Look at the terminal where you ran:
streamlit run app.py

# You'll see log messages like:
INFO:__main__:Transcription successful: te (95.00%)
INFO:__main__:Translation to English completed
```

### 3. **In Python Code** (Programmatic Access)

#### Option A: Access from Session State (in Streamlit)

```python
import streamlit as st
import json

# After transcription, data is in session state
if 'transcript' in st.session_state:
    json_output = {
        "transcript_original": st.session_state['transcript'],
        "transcript_english": st.session_state['transcript_english'],
        "detected_language": st.session_state['detected_language'],
        "language_name": st.session_state['language_name']
    }
    
    # Print to console (visible in terminal)
    print(json.dumps(json_output, indent=2, ensure_ascii=False))
```

#### Option B: Direct Function Call

```python
from app import transcribe_audio_with_detection
from faster_whisper import WhisperModel

# Load model
model = WhisperModel("large-v3", device="cpu", compute_type="int8")

# Transcribe
result = transcribe_audio_with_detection(
    audio_path="audio.wav",
    model=model,
    beam_size=5,
    best_of=5
)

# Access JSON
if result['success']:
    json_data = {
        "transcript_original": result['text'],
        "transcript_english": result['text_english'],
        "detected_language": result['detected_language'],
        "language_name": result['language_name'],
        "confidence": result['language_probability'],
        "model": "whisper-large-v3"
    }
    print(json.dumps(json_data, indent=2))
```

### 4. **Save to File** (Persistent Storage)

#### Method 1: Add to app.py

Add this code to your `app.py` after the transcription section:

```python
# After: if result['success']:
import json
from datetime import datetime

# Create JSON output
json_output = {
    "timestamp": datetime.now().isoformat(),
    "transcript_original": result['text'],
    "transcript_english": result['text_english'],
    "detected_language": result['detected_language'],
    "language_name": result['language_name'],
    "confidence": result['language_probability'],
    "model": "whisper-large-v3"
}

# Save to file
filename = f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, 'w', encoding='utf-8') as f:
    json.dump(json_output, f, indent=2, ensure_ascii=False)

print(f"✓ JSON saved to: {filename}")
```

#### Method 2: Use the Logger Utility

```python
from log_json_output import log_json_output, save_json_to_file

# After transcription
if result['success']:
    # Log to JSONL file (appends to daily log)
    log_json_output(result)
    
    # Or save individual JSON file
    save_json_to_file(result, "latest_transcript.json")
```

### 5. **View in Browser DevTools** (Advanced)

1. Open browser DevTools (F12)
2. Go to Console tab
3. Run Streamlit app
4. After transcription, type in console:
```javascript
// Access Streamlit's session state (if exposed)
console.log(window.streamlitSessionState)
```

## 🔧 Practical Examples

### Example 1: Print to Console

Add to `app.py` at line ~426 (after `if result['success']:`):

```python
# Print JSON to console
import json
print("\n" + "="*60)
print("JSON OUTPUT:")
print("="*60)
print(json.dumps({
    "transcript_original": result['text'],
    "transcript_english": result['text_english'],
    "detected_language": result['detected_language'],
    "language_name": result['language_name'],
    "confidence": result['language_probability']
}, indent=2, ensure_ascii=False))
print("="*60 + "\n")
```

### Example 2: Save to File with Timestamp

```python
from datetime import datetime
import json
from pathlib import Path

# Create output directory
output_dir = Path("transcripts")
output_dir.mkdir(exist_ok=True)

# Save JSON
if result['success']:
    filename = output_dir / f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    json_output = {
        "timestamp": datetime.now().isoformat(),
        "transcript_original": result['text'],
        "transcript_english": result['text_english'],
        "detected_language": result['detected_language'],
        "language_name": result['language_name'],
        "confidence": result['language_probability'],
        "model": "whisper-large-v3"
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(json_output, f, indent=2, ensure_ascii=False)
    
    st.success(f"✓ JSON saved to: {filename}")
```

### Example 3: Send to API Endpoint

```python
import requests
import json

if result['success']:
    json_output = {
        "transcript_original": result['text'],
        "transcript_english": result['text_english'],
        "detected_language": result['detected_language'],
        "language_name": result['language_name'],
        "confidence": result['language_probability']
    }
    
    # Send to your API
    try:
        response = requests.post(
            'https://your-api.com/transcripts',
            json=json_output,
            headers={'Content-Type': 'application/json'}
        )
        print(f"API Response: {response.status_code}")
    except Exception as e:
        print(f"API Error: {e}")
```

## 📂 File Locations

### Default Locations:

1. **Console Output**: Terminal where `streamlit run app.py` is running
2. **Log Files**: `logs/transcripts_YYYYMMDD.jsonl` (if using logger)
3. **JSON Files**: Current directory or `transcripts/` folder
4. **Session State**: In-memory (Streamlit session)

### Recommended Structure:

```
multilingual-stt/
├── app.py
├── logs/
│   └── transcripts_20251106.jsonl    # Daily log file
├── transcripts/
│   ├── transcript_20251106_190530.json
│   ├── transcript_20251106_190645.json
│   └── latest_transcript.json
└── output.json                        # Latest output
```

## 🚀 Quick Start: See JSON Output Now

### Option 1: Check Terminal

1. Look at the terminal where Streamlit is running
2. After transcription, you'll see log messages
3. Add print statements to see full JSON

### Option 2: Use Test Script

```bash
# Run the test script
python test_json_output.py your_audio.wav

# This will:
# 1. Transcribe the audio
# 2. Print JSON to console
# 3. Save to transcript_output.json
```

### Option 3: Add to Streamlit App

Add this code block in `app.py` after line 426:

```python
# DEBUG: Print JSON to console
if result['success']:
    import json
    print("\n🔍 JSON OUTPUT:")
    print(json.dumps({
        "transcript_original": result['text'],
        "transcript_english": result['text_english'],
        "detected_language": result['detected_language'],
        "language_name": result['language_name'],
        "confidence": result['language_probability']
    }, indent=2, ensure_ascii=False))
```

Then check your terminal after transcription!

## 🔍 Debugging Tips

### 1. Enable Debug Logging

Add to top of `app.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. Print Result Dictionary

```python
if result['success']:
    print("Full result dictionary:")
    print(result)
```

### 3. Check Session State

Add a debug section in Streamlit:
```python
with st.expander("🐛 Debug: Session State"):
    st.write(st.session_state)
```

## 📊 Monitoring JSON Output

### Real-time Monitoring

```bash
# Watch the log file in real-time (Linux/Mac)
tail -f logs/transcripts_20251106.jsonl

# Windows PowerShell
Get-Content logs/transcripts_20251106.jsonl -Wait -Tail 10
```

### Parse JSONL Log

```python
import json

# Read all transcripts from log
with open('logs/transcripts_20251106.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        print(f"{data['timestamp']}: {data['language_name']} - {data['transcript_english']}")
```

## ✅ Summary

**Easiest Ways to See JSON:**

1. **UI**: Click "📋 View JSON Output" expander in Streamlit
2. **Console**: Check terminal where `streamlit run app.py` is running
3. **File**: Add save-to-file code in app.py
4. **Test**: Run `python test_json_output.py audio.wav`

**Best for Production:**

- Use `log_json_output.py` to automatically log all transcriptions
- Save to database or send to API endpoint
- Monitor log files for debugging
