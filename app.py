# -*- coding: utf-8 -*-
import streamlit as st
from faster_whisper import WhisperModel
import tempfile
import os
import sounddevice as sd
import soundfile as sf
import numpy as np
from pathlib import Path
import logging
from typing import Tuple, Optional, Dict
import subprocess
import json
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create output directories
OUTPUT_DIR = Path("transcripts")
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)

def save_json_output(result: Dict, save_to_file: bool = True) -> Optional[str]:
    """
    Save JSON output to file and return the JSON string.
    
    Args:
        result: Transcription result dictionary
        save_to_file: Whether to save to file (default: True)
    
    Returns:
        Path to saved JSON file or None
    """
    if not result.get('success'):
        return None
    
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
    
    if save_to_file:
        # Save to individual JSON file with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_file = OUTPUT_DIR / f"transcript_{timestamp}.json"
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_output, f, indent=2, ensure_ascii=False)
        
        # Also save as latest.json for easy access
        latest_file = OUTPUT_DIR / "latest.json"
        with open(latest_file, 'w', encoding='utf-8') as f:
            json.dump(json_output, f, indent=2, ensure_ascii=False)
        
        # Append to daily log file (JSONL format)
        log_file = LOGS_DIR / f"transcripts_{datetime.now().strftime('%Y%m%d')}.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(json_output, ensure_ascii=False) + '\n')
        
        logger.info(f"JSON saved to: {json_file}")
        
        # Print to console for backend visibility
        print("\n" + "="*60)
        print("JSON OUTPUT SAVED")
        print("="*60)
        print(json.dumps(json_output, indent=2, ensure_ascii=True))
        print("="*60)
        print(f"File: {json_file}")
        print(f"Latest: {latest_file}")
        print(f"Log: {log_file}")
        print("="*60 + "\n")
        
        return str(json_file)
    
    return None

