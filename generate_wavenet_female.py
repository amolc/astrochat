#!/usr/bin/env python3
"""
Script to extract FEMALE WaveNet voices from Google Cloud Text-to-Speech API.
Generates comprehensive CSV and JSON files with female voices only.
"""

import csv
import json
from typing import List, Dict, Any

# Try to import Google Cloud library
try:
    from google.cloud import texttospeech
    GOOGLE_CLOUD_AVAILABLE = True
except ImportError:
    GOOGLE_CLOUD_AVAILABLE = False
    print("Google Cloud Text-to-Speech library not available. Using comprehensive fallback data.")

# Comprehensive fallback voice data for FEMALE WaveNet voices
FALLBACK_VOICES_FEMALE = [
    # Standard WaveNet Female Voices
    {"name": "en-US-Wavenet-A", "language_code": "en-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-US-Wavenet-C", "language_code": "en-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-US-Wavenet-E", "language_code": "en-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-US-Wavenet-F", "language_code": "en-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # UK English Female Voices
    {"name": "en-GB-Wavenet-A", "language_code": "en-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-GB-Wavenet-C", "language_code": "en-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-GB-Wavenet-F", "language_code": "en-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Australian English Female Voice
    {"name": "en-AU-Wavenet-A", "language_code": "en-AU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-AU-Wavenet-C", "language_code": "en-AU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Indian English Female Voice
    {"name": "en-IN-Wavenet-A", "language_code": "en-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "en-IN-Wavenet-C", "language_code": "en-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Spanish Female Voices
    {"name": "es-ES-Wavenet-C", "language_code": "es-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "es-ES-Wavenet-D", "language_code": "es-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # US Spanish Female Voice
    {"name": "es-US-Wavenet-A", "language_code": "es-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "es-US-Wavenet-C", "language_code": "es-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # French Female Voices
    {"name": "fr-FR-Wavenet-A", "language_code": "fr-FR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "fr-FR-Wavenet-C", "language_code": "fr-FR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "fr-FR-Wavenet-E", "language_code": "fr-FR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Canadian French Female Voice
    {"name": "fr-CA-Wavenet-A", "language_code": "fr-CA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "fr-CA-Wavenet-C", "language_code": "fr-CA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # German Female Voices
    {"name": "de-DE-Wavenet-A", "language_code": "de-DE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "de-DE-Wavenet-C", "language_code": "de-DE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "de-DE-Wavenet-F", "language_code": "de-DE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Italian Female Voices
    {"name": "it-IT-Wavenet-A", "language_code": "it-IT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "it-IT-Wavenet-C", "language_code": "it-IT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Portuguese Female Voice (Brazilian)
    {"name": "pt-BR-Wavenet-A", "language_code": "pt-BR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "pt-BR-Wavenet-C", "language_code": "pt-BR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Japanese Female Voices
    {"name": "ja-JP-Wavenet-A", "language_code": "ja-JP", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ja-JP-Wavenet-C", "language_code": "ja-JP", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ja-JP-Wavenet-D", "language_code": "ja-JP", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Korean Female Voice
    {"name": "ko-KR-Wavenet-A", "language_code": "ko-KR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ko-KR-Wavenet-C", "language_code": "ko-KR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Chinese Female Voices
    {"name": "cmn-CN-Wavenet-A", "language_code": "cmn-CN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "cmn-CN-Wavenet-C", "language_code": "cmn-CN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "cmn-CN-Wavenet-D", "language_code": "cmn-CN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Hong Kong Chinese Female Voice
    {"name": "cmn-HK-Wavenet-A", "language_code": "cmn-HK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "cmn-HK-Wavenet-C", "language_code": "cmn-HK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Taiwanese Chinese Female Voice
    {"name": "cmn-TW-Wavenet-A", "language_code": "cmn-TW", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "cmn-TW-Wavenet-C", "language_code": "cmn-TW", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Danish Female Voice
    {"name": "da-DK-Wavenet-A", "language_code": "da-DK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "da-DK-Wavenet-C", "language_code": "da-DK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "da-DK-Wavenet-E", "language_code": "da-DK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "da-DK-Wavenet-F", "language_code": "da-DK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Dutch Female Voice
    {"name": "nl-NL-Wavenet-A", "language_code": "nl-NL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "nl-NL-Wavenet-C", "language_code": "nl-NL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "nl-NL-Wavenet-E", "language_code": "nl-NL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Norwegian Female Voice
    {"name": "nb-NO-Wavenet-A", "language_code": "nb-NO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "nb-NO-Wavenet-C", "language_code": "nb-NO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "nb-NO-Wavenet-E", "language_code": "nb-NO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Swedish Female Voice
    {"name": "sv-SE-Wavenet-A", "language_code": "sv-SE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "sv-SE-Wavenet-C", "language_code": "sv-SE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "sv-SE-Wavenet-E", "language_code": "sv-SE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Finnish Female Voice
    {"name": "fi-FI-Wavenet-A", "language_code": "fi-FI", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Polish Female Voice
    {"name": "pl-PL-Wavenet-A", "language_code": "pl-PL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "pl-PL-Wavenet-C", "language_code": "pl-PL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "pl-PL-Wavenet-E", "language_code": "pl-PL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Czech Female Voice
    {"name": "cs-CZ-Wavenet-A", "language_code": "cs-CZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Greek Female Voice
    {"name": "el-GR-Wavenet-A", "language_code": "el-GR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Turkish Female Voice
    {"name": "tr-TR-Wavenet-A", "language_code": "tr-TR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "tr-TR-Wavenet-C", "language_code": "tr-TR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "tr-TR-Wavenet-E", "language_code": "tr-TR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Russian Female Voice
    {"name": "ru-RU-Wavenet-A", "language_code": "ru-RU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ru-RU-Wavenet-C", "language_code": "ru-RU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ru-RU-Wavenet-E", "language_code": "ru-RU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Ukrainian Female Voice
    {"name": "uk-UA-Wavenet-A", "language_code": "uk-UA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Hungarian Female Voice
    {"name": "hu-HU-Wavenet-A", "language_code": "hu-HU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Romanian Female Voice
    {"name": "ro-RO-Wavenet-A", "language_code": "ro-RO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Bulgarian Female Voice
    {"name": "bg-BG-Wavenet-A", "language_code": "bg-BG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Slovak Female Voice
    {"name": "sk-SK-Wavenet-A", "language_code": "sk-SK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Estonian Female Voice
    {"name": "et-EE-Wavenet-A", "language_code": "et-EE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Latvian Female Voice
    {"name": "lv-LV-Wavenet-A", "language_code": "lv-LV", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Lithuanian Female Voice
    {"name": "lt-LT-Wavenet-A", "language_code": "lt-LT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Arabic Female Voices
    {"name": "ar-XA-Wavenet-A", "language_code": "ar-XA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ar-XA-Wavenet-C", "language_code": "ar-XA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Hebrew Female Voice
    {"name": "he-IL-Wavenet-A", "language_code": "he-IL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "he-IL-Wavenet-C", "language_code": "he-IL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Hindi Female Voice
    {"name": "hi-IN-Wavenet-A", "language_code": "hi-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "hi-IN-Wavenet-C", "language_code": "hi-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "hi-IN-Wavenet-D", "language_code": "hi-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Bengali Female Voice
    {"name": "bn-IN-Wavenet-A", "language_code": "bn-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "bn-IN-Wavenet-C", "language_code": "bn-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Tamil Female Voice
    {"name": "ta-IN-Wavenet-A", "language_code": "ta-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ta-IN-Wavenet-C", "language_code": "ta-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Telugu Female Voice
    {"name": "te-IN-Wavenet-A", "language_code": "te-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "te-IN-Wavenet-C", "language_code": "te-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Malayalam Female Voice
    {"name": "ml-IN-Wavenet-A", "language_code": "ml-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ml-IN-Wavenet-C", "language_code": "ml-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Kannada Female Voice
    {"name": "kn-IN-Wavenet-A", "language_code": "kn-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "kn-IN-Wavenet-C", "language_code": "kn-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Gujarati Female Voice
    {"name": "gu-IN-Wavenet-A", "language_code": "gu-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "gu-IN-Wavenet-C", "language_code": "gu-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Marathi Female Voice
    {"name": "mr-IN-Wavenet-A", "language_code": "mr-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "mr-IN-Wavenet-C", "language_code": "mr-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Punjabi Female Voice
    {"name": "pa-IN-Wavenet-A", "language_code": "pa-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "pa-IN-Wavenet-C", "language_code": "pa-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Urdu Female Voice
    {"name": "ur-IN-Wavenet-A", "language_code": "ur-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ur-IN-Wavenet-C", "language_code": "ur-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Indonesian Female Voice
    {"name": "id-ID-Wavenet-A", "language_code": "id-ID", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "id-ID-Wavenet-C", "language_code": "id-ID", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Malay Female Voice
    {"name": "ms-MY-Wavenet-A", "language_code": "ms-MY", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "ms-MY-Wavenet-C", "language_code": "ms-MY", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Vietnamese Female Voice
    {"name": "vi-VN-Wavenet-A", "language_code": "vi-VN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "vi-VN-Wavenet-C", "language_code": "vi-VN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Filipino Female Voice
    {"name": "fil-PH-Wavenet-A", "language_code": "fil-PH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "fil-PH-Wavenet-C", "language_code": "fil-PH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    
    # Thai Female Voice
    {"name": "th-TH-Wavenet-A", "language_code": "th-TH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
    {"name": "th-TH-Wavenet-C", "language_code": "th-TH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "WAVENET", "supported_engines": ["WAVENET"]},
]

def get_female_wavenet_voices() -> List[Dict[str, Any]]:
    """
    Get all female WaveNet voices from Google Cloud TTS API.
    Falls back to comprehensive data if API is not available.
    """
    if not GOOGLE_CLOUD_AVAILABLE:
        print("Using fallback female WaveNet voice data")
        return FALLBACK_VOICES_FEMALE
    
    try:
        client = texttospeech.TextToSpeechClient()
        voices = client.list_voices()
        
        female_wavenet_voices = []
        
        for voice in voices.voices:
            # Check if this is a female voice and supports WaveNet
            if (voice.ssml_gender == texttospeech.SsmlVoiceGender.FEMALE and 
                "WAVENET" in voice.supported_voice_types):
                
                voice_data = {
                    "name": voice.name,
                    "language_code": voice.language_codes[0],
                    "gender": "FEMALE",
                    "sample_rate": voice.natural_sample_rate_hertz,
                    "voice_type": "WAVENET",
                    "supported_engines": list(voice.supported_voice_types)
                }
                female_wavenet_voices.append(voice_data)
        
        print(f"Found {len(female_wavenet_voices)} female WaveNet voices via API")
        return female_wavenet_voices
        
    except Exception as e:
        print(f"Error fetching voices from API: {e}")
        print("Using fallback female WaveNet voice data")
        return FALLBACK_VOICES_FEMALE

def save_voices_to_files(voices: List[Dict[str, Any]], filename_prefix: str = "wavenet_female"):
    """Save voices to CSV and JSON files with proper structure."""
    
    # Save to CSV
    csv_filename = f"{filename_prefix}.csv"
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
        if voices:
            fieldnames = voices[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(voices)
    
    # Create structured JSON with voices_by_language grouping
    voices_by_language = {}
    for voice in voices:
        lang = voice["language_code"]
        if lang not in voices_by_language:
            voices_by_language[lang] = []
        voices_by_language[lang].append(voice)
    
    # Create the final JSON structure
    json_data = {
        "total_voices": len(voices),
        "languages": list(voices_by_language.keys()),
        "voices_by_language": voices_by_language
    }
    
    # Save to JSON
    json_filename = f"{filename_prefix}.json"
    with open(json_filename, 'w', encoding='utf-8') as jsonfile:
        json.dump(json_data, jsonfile, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(voices)} female WaveNet voices to:")
    print(f"  - {csv_filename}")
    print(f"  - {json_filename}")
    print(f"  - Languages covered: {len(voices_by_language)}")

def main():
    """Main function to generate female WaveNet voice files."""
    print("Generating female WaveNet voice files...")
    
    # Get female WaveNet voices
    voices = get_female_wavenet_voices()
    
    # Save to files
    save_voices_to_files(voices)
    
    # Print summary
    print(f"\nTotal female WaveNet voices: {len(voices)}")
    
    # Group by language code for summary
    languages = {}
    for voice in voices:
        lang = voice["language_code"]
        if lang not in languages:
            languages[lang] = []
        languages[lang].append(voice["name"])
    
    print(f"\nVoices by language:")
    for lang, voice_names in sorted(languages.items()):
        print(f"  {lang}: {len(voice_names)} voices")
        for name in voice_names:
            print(f"    - {name}")

if __name__ == "__main__":
    main()