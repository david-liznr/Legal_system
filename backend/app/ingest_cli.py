import argparse
import sys
import os
import logging
from app.ingestion.pipeline import IngestionPipeline

# Config logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Ingest Legal PDF into World-1")
    parser.add_argument("--file", required=True, help="Path to the PDF file")
    parser.add_argument("--type", required=True, choices=["JUDGMENT", "STATUTE"], help="Type of document")
    parser.add_argument("--url", help="Source URL", default="")
    parser.add_argument("--court", default="Supreme Court", help="Court Name (for Judgments)")
    
    args = parser.parse_args()
    
    file_path = args.file
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        sys.exit(1)
        
    # Construct metadata
    metadata = {
        "document_type": args.type,
        "source_url": args.url,
        "court": args.court,
        "jurisdiction": "India",
        "case_id": os.path.basename(file_path), # MVP: use filename as ID
        "title": os.path.basename(file_path) # MVP
    }
    
    pipeline = IngestionPipeline()
    try:
        pipeline.run(file_path, metadata)
        logger.info("Ingestion Successful!")
    except Exception as e:
        logger.error(f"Ingestion Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
