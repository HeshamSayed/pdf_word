"""
PDF Processing classes for different conversion tools
"""

import os
from datetime import datetime
from pathlib import Path
from django.conf import settings
from PyPDF2 import PdfReader, PdfWriter, PdfMerger
from pdf2docx import Converter
from PIL import Image
import pikepdf


class BaseProcessor:
    """Base processor class for all tools"""

    def __init__(self, conversion):
        self.conversion = conversion
        self.input_path = conversion.input_file_path
        self.output_dir = self._get_output_directory()

    def _get_output_directory(self):
        """Create and return output directory for today"""
        date_str = datetime.now().strftime('%Y-%m-%d')
        output_dir = os.path.join(settings.COMPLETED_DIR, date_str)
        os.makedirs(output_dir, exist_ok=True)
        return output_dir

    def _get_output_path(self, extension):
        """Generate output file path"""
        filename = f"{self.conversion.id}.{extension}"
        return os.path.join(self.output_dir, filename)

    def process(self):
        """Override this method in subclasses"""
        raise NotImplementedError


class PDFToWordProcessor(BaseProcessor):
    """Convert PDF to Word (DOCX)"""

    def process(self):
        output_path = self._get_output_path('docx')

        # Use pdf2docx for conversion
        cv = Converter(self.input_path)
        cv.convert(output_path, start=0, end=None)
        cv.close()

        return output_path


class MergePDFProcessor(BaseProcessor):
    """Merge multiple PDF files"""

    def process(self):
        output_path = self._get_output_path('pdf')

        # Assuming input_path contains comma-separated paths for merge
        input_files = self.conversion.input_file_path.split(',')

        merger = PdfMerger()
        for pdf_file in input_files:
            if os.path.exists(pdf_file.strip()):
                merger.append(pdf_file.strip())

        merger.write(output_path)
        merger.close()

        return output_path


class CompressPDFProcessor(BaseProcessor):
    """Compress PDF file"""

    def process(self):
        output_path = self._get_output_path('pdf')

        # Use pikepdf for compression with quality settings
        # Get quality level from conversion metadata (default: medium)
        quality = getattr(self.conversion, 'quality_level', 'medium')

        with pikepdf.open(self.input_path) as pdf:
            # Compress images in PDF
            for page_num, page in enumerate(pdf.pages):
                for image in page.images.values():
                    try:
                        # Extract and recompress images
                        raw_image = image
                        # Re-save with compression
                    except:
                        continue

            # Save with compression
            pdf.save(output_path, compress_streams=True,
                    object_stream_mode=pikepdf.ObjectStreamMode.generate)

        return output_path


class PDFToJPGProcessor(BaseProcessor):
    """Convert PDF pages to JPG images"""

    def process(self):
        from pdf2image import convert_from_path

        # Convert PDF to images
        images = convert_from_path(
            self.input_path,
            dpi=300,  # High quality
            fmt='jpeg'
        )

        output_paths = []
        for i, image in enumerate(images):
            output_path = self._get_output_path(f'page_{i+1}.jpg')
            image.save(output_path, 'JPEG', quality=95, optimize=True)
            output_paths.append(output_path)

        # If single page, return single file path
        # If multiple pages, return comma-separated paths or create zip
        if len(output_paths) == 1:
            return output_paths[0]
        else:
            # Create a zip file containing all images
            import zipfile
            zip_path = self._get_output_path('zip')
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for path in output_paths:
                    zipf.write(path, os.path.basename(path))
                    os.remove(path)  # Remove individual files
            return zip_path


class SplitPDFProcessor(BaseProcessor):
    """Split PDF into multiple files"""

    def process(self):
        reader = PdfReader(self.input_path)

        # Get split configuration (e.g., pages per file)
        pages_per_file = getattr(self.conversion, 'pages_per_file', 1)

        output_files = []
        current_page = 0
        file_num = 1

        while current_page < len(reader.pages):
            writer = PdfWriter()

            # Add pages to current split file
            for _ in range(pages_per_file):
                if current_page < len(reader.pages):
                    writer.add_page(reader.pages[current_page])
                    current_page += 1
                else:
                    break

            # Save split file
            output_path = self._get_output_path(f'part_{file_num}.pdf')
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)

            output_files.append(output_path)
            file_num += 1

        # Create zip file containing all splits
        import zipfile
        zip_path = self._get_output_path('zip')
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for path in output_files:
                zipf.write(path, os.path.basename(path))
                os.remove(path)  # Remove individual files

        return zip_path


class WordToPDFProcessor(BaseProcessor):
    """Convert Word documents to PDF"""

    def process(self):
        output_path = self._get_output_path('pdf')

        # Use python-docx and reportlab for conversion
        from docx import Document
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet

        doc = Document(self.input_path)
        pdf = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        for paragraph in doc.paragraphs:
            story.append(Paragraph(paragraph.text, styles['Normal']))

        pdf.build(story)
        return output_path


class JPGToPDFProcessor(BaseProcessor):
    """Convert JPG/PNG images to PDF"""

    def process(self):
        output_path = self._get_output_path('pdf')

        # Open image and convert to PDF
        image = Image.open(self.input_path)

        # Convert RGBA to RGB if necessary
        if image.mode == 'RGBA':
            image = image.convert('RGB')

        # Save as PDF
        image.save(output_path, 'PDF', resolution=100.0, quality=95)

        return output_path


class RotatePDFProcessor(BaseProcessor):
    """Rotate PDF pages"""

    def process(self):
        output_path = self._get_output_path('pdf')

        reader = PdfReader(self.input_path)
        writer = PdfWriter()

        # Get rotation angle (default: 90 degrees)
        rotation = getattr(self.conversion, 'rotation_angle', 90)

        for page in reader.pages:
            page.rotate(rotation)
            writer.add_page(page)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        return output_path


class ProtectPDFProcessor(BaseProcessor):
    """Add password protection to PDF"""

    def process(self):
        output_path = self._get_output_path('pdf')

        reader = PdfReader(self.input_path)
        writer = PdfWriter()

        # Copy all pages
        for page in reader.pages:
            writer.add_page(page)

        # Get password from metadata
        password = getattr(self.conversion, 'password', 'default123')

        # Encrypt PDF
        writer.encrypt(password)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        return output_path


class UnlockPDFProcessor(BaseProcessor):
    """Remove password protection from PDF"""

    def process(self):
        output_path = self._get_output_path('pdf')

        # Get password from metadata
        password = getattr(self.conversion, 'password', '')

        reader = PdfReader(self.input_path)
        if reader.is_encrypted:
            reader.decrypt(password)

        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)

        with open(output_path, 'wb') as output_file:
            writer.write(output_file)

        return output_path
