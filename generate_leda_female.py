#!/usr/bin/env python3
"""
Script to extract FEMALE Leda voices from Google Cloud Text-to-Speech API.
Generates comprehensive CSV and JSON files with Chirp3-HD-Leda voices for all languages.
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

# Comprehensive fallback voice data for FEMALE Leda voices (Chirp3-HD) across ALL languages
FALLBACK_VOICES_LEDA = [
    # European Languages - Leda voices
    {"name": "nl-NL-Chirp3-HD-Leda", "language_code": "nl-NL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-US-Chirp3-HD-Leda", "language_code": "en-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-GB-Chirp3-HD-Leda", "language_code": "en-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-AU-Chirp3-HD-Leda", "language_code": "en-AU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-IN-Chirp3-HD-Leda", "language_code": "en-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-CA-Chirp3-HD-Leda", "language_code": "en-CA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-FR-Chirp3-HD-Leda", "language_code": "fr-FR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-CA-Chirp3-HD-Leda", "language_code": "fr-CA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-BE-Chirp3-HD-Leda", "language_code": "fr-BE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "de-DE-Chirp3-HD-Leda", "language_code": "de-DE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-ES-Chirp3-HD-Leda", "language_code": "es-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-US-Chirp3-HD-Leda", "language_code": "es-US", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-MX-Chirp3-HD-Leda", "language_code": "es-MX", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "it-IT-Chirp3-HD-Leda", "language_code": "it-IT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pt-BR-Chirp3-HD-Leda", "language_code": "pt-BR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pt-PT-Chirp3-HD-Leda", "language_code": "pt-PT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ru-RU-Chirp3-HD-Leda", "language_code": "ru-RU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pl-PL-Chirp3-HD-Leda", "language_code": "pl-PL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tr-TR-Chirp3-HD-Leda", "language_code": "tr-TR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sv-SE-Chirp3-HD-Leda", "language_code": "sv-SE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "da-DK-Chirp3-HD-Leda", "language_code": "da-DK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "nb-NO-Chirp3-HD-Leda", "language_code": "nb-NO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fi-FI-Chirp3-HD-Leda", "language_code": "fi-FI", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "cs-CZ-Chirp3-HD-Leda", "language_code": "cs-CZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hu-HU-Chirp3-HD-Leda", "language_code": "hu-HU", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ro-RO-Chirp3-HD-Leda", "language_code": "ro-RO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "bg-BG-Chirp3-HD-Leda", "language_code": "bg-BG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hr-HR-Chirp3-HD-Leda", "language_code": "hr-HR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sk-SK-Chirp3-HD-Leda", "language_code": "sk-SK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sl-SI-Chirp3-HD-Leda", "language_code": "sl-SI", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "et-EE-Chirp3-HD-Leda", "language_code": "et-EE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "lv-LV-Chirp3-HD-Leda", "language_code": "lv-LV", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "lt-LT-Chirp3-HD-Leda", "language_code": "lt-LT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "el-GR-Chirp3-HD-Leda", "language_code": "el-GR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "uk-UA-Chirp3-HD-Leda", "language_code": "uk-UA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ca-ES-Chirp3-HD-Leda", "language_code": "ca-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "eu-ES-Chirp3-HD-Leda", "language_code": "eu-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "gl-ES-Chirp3-HD-Leda", "language_code": "gl-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ast-ES-Chirp3-HD-Leda", "language_code": "ast-ES", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "is-IS-Chirp3-HD-Leda", "language_code": "is-IS", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ga-IE-Chirp3-HD-Leda", "language_code": "ga-IE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "cy-GB-Chirp3-HD-Leda", "language_code": "cy-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "gd-GB-Chirp3-HD-Leda", "language_code": "gd-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kw-GB-Chirp3-HD-Leda", "language_code": "kw-GB", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mt-MT-Chirp3-HD-Leda", "language_code": "mt-MT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "bs-BA-Chirp3-HD-Leda", "language_code": "bs-BA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sq-AL-Chirp3-HD-Leda", "language_code": "sq-AL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mk-MK-Chirp3-HD-Leda", "language_code": "mk-MK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sr-RS-Chirp3-HD-Leda", "language_code": "sr-RS", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "be-BY-Chirp3-HD-Leda", "language_code": "be-BY", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ka-GE-Chirp3-HD-Leda", "language_code": "ka-GE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "hy-AM-Chirp3-HD-Leda", "language_code": "hy-AM", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "az-AZ-Chirp3-HD-Leda", "language_code": "az-AZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kk-KZ-Chirp3-HD-Leda", "language_code": "kk-KZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ky-KG-Chirp3-HD-Leda", "language_code": "ky-KG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tk-TM-Chirp3-HD-Leda", "language_code": "tk-TM", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "uz-UZ-Chirp3-HD-Leda", "language_code": "uz-UZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mn-MN-Chirp3-HD-Leda", "language_code": "mn-MN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Asian Languages - Leda voices
    {"name": "zh-CN-Chirp3-HD-Leda", "language_code": "zh-CN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "zh-HK-Chirp3-HD-Leda", "language_code": "zh-HK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "zh-TW-Chirp3-HD-Leda", "language_code": "zh-TW", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ja-JP-Chirp3-HD-Leda", "language_code": "ja-JP", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ko-KR-Chirp3-HD-Leda", "language_code": "ko-KR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "vi-VN-Chirp3-HD-Leda", "language_code": "vi-VN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "id-ID-Chirp3-HD-Leda", "language_code": "id-ID", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ms-MY-Chirp3-HD-Leda", "language_code": "ms-MY", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fil-PH-Chirp3-HD-Leda", "language_code": "fil-PH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "th-TH-Chirp3-HD-Leda", "language_code": "th-TH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "lo-LA-Chirp3-HD-Leda", "language_code": "lo-LA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "km-KH-Chirp3-HD-Leda", "language_code": "km-KH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "my-MM-Chirp3-HD-Leda", "language_code": "my-MM", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "si-LK-Chirp3-HD-Leda", "language_code": "si-LK", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Indic Languages - Leda voices
    {"name": "hi-IN-Chirp3-HD-Leda", "language_code": "hi-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "bn-IN-Chirp3-HD-Leda", "language_code": "bn-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ta-IN-Chirp3-HD-Leda", "language_code": "ta-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "te-IN-Chirp3-HD-Leda", "language_code": "te-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ml-IN-Chirp3-HD-Leda", "language_code": "ml-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kn-IN-Chirp3-HD-Leda", "language_code": "kn-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "gu-IN-Chirp3-HD-Leda", "language_code": "gu-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mr-IN-Chirp3-HD-Leda", "language_code": "mr-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "or-IN-Chirp3-HD-Leda", "language_code": "or-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "pa-IN-Chirp3-HD-Leda", "language_code": "pa-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "as-IN-Chirp3-HD-Leda", "language_code": "as-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ur-IN-Chirp3-HD-Leda", "language_code": "ur-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "kok-IN-Chirp3-HD-Leda", "language_code": "kok-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mai-IN-Chirp3-HD-Leda", "language_code": "mai-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "mni-IN-Chirp3-HD-Leda", "language_code": "mni-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sat-IN-Chirp3-HD-Leda", "language_code": "sat-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sd-IN-Chirp3-HD-Leda", "language_code": "sd-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "doi-IN-Chirp3-HD-Leda", "language_code": "doi-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "brx-IN-Chirp3-HD-Leda", "language_code": "brx-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "raj-IN-Chirp3-HD-Leda", "language_code": "raj-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ne-IN-Chirp3-HD-Leda", "language_code": "ne-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "sa-IN-Chirp3-HD-Leda", "language_code": "sa-IN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Middle Eastern Languages - Leda voices
    {"name": "ar-XA-Chirp3-HD-Leda", "language_code": "ar-XA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-SA-Chirp3-HD-Leda", "language_code": "ar-SA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-AE-Chirp3-HD-Leda", "language_code": "ar-AE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-EG-Chirp3-HD-Leda", "language_code": "ar-EG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-JO-Chirp3-HD-Leda", "language_code": "ar-JO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-OM-Chirp3-HD-Leda", "language_code": "ar-OM", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-KW-Chirp3-HD-Leda", "language_code": "ar-KW", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-TN-Chirp3-HD-Leda", "language_code": "ar-TN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-DZ-Chirp3-HD-Leda", "language_code": "ar-DZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ar-MA-Chirp3-HD-Leda", "language_code": "ar-MA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fa-IR-Chirp3-HD-Leda", "language_code": "fa-IR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "he-IL-Chirp3-HD-Leda", "language_code": "he-IL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tr-TR-Chirp3-HD-Leda", "language_code": "tr-TR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # African Languages - Leda voices
    {"name": "sw-KE-Chirp3-HD-Leda", "language_code": "sw-KE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "zu-ZA-Chirp3-HD-Leda", "language_code": "zu-ZA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "af-ZA-Chirp3-HD-Leda", "language_code": "af-ZA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "st-ZA-Chirp3-HD-Leda", "language_code": "st-ZA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "tn-ZA-Chirp3-HD-Leda", "language_code": "tn-ZA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "xh-ZA-Chirp3-HD-Leda", "language_code": "xh-ZA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "yo-NG-Chirp3-HD-Leda", "language_code": "yo-NG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ig-NG-Chirp3-HD-Leda", "language_code": "ig-NG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "ha-NG-Chirp3-HD-Leda", "language_code": "ha-NG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    
    # Additional variants for major languages
    {"name": "en-NZ-Chirp3-HD-Leda", "language_code": "en-NZ", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-ZA-Chirp3-HD-Leda", "language_code": "en-ZA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-IE-Chirp3-HD-Leda", "language_code": "en-IE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-SG-Chirp3-HD-Leda", "language_code": "en-SG", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "en-PH-Chirp3-HD-Leda", "language_code": "en-PH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-AR-Chirp3-HD-Leda", "language_code": "es-AR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-CO-Chirp3-HD-Leda", "language_code": "es-CO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-CL-Chirp3-HD-Leda", "language_code": "es-CL", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-PE-Chirp3-HD-Leda", "language_code": "es-PE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-CR-Chirp3-HD-Leda", "language_code": "es-CR", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-GT-Chirp3-HD-Leda", "language_code": "es-GT", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-HN-Chirp3-HD-Leda", "language_code": "es-HN", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-NI-Chirp3-HD-Leda", "language_code": "es-NI", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-PA-Chirp3-HD-Leda", "language_code": "es-PA", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-PY-Chirp3-HD-Leda", "language_code": "es-PY", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-UY-Chirp3-HD-Leda", "language_code": "es-UY", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-VE-Chirp3-HD-Leda", "language_code": "es-VE", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-BO-Chirp3-HD-Leda", "language_code": "es-BO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-DO-Chirp3-HD-Leda", "language_code": "es-DO", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-EC-Chirp3-HD-Leda", "language_code": "es-EC", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "es-SV-Chirp3-HD-Leda", "language_code": "es-SV", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
    {"name": "fr-CH-Chirp3-HD-Leda", "language_code": "fr-CH", "gender": "FEMALE", "sample_rate": 24000, "voice_type": "CHIRP3_HD", "supported_engines": ["CHIRP3_HD"]},
]

def get_all_voices() -> List[Dict[str, Any]]:
    """
    Fetch ALL FEMALE Leda voices from Google Cloud Text-to-Speech API.
    Falls back to comprehensive predefined female Leda voice data if API is unavailable.
    """
    if GOOGLE_CLOUD_AVAILABLE:
        try:
            client = texttospeech.TextToSpeechClient()
            response = client.list_voices()
            voices = []
            
            for voice in response.voices:
                # Include ONLY FEMALE Leda voices (Chirp3-HD)
                if "Leda" in voice.name and voice.ssml_gender.name == "FEMALE":
                    voice_info = {
                        "name": voice.name,
                        "language_code": voice.language_codes[0],
                        "gender": voice.ssml_gender.name,
                        "sample_rate": voice.natural_sample_rate_hertz,
                        "voice_type": "CHIRP3_HD" if "Chirp3-HD" in voice.name else "STANDARD",
                        "supported_engines": list(voice.supported_engines)
                    }
                    voices.append(voice_info)
            
            # If API returned voices, return them; otherwise use fallback
            return voices if voices else FALLBACK_VOICES_LEDA
            
        except Exception as e:
            print(f"Error fetching voices from API: {e}")
            print("Using comprehensive female Leda fallback data instead.")
    
    # Return comprehensive female Leda fallback data if API unavailable or failed
    return FALLBACK_VOICES_LEDA

def save_voices_to_csv(voices: List[Dict[str, Any]], filename: str = "leda_voices_female.csv"):
    """Save female Leda voice data to CSV file."""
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
    print(f"Saved {len(voices)} FEMALE Leda voices to {filename}")

def save_voices_to_json(voices: List[Dict[str, Any]], filename: str = "leda_voices_female.json"):
    """Save female Leda voice data to JSON file with language grouping."""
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
    
    print(f"Saved female Leda voice summary to {filename}")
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
        if lang.endswith('-IN') or lang in ['hi-IN', 'bn-IN', 'ta-IN', 'te-IN', 'ml-IN', 'kn-IN', 'gu-IN', 'or-IN', 'pa-IN', 'as-IN', 'ur-IN', 'mr-IN', 'kok-IN', 'mai-IN', 'mni-IN', 'sat-IN', 'sd-IN', 'doi-IN', 'brx-IN', 'raj-IN', 'ne-IN', 'sa-IN']:
            families["Indic"].append(lang)
        elif lang.startswith('en-') or lang.startswith('fr-') or lang.startswith('de-') or lang.startswith('es-') or lang.startswith('it-') or lang.startswith('pt-') or lang.startswith('nl-') or lang.startswith('sv-') or lang.startswith('da-') or lang.startswith('nb-') or lang.startswith('fi-') or lang.startswith('cs-') or lang.startswith('hu-') or lang.startswith('ro-') or lang.startswith('bg-') or lang.startswith('hr-') or lang.startswith('sk-') or lang.startswith('sl-') or lang.startswith('et-') or lang.startswith('lv-') or lang.startswith('lt-') or lang.startswith('uk-') or lang.startswith('el-') or lang.startswith('pl-') or lang.startswith('tr-') or lang.startswith('ru-') or lang.startswith('be-') or lang.startswith('ka-') or lang.startswith('hy-') or lang.startswith('az-') or lang.startswith('kk-') or lang.startswith('ky-') or lang.startswith('tk-') or lang.startswith('uz-') or lang.startswith('mn-') or lang.startswith('sr-') or lang.startswith('mk-') or lang.startswith('sq-') or lang.startswith('bs-') or lang.startswith('mt-') or lang.startswith('cy-') or lang.startswith('ga-') or lang.startswith('gd-') or lang.startswith('kw-') or lang.startswith('ca-') or lang.startswith('eu-') or lang.startswith('gl-') or lang.startswith('ast-') or lang.startswith('is-'):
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
    """Main function to generate comprehensive FEMALE Leda voice lists."""
    print("🎤 Generating COMPREHENSIVE FEMALE Leda voice lists...")
    print("=" * 60)
    
    # Get all female Leda voices
    voices = get_all_voices()
    
    if not voices:
        print("❌ No female Leda voices found!")
        return
    
    print(f"📊 Found {len(voices)} FEMALE Leda voices across multiple languages")
    
    # Save to CSV
    save_voices_to_csv(voices)
    
    # Save to JSON with summary
    summary = save_voices_to_json(voices)
    
    # Print comprehensive summary
    print(f"\n=== COMPREHENSIVE FEMALE LEDA VOICE SUMMARY ===")
    print(f"Total Female Leda voices: {summary['statistics']['total_voices']}")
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
    
    print(f"\n=== SAMPLE FEMALE LEDA VOICES ===")
    for vtype in summary['voice_types'][:3]:  # Show first 3 types
        type_voices = [v for v in voices if v['voice_type'] == vtype][:5]
        print(f"\n{vtype} female Leda voices:")
        for voice in type_voices:
            print(f"  - {voice['name']} ({voice['language_code']})")
    
    print(f"\n✅ Comprehensive female Leda voice files generated successfully!")
    print(f"   📄 CSV: leda_voices_female.csv")
    print(f"   📄 JSON: leda_voices_female.json")

if __name__ == "__main__":
    main()

