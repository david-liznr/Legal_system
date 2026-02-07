from sqlalchemy import Column, Integer, String, Text, Float, JSON
from pgvector.sqlalchemy import Vector
from app.core.database import Base # We will create this next

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    # Using 768 dimensions for all-mpnet-base-v2
    embedding = Column(Vector(768))
    metadata_ = Column(JSON, default={})
    
    # For filtering
    case_type = Column(String, index=True, nullable=True)
    court = Column(String, index=True, nullable=True)
