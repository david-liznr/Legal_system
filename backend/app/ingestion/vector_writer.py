from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.document import DocumentChunk
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class VectorWriter:
    def __init__(self):
        pass

    def write_paragraph(self, paragraph: Dict[str, Any], embedding: List[float], case_metadata: Dict[str, Any]):
        """
        Writes a single paragraph vector to Postgres.
        """
        session = SessionLocal()
        try:
            # Metadata construction
            metadata = {
                "paragraph_id": paragraph["paragraph_id"],
                "case_id": case_metadata.get("case_id"),
                "authority_level": case_metadata.get("authority_level", "SC"),
                "verified": True,
                "page_number": paragraph.get("page_number"),
                "paragraph_number": paragraph.get("paragraph_number")
            }
            
            db_obj = DocumentChunk(
                text=paragraph["raw_text"],
                embedding=embedding,
                metadata_=metadata,
                case_type=case_metadata.get("document_type", "JUDGMENT"),
                court=case_metadata.get("court", "Supreme Court")
            )
            
            session.add(db_obj)
            session.commit()
            
        except Exception as e:
            logger.error(f"Error writing vector to DB: {e}")
            session.rollback()
            raise
        finally:
            session.close()

    def write_batch(self, paragraphs: List[Dict[str, Any]], embeddings: List[List[float]], case_metadata: Dict[str, Any]):
        session = SessionLocal()
        try:
            db_objects = []
            for i, para in enumerate(paragraphs):
                metadata = {
                    "paragraph_id": para["paragraph_id"],
                    "case_id": case_metadata.get("case_id"),
                    "authority_level": case_metadata.get("authority_level", "SC"),
                    "verified": True,
                    "page_number": para.get("page_number"),
                    "paragraph_number": para.get("paragraph_number")
                }
                
                db_obj = DocumentChunk(
                    text=para["raw_text"],
                    embedding=embeddings[i],
                    metadata_=metadata,
                    case_type=case_metadata.get("document_type", "JUDGMENT"),
                    court=case_metadata.get("court", "Supreme Court")
                )
                db_objects.append(db_obj)
            
            session.add_all(db_objects)
            session.commit()
        except Exception as e:
            logger.error(f"Error writing vector batch: {e}")
            session.rollback()
            raise
        finally:
            session.close()
