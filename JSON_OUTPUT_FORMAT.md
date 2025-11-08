# JSON Output Format with English Translation

## Overview

The application now automatically translates non-English transcripts to English and includes both versions in the JSON output.

## JSON Structure

```json
{
  "transcript_original": "Original transcribed text in detected language",
  "transcript_english": "English translation of the transcript",
  "detected_language": "Language code (e.g., 'te', 'hi', 'en')",
  "language_name": "Full language name (e.g., 'Telugu', 'Hindi', 'English')",
  "confidence": 0.95,
  "model": "whisper-large-v3"
}
```

## Examples

### Example 1: Telugu Audio

**Input**: Telugu speech - "నమస్కారం, మీరు ఎలా ఉన్నారు?"

**JSON Output**:
```json
{
  "transcript_original": "నమస్కారం, మీరు ఎలా ఉన్నారు?",
  "transcript_english": "Hello, how are you?",
  "detected_language": "te",
  "language_name": "Telugu",
  "confidence": 0.95,
  "model": "whisper-large-v3"
}
```

### Example 2: Hindi Audio

**Input**: Hindi speech - "नमस्ते, आप कैसे हैं?"

**JSON Output**:
```json
{
  "transcript_original": "नमस्ते, आप कैसे हैं?",
  "transcript_english": "Hello, how are you?",
  "detected_language": "hi",
  "language_name": "Hindi",
  "confidence": 0.92,
  "model": "whisper-large-v3"
}
```

### Example 3: English Audio

**Input**: English speech - "Hello, how are you?"

**JSON Output**:
```json
{
  "transcript_original": "Hello, how are you?",
  "transcript_english": "Hello, how are you?",
  "detected_language": "en",
  "language_name": "English",
  "confidence": 0.98,
  "model": "whisper-large-v3"
}
```

*Note: For English audio, both fields contain the same text since no translation is needed.*

## Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `transcript_original` | string | The transcribed text in the original detected language |
| `transcript_english` | string | English translation (same as original if already English) |
| `detected_language` | string | ISO 639-1 language code (e.g., 'en', 'hi', 'te') |
| `language_name` | string | Human-readable language name |
| `confidence` | float | Language detection confidence (0.0 to 1.0) |
| `model` | string | Model used for transcription |

## Usage with Gemini AI

### Python Example

```python
import json
from gemini_integration import send_to_gemini

# Get transcript data from session state
transcript_data = {
    'transcript_original': st.session_state['transcript'],
    'transcript_english': st.session_state['transcript_english'],
    'detected_language': st.session_state['detected_language'],
    'language_name': st.session_state['language_name']
}

# Send to Gemini (uses English translation for better understanding)
response = send_to_gemini(
    transcript=transcript_data['transcript_english'],
    detected_language=transcript_data['detected_language'],
    api_key='your-api-key'
)

print(response['response'])
```

### Streamlit Integration

```python
# In your Streamlit app
if st.button("🤖 Send to Gemini"):
    # Use English translation for Gemini
    gemini_result = send_to_gemini(
        transcript=st.session_state['transcript_english'],
        detected_language=st.session_state['detected_language'],
        api_key=st.secrets['GEMINI_API_KEY']
    )
    
    if gemini_result['success']:
        st.write("**Gemini Response:**")
        st.write(gemini_result['response'])
```

## API Integration

### REST API Example

```python
import requests
import json

# Prepare payload
payload = {
    "transcript_original": "నమస్కారం",
    "transcript_english": "Hello",
    "detected_language": "te",
    "language_name": "Telugu",
    "confidence": 0.95,
    "model": "whisper-large-v3"
}

# Send to your API endpoint
response = requests.post(
    'https://your-api.com/process',
    json=payload,
    headers={'Content-Type': 'application/json'}
)

print(response.json())
```

## Session State Variables

The following variables are stored in Streamlit session state:

```python
st.session_state['transcript']           # Original transcript
st.session_state['transcript_english']   # English translation
st.session_state['detected_language']    # Language code
st.session_state['language_name']        # Language name
```

## Benefits of Dual Output

1. **Preserve Original**: Keep the original transcription for accuracy
2. **Universal Understanding**: English translation for AI models and international users
3. **Language Context**: Know what language was detected
4. **Confidence Score**: Assess reliability of detection
5. **Model Traceability**: Track which model version was used

## Translation Quality

- **High Quality**: Whisper's translation is trained on multilingual data
- **Context-Aware**: Maintains context and meaning
- **Automatic**: No additional API calls needed
- **Fast**: Uses the same model for both transcription and translation

## Use Cases

### 1. Multilingual Customer Support
```json
{
  "transcript_original": "मुझे मदद चाहिए",
  "transcript_english": "I need help",
  "detected_language": "hi"
}
```
→ Support agent sees both versions

### 2. Content Moderation
```json
{
  "transcript_original": "అద్భుతమైన ఉత్పత్తి",
  "transcript_english": "Amazing product",
  "detected_language": "te"
}
```
→ Automated systems can process English version

### 3. Analytics & Insights
```json
{
  "transcript_original": "यह बहुत अच्छा है",
  "transcript_english": "This is very good",
  "detected_language": "hi"
}
```
→ Sentiment analysis on English translation

### 4. Voice Commands
```json
{
  "transcript_original": "వాతావరణం ఎలా ఉంది",
  "transcript_english": "How is the weather",
  "detected_language": "te"
}
```
→ Command processing in English

## Notes

- Translation only occurs for non-English languages
- For English audio, both fields contain identical text
- Translation happens automatically during transcription
- No additional processing time for languages already in English
- Uses Whisper's built-in translation capability (task="translate")

## Performance

- **English Audio**: Single transcription pass
- **Non-English Audio**: Two passes (transcribe + translate)
- **Additional Time**: ~1.5x processing time for non-English
- **Quality**: Same high quality as transcription

## Error Handling

If translation fails:
```json
{
  "transcript_original": "Original text",
  "transcript_english": "Original text",  // Fallback to original
  "detected_language": "te",
  "language_name": "Telugu",
  "confidence": 0.85,
  "model": "whisper-large-v3"
}
```

The system gracefully falls back to the original text if translation encounters an error.
