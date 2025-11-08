# 🎤 Multilingual Speech-to-Text with Auto Language Detection

> **Production-ready** speech-to-text application powered by **Whisper Large-v3** with automatic language detection for 90+ languages. Optimized for Indian languages (Telugu, Hindi, Tamil, etc.) and ready for AI integration.

## ✨ Key Features

- 🌐 **Automatic Language Detection** - No need to specify language, detects 90+ languages automatically
- 🎯 **Whisper Large-v3** - State-of-the-art accuracy and language detection
- 🔊 **Audio Preprocessing** - Automatic conversion to 16kHz mono WAV for optimal results
- 📊 **Confidence Scoring** - Returns language detection confidence for reliability
- 🤖 **AI-Ready** - Transcript data ready for Gemini, ChatGPT, or other AI models
- 🛡️ **Production-Safe** - Comprehensive error handling and graceful degradation
- 🎙️ **Multiple Input Methods** - Microphone recording or file upload
- 📝 **Rich Metadata** - Language code, name, and confidence included with transcript

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **FFmpeg** (for audio processing)
   ```bash
   # Windows
   winget install Gyan.FFmpeg
   
   # macOS
   brew install ffmpeg
   
   # Linux
   sudo apt-get install ffmpeg
   ```

### Installation

```bash
# Clone or navigate to project directory
cd multilingual-stt

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Web Interface

1. **Select Model** (default: large-v3)
   - Large-v3: Best accuracy (recommended)
   - Medium: Good balance
   - Small/Base/Tiny: Faster but less accurate

2. **Adjust Parameters** (optional)
   - Beam Size: Higher = more accurate but slower
   - Best Of: Number of candidates to consider

3. **Choose Input Method**
   - **Microphone**: Record audio directly
   - **File Upload**: Upload audio file (WAV, MP3, M4A, etc.)

4. **View Results**
   - Detected language with confidence score
   - Transcribed text in original language
   - JSON format for API integration

### Command Line Interface

```bash
# Transcribe a file
python stt_cli.py audio.wav --lang auto --model large-v3

# Record and transcribe
python record_and_transcribe.py --seconds 10 --lang auto --model large-v3
```

## 🔧 Advanced Features

### Audio Preprocessing

All audio is automatically preprocessed:
- Converted to 16kHz sample rate
- Converted to mono channel
- Normalized to prevent clipping
- Saved as 16-bit PCM WAV

### Language Detection

Supports 90+ languages including:

**Indian Languages:**
- Telugu (te), Hindi (hi), Tamil (ta)
- Bengali (bn), Marathi (mr), Gujarati (gu)
- Kannada (kn), Malayalam (ml), Punjabi (pa)
- Urdu (ur)

**International Languages:**
- English, Spanish, French, German
- Chinese, Japanese, Korean
- Arabic, Russian, Portuguese
- And many more!

### Confidence Scoring

- Returns probability score (0.0 to 1.0)
- Warns when confidence < 50%
- Helps identify mixed languages or poor audio

## 🤖 AI Integration (Gemini)

### Setup

```bash
# Install Gemini library
pip install google-generativeai

# Set API key
export GEMINI_API_KEY='your-api-key-here'
```

### Usage

```python
from gemini_integration import send_to_gemini

# After transcription
result = send_to_gemini(
    transcript=st.session_state['transcript'],
    detected_language=st.session_state['detected_language'],
    api_key='your-api-key'
)

if result['success']:
    print(result['response'])
```

### Streamlit Integration

```python
# Add to your Streamlit app
if st.button("🤖 Send to Gemini"):
    gemini_result = send_to_gemini(
        transcript=st.session_state['transcript'],
        detected_language=st.session_state['detected_language'],
        api_key=st.secrets['GEMINI_API_KEY']
    )
    st.write(gemini_result['response'])
