import sys
import os
from unittest.mock import MagicMock
import logging

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.ingestion.pipeline import IngestionPipeline

# Mock logging to see output
logging.basicConfig(level=logging.INFO)

def test_pipeline():
    print("Testing Ingestion Pipeline Logic...")
    
    pipeline = IngestionPipeline()
    
    # Mock Extractor to avoid needing a real PDF
    pipeline.pdf_extractor.extract = MagicMock(return_value=[
        {
            "page_number": 1,
            "text": "1. This is a test paragraph.\n\n2. This is another paragraph mentioning Section 302 IPC."
        }
    ])
    
    # Mock Neo4j Driver to avoid needing DB connection
    pipeline.kg_writer.driver = MagicMock()
    pipeline.kg_writer.driver.session.return_value.__enter__.return_value.run = MagicMock()
    
    # Mock Postgres Session to avoid DB
    pipeline.vector_writer.write_batch = MagicMock()
    
    # Run
    metadata = {
        "document_type": "STATUTE",
        "jurisdiction": "India",
        "case_id": "test_case",
        "title": "Test Case"
    }
    
    try:
        pipeline.run("dummy.pdf", metadata)
        print("Pipeline ran successfully!")
    except Exception as e:
        print(f"Pipeline failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_pipeline()
