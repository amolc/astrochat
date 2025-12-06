#!/usr/bin/env python
import os
import sys
import django
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import logging
from pathlib import Path

# Set up Django environment dynamically
# Get the project root directory (parent of admin_panel)
current_dir = Path(__file__).resolve()
project_root = current_dir.parent.parent.parent.parent  # Go up to project root
sys.path.append(str(project_root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from admin_panel.models import FileUploadTask
from admin_panel.tasks import process_text_file_upload, process_json_file_upload

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Monitor and manage file upload tasks'

    def add_arguments(self, parser):
        parser.add_argument(
            '--retry-failed',
            action='store_true',
            help='Retry failed tasks'
        )
        parser.add_argument(
            '--cleanup-old',
            action='store_true',
            help='Clean up old completed tasks'
        )
        parser.add_argument(
            '--days-old',
            type=int,
            default=30,
            help='Number of days to consider as old for cleanup (default: 30)'
        )
        parser.add_argument(
            '--max-retries',
            type=int,
            default=3,
            help='Maximum number of retries for failed tasks (default: 3)'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting file upload task management...'))
        
        if options['retry_failed']:
            self.retry_failed_tasks(options['max_retries'])
        
        if options['cleanup_old']:
            self.cleanup_old_tasks(options['days_old'])
        
        # Show current task statistics
        self.show_task_statistics()
    
    def retry_failed_tasks(self, max_retries):
        """Retry failed tasks that haven't exceeded max retries"""
        failed_tasks = FileUploadTask.objects.filter(
            status='failed',
            retry_count__lt=max_retries
        )
        
        self.stdout.write(f"Found {failed_tasks.count()} failed tasks to retry")
        
        for task in failed_tasks:
            try:
                self.stdout.write(f"Retrying task {task.id}: {task.original_filename}")
                
                # Increment retry count
                task.retry_count += 1
                task.status = 'pending'
                task.error_message = ''
                task.save()
                
                # Determine task type based on file extension
                if task.original_filename.lower().endswith('.json'):
                    process_json_file_upload.delay(task.id)
                elif task.original_filename.lower().endswith('.txt'):
                    process_text_file_upload.delay(task.id)
                else:
                    self.stdout.write(self.style.WARNING(f"Unsupported file type: {task.original_filename}"))
                    continue
                
                self.stdout.write(self.style.SUCCESS(f"Successfully retried task {task.id}"))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error retrying task {task.id}: {e}"))
                task.status = 'failed'
                task.error_message = f"Retry failed: {str(e)}"
                task.save()
    
    def cleanup_old_tasks(self, days_old):
        """Clean up old completed tasks"""
        cutoff_date = timezone.now() - timedelta(days=days_old)
        old_tasks = FileUploadTask.objects.filter(
            status__in=['completed', 'failed'],
            created_at__lt=cutoff_date
        )
        
        count = old_tasks.count()
        self.stdout.write(f"Found {count} old tasks to clean up (older than {days_old} days)")
        
        for task in old_tasks:
            try:
                # Delete the uploaded file if it exists
                if os.path.exists(task.file_path):
                    os.remove(task.file_path)
                    self.stdout.write(f"Deleted file: {task.file_path}")
                
                # Delete the task record
                task.delete()
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error cleaning up task {task.id}: {e}"))
        
        self.stdout.write(self.style.SUCCESS(f"Cleaned up {count} old tasks"))
    
    def show_task_statistics(self):
        """Display current task statistics"""
        total_tasks = FileUploadTask.objects.count()
        pending_tasks = FileUploadTask.objects.filter(status='pending').count()
        processing_tasks = FileUploadTask.objects.filter(status='processing').count()
        completed_tasks = FileUploadTask.objects.filter(status='completed').count()
        failed_tasks = FileUploadTask.objects.filter(status='failed').count()
        
        self.stdout.write("\n" + self.style.SUCCESS("=== File Upload Task Statistics ==="))
        self.stdout.write(f"Total tasks: {total_tasks}")
        self.stdout.write(f"Pending: {pending_tasks}")
        self.stdout.write(f"Processing: {processing_tasks}")
        self.stdout.write(f"Completed: {completed_tasks}")
        self.stdout.write(f"Failed: {failed_tasks}")
        
        if failed_tasks > 0:
            self.stdout.write(self.style.WARNING(f"\nNote: {failed_tasks} tasks have failed. Use --retry-failed to retry them."))
        
        # Show recent tasks
        recent_tasks = FileUploadTask.objects.order_by('-created_at')[:5]
        if recent_tasks:
            self.stdout.write("\n" + self.style.SUCCESS("=== Recent Tasks ==="))
            for task in recent_tasks:
                status_color = {
                    'pending': self.style.WARNING,
                    'processing': self.style.HTTP_INFO,
                    'completed': self.style.SUCCESS,
                    'failed': self.style.ERROR
                }.get(task.status, self.style.WARNING)
                
                self.stdout.write(status_color(f"{task.original_filename} - {task.status} - {task.created_at.strftime('%Y-%m-%d %H:%M')}"))