def preprocess_audio(input_path: str, output_path: str, target_sr: int = 16000) -> bool:
    """
    Preprocess audio: convert to 16kHz mono WAV format using FFmpeg.
    
    Args:
        input_path: Path to input audio file
        output_path: Path to save preprocessed audio
        target_sr: Target sample rate (default: 16000 Hz)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Use FFmpeg to convert audio to 16kHz mono WAV
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-ar', str(target_sr),  # Resample to 16kHz
            '-ac', '1',  # Convert to mono
            '-sample_fmt', 's16',  # 16-bit PCM
            '-y',  # Overwrite output file
            output_path
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30
        )
        
        if result.returncode == 0:
            logger.info(f"Audio preprocessed successfully: {output_path}")
            return True
        else:
            logger.error(f"FFmpeg error: {result.stderr.decode()}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error("Audio preprocessing timed out")
        return False
    except Exception as e:
        logger.error(f"Error preprocessing audio: {str(e)}")
        return False

def record_audio(duration: int, samplerate: int = 16000) -> Tuple[Optional[np.ndarray], Optional[int]]:
    """
    Record audio from microphone with error handling.
    
    Args:
        duration: Recording duration in seconds
        samplerate: Sample rate in Hz (default: 16000)
    
    Returns:
        Tuple of (audio_data, samplerate) or (None, None) on error
    """
    try:
        with st.spinner("🎙️ Recording... Please speak now"):
            audio_data = sd.rec(
                int(duration * samplerate),
                samplerate=samplerate,
                channels=1,
                dtype="float32"
            )
            sd.wait()
            
            if audio_data.size == 0:
                st.error("No audio was recorded. Please check your microphone.")
                return None, None
            
            # Normalize audio to prevent clipping
            audio_data = audio_data / np.max(np.abs(audio_data) + 1e-8)
            
            logger.info(f"Recorded {duration}s of audio at {samplerate}Hz")
            return audio_data, samplerate
            
    except Exception as e:
        logger.error(f"Recording error: {str(e)}")
        st.error(f"Error recording audio: {str(e)}")
        return None, None

def transcribe_audio_with_detection(
    audio_path: str,
    model: WhisperModel,
    beam_size: int = 5,
    best_of: int = 5
) -> Dict[str, any]:
    """
    Transcribe audio with automatic language detection using Whisper large-v3.
    
    Args:
        audio_path: Path to audio file
        model: WhisperModel instance
        beam_size: Beam size for decoding (higher = more accurate but slower)
        best_of: Number of candidates to consider (higher = more accurate)
    
    Returns:
        Dictionary containing:
            - text: Transcribed text in original language
            - text_english: English translation of the text
            - detected_language: Detected language code
            - language_name: Full language name
            - language_probability: Confidence score
            - success: Boolean indicating success
            - error: Error message if any
    """
    result = {
        'text': '',
        'text_english': '',
        'detected_language': None,
        'language_name': None,
        'language_probability': 0.0,
        'success': False,
        'error': None
    }
    
    try:
        # Preprocess audio to 16kHz mono WAV
        preprocessed_path = audio_path.replace('.wav', '_preprocessed.wav')
        if not preprocess_audio(audio_path, preprocessed_path):
            # Fallback to original file if preprocessing fails
            preprocessed_path = audio_path
            st.warning("Audio preprocessing failed, using original file")
        
        # Transcribe with automatic language detection
        logger.info("Starting transcription with automatic language detection...")
        
        segments, info = model.transcribe(
            preprocessed_path,
            language=None,  # Enable automatic language detection
            task="transcribe",  # Transcribe in original language
            beam_size=beam_size,
            best_of=best_of,
            vad_filter=True,  # Voice Activity Detection
            vad_parameters=dict(
                min_silence_duration_ms=500,  # Minimum silence duration
                threshold=0.5  # VAD threshold
            ),
            temperature=0.0,  # Deterministic output
            compression_ratio_threshold=2.4,
            log_prob_threshold=-1.0,
            no_speech_threshold=0.6,
            condition_on_previous_text=True
        )
        
        # Extract transcribed text
        text_parts = []
        for seg in segments:
            if seg.text and seg.text.strip():
                text_parts.append(seg.text.strip())
        
        full_text = " ".join(text_parts)
        
        # Get language information
        detected_lang = info.language
        lang_prob = getattr(info, 'language_probability', 0.0)
        
        # Language code to name mapping
        language_names = {
            'en': 'English',
            'hi': 'Hindi',
            'te': 'Telugu',
            'ta': 'Tamil',
            'bn': 'Bengali',
            'mr': 'Marathi',
            'gu': 'Gujarati',
            'kn': 'Kannada',
            'ml': 'Malayalam',
            'pa': 'Punjabi',
            'ur': 'Urdu',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'zh': 'Chinese',
            'ja': 'Japanese',
            'ko': 'Korean',
            'ar': 'Arabic',
            'ru': 'Russian',
            'pt': 'Portuguese'
        }
        
        lang_name = language_names.get(detected_lang, detected_lang.upper())
        
        # Translate to English if not already in English
        english_text = full_text
        if full_text and detected_lang != 'en':
            try:
                logger.info(f"Translating {detected_lang} to English...")
                st.info("🔄 Translating to English...")
                
                # Transcribe again with translation task - use higher quality settings
                segments_en, info_en = model.transcribe(
                    preprocessed_path,
                    language=detected_lang,
                    task="translate",  # Translate to English
                    beam_size=max(beam_size, 5),  # Use at least beam_size 5 for translation
                    best_of=max(best_of, 5),  # Use at least best_of 5 for translation
                    patience=1.0,  # Patience for beam search
                    length_penalty=1.0,  # Length penalty
                    repetition_penalty=1.0,  # Repetition penalty
                    vad_filter=True,
                    vad_parameters=dict(
                        min_silence_duration_ms=500,
                        threshold=0.5
                    ),
                    temperature=0.0,  # Deterministic
                    compression_ratio_threshold=2.4,
                    log_prob_threshold=-1.0,
                    no_speech_threshold=0.6,
                    condition_on_previous_text=True,
                    initial_prompt=None,  # Let model decide
                    word_timestamps=False
                )
                
                english_parts = []
                for seg in segments_en:
                    if seg.text and seg.text.strip():
                        english_parts.append(seg.text.strip())
                
                english_text = " ".join(english_parts)
                
                if english_text:
                    logger.info(f"Translation completed: {english_text[:100]}...")
                else:
                    logger.warning("Translation returned empty, using original")
                    english_text = full_text
                
            except Exception as e:
                logger.warning(f"Translation failed: {str(e)}")
                english_text = full_text  # Fallback to original
        
        # Clean up preprocessed file
        if preprocessed_path != audio_path and os.path.exists(preprocessed_path):
            try:
                os.remove(preprocessed_path)
            except:
                pass
        
        if full_text:
            result.update({
                'text': full_text,
                'text_english': english_text,
                'detected_language': detected_lang,
                'language_name': lang_name,
                'language_probability': lang_prob,
                'success': True
            })
            
            logger.info(f"Transcription successful: {detected_lang} ({lang_prob:.2%})")
            
            # Display results
            if detected_lang != 'en':
                st.success(f"✨ Detected Language: **{lang_name}** (Confidence: {lang_prob:.2%}) | Translated to English ✓")
            else:
                st.success(f"✨ Detected Language: **{lang_name}** (Confidence: {lang_prob:.2%})")
            
            # Optional: Add fallback language detection for verification
            if lang_prob < 0.5:
                st.warning(f"⚠️ Low confidence in language detection ({lang_prob:.2%}). Results may be inaccurate.")
        else:
            result['error'] = "No speech detected in audio"
            st.warning("⚠️ No speech detected. Please try again with clearer audio.")
            logger.warning("No speech detected in audio")
            
    except Exception as e:
        error_msg = f"Transcription error: {str(e)}"
        result['error'] = error_msg
        logger.error(error_msg, exc_info=True)
        st.error(f"❌ Error during transcription: {str(e)}")
    
    return result

def main():
    st.set_page_config(
        page_title="Multilingual Speech-to-Text",
        page_icon="🎤",
        layout="wide"
    )
    
    st.title("🎤 Multilingual Speech-to-Text with Auto Language Detection")
    st.markdown("*Powered by Whisper Large-v3 with automatic language detection*")

    with st.sidebar:
        st.header("⚙️ Settings")
        
        model_size = st.selectbox(
            "Model Size",
            ["tiny", "base", "small", "medium", "large-v3"],
            index=4,  # Default to large-v3
            help="Large-v3 provides the best accuracy and language detection"
        )
        
        beam_size = st.slider(
            "Beam Size",
            min_value=1,
            max_value=10,
            value=5,
            help="Higher values = more accurate but slower"
        )
        
        best_of = st.slider(
            "Best Of",
            min_value=1,
            max_value=10,
            value=5,
            help="Number of candidates to consider"
        )
        
        st.info("ℹ️ Running on CPU mode")
        st.info("🌐 Automatic language detection enabled")
        st.info("📝 Transcribes in original language")
        
        with st.expander("ℹ️ Supported Languages"):
            st.markdown("""
            - 🇮🇳 Indian: Telugu, Hindi, Tamil, Bengali, Marathi, Gujarati, Kannada, Malayalam, Punjabi, Urdu
            - 🌍 International: English, Spanish, French, German, Chinese, Japanese, Korean, Arabic, Russian, Portuguese
            - And 90+ more languages!
            """)

    # Initialize model with caching
    @st.cache_resource
    def load_model(model_name: str):
        """Load and cache the Whisper model"""
        try:
            logger.info(f"Loading Whisper model: {model_name}")
            model = WhisperModel(
                model_name,
                device="cpu",
                compute_type="int8",
                download_root=None,
                local_files_only=False
            )
            logger.info(f"Model {model_name} loaded successfully")
            return model
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            st.error(f"Failed to load model: {str(e)}")
            return None
    
    with st.spinner(f"Loading {model_size} model... (First time may take a few minutes)"):
        model = load_model(model_size)
    
    if model is None:
        st.error("Failed to load model. Please try again.")
        return

    # Create tabs for different input methods
    tab1, tab2 = st.tabs(["🎙️ Microphone Recording", "📁 Upload Audio File"])
    
    with tab1:
        st.info("ℹ️ Make sure your microphone is connected and permissions are granted")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            duration = st.slider("Recording duration (seconds)", 1, 60, 10)
        with col2:
            st.metric("Sample Rate", "16 kHz")
        
        if st.button("🔴 Start Recording", type="primary", use_container_width=True):
            audio_data, samplerate = record_audio(duration)
            
            if audio_data is not None:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    sf.write(tmp.name, audio_data, samplerate)
                    tmp_path = tmp.name
                
                # Allow users to play back their recording
                st.audio(tmp_path, format='audio/wav')
                st.info("👆 You can play back your recording above")
                
                # Transcribe with automatic language detection
                with st.spinner("🔄 Preprocessing and transcribing audio..."):
                    result = transcribe_audio_with_detection(
                        tmp_path,
                        model,
                        beam_size=beam_size,
                        best_of=best_of
                    )
                
                if result['success']:
                    # Save JSON output to file
                    json_file_path = save_json_output(result)
                    
                    # Display detected language info
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Detected Language", result['language_name'])
                    with col2:
                        st.metric("Confidence", f"{result['language_probability']:.1%}")
                    with col3:
                        st.metric("Language Code", result['detected_language'].upper())
                    
                    # Display transcript in original language
                    st.subheader("📝 Original Transcript")
                    transcript_text = st.text_area(
                        f"Transcribed Text ({result['language_name']})",
                        value=result['text'],
                        height=150,
                        label_visibility="collapsed"
                    )
                    
                    # Display English translation if different
                    if result['detected_language'] != 'en':
                        st.subheader("🌐 English Translation")
                        english_text = st.text_area(
                            "English Translation",
                            value=result['text_english'],
                            height=150,
                            label_visibility="collapsed"
                        )
                    
                    # Prepare data for Gemini integration
                    st.session_state['transcript'] = result['text']
                    st.session_state['transcript_english'] = result['text_english']
                    st.session_state['detected_language'] = result['detected_language']
                    st.session_state['language_name'] = result['language_name']
                    
                    st.success("✅ Ready to send to Gemini or other AI models!")
                    
                    # Show where JSON was saved
                    if json_file_path:
                        st.info(f"💾 JSON automatically saved to: `{json_file_path}`")
                    
                    # Optional: Show JSON format for API integration
                    with st.expander("📋 View JSON Output (for API integration)"):
                        import json
                        json_output = {
                            "transcript_original": result['text'],
                            "transcript_english": result['text_english'],
                            "detected_language": result['detected_language'],
                            "language_name": result['language_name'],
                            "confidence": result['language_probability'],
                            "model": "whisper-large-v3"
                        }
                        st.json(json_output)
                
                # Clean up
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass

    with tab2:
        st.info("📤 Upload an audio file in any format (WAV, MP3, M4A, OGG, FLAC, AAC)")
        
        uploaded = st.file_uploader(
            "Choose an audio file",
            type=["wav", "mp3", "m4a", "ogg", "flac", "aac", "webm", "opus"],
            help="Maximum file size: 200MB"
        )
        
        if uploaded:
            # Display audio player
            st.audio(uploaded, format=f'audio/{uploaded.name.split(".")[-1]}')
            
            # Save uploaded file
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded.name.split('.')[-1]}") as tmp:
                tmp.write(uploaded.read())
                tmp_path = tmp.name
            
            # Transcribe button
            if st.button("🚀 Transcribe Audio", type="primary", use_container_width=True):
                with st.spinner("🔄 Preprocessing and transcribing audio..."):
                    result = transcribe_audio_with_detection(
                        tmp_path,
                        model,
                        beam_size=beam_size,
                        best_of=best_of
                    )
                
                if result['success']:
                    # Save JSON output to file
                    json_file_path = save_json_output(result)
                    
                    # Display detected language info
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Detected Language", result['language_name'])
                    with col2:
                        st.metric("Confidence", f"{result['language_probability']:.1%}")
                    with col3:
                        st.metric("Language Code", result['detected_language'].upper())
                    
                    # Display transcript in original language
                    st.subheader("📝 Original Transcript")
                    transcript_text = st.text_area(
                        f"Transcribed Text ({result['language_name']})",
                        value=result['text'],
                        height=150,
                        label_visibility="collapsed"
                    )
                    
                    # Display English translation if different
                    if result['detected_language'] != 'en':
                        st.subheader("🌐 English Translation")
                        english_text = st.text_area(
                            "English Translation",
                            value=result['text_english'],
                            height=150,
                            label_visibility="collapsed"
                        )
                    
                    # Prepare data for Gemini integration
                    st.session_state['transcript'] = result['text']
                    st.session_state['transcript_english'] = result['text_english']
                    st.session_state['detected_language'] = result['detected_language']
                    st.session_state['language_name'] = result['language_name']
                    
                    st.success("✅ Ready to send to Gemini or other AI models!")
                    
                    # Show where JSON was saved
                    if json_file_path:
                        st.info(f"💾 JSON automatically saved to: `{json_file_path}`")
                    
                    # Optional: Show JSON format for API integration
                    with st.expander("📋 View JSON Output (for API integration)"):
                        import json
                        json_output = {
                            "transcript_original": result['text'],
                            "transcript_english": result['text_english'],
                            "detected_language": result['detected_language'],
                            "language_name": result['language_name'],
                            "confidence": result['language_probability'],
                            "model": "whisper-large-v3"
                        }
                        st.json(json_output)
            
            # Clean up
            try:
                os.remove(tmp_path)
            except Exception:
                pass
    
    # Footer with usage tips
    with st.expander("💡 Tips for Best Results"):
        st.markdown("""
        ### Audio Quality Tips:
        - 🎯 **Clear Speech**: Speak clearly and at a moderate pace
        - 🔇 **Quiet Environment**: Minimize background noise
        - 🎤 **Good Microphone**: Use a quality microphone positioned 6-12 inches from your mouth
        - 📊 **Sample Rate**: Audio is automatically normalized to 16kHz mono for optimal results
        
        ### Model Selection:
        - **large-v3**: Best accuracy and language detection (recommended)
        - **medium**: Good balance of speed and accuracy
        - **small**: Faster but less accurate
        - **tiny/base**: Quick tests only
        
        ### Language Detection:
        - Automatic detection works for 90+ languages
        - Low confidence (<50%) may indicate mixed languages or poor audio quality
        - For best results, use audio with a single dominant language
        
        ### Translation Quality:
        - **Whisper Translation**: Uses AI-based translation (may not be literal)
        - **Best for**: General meaning and context
        - **Note**: For precise translations, consider using the original transcript with a dedicated translation service
        - **Tip**: Increase Beam Size to 8-10 for better translation quality
        """)

if __name__ == "__main__":
    main()