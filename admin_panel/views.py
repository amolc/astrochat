from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Document, AdminProfile
from django.contrib.auth.models import User
from django.db.models import Count, Avg
from django.utils import timezone
import uuid
from datetime import timedelta
from .forms import AdminAuthenticationForm
from chatbot.vector_service import vector_db
from admin_panel.tasks import process_text_file_upload, process_json_file_upload, process_training_data_task


def admin_logout(request):
    logout(request)
    return redirect('admin_panel:admin_login')

def admin_login(request):
    if request.method == 'POST':
        form = AdminAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('admin_panel:admin_dashboard')
        else:
            # Form is not valid, re-render with errors
            return render(request, 'admin_panel/login.html', {'form': form})
    else:
        form = AdminAuthenticationForm()
    return render(request, 'admin_panel/login.html', {'form': form})


@staff_member_required(login_url='admin_panel:admin_login')
def admin_dashboard(request):
    """Main admin dashboard view"""
    from datetime import datetime
    from django.utils.dateparse import parse_datetime
    
    # Get basic statistics
    total_users = User.objects.count()
    total_documents = Document.objects.count()
    
    # Fetch chat messages and sessions from vector DB
    all_chat_messages = vector_db.get_chat_history()  # Get all chat messages without session filter
    
    total_messages = len(all_chat_messages)
    
    # Calculate total sessions and recent sessions from chat messages
    session_ids = set()
    sessions_data = {}
    for msg in all_chat_messages:
        session_id = msg.get('session_id')
        timestamp_str = msg.get('timestamp')
        
        # Convert timestamp string to datetime object
        timestamp = None
        if timestamp_str:
            try:
                timestamp = parse_datetime(timestamp_str)
                if not timestamp:
                    # Try parsing as ISO format if parse_datetime fails
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                timestamp = None
        
        if session_id:
            session_ids.add(session_id)
            if session_id not in sessions_data:
                sessions_data[session_id] = {
                    'session_id': session_id,
                    'started_at': timestamp,
                    'total_messages': 0,
                    'user_ip': msg.get('ip_address', 'Unknown')
                }
            sessions_data[session_id]['total_messages'] += 1
            # Update started_at if we have a valid timestamp
            if timestamp:
                if not sessions_data[session_id]['started_at'] or timestamp < sessions_data[session_id]['started_at']:
                    sessions_data[session_id]['started_at'] = timestamp

    total_sessions = len(session_ids)
    
    # Convert message timestamps to datetime objects for template use
    processed_messages = []
    for msg in all_chat_messages:
        processed_msg = msg.copy()
        timestamp_str = msg.get('timestamp')
        if timestamp_str:
            try:
                timestamp = parse_datetime(timestamp_str)
                if not timestamp:
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                processed_msg['timestamp'] = timestamp
            except (ValueError, AttributeError):
                processed_msg['timestamp'] = None
        processed_messages.append(processed_msg)
    
    # Convert session started_at to datetime objects and sort by started_at (most recent first)
    processed_sessions = []
    for session in sessions_data.values():
        # Only include sessions with valid datetime objects
        if session['started_at'] and isinstance(session['started_at'], datetime):
            processed_sessions.append(session)
    
    recent_sessions = sorted(
        processed_sessions, 
        key=lambda x: x.get('started_at', datetime.min), 
        reverse=True
    )[:10]
    
    # Sort messages by timestamp (most recent first)
    recent_messages = sorted(
        [m for m in processed_messages if m.get('timestamp') and isinstance(m.get('timestamp'), datetime)], 
        key=lambda x: x.get('timestamp', datetime.min), 
        reverse=True
    )[:10]
    
    # Vector cache statistics
    vector_stats = {}
    try:
        from chatbot.vector_cache_service import VectorCacheService
        cache_service = VectorCacheService()
        
        # Get cache statistics using the correct method
        cache_stats = cache_service.get_cache_stats()
        
        vector_stats = {
            'total_cached_entries': cache_stats.get('total_cached_entries', 0),
            'cache_hit_rate': 0,  # This would need to be calculated separately
            'avg_response_time': cache_stats.get('avg_cache_response_time', 0),
            'total_cache_hits': cache_stats.get('total_cache_hits', 0),
            'entries_by_assistant': cache_stats.get('entries_by_assistant', {}),
            'entries_by_language': cache_stats.get('entries_by_language', {}),
            'unique_sessions_served': cache_stats.get('unique_sessions_served', 0),
            'cache_efficiency': cache_stats.get('cache_efficiency', {}),
        }
    except Exception as e:
        vector_stats = {
            'error': f'Unable to load vector cache statistics: {str(e)}',
            'total_cached_entries': 0,
            'cache_hit_rate': 0,
            'avg_response_time': 0,
            'total_cache_hits': 0,
        }
    
    context = {
        'title': 'Admin Dashboard',
        'total_users': total_users,
        'total_documents': total_documents,
        'total_sessions': total_sessions,
        'total_messages': total_messages,
        'recent_sessions': recent_sessions,
        'recent_messages': recent_messages,
        'vector_stats': vector_stats,
    }
    
    return render(request, 'admin_panel/dashboard.html', context)


