from typing import Dict, List, Optional
from app.models.query import TaskType, CaseType, QuestionConfig, QueryContext, QueryAnalysisResult
import re
import spacy

# Try to load spaCy model, fallback if not available (requires download)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Fallback to simple blank model if not downloaded yet
    from spacy.lang.en import English
    nlp = English()

class QueryCompletionEngine:
    """Ensures all required fields are collected before processing"""
    
    REQUIRED_FIELDS_MAP = {
        TaskType.ARGUMENT_GENERATION: [
            "case_type",
            "jurisdiction",
            "legal_issue",
            "side_representing"
        ],
        TaskType.DOCUMENT_DRAFTING: [
            "case_type",
            "jurisdiction",
            "document_type",
            "party_details"
        ],
        TaskType.CROSS_EXAMINATION: [
            "witness_type",
            "witness_statement"
        ]
    }
    
    QUESTION_TEMPLATES = {
        "case_type": QuestionConfig(
            field="case_type",
            question_text="What type of case is this?",
            input_type="mcq",
            options=[e.value for e in CaseType],
            is_required=True
        ),
        "jurisdiction": QuestionConfig(
            field="jurisdiction",
            question_text="Which court has jurisdiction?",
            input_type="dropdown",
            options=[
                "Supreme Court of India",
                "Delhi High Court",
                "Bombay High Court",
                "Madras High Court",
                "Karnataka High Court",
                "Calcutta High Court"
            ],
            is_required=True
        ),
        "side_representing": QuestionConfig(
            field="side_representing",
            question_text="Which side are you representing?",
            input_type="mcq",
            options=["Petitioner", "Respondent", "Appellant", "Defendant"],
            is_required=True
        )
    }
    
    def analyze_query(self, 
                     user_query: str, 
                     task_type: TaskType,
                     existing_context: Optional[Dict] = None) -> QueryAnalysisResult:
        """
        Determine what information is missing from the query
        """
        required_fields = self.REQUIRED_FIELDS_MAP.get(task_type, [])
        existing_context = existing_context or {}
        
        # Extract entities from query using NER
        extracted_entities = self._extract_entities(user_query)
        
        # Merge with existing context
        merged_context = {**existing_context, **extracted_entities}
        
        # Identify missing fields
        missing_fields = [
            field for field in required_fields 
            if field not in merged_context or not merged_context[field]
        ]
        
        # Generate clarification questions
        clarification_questions = [
            self.QUESTION_TEMPLATES[field]
            for field in missing_fields
            if field in self.QUESTION_TEMPLATES
        ]
        
        return QueryAnalysisResult(
            is_complete=len(missing_fields) == 0,
            missing_fields=missing_fields,
            extracted_data=merged_context,
            clarification_questions=clarification_questions
        )
    
    def _extract_entities(self, query: str) -> Dict:
        """Extract legal entities using NER"""
        doc = nlp(query)
        
        entities = {}
        
        query_lower = query.lower()
        
        # Extract case type
        if any(word in query_lower for word in ["criminal", "ipc", "crpc"]):
            entities["case_type"] = CaseType.CRIMINAL
        elif any(word in query_lower for word in ["civil", "cpc"]):
            entities["case_type"] = CaseType.CIVIL
        
        # Extract jurisdiction
        jurisdiction_keywords = {
            "Supreme Court": "Supreme Court of India",
            "Delhi High Court": "Delhi High Court",
            "High Court": "High Court", # Generic fallback
            "District Court": "District Court"
        }
        for key, value in jurisdiction_keywords.items():
            if key.lower() in query_lower:
                entities["jurisdiction"] = value
                break
        
        # Extract side representing
        side_keywords = {
            "petitioner": "Petitioner",
            "respondent": "Respondent",
            "appellant": "Appellant",
            "defendant": "Defendant",
            "accused": "Accused",  # Can map to existing types or be added
            "prosecution": "prosecution"
        }
        for key, value in side_keywords.items():
            if key.lower() in query_lower:
                # Map Accused/Prosecution to standard types if needed, for now just pass through
                entities["side_representing"] = value
                break
                
        # Extract document type
        doc_keywords = {
            "bail application": "Bail Application",
            "petition": "Petition",
            "affidavit": "Affidavit",
            "reply": "Reply",
            "notice": "Notice"
        }
        for key, value in doc_keywords.items():
            if key.lower() in query_lower:
                entities["document_type"] = value
                break

        # Extract sections and infer legal issue
        sections = self._extract_sections(query)
        if sections:
            entities["relevant_sections"] = sections
            # If we have sections but no explicit legal issue, use the sections as the issue
            if "legal_issue" not in entities:
                entities["legal_issue"] = f"Offense under {', '.join(sections)}"
        
        return entities
    
    def _extract_sections(self, text: str) -> List[str]:
        """Extract Indian legal sections"""
        patterns = [
            r'Section\s+\d+[A-Z]?\s+(?:of\s+)?(?:IPC|CrPC|CPC|NI Act)',
            r'Art(?:icle)?\s+\d+[A-Z]?',
            r'Order\s+\d+\s+Rule\s+\d+'
        ]
        
        sections = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            sections.extend(matches)
        
        return list(set(sections))

query_completion_engine = QueryCompletionEngine()
