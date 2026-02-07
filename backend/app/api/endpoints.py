from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
from app.models.query import QueryContext, QueryAnalysisResult, TaskType
from app.services.query_engine import query_completion_engine
from app.services.retriever import retriever
from app.services.validator import evidence_validator
from app.services.hallucination import hallucination_detector
from app.services.generation import generation_service

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    task_type: TaskType = TaskType.ARGUMENT_GENERATION
    current_context: Optional[Dict] = None

class ProcessingResponse(BaseModel):
    step: str # "clarification", "insufficient_evidence", "success"
    data: Dict
    message: Optional[str] = None


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5

@router.post("/legal-search")
async def legal_search(request: SearchRequest):
    """
    Perform hybrid search (Vector + Graph) for legal sections
    """
    # Create an empty context for high-level search
    context = QueryContext(task_type=TaskType.CASE_SEARCH)
    
    results = retriever.retrieve(request.query, context, top_k=request.top_k)
    
    if not results:
        raise HTTPException(status_code=404, detail="No relevant legal material found.")
        
    return {
        "query": request.query,
        "results": results,
        "total": len(results)
    }

@router.post("/process", response_model=ProcessingResponse)
async def process_query(request: QueryRequest):
    # 1. Analyze Query
    analysis: QueryAnalysisResult = query_completion_engine.analyze_query(
        request.query, 
        request.task_type, 
        request.current_context
    )
    
    if not analysis.is_complete:
        return ProcessingResponse(
            step="clarification",
            data=analysis.model_dump(),
            message="Please provide missing information."
        )
    
    # 2. Retrieve Documents
    # Convert extracted data to QueryContext
    # Note: simplistic conversion for demo
    context = QueryContext(task_type=request.task_type, **analysis.extracted_data)
    
    retrieved_chunks = retriever.retrieve(request.query, context)
    
    # 3. Validate Evidence
    validation = evidence_validator.validate(retrieved_chunks)
    
    if not validation["can_proceed"]:
        return ProcessingResponse(
            step="insufficient_evidence",
            data={"reason": validation["reason"]},
            message="Insufficient legal material found."
        )
    
    # 4. Generate Response
    generated_text = generation_service.generate_response(
        request.query, 
        validation["relevant_chunks"]
    )
    
    # 5. Detect Hallucinations
    is_hallucinated, citations = hallucination_detector.detect_hallucinated_citations(generated_text)
    
    return ProcessingResponse(
        step="success",
        data={
            "response": generated_text,
            "citations": citations,
            "sources": validation["relevant_chunks"]
        }
    )
