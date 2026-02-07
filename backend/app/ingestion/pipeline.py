import logging
from typing import Dict, Any
from app.ingestion.pdf_extractor import PDFExtractor
from app.ingestion.paragrapher import Paragrapher
from app.ingestion.reference_detector import ReferenceDetector
from app.ingestion.kg_writer import KGWriter
from app.ingestion.embedding_service import EmbeddingService
from app.ingestion.vector_writer import VectorWriter

logger = logging.getLogger(__name__)

class IngestionPipeline:
    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.paragrapher = Paragrapher()
        self.reference_detector = ReferenceDetector()
        self.kg_writer = KGWriter()
        self.embedding_service = EmbeddingService()
        self.vector_writer = VectorWriter()

    def run(self, file_path: str, metadata: Dict[str, Any]):
        """
        Runs the full ingestion pipeline:
        1. Extract Text
        2. Paragraph Segmentation
        3. Reference Detection
        4. Write to KG (Neo4j)
        5. Embed Text
        6. Write to Vector DB (Postgres)
        """
        logger.info(f"Starting ingestion for {file_path}")
        
        # 1. Extract
        logger.info("Step 1: Extracting text...")
        pages_content = self.pdf_extractor.extract(file_path)
        
        # 2. Segment
        logger.info("Step 2: Segmenting paragraphs...")
        paragraphs = self.paragrapher.process(pages_content)
        
        # 3. Detect References
        logger.info("Step 3: Detecting references...")
        for para in paragraphs:
            refs = self.reference_detector.detect(para["raw_text"])
            para["statutes"] = refs["statutes"]
            para["citations"] = refs["citations"]
            
        # 4. Write to KG
        logger.info("Step 4: Writing to Knowledge Graph...")
        self.kg_writer.write_case_nodes(metadata, paragraphs)
        
        # 5. Embed
        logger.info("Step 5: Generating embeddings...")
        texts = [p["raw_text"] for p in paragraphs]
        embeddings = self.embedding_service.embed_batch(texts)
        
        # 6. Write to Vector DB
        logger.info("Step 6: Writing to Vector Database...")
        self.vector_writer.write_batch(paragraphs, embeddings, metadata)
        
        logger.info("Ingestion complete.")
        self.close()

    def close(self):
        self.kg_writer.close()
