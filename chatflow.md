# Chatbot Data Flow

This document outlines the data flow from audio transcription through to the chatbot's response generation and display.

## Flow Map: Audio Recording, `transcribeAudio` to Chatbot Response

1.  **User Initiates Audio Recording**:
    *   A click event on an element with the class `startRecord` triggers the audio recording process.
    *   `startVoiceTimer()` is called.

2.  **Microphone Access and MediaRecorder Initialization**:
    *   `navigator.mediaDevices.getUserMedia({ audio: true })` is used to request microphone access and obtain an audio stream.
    *   A `MediaRecorder` instance is created with the audio stream and a `mimeType` (e.g., `audio/mp4` for Safari/iOS/macOS, `audio/webm` for others).
    *   `window.mediaRecorder.start()` begins the recording.

3.  **Audio Data Collection**:
    *   `mediaRecorder.ondataavailable` event listener collects audio data chunks into an `audioChunks` array.

4.  **Recording Stops and Audio Blob Creation**:
    *   `mediaRecorder.onstop` event listener is triggered when recording ends.
    *   The collected `audioChunks` are combined to create an `audioBlob` (e.g., `new Blob(audioChunks, { type: mimeType })`).

5.  **`transcribeAudio(audioBlob, service = 'whisper')` is called**:
    *   Receives the newly created `audioBlob` and `service` (defaulting to 'whisper').

6.  **Audio Data Preparation**:
    *   Creates a `FormData` object.
    *   Converts `audioBlob` into a `typedBlob` with the correct MIME type (`audio/mp4` for iOS, `audio/webm` for other browsers) and filename.
    *   Appends `typedBlob` as 'file' and `service` as 'service' to the `formData`.

7.  **Transcription Request to Backend**:
    *   Sends a `fetch` request to the backend endpoint `api_url + 'api/transcribe/'` using the `POST` method, with `formData` as the body.

8.  **Backend Processing and Response**:
    *   The backend transcribes the audio using the specified service and detects the language.
    *   The backend returns a JSON response containing `transcribed_text` and `detected_language`.

9.  **Client-Side Processing of Transcription**:
    *   The `transcribeAudio` function receives and parses the JSON response.
    *   Logs `data.transcribed_text` and `data.detected_language` to the console.

10. **Update Chat Input**:
    *   The `chatInput.value` is set to `data.transcribed_text`, making the transcribed text visible in the chat input field.

11. **Store Detected Language**:
    *   The `data.detected_language` is stored in the `transcriptLanguage` variable.

12. **Trigger Chatbot Send Action**:
    *   `$("#send-btn").trigger("click");` is executed, simulating a click on the "Send" button.

13. **Direct Chatbot Request**:
    *   The `sendMessage` function (triggered by `#send-btn` click) is called directly.
    *   The backend handles language detection automatically when the `lang` parameter is null or empty.
    *   No separate language detection API call is needed - the backend uses `translation_service.detect_language()` internally.

14. **`sendMessage` Function (triggered by `#send-btn` click)**:
    *   Retrieves the user message from `chatInput.value` (the transcribed text).
    *   Calls `addMessage(userMessage, true);` to display the user's message in the chat.
    *   Clears the `chatInput`.
    *   Shows a typing indicator (`showTypingIndicator();`).
    *   Calls `generateResponse` which in turn calls the `getChat` function to make the API request. The `getChat` function prepares the request body for the chatbot API call. The request body has the following structure:
        ```json
        {
          "query": "<sanitised message>",
          "assist_name": "Reg",
          "lang": "<ISO-639 code>",
          "session_id": "<uuid>",
          "input_type": "<0 for text, 1 for voice>"
        }
        ```
    *   The `getChat` function constructs a `fetch` request to the chatbot backend (likely `api_url + 'chatbot/chat/'`).
    *   The request body includes the `query` (user message), `assist_name`, `lang` (detected language), `session_id`, and `input_type`.

15. **Chatbot Response Generation (via `getChat` function)**:
    *   The `getChat` function handles the API call to the chatbot backend, which processes the user's query and generates a response.

16. **Display Chatbot Response (via `generateResponse` function)**:
    *   Upon receiving a successful response from the `getChat` function, the `generateResponse` function hides the typing indicator (`hideTypingIndicator();`), applies text formatting using `handleTextFormatting`, and then calls `animateMessageDisplay` to display the bot's response with a word-by-word animation.
    *   Error handling is in place within `getChat` and `generateResponse` for network issues or API errors.
    *   Finally, it re-enables the `sendButton` and focuses on the `chatInput`.

## Flow Map: Chatbot Response to Text-to-Speech (TTS)

16. **Chatbot Response Received and Processed**
    *   The `sendMessage` function receives the chatbot's text response (`data.answer`).
    *   This response is then passed to the `prefetchAudio` function for audio prefetching.

17. **Prefetch Audio for TTS (`prefetchAudio`)**
    *   The `prefetchAudio` function is called with the following parameters:
        *   `text`: The chatbot's response text.
        *   `lang`: The detected language of the response.
        *   `assist_name`: The name of the assistant (e.g., "Reg", "Ada", "Nuno").
    *   This function makes an API call to `getAudio` to fetch the audio data in advance.
    *   The pre-fetched audio data is then stored temporarily on the chat element (`incomingChatLi._preFetchedAudio`) for instant playback when the user clicks the speaker icon.

18. **TTS API Call (`getAudio`)**
    *   The `getAudio` function is responsible for making the actual API call to the backend TTS endpoint (e.g., `api_url + 'api/tts/'`).
    *   It constructs the request body using the `text`, `lang`, and `assist_name` parameters to get the appropriate audio.
    *   The `getAudio` function returns the base64 encoded audio data.

19. **Backend TTS Processing**
    *   The backend receives the text and language, and uses a TTS service (e.g., Google TTS) to generate audio.
    *   The backend can handle streaming and chunking of audio.

20. **Client-Side Audio Reception and Playback**
    *   The `getFullMessageAudio` function receives the `audioContent` (Base64 encoded audio) from the backend.
    *   This `audioContent` is then decoded and played back to the user.
    *   Performance metrics like `processing_time` and `chunk_times` might be logged.
    *   Error handling is in place for issues during audio generation or playback.