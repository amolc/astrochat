"""
Django management command to display cache statistics and performance metrics
"""

from django.core.management.base import BaseCommand
from chatbot.vector_cache_service import vector_qa_cache
from chatbot.models import ChatMessage
from django.db.models import Avg, Count, Q
import json

class Command(BaseCommand):
    help = 'Display cache statistics and performance metrics'

    def add_arguments(self, parser):
        parser.add_argument(
            '--format',
            type=str,
            default='table',
            choices=['table', 'json'],
            help='Output format (table or json)'
        )

    def handle(self, *args, **options):
        """Display cache statistics"""
        
        # Get comprehensive cache stats from vector database
        cache_stats = vector_qa_cache.get_cache_stats()
        
        # Get minimal database statistics for comparison (only non-cached entries)
        total_messages = ChatMessage.objects.filter(message_type='bot').count()
        positive_feedback = ChatMessage.objects.filter(
            message_type='bot',
            feedback=1
        ).exclude(user_question__isnull=True).exclude(user_question__exact='').count()
        
        negative_feedback = ChatMessage.objects.filter(
            message_type='bot',
            feedback=-1
        ).count()
        
        no_feedback = ChatMessage.objects.filter(
            message_type='bot',
            feedback__isnull=True
        ).count()
        
        # Calculate average response times from database (for non-cached responses)
        avg_db_response_time = ChatMessage.objects.filter(
            message_type='bot',
            response_time__isnull=False
        ).aggregate(avg_time=Avg('response_time'))['avg_time']
        
        # Get recent cached responses from vector database
        recent_positive = ChatMessage.objects.filter(
            message_type='bot',
            feedback=1
        ).exclude(user_question__isnull=True).exclude(user_question__exact='').order_by('-timestamp')[:5]
        
        # Combine statistics from both sources
        stats = {
            'cache_config': {
                'similarity_threshold': cache_stats.get('similarity_threshold', 0.85),
                'cache_timeout_days': cache_stats.get('cache_timeout_days', 7),
                'cache_type': 'vector_semantic'
            },
            'database_stats': {
                'total_bot_messages': total_messages,
                'positive_feedback_count': positive_feedback,
                'negative_feedback_count': negative_feedback,
                'no_feedback_count': no_feedback,
                'cacheable_responses': positive_feedback,
                'cache_hit_potential': f"{(positive_feedback/total_messages*100):.1f}%" if total_messages > 0 else "0%"
            },
            'vector_cache_stats': {
                'total_cached_entries': cache_stats.get('total_cached_entries', 0),
                'total_cache_hits': cache_stats.get('total_cache_hits', 0),
                'avg_cache_response_time': cache_stats.get('avg_cache_response_time', 0),
                'unique_sessions_served': cache_stats.get('unique_sessions_served', 0),
                'unique_ips_served': cache_stats.get('unique_ips_served', 0),
                'cache_efficiency': cache_stats.get('cache_efficiency', {})
            },
            'performance': {
                'avg_db_response_time_seconds': float(avg_db_response_time) if avg_db_response_time else 0,
                'avg_cache_response_time_seconds': cache_stats.get('avg_cache_response_time', 0),
                'target_sla_seconds': 3.0,
                'cache_performance_improvement': (
                    float(avg_db_response_time) - cache_stats.get('avg_cache_response_time', 0)
                    if avg_db_response_time and cache_stats.get('avg_cache_response_time', 0) > 0 else 0
                )
            },
            'recent_cacheable_questions': [
                {
                    'question': msg.user_question[:100] + "..." if len(msg.user_question) > 100 else msg.user_question,
                    'response_time': float(msg.response_time) if msg.response_time else None,
                    'timestamp': msg.timestamp.isoformat(),
                    'assist_name': msg.assist_name,
                    'lang': msg.lang
                }
                for msg in recent_positive
            ]
        }
        
        if options['format'] == 'json':
            self.stdout.write(json.dumps(stats, indent=2))
        else:
            self.display_table_format(stats)

    def display_table_format(self, stats):
        """Display statistics in table format"""
        
        self.stdout.write(self.style.SUCCESS('\n=== CACHE PERFORMANCE STATISTICS ===\n'))
        
        # Cache Configuration
        self.stdout.write(self.style.WARNING('Cache Configuration:'))
        self.stdout.write(f"  Similarity Threshold: {stats['cache_config']['similarity_threshold']}")
        self.stdout.write(f"  Cache Timeout: {stats['cache_config']['cache_timeout_days']} days\n")
        
        # Vector Cache Statistics (Primary)
        self.stdout.write(self.style.WARNING('Vector Cache Statistics:'))
        vector_stats = stats['vector_cache_stats']
        self.stdout.write(f"  Total Cached Entries: {vector_stats['total_cached_entries']}")
        self.stdout.write(f"  Total Cache Hits: {vector_stats['total_cache_hits']}")
        self.stdout.write(f"  Unique Sessions Served: {vector_stats['unique_sessions_served']}")
        self.stdout.write(f"  Unique IPs Served: {vector_stats['unique_ips_served']}")
        
        efficiency = vector_stats.get('cache_efficiency', {})
        if efficiency:
            self.stdout.write(f"  Most Popular Assistant: {efficiency.get('most_popular_assistant', 'N/A')}")
            self.stdout.write(f"  Most Popular Language: {efficiency.get('most_popular_language', 'N/A')}")
            self.stdout.write(f"  Avg Accesses per Entry: {efficiency.get('avg_accesses_per_entry', 0):.2f}\n")
        
        # Database Statistics (Legacy/Comparison)
        self.stdout.write(self.style.WARNING('Database Statistics (Non-cached):'))
        db_stats = stats['database_stats']
        self.stdout.write(f"  Total Bot Messages: {db_stats['total_bot_messages']}")
        self.stdout.write(f"  Positive Feedback: {db_stats['positive_feedback_count']}")
        self.stdout.write(f"  Negative Feedback: {db_stats['negative_feedback_count']}")
        self.stdout.write(f"  No Feedback: {db_stats['no_feedback_count']}")
        self.stdout.write(f"  Cache Hit Potential: {db_stats['cache_hit_potential']}\n")
        
        # Performance Metrics
        self.stdout.write(self.style.WARNING('Performance Metrics:'))
        perf = stats['performance']
        self.stdout.write(f"  Database Avg Response Time: {perf['avg_db_response_time_seconds']:.3f}s")
        self.stdout.write(f"  Cache Avg Response Time: {perf['avg_cache_response_time_seconds']:.3f}s")
        self.stdout.write(f"  Target SLA: {perf['target_sla_seconds']}s")
        
        if perf['cache_performance_improvement'] > 0:
            self.stdout.write(self.style.SUCCESS(f"  ✅ Cache improves response time by {perf['cache_performance_improvement']:.3f}s"))
        
        if perf['avg_cache_response_time_seconds'] > perf['target_sla_seconds']:
            self.stdout.write(self.style.ERROR(f"  ⚠️  Cache response time exceeds SLA by {perf['avg_cache_response_time_seconds'] - perf['target_sla_seconds']:.3f}s"))
        else:
            self.stdout.write(self.style.SUCCESS(f"  ✅ Cache response time meets SLA"))
        
        # Recent Cacheable Questions
        self.stdout.write(self.style.WARNING('\nRecent Cacheable Questions (Positive Feedback):'))
        for i, q in enumerate(stats['recent_cacheable_questions'][:5], 1):
            self.stdout.write(f"  {i}. 🧪 {q['question']}")
            self.stdout.write(f"     Response Time: {q['response_time']}s | {q['assist_name']} | {q['lang']}")
        
        self.stdout.write(self.style.SUCCESS('\n=== END STATISTICS ===\n'))