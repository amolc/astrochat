# IvyBears Chatbot

## Project Description
This project implements an AI-powered chatbot for IvyBears, featuring voice transcription and interactive chat capabilities. Users can interact with the chatbot via text input or by speaking, with their audio being transcribed and processed to generate relevant responses.

## Key Features
*   **Voice Transcription**: Converts spoken audio into text using the Whisper API (or a similar service).
*   **Chatbot Interaction**: Processes user queries and generates intelligent responses.
*   **Dynamic UI Updates**: Real-time display of user and bot messages, including typing indicators.
*   **AR Loader**: (Currently under development/debugging) A loading mechanism for Augmented Reality assets.

## Technology Stack
*   **Frontend**: HTML, CSS, JavaScript (jQuery)
*   **Backend**: Python (Django - inferred from project structure), potentially other services for transcription and chatbot logic.
*   **APIs**: OpenAI Whisper API (for transcription), potentially other AI/chatbot APIs.

## Data Flow: `transcribeAudio` to Chatbot Response

1.  **`transcribeAudio(audioBlob, service = 'whisper')` is called**:
    *   Receives `audioBlob` (raw audio data) and `service` (defaulting to 'whisper').

2.  **Audio Data Preparation**:
    *   Creates a `FormData` object.
    *   Converts `audioBlob` into a `typedBlob` with the correct MIME type (`audio/mp4` for iOS, `audio/webm` for other browsers) and filename.
    *   Appends `typedBlob` as 'file' and `service` as 'service' to the `formData`.

3.  **Transcription Request to Backend**:
    *   Sends a `fetch` request to the backend endpoint `api_url + 'api/transcribe/'` using the `POST` method, with `formData` as the body.

4.  **Backend Processing and Response**:
    *   The backend transcribes the audio using the specified service and detects the language.
    *   The backend returns a JSON response containing `transcribed_text` and `detected_language`.

5.  **Client-Side Processing of Transcription**:
    *   The `transcribeAudio` function receives and parses the JSON response.
    *   Logs `data.transcribed_text` and `data.detected_language` to the console.

6.  **Update Chat Input**:
    *   The `chatInput.value` is set to `data.transcribed_text`, making the transcribed text visible in the chat input field.

7.  **Store Detected Language**:
    *   The `data.detected_language` is stored in the `transcriptLanguage` variable.

8.  **Trigger Chatbot Send Action**:
    *   `$("#send-btn").trigger("click");` is executed, simulating a click on the "Send" button.

9.  **`sendMessage` Function (triggered by `#send-btn` click)**:
    *   Retrieves the user message from `chatInput.value` (the transcribed text).
    *   Calls `addMessage(userMessage, true);` to display the user's message in the chat.
    *   Clears the `chatInput`.
    *   Shows a typing indicator (`showTypingIndicator();`).
    *   Constructs a `fetch` request to the chatbot backend (likely `api_url + 'chatbot/chat/'`).
    *   The request body includes the `user_message`, `assist_name`, and `session_id`.

10. **Chatbot Response Generation**:
    *   The chatbot backend processes the transcribed text and generates a response.

11. **Display Chatbot Response**:
    *   Upon receiving a successful response from the chatbot backend, the `sendMessage` function hides the typing indicator (`hideTypingIndicator();`) and calls `addMessage(data.answer || '...', false, true);` to display the bot's response with a typewriter effect.
    *   Error handling is in place for network issues or API errors.
    *   Finally, it re-enables the `sendButton` and focuses on the `chatInput`.

