from typing import List, Dict, Any
import re
import uuid

class Paragrapher:
    def __init__(self):
        pass

    def process(self, pages_content: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Splits extracted text into atomic paragraphs.
        
        Args:
            pages_content: List of dicts with 'page_number' and 'text'.
            
        Returns:
            List of paragraph dictionaries with:
            - paragraph_id
            - page_number
            - paragraph_number (if detected)
            - raw_text
        """
        paragraphs = []
        
        for page in pages_content:
            page_num = page["page_number"]
            text = page["text"]
            
            # Simple heuristic splitting: split by double newlines
            # In a real legal document, we might look for "1. ", "2. " etc.
            # For now, we clean up the text first
            
            # Normalize whitespace but keep paragraph breaks (roughly)
            # Assuming double newline indicates a paragraph break in the extraction
            raw_paras = text.split('\n\n')
            
            for raw_para in raw_paras:
                cleaned_text = raw_para.strip()
                if not cleaned_text:
                    continue
                
                # Check for explicit numbering (e.g. "1. ", "23. ") at start
                para_number = None
                match = re.match(r'^(\d+)\.\s', cleaned_text)
                if match:
                    para_number = int(match.group(1))
                
                paragraphs.append({
                    "paragraph_id": str(uuid.uuid4()),
                    "page_number": page_num,
                    "paragraph_number": para_number,
                    "raw_text": cleaned_text
                })
                
        return paragraphs
