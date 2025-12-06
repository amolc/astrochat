import logging
import requests
import json
from deep_translator import GoogleTranslator
import iso639

logger = logging.getLogger(__name__)

class TranslationService:
    """
    Service for translating text and detecting languages using Google Translate via deep-translator
    """
    
    def __init__(self):
        # Create a mapping of language codes to full locale codes
        self.language_locale_map = {
            'en': 'en-US',
            'es': 'es-ES', 
            'fr': 'fr-FR',
            'de': 'de-DE',
            'it': 'it-IT',
            'pt': 'pt-BR',
            'ar': 'ar-XA',
            'hi': 'hi-IN',
            'mr': 'mr-IN',
            'ja': 'ja-JP',
            'ko': 'ko-KR',
            'zh': 'zh-CN',
            'ru': 'ru-RU',
            'nl': 'nl-NL',
            'sv': 'sv-SE',
            'da': 'da-DK',
            'no': 'nb-NO',
            'fi': 'fi-FI',
            'pl': 'pl-PL',
            'tr': 'tr-TR',
            'el': 'el-GR',
            'he': 'he-IL',
            'th': 'th-TH',
            'vi': 'vi-VN',
            'id': 'id-ID',
            'ms': 'ms-MY',
            'tl': 'tl-PH',
            'uk': 'uk-UA',
            'cs': 'cs-CZ',
            'sk': 'sk-SK',
            'hu': 'hu-HU',
            'ro': 'ro-RO',
            'bg': 'bg-BG',
            'hr': 'hr-HR',
            'sr': 'sr-RS',
            'sl': 'sl-SI',
            'et': 'et-EE',
            'lv': 'lv-LV',
            'lt': 'lt-LT',
            'mt': 'mt-MT',
            'cy': 'cy-GB',
            'ga': 'ga-IE',
            'is': 'is-IS',
            'mk': 'mk-MK',
            'sq': 'sq-AL',
            'hy': 'hy-AM',
            'ka': 'ka-GE',
            'eu': 'eu-ES',
            'ca': 'ca-ES',
            'gl': 'gl-ES',
            'ast': 'ast-ES',
            'oc': 'oc-FR',
            'br': 'br-FR',
            'co': 'co-FR',
            'fur': 'fur-IT',
            'sc': 'sc-IT',
            'scn': 'scn-IT',
            'vec': 'vec-IT',
            'an': 'an-ES',
            'ext': 'ext-ES'
        }
    
    def convert_to_locale_code(self, detected_lang: str) -> str:
        """
        Convert detected language code to full locale code using iso639 library
        """
        try:
            # If it's already a locale code (e.g., 'en-US'), return as-is
            if '-' in detected_lang and len(detected_lang.split('-')) == 2:
                return detected_lang
            
            # Try to get language info using iso639
            lang_info = iso639.Language.match(detected_lang)
            if lang_info:
                # Get the 2-letter language code
                lang_code = lang_info.part1 or lang_info.part2b or lang_info.part2t or lang_info.part3
                
                # Look up in our locale map
                if lang_code in self.language_locale_map:
                    return self.language_locale_map[lang_code]
                else:
                    # Default to common locale format if not in map
                    if lang_code == 'en':
                        return 'en-US'
                    elif lang_code == 'es':
                        return 'es-ES'
                    elif lang_code == 'fr':
                        return 'fr-FR'
                    elif lang_code == 'de':
                        return 'de-DE'
                    else:
                        return f"{lang_code}-{lang_code.upper()}"
            else:
                # If iso639 can't identify, try direct lookup in our map
                if detected_lang.lower() in self.language_locale_map:
                    return self.language_locale_map[detected_lang.lower()]
                
                # Fallback: try to parse as 2-letter code
                if len(detected_lang) == 2:
                    return self.language_locale_map.get(detected_lang.lower(), 'en-US')
                
                logger.warning(f"Could not convert language code '{detected_lang}' to locale, defaulting to en-US")
                return 'en-US'
                
        except Exception as e:
            logger.error(f"Error converting language code '{detected_lang}': {str(e)}")
            return 'en-US'  # Default fallback
        
    def translate_text(self, text: str, lang: str = "en-US") -> str:
        
        try:
            # Handle locale codes (en-US, es-ES, fr-FR, etc.)
            if '-' in lang:
                # Extract the base language code (en from en-US, es from es-ES)
                base_lang = lang.split('-')[0].lower()
            else:
                base_lang = lang.lower()

            # Use deep-translator's GoogleTranslator
            translator = GoogleTranslator(source='auto', target=base_lang)
            result = translator.translate(text)
            
            if result:
                logger.info(f"Translated text to {lang}: '{text[:50]}...' -> '{result[:50]}...'")
                return result
            else:
                logger.warning(f"Translation failed, returning original text")
                return text
                
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            return text

    def detect_language(self, text: str) -> str:
      
        try:
            # Since deep_translator doesn't expose the detected language directly,
            # we'll make a direct API call to get the full response which includes
            # the detected language code
            import requests
            import json
            
            # Make a direct call to Google Translate API to get the detected language
            base_url = 'https://translate.googleapis.com/translate_a/single'
            params = {
                'client': 'gtx',
                'sl': 'auto',
                'tl': 'en',
                'dt': 't',
                'q': text
            }
            
            response = requests.get(base_url, params=params)
            data = json.loads(response.text)
            
            # The response format: [[['translation', 'original', None, None, ...]], None, 'detected_lang', ...]
            # The detected language is in data[2]
            if data and len(data) > 2 and data[2]:
                detected_lang = data[2]
                logger.info(f"Detected language from Google Translate API: {detected_lang}")
                # Convert to proper locale code using iso639 library
                return self.convert_to_locale_code(detected_lang)
            else:
                logger.info("Language detection failed, defaulting to 'en-US'")
                return 'en-US'
                
        except Exception as e:
            logger.error(f"Language detection error: {str(e)}")
            return 'en-US'  # Default to English
    



# Global instance
translation_service = TranslationService()