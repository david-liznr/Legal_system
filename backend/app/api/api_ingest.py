from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from app.ingestion.pipeline import IngestionPipeline
import shutil
import os
import uuid
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

def run_pipeline_task(file_path: str, metadata: dict):
    pipeline = IngestionPipeline()
    try:
        pipeline.run(file_path, metadata)
    except Exception as e:
        logger.error(f"Background ingestion failed: {e}")
    finally:
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)

@router.post("/admin/ingest/pdf")
async def ingest_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    document_type: str = Form(..., regex="^(JUDGMENT|STATUTE)$"),
    court: str = Form("Supreme Court"),
    source_url: str = Form("")
):
    """
    Ingest a legal PDF.
    This is an async operation. The file is saved and processed in the background.
    """
    # Save file temporarily
    temp_filename = f"temp_{uuid.uuid4()}_{file.filename}"
    temp_path = os.path.join("tmp", temp_filename)
    
    # Ensure tmp dir exists
    os.makedirs("tmp", exist_ok=True)
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    metadata = {
        "document_type": document_type,
        "court": court,
        "source_url": source_url,
        "jurisdiction": "India",
        "case_id": file.filename, # MVP
        "title": file.filename
    }
    
    background_tasks.add_task(run_pipeline_task, temp_path, metadata)
    
    return {"message": "Ingestion started successfully", "case_id": metadata["case_id"]}
