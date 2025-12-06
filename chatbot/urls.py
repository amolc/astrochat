from django.urls import path, include
from chatbot.views import ChatView, ChatHistoryView, chat_interface, TTSView, ElevenLabsTTSView, FeedbackView, TranscriptionView, ProductRecommendationView, LanguageDetectionView, GeolocationView, QuestionBankStatusView, QuestionBankSeedView

app_name = "chatbot"

urlpatterns = [
    path("", chat_interface, name="chat_interface"),
    path("api/chat/", ChatView.as_view()),
    path("api/chat/history/<str:session_id>/", ChatHistoryView.as_view(), name="chat_history"),
    path("api/tts/", TTSView.as_view(), name="text_to_speech"),
    path("api/tts/elevenlabs/", ElevenLabsTTSView.as_view(), name="elevenlabs_tts"),
    path("api/feedback/", FeedbackView.as_view(), name="feedback"),
    path("api/transcribe/", TranscriptionView.as_view(), name="transcribe_audio"),
    path("api/detect-language/", LanguageDetectionView.as_view(), name="detect_language"),
    path("api/recommendations/", ProductRecommendationView.as_view(), name="product_recommendations"),
    path("api/geolocation/", GeolocationView.as_view(), name="geolocation"),
    path("api/qb/status/", QuestionBankStatusView.as_view(), name="question_bank_status"),
    path("api/qb/seed/", QuestionBankSeedView.as_view(), name="question_bank_seed"),
]
