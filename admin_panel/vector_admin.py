"""
Admin interface for Vector Database Cache Management
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import path, reverse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from chatbot.vector_cache_service import vector_qa_cache
import json
from datetime import datetime


class VectorCacheEntry:
    """Proxy model for vector cache entries to work with Django admin"""
    
    def __init__(self, entry_data):
        self.id = entry_data.get('id', '')
        self.question = entry_data.get('question', '')
        self.answer = entry_data.get('answer', '')
        self.assistant = entry_data.get('assist_name', entry_data.get('assistant_name', 'Unknown'))
        self.language = entry_data.get('lang', entry_data.get('language', 'en'))
        self.access_count = entry_data.get('access_count', 0)
        self.last_accessed = entry_data.get('last_accessed', '')
        self.created_at = entry_data.get('created_at', entry_data.get('cached_at', ''))
        self.similarity_score = entry_data.get('similarity_score', 0.0)
        self.timestamp = entry_data.get('timestamp', 0)
        self.session_id = entry_data.get('session_id', '')
        self.ip_address = entry_data.get('ip_address', '')
        self.response_time = entry_data.get('response_time', 0)
        self._feedback_info = None  # Cache feedback info
        
    def __str__(self):
        return f"{self.question[:50]}..."
    
    def get_feedback_info(self):
        """Get feedback information - ChatMessage model removed, using vector database"""
        if self._feedback_info is not None:
            return self._feedback_info
            
        # ChatMessage model has been removed - feedback data would need to come from vector database
        # For now, return default values
        self._feedback_info = {
            'total_feedback': 0,
            'positive_feedback': 0,
            'negative_feedback': 0,
            'feedback_rate': 0.0
        }
        return self._feedback_info


class VectorCacheAdmin:
    """Custom admin for vector cache management"""
    
    def __init__(self):
        self.model = VectorCacheEntry
        self.list_display = ['question_preview', 'assistant', 'language', 'access_count', 'last_accessed_display', 'actions']
        self.list_filter = ['assistant', 'language']
        self.search_fields = ['question', 'answer']
        self.ordering = ['-access_count']
        
    def question_preview(self, obj):
        """Display truncated question"""
        return obj.question[:80] + '...' if len(obj.question) > 80 else obj.question
    question_preview.short_description = 'Question'
    
    def last_accessed_display(self, obj):
        """Format last accessed time"""
        if obj.last_accessed:
            try:
                # Parse the timestamp and format it nicely
                if isinstance(obj.last_accessed, str):
                    dt = datetime.fromisoformat(obj.last_accessed.replace('Z', '+00:00'))
                else:
                    dt = obj.last_accessed
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                return obj.last_accessed
        return 'Never'
    last_accessed_display.short_description = 'Last Accessed'
    
    def actions(self, obj):
        """Display action buttons"""
        return format_html(
            '<a class="button" href="#" onclick="viewCacheEntry(\'{}\')">View</a> '
            '<a class="button" href="#" onclick="deleteCacheEntry(\'{}\')">Delete</a>',
            obj.id, obj.id
        )
    actions.short_description = 'Actions'
    
    def get_queryset(self):
        """Get all cached entries from vector database"""
        try:
            # Get all cached entries from vector database
            entries_data = vector_qa_cache.get_all_entries()
            return [VectorCacheEntry(entry) for entry in entries_data]
        except Exception as e:
            return []
    
    def cache_list_view(self, request):
        """View for listing cache entries"""
        try:
            # Get all cache entries
            entries_data = vector_qa_cache.get_all_entries()
            entries = [VectorCacheEntry(entry) for entry in entries_data]
            
            # Get cache statistics
            stats = vector_qa_cache.get_cache_stats()
            
            context = {
                'title': 'Vector Cache Management',
                'entries': entries,
                'stats': stats,
                'has_add_permission': False,
                'has_change_permission': True,
                'has_delete_permission': True,
                'opts': type('MockOpts', (), {
                    'verbose_name': 'Vector Cache Entry',
                    'verbose_name_plural': 'Vector Cache Entries',
                    'app_label': 'admin_panel'
                })()
            }
            
            return render(request, 'admin/vector_cache/cache_list.html', context)
        except Exception as e:
            messages.error(request, f"Error loading cache entries: {str(e)}")
            return redirect('admin:index')
    
    def stats_view(self, request):
        """View for cache statistics"""
        try:
            stats = vector_qa_cache.get_cache_stats()
            
            context = {
                'title': 'Vector Cache Statistics',
                'stats': stats,
                'opts': type('MockOpts', (), {
                    'verbose_name': 'Vector Cache Statistics',
                    'verbose_name_plural': 'Vector Cache Statistics',
                    'app_label': 'admin_panel'
                })()
            }
            
            return render(request, 'admin/vector_cache/stats.html', context)
        except Exception as e:
            messages.error(request, f"Error loading cache statistics: {str(e)}")
            return redirect('admin:index')
    
    def entry_detail_view(self, request, entry_id):
        """View for detailed cache entry information"""
        try:
            # Get specific entry
            entry_data = vector_qa_cache.get_entry_by_id(entry_id)
            if not entry_data:
                messages.error(request, f"Cache entry with ID {entry_id} not found")
                return redirect('admin_panel:vector_cache_list')
            
            entry = VectorCacheEntry(entry_data)
            
            context = {
                'title': f'Cache Entry: {entry.question[:50]}...',
                'entry': entry,
                'entry_data': entry_data,  # Raw data for debugging
                'opts': type('MockOpts', (), {
                    'verbose_name': 'Vector Cache Entry',
                    'verbose_name_plural': 'Vector Cache Entries',
                    'app_label': 'admin_panel'
                })()
            }
            
            return render(request, 'admin/vector_cache/entry_detail.html', context)
        except Exception as e:
            messages.error(request, f"Error loading cache entry: {str(e)}")
            return redirect('admin_panel:vector_cache_list')
    
    def cache_actions_view(self, request):
        """Handle cache management actions"""
        if request.method == 'POST':
            action = request.POST.get('action')
            
            try:
                if action == 'clear_all':
                    vector_qa_cache.clear_cache()
                    messages.success(request, "All cache entries have been cleared successfully.")
                
                elif action == 'refresh_stats':
                    # Stats are always fresh from vector DB, so just show success
                    messages.success(request, "Cache statistics have been refreshed.")
                
                elif action == 'delete_entry':
                    entry_id = request.POST.get('entry_id')
                    if entry_id:
                        success = vector_qa_cache.delete_entry(entry_id)
                        if success:
                            messages.success(request, f"Cache entry {entry_id} has been deleted.")
                        else:
                            messages.error(request, f"Failed to delete cache entry {entry_id}.")
                    else:
                        messages.error(request, "No entry ID provided for deletion.")
                
                else:
                    messages.error(request, f"Unknown action: {action}")
                    
            except Exception as e:
                messages.error(request, f"Error performing action '{action}': {str(e)}")
        
        return redirect('admin_panel:vector_cache_list')


class VectorStatsAdmin:
    """Admin view for vector cache statistics"""
    
    def get_stats(self):
        """Get comprehensive vector cache statistics"""
        try:
            return vector_qa_cache.get_cache_stats()
        except Exception as e:
            return {
                'error': str(e),
                'total_cached_entries': 0,
                'total_cache_hits': 0,
                'unique_sessions_served': 0,
                'unique_ips_served': 0
            }


# Custom admin views
def vector_cache_view(request):
    """Custom admin view for vector cache management"""
    cache_admin = VectorCacheAdmin()
    entries = cache_admin.get_queryset()
    
    context = {
        'title': 'Vector Cache Management',
        'entries': entries,
        'has_add_permission': False,
        'has_change_permission': True,
        'has_delete_permission': True,
        'opts': type('MockOpts', (), {
            'verbose_name': 'Vector Cache Entry',
            'verbose_name_plural': 'Vector Cache Entries',
            'app_label': 'admin_panel'
        })()
    }
    
    return render(request, 'admin/vector_cache/cache_list.html', context)


def vector_stats_view(request):
    """Custom admin view for vector cache statistics"""
    stats_admin = VectorStatsAdmin()
    stats = stats_admin.get_stats()
    
    context = {
        'title': 'Vector Cache Statistics',
        'stats': stats,
        'opts': type('MockOpts', (), {
            'verbose_name': 'Vector Cache Statistics',
            'verbose_name_plural': 'Vector Cache Statistics',
            'app_label': 'admin_panel'
        })()
    }
    
    return render(request, 'admin/vector_cache/stats.html', context)


def cache_action_view(request):
    """Handle cache management actions (clear, refresh, delete)"""
    if request.method == 'POST':
        action = request.POST.get('action')
        
        try:
            if action == 'clear_all':
                # Clear all cache entries
                result = vector_qa_cache.clear_cache()
                messages.success(request, f'Cache cleared successfully. {result.get("deleted", 0)} entries removed.')
                
            elif action == 'refresh_stats':
                # Refresh cache statistics
                stats = vector_qa_cache.get_cache_stats()
                messages.success(request, 'Cache statistics refreshed successfully.')
                
            elif action == 'delete_entry':
                entry_id = request.POST.get('entry_id')
                if entry_id:
                    result = vector_qa_cache.delete_cached_entry(entry_id)
                    if result.get('success'):
                        messages.success(request, 'Cache entry deleted successfully.')
                    else:
                        messages.error(request, 'Failed to delete cache entry.')
                        
        except Exception as e:
            messages.error(request, f'Action failed: {str(e)}')
    
    return redirect('admin_panel:vector_cache_list')


def cache_entry_detail_view(request, entry_id):
    """View detailed information about a specific cache entry"""
    try:
        # Get specific cache entry details
        entry_data = vector_qa_cache.get_cached_entry_details(entry_id)
        if entry_data:
            entry = VectorCacheEntry(entry_data)
            context = {
                'title': f'Cache Entry: {entry.question[:50]}...',
                'entry': entry,
                'entry_data': entry_data,
                'opts': type('MockOpts', (), {
                    'verbose_name': 'Vector Cache Entry',
                    'app_label': 'admin_panel'
                })()
            }
            return render(request, 'admin/vector_cache/entry_detail.html', context)
        else:
            messages.error(request, 'Cache entry not found.')
            return redirect('admin_panel:vector_cache_list')
            
    except Exception as e:
        messages.error(request, f'Error loading cache entry: {str(e)}')
        return redirect('admin_panel:vector_cache_list')