"""
Serializers for tools app
"""

from rest_framework import serializers
from .models import Conversion


class ConversionSerializer(serializers.ModelSerializer):
    """Serializer for conversion operations"""

    tool_display = serializers.CharField(source='get_tool_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    size_reduction_percentage = serializers.FloatField(read_only=True)

    class Meta:
        model = Conversion
        fields = [
            'id', 'tool', 'tool_display', 'status', 'status_display',
            'original_filename', 'input_file_size', 'output_file_size',
            'size_reduction_percentage', 'processing_time',
            'error_message', 'created_at', 'updated_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'status', 'processing_time', 'error_message',
            'created_at', 'updated_at', 'completed_at'
        ]


class FileUploadSerializer(serializers.Serializer):
    """Serializer for file uploads"""

    file = serializers.FileField()
    tool = serializers.ChoiceField(choices=Conversion.TOOL_CHOICES)


class BatchFileUploadSerializer(serializers.Serializer):
    """Serializer for batch file uploads"""

    files = serializers.ListField(
        child=serializers.FileField(),
        max_length=20
    )
    tool = serializers.ChoiceField(choices=Conversion.TOOL_CHOICES)
