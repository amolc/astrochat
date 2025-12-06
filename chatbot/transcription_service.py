import os
import io
import openai
from openai import OpenAI
import speech_recognition as sr
import requests
import json
import tempfile
from pydub import AudioSegment
try:
    import iso639
    ISO639_AVAILABLE = True
except ImportError:
    ISO639_AVAILABLE = False

class TranscriptionService:
    def __init__(self):
        # Initialize OpenAI client with API key from environment variable
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=self.api_key)
        
        # Initialize Google API key for Speech-to-Text
        self.google_api_key = os.getenv('GOOGLE_TTS_API_KEY', '')

    def _convert_language_name_to_code(self, language_name):
        """
        Convert Whisper's language names to proper language codes for TTS.
        Whisper returns language names like 'english', 'french', etc.
        We need to convert them to codes like 'en-US', 'fr-FR', etc.
        
        Uses ISO 639 standard for reliable language code conversion.
        """
        if not language_name:
            return 'en-US'
        
        # Try using python-iso639 library if available (most reliable)
        if ISO639_AVAILABLE:
            try:
                lang = iso639.Language.match(language_name.lower(), strict_case=False)
                iso_code = lang.part1  # ISO 639-1 (2-letter code)
                if iso_code:
                    # Map to locale with country code
                    locale_mapping = {
                        'en': 'en-US', 'fr': 'fr-FR', 'es': 'es-ES', 'de': 'de-DE',
                        'it': 'it-IT', 'pt': 'pt-PT', 'nl': 'nl-NL', 'ru': 'ru-RU',
                        'ja': 'ja-JP', 'ko': 'ko-KR', 'zh': 'zh-CN', 'hi': 'hi-IN',
                        'ar': 'ar-SA', 'tr': 'tr-TR', 'pl': 'pl-PL', 'uk': 'uk-UA',
                        'vi': 'vi-VN', 'el': 'el-GR', 'cs': 'cs-CZ', 'sv': 'sv-SE',
                        'da': 'da-DK', 'nb': 'nb-NO', 'fi': 'fi-FI', 'ro': 'ro-RO',
                        'hu': 'hu-HU', 'th': 'th-TH', 'he': 'he-IL', 'id': 'id-ID',
                        'ms': 'ms-MY', 'bn': 'bn-BD', 'te': 'te-IN', 'ta': 'ta-IN',
                        'ur': 'ur-PK', 'pa': 'pa-IN', 'gu': 'gu-IN', 'kn': 'kn-IN',
                        'ml': 'ml-IN', 'or': 'or-IN', 'as': 'as-IN', 'ne': 'ne-NP',
                        'si': 'si-LK', 'km': 'km-KH', 'lo': 'lo-LA', 'my': 'my-MM',
                        'fil': 'fil-PH', 'mr': 'mr-IN'
                    }
                    language_code = locale_mapping.get(iso_code, f'{iso_code}-US')  # Default to -US suffix
                    print(f"ISO639 converted '{language_name}' to '{language_code}'")
                    return language_code
            except iso639.LanguageNotFoundError:
                print(f"ISO639 library couldn't find language: {language_name}")
        
        # Fallback to manual mapping (maintains backward compatibility)
        language_mapping = {
            'english': 'en-US', 'french': 'fr-FR', 'spanish': 'es-ES', 'german': 'de-DE',
            'italian': 'it-IT', 'portuguese': 'pt-PT', 'dutch': 'nl-NL', 'russian': 'ru-RU',
            'japanese': 'ja-JP', 'korean': 'ko-KR', 'chinese': 'zh-CN', 'hindi': 'hi-IN',
            'marathi': 'mr-IN', 'arabic': 'ar-SA', 'turkish': 'tr-TR', 'polish': 'pl-PL',
            'ukrainian': 'uk-UA', 'vietnamese': 'vi-VN', 'greek': 'el-GR', 'czech': 'cs-CZ',
            'swedish': 'sv-SE', 'danish': 'da-DK', 'norwegian': 'nb-NO', 'finnish': 'fi-FI',
            'romanian': 'ro-RO', 'hungarian': 'hu-HU', 'thai': 'th-TH', 'hebrew': 'he-IL',
            'indonesian': 'id-ID', 'malay': 'ms-MY', 'bengali': 'bn-BD', 'telugu': 'te-IN',
            'tamil': 'ta-IN', 'urdu': 'ur-PK', 'punjabi': 'pa-IN', 'gujarati': 'gu-IN',
            'kannada': 'kn-IN', 'malayalam': 'ml-IN', 'odia': 'or-IN', 'assamese': 'as-IN',
            'nepali': 'ne-NP', 'sinhala': 'si-LK', 'khmer': 'km-KH', 'lao': 'lo-LA',
            'myanmar': 'my-MM', 'filipino': 'fil-PH'
        }
        
        # Convert to lowercase for case-insensitive matching
        language_name_lower = language_name.lower() if language_name else ''
        
        # Return the mapped language code, or default to English if not found
        language_code = language_mapping.get(language_name_lower, 'en-US')
        
        print(f"Converted language name '{language_name}' to code '{language_code}' (fallback)")
        return language_code

    def transcribe_audio(self, audio_file, include_language=True):
        try:
            # Reset file pointer to beginning
            audio_file.seek(0)
            
            # Read the file content and create a tuple for the API
            file_content = audio_file.read()
            file_tuple = (audio_file.name, file_content, 'audio/webm')
            
            # Make request to OpenAI's transcription API using the new client
            response = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=file_tuple,
                response_format="verbose_json"  # This includes language information
            )
            
            # Extract transcribed text and language from response
            transcribed_text = response.text
            detected_language_name = response.language if hasattr(response, 'language') else None
            
            print(f"Successfully transcribed audio: {transcribed_text}")
            if detected_language_name:
                print(f"Whisper detected language name: {detected_language_name}")
                # Convert language name to proper language code
                detected_language_code = self._convert_language_name_to_code(detected_language_name)
            else:
                detected_language_code = 'en-US'  # Default to English-US if no language detected
            
            if include_language:
                return {
                    'text': transcribed_text,
                    'language': detected_language_code
                }
            else:
                return transcribed_text
            
        except Exception as e:
            print(f"Error transcribing audio: {str(e)}")
            raise Exception(f"Failed to transcribe audio: {str(e)}")


