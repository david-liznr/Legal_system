
import os
import json
import csv
import re
import sys
from typing import List, Dict, Any

# Add the project root to sys.path to allow absolute imports
# Assuming the script is in e:\work\Liznr_legal\backend\app\legal_processing
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

# Imports for database
try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    from app.core.config import settings
    from app.models.document.py import DocumentChunk # If it's a file, we might need a different import
except ImportError:
    # Fallback to local import if needed
    pass

# Configure paths
CSV_PATH = r"e:\work\Legal_data\bns_sections.csv"
DATA_DIR = os.path.join(current_dir, "data")
OUTPUT_FILE = os.path.join(DATA_DIR, "phase2_vectors.json")

# Ensure data dir exists
os.makedirs(DATA_DIR, exist_ok=True)

# Check for sentence_transformers availability
try:
    from sentence_transformers import SentenceTransformer
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    print("WARNING: sentence-transformers not installed. Using mock embeddings.")

def load_csv_data(path: str) -> List[Dict[str, Any]]:
    """Loads and parses the BNS CSV data."""
    print(f"Loading data from {path}...")
    sections = []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sections.append(row)
        print(f"Successfully loaded {len(sections)} sections.")
        return sections
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return []

def legal_chunk_text(text: str, section_info: Dict[str, str]) -> List[Dict[str, Any]]:
    """Splits legal text into semantic chunks."""
    if not text:
        return []

    pattern = r'(\n\(\d+\)|\n\([a-z]\)|\nIllustration\.|\nExplanation\.|\nExplanation \d+\.)'
    working_text = "\n" + text
    parts = re.split(pattern, working_text)
    
    chunks = []
    current_chunk_text = ""
    chunk_metadata = {
        "act": "BNS",
        "chapter": section_info.get('Chapter'),
        "chapter_name": section_info.get('Chapter_name'),
        "section": section_info.get('Section'),
        "section_name": section_info.get('Section_name'),
    }

    i = 0
    while i < len(parts):
        part = parts[i]
        if not part:
            i += 1
            continue
            
        clean_part = part.strip()
        if re.match(r'^(\(\d+\)|\([a-z]\)|Illustration\.|Explanation\.|Explanation \d+\.)$', clean_part):
            if current_chunk_text:
                chunks.append({"text": current_chunk_text.strip(), "metadata": chunk_metadata.copy()})
            current_chunk_text = clean_part + " "
            if i + 1 < len(parts):
                current_chunk_text += parts[i+1].strip()
                i += 1
        else:
            current_chunk_text += part.strip()
        i += 1

    if current_chunk_text:
        chunks.append({"text": current_chunk_text.strip(), "metadata": chunk_metadata.copy()})

    if not chunks and text:
        chunks.append({"text": text.strip(), "metadata": chunk_metadata.copy()})

    return chunks

def save_to_db(chunks: List[Dict[str, Any]]):
    """Saves chunks to PGVector database."""
    print(f"Saving {len(chunks)} chunks to database...")
    try:
        from app.core.database import engine
        from sqlalchemy.orm import Session
        from pgvector.sqlalchemy import Vector
        
        # Correct import for the model
        from app.models.document import DocumentChunk
        
        with Session(engine) as session:
            # Ensure pgvector extension exists
            session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            session.commit()
            
            # Upsert chunks (using basic cleanup for simplicity)
            # In a real app, we'd check for duplicates by ID in metadata
            db_objects = []
            for chunk in chunks:
                obj = DocumentChunk(
                    text=chunk["text"],
                    embedding=chunk["embedding"],
                    metadata_=chunk["metadata"],
                    case_type="Statute", # Identifying BNS as Statute
                    court="BNS"
                )
                db_objects.append(obj)
            
            session.bulk_save_objects(db_objects)
            session.commit()
            print(f"Successfully saved {len(db_objects)} chunks to PGVector.")
            
    except ImportError as e:
        print(f"Database import error: {e}. Ensure pgvector and sqlalchemy are installed.")
    except Exception as e:
        print(f"Error saving to DB: {e}")

def generate_embeddings(chunks: List[Dict[str, Any]]):
    """Generates embeddings for a list of text chunks."""
    texts = [c['text'] for c in chunks]
    if not HAS_TRANSFORMERS:
        return [[0.1] * 768 for _ in texts]

    model_name = 'all-mpnet-base-v2' 
    print(f"Generating embeddings for {len(texts)} chunks...")
    try:
        model = SentenceTransformer(model_name)
        embeddings = model.encode(texts)
        return embeddings.tolist()
    except Exception as e:
        print(f"Error generating embeddings: {e}")
        return [[0.1] * 768 for _ in texts]

def main():
    if not os.path.exists(CSV_PATH):
        print(f"Error: CSV file not found at {CSV_PATH}")
        return

    raw_data = load_csv_data(CSV_PATH)
    all_chunks_with_vectors = []

    print("Processing sections...")
    # Process ALL sections as requested
    for idx, section_row in enumerate(raw_data):
        if idx % 50 == 0:
            print(f"  Processed {idx}/{len(raw_data)} sections...")
            
        section_chunks = legal_chunk_text(section_row['Description'], section_row)
        if not section_chunks: continue

        embeddings = generate_embeddings(section_chunks)
        
        for i, chunk in enumerate(section_chunks):
            chunk["embedding"] = embeddings[i]
            sec_num = section_row['Section'].replace(' ', '_')
            chunk["metadata"]["chunk_id"] = f"BNS_S{sec_num}_C{i}"
            all_chunks_with_vectors.append(chunk)

    # 1. Save to JSON
    print(f"Saving to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_chunks_with_vectors, f, indent=4, ensure_ascii=False)
    
    # 2. Save to PGVector Database
    save_to_db(all_chunks_with_vectors)
    
    print(f"Phase 2 complete. {len(all_chunks_with_vectors)} vectors processed.")

if __name__ == "__main__":
    main()
