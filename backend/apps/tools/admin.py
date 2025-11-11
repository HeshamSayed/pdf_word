from django.contrib import admin
from .models import Conversion


@admin.register(Conversion)
class ConversionAdmin(admin.ModelAdmin):
    list_display = ['id', 'tool', 'status', 'user', 'input_file_size', 'processing_time', 'created_at']
    list_filter = ['tool', 'status', 'created_at']
    search_fields = ['id', 'user__email', 'original_filename']
    readonly_fields = ['id', 'created_at', 'updated_at', 'completed_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'user', 'tool', 'status')
        }),
        ('File Information', {
            'fields': ('original_filename', 'input_file_path', 'output_file_path',
                      'input_file_size', 'output_file_size')
        }),
        ('Processing', {
            'fields': ('processing_time', 'error_message')
        }),
        ('Metadata', {
            'fields': ('ip_address', 'user_agent', 'created_at', 'updated_at', 'completed_at')
        }),
    )
