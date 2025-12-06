# Google Speech-to-Text Integration

This document explains how to use the new Google Speech-to-Text functionality added to the transcription service.

## Overview

The `TranscriptionService` class now includes a new method `transcribe_audio_google()` that uses Google Cloud Speech-to-Text API for speech recognition and language detection.

## Features

- **High Accuracy**: Uses Google's latest speech recognition models
- **Multiple Language Support**: Supports multiple languages with automatic detection
- **Enhanced Models**: Uses enhanced models for better accuracy
- **Automatic Punctuation**: Enables automatic punctuation and spoken punctuation
- **Confidence Scoring**: Provides confidence scores for transcriptions

## Setup Instructions

### 1. Google Cloud Setup

1. **Create a Google Cloud Project** (if you don't have one)
2. **Enable the Speech-to-Text API**:
   ```bash
   gcloud services enable speech.googleapis.com
   ```
3. **Create Service Account**:
   ```bash
   gcloud iam service-accounts create speech-to-text
   ```
4. **Grant Permissions**:
   ```bash
   gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
     --member="serviceAccount:speech-to-text@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
     --role="roles/cloudspeech.serviceAgent"
   ```
5. **Create and Download Credentials**:
   ```bash
   gcloud iam service-accounts keys create ~/speech-to-text-key.json \
     --iam-account=speech-to-text@YOUR_PROJECT_ID.iam.gserviceaccount.com
   ```

### 2. Environment Setup

Set the Google Application Credentials environment variable:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/speech-to-text-key.json"
```

Or add it to your `.env` file:
```
GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/speech-to-text-key.json
```

### 3. Install Dependencies

The Google Cloud Speech-to-Text library has been added to `requirements.txt`. Install it with:

```bash
pip install google-cloud-speech>=2.21.0
```

## Usage

### Basic Usage

```python
from chatbot.transcription_service import TranscriptionService

# Initialize the service
service = TranscriptionService()

# Transcribe audio with language detection
with open('audio.webm', 'rb') as audio_file:
    audio_file.name = 'audio.webm'
    result = service.transcribe_audio_google(audio_file, include_language=True)
    
    print(f"Text: {result['text']}")
    print(f"Language: {result['language']}")
```

### Without Language Detection

```python
# Transcribe audio without language detection
text = service.transcribe_audio_google(audio_file, include_language=False)
print(f"Text: {text}")
```

## Supported Audio Formats

Google Speech-to-Text supports the following formats:
- **WEBM** (with Opus codec) - Recommended for web applications
- **WAV** (Linear16, MULAW, ALAW)
- **FLAC** (Free Lossless Audio Codec)
- **MP3** (MPEG Layer III)
- **M4A** (AAC codec)
- **OGG** (Opus, Vorbis)

## Language Detection

The service includes a basic language detection algorithm that identifies:
- **English** (en) - Default
- **French** (fr)
- **Spanish** (es)
- **German** (de)
- **Italian** (it)
- **Portuguese** (pt)
- **Japanese** (ja)
- **Korean** (ko)
- **Chinese** (zh)

For production use, consider integrating Google Cloud Translation API for more accurate language detection.

## Configuration Options

The Google Speech-to-Text configuration includes:

```python
config = speech.RecognitionConfig(
    encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
    sample_rate_hertz=48000,
    language_code="en-US",
    alternative_language_codes=["es-ES", "fr-FR", "de-DE", "it-IT", "pt-BR", "ja-JP", "ko-KR", "zh-CN"],
    enable_automatic_punctuation=True,
    enable_spoken_punctuation=True,
    model="latest_long",
    use_enhanced=True,
)
```

## Error Handling

The service includes comprehensive error handling:

```python
try:
    result = service.transcribe_audio_google(audio_file)
except Exception as e:
    print(f"Transcription failed: {str(e)}")
```

## Testing

A test script is provided at `/Users/amolc/2025/ivybears-chatbot/test_google_stt.py`:

```bash
python test_google_stt.py
```

## Integration with Existing System

The Google STT function can be integrated into the existing transcription views by modifying the `TranscriptionView` in `chatbot/views.py`:

```python
# In TranscriptionView.post()
try:
    # Use Google STT instead of OpenAI Whisper
    result = TranscriptionService().transcribe_audio_google(audio_file, include_language=True)
    
    return JsonResponse({
        'transcribed_text': result['text'],
        'detected_language': result['language']
    })
except Exception as e:
    return JsonResponse({'error': str(e)}, status=500)
```

## Cost Considerations

Google Speech-to-Text pricing:
- **Standard Model**: $0.006 USD per 15 seconds
- **Enhanced Model**: $0.009 USD per 15 seconds
- **Premium Model**: $0.018 USD per 15 seconds

Monitor your usage to control costs.

## Security Notes

1. **Never commit credentials** to version control
2. **Use environment variables** for sensitive information
3. **Rotate service account keys** regularly
4. **Use least-privilege IAM roles**
5. **Enable audit logging** for API usage

## Troubleshooting

### Common Issues

1. **"Permission denied" errors**: Check IAM roles and credentials
2. **"API not enabled"**: Ensure Speech-to-Text API is enabled in your project
3. **"Invalid audio format"**: Verify audio encoding matches the configuration
4. **"No results returned"**: Check audio quality and format

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Migration from OpenAI Whisper

To switch from OpenAI Whisper to Google STT in your application:

1. Set up Google Cloud credentials
2. Replace `transcribe_audio()` calls with `transcribe_audio_google()`
3. Handle the different response formats if needed
4. Update error handling for Google-specific errors

The Google STT service provides more accurate results and better language support compared to Whisper, especially for non-English languages.