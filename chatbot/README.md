# IvyBears Chatbot Service

## Overview
The IvyBears Chatbot Service is a sophisticated conversational AI system that processes user queries through multiple layers of response generation. The system integrates vector-based caching, a question bank for common queries, and multiple AI service backends to provide fast, accurate responses.

## System Architecture

### Core Components
- **ChatView**: Main entry point for processing user queries
- **VectorCacheService**: Semantic similarity-based caching system
- **QuestionBankService**: Pre-defined Q&A pairs for common questions
- **AI Services**:
  - `ask_nuno_chatbot`: Primary chatbot service
  - `ask_ada_chatbot`: Alternative chatbot with language support
  - `ask_reg_chatbot`: Specialized chatbot service
  - `ask_ada_chatbot`: Default service (formerly ask_chatbot)

### Data Storage
- **Qdrant Vector Database**: Stores embeddings for:
  - Chat message logs
  - Cached responses
  - Question bank entries

## Query Processing Flow

1. **User Query Received**
   - Frontend sends POST request to `/api/chat/`
   - Request includes: query, session_id, assist_name, language

2. **Initial Processing**
   - Extract query parameters
   - Log user message to vector database

3. **Response Generation Pipeline**
   - **Vector Cache Check**
     - Look for semantically similar previous queries
     - If found, return cached response immediately
   
   - **Question Bank Check** (if no cache hit)
     - Search for matching questions in pre-defined Q&A pairs
     - If found, use the pre-defined answer
   
   - **AI Service Call** (if no question bank match)
     - Route to appropriate AI service based on assist_name
     - Generate new response

4. **Response Processing**
   - Calculate response time
   - Log bot response to vector database
   - Cache new responses for future use
   - Return answer to frontend

5. **Feedback Handling**
   - User can provide thumbs up/down feedback
   - Updates feedback in vector database
   - For question bank answers, updates feedback counts
   - For negative feedback, invalidates cache entries

## Integration Points

### Frontend Integration
- POST requests to `/api/chat/` endpoint
- Response format includes:
  ```json
  {
    "answer": "Response text",
    "session_id": "unique-session-id",
    "message_id": "unique-message-id",
    "cached": false,
    "from_question_bank": true,
    "question_bank_id": "question-id",
    "similarity_score": 0.95
  }
  ```

### Feedback API
- POST requests to feedback endpoint
- Required parameters:
  - message_id: ID of the message
  - feedback: "thumbs_up" or "thumbs_down"
  - question_bank_id: (optional) ID of question bank entry

## Development and Maintenance

### Adding to Question Bank
Use the QuestionBankService to add new Q&A pairs:
```python
from chatbot.question_bank_service import QuestionBankService

question_bank = QuestionBankService()
question_bank.add_question(
    question="What are your hours?",
    answer="We are open Monday to Friday, 9am to 5pm.",
    category="General",
    tags=["hours", "schedule", "timing"]
)
```

### Importing Questions in Bulk
Use the import script to add multiple questions:
```bash
python scripts/import_questions_to_qdrant.py --file questions.txt
```

### Performance Monitoring
- Response times are logged for all bot messages
- Cache hit rates can be monitored
- Question bank usage statistics are available