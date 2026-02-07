from pypdf import PdfReader
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class PDFExtractor:
    def __init__(self):
        pass

    def extract(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Extracts text from a PDF file page by page.
        
        Args:
            file_path: Path to the PDF file.
            
        Returns:
            List of dictionaries containing page_number and text.
        """
        logger.info(f"Extracting text from {file_path}")
        try:
            reader = PdfReader(file_path)
            pages_content = []
            
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                # Basic check for scanned PDF (if text is empty or very short)
                # In real world-1, we would trigger OCR here.
                if not text or len(text.strip()) < 10:
                    logger.warning(f"Page {i+1} seems empty or scanned. OCR not yet implemented.")
                    # TODO: Implement OCR fallback
                    text = "" 
                
                pages_content.append({
                    "page_number": i + 1,
                    "text": text
                })
                
            return pages_content
            
        except Exception as e:
            logger.error(f"Failed to extract PDF: {e}")
            raise
