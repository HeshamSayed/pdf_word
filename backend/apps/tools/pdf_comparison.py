"""
PDF Comparison Tool
Compare two PDF documents and highlight differences
"""

from django.db import models
from django.contrib.auth import get_user_model
from PyPDF2 import PdfReader
from difflib import SequenceMatcher
from PIL import Image, ImageDraw, ImageChops
import io

User = get_user_model()


class PDFComparison(models.Model):
    """Store PDF comparison results"""

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    file1_path = models.CharField(max_length=500)
    file2_path = models.CharField(max_length=500)
    result_path = models.CharField(max_length=500, blank=True, null=True)

    # Comparison stats
    total_pages_compared = models.IntegerField(default=0)
    pages_with_differences = models.IntegerField(default=0)
    text_similarity_score = models.FloatField(default=0)  # 0-100%

    differences_found = models.JSONField(default=list)  # List of difference details

    status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('PROCESSING', 'Processing'),
            ('COMPLETED', 'Completed'),
            ('FAILED', 'Failed'),
        ],
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'pdf_comparisons'
        ordering = ['-created_at']

    def __str__(self):
        return f"Comparison {self.id} - {self.status}"


class PDFComparisonProcessor:
    """
    Compare two PDF files and generate diff report
    """

    def __init__(self, file1_path, file2_path):
        self.file1_path = file1_path
        self.file2_path = file2_path
        self.differences = []

    def compare(self):
        """
        Main comparison method
        Returns similarity score and list of differences
        """
        # Read both PDFs
        reader1 = PdfReader(self.file1_path)
        reader2 = PdfReader(self.file2_path)

        # Compare page counts
        pages1 = len(reader1.pages)
        pages2 = len(reader2.pages)

        if pages1 != pages2:
            self.differences.append({
                'type': 'page_count',
                'message': f'Different page counts: {pages1} vs {pages2}',
                'severity': 'high'
            })

        # Compare each page
        max_pages = max(pages1, pages2)
        text_similarities = []

        for page_num in range(max_pages):
            if page_num < pages1 and page_num < pages2:
                # Compare text content
                text1 = reader1.pages[page_num].extract_text()
                text2 = reader2.pages[page_num].extract_text()

                similarity = self.calculate_text_similarity(text1, text2)
                text_similarities.append(similarity)

                if similarity < 95:  # Less than 95% similar
                    diff_details = self.get_text_differences(text1, text2)
                    self.differences.append({
                        'type': 'text_difference',
                        'page': page_num + 1,
                        'similarity': round(similarity, 2),
                        'details': diff_details[:500],  # Truncate for storage
                        'severity': 'medium' if similarity > 70 else 'high'
                    })

        # Calculate overall similarity
        overall_similarity = sum(text_similarities) / len(text_similarities) if text_similarities else 0

        return {
            'similarity_score': round(overall_similarity, 2),
            'differences': self.differences,
            'pages_compared': min(pages1, pages2),
            'pages_with_differences': len([d for d in self.differences if d['type'] == 'text_difference'])
        }

    def calculate_text_similarity(self, text1, text2):
        """
        Calculate similarity between two text strings
        Returns percentage (0-100)
        """
        matcher = SequenceMatcher(None, text1, text2)
        return matcher.ratio() * 100

    def get_text_differences(self, text1, text2):
        """
        Get detailed text differences
        """
        from difflib import unified_diff

        diff = list(unified_diff(
            text1.splitlines(),
            text2.splitlines(),
            lineterm='',
            n=0  # No context lines
        ))

        return '\n'.join(diff[:100])  # Limit to first 100 differences

    def generate_visual_diff(self, output_path):
        """
        Generate visual diff highlighting differences
        (This would use pdf2image to convert pages and highlight diffs)
        """
        from pdf2image import convert_from_path

        # Convert both PDFs to images
        images1 = convert_from_path(self.file1_path, dpi=150)
        images2 = convert_from_path(self.file2_path, dpi=150)

        # Compare images and highlight differences
        diff_images = []
        for img1, img2 in zip(images1, images2):
            # Calculate pixel differences
            diff_img = ImageChops.difference(img1, img2)

            # Enhance differences
            diff_img = diff_img.convert('L')
            threshold = 30
            diff_img = diff_img.point(lambda p: 255 if p > threshold else 0)

            # Overlay on original
            img1_copy = img1.copy()
            draw = ImageDraw.Draw(img1_copy, 'RGBA')

            # Highlight differences in red
            diff_pixels = diff_img.load()
            img_pixels = img1_copy.load()
            for y in range(diff_img.height):
                for x in range(diff_img.width):
                    if diff_pixels[x, y] > 0:
                        # Draw red highlight
                        draw.point((x, y), fill=(255, 0, 0, 128))

            diff_images.append(img1_copy)

        # Save as multi-page PDF
        if diff_images:
            diff_images[0].save(
                output_path, 'PDF',
                save_all=True,
                append_images=diff_images[1:] if len(diff_images) > 1 else []
            )

        return output_path
