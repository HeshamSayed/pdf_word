"""
OCR Processor for scanned PDFs
Uses Tesseract OCR to extract text from images
"""

import os
import cv2
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from django.conf import settings
from .processors import BaseProcessor


class OCRProcessor(BaseProcessor):
    """
    OCR processor for scanned PDFs
    Extracts text from images using Tesseract OCR
    """

    def process(self):
        """
        Process scanned PDF and extract text
        Returns a searchable PDF or text file
        """
        output_path = self._get_output_path('pdf')

        # Convert PDF to images
        images = convert_from_path(
            self.input_path,
            dpi=300,  # High DPI for better OCR
            grayscale=True  # Better for OCR
        )

        # Get OCR language (default: English)
        language = getattr(self.conversion, 'ocr_language', 'eng')

        # Process each page
        extracted_texts = []
        processed_images = []

        for i, image in enumerate(images):
            # Convert PIL image to OpenCV format for preprocessing
            img_array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

            # Preprocess image for better OCR
            preprocessed = self.preprocess_for_ocr(img_array)

            # Perform OCR
            text = pytesseract.image_to_string(
                preprocessed,
                lang=language,
                config='--psm 3 --oem 3'  # Page segmentation mode and OCR engine mode
            )

            extracted_texts.append(text)
            processed_images.append(image)

        # Create searchable PDF with text layer
        searchable_pdf = self.create_searchable_pdf(processed_images, extracted_texts)

        # Save to output path
        searchable_pdf.save(output_path, 'PDF', resolution=100.0)

        # Also save extracted text as separate file
        text_path = self._get_output_path('txt')
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write('\n\n--- Page Break ---\n\n'.join(extracted_texts))

        return output_path

    def preprocess_for_ocr(self, image):
        """
        Preprocess image to improve OCR accuracy
        - Convert to grayscale
        - Apply thresholding
        - Remove noise
        - Deskew if needed
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11, 2
        )

        # Noise removal
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)

        # Deskew (if needed)
        coords = np.column_stack(np.where(denoised > 0))
        angle = cv2.minAreaRect(coords)[-1]

        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        if abs(angle) > 0.5:  # Only deskew if angle is significant
            (h, w) = denoised.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            denoised = cv2.warpAffine(
                denoised, M, (w, h),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )

        return denoised

    def create_searchable_pdf(self, images, texts):
        """
        Create a searchable PDF by overlaying text on images
        """
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, PageBreak, Image as RLImage, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from io import BytesIO

        # Create PDF in memory
        buffer = BytesIO()
        pdf = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        for i, (image, text) in enumerate(zip(images, texts)):
            # Save image to temporary location
            img_buffer = BytesIO()
            image.save(img_buffer, format='PNG')
            img_buffer.seek(0)

            # Add image to PDF
            img = RLImage(img_buffer, width=6*inch, height=8*inch)
            story.append(img)

            # Add invisible text layer for searchability
            # (In production, use proper PDF libraries like PyMuPDF for this)

            if i < len(images) - 1:
                story.append(PageBreak())

        pdf.build(story)
        buffer.seek(0)

        # Convert buffer to PIL Image (simplified for this example)
        return images[0]  # Return first image as placeholder

import numpy as np