@staff_member_required(login_url='admin_panel:admin_login')
def chat_messages(request):
    """Chat messages management view - shows all messages individually"""
    from datetime import datetime
    # Get filter parameters
    session_filter = request.GET.get('session', '')
    message_type_filter = request.GET.get('type', '')
    message_id_filter = request.GET.get('message_id', '')
    query_filter = request.GET.get('query', '')
    
    # Initialize default values
    messages = []
    all_session_ids = []
    all_message_types = []
    error_message = None
    
    try:
        # Fetch all chat messages from the vector database
        all_chat_messages = vector_db.get_chat_history()  # Remove explicit session_id=None
        
        # Apply filters
        filtered_messages = all_chat_messages
        
        if session_filter:
            filtered_messages = [msg for msg in filtered_messages if msg.get('session_id', '').lower().find(session_filter.lower()) != -1]

        if query_filter:
            qf = query_filter.strip().lower()
            filtered_messages = [
                msg for msg in filtered_messages
                if (msg.get('query') and qf in str(msg.get('query')).lower())
                or (msg.get('content') and qf in str(msg.get('content')).lower())
            ]

        if message_id_filter:
            # First, attempt an exact lookup when the filter looks like a UUID.
            mid_raw = message_id_filter.strip()
            mid_lower = mid_raw.lower()
            exact_record = None
            try:
                # Validate UUID format; raises ValueError if not a UUID
                uuid.UUID(mid_raw)
                exact_record = vector_db.get_chat_message_log(mid_raw)
            except Exception:
                exact_record = None

            if exact_record:
                # If we found a precise record by ID, optionally apply other filters to it
                candidate = exact_record
                include = True
                if session_filter:
                    include = include and (candidate.get('session_id', '').lower().find(session_filter.lower()) != -1)
                if message_type_filter:
                    include = include and (candidate.get('message_type') == message_type_filter)
                filtered_messages = [candidate] if include else []
            else:
                # Fallback to case-insensitive substring matching across message_id, original_message_id, and session_id
                filtered_messages = [
                    msg for msg in filtered_messages
                    if (msg.get('message_id', '') and mid_lower in str(msg.get('message_id')).lower())
                    or (msg.get('original_message_id', '') and mid_lower in str(msg.get('original_message_id')).lower())
                    or (msg.get('session_id', '') and mid_lower in str(msg.get('session_id')).lower())
                ]
        
        if message_type_filter:
            filtered_messages = [msg for msg in filtered_messages if msg.get('message_type') == message_type_filter]
        
        # Sort messages by start_time (newest first), fallback to timestamp.
        # Normalize possible mixed types (string, float, datetime) to datetime for robust ordering.
        def _parse_dt(val):
            if val is None:
                return None
            try:
                if isinstance(val, datetime):
                    return val
                if isinstance(val, (int, float)):
                    return datetime.fromtimestamp(float(val))
                s = str(val).strip()
                # Handle possible ISO strings with 'Z' or naive 'YYYY-MM-DD HH:MM:SS'
                try:
                    return datetime.fromisoformat(s.replace('Z', '+00:00'))
                except Exception:
                    try:
                        return datetime.strptime(s, '%Y-%m-%d %H:%M:%S')
                    except Exception:
                        return None
            except Exception:
                return None

        def _sort_key(x):
            st = _parse_dt(x.get('start_time'))
            ts = _parse_dt(x.get('timestamp'))
            # Use priority tuple to prefer start_time over timestamp
            if st:
                return (0, st)
            if ts:
                return (1, ts)
            return (2, datetime.min)

        messages = sorted(filtered_messages, key=_sort_key, reverse=True)
        
        # Get unique session IDs for filter dropdown
        all_session_ids = sorted(list(set([msg.get('session_id') for msg in all_chat_messages if msg.get('session_id')])))
        
        # Get unique message types for filter dropdown
        all_message_types = sorted(list(set([msg.get('message_type') for msg in all_chat_messages if msg.get('message_type')])))
        
        # Calculate total unique sessions from filtered messages
        unique_sessions = len(set([msg.get('session_id') for msg in messages if msg.get('session_id')]))
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error loading chat messages from vector database: {e}")
        error_message = f"Unable to load chat messages: {str(e)}"
        unique_sessions = 0
        # Provide default message types when database is not available
        all_message_types = ['user', 'bot', 'cache', 'questionbank']
    
    # Prepare context for template
    context = {
        'title': 'Chat Messages',
        'messages': messages,
        'total_messages': len(messages),
        'total_sessions': unique_sessions,
        'all_session_ids': all_session_ids,
        'all_message_types': all_message_types,
        'current_session_filter': session_filter,
        'current_type_filter': message_type_filter,
        'current_message_id_filter': message_id_filter,
        'current_query_filter': query_filter,
        'error_message': error_message,
    }
    
    return render(request, 'admin_panel/chat_messages.html', context)


