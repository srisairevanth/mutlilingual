# tts_engine.py
from gtts import gTTS
from deep_translator import GoogleTranslator
import os

def text_to_speech(text: str, lang_code: str = "en", filename: str = "speech.mp3"):
    """
    Converts input text to audio using gTTS.
    Supports automatic translation to Indian languages (Hindi, Telugu, etc.).
    """
    try:
        # Translate English text to target language if needed
        if lang_code != "en":
            translated_text = GoogleTranslator(source='en', target=lang_code).translate(text)
        else:
            translated_text = text

        # Generate TTS
        tts = gTTS(text=translated_text, lang=lang_code)
        tts.save(filename)
        print(f"✅ Saved TTS audio as '{filename}'")

        # Play sound (Windows/Mac/Linux friendly)
        try:
            if os.name == "nt":
                os.system(f"start {filename}")
            elif os.name == "posix":
                os.system(f"xdg-open {filename}")
        except Exception:
            pass

    except Exception as e:
        print(f"❌ Error in TTS: {e}")
