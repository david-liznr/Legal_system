
import os
import json
import sys
from typing import List, Dict, Any

# Add project root to sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

# Check for sentence_transformers
try:
    from sentence_transformers import SentenceTransformer
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

def get_query_embedding(query: str):
    """Generates embedding for the search query."""
    if not HAS_TRANSFORMERS:
        print("Error: sentence-transformers not installed. Cannot generate query embedding.")
        return None
    
    model = SentenceTransformer('all-mpnet-base-v2')
    return model.encode(query).tolist()

def search_json(query_embedding: List[float], top_k: int = 3):
    """Searches the local JSON file using simple cosine similarity (mocked for simplicity)."""
    file_path = os.path.join(current_dir, "data", "phase2_vectors.json")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
    
    print(f"Loading vectors from {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    import numpy as np
    
    # Simple dot product search (assuming normalized vectors)
    results = []
    q_vec = np.array(query_embedding)
    
    print(f"Calculating similarity for {len(data)} chunks...")
    for chunk in data:
        c_vec = np.array(chunk['embedding'])
        score = np.dot(q_vec, c_vec)
        results.append((score, chunk))
    
    # Sort by score descending
    results.sort(key=lambda x: x[0], reverse=True)
    
    print(f"\nTop {top_k} results (JSON Search):")
    for score, chunk in results[:top_k]:
        metadata = chunk.get('metadata', {})
        print(f"--- Score: {score:.4f} ---")
        print(f"Section {metadata.get('section')}: {metadata.get('section_name')}")
        print(f"Text: {chunk['text'][:200]}...")
        print()

def search_db(query_embedding: List[float], top_k: int = 3):
    """Searches the PGVector database."""
    try:
        from app.core.database import engine
        from sqlalchemy import text
        
        with engine.connect() as conn:
            # PGVector <-> is L2 distance, <=> is cosine distance
            # We use <=> for cosine similarity search (1 - cosine similarity)
            query = text("""
                SELECT text, metadata_, embedding <=> :embedding as distance
                FROM document_chunks
                ORDER BY distance
                LIMIT :limit
            """)
            
            # Format embedding for PGVector (string representation of list)
            embedding_str = str(query_embedding)
            
            result = conn.execute(query, {"embedding": embedding_str, "limit": top_k})
            
            print(f"\nTop {top_k} results (PGVector Search):")
            for row in result:
                metadata = row.metadata_
                print(f"--- Distance: {row.distance:.4f} ---")
                print(f"Section {metadata.get('section')}: {metadata.get('section_name')}")
                print(f"Text: {row.text[:200]}...")
                print()
                
    except Exception as e:
        print(f"Database search error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        test_query = "What are the punishments for murder?"
    else:
        test_query = " ".join(sys.argv[1:])
    
    print(f"Testing semantic search for: '{test_query}'")
    
    q_emb = get_query_embedding(test_query)
    if q_emb:
        # You can choose to test either or both
        # search_json(q_emb, top_k=3)
        search_db(q_emb, top_k=3)
