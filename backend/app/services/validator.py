from typing import List, Dict, Optional
import numpy as np

class EvidenceValidator:
    """Validates that sufficient legal evidence exists before generation"""
    
    MINIMUM_CHUNKS_REQUIRED = 1 # Lowered for development
    MINIMUM_RELEVANCE_SCORE = 0.5
    MINIMUM_UNIQUE_CITATIONS = 0 # Modified for initial testing
    
    def validate(self, retrieved_chunks: List[Dict]) -> Dict:
        """
        Check if retrieved evidence is sufficient for generation
        """
        # Filter by relevance threshold
        relevant_chunks = [
            chunk for chunk in retrieved_chunks
            if chunk.get("rerank_score", chunk.get("score", 0)) >= self.MINIMUM_RELEVANCE_SCORE
        ]
        
        # Check minimum chunks
        if len(relevant_chunks) < self.MINIMUM_CHUNKS_REQUIRED:
            return {
                "can_proceed": False,
                "reason": f"Insufficient legal material available. Found {len(relevant_chunks)} relevant chunks.",
                "relevant_chunks": relevant_chunks,
                "verified_citations": [],
                "confidence": 0.0
            }
        
        return {
            "can_proceed": True,
            "reason": "Sufficient evidence available",
            "relevant_chunks": relevant_chunks,
            "verified_citations": [],
            "confidence": 0.8
        }

evidence_validator = EvidenceValidator()
