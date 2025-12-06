# IvyBears Chatbot Todo List

## High Priority Tasks

### 1. Create Products Collection for Translation Optimization
**Status**: Pending
**Priority**: High
**Description**: Create a collection called 'products' to store product information (name, description, benefits, language) to avoid repeated translation service calls.

**Details**:
- Collection name: `products`
- Fields to store:
  - `name` (product name)
  - `description` (product description)
  - `benefits` (product benefits)
  - `lang` (language code)
- Logic: Use translate service only when product is not found in collection
- Implementation location: Likely in `chatbot/vector_service.py` and `chatbot/ada_product_recommendations.py`

**Benefits**:
- Reduce translation API costs
- Improve response times
- Ensure consistent translations across sessions
- Better caching of localized product data

**Related Files**:
- `chatbot/vector_service.py` - Vector database operations
- `chatbot/ada_product_recommendations.py` - Product recommendation logic
- `chatbot/views.py` - Main chatbot logic

---

## Medium Priority Tasks

### 2. Add all Charon voice types by language
**Status**: Pending
**Priority**: Medium
**Description**: Implement male/female voices for each supported language and configure voice type mappings per language.

**Details**:
- Implement male/female voice variants for each supported language
- Configure voice type mappings per language (e.g., en-US-male, en-US-female, de-DE-male, de-DE-female)
- Create voice configuration file or database entries
- Ensure voice quality and natural pronunciation across languages

**Benefits**:
- Provide localized voice responses that match user's preferred language
- Enhance user experience with natural-sounding voices
- Support gender-specific voice preferences
- Improve accessibility for multilingual users

**Related Files**:
- `chatbot/voices.py` - Voice configuration and management
- `chatbot/tts_service.py` - Text-to-speech service implementation
- `chatbot/views.py` - Main chatbot logic for voice selection

### 3. Update voice selection logic
**Status**: Pending
**Priority**: Medium
**Description**: Modify voice selection to use appropriate Charon voice based on user language preference and ensure seamless language-voice matching.

**Details**:
- Update voice selection algorithm to consider user language preference
- Implement fallback logic for unsupported language-voice combinations
- Add user preference storage for voice type (male/female)
- Ensure smooth voice switching during conversations

**Benefits**:
- Personalized voice experience based on user preferences
- Consistent voice quality across different languages
- Reduced latency in voice response generation
- Better user engagement with preferred voice types

**Related Files**:
- `chatbot/views.py` - Chatbot request handling and voice selection
- `chatbot/services.py` - Business logic for voice processing
- `chatbot/cache_service.py` - Voice preference caching

### 4. Test voice playback
**Status**: Pending
**Priority**: Low
**Description**: Verify voice playback works correctly with different language configurations and test multilingual voice output.

**Details**:
- Test voice playback quality across all supported languages
- Verify male/female voice variants work correctly
- Test voice switching during active conversations
- Validate voice synchronization with text responses
- Performance testing for voice generation latency

**Benefits**:
- Ensure reliable voice functionality across all languages
- Identify and resolve voice quality issues
- Validate user experience consistency
- Confirm system stability under voice load

**Related Files**:
- Test scripts and voice testing utilities
- `chatbot/tests.py` - Unit tests for voice functionality
- Frontend JavaScript files for voice playback testing

### 5. Fix link formatting in product recommendations
**Status**: Pending
**Priority**: Medium
**Description**: Fix markdown link formatting issues in product recommendation responses, particularly in `ada_product_recommendations.py`.

**Details**:
- Review and fix markdown link formatting in `format_recommendations` method
- Ensure proper `[text](url)` syntax is maintained during translation
- Handle special cases like "our online store" link translation
- Test link formatting across different languages

**Benefits**:
- Ensure clickable links work properly in chatbot responses
- Maintain consistent link formatting across languages
- Improve user experience with functional product links
- Prevent broken links during translation process

**Related Files**:
- `chatbot/ada_product_recommendations.py` - Product recommendation logic with link formatting
- `chatbot/text_formatting_service.py` - Text formatting and link processing
- `chatbot/translation_service.py` - Translation service that may affect link formatting

---

## Completed Tasks

*None yet - add completed tasks here*

---

## Notes

*Add any additional notes or considerations here*