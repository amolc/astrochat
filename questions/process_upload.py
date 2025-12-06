#!/usr/bin/env python3
"""
IvyBears File Upload Processing Script

This script handles the actual file upload processing, mimicking the web interface workflow.
It creates FileUploadTask records and dispatches Celery tasks for processing.
"""

import os
import sys
import hashlib
import shutil
from datetime import datetime
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')

import django
django.setup()

from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User
from admin_panel.models import FileUploadTask
from admin_panel.tasks import process_text_file_upload, process_json_file_upload


class FileUploadProcessor:
    """Handles file upload processing similar to the web interface"""
    
    def __init__(self):
        self.upload_dir = os.path.join(settings.DATA_DIR, 'uploads', 'queued')
        self.ensure_upload_dir()
        
    def ensure_upload_dir(self):
        """Ensure the upload directory exists"""
        os.makedirs(self.upload_dir, exist_ok=True)
        
    def get_system_user(self):
        """Get or create a system user for CLI uploads"""
        try:
            user = User.objects.get(username='system_cli')
        except User.DoesNotExist:
            # Create a system user for CLI uploads
            user = User.objects.create_user(
                username='system_cli',
                email='system@ivybears.local',
                first_name='System',
                last_name='CLI',
                is_staff=True
            )
            print(f"Created system user for CLI uploads: {user.username}")
        return user
        
    def calculate_file_hash(self, file_path):
        """Calculate MD5 hash of the file"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
        
    def create_safe_filename(self, original_path, file_hash):
        """Create a safe filename with timestamp and hash"""
        original_name = os.path.basename(original_path)
        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        return f"{timestamp}_{file_hash[:8]}_{original_name}"
        
    def copy_file_to_upload_dir(self, source_path, safe_filename):
        """Copy file to the upload directory"""
        dest_path = os.path.join(self.upload_dir, safe_filename)
        shutil.copy2(source_path, dest_path)
        return dest_path
        
    def validate_file_type(self, file_path):
        """Validate that the file type is supported"""
        filename = os.path.basename(file_path).lower()
        supported_extensions = ['.txt', '.json', '.csv']
        
        for ext in supported_extensions:
            if filename.endswith(ext):
                return True
        return False
        
    def map_processing_type(self, processing_type):
        """Map processing type to the model's expected values"""
        type_mapping = {
            'text': 'text_questions',
            'json': 'json_questions', 
            'csv': 'csv_questions'
        }
        return type_mapping.get(processing_type, 'text_questions')
        
    def process_file(self, file_path, processing_type):
        """Process a single file upload"""
        try:
            # Validate file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
                
            # Validate file type
            if not self.validate_file_type(file_path):
                raise ValueError(f"Unsupported file type: {file_path}")
                
            # Get file information
            file_size = os.path.getsize(file_path)
            file_hash = self.calculate_file_hash(file_path)
            original_filename = os.path.basename(file_path)
            
            # Create safe filename and copy file
            safe_filename = self.create_safe_filename(file_path, file_hash)
            dest_path = self.copy_file_to_upload_dir(file_path, safe_filename)
            
            # Get system user
            system_user = self.get_system_user()
            
            # Map processing type
            mapped_processing_type = self.map_processing_type(processing_type)
            
            # Create FileUploadTask record
            upload_task = FileUploadTask.objects.create(
                original_filename=original_filename,
                file_path=dest_path,
                file_size=file_size,
                file_hash=file_hash,
                processing_type=mapped_processing_type,
                status='pending',
                total_items=0,
                processed_items=0,
                success_count=0,
                error_count=0,
                uploaded_by=system_user
            )
            
            # Dispatch appropriate Celery task
            if processing_type == 'text':
                task = process_text_file_upload.delay(upload_task.id)
            elif processing_type == 'json':
                task = process_json_file_upload.delay(upload_task.id)
            elif processing_type == 'csv':
                # CSV processing not yet implemented
                upload_task.mark_as_failed("CSV processing not yet implemented")
                raise NotImplementedError("CSV processing not yet implemented")
            else:
                raise ValueError(f"Unknown processing type: {processing_type}")
            
            # Update task with Celery task ID
            upload_task.celery_task_id = task.id
            upload_task.save(update_fields=['celery_task_id'])
            
            print(f"SUCCESS: File queued for processing")
            print(f"  - Task ID: {upload_task.id}")
            print(f"  - Celery Task ID: {task.id}")
            print(f"  - Original File: {original_filename}")
            print(f"  - Processing Type: {mapped_processing_type}")
            print(f"  - File Size: {file_size} bytes")
            print(f"  - Destination: {dest_path}")
            
            return True
            
        except Exception as e:
            print(f"ERROR: Failed to process file {file_path}")
            print(f"  - Error: {str(e)}")
            return False


def main():
    """Main entry point for the script"""
    if len(sys.argv) < 2:
        print("Usage: python3 process_upload.py <file_path> [processing_type]")
        print("  processing_type: text, json, or csv (default: auto-detect)")
        sys.exit(1)
        
    file_path = sys.argv[1]
    processing_type = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Auto-detect processing type if not provided
    if not processing_type:
        filename = os.path.basename(file_path).lower()
        if filename.endswith('.txt'):
            processing_type = 'text'
        elif filename.endswith('.json'):
            processing_type = 'json'
        elif filename.endswith('.csv'):
            processing_type = 'csv'
        else:
            processing_type = 'text'  # Default fallback
            
    # Process the file
    processor = FileUploadProcessor()
    success = processor.process_file(file_path, processing_type)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()