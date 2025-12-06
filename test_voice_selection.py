#!/usr/bin/env python3
"""
Test script to verify voice selection for different assistants and languages.
"""

import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
django.setup()

from chatbot.tts_service import GoogleTTSService

def test_voice_selection():
    """Test voice selection for different assistants and languages."""
    tts_service = GoogleTTSService()
    
    # Test languages
    test_languages = ["en-US", "en-GB", "es-ES", "fr-FR", "de-DE", "nl-NL", "da-DK"]
    
    # Test assistants
    assistants = ["Reg", "Nuno", "Ada", None]
    
    print("=== Voice Selection Test ===")
    print(f"{'Language':<10} {'Assistant':<8} {'Selected Voice'}")
    print("-" * 60)
    
    for lang in test_languages:
        for assistant in assistants:
            try:
                voice = tts_service.get_google_voice(lang, assistant)
                assistant_name = assistant or "Default"
                print(f"{lang:<10} {assistant_name:<8} {voice}")
            except Exception as e:
                print(f"{lang:<10} {assistant or 'Default':<8} ERROR: {e}")
    
    print("\n=== Voice Data Loading Test ===")
    print(f"Charon voices loaded: {bool(tts_service.charon_voices_data and tts_service.charon_voices_data.get('voices_by_language'))}")
    print(f"WaveNet female voices loaded: {bool(tts_service.wavenet_female_data and tts_service.wavenet_female_data.get('voices_by_language'))}")
    print(f"Leda female voices loaded: {bool(tts_service.leda_female_data and tts_service.leda_female_data.get('voices_by_language'))}")
    
    # Test specific voice lookups
    print("\n=== Specific Voice Lookups ===")
    for lang in ["en-US", "nl-NL", "da-DK"]:
        charon_voices = tts_service.get_charon_voices_for_language(lang)
        wavenet_voices = tts_service.get_wavenet_voices_for_language(lang)
        leda_voices = tts_service.get_leda_voices_for_language(lang)
        
        print(f"\n{lang}:")
        print(f"  Charon voices: {len(charon_voices)}")
        print(f"  WaveNet voices: {len(wavenet_voices)}")
        print(f"  Leda voices: {len(leda_voices)}")
        
        if wavenet_voices:
            print(f"  Sample WaveNet: {wavenet_voices[0].get('name', 'N/A')}")
        if leda_voices:
            print(f"  Sample Leda: {leda_voices[0].get('name', 'N/A')}")

if __name__ == "__main__":
    test_voice_selection()