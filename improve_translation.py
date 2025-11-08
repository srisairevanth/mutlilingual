#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Improved Translation Helper

This script provides alternative translation methods for better accuracy.
Use this if Whisper's built-in translation is not accurate enough.
"""

import json
from pathlib import Path
from typing import Dict, Optional

def translate_with_google(text: str, source_lang: str = 'auto', target_lang: str = 'en') -> Optional[str]:
    """
    Translate text using Google Translate API (requires googletrans library)
    
    Args:
        text: Text to translate
        source_lang: Source language code (default: 'auto' for auto-detect)
        target_lang: Target language code (default: 'en' for English)
    
    Returns:
        Translated text or None if translation fails
    """
    try:
        from googletrans import Translator
        
        translator = Translator()
        result = translator.translate(text, src=source_lang, dest=target_lang)
        return result.text
        
    except ImportError:
        print("❌ googletrans not installed. Install with: pip install googletrans==4.0.0-rc1")
        return None
    except Exception as e:
        print(f"❌ Translation error: {e}")
        return None

def translate_with_deep_translator(text: str, source_lang: str = 'auto', target_lang: str = 'en') -> Optional[str]:
    """
    Translate text using deep-translator library (supports multiple services)
    
    Args:
        text: Text to translate
        source_lang: Source language code
        target_lang: Target language code
    
    Returns:
        Translated text or None if translation fails
    """
    try:
        from deep_translator import GoogleTranslator
        
        translator = GoogleTranslator(source=source_lang, target=target_lang)
        return translator.translate(text)
        
    except ImportError:
        print("❌ deep-translator not installed. Install with: pip install deep-translator")
        return None
    except Exception as e:
        print(f"❌ Translation error: {e}")
        return None

def improve_json_translation(json_file: str, method: str = 'google') -> bool:
    """
    Read a JSON file and improve its English translation
    
    Args:
        json_file: Path to JSON file
        method: Translation method ('google' or 'deep')
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Read JSON file
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        original_text = data.get('transcript_original')
        detected_lang = data.get('detected_language', 'auto')
        
        if not original_text:
            print("❌ No original transcript found in JSON")
            return False
        
        print(f"\n📝 Original ({data.get('language_name', 'Unknown')}): {original_text}")
        print(f"🤖 Whisper Translation: {data.get('transcript_english')}")
        
        # Translate using selected method
        print(f"\n🔄 Translating using {method}...")
        
        if method == 'google':
            new_translation = translate_with_google(original_text, detected_lang, 'en')
        elif method == 'deep':
            new_translation = translate_with_deep_translator(original_text, detected_lang, 'en')
        else:
            print(f"❌ Unknown method: {method}")
            return False
        
        if new_translation:
            print(f"✅ Improved Translation: {new_translation}")
            
            # Update JSON
            data['transcript_english_improved'] = new_translation
            data['translation_method'] = method
            
            # Save updated JSON
            output_file = json_file.replace('.json', '_improved.json')
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"\n💾 Saved to: {output_file}")
            return True
        else:
            print("❌ Translation failed")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def batch_improve_translations(directory: str = 'transcripts', method: str = 'google'):
    """
    Improve translations for all JSON files in a directory
    
    Args:
        directory: Directory containing JSON files
        method: Translation method to use
    """
    json_dir = Path(directory)
    
    if not json_dir.exists():
        print(f"❌ Directory not found: {directory}")
        return
    
    json_files = list(json_dir.glob('*.json'))
    
    if not json_files:
        print(f"❌ No JSON files found in {directory}")
        return
    
    print(f"\n📁 Found {len(json_files)} JSON files")
    print(f"🔄 Using translation method: {method}\n")
    
    success_count = 0
    for json_file in json_files:
        if 'improved' in json_file.name:
            continue  # Skip already improved files
        
        print(f"\n{'='*60}")
        print(f"Processing: {json_file.name}")
        print('='*60)
        
        if improve_json_translation(str(json_file), method):
            success_count += 1
    
    print(f"\n{'='*60}")
    print(f"✅ Successfully improved {success_count}/{len(json_files)} translations")
    print('='*60)

def compare_translations(json_file: str):
    """
    Compare Whisper translation with Google Translate
    
    Args:
        json_file: Path to JSON file
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        original = data.get('transcript_original')
        whisper_trans = data.get('transcript_english')
        detected_lang = data.get('detected_language', 'auto')
        
        print("\n" + "="*60)
        print("TRANSLATION COMPARISON")
        print("="*60)
        print(f"\n📝 Original ({data.get('language_name')}): {original}")
        print(f"\n🤖 Whisper Translation: {whisper_trans}")
        
        # Try Google Translate
        google_trans = translate_with_google(original, detected_lang, 'en')
        if google_trans:
            print(f"\n🌐 Google Translate: {google_trans}")
        
        # Try Deep Translator
        deep_trans = translate_with_deep_translator(original, detected_lang, 'en')
        if deep_trans:
            print(f"\n🔍 Deep Translator: {deep_trans}")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    import sys
    
    print("\n🌐 Translation Improvement Tool\n")
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python improve_translation.py <json_file>              # Improve single file")
        print("  python improve_translation.py <json_file> compare      # Compare translations")
        print("  python improve_translation.py batch                    # Improve all files")
        print("\nExamples:")
        print("  python improve_translation.py transcripts/latest.json")
        print("  python improve_translation.py transcripts/latest.json compare")
        print("  python improve_translation.py batch")
        print("\nNote: Requires googletrans or deep-translator:")
        print("  pip install googletrans==4.0.0-rc1")
        print("  pip install deep-translator")
        sys.exit(1)
    
    if sys.argv[1] == 'batch':
        method = sys.argv[2] if len(sys.argv) > 2 else 'google'
        batch_improve_translations(method=method)
    else:
        json_file = sys.argv[1]
        
        if len(sys.argv) > 2 and sys.argv[2] == 'compare':
            compare_translations(json_file)
        else:
            method = sys.argv[2] if len(sys.argv) > 2 else 'google'
            improve_json_translation(json_file, method)
