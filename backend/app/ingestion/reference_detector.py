from typing import List, Dict, Any
import re

class ReferenceDetector:
    def __init__(self):
        # Regex for "Section <number> IPC" or "Section <number> of Indian Penal Code" etc.
        # This is a basic MVP version.
        self.statute_pattern = re.compile(r'Section\s+(\d+[A-Z]*)\s+(?:of\s+the\s+)?([A-Za-z\s]+)', re.IGNORECASE)
        
        # Regex for citations like "(2018) 3 SCC 123"
        # Adapting to match common Indian legal citations
        self.citation_pattern = re.compile(r'\(\d{4}\)\s+\d+\s+SCC\s+\d+')

    def detect(self, text: str) -> Dict[str, List[str]]:
        """
        Detects statutes and citations in text.
        
        Returns:
            Dict with 'statutes' and 'citations' lists.
        """
        statutes = []
        citations = []
        
        # Detect Statutes
        for match in self.statute_pattern.finditer(text):
            section = match.group(1)
            act = match.group(2).strip()
            # Basic filter to ensure it looks like an Act
            if len(act) > 2: 
                statutes.append(f"Section {section} {act}")
            
        # Detect Citations
        # Use findall for simple string matches
        citations = self.citation_pattern.findall(text)
        
        return {
            "statutes": list(set(statutes)), # Unique
            "citations": list(set(citations)) # Unique
        }