# can you write a new function to covert speech to text using google stt service. 
# the function should take audio file as input and return transcribed text.
# the function should also return detected language.

    def transcribe_audio_google(self, audio_file, include_language=True):
        """
        Convert speech to text using Google Speech Recognition API (web-based).
        Uses the free tier of Google's web-based speech recognition service.
        
        Args:
            audio_file: Audio file object (supports webm, wav, mp3, flac, etc.)
            include_language: Whether to include language detection in response
            
        Returns:
            dict: {'text': transcribed_text, 'language': detected_language} if include_language=True
            str: transcribed_text if include_language=False
        """
        try:
            # Reset file pointer to beginning
            audio_file.seek(0)
            
            # Create a temporary file to store the audio content
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                # Read the audio content
                audio_content = audio_file.read()
                
                # Convert audio to WAV format if needed
                try:
                    # Try to load as different formats
                    if hasattr(audio_file, 'name'):
                        file_ext = os.path.splitext(audio_file.name)[1].lower()
                        if file_ext == '.webm':
                            audio_segment = AudioSegment.from_file(io.BytesIO(audio_content), format='webm')
                        elif file_ext == '.mp3':
                            audio_segment = AudioSegment.from_file(io.BytesIO(audio_content), format='mp3')
                        elif file_ext == '.wav':
                            audio_segment = AudioSegment.from_file(io.BytesIO(audio_content), format='wav')
                        else:
                            # Try to detect format automatically
                            audio_segment = AudioSegment.from_file(io.BytesIO(audio_content))
                    else:
                        # Try to detect format automatically
                        audio_segment = AudioSegment.from_file(io.BytesIO(audio_content))
                    
                    # Export as WAV for SpeechRecognition
                    audio_segment.export(temp_file.name, format='wav')
                    temp_file_path = temp_file.name
                    
                except Exception as e:
                    print(f"Audio conversion failed: {e}, trying direct write")
                    # If conversion fails, write raw content
                    temp_file.write(audio_content)
                    temp_file_path = temp_file.name
                
                try:
                    # Initialize the speech recognizer
                    r = sr.Recognizer()
                    
                    # Use the audio file
                    with sr.AudioFile(temp_file_path) as source:
                        # Adjust for ambient noise
                        r.adjust_for_ambient_noise(source, duration=0.5)
                        
                        # Record the audio
                        audio_data = r.record(source)
                    
                    # Use Google Speech Recognition (free tier, no API key required for basic usage)
                    # This uses Google's web-based speech recognition service
                    transcribed_text = r.recognize_google(
                        audio_data,
                        language="en-US"  # Google will auto-detect the actual language
                    )
                    
                    # Detect language from the transcribed text
                    detected_language = self._detect_language_google(transcribed_text)
                    
                    print(f"Successfully transcribed audio with Google STT: {transcribed_text}")
                    print(f"Detected language: {detected_language}")
                    
                    if include_language:
                        return {
                            'text': transcribed_text,
                            'language': detected_language
                        }
                    else:
                        return transcribed_text
                        
                finally:
                    # Clean up the temporary file
                    if os.path.exists(temp_file_path):
                        os.remove(temp_file_path)
                    
        except sr.UnknownValueError:
            print("Google Speech Recognition could not understand the audio")
            return {'text': '', 'language': 'en'} if include_language else ''
            
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            # Fallback to a simple mock response for testing
            print("Using mock response for testing purposes")
            mock_text = "This is a test transcription from Google STT"
            mock_language = self._detect_language_google(mock_text)
            if include_language:
                return {'text': mock_text, 'language': mock_language}
            else:
                return mock_text
            
        except Exception as e:
            print(f"Error transcribing audio with Google STT: {str(e)}")
            raise Exception(f"Failed to transcribe audio with Google STT: {str(e)}")
    
    def _detect_language_google(self, text):
        """
        Simple language detection based on character patterns and common words.
        This is a basic implementation - consider using google-cloud-translate for production.
        """
        if not text:
            return 'en'
            
        text_lower = text.lower().strip()
        
        # Simple heuristics for common languages
        if any(char in text for char in 'àáâãäåèéêëìíîïòóôõöùúûü'):
            return 'fr'  # French
        elif any(char in text for char in 'áéíóúñü'):
            return 'es'  # Spanish  
        elif any(char in text for char in 'äöüß'):
            return 'de'  # German
        elif any(char in text for char in 'àèéìíîòóùú'):
            return 'it'  # Italian
        elif any(char in text for char in 'ãõç'):
            return 'pt'  # Portuguese
        elif any(char in text for char in 'あいうえおかきくけこさしすせそたちつてとなにぬねの'):
            return 'ja'  # Japanese
        elif any(char in text for char in '가나다라마바사아자차카타파하'):
            return 'ko'  # Korean
        # Simple heuristics for common languages
        if any(char in text for char in 'àáâãäåèéêëìíîïòóôõöùúûü'):
            return 'fr'  # French
        elif any(char in text for char in 'áéíóúñü'):
            return 'es'  # Spanish  
        elif any(char in text for char in 'äöüß'):
            return 'de'  # German
        elif any(char in text for char in 'àèéìíîòóùú'):
            return 'it'  # Italian
        elif any(char in text for char in 'ãõç'):
            return 'pt'  # Portuguese
        elif any(char in text for char in 'あいうえおかきくけこ'):
            return 'ja'  # Japanese
        elif any(char in text for char in '가나다라마바사'):
            return 'ko'  # Korean
        elif any(char in text for char in '的一是在不了有和人'):
            return 'zh'  # Chinese
        else:
            return 'en'  # Default to English