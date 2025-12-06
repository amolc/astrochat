import os
import requests
import json
import logging
from django.conf import settings
from .voices import CHIRP3_HD_CHARON_VOICES
import json as json_module

# Set up logging
logger = logging.getLogger(__name__)

class GoogleTTSService:
    def __init__(self):
        # Initialize without checking API key immediately
        self.api_key = None
        self.base_url = "https://texttospeech.googleapis.com/v1/text:synthesize"
        # Default voice - can be changed as needed
        self.default_voice = "en-US-Chirp3-HD-Leda"  # Using Leda as the default voice

        self.standard_d_voices = {
            "en-US": "en-US-Standard-D",
            # Add other language codes for Standard-D voices if available
        }
        self.wavenet_f_voices = {
            "en-US": "en-US-Wavenet-F",
            # Add other language codes for Wavenet-F voices if available
        }
        self.chirp3_hd_leda_voices = {
            "en-US": "en-US-Chirp3-HD-Leda",
            "es-ES": "es-ES-Chirp3-HD-Leda",
            "de-DE": "de-DE-Chirp3-HD-Fenrir", # Fenrir is similar to Leda for German
            # Add other language codes for Chirp3-HD-Leda type voices
        }
        
        # Load Charon voices from JSON file
        self.charon_voices_data = self._load_charon_voices()
        
        # Load WaveNet female voices from JSON file
        self.wavenet_female_data = self._load_wavenet_female_voices()
        
        # Load Leda female voices from JSON file
        self.leda_female_data = self._load_leda_female_voices()

    def _normalize_language_code(self, code: str) -> str:
        """Normalize incoming language code to Google TTS expected format.
        - Map "en" -> "en-US"
        - Convert underscores to hyphens
        - Lowercase language, uppercase region (e.g., en-gb -> en-GB)
        """
        if not code:
            return "en-US"
        code = str(code).strip().replace("_", "-")
        if code.lower() == "en":
            return "en-US"
        if "-" in code:
            parts = code.split("-")
            if len(parts) == 2:
                return parts[0].lower() + "-" + parts[1].upper()
        return code

    def _ensure_api_key(self):
        """Lazy loading of API key to ensure environment variables are loaded."""
        if self.api_key is None:
            self.api_key = os.getenv('GOOGLE_TTS_API_KEY')
            if not self.api_key:
                raise ValueError("GOOGLE_TTS_API_KEY environment variable is required")
        return self.api_key
    
    def _load_charon_voices(self):
        """Load Charon voices from JSON file."""
        try:
            charon_voices_path = os.path.join(os.path.dirname(__file__), 'charon_voices_male.json')
            with open(charon_voices_path, 'r', encoding='utf-8') as f:
                return json_module.load(f)
        except Exception as e:
            logger.warning(f"Could not load charon_voices_male.json: {e}")
            return {"voices_by_language": {}}
    
    def _load_wavenet_female_voices(self):
        """Load WaveNet female voices from JSON file."""
        try:
            wavenet_female_path = os.path.join(os.path.dirname(__file__), 'wavenet_female.json')
            with open(wavenet_female_path, 'r', encoding='utf-8') as f:
                return json_module.load(f)
        except Exception as e:
            logger.warning(f"Could not load wavenet_female.json: {e}")
            return {"voices_by_language": {}}
    
    def _load_leda_female_voices(self):
        """Load Leda female voices from JSON file."""
        try:
            leda_female_path = os.path.join(os.path.dirname(__file__), 'leda_voices_female.json')
            with open(leda_female_path, 'r', encoding='utf-8') as f:
                return json_module.load(f)
        except Exception as e:
            logger.warning(f"Could not load leda_voices_female.json: {e}")
            return {"voices_by_language": {}}
        

    def get_google_voice(self, language_code, assist_name=None):
        """Get the appropriate Google voice for the language code, considering assist_name."""
        # Prioritize assist_name specific voices
        if assist_name == "Reg":
            # Reg prefers a male voice, try to find a Charon voice first
            if self.charon_voices_data and language_code in self.charon_voices_data.get("voices_by_language", {}):
                charon_voices = self.charon_voices_data["voices_by_language"][language_code]
                if charon_voices:
                    # Prefer CHIRP3_HD voices if available, otherwise use first available
                    chirp3_hd_voices = [v for v in charon_voices if v.get("voice_type") == "CHIRP3_HD"]
                    if chirp3_hd_voices:
                        return chirp3_hd_voices[0]["name"]
                    else:
                        return charon_voices[0]["name"]
            
            # If no Charon voice found for this language, default to en-US Charon voice
            if self.charon_voices_data and "en-US" in self.charon_voices_data.get("voices_by_language", {}):
                charon_voices = self.charon_voices_data["voices_by_language"]["en-US"]
                if charon_voices:
                    # Prefer CHIRP3_HD voices if available
                    chirp3_hd_voices = [v for v in charon_voices if v.get("voice_type") == "CHIRP3_HD"]
                    if chirp3_hd_voices:
                        return chirp3_hd_voices[0]["name"]
                    else:
                        return charon_voices[0]["name"]
            
            # Final fallback for Reg - use en-US-CharonNeural2-A
            return "en-GB-Chirp3-HD-Charon" # Default Reg voice
        elif assist_name == "Nuno":
            # Nuno prefers a female voice, try WaveNet female voices first
            if self.wavenet_female_data and language_code in self.wavenet_female_data.get("voices_by_language", {}):
                wavenet_voices = self.wavenet_female_data["voices_by_language"][language_code]
                if wavenet_voices:
                    # Prefer Wavenet-F voices if available, otherwise use first available
                    wavenet_f_voices = [v for v in wavenet_voices if v.get("name", "").endswith("-Wavenet-F")]
                    if wavenet_f_voices:
                        return wavenet_f_voices[0]["name"]
                    else:
                        return wavenet_voices[0]["name"]
            
            # If no WaveNet female voice found for this language, default to en-US WaveNet female
            if self.wavenet_female_data and "en-US" in self.wavenet_female_data.get("voices_by_language", {}):
                wavenet_voices = self.wavenet_female_data["voices_by_language"]["en-US"]
                if wavenet_voices:
                    # Prefer Wavenet-F voices if available
                    wavenet_f_voices = [v for v in wavenet_voices if v.get("name", "").endswith("-Wavenet-F")]
                    if wavenet_f_voices:
                        return wavenet_f_voices[0]["name"]
                    else:
                        return wavenet_voices[0]["name"]
            
            # Final fallback for Nuno - use en-US-Wavenet-F
            return "en-US-Wavenet-F" # Default Nuno voice
        elif assist_name == "Ada":
            # Ada prefers a female voice, try Leda female voices first
            if self.leda_female_data and language_code in self.leda_female_data.get("voices_by_language", {}):
                leda_voices = self.leda_female_data["voices_by_language"][language_code]
                if leda_voices:
                    # Prefer Chirp3-HD-Leda voices if available, otherwise use first available
                    chirp3_hd_leda_voices = [v for v in leda_voices if v.get("voice_type") == "CHIRP3_HD"]
                    if chirp3_hd_leda_voices:
                        return chirp3_hd_leda_voices[0]["name"]
                    else:
                        return leda_voices[0]["name"]
            
            # If no Leda female voice found for this language, default to en-US Leda female
            if self.leda_female_data and "en-US" in self.leda_female_data.get("voices_by_language", {}):
                leda_voices = self.leda_female_data["voices_by_language"]["en-US"]
                if leda_voices:
                    # Prefer Chirp3-HD-Leda voices if available
                    chirp3_hd_leda_voices = [v for v in leda_voices if v.get("voice_type") == "CHIRP3_HD"]
                    if chirp3_hd_leda_voices:
                        return chirp3_hd_leda_voices[0]["name"]
                    else:
                        return leda_voices[0]["name"]
            
            # Final fallback for Ada - use default Leda voice
            return self.default_voice
        
        # Default voice selection (no specific assist_name)
        # Try to find a Chirp3-HD-Charon voice first
        if self.charon_voices_data and language_code in self.charon_voices_data.get("voices_by_language", {}):
            charon_voices = self.charon_voices_data["voices_by_language"][language_code]
            if charon_voices:
                chirp3_hd_voices = [v for v in charon_voices if v.get("voice_type") == "CHIRP3_HD"]
                if chirp3_hd_voices:
                    return chirp3_hd_voices[0]["name"]
                else:
                    return charon_voices[0]["name"]
        
        # Try to find a Chirp3-HD-Leda voice
        if self.leda_female_data and language_code in self.leda_female_data.get("voices_by_language", {}):
            leda_voices = self.leda_female_data["voices_by_language"][language_code]
            if leda_voices:
                chirp3_hd_leda_voices = [v for v in leda_voices if v.get("voice_type") == "CHIRP3_HD"]
                if chirp3_hd_leda_voices:
                    return chirp3_hd_leda_voices[0]["name"]
                else:
                    return leda_voices[0]["name"]
        
        # If no voice found for this language, default to en-US Charon voice
        if self.charon_voices_data and "en-US" in self.charon_voices_data.get("voices_by_language", {}):
            charon_voices = self.charon_voices_data["voices_by_language"]["en-US"]
            if charon_voices:
                chirp3_hd_voices = [v for v in charon_voices if v.get("voice_type") == "CHIRP3_HD"]
                if chirp3_hd_voices:
                    return chirp3_hd_voices[0]["name"]
                else:
                    return charon_voices[0]["name"]
        
        # Final fallback - use default voice (Chirp3-HD-Leda)
        return self.default_voice
    
    def get_charon_voices_for_language(self, language_code):
        """Get all available Charon voices for a specific language code."""
        if self.charon_voices_data and language_code in self.charon_voices_data.get("voices_by_language", {}):
            return self.charon_voices_data["voices_by_language"][language_code]
        return []
    
    def get_wavenet_voices_for_language(self, language_code):
        """Get all available WaveNet female voices for a specific language code."""
        if self.wavenet_female_data and language_code in self.wavenet_female_data.get("voices_by_language", {}):
            return self.wavenet_female_data["voices_by_language"][language_code]
        return []
    
    def get_leda_voices_for_language(self, language_code):
        """Get all available Leda female voices for a specific language code."""
        if self.leda_female_data and language_code in self.leda_female_data.get("voices_by_language", {}):
            return self.leda_female_data["voices_by_language"][language_code]
        return []
    
    
    def _clean_html_from_text(self, text):
        """
        Clean HTML formatting from text for TTS processing.
        Removes HTML tags and converts HTML entities to plain text.
        
        Args:
            text (str): Text that may contain HTML formatting
            
        Returns:
            str: Clean text without HTML formatting
        """
        import html
        import re
        
        # logger.info(f"Cleaning text (before): {text[:100]}...")
        original_text = text
        
        # First, decode HTML entities (like &nbsp;, &amp;, etc.)
        text = html.unescape(text)
        
        # Replace block-level HTML elements with spaces to maintain readability
        # This ensures proper spacing between paragraphs, headers, list items, etc.
        block_elements = [
            'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'br', 'hr',
            'article', 'section', 'header', 'footer', 'main', 'aside', 'nav'
        ]
        
        # Replace closing tags of block elements with spaces
        for element in block_elements:
            text = re.sub(rf'</{element}>', ' ', text, flags=re.IGNORECASE)
            text = re.sub(rf'<{element}\s*/?>', ' ', text, flags=re.IGNORECASE)
        
        # Remove remaining HTML tags (inline elements like strong, em, span, etc.)
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove any remaining HTML comments
        text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
        
        # Clean markdown-style links [text](url) - keep only the text part
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        
        # Clean broken markdown links (URLs followed by closing parentheses without opening brackets)
        # This handles cases like "http://example.com/)" or "//example.com/)"
        text = re.sub(r'(https?://[^\s]+)\)', r'\1', text)
        text = re.sub(r'(//[^\s]+)\)', r'\1', text)
        
        # Clean stray closing parentheses that might be left from broken markdown links
        text = re.sub(r'\s+\)\s+', ' ', text)
        
        # Clean markdown bold formatting **text** (handle both complete and partial cases)
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        text = re.sub(r'\*\*\s*([^*]+)', r'\1', text)  # Handle ** at start or middle
        text = re.sub(r'([^*]+)\s*\*\*', r'\1', text)  # Handle ** at end
        
        # Clean any remaining stray asterisks
        text = re.sub(r'\s+\*+\s+', ' ', text)
        text = re.sub(r'^\*+\s+', '', text)  # Remove leading asterisks
        text = re.sub(r'\s+\*+$', '', text)  # Remove trailing asterisks
        
        # Clean up extra whitespace - replace multiple spaces/newlines with single space
        text = re.sub(r'\s+', ' ', text)
        
        # Clean markdown/plain text list markers (- item, * item, 1. item)
        # Handle unordered lists with - or *
        text = re.sub(r'^\s*[-*]\s+', '', text, flags=re.MULTILINE)  # Remove leading - or * at start of lines
        text = re.sub(r'\s+[-*]\s+', ' ', text)  # Replace inline - or * with space
        
        # Handle ordered lists (1., 2., etc.)
        text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)  # Remove leading numbers with dots
        text = re.sub(r'\s+\d+\.\s+', ' ', text)  # Replace inline numbered lists with space
        
        # Clean up any remaining stray list markers that might be at the end of lines
        text = re.sub(r'\s*[-*]\s*$', '', text, flags=re.MULTILINE)
        
        cleaned_text = text.strip()
        # logger.info(f"Cleaning text (after): {cleaned_text[:100]}...")
        return cleaned_text
    
    def build_request_body(self, message, language_code="en-US", voice_name=None):
        """Build the request body for Google TTS API."""
        # Clean HTML formatting from the message first
        formatted_message = self._clean_html_from_text(message)
        
        # Replace all instances of "IVYBEARS®" with "ivy bears"
        formatted_message = formatted_message.replace("IVYBEARS®", "ivybears")
        
        # Remove or replace problematic Unicode characters that might cause TTS issues
        # This includes musical symbols, special Unicode characters that might not be supported
        import unicodedata
        
        # Remove musical symbols and other problematic Unicode characters
        cleaned_message = ""
        for char in formatted_message:
            try:
                # Get Unicode category
                category = unicodedata.category(char)
                # Skip musical symbols (category So - Symbol, Other)
                if category == 'So' and ord(char) >= 0x1D100:  # Musical symbols range
                    cleaned_message += " "  # Replace with space
                else:
                    cleaned_message += char
            except (ValueError, UnicodeError):
                # If we can't determine the category, replace with space
                cleaned_message += " "
        
        formatted_message = cleaned_message.strip()
        
        # Use the provided voice name directly - voice selection logic should be handled by the caller
        voice = voice_name or self.default_voice
        # logger.info(f"Using voice: {voice} for language: {language_code}")
        
        return {
            "input": {
                "text": formatted_message
            },
            "voice": {
                "languageCode": language_code,
                "name": voice
            },
            "audioConfig": {
                "audioEncoding": "LINEAR16"
            }
        }
    
    def synthesize_speech(self, text, language_code="en-US", voice_name=None, assist_name=None):
        """Synthesizes speech from the input text and returns the audio content."""
        try:
            # Normalize language code early to prevent INVALID_ARGUMENT mismatches
            language_code = self._normalize_language_code(language_code)
            # Determine the voice to use
            if assist_name:
                # If assist_name is provided, use it to select the voice
                final_voice = self.get_google_voice(language_code, assist_name)
                # logger.info(f"final voice===: {final_voice} for language: {language_code} and assist_name: {assist_name}")
            elif voice_name:
                # If a specific voice is provided, use it
                final_voice = voice_name
            else:
                # Otherwise, use the default voice for the language
                final_voice = self.get_google_voice(language_code)
            
            # Build the request body using the REST API format
            request_body = self.build_request_body(text, language_code, final_voice)
            
            # Ensure API key is loaded
            api_key = self._ensure_api_key()
            
            # Make API request
            url = f"{self.base_url}?key={api_key}"
            headers = {
                "Content-Type": "application/json",
            }
            
            response = requests.post(
                url,
                json=request_body,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # logger.info(f"Successfully synthesized speech for text length: {len(text)}")
                return {
                    "success": True,
                    "audioContent": result.get("audioContent"),
                    "contentType": "audio/wav",
                    "message": "Speech synthesized successfully"
                }
            elif response.status_code == 400 and "does not exist" in response.text:
                # Voice doesn't exist, fall back to default en-US voice
                logger.warning(f"Voice '{final_voice}' does not exist for language '{language_code}', falling back to en-US-Chirp3-HD-Charon")
                
                # Try with default en-US Charon voice
                fallback_voice = "en-US-Chirp3-HD-Charon"
                fallback_request_body = self.build_request_body(text, "en-US", fallback_voice)
                
                fallback_response = requests.post(
                    url,
                    json=fallback_request_body,
                    headers=headers,
                    timeout=30
                )
                
                if fallback_response.status_code == 200:
                    result = fallback_response.json()
                    logger.info(f"Successfully synthesized speech with fallback voice for text length: {len(text)}")
                    return {
                        "success": True,
                        "audioContent": result.get("audioContent"),
                        "contentType": "audio/wav",
                        "message": "Speech synthesized successfully with fallback voice"
                    }
                else:
                    logger.error(f"Google TTS API error with fallback voice: {fallback_response.status_code} - {fallback_response.text}")
                    return {
                        "success": False,
                        "error": f"API Error with fallback: {fallback_response.status_code}",
                        "message": fallback_response.text
                    }
            elif response.status_code == 400 and "Requested language code" in response.text:
                # Language/voice mismatch; fall back to normalized en-US and matching voice
                logger.warning(
                    f"Language/voice mismatch for language '{language_code}' and voice '{final_voice}'. "
                    f"Applying safe fallback to en-US.")

                fallback_language = "en-US"
                # Prefer assist-specific voice that matches en-US, otherwise default
                try:
                    fallback_voice = self.get_google_voice(fallback_language, assist_name) if assist_name else self.get_google_voice(fallback_language)
                except Exception:
                    fallback_voice = "en-US-Chirp3-HD-Leda"

                fallback_request_body = self.build_request_body(text, fallback_language, fallback_voice)

                fallback_response = requests.post(
                    url,
                    json=fallback_request_body,
                    headers=headers,
                    timeout=30
                )

                if fallback_response.status_code == 200:
                    result = fallback_response.json()
                    logger.info("Successfully synthesized speech after en-US fallback")
                    return {
                        "success": True,
                        "audioContent": result.get("audioContent"),
                        "contentType": "audio/wav",
                        "message": "Speech synthesized successfully with en-US fallback"
                    }
                else:
                    logger.error(f"Google TTS API error after en-US fallback: {fallback_response.status_code} - {fallback_response.text}")
                    return {
                        "success": False,
                        "error": f"API Error after fallback: {fallback_response.status_code}",
                        "message": fallback_response.text
                    }
            else:
                logger.error(f"Google TTS API error: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"API Error: {response.status_code}",
                    "message": response.text
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error in Google TTS: {str(e)}")
            return {
                "success": False,
                "error": "Request failed",
                "message": str(e)
            }
        except Exception as e:
            logger.error(f"Unexpected error in Google TTS: {str(e)}")
            return {
                "success": False,
                "error": "Unexpected error",
                "message": str(e)
            }

# Create a global instance
google_tts_service = GoogleTTSService()


class ElevenLabsTTSService:
    def __init__(self):
        # Initialize without checking API key immediately
        self.api_key = None
        self.base_url = "https://api.elevenlabs.io/v1"
        self.default_voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
    
    def _ensure_api_key(self):
        """Lazy loading of API key to ensure environment variables are loaded."""
        if self.api_key is None:
            self.api_key = os.getenv('ELEVENLABS_API_KEY')
            if not self.api_key:
                logger.error("ELEVENLABS_API_KEY environment variable not set. ElevenLabs TTS will not work.")
                raise ValueError("ELEVENLABS_API_KEY environment variable is required")
        return self.api_key
        
    def get_voice_settings(self, stability=0.5, similarity_boost=0.75, style=0.0, use_speaker_boost=True):
        """Get voice settings for ElevenLabs TTS."""
        return {
            "stability": stability,
            "similarity_boost": similarity_boost,
            "style": style,
            "use_speaker_boost": use_speaker_boost
        }
    
    def synthesize_speech(self, text, voice_id=None, model_id="eleven_multilingual_v2", voice_settings=None):
        """
        Synthesize speech from text using ElevenLabs API.
        
        Args:
            text (str): The text to convert to speech
            voice_id (str): The voice ID to use (defaults to Rachel)
            model_id (str): The model ID to use
            voice_settings (dict): Voice settings for the synthesis
            
        Returns:
            dict: Response containing audio content or error message
        """
        try:
            # Ensure API key is loaded
            api_key = self._ensure_api_key()
            
            # Use default voice if none provided
            if not voice_id:
                voice_id = self.default_voice_id
            
            # Use default voice settings if none provided
            if not voice_settings:
                voice_settings = self.get_voice_settings()
            
            # Clean HTML formatting from text first
            formatted_text = self._clean_html_from_text(text)
            
            # Replace IVYBEARS® with ivy bears for better pronunciation
            formatted_text = formatted_text.replace("IVYBEARS®", "ivy bears")
            
            # Build request body
            request_body = {
                "text": formatted_text,
                "model_id": model_id,
                "voice_settings": voice_settings
            }
            
            # Make API request
            url = f"{self.base_url}/text-to-speech/{voice_id}"
            headers = {
                "Content-Type": "application/json",
                "xi-api-key": api_key
            }
            
            response = requests.post(
                url,
                json=request_body,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                # Return the audio content as bytes
                # logger.info(f"Successfully synthesized speech for text length: {len(text)}")
                return {
                    "success": True,
                    "audioContent": response.content,
                    "contentType": "audio/mpeg",
                    "message": "Speech synthesized successfully"
                }
            else:
                logger.error(f"ElevenLabs API error: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"API Error: {response.status_code}",
                    "message": response.text
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error in ElevenLabs TTS: {str(e)}")
            return {
                "success": False,
                "error": "Request failed",
                "message": str(e)
            }
        except Exception as e:
            logger.error(f"Unexpected error in ElevenLabs TTS: {str(e)}")
            return {
                "success": False,
                "error": "Unexpected error",
                "message": str(e)
            }
    
    def get_voice_info(self, voice_id=None):
        """
        Get information about a specific voice.
        
        Args:
            voice_id (str): The voice ID to get info for
            
        Returns:
            dict: Voice information or error message
        """
        try:
            # Ensure API key is loaded
            api_key = self._ensure_api_key()
            
            if not voice_id:
                voice_id = self.default_voice_id
            
            url = f"{self.base_url}/voices/{voice_id}"
            headers = {
                "xi-api-key": api_key
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                voice_data = response.json()
                logger.info(f"Successfully retrieved voice info for: {voice_id}")
                return {
                    "success": True,
                    "voice_data": voice_data,
                    "message": "Voice information retrieved successfully"
                }
            else:
                logger.error(f"ElevenLabs API error getting voice info: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"API Error: {response.status_code}",
                    "message": response.text
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error getting voice info: {str(e)}")
            return {
                "success": False,
                "error": "Request failed",
                "message": str(e)
            }
        except Exception as e:
            logger.error(f"Unexpected error getting voice info: {str(e)}")
            return {
                "success": False,
                "error": "Unexpected error",
                "message": str(e)
            }
    
    def get_voices(self):
        """
        Get all available voices from ElevenLabs API.
        
        Returns:
            dict: List of available voices or error message
        """
        try:
            # Ensure API key is loaded
            api_key = self._ensure_api_key()
            
            url = f"{self.base_url}/voices"
            headers = {
                "xi-api-key": api_key
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                voices_data = response.json()
                logger.info(f"Successfully retrieved {len(voices_data.get('voices', []))} voices")
                return {
                    "success": True,
                    "voices": voices_data.get('voices', []),
                    "message": "Voices retrieved successfully"
                }
            else:
                logger.error(f"ElevenLabs API error getting voices: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"API Error: {response.status_code}",
                    "message": response.text
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error getting voices: {str(e)}")
            return {
                "success": False,
                "error": "Request failed",
                "message": str(e)
            }
        except Exception as e:
            logger.error(f"Unexpected error getting voices: {str(e)}")
            return {
                "success": False,
                "error": "Unexpected error",
                "message": str(e)
            }

# Create global instances
elevenlabs_tts_service = ElevenLabsTTSService()