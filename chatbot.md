# Chatbot Message Flow Documentation

This document outlines the server-side steps involved in processing a chat message, from the initial `getchat` message to the final Text-to-Speech (TTS) response. This detailed flow is intended for testing and debugging purposes.

## 1. Frontend Initiates Chat Request

- The frontend (e.g., `frontend/reg/ai.js`) sends a POST request to the backend's `/api/chat/` endpoint.
- This request typically includes the user's message, assistant name, and target language.

## 2. Backend `ChatView` (chatbot/views.py) - Entry Point

- The `ChatView` class in `chatbot/views.py` handles the incoming chat request.
- **Request Reception**: The `post` method receives the user's query.
- **Language Detection**: If the target language is not provided, the system attempts to detect it.
- **Session Management**: A `session_id` and `user_message_id` are generated or retrieved.
- **Client Info Logging**: User messages are logged to a vector database.
- **Cache Lookup**: The system checks for a cached response for the current query.

## 3. `ChatView` - Handling Cached Responses

- If a cached response is found:
    - **Cache Access Statistics**: Cache access is logged.
    - **Bot Response Logging**: The cached bot response is logged to the vector database.
    - **Translation**: The cached answer is translated if it doesn't match the target language.
    - **Response Language Determination**: The response language is determined from the cache entry.
    - **Return Response**: The translated cached response is returned to the frontend.

## 4. `ChatView` - Handling No Cached Responses

- If no cached response is found:
    - **Question Bank Check**: The system first checks a "question bank" for a predefined answer.
    - **Product Recommendations**: If applicable, product recommendations are added.
    - **Unified AI Service Call**: If no answer is found in the question bank, `ask_ada_chatbot` is called to generate a response.
    - **Response Time Calculation**: The time taken to generate the response is calculated.
    - **Translation**: The generated answer is translated if it doesn't match the target language.
    - **Bot Response Logging**: The bot's response is saved to a vector database.
    - **Caching**: The response is cached for future use.
    - **Return Response**: A `Response` object is returned to the frontend, containing the translated answer, session and message IDs, caching status, question bank details, language, assist name, and original query.

## 5. Frontend `getAudio` (frontend/reg/ai.js) - TTS Request Initiation

- The frontend's `getAudio` function in `frontend/reg/ai.js` is responsible for initiating the Text-to-Speech (TTS) process.
- It constructs a POST request to the backend's `/api/tts/` endpoint.
- The request body includes the text to be synthesized, language, assist name, session ID, and input type.

## 6. Backend `TTSView` (chatbot/views.py) - TTS Processing

- The `TTSView` class in `chatbot/views.py` handles the incoming TTS request.
- **Request Parsing and Validation**: Extracts text, language, voice, and other flags from the request. Validates text length and auto-enables streaming for longer texts.
- **Caching**: Checks for a cached version of the audio.
- **Audio Generation (Non-Streaming)**: If no cached audio is found and it's not a streaming request, it cleans the text using `_clean_html_from_text` and then calls `google_tts_service.synthesize_speech`.
- **Audio Generation (Streaming)**: For streaming requests, it uses `self._generate_streaming_audio`.
- **Caching Results**: The generated audio is cached for future use.
- **Returning Response**: Returns the audio content (base64 encoded) along with relevant metadata and performance metrics.
- **Error Handling**: Includes error handling for various issues during TTS processing.

## 7. `GoogleTTSService` (chatbot/tts_service.py) - Google TTS API Interaction

- The `GoogleTTSService` class in `chatbot/tts_service.py` is responsible for interacting with the Google Text-to-Speech API.
- **Voice Selection**: Determines the appropriate Google voice based on language code and `assist_name`.
- **Request Body Construction**: Builds the request payload for the Google TTS API.
- **API Call**: Makes a POST request to the Google TTS API using the constructed request body and API key.
- **Response Handling**: Processes the API response, logs success or error, and returns the audio content (base64 encoded) or an error message.

## 8. Frontend Audio Playback (frontend/reg/tts-backup.js)

- The `tts-backup.js` file on the frontend handles the playback of the received audio content.
- **Audio Buffer Queue**: Manages a queue of audio buffers for seamless playback.
- **Audio Element Management**: Creates or reuses an audio element for playback.
- **iOS Safari Handling**: Includes specific logic to handle autoplay restrictions on iOS Safari.
- **Event Listeners**: Sets up event listeners for audio `ended` and `error` events to manage playback flow and error handling.