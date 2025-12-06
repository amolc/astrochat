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

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Delete all file upload tasks from the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--status',
            choices=['all', 'completed', 'failed', 'pending', 'processing'],
            default='all',
            help='Status of tasks to delete (default: all)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually doing it'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force deletion without confirmation'
        )
        parser.add_argument(
            '--delete-files',
            action='store_true',
            help='Also delete the associated files from disk'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting task deletion...'))
        
        # Build query filters
        filters = {}
        
        if options['status'] != 'all':
            filters['status'] = options['status']
        
        # Get tasks based on filters
        tasks = FileUploadTask.objects.filter(**filters)
        total_tasks = tasks.count()
        
        if total_tasks == 0:
            self.stdout.write(self.style.WARNING('No tasks found matching the criteria.'))
            return
        
        self.stdout.write(f"Found {total_tasks} tasks to delete")
        
        if options['dry_run']:
            self.stdout.write(self.style.WARNING('DRY RUN - No actual deletion will occur'))
            self.show_tasks_to_delete(tasks)
            return
        
        # Confirm before proceeding
        if not options['force']:
            confirm = input(f"Are you sure you want to delete {total_tasks} tasks? This action cannot be undone! (y/N): ")
            if confirm.lower() != 'y':
                self.stdout.write('Task deletion cancelled.')
                return
        
        # Delete the tasks
        self.delete_tasks(tasks, options['delete_files'])

    def show_tasks_to_delete(self, tasks):
        """Display the tasks that would be deleted"""
        self.stdout.write("\n" + self.style.SUCCESS("=== Tasks to Delete ==="))
        
        # Show statistics by status
        status_counts = {}
        for task in tasks:
            status = task.status
            status_counts[status] = status_counts.get(status, 0) + 1
        
        for status, count in status_counts.items():
            status_color = {
                'pending': self.style.WARNING,
                'processing': self.style.HTTP_INFO,
                'completed': self.style.SUCCESS,
                'failed': self.style.ERROR
            }.get(status, self.style.WARNING)
            
            self.stdout.write(f"{status_color(status.upper())}: {count} tasks")
        
        # Show some example tasks
        self.stdout.write("\n" + self.style.SUCCESS("=== Sample Tasks ==="))
        sample_tasks = tasks[:10]  # Show first 10 as examples
        
        for task in sample_tasks:
            status_color = {
                'pending': self.style.WARNING,
                'processing': self.style.HTTP_INFO,
                'completed': self.style.SUCCESS,
                'failed': self.style.ERROR
            }.get(task.status, self.style.WARNING)
            
            file_exists = "✓" if os.path.exists(task.file_path) else "✗"
            
            self.stdout.write(
                f"{file_exists} ID:{task.id} - {task.original_filename} - "
                f"{status_color(task.status)} - "
                f"{task.created_at.strftime('%Y-%m-%d %H:%M')}"
            )
        
        if tasks.count() > 10:
            self.stdout.write(f"... and {tasks.count() - 10} more tasks")

    def delete_tasks(self, tasks, delete_files=False):
        """Delete the given tasks"""
        deleted_count = 0
        files_deleted_count = 0
        files_not_found_count = 0
        error_count = 0
        
        for task in tasks:
            try:
                # Delete the associated file if requested and it exists
                if delete_files and task.file_path:
                    if os.path.exists(task.file_path):
                        try:
                            os.remove(task.file_path)
                            files_deleted_count += 1
                            self.stdout.write(f"Deleted file: {task.file_path}")
                        except Exception as e:
                            self.stdout.write(
                                self.style.ERROR(f"Error deleting file {task.file_path}: {e}")
                            )
                    else:
                        files_not_found_count += 1
                
                # Delete the task record
                task_info = f"ID:{task.id} - {task.original_filename}"
                task.delete()
                deleted_count += 1
                
                if deleted_count % 50 == 0:  # Progress update every 50 deletions
                    self.stdout.write(f"Deleted {deleted_count} tasks so far...")
                
            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f"Error deleting task {task.id}: {e}")
                )
        
        # Show summary
        self.stdout.write("\n" + self.style.SUCCESS("=== Deletion Summary ==="))
        self.stdout.write(f"Tasks deleted: {deleted_count}")
        self.stdout.write(f"Errors: {error_count}")
        
        if delete_files:
            self.stdout.write(f"Files deleted: {files_deleted_count}")
            self.stdout.write(f"Files not found: {files_not_found_count}")
        
        if deleted_count > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\n✓ Successfully deleted {deleted_count} tasks from the database!"
                )
            )
        
        if error_count > 0:
            self.stdout.write(
                self.style.ERROR(
                    f"\n⚠ {error_count} errors occurred during deletion."
                )
            )