# Chat Service Flowmap

This document details the step-by-step flow of the chat service, focusing on the backend processing within `ChatView` and the response generation pipeline.

## 1. Backend Processing Flow (ChatView)

### 1.1 Request Reception
```
POST /api/chat/ → ChatView.post() → Parse request data:
- query/question (required)
- session_id (auto-generated if not provided)
- lang (default: "en-US")
- assist_name (default: "ada")
- input_type (0=text, 1=voice)
```

### 1.2 Session Management
```
Parse session_id → Extract session_info:
- ip_address
- user_agent  
- country
- timezone
- Generate user_message_id
```

### 1.3 User Message Logging
```
Log user message to vector database:
- message_type='user'
- content=query
- session_id, ip_address, user_agent, lang, assist_name
```

## 2. Response Generation Pipeline

### 2.1 Cache Lookup (First Priority)
```
vector_qa_cache.get_cached_response(query, assist_name, lang)
↓ Found?
Yes →
  - Log cache access statistics
  - If cached_response.lang != target_lang:
    - Call translation_service.translate_text(cached_response.answer, target_lang)
  - Return translated/cached response
No → Proceed to Question Bank
```

### 2.2 Question Bank Lookup (Second Priority)
```
QuestionBankService.find_answer(query, threshold=0.85)
↓ Found?
Yes → 
  - Set is_from_question_bank=True
  - Add product recommendations if applicable
  - If question_bank_answer.lang != target_lang:
    - Call translation_service.translate_text(question_bank_answer.answer, target_lang)
  - Log as message_type='questionbank'
  - Return response

No → Proceed to Ada Knowledge Base
```

### 2.3 Ada Knowledge Base (Fallback)
```
ask_ada_chatbot(query, chatbot_type, lang, session_id)
↓
- Search Ada knowledge base (vector_db.search_ada_knowledge)
- Generate response using ChatOpenAI (gpt-4o-mini)
- Add product recommendations
- Format text
- If ada_response.lang != target_lang:
  - Call translation_service.translate_text(ada_response.answer, target_lang)
- Cache response for future use
- Log as message_type='bot'
- Return response
```

## 3. Response Processing

### 3.1 Translation Logic
```
translation_service.translate_text(text, target_language)
↓
- Input: text (str), target_language (str)
- Process:
  1. Map target_language (e.g., 'en-US') to 2-letter ISO code (e.g., 'en').
  2. Call GoogleTranslator.translate(text, target=iso_code).
  3. Log translation result or failure.
- Output: translated_text (str)
```

### 3.1.1 Language Detection Flow
```
LanguageDetectionView.get() or translation_service.detect_language(text)
↓
- Input: text (str)
- Process:
  1. Attempt _detect_language_openai(text) using gpt-4o-mini.
  2. If OpenAI fails or returns 'unknown', fallback to _detect_language_by_patterns(text).
     - _detect_language_by_patterns checks for language-specific indicators (special characters) and common words.
     - Scores languages based on matches.
     - Returns the language with the highest score, or 'en' if no patterns match.
- Output: detected_language_iso_code (str, e.g., 'en', 'es')
```

### 3.2 Bot Response Logging
```
vector_db.add_chat_message_log(
  message_type='cache'|'questionbank'|'bot',
  content=answer,
  query=original_query,
  response_time=calculated_time,
  is_from_question_bank=True|False,
  question_bank_id=if_applicable,
  question_bank_score=similarity_score,
  is_from_ada_knowledgebase=True|False,
  ada_knowledge_id=if_applicable,
  ada_knowledge_score=if_applicable
)
```

## 4. Final Response Delivery

### 4.1 Response Object Structure
```json
{
  "answer": "translated_response",
  "session_id": "session_id",
  "message_id": "generated_message_id", 
  "cached": true|false,
  "is_from_question_bank": true|false,
  "question_bank_id": "id_if_applicable",
  "question_bank_score": similarity_score,
  "lang": "target_language",
  "assist_name": "assistant_name",
  "query": "original_query"
}
```