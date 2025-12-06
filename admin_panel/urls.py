from django.urls import path
from . import views
from .vector_admin import VectorCacheAdmin
from .question_bank_admin import question_bank_admin

# Create an instance of the vector admin
vector_admin = VectorCacheAdmin()

app_name = 'admin_panel'

urlpatterns = [
    path('login/', views.admin_login, name='admin_login'),
    path('logout/', views.admin_logout, name='admin_logout'),
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('chat-messages/', views.chat_messages, name='admin_chat_messages'),
    path('documents/', views.documents, name='admin_documents'),
    path('users/', views.users, name='admin_users'),
    path('settings/', views.settings, name='admin_settings'),
         path('cache/', vector_admin.cache_list_view, name='vector_cache_list'),
     path('cache/stats/', vector_admin.stats_view, name='vector_stats'),
    path('cache/actions/', vector_admin.cache_actions_view, name='vector_cache_actions'),
    path('question-bank/', question_bank_admin.list_view, name='question_bank_list'),
    path('question-bank/detail/', question_bank_admin.detail_view, name='question_bank_detail'),
    path('question-bank/add/', question_bank_admin.add_view, name='question_bank_add'),
    path('question-bank/delete/', question_bank_admin.delete_view, name='question_bank_delete'),
    path('question-bank/export/', question_bank_admin.export_view, name='question_bank_export'),
    path('question-bank/import/', question_bank_admin.import_view, name='question_bank_import'),
    path('question-bank/feedback/', question_bank_admin.feedback_view, name='question_bank_feedback'),
    path('question-bank/regenerate/', question_bank_admin.regenerate_view, name='question_bank_regenerate'),
    path('question-bank/generate-answer/', question_bank_admin.generate_answer_view, name='question_bank_generate_answer'),
    path('question-bank/tasks/', question_bank_admin.get_upload_tasks, name='question_bank_tasks'),
    path('question-bank/task/<int:task_id>/', question_bank_admin.get_task_status, name='question_bank_task_status'),
    path('question-bank/task/<int:task_id>/retry/', question_bank_admin.retry_task, name='question_bank_task_retry'),
    
    # Task Monitoring
    path('task-monitoring/', views.task_monitoring, name='task_monitoring'),
]