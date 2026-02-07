from typing import List, Dict, Optional
import os
from sqlalchemy import text, select
from app.models.query import QueryContext
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.document import DocumentChunk
from pgvector.sqlalchemy import Vector

try:
    from sentence_transformers import SentenceTransformer, CrossEncoder
except ImportError:
    SentenceTransformer = None
    CrossEncoder = None

try:
    from elasticsearch import Elasticsearch
except ImportError:
    Elasticsearch = None

try:
    from neo4j import GraphDatabase
except ImportError:
    GraphDatabase = None


class HybridRetriever:
    """Combines vector, keyword, and graph-based retrieval"""
    
    def __init__(self):
        # Initialize clients (lazily or with error handling)
        self.embedding_model = None
        if SentenceTransformer:
            try:
                self.embedding_model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
            except Exception as e:
                print(f"Warning: Could not load embedding model: {e}")

        # Elasticsearch
        self.es = None
        if Elasticsearch:
            try:
                self.es = Elasticsearch(settings.ELASTICSEARCH_URL or "http://localhost:9200")
            except Exception:
                pass
        
        # Neo4j
        self.graph_driver = None
        if GraphDatabase and settings.NEO4J_URI:
            try:
                self.graph_driver = GraphDatabase.driver(
                    settings.NEO4J_URI, 
                    auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
                )
            except Exception as e:
                print(f"Warning: Could not connect to Neo4j: {e}")

    def retrieve(self, 
                query: str,
                context: QueryContext,
                top_k: int = 10) -> List[Dict]:
        """
        Perform hybrid retrieval combining three methods
        """
        # 1. Vector search
        vector_results = self._vector_search(query, context, top_k=20)
        
        # 2. Keyword search (BM25)
        keyword_results = self._keyword_search(query, context, top_k=20)
        
        # 3. Graph traversal
        graph_results = self._graph_search(query, context, top_k=10)
        
        # 4. Fusion
        fused_results = self._reciprocal_rank_fusion(
            [vector_results, keyword_results, graph_results]
        )
        
        # 5. Rerank
        reranked_results = self._rerank(query, fused_results, top_k=top_k)
        
        return reranked_results
    
    def _vector_search(self, query: str, context: QueryContext, top_k: int) -> List[Dict]:
        if not self.embedding_model:
            return []
        
        session = SessionLocal()
        try:
            query_vector = self.embedding_model.encode(query).tolist()
            
            # Semantic search using pgvector l2_distance
            # Order by distance (ascending)
            stmt = select(DocumentChunk).order_by(
                DocumentChunk.embedding.l2_distance(query_vector)
            ).limit(top_k)
            
            # Apply filters
            if context.case_type:
                stmt = stmt.where(DocumentChunk.case_type == context.case_type.value)
            if context.jurisdiction:
                stmt = stmt.where(DocumentChunk.court == context.jurisdiction)
            
            results = session.execute(stmt).scalars().all()
            
            return [
                {
                    "chunk_id": str(doc.id),
                    "text": doc.text,
                    "score": 0.9, # Placeholder as l2_distance is distance not similarity
                    "metadata": doc.metadata_,
                    "retrieval_method": "vector"
                }
                for doc in results
            ]
        except Exception as e:
            print(f"Vector search failed: {e}")
            return []
        finally:
            session.close()

    def _keyword_search(self, query: str, context: QueryContext, top_k: int) -> List[Dict]:
         if not self.es:
             return []
         # Implementation similar to guide... simplified for brevity if needed
         return []

    def _graph_search(self, query: str, context: QueryContext, top_k: int) -> List[Dict]:
        if not self.graph_driver:
            return []
        
        import re
        # 1. Extract potential section numbers from query or context
        sec_matches = re.findall(r'[Ss]ection\s+(\d+[A-Z]?)', query)
        if not sec_matches and context.relevant_sections:
            sec_matches = context.relevant_sections
            
        if not sec_matches:
            # If no specific section mentioned, try searching for concepts mentioned in the query
            concepts = re.findall(r'"([^"]+)"', query)
            if not concepts:
                return []
            
            with self.graph_driver.session() as session:
                cypher = """
                MATCH (c:`Legal Concept`) WHERE c.name IN $concepts
                MATCH (s:Section)-[:DEFINES]->(c)
                RETURN s.full_text as text, s.number as number, c.name as concept
                LIMIT $limit
                """
                res = session.run(cypher, concepts=concepts, limit=top_k)
                return [
                    {
                        "chunk_id": f"graph_concept_{record['number']}",
                        "text": record["text"],
                        "metadata": {"number": record["number"], "concept": record["concept"]},
                        "score": 0.8,
                        "retrieval_method": "graph"
                    } for record in res
                ]

        results = []
        try:
            with self.graph_driver.session() as session:
                for sec_num in sec_matches:
                    cypher = """
                    MATCH (s:Section {number: $sec_num})
                    OPTIONAL MATCH (s)-[r:CITES|DEFINES|SUPERSEDES]->(related)
                    RETURN s.full_text as text, s.number as number, 
                           collect({type: type(r), target_id: related.id}) as relations
                    """
                    res = session.run(cypher, sec_num=sec_num)
                    for record in res:
                        if record["text"]:
                            results.append({
                                "chunk_id": f"graph_sec_{sec_num}",
                                "text": record["text"],
                                "metadata": {"number": record["number"], "relations": record["relations"]},
                                "score": 1.0,
                                "retrieval_method": "graph"
                            })
            return results
        except Exception as e:
            print(f"Graph search failed: {e}")
            return []

    def _reciprocal_rank_fusion(self, result_lists: List[List[Dict]], k: int = 60) -> List[Dict]:
        all_docs = {}
        for result_list in result_lists:
            for rank, doc in enumerate(result_list, start=1):
                doc_id = doc.get("chunk_id", str(hash(doc.get("text", ""))))
                if doc_id not in all_docs:
                    all_docs[doc_id] = {"doc": doc, "rrf_score": 0.0}
                all_docs[doc_id]["rrf_score"] += 1.0 / (k + rank)
        
        ranked_docs = sorted(all_docs.values(), key=lambda x: x["rrf_score"], reverse=True)
        return [item["doc"] for item in ranked_docs]

    def _rerank(self, query: str, candidates: List[Dict], top_k: int) -> List[Dict]:
        if not candidates or not CrossEncoder:
            return candidates[:top_k]
        
        try:
            # Lazy load cross encoder to save memory if not used
            cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-12-v2')
            pairs = [(query, doc["text"]) for doc in candidates]
            scores = cross_encoder.predict(pairs)
            
            for doc, score in zip(candidates, scores):
                doc["rerank_score"] = float(score)
            
            reranked = sorted(candidates, key=lambda x: x.get("rerank_score", 0), reverse=True)
            return reranked[:top_k]
        except Exception as e:
            print(f"Reranking failed: {e}")
            return candidates[:top_k]

retriever = HybridRetriever()
