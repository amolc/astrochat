from django.apps import AppConfig


class ChatbotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'chatbot'

    def ready(self):
        from chatbot.vector_service import vector_db
        # Explicitly call _initialize to ensure the singleton is set up
        vector_db._initialize()
