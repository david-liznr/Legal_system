from typing import Dict, List, Optional
from pydantic import BaseModel
from enum import Enum

class CaseType(str, Enum):
    CIVIL = "Civil"
    CRIMINAL = "Criminal"
    COMMERCIAL = "Commercial"
    CONSTITUTIONAL = "Constitutional"
    WRIT = "Writ"

class TaskType(str, Enum):
    ARGUMENT_GENERATION = "argument_generation"
    DOCUMENT_DRAFTING = "document_drafting"
    CROSS_EXAMINATION = "cross_examination"
    CASE_SEARCH = "case_search"

class QuestionConfig(BaseModel):
    """Configuration for clarification question"""
    field: str
    question_text: str
    input_type: str  # "mcq", "dropdown", "yes_no", "text"
    options: Optional[List[str]] = None
    is_required: bool = True

class QueryContext(BaseModel):
    """Structured query context"""
    task_type: TaskType
    case_type: Optional[CaseType] = None
    jurisdiction: Optional[str] = None
    relevant_sections: Optional[List[str]] = None
    side_representing: Optional[str] = None
    legal_issue: Optional[str] = None
    document_type: Optional[str] = None
    party_details: Optional[Dict[str, str]] = None
    witness_type: Optional[str] = None
    witness_statement: Optional[str] = None

class QueryAnalysisResult(BaseModel):
    is_complete: bool
    missing_fields: List[str]
    extracted_data: Dict
    clarification_questions: List[QuestionConfig]
