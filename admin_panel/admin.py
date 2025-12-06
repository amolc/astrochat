from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Document, ChatSession, AdminProfile


# Inline admin for AdminProfile
class AdminProfileInline(admin.StackedInline):
    model = AdminProfile
    can_delete = False
    verbose_name_plural = 'Admin Profile'
    fields = ('role', 'department', 'phone', 'can_upload_docs', 'can_view_analytics')


# Custom User Admin
class CustomUserAdmin(UserAdmin):
    inlines = (AdminProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_role')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'adminprofile__role')
    
    def get_role(self, obj):
        try:
            return obj.adminprofile.role
        except AdminProfile.DoesNotExist:
            return 'No Profile'
    get_role.short_description = 'Role'


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'uploaded_at', 'get_file_size', 'file_type', 'is_active')
    list_filter = ('uploaded_at', 'file_type', 'is_active', 'uploaded_by')
    search_fields = ('title', 'description')
    readonly_fields = ('uploaded_at', 'file_size', 'file_type')
    date_hierarchy = 'uploaded_at'
    
    def get_file_size(self, obj):
        return obj.get_file_size_display()
    get_file_size.short_description = 'File Size'
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only set on creation
            obj.uploaded_by = request.user
            if obj.file:
                obj.file_size = obj.file.size
                obj.file_type = obj.file.name.split('.')[-1].upper() if '.' in obj.file.name else 'Unknown'
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            # Non-superusers can only see their own uploads
            qs = qs.filter(uploaded_by=request.user)
        return qs


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'started_at', 'get_duration', 'total_messages', 'user_satisfaction', 'user_ip')
    list_filter = ('started_at', 'user_satisfaction')
    search_fields = ('session_id', 'user_ip')
    readonly_fields = ('session_id', 'started_at', 'ended_at', 'get_duration')
    date_hierarchy = 'started_at'
    # ChatMessage inline removed - data is now in vector database
    
    def get_duration(self, obj):
        duration = obj.duration
        if duration:
            total_seconds = int(duration.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            if hours > 0:
                return f"{hours}h {minutes}m {seconds}s"
            elif minutes > 0:
                return f"{minutes}m {seconds}s"
            else:
                return f"{seconds}s"
        return "Ongoing"
    get_duration.short_description = 'Duration'
    
    def has_add_permission(self, request):
        return False  # Sessions are created automatically


# ChatMessageAdmin removed - data is now stored in vector database


@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'department', 'can_upload_docs', 'can_view_analytics', 'created_at')
    list_filter = ('role', 'can_upload_docs', 'can_view_analytics', 'created_at')
    search_fields = ('user__username', 'user__email', 'department')
    readonly_fields = ('created_at',)


# Unregister the default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Customize admin site headers
admin.site.site_header = "IvyBears Admin Panel"
admin.site.site_title = "IvyBears Admin"
admin.site.index_title = "Welcome to IvyBears Administration"
