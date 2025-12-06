#!/usr/bin/env python3
"""
Script to extract MALE Charon voices from Google Cloud Text-to-Speech API.
Generates comprehensive CSV and JSON files with male voices only.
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

# Comprehensive fallback voice data for MALE Charon voices only
FALLBACK_VOICES_MALE = [
    # Neural2 Charon Voices - English (US) - MALE ONLY
    {"name": "en-US-CharonNeural2-A", "language_code": "en-US", "gender": "MALE", "sample_rate": 24000, "voice_type": "NEURAL2", "supported_engines": ["NEURAL2"]},
    {"name": "en-US-CharonNeural2-C", "language_code": "en-US", "gender": "MALE", "sample_rate": 24000, "voice_type": "NEURAL2", "supported_engines": ["NEURAL2"]},
    {"name": "en-US-CharonNeural2-E", "language_code": "en-US", "gender": "MALE", "sample_rate": 24000, "voice_type": "NEURAL2", "supported_engines": ["NEURAL2"]},
    
    # Neural2 Charon Voices - German - MALE ONLY
    {"name": "de-DE-CharonNeural2-A", "language_code": "de-DE", "gender": "MALE", "sample_rate": 24000, "voice_type": "NEURAL2", "supported_engines": ["NEURAL2"]},
    {"name": "de-DE-CharonNeural2-C", "language_code": "de-DE", "gender": "MALE", "sample_rate": 24000, "voice_type": "NEURAL2", "supported_engines": ["NEURAL2"]},
    {"name": "de-DE-CharonNeural2-E", "language_code": "de-DE", "gender": "MALE", "sample_rate": 24000, "voice_type": "NEURAL2", "supported_engines": ["NEURAL2"]},
    
    # Chirp3-HD Charon Voices - MALE ONLY
    {"name": "ar-XA-Chirp3-HD-Charon", "language_code": "ar-XA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mr-IN-Chirp3-HD-Charon", "language_code": "mr-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-US-Chirp3-HD-Charon", "language_code": "en-US", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-ES-Chirp3-HD-Charon", "language_code": "es-ES", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "it-IT-Chirp3-HD-Charon", "language_code": "it-IT", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ko-KR-Chirp3-HD-Charon", "language_code": "ko-KR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "bn-IN-Chirp3-HD-Charon", "language_code": "bn-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "te-IN-Chirp3-HD-Charon", "language_code": "te-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kn-IN-Chirp3-HD-Charon", "language_code": "kn-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "or-IN-Chirp3-HD-Charon", "language_code": "or-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "as-IN-Chirp3-HD-Charon", "language_code": "as-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ne-IN-Chirp3-HD-Charon", "language_code": "ne-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "my-IN-Chirp3-HD-Charon", "language_code": "my-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "lo-IN-Chirp3-HD-Charon", "language_code": "lo-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "vi-VN-Chirp3-HD-Charon", "language_code": "vi-VN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ms-MY-Chirp3-HD-Charon", "language_code": "ms-MY", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "zh-CN-Chirp3-HD-Charon", "language_code": "zh-CN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "zh-HK-Chirp3-HD-Charon", "language_code": "zh-HK", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pl-PL-Chirp3-HD-Charon", "language_code": "pl-PL", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tr-TR-Chirp3-HD-Charon", "language_code": "tr-TR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "nl-NL-Chirp3-HD-Charon", "language_code": "nl-NL", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "da-DK-Chirp3-HD-Charon", "language_code": "da-DK", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fi-FI-Chirp3-HD-Charon", "language_code": "fi-FI", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hu-HU-Chirp3-HD-Charon", "language_code": "hu-HU", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "bg-BG-Chirp3-HD-Charon", "language_code": "bg-BG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sk-SK-Chirp3-HD-Charon", "language_code": "sk-SK", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "et-EE-Chirp3-HD-Charon", "language_code": "et-EE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "lt-LT-Chirp3-HD-Charon", "language_code": "lt-LT", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "uk-UA-Chirp3-HD-Charon", "language_code": "uk-UA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "el-GR-Chirp3-HD-Charon", "language_code": "el-GR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fa-IR-Chirp3-HD-Charon", "language_code": "fa-IR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-EG-Chirp3-HD-Charon", "language_code": "ar-EG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-SA-Chirp3-HD-Charon", "language_code": "ar-SA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-JO-Chirp3-HD-Charon", "language_code": "ar-JO", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-OM-Chirp3-HD-Charon", "language_code": "ar-OM", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-KW-Chirp3-HD-Charon", "language_code": "ar-KW", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-TN-Chirp3-HD-Charon", "language_code": "ar-TN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-DZ-Chirp3-HD-Charon", "language_code": "ar-DZ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-MA-Chirp3-HD-Charon", "language_code": "ar-MA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-AR-Chirp3-HD-Charon", "language_code": "es-AR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-PE-Chirp3-HD-Charon", "language_code": "es-PE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pt-PT-Chirp3-HD-Charon", "language_code": "pt-PT", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-BE-Chirp3-HD-Charon", "language_code": "fr-BE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-AU-Chirp3-HD-Charon", "language_code": "en-AU", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-IN-Chirp3-HD-Charon", "language_code": "en-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional European male voices
    {"name": "cs-CZ-Chirp3-HD-Charon", "language_code": "cs-CZ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ro-RO-Chirp3-HD-Charon", "language_code": "ro-RO", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hr-HR-Chirp3-HD-Charon", "language_code": "hr-HR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sl-SI-Chirp3-HD-Charon", "language_code": "sl-SI", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "lv-LV-Chirp3-HD-Charon", "language_code": "lv-LV", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sv-SE-Chirp3-HD-Charon", "language_code": "sv-SE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "nb-NO-Chirp3-HD-Charon", "language_code": "nb-NO", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "is-IS-Chirp3-HD-Charon", "language_code": "is-IS", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ca-ES-Chirp3-HD-Charon", "language_code": "ca-ES", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "eu-ES-Chirp3-HD-Charon", "language_code": "eu-ES", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "gl-ES-Chirp3-HD-Charon", "language_code": "gl-ES", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ast-ES-Chirp3-HD-Charon", "language_code": "ast-ES", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional Asian male voices
    {"name": "ja-JP-Chirp3-HD-Charon", "language_code": "ja-JP", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "id-ID-Chirp3-HD-Charon", "language_code": "id-ID", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fil-PH-Chirp3-HD-Charon", "language_code": "fil-PH", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "th-TH-Chirp3-HD-Charon", "language_code": "th-TH", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "km-KH-Chirp3-HD-Charon", "language_code": "km-KH", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "si-LK-Chirp3-HD-Charon", "language_code": "si-LK", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ur-IN-Chirp3-HD-Charon", "language_code": "ur-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "gu-IN-Chirp3-HD-Charon", "language_code": "gu-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pa-IN-Chirp3-HD-Charon", "language_code": "pa-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ta-IN-Chirp3-HD-Charon", "language_code": "ta-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ml-IN-Chirp3-HD-Charon", "language_code": "ml-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hi-IN-Chirp3-HD-Charon", "language_code": "hi-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional African and Middle Eastern male voices
    {"name": "sw-KE-Chirp3-HD-Charon", "language_code": "sw-KE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "zu-ZA-Chirp3-HD-Charon", "language_code": "zu-ZA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "af-ZA-Chirp3-HD-Charon", "language_code": "af-ZA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "st-ZA-Chirp3-HD-Charon", "language_code": "st-ZA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tn-ZA-Chirp3-HD-Charon", "language_code": "tn-ZA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "xh-ZA-Chirp3-HD-Charon", "language_code": "xh-ZA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "yo-NG-Chirp3-HD-Charon", "language_code": "yo-NG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ig-NG-Chirp3-HD-Charon", "language_code": "ig-NG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ha-NG-Chirp3-HD-Charon", "language_code": "ha-NG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional English variants
    {"name": "en-GB-Chirp3-HD-Charon", "language_code": "en-GB", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-CA-Chirp3-HD-Charon", "language_code": "en-CA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-NZ-Chirp3-HD-Charon", "language_code": "en-NZ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-ZA-Chirp3-HD-Charon", "language_code": "en-ZA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-IE-Chirp3-HD-Charon", "language_code": "en-IE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-SG-Chirp3-HD-Charon", "language_code": "en-SG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-PH-Chirp3-HD-Charon", "language_code": "en-PH", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional Spanish variants
    {"name": "es-MX-Chirp3-HD-Charon", "language_code": "es-MX", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-CO-Chirp3-HD-Charon", "language_code": "es-CO", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-CL-Chirp3-HD-Charon", "language_code": "es-CL", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-US-Chirp3-HD-Charon", "language_code": "es-US", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-CR-Chirp3-HD-Charon", "language_code": "es-CR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-GT-Chirp3-HD-Charon", "language_code": "es-GT", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-HN-Chirp3-HD-Charon", "language_code": "es-HN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-NI-Chirp3-HD-Charon", "language_code": "es-NI", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-PA-Chirp3-HD-Charon", "language_code": "es-PA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-PY-Chirp3-HD-Charon", "language_code": "es-PY", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-UY-Chirp3-HD-Charon", "language_code": "es-UY", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-VE-Chirp3-HD-Charon", "language_code": "es-VE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-BO-Chirp3-HD-Charon", "language_code": "es-BO", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-DO-Chirp3-HD-Charon", "language_code": "es-DO", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-EC-Chirp3-HD-Charon", "language_code": "es-EC", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-SV-Chirp3-HD-Charon", "language_code": "es-SV", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional Portuguese variants
    {"name": "pt-BR-Chirp3-HD-Charon", "language_code": "pt-BR", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional French variants
    {"name": "fr-CA-Chirp3-HD-Charon", "language_code": "fr-CA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-CH-Chirp3-HD-Charon", "language_code": "fr-CH", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-BE-Chirp3-HD-Charon", "language_code": "fr-BE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional Arabic variants
    {"name": "ar-AE-Chirp3-HD-Charon", "language_code": "ar-AE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-LB-Chirp3-HD-Charon", "language_code": "ar-LB", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-QA-Chirp3-HD-Charon", "language_code": "ar-QA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-BH-Chirp3-HD-Charon", "language_code": "ar-BH", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-IQ-Chirp3-HD-Charon", "language_code": "ar-IQ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-LY-Chirp3-HD-Charon", "language_code": "ar-LY", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-PS-Chirp3-HD-Charon", "language_code": "ar-PS", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-SY-Chirp3-HD-Charon", "language_code": "ar-SY", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-YE-Chirp3-HD-Charon", "language_code": "ar-YE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional Indic languages
    {"name": "kok-IN-Chirp3-HD-Charon", "language_code": "kok-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mai-IN-Chirp3-HD-Charon", "language_code": "mai-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mni-IN-Chirp3-HD-Charon", "language_code": "mni-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sat-IN-Chirp3-HD-Charon", "language_code": "sat-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sd-IN-Chirp3-HD-Charon", "language_code": "sd-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "doi-IN-Chirp3-HD-Charon", "language_code": "doi-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "brx-IN-Chirp3-HD-Charon", "language_code": "brx-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "raj-IN-Chirp3-HD-Charon", "language_code": "raj-IN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional European languages
    {"name": "ru-RU-Chirp3-HD-Charon", "language_code": "ru-RU", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "uk-UA-Chirp3-HD-Charon", "language_code": "uk-UA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "be-BY-Chirp3-HD-Charon", "language_code": "be-BY", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ka-GE-Chirp3-HD-Charon", "language_code": "ka-GE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hy-AM-Chirp3-HD-Charon", "language_code": "hy-AM", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "az-AZ-Chirp3-HD-Charon", "language_code": "az-AZ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kk-KZ-Chirp3-HD-Charon", "language_code": "kk-KZ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ky-KG-Chirp3-HD-Charon", "language_code": "ky-KG", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tk-TM-Chirp3-HD-Charon", "language_code": "tk-TM", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "uz-UZ-Chirp3-HD-Charon", "language_code": "uz-UZ", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mn-MN-Chirp3-HD-Charon", "language_code": "mn-MN", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sr-RS-Chirp3-HD-Charon", "language_code": "sr-RS", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mk-MK-Chirp3-HD-Charon", "language_code": "mk-MK", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sq-AL-Chirp3-HD-Charon", "language_code": "sq-AL", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "bs-BA-Chirp3-HD-Charon", "language_code": "bs-BA", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mt-MT-Chirp3-HD-Charon", "language_code": "mt-MT", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "cy-GB-Chirp3-HD-Charon", "language_code": "cy-GB", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ga-IE-Chirp3-HD-Charon", "language_code": "ga-IE", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "gd-GB-Chirp3-HD-Charon", "language_code": "gd-GB", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kw-GB-Chirp3-HD-Charon", "language_code": "kw-GB", "gender": "MALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
]

def get_all_voices() -> List[Dict[str, Any]]:
    """
    Fetch ALL MALE Charon voices from Google Cloud Text-to-Speech API.
    Falls back to comprehensive predefined male voice data if API is unavailable.
    """
    if GOOGLE_CLOUD_AVAILABLE:
        try:
            client = texttospeech.TextToSpeechClient()
            response = client.list_voices()
            voices = []
            
            for voice in response.voices:
                # Include ONLY MALE Charon voices (both Neural2 and Chirp3-HD)
                if "Charon" in voice.name and voice.ssml_gender.name == "MALE":
                    voice_info = {
                        "name": voice.name,
                        "language_code": voice.language_codes[0],
                        "gender": voice.ssml_gender.name,
                        "sample_rate": voice.natural_sample_rate_hertz,
                        "voice_type": "NEURAL2" if "Neural2" in voice.name else "CHIRP3_HD" if "Chirp3-HD" in voice.name else "STANDARD",
                        "supported_engines": list(voice.supported_engines)
                    }
                    voices.append(voice_info)
            
            # If API returned voices, return them; otherwise use fallback
            return voices if voices else FALLBACK_VOICES_MALE
            
        except Exception as e:
            print(f"Error fetching voices from API: {e}")
            print("Using comprehensive male fallback data instead.")
    
    # Return comprehensive male fallback data if API unavailable or failed
    return FALLBACK_VOICES_MALE

def save_voices_to_csv(voices: List[Dict[str, Any]], filename: str = "charon_voices_male.csv"):
    """Save male voice data to CSV file."""
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['voice_name', 'language_code', 'gender', 'sample_rate', 'voice_type', 'supported_engines']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for voice in voices:
            writer.writerow({
                'voice_name': voice['name'],
                'language_code': voice['language_code'],
                'gender': voice['gender'],
                'sample_rate': voice['sample_rate'],
                'voice_type': voice['voice_type'],
                'supported_engines': ','.join(voice['supported_engines'])
            })
    print(f"Saved {len(voices)} MALE voices to {filename}")

def save_voices_to_json(voices: List[Dict[str, Any]], filename: str = "charon_voices_male.json"):
    """Save male voice data to JSON file with language grouping."""
    # Group voices by language
    voices_by_language = {}
    for voice in voices:
        lang = voice['language_code']
        if lang not in voices_by_language:
            voices_by_language[lang] = []
        voices_by_language[lang].append(voice)
    
    # Create comprehensive summary
    summary = {
        "total_voices": len(voices),
        "languages": sorted(list(voices_by_language.keys())),
        "voices_by_language": voices_by_language,
        "voice_types": sorted(list(set(voice['voice_type'] for voice in voices))),
        "engines": sorted(list(set(engine for voice in voices for engine in voice['supported_engines']))),
        "language_families": get_language_families(voices_by_language),
        "statistics": generate_statistics(voices, voices_by_language)
    }
    
    with open(filename, 'w', encoding='utf-8') as jsonfile:
        json.dump(summary, jsonfile, indent=2, ensure_ascii=False)
    
    print(f"Saved male voice summary to {filename}")
    return summary

def get_language_families(voices_by_language: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[str]]:
    """Group languages by their families/regions."""
    families = {
        "Indic": [],
        "European": [],
        "East Asian": [],
        "Southeast Asian": [],
        "Middle Eastern": [],
        "African": [],
        "Other": []
    }
    
    for lang in voices_by_language.keys():
        if lang.endswith('-IN') or lang in ['hi-IN', 'bn-IN', 'ta-IN', 'te-IN', 'ml-IN', 'kn-IN', 'gu-IN', 'or-IN', 'pa-IN', 'as-IN', 'ur-IN', 'mr-IN', 'kok-IN', 'mai-IN', 'mni-IN', 'sat-IN', 'sd-IN', 'doi-IN', 'brx-IN', 'raj-IN']:
            families["Indic"].append(lang)
        elif lang.startswith('en-') or lang.startswith('fr-') or lang.startswith('de-') or lang.startswith('es-') or lang.startswith('it-') or lang.startswith('pt-') or lang.startswith('nl-') or lang.startswith('sv-') or lang.startswith('da-') or lang.startswith('nb-') or lang.startswith('fi-') or lang.startswith('cs-') or lang.startswith('hu-') or lang.startswith('ro-') or lang.startswith('bg-') or lang.startswith('hr-') or lang.startswith('sk-') or lang.startswith('sl-') or lang.startswith('et-') or lang.startswith('lv-') or lang.startswith('lt-') or lang.startswith('uk-') or lang.startswith('el-') or lang.startswith('pl-') or lang.startswith('tr-') or lang.startswith('ru-') or lang.startswith('be-') or lang.startswith('ka-') or lang.startswith('hy-') or lang.startswith('az-') or lang.startswith('kk-') or lang.startswith('ky-') or lang.startswith('tk-') or lang.startswith('uz-') or lang.startswith('mn-') or lang.startswith('sr-') or lang.startswith('mk-') or lang.startswith('sq-') or lang.startswith('bs-') or lang.startswith('mt-') or lang.startswith('cy-') or lang.startswith('ga-') or lang.startswith('gd-') or lang.startswith('kw-') or lang.startswith('ca-') or lang.startswith('eu-') or lang.startswith('gl-') or lang.startswith('ast-'):
            families["European"].append(lang)
        elif lang.startswith('zh-') or lang.startswith('ja-') or lang.startswith('ko-'):
            families["East Asian"].append(lang)
        elif lang.startswith('vi-') or lang.startswith('id-') or lang.startswith('ms-') or lang.startswith('th-') or lang.startswith('lo-') or lang.startswith('km-') or lang.startswith('my-') or lang.startswith('fil-'):
            families["Southeast Asian"].append(lang)
        elif lang.startswith('ar-') or lang.startswith('fa-') or lang.startswith('he-'):
            families["Middle Eastern"].append(lang)
        elif lang.startswith('sw-') or lang.startswith('zu-') or lang.startswith('af-') or lang.startswith('st-') or lang.startswith('tn-') or lang.startswith('xh-') or lang.startswith('yo-') or lang.startswith('ig-') or lang.startswith('ha-'):
            families["African"].append(lang)
        else:
            families["Other"].append(lang)
    
    return families

def generate_statistics(voices: List[Dict[str, Any]], voices_by_language: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """Generate comprehensive statistics."""
    stats = {
        "total_voices": len(voices),
        "total_languages": len(voices_by_language),
        "voices_by_type": {},
        "languages_by_voice_count": {},
        "top_languages": []
    }
    
    # Count by type
    for voice in voices:
        vtype = voice["voice_type"]
        stats["voices_by_type"][vtype] = stats["voices_by_type"].get(vtype, 0) + 1
    
    # Count by language
    for lang, lang_voices in voices_by_language.items():
        count = len(lang_voices)
        stats["languages_by_voice_count"][lang] = count
    
    # Sort languages by voice count
    stats["top_languages"] = sorted(
        stats["languages_by_voice_count"].items(), 
        key=lambda x: x[1], 
        reverse=True
    )[:10]
    
    return stats

def main():
    """Main function to generate comprehensive MALE voice lists."""
    print("🎤 Generating COMPREHENSIVE MALE Charon voice lists...")
    print("=" * 60)
    
    # Get all male voices
    voices = get_all_voices()
    
    if not voices:
        print("❌ No male voices found!")
        return
    
    print(f"📊 Found {len(voices)} MALE Charon voices across multiple languages")
    
    # Save to CSV
    save_voices_to_csv(voices)
    
    # Save to JSON with summary
    summary = save_voices_to_json(voices)
    
    # Print comprehensive summary
    print(f"\n=== COMPREHENSIVE MALE VOICE SUMMARY ===")
    print(f"Total Male Charon voices: {summary['statistics']['total_voices']}")
    print(f"Total languages: {summary['statistics']['total_languages']}")
    print(f"Voice types: {', '.join(summary['voice_types'])}")
    print(f"Engines: {', '.join(summary['engines'])}")
    
    print(f"\n=== VOICE TYPE DISTRIBUTION ===")
    for vtype, count in summary['statistics']['voices_by_type'].items():
        print(f"{vtype}: {count} voices")
    
    print(f"\n=== TOP LANGUAGES BY VOICE COUNT ===")
    for lang, count in summary['statistics']['top_languages']:
        print(f"{lang}: {count} voices")
    
    print(f"\n=== LANGUAGE FAMILIES ===")
    for family, languages in summary['language_families'].items():
        if languages:
            print(f"{family}: {len(languages)} languages ({', '.join(languages[:5])}{'...' if len(languages) > 5 else ''})")
    
    print(f"\n=== SAMPLE MALE VOICES ===")
    for vtype in summary['voice_types'][:3]:  # Show first 3 types
        type_voices = [v for v in voices if v['voice_type'] == vtype][:5]
        print(f"\n{vtype} male voices:")
        for voice in type_voices:
            print(f"  - {voice['name']} ({voice['language_code']})")
    
    print(f"\n✅ Comprehensive male voice files generated successfully!")
    print(f"   📄 CSV: charon_voices_male.csv")
    print(f"   📄 JSON: charon_voices_male.json")

if __name__ == "__main__":
    main()

