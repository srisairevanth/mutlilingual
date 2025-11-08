#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JSON Output Logger

Add this code to your app.py to automatically log JSON output to a file
whenever a transcription is completed.
"""

import json
import logging
from datetime import datetime
from pathlib import Path

def setup_json_logger():
    """
    Setup a dedicated logger for JSON output
    """
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Setup logger
    json_logger = logging.getLogger('json_output')
    json_logger.setLevel(logging.INFO)
    
    # File handler for JSON logs
    log_file = log_dir / f"transcripts_{datetime.now().strftime('%Y%m%d')}.jsonl"
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(message)s'))
    json_logger.addHandler(handler)
    
    return json_logger

def log_json_output(result: dict, logger=None):
    """
    Log JSON output to file
    
    Args:
        result: Transcription result dictionary
        logger: Optional logger instance
    """
    if logger is None:
        logger = setup_json_logger()
    
    if result['success']:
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
        
        # Log as JSON line
        logger.info(json.dumps(json_output, ensure_ascii=False))
        
        return json_output
    
    return None

def save_json_to_file(result: dict, output_path: str = "output.json"):
    """
    Save JSON output to a specific file
    
    Args:
        result: Transcription result dictionary
        output_path: Path to save JSON file
    """
    if result['success']:
        json_output = {
            "timestamp": datetime.now().isoformat(),
            "transcript_original": result['text'],
            "transcript_english": result['text_english'],
            "detected_language": result['detected_language'],
            "language_name": result['language_name'],
            "confidence": result['language_probability'],
            "model": "whisper-large-v3"
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_output, f, indent=2, ensure_ascii=False)
        
        print(f"✓ JSON saved to: {output_path}")
        return json_output
    
    return None

# Example usage in app.py:
"""
# Add this to your app.py after the transcription function

from log_json_output import log_json_output, save_json_to_file

# In the transcription section, after getting the result:
if result['success']:
    # Log to JSONL file (one line per transcription)
    log_json_output(result)
    
    # Or save to individual JSON file
    save_json_to_file(result, f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
"""

if __name__ == "__main__":
    print("JSON Output Logger Utility")
    print("=" * 60)
    print("\nThis module provides functions to log JSON output.")
    print("\nUsage:")
    print("1. Import in your app.py:")
    print("   from log_json_output import log_json_output")
    print("\n2. Call after transcription:")
    print("   log_json_output(result)")
    print("\n3. JSON will be saved to: logs/transcripts_YYYYMMDD.jsonl")
    print()
