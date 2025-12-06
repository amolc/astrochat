#!/usr/bin/env python
import os
import sys
import django
from django.core.management.base import BaseCommand
from django.utils import timezone
from pathlib import Path
import logging

# Set up Django environment dynamically
# Get the project root directory (parent of admin_panel)
current_dir = Path(__file__).resolve()
project_root = current_dir.parent.parent.parent.parent  # Go up to project root
sys.path.append(str(project_root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from admin_panel.models import FileUploadTask
from admin_panel.tasks import process_text_file_upload, process_json_file_upload, process_training_data_task

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Reprocess all training data documents on the server'

    def add_arguments(self, parser):
        parser.add_argument(
            '--status',
            choices=['all', 'completed', 'failed', 'pending'],
            default='completed',
            help='Status of tasks to reprocess (default: completed)'
        )
        parser.add_argument(
            '--file-type',
            choices=['all', 'txt', 'json'],
            default='all',
            help='File type to reprocess (default: all)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be reprocessed without actually doing it'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force reprocessing even if files are currently processing'
        )
        parser.add_argument(
            '--limit',
            type=int,
            help='Limit the number of files to reprocess'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting document reprocessing...'))
        
        # Build query filters
        filters = {}
        
        if options['status'] != 'all':
            filters['status'] = options['status']
        
        # Get tasks based on filters
        tasks = FileUploadTask.objects.filter(**filters).order_by('-created_at')
        
        # Filter by file type if specified
        if options['file_type'] != 'all':
            if options['file_type'] == 'txt':
                tasks = tasks.filter(original_filename__iendswith='.txt')
            elif options['file_type'] == 'json':
                tasks = tasks.filter(original_filename__iendswith='.json')
        
        # Apply limit if specified
        if options['limit']:
            tasks = tasks[:options['limit']]
        
        total_tasks = tasks.count()
        
        if total_tasks == 0:
            self.stdout.write(self.style.WARNING('No documents found matching the criteria.'))
            return
        
        self.stdout.write(f"Found {total_tasks} documents to reprocess")
        
        if options['dry_run']:
            self.stdout.write(self.style.WARNING('DRY RUN - No actual processing will occur'))
            self.show_tasks_to_process(tasks)
            return
        
        # Confirm before proceeding
        if not options['force']:
            confirm = input(f"Are you sure you want to reprocess {total_tasks} documents? (y/N): ")
            if confirm.lower() != 'y':
                self.stdout.write('Reprocessing cancelled.')
                return
        
        # Process the tasks
        self.reprocess_tasks(tasks, options['force'])

    def show_tasks_to_process(self, tasks):
        """Display the tasks that would be processed"""
        self.stdout.write("\n" + self.style.SUCCESS("=== Documents to Reprocess ==="))
        
        for task in tasks:
            status_color = {
                'pending': self.style.WARNING,
                'processing': self.style.HTTP_INFO,
                'completed': self.style.SUCCESS,
                'failed': self.style.ERROR
            }.get(task.status, self.style.WARNING)
            
            file_exists = "✓" if os.path.exists(task.file_path) else "✗"
            
            self.stdout.write(
                f"{file_exists} {task.original_filename} - "
                f"{status_color(task.status)} - "
                f"{task.created_at.strftime('%Y-%m-%d %H:%M')} - "
                f"Success: {task.success_count}, Errors: {task.error_count}"
            )

    def reprocess_tasks(self, tasks, force=False):
        """Reprocess the given tasks"""
        processed_count = 0
        skipped_count = 0
        error_count = 0
        
        for task in tasks:
            try:
                # Check if file exists
                if not os.path.exists(task.file_path):
                    self.stdout.write(
                        self.style.ERROR(f"File not found: {task.file_path} - Skipping")
                    )
                    skipped_count += 1
                    continue
                
                # Skip if currently processing (unless forced)
                if task.status == 'processing' and not force:
                    self.stdout.write(
                        self.style.WARNING(f"Task {task.id} is currently processing - Skipping (use --force to override)")
                    )
                    skipped_count += 1
                    continue
                
                self.stdout.write(f"Reprocessing: {task.original_filename}")
                
                # Reset task status
                task.status = 'pending'
                task.error_message = ''
                task.success_count = 0
                task.error_count = 0
                task.celery_task_id = ''
                task.save()
                
                # Determine task type and submit for processing
                filename_lower = task.original_filename.lower()
                
                if filename_lower.endswith('.json'):
                    process_json_file_upload.delay(task.id)
                elif filename_lower.endswith('.txt'):
                    # Check if it's training data or regular text
                    if 'training' in filename_lower or 'bodybuilding' in filename_lower:
                        process_training_data_task.delay(task.id)
                    else:
                        process_text_file_upload.delay(task.id)
                else:
                    self.stdout.write(
                        self.style.WARNING(f"Unsupported file type: {task.original_filename} - Skipping")
                    )
                    skipped_count += 1
                    continue
                
                processed_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"✓ Submitted for reprocessing: {task.original_filename}")
                )
                
            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f"Error reprocessing task {task.id}: {e}")
                )
        
        # Show summary
        self.stdout.write("\n" + self.style.SUCCESS("=== Reprocessing Summary ==="))
        self.stdout.write(f"Submitted for reprocessing: {processed_count}")
        self.stdout.write(f"Skipped: {skipped_count}")
        self.stdout.write(f"Errors: {error_count}")
        
        if processed_count > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\n{processed_count} documents have been submitted for reprocessing. "
                    "Monitor progress using: python manage.py monitor_upload_tasks"
                )
            )