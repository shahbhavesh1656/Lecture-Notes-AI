"""
DOCX Processing Service
Extracts text from DOCX files
"""

import docx
import logging

logger = logging.getLogger(__name__)

class DOCXProcessor:
    """Handles DOCX text extraction"""

    def __init__(self):
        logger.info("DOCX Processor initialized")

    def extract_text(self, file_path: str) -> str:
        """
        Extract text from DOCX file
        Args:
            file_path: Path to DOCX
        Returns:
            Extracted text
        """
        logger.info(f"Extracting text from DOCX: {file_path}")
        try:
            doc = docx.Document(file_path)
            full_text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text.strip())
            text = "\n".join(full_text)
            logger.info(f"DOCX text extraction complete. Length: {len(text)} chars")
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            raise
