from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Document(models.Model):
    """Model for storing uploaded documents"""
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='documents/')
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    file_size = models.PositiveIntegerField(help_text="File size in bytes")
    file_type = models.CharField(max_length=50)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.title
    
    def get_file_size_display(self):
        """Return human readable file size"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.1f} MB"


class ChatSession(models.Model):
    """Model for tracking chat sessions and performance"""
    session_id = models.CharField(max_length=100, unique=True)
    user_ip = models.GenericIPAddressField(null=True, blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    total_messages = models.PositiveIntegerField(default=0)
    user_satisfaction = models.IntegerField(
        choices=[
            (1, 'Very Poor'),
            (2, 'Poor'),
            (3, 'Average'),
            (4, 'Good'),
            (5, 'Excellent')
        ],
        null=True,
        blank=True
    )
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Session {self.session_id}"
    
    @property
    def duration(self):
        """Calculate session duration"""
        if self.ended_at:
            return self.ended_at - self.started_at
        return timezone.now() - self.started_at


# ChatMessage model removed - data is now stored in vector database


class AdminProfile(models.Model):
    """Extended profile for admin users"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(
        max_length=50,
        choices=[
            ('admin', 'Administrator'),
            ('manager', 'Manager'),
            ('analyst', 'Data Analyst'),
        ],
        default='admin'
    )
    department = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    can_upload_docs = models.BooleanField(default=True)
    can_view_analytics = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.user.username} - {self.role}"


class FileUploadTask(models.Model):
    """Model for tracking file upload processing tasks"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('queued', 'Queued'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PROCESSING_TYPE_CHOICES = [
        ('text_questions', 'Text Questions Import'),
        ('json_questions', 'JSON Questions Import'),
        ('csv_questions', 'CSV Questions Import'),
        ('document_analysis', 'Document Analysis'),
        ('training_data', 'Training Data Processing'),
        ('directory_processing', 'Directory Processing'),
    ]
    
    # File information
    original_filename = models.CharField(max_length=255, blank=True, help_text="Original filename (for single files)")
    file_path = models.CharField(max_length=500, blank=True, help_text="Path to the uploaded file in data directory")
    file_size = models.PositiveIntegerField(default=0, help_text="File size in bytes")
    file_hash = models.CharField(max_length=64, blank=True, help_text="SHA-256 hash of the file")
    
    # Directory processing
    directory_path = models.CharField(max_length=500, blank=True, null=True, help_text="Path to directory for bulk processing")
    
    # Processing information
    processing_type = models.CharField(max_length=50, choices=PROCESSING_TYPE_CHOICES, default='text_questions')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Task tracking
    celery_task_id = models.CharField(max_length=255, blank=True, null=True, help_text="Celery task ID")
    
    # Progress tracking
    total_items = models.PositiveIntegerField(default=0, help_text="Total number of items to process")
    processed_items = models.PositiveIntegerField(default=0, help_text="Number of items processed")
    success_count = models.PositiveIntegerField(default=0, help_text="Number of successfully processed items")
    error_count = models.PositiveIntegerField(default=0, help_text="Number of items with errors")
    
    # Error information
    error_message = models.TextField(blank=True, help_text="Detailed error message if processing failed")
    
    # Timestamps
    created_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # User information
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='file_uploads')
    
    # Additional metadata
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional processing metadata")
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['uploaded_by', 'status']),
            models.Index(fields=['celery_task_id']),
        ]
    
    def __str__(self):
        return f"{self.original_filename} - {self.get_status_display()}"
    
    @property
    def progress_percentage(self):
        """Calculate processing progress percentage"""
        if self.total_items == 0:
            return 0
        return min(100, int((self.processed_items / self.total_items) * 100))
    
    @property
    def processing_time(self):
        """Calculate processing time in seconds"""
        if not self.started_at:
            return None
        end_time = self.completed_at or timezone.now()
        return int((end_time - self.started_at).total_seconds())
    
    def get_file_size_display(self):
        """Return human readable file size"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.1f} MB"
    
    def mark_as_processing(self):
        """Mark task as processing"""
        self.status = 'processing'
        self.started_at = timezone.now()
        self.save(update_fields=['status', 'started_at'])
    
    def mark_as_completed(self, success_count=None, error_count=None):
        """Mark task as completed"""
        self.status = 'completed'
        self.completed_at = timezone.now()
        if success_count is not None:
            self.success_count = success_count
        if error_count is not None:
            self.error_count = error_count
        self.save(update_fields=['status', 'completed_at', 'success_count', 'error_count'])
    
    def mark_as_failed(self, error_message=""):
        """Mark task as failed"""
        self.status = 'failed'
        self.error_message = error_message
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'error_message', 'completed_at'])
    
    def update_progress(self, processed_items=None, success_count=None, error_count=None):
        """Update processing progress"""
        update_fields = []
        if processed_items is not None:
            self.processed_items = processed_items
            update_fields.append('processed_items')
        if success_count is not None:
            self.success_count = success_count
            update_fields.append('success_count')
        if error_count is not None:
            self.error_count = error_count
            update_fields.append('error_count')
        
        if update_fields:
            self.save(update_fields=update_fields)
