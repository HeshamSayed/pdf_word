"""
Views for PDF tools
"""

import os
import uuid
from datetime import datetime
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from django.conf import settings
from django.http import FileResponse, Http404
from .models import Conversion
from .serializers import ConversionSerializer, FileUploadSerializer, BatchFileUploadSerializer
from .tasks import process_conversion, process_batch_conversion


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def save_uploaded_file(file, tool):
    """Save uploaded file to uploads directory"""
    date_str = datetime.now().strftime('%Y-%m-%d')
    upload_dir = os.path.join(settings.UPLOAD_DIR, date_str)
    os.makedirs(upload_dir, exist_ok=True)

    # Generate unique filename
    file_extension = os.path.splitext(file.name)[1]
    filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(upload_dir, filename)

    # Save file
    with open(file_path, 'wb+') as destination:
        for chunk in file.chunks():
            destination.write(chunk)

    return file_path


@api_view(['POST'])
@permission_classes([AllowAny])
def upload_and_convert(request):
    """
    Upload file and start conversion process
    """
    serializer = FileUploadSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    file = serializer.validated_data['file']
    tool = serializer.validated_data['tool']

    # Check user permissions and limits
    user = request.user if request.user.is_authenticated else None

    if user:
        # Check if user can convert
        if not user.can_convert():
            return Response(
                {'error': 'Daily conversion limit reached. Upgrade to PRO for unlimited conversions.'},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        # Check file size limit
        max_size = settings.SUBSCRIPTION_PLANS[user.subscription_tier]['max_file_size']
        if file.size > max_size:
            return Response(
                {'error': f'File size exceeds limit of {max_size / (1024*1024)}MB'},
                status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
            )
    else:
        # Anonymous user - use FREE tier limits
        max_size = settings.SUBSCRIPTION_PLANS['FREE']['max_file_size']
        if file.size > max_size:
            return Response(
                {'error': f'File size exceeds limit of {max_size / (1024*1024)}MB. Sign in for higher limits.'},
                status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
            )

    # Save file
    try:
        file_path = save_uploaded_file(file, tool)
    except Exception as e:
        return Response(
            {'error': f'Failed to save file: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Create conversion record
    conversion = Conversion.objects.create(
        user=user,
        tool=tool,
        input_file_path=file_path,
        input_file_size=file.size,
        original_filename=file.name,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )

    # Start async processing
    # PRO users get priority processing
    if user and user.is_pro:
        task = process_conversion.apply_async(
            args=[str(conversion.id)],
            priority=9  # High priority
        )
    else:
        task = process_conversion.apply_async(
            args=[str(conversion.id)],
            priority=5  # Normal priority
        )

    return Response({
        'conversion_id': str(conversion.id),
        'task_id': task.id,
        'status': 'PENDING',
        'message': 'File uploaded successfully. Processing started.'
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def batch_upload_and_convert(request):
    """
    Batch upload and convert multiple files (PRO only)
    """
    user = request.user

    # Check if user has PRO subscription
    if not user.is_pro:
        return Response(
            {'error': 'Batch processing is only available for PRO users.'},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = BatchFileUploadSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    files = serializer.validated_data['files']
    tool = serializer.validated_data['tool']

    # Check batch limit
    batch_limit = settings.SUBSCRIPTION_PLANS['PRO']['batch_limit']
    if len(files) > batch_limit:
        return Response(
            {'error': f'Batch limit is {batch_limit} files.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Process each file
    conversion_ids = []
    for file in files:
        try:
            file_path = save_uploaded_file(file, tool)

            conversion = Conversion.objects.create(
                user=user,
                tool=tool,
                input_file_path=file_path,
                input_file_size=file.size,
                original_filename=file.name,
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            conversion_ids.append(str(conversion.id))

        except Exception as e:
            continue

    # Start batch processing
    task = process_batch_conversion.delay(conversion_ids, user.id)

    return Response({
        'batch_id': task.id,
        'conversion_ids': conversion_ids,
        'total_files': len(conversion_ids),
        'message': 'Batch processing started.'
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])
def conversion_status(request, conversion_id):
    """
    Get conversion status
    """
    try:
        conversion = Conversion.objects.get(id=conversion_id)

        # Check if user has permission to view
        if conversion.user and conversion.user != request.user:
            if not request.user.is_authenticated:
                return Response(
                    {'error': 'Authentication required'},
                    status=status.HTTP_401_UNAUTHORIZED
                )

        serializer = ConversionSerializer(conversion)
        return Response(serializer.data)

    except Conversion.DoesNotExist:
        return Response(
            {'error': 'Conversion not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def download_file(request, conversion_id):
    """
    Download converted file
    """
    try:
        conversion = Conversion.objects.get(id=conversion_id)

        if conversion.status != 'COMPLETED':
            return Response(
                {'error': 'File is not ready for download'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not conversion.output_file_path or not os.path.exists(conversion.output_file_path):
            return Response(
                {'error': 'File not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Determine filename for download
        file_extension = os.path.splitext(conversion.output_file_path)[1]
        original_name = os.path.splitext(conversion.original_filename)[0]
        download_name = f"{original_name}_converted{file_extension}"

        # Return file
        response = FileResponse(
            open(conversion.output_file_path, 'rb'),
            as_attachment=True,
            filename=download_name
        )
        return response

    except Conversion.DoesNotExist:
        raise Http404("Conversion not found")


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def conversion_history(request):
    """
    Get user's conversion history
    """
    conversions = Conversion.objects.filter(user=request.user)
    serializer = ConversionSerializer(conversions, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def tools_list(request):
    """
    Get list of available tools with metadata
    """
    tools = [
        {
            'id': 'PDF_TO_WORD',
            'name': 'PDF to Word',
            'description': 'Convert PDF documents to editable Word files',
            'icon': '📄',
            'category': 'convert',
            'popular': True,
            'search_volume': '1.8M/month'
        },
        {
            'id': 'MERGE_PDF',
            'name': 'Merge PDF',
            'description': 'Combine multiple PDF files into one',
            'icon': '🔗',
            'category': 'organize',
            'popular': True,
            'search_volume': '1.2M/month'
        },
        {
            'id': 'COMPRESS_PDF',
            'name': 'Compress PDF',
            'description': 'Reduce PDF file size',
            'icon': '🗜️',
            'category': 'optimize',
            'popular': True,
            'search_volume': '823K/month'
        },
        {
            'id': 'PDF_TO_JPG',
            'name': 'PDF to JPG',
            'description': 'Convert PDF pages to JPG images',
            'icon': '🖼️',
            'category': 'convert',
            'popular': True,
            'search_volume': '673K/month'
        },
        {
            'id': 'SPLIT_PDF',
            'name': 'Split PDF',
            'description': 'Extract pages from PDF',
            'icon': '✂️',
            'category': 'organize',
            'popular': True,
            'search_volume': '450K/month'
        },
    ]

    return Response(tools)
