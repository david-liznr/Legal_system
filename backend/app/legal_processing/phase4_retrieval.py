
import os
import json
from .config import DATA_DIR

# Mock imports for where we would connect to DBs
# from .phase2_vector_db import generate_embeddings
# from .phase3_graph_db import GraphBuilder

VECTOR_FILE = os.path.join(DATA_DIR, "phase2_vectors.json")

class HybridRetriever:
    def __init__(self):
        print("Initializing Hybrid Retriever...")
        self.vector_data = self._load_vectors()
        # self.graph_client = GraphBuilder(...)

    def _load_vectors(self):
        if os.path.exists(VECTOR_FILE):
            with open(VECTOR_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def vector_search(self, query, top_k=3):
        print(f"Performing Vector Search for: '{query}'")
        # 1. Embed query
        # query_emb = generate_embeddings([query])[0]
        
        # 2. Similarity Search (Mock Cosine Similarity)
        # In real app: use Pinecone/Weaviate/Faiss
        results = []
        for doc in self.vector_data:
            # Mock score logic
            score = 0.9 if query.lower() in doc['content'].lower() else 0.5
            results.append({"id": doc['id'], "score": score, "content": doc['content'], "source": "vector"})
            
        return sorted(results, key=lambda x: x['score'], reverse=True)[:top_k]

    def graph_search(self, query):
        print(f"Performing Graph Search logic for: '{query}'")
        # 1. Extract entities from query (e.g., "Section 103")
        # 2. Cypher query to find connected nodes
        
        # Mock results
        results = [
            {"id": "Bharatiya_Nyaya_Sanhita_Sec_103", "score": 1.0, "reason": "Direct reference", "source": "graph"}
        ]
        return results

    def hybrid_search(self, query):
        print(f"--- Hybrid Search for: '{query}' ---")
        
        vec_results = self.vector_search(query)
        graph_results = self.graph_search(query)
        
        # Merge and Rerank (Simple Interleaving/Weighted Reciprocal Rank)
        combined = {}
        
        for r in vec_results:
            combined[r['id']] = r
            combined[r['id']]['final_score'] = r['score'] * 0.7 # Weight vector Search
            
        for r in graph_results:
            if r['id'] in combined:
                combined[r['id']]['final_score'] += r['score'] * 0.3 # Boost existing
                combined[r['id']]['source'] = "hybrid"
            else:
                combined[r['id']] = r
                combined[r['id']]['final_score'] = r['score'] * 0.3
                
        # Sort by final score
        ranked_results = sorted(combined.values(), key=lambda x: x.get('final_score', 0), reverse=True)
        return ranked_results

def main():
    retriever = HybridRetriever()
    results = retriever.hybrid_search("punishment for murder")
    
    print("\nTop Results:")
    for r in results:
        print(f"- [{r.get('source')}] {r['id']} (Score: {r.get('final_score'):.2f})")

if __name__ == "__main__":
    main()
