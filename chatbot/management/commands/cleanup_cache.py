"""
Django management command to clean up expired cache entries
"""

from django.core.management.base import BaseCommand
from chatbot.vector_cache_service import vector_qa_cache

class Command(BaseCommand):
    help = 'Clean up expired cache entries from the vector database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting'
        )

    def handle(self, *args, **options):
        """Clean up expired cache entries"""
        
        dry_run = options['dry_run']
        
        self.stdout.write(self.style.SUCCESS('\n=== CACHE CLEANUP ===\n'))
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No actual deletions will be performed\n'))
        
        try:
            # Get current cache stats before cleanup
            initial_stats = vector_qa_cache.get_cache_stats()
            initial_count = initial_stats.get('total_cached_entries', 0)
            
            self.stdout.write(f"Initial cache entries: {initial_count}")
            
            if not dry_run:
                # Perform cleanup
                deleted_count = vector_qa_cache.cleanup_expired_cache()
                
                # Get stats after cleanup
                final_stats = vector_qa_cache.get_cache_stats()
                final_count = final_stats.get('total_cached_entries', 0)
                
                self.stdout.write(f"Deleted expired entries: {deleted_count}")
                self.stdout.write(f"Remaining cache entries: {final_count}")
                
                if deleted_count > 0:
                    self.stdout.write(
                        self.style.SUCCESS(f"\n✅ Successfully cleaned up {deleted_count} expired cache entries")
                    )
                else:
                    self.stdout.write(
                        self.style.SUCCESS("\n✅ No expired cache entries found")
                    )
            else:
                self.stdout.write(
                    self.style.WARNING("DRY RUN: Use --no-dry-run to perform actual cleanup")
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"Error during cache cleanup: {str(e)}")
            )
            raise e
        
        self.stdout.write(self.style.SUCCESS('\n=== CLEANUP COMPLETE ===\n'))