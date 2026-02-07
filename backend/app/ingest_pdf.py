import sys
import os
from typing import List
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from app.core.database import SessionLocal
from app.models.document import DocumentChunk

# 1. WHERE IS THE DATA STORED?
# The data is stored in your PostgreSQL database (in the 'document_chunks' table).
# The 'embedding' column uses the 'pgvector' extension to store the vector representation.

def ingest_pdf(file_path: str):
    print(f"Processing {file_path}...")
    
    # 2. HOW DO WE DO IT FROM A PDF?
    
    # Step A: Extract Text
    reader = PdfReader(file_path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    
    # Step B: Chunk the Text (Simple splitting by 1000 chars for demo)
    # in production, use a smarter splitter (e.g., RecursiveCharacterTextSplitter)
    chunk_size = 1000
    chunks = [full_text[i:i+chunk_size] for i in range(0, len(full_text), chunk_size)]
    
    # Step C: Embed
    print("Loading model...")
    model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
    
    print(f"Embedding {len(chunks)} chunks...")
    session = SessionLocal()
    
    for i, chunk_text in enumerate(chunks):
        embedding = model.encode(chunk_text).tolist()
        
        # Step D: Store in Postgres
        db_obj = DocumentChunk(
            text=chunk_text,
            embedding=embedding,
            metadata_={"source": os.path.basename(file_path), "chunk_index": i},
            case_type="General", # You can infer this or pass as arg
            court="Any"
        )
        session.add(db_obj)
    
    session.commit()
    print(f"Successfully stored {len(chunks)} chunks in PostgreSQL.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m app.ingest_pdf <path_to_pdf>")
        sys.exit(1)
    
    ingest_pdf(sys.argv[1])
