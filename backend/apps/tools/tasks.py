"""
Celery tasks for PDF processing
"""

import os
import time
import shutil
from datetime import datetime, timedelta
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from .models import Conversion
from .processors import (
    PDFToWordProcessor,
    MergePDFProcessor,
    CompressPDFProcessor,
    PDFToJPGProcessor,
    SplitPDFProcessor,
)


PROCESSOR_MAP = {
    'PDF_TO_WORD': PDFToWordProcessor,
    'MERGE_PDF': MergePDFProcessor,
    'COMPRESS_PDF': CompressPDFProcessor,
    'PDF_TO_JPG': PDFToJPGProcessor,
    'SPLIT_PDF': SplitPDFProcessor,
}


@shared_task(bind=True, max_retries=3)
def process_conversion(self, conversion_id):
    """
    Process a conversion task asynchronously
    """
    try:
        conversion = Conversion.objects.get(id=conversion_id)
        conversion.status = 'PROCESSING'
        conversion.save()

        start_time = time.time()

        # Get the appropriate processor
        processor_class = PROCESSOR_MAP.get(conversion.tool)
        if not processor_class:
            raise ValueError(f"No processor found for tool: {conversion.tool}")

        # Process the file
        processor = processor_class(conversion)
        output_path = processor.process()

        # Calculate processing time
        processing_time = time.time() - start_time

        # Get output file size
        output_size = os.path.getsize(output_path) if output_path else 0

        # Update conversion record
        conversion.status = 'COMPLETED'
        conversion.output_file_path = output_path
        conversion.output_file_size = output_size
        conversion.processing_time = processing_time
        conversion.completed_at = timezone.now()
        conversion.save()

        # Update user stats if user exists
        if conversion.user:
            conversion.user.increment_conversion()
            conversion.user.total_file_size_processed += conversion.input_file_size
            conversion.user.save(update_fields=['total_file_size_processed'])

        return {
            'status': 'success',
            'conversion_id': str(conversion_id),
            'processing_time': processing_time
        }

    except Conversion.DoesNotExist:
        return {'status': 'error', 'message': 'Conversion not found'}

    except Exception as e:
        # Update conversion with error
        try:
            conversion = Conversion.objects.get(id=conversion_id)
            conversion.status = 'FAILED'
            conversion.error_message = str(e)
            conversion.save()
        except:
            pass

        # Retry the task
        raise self.retry(exc=e, countdown=60)


@shared_task
def cleanup_old_files():
    """
    Clean up files older than specified hours
    Runs every hour via Celery Beat
    """
    cutoff_time = timezone.now() - timedelta(hours=settings.FILE_CLEANUP_HOURS)

    # Find old conversions
    old_conversions = Conversion.objects.filter(
        created_at__lt=cutoff_time,
        status__in=['COMPLETED', 'FAILED']
    )

    deleted_count = 0
    freed_space = 0

    for conversion in old_conversions:
        try:
            # Delete input file
            if conversion.input_file_path and os.path.exists(conversion.input_file_path):
                freed_space += os.path.getsize(conversion.input_file_path)
                os.remove(conversion.input_file_path)

            # Delete output file
            if conversion.output_file_path and os.path.exists(conversion.output_file_path):
                freed_space += os.path.getsize(conversion.output_file_path)
                os.remove(conversion.output_file_path)

            deleted_count += 1

        except Exception as e:
            print(f"Error deleting files for conversion {conversion.id}: {e}")

    # Clean empty directories
    for directory in [settings.UPLOAD_DIR, settings.PROCESSING_DIR, settings.COMPLETED_DIR]:
        for root, dirs, files in os.walk(directory, topdown=False):
            for dir_name in dirs:
                dir_path = os.path.join(root, dir_name)
                try:
                    if not os.listdir(dir_path):
                        os.rmdir(dir_path)
                except:
                    pass

    # Delete old conversion records
    old_conversions.delete()

    return {
        'deleted_conversions': deleted_count,
        'freed_space_mb': round(freed_space / (1024 * 1024), 2)
    }


@shared_task
def process_batch_conversion(conversion_ids, user_id=None):
    """
    Process multiple conversions in batch for PRO users
    """
    results = []

    for conversion_id in conversion_ids:
        result = process_conversion.delay(conversion_id)
        results.append({
            'conversion_id': conversion_id,
            'task_id': result.id
        })

    return {
        'batch_size': len(conversion_ids),
        'tasks': results
    }
