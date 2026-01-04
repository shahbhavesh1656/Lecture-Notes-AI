"""
PDF Processing Service
Extracts text from PDF files
"""

import pdfplumber
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Handles PDF text extraction"""

    def __init__(self):
        logger.info("PDF Processor initialized")

    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a PDF file
        Args:
            file_path: Path to PDF
        Returns:
            Extracted text
        """
        logger.info(f"Extracting text from PDF: {file_path}")
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            logger.info(f"PDF text extraction complete. Length: {len(text)} chars")
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            raise