@staff_member_required(login_url='admin_panel:admin_login')
def task_monitoring(request):
    """File upload task monitoring dashboard with file upload functionality"""
    from .models import FileUploadTask
    from django.db.models import Count, Q
    import os
    import hashlib
    from django.conf import settings
    from .tasks import process_text_file_upload, process_json_file_upload, process_directory_task
    
    # Handle directory processing if POST request with directory mode
    if request.method == 'POST' and request.POST.get('processing_mode') == 'directory':
        try:
            directory_path = request.POST.get('directory_path', '').strip()
            
            if not directory_path:
                messages.error(request, "Directory path is required for directory processing")
                return redirect('admin_panel:task_monitoring')
            
            # Validate directory exists
            if not os.path.exists(directory_path):
                messages.error(request, f"Directory does not exist: {directory_path}")
                return redirect('admin_panel:task_monitoring')
            
            if not os.path.isdir(directory_path):
                messages.error(request, f"Path is not a directory: {directory_path}")
                return redirect('admin_panel:task_monitoring')
            
            # Create directory processing task record
            upload_task = FileUploadTask.objects.create(
                original_filename="",  # Not applicable for directory processing
                file_path="",  # Not applicable for directory processing
                directory_path=directory_path,
                file_size=0,  # Will be calculated during processing
                processing_type='directory',
                status='pending',
                total_items=0,
                processed_items=0,
                success_count=0,
                error_count=0,
                uploaded_by=request.user
            )
            
            # Start directory processing task
            task = process_directory_task.delay(upload_task.id)
            
            # Update task with Celery task ID
            upload_task.celery_task_id = task.id
            upload_task.save(update_fields=['celery_task_id'])
            
            messages.success(request, f"Directory processing queued successfully! Task ID: {upload_task.id}. Processing will begin shortly.")
            return redirect('admin_panel:task_monitoring')
            
        except Exception as e:
            messages.error(request, f"Error processing directory: {str(e)}")
            return redirect('admin_panel:task_monitoring')
    
    # Handle file upload if POST request
    elif request.method == 'POST' and request.FILES.get('upload_file'):
        try:
            upload_file = request.FILES.get('upload_file')
            processing_type = request.POST.get('processing_type', 'text')
            
            if not upload_file:
                messages.error(request, "No file provided for upload")
                return redirect('admin_panel:task_monitoring')
            
            # Validate file type
            file_name = upload_file.name.lower()
            if not (file_name.endswith('.txt') or file_name.endswith('.json') or file_name.endswith('.csv')):
                messages.error(request, "Unsupported file format. Please upload a JSON, CSV, or TXT file.")
                return redirect('admin_panel:task_monitoring')
            
            # Create unique filename
            timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
            file_hash = hashlib.md5(upload_file.read()).hexdigest()[:8]
            upload_file.seek(0)  # Reset file pointer
            
            safe_filename = f"{timestamp}_{file_hash}_{upload_file.name}"
            
            # Determine destination directory
            dest_dir = os.path.join(settings.DATA_DIR, 'uploads', 'queued')
            os.makedirs(dest_dir, exist_ok=True)
            
            # Save file to data directory
            file_path = os.path.join(dest_dir, safe_filename)
            with open(file_path, 'wb+') as destination:
                for chunk in upload_file.chunks():
                    destination.write(chunk)
            
            # Create upload task record
            upload_task = FileUploadTask.objects.create(
                original_filename=upload_file.name,
                file_path=file_path,
                file_size=upload_file.size,
                file_hash=file_hash,
                processing_type=processing_type,
                status='pending',
                total_items=0,
                processed_items=0,
                success_count=0,
                error_count=0,
                uploaded_by=request.user
            )
            
            # Start Celery task based on file type
            if processing_type == 'text':
                task = process_text_file_upload.delay(upload_task.id)
            elif processing_type == 'json':
                task = process_json_file_upload.delay(upload_task.id)
            elif processing_type == 'training_data':
                task = process_training_data_task.delay(upload_task.id)
            else:
                # For CSV, mark as failed for now
                upload_task.mark_as_failed("CSV processing not yet implemented")
                messages.error(request, "CSV processing not yet implemented. Please use text, JSON, or training data format.")
                return redirect('admin_panel:task_monitoring')
            
            # Update task with Celery task ID
            upload_task.celery_task_id = task.id
            upload_task.save(update_fields=['celery_task_id'])
            
            messages.success(request, f"File upload queued successfully! Task ID: {upload_task.id}. Processing will begin shortly.")
            return redirect('admin_panel:task_monitoring')
            
        except Exception as e:
            messages.error(request, f"Error uploading file: {str(e)}")
            return redirect('admin_panel:task_monitoring')
    
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    processing_type_filter = request.GET.get('processing_type', '')
    
    # Get all tasks with related user info
    tasks = FileUploadTask.objects.select_related('uploaded_by').all()
    
    # Apply filters
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    
    if processing_type_filter:
        tasks = tasks.filter(processing_type=processing_type_filter)
    
    # Get unique processing types for filter dropdown (before slicing)
    processing_types = tasks.values_list('processing_type', flat=True).distinct()
    
    # Get statistics
    stats = tasks.aggregate(
        total_tasks=Count('id'),
        pending_tasks=Count('id', filter=Q(status='pending')),
        processing_tasks=Count('id', filter=Q(status='processing')),
        completed_tasks=Count('id', filter=Q(status='completed')),
        failed_tasks=Count('id', filter=Q(status='failed'))
    )
    
    # Sort tasks by created date (most recent first)
    tasks = tasks.order_by('-created_at')[:100]  # Limit to 100 most recent
    
    context = {
        'title': 'Task Monitoring',
        'tasks': tasks,
        'stats': stats,
        'processing_types': processing_types,
        'status_filter': status_filter,
        'processing_type_filter': processing_type_filter,
    }
    
    return render(request, 'admin_panel/task_monitoring.html', context)
    
    context = {
        'title': 'Chat Messages',
        'messages': messages,
        'all_session_ids': all_session_ids,
        'current_session_filter': session_filter,
        'current_type_filter': message_type_filter,
        'total_messages': len(messages),
        'total_sessions': unique_sessions,
        'error_message': error_message,
    }
    
    return render(request, 'admin_panel/chat_messages.html', context)


@staff_member_required(login_url='admin_panel:admin_login')
def documents(request):
    """Documents management view"""
    documents = Document.objects.select_related('uploaded_by').order_by('-uploaded_at')
    
    context = {
        'title': 'Documents',
        'documents': documents,
    }
    
    return render(request, 'admin_panel/documents.html', context)


@staff_member_required(login_url='admin_panel:admin_login')
def users(request):
    """Users management view"""
    users = User.objects.select_related('adminprofile').order_by('-date_joined')
    
    context = {
        'title': 'Users',
        'users': users,
    }
    
    return render(request, 'admin_panel/users.html', context)


@staff_member_required(login_url='admin_panel:admin_login')
def settings(request):
    """Admin settings view"""
    context = {
        'title': 'Settings',
    }
    
    return render(request, 'admin_panel/settings.html', context)