```

## 📊 Output Format

### Transcript Data Structure

```python
{
    'text': 'Transcribed text here',
    'detected_language': 'en',
    'language_name': 'English',
    'language_probability': 0.95,
    'success': True,
    'error': None
}
```

### JSON API Format

```json
{
  "transcript": "Transcribed text here",
  "metadata": {
    "source": "whisper-large-v3",
    "language": {
      "code": "en",
      "name": "English",
      "confidence": 0.95
    }
  }
}
```

## 🎯 Best Practices

### For Best Accuracy

1. **Audio Quality**
   - Use quiet environment
   - Position microphone 6-12 inches away
   - Use good quality microphone
   - Minimize background noise

2. **Model Selection**
   - Use large-v3 for best results
   - Use medium for faster processing
   - Use small/tiny only for quick tests

3. **Language Detection**
   - Use audio with single dominant language
   - Avoid mixing multiple languages in one recording
   - Speak clearly and at moderate pace

### For Production Use

1. **Error Handling**
   - Always check `result['success']` before using transcript
   - Handle low confidence scores appropriately
   - Implement retry logic for failures

2. **Performance**
   - Cache model loading with `@st.cache_resource`
   - Use appropriate model size for your use case
   - Consider GPU acceleration for high volume

3. **Security**
   - Store API keys in environment variables
   - Use `.streamlit/secrets.toml` for Streamlit apps
   - Implement file size limits (recommended: 200MB)

## 📁 Project Structure

```
multilingual-stt/
├── app.py                      # Main Streamlit app (UPGRADED)
├── gemini_integration.py       # Gemini AI helper functions
├── example_gemini_usage.py     # Usage examples
├── stt_cli.py                  # CLI tool
├── record_and_transcribe.py    # CLI recording tool
├── requirements.txt            # Python dependencies
├── packages.txt                # System packages
├── UPGRADE_SUMMARY.md          # Detailed upgrade notes
├── README_UPGRADED.md          # This file
└── README.md                   # Original documentation
```

## 🔍 Troubleshooting

### Common Issues

**Issue**: FFmpeg not found
```bash
# Solution: Install FFmpeg and add to PATH
winget install Gyan.FFmpeg  # Windows
brew install ffmpeg          # macOS
sudo apt install ffmpeg      # Linux
```

**Issue**: Model download slow
```
Solution: First download takes time (large-v3 is ~3GB)
Subsequent loads use cached model
```

**Issue**: Low confidence scores
```
Solution: 
- Improve audio quality
- Reduce background noise
- Use single language per recording
```

**Issue**: Out of memory
```
Solution: Use smaller model (medium or small)
Or increase system RAM
```

**Issue**: Preprocessing fails
```
Solution: App automatically falls back to original file
Check FFmpeg installation
```

## 📈 Performance Benchmarks

### Model Comparison (10-second audio on CPU)

| Model    | Size  | Time  | Accuracy | Memory |
|----------|-------|-------|----------|--------|
| large-v3 | 3GB   | 20-30s| Excellent| 6GB    |
| medium   | 1.5GB | 10-15s| Good     | 4GB    |
| small    | 500MB | 5-8s  | Decent   | 2GB    |
| base     | 150MB | 2-4s  | Fair     | 1GB    |
| tiny     | 75MB  | 1-2s  | Poor     | 500MB  |

*Note: GPU acceleration can be 5-10x faster*

## 🔐 Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **File Uploads**: Implement size limits and file type validation
3. **Temporary Files**: Automatically cleaned up after processing
4. **Logging**: Sensitive data not logged
5. **Environment Variables**: Use for secrets and configuration

## 🛠️ Development

### Running Tests

```bash
# Test basic transcription
python stt_cli.py test_audio.wav --lang auto --model small

# Test Gemini integration
python example_gemini_usage.py
```

### Adding New Features

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📚 Dependencies

### Core Dependencies
- `faster-whisper>=0.9.0` - Optimized Whisper implementation
- `streamlit>=1.22.0` - Web interface
- `sounddevice>=0.4.6` - Audio recording
- `soundfile>=0.12.1` - Audio file I/O
- `numpy>=1.24.0` - Numerical operations
- `ffmpeg-python>=0.2.0` - Audio preprocessing

### Optional Dependencies
- `google-generativeai>=0.3.0` - Gemini AI integration

## 🤝 Contributing

Contributions are welcome! Please:
1. Follow existing code style
2. Add tests for new features
3. Update documentation
4. Ensure all tests pass

## 📄 License

This project is provided as-is for educational and commercial use.

## 🙏 Acknowledgments

- OpenAI Whisper team for the amazing model
- faster-whisper team for the optimized implementation
- Streamlit team for the excellent framework
- Google for Gemini AI

## 📞 Support

For issues, questions, or suggestions:
1. Check the troubleshooting section
2. Review UPGRADE_SUMMARY.md for detailed information
3. Check example_gemini_usage.py for integration examples

## 🎉 What's New in This Version

✅ Whisper Large-v3 model (best accuracy)
✅ Automatic language detection (90+ languages)
✅ Audio preprocessing (16kHz mono WAV)
✅ Comprehensive language logging
✅ Gemini AI integration ready
✅ Production-safe error handling
✅ Graceful handling of noisy/short audio
✅ Enhanced UI with metrics and tips
✅ Configurable transcription parameters
✅ Session state for AI integration
✅ JSON output for API integration

---

**Ready to transcribe in any language!** 🚀
