"""
Models for PDF tools and conversion tracking
"""

from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class Conversion(models.Model):
    """Track all conversion operations"""

    TOOL_CHOICES = [
        ('PDF_TO_WORD', 'PDF to Word'),
        ('MERGE_PDF', 'Merge PDF'),
        ('COMPRESS_PDF', 'Compress PDF'),
        ('PDF_TO_JPG', 'PDF to JPG'),
        ('SPLIT_PDF', 'Split PDF'),
        ('WORD_TO_PDF', 'Word to PDF'),
        ('JPG_TO_PDF', 'JPG to PDF'),
        ('EXCEL_TO_PDF', 'Excel to PDF'),
        ('PPT_TO_PDF', 'PowerPoint to PDF'),
        ('ROTATE_PDF', 'Rotate PDF'),
        ('PROTECT_PDF', 'Protect PDF'),
        ('UNLOCK_PDF', 'Unlock PDF'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversions')
    tool = models.CharField(max_length=20, choices=TOOL_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    # File information
    input_file_path = models.CharField(max_length=500)
    output_file_path = models.CharField(max_length=500, blank=True, null=True)
    input_file_size = models.BigIntegerField(default=0)
    output_file_size = models.BigIntegerField(default=0)
    original_filename = models.CharField(max_length=255)

    # Processing information
    processing_time = models.FloatField(null=True, blank=True)  # in seconds
    error_message = models.TextField(blank=True, null=True)

    # Metadata
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'conversions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.get_tool_display()} - {self.status} - {self.created_at}"

    @property
    def size_reduction_percentage(self):
        """Calculate compression percentage for compress operations"""
        if self.tool == 'COMPRESS_PDF' and self.input_file_size > 0 and self.output_file_size > 0:
            reduction = ((self.input_file_size - self.output_file_size) / self.input_file_size) * 100
            return round(reduction, 2)
        return 0
