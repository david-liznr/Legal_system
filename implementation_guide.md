# Implementation Guide - Code Examples

## 1. Query Completion Engine

```python
from typing import Dict, List, Optional
from pydantic import BaseModel
from enum import Enum

class CaseType(str, Enum):
    CIVIL = "Civil"
    CRIMINAL = "Criminal"
    COMMERCIAL = "Commercial"
    CONSTITUTIONAL = "Constitutional"
    WRIT = "Writ"

class TaskType(str, Enum):
    ARGUMENT_GENERATION = "argument_generation"
    DOCUMENT_DRAFTING = "document_drafting"
    CROSS_EXAMINATION = "cross_examination"
    CASE_SEARCH = "case_search"

class QueryContext(BaseModel):
    """Structured query context"""
    task_type: TaskType
    case_type: Optional[CaseType] = None
    jurisdiction: Optional[str] = None
    relevant_sections: Optional[List[str]] = None
    side_representing: Optional[str] = None
    legal_issue: Optional[str] = None
    
class QuestionConfig(BaseModel):
    """Configuration for clarification question"""
    field: str
    question_text: str
    input_type: str  # "mcq", "dropdown", "yes_no", "text"
    options: Optional[List[str]] = None
    is_required: bool = True

class QueryCompletionEngine:
    """Ensures all required fields are collected before processing"""
    
    REQUIRED_FIELDS_MAP = {
        TaskType.ARGUMENT_GENERATION: [
            "case_type",
            "jurisdiction",
            "legal_issue",
            "side_representing"
        ],
        TaskType.DOCUMENT_DRAFTING: [
            "case_type",
            "jurisdiction",
            "document_type",
            "party_details"
        ],
        TaskType.CROSS_EXAMINATION: [
            "witness_type",
            "witness_statement"
        ]
    }
    
    QUESTION_TEMPLATES = {
        "case_type": QuestionConfig(
            field="case_type",
            question_text="What type of case is this?",
            input_type="mcq",
            options=[e.value for e in CaseType],
            is_required=True
        ),
        "jurisdiction": QuestionConfig(
            field="jurisdiction",
            question_text="Which court has jurisdiction?",
            input_type="dropdown",
            options=[
                "Supreme Court of India",
                "Delhi High Court",
                "Bombay High Court",
                "Madras High Court",
                "Karnataka High Court",
                "Calcutta High Court"
                # ... all HCs
            ],
            is_required=True
        ),
        "side_representing": QuestionConfig(
            field="side_representing",
            question_text="Which side are you representing?",
            input_type="mcq",
            options=["Petitioner", "Respondent", "Appellant", "Defendant"],
            is_required=True
        )
    }
    
    def analyze_query(self, 
                     user_query: str, 
                     task_type: TaskType,
                     existing_context: Optional[Dict] = None) -> Dict:
        """
        Determine what information is missing from the query
        
        Returns:
            {
                "is_complete": bool,
                "missing_fields": List[str],
                "extracted_data": Dict,
                "clarification_questions": List[QuestionConfig]
            }
        """
        required_fields = self.REQUIRED_FIELDS_MAP[task_type]
        existing_context = existing_context or {}
        
        # Extract entities from query using NER
        extracted_entities = self._extract_entities(user_query)
        
        # Merge with existing context
        merged_context = {**existing_context, **extracted_entities}
        
        # Identify missing fields
        missing_fields = [
            field for field in required_fields 
            if field not in merged_context or not merged_context[field]
        ]
        
        # Generate clarification questions
        clarification_questions = [
            self.QUESTION_TEMPLATES[field]
            for field in missing_fields
            if field in self.QUESTION_TEMPLATES
        ]
        
        return {
            "is_complete": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "extracted_data": merged_context,
            "clarification_questions": clarification_questions
        }
    
    def _extract_entities(self, query: str) -> Dict:
        """Extract legal entities using NER"""
        # Use legal NER model
        doc = nlp(query)  # spaCy or custom legal NER
        
        entities = {}
        
        # Extract case type
        if any(word in query.lower() for word in ["criminal", "ipc", "crpc"]):
            entities["case_type"] = CaseType.CRIMINAL
        elif any(word in query.lower() for word in ["civil", "cpc"]):
            entities["case_type"] = CaseType.CIVIL
        
        # Extract sections
        sections = self._extract_sections(query)
        if sections:
            entities["relevant_sections"] = sections
        
        return entities
    
    def _extract_sections(self, text: str) -> List[str]:
        """Extract Indian legal sections"""
        import re
        patterns = [
            r'Section\s+\d+[A-Z]?\s+(?:of\s+)?(?:IPC|CrPC|CPC|NI Act)',
            r'Art(?:icle)?\s+\d+[A-Z]?',
            r'Order\s+\d+\s+Rule\s+\d+'
        ]
        
        sections = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            sections.extend(matches)
        
        return list(set(sections))
    
    def enforce_completion_gate(self, context: QueryContext) -> bool:
        """
        Block processing if minimum required fields are not present
        Raises exception if incomplete
        """
        required = self.REQUIRED_FIELDS_MAP.get(context.task_type, [])
        
        for field in required:
            value = getattr(context, field, None)
            if value is None or value == "":
                raise InsufficientDataException(
                    f"Required field '{field}' is missing for task type {context.task_type}"
                )
        
        return True

class InsufficientDataException(Exception):
    """Raised when required data is missing"""
    pass
```

## 2. Hybrid Retrieval System

```python
from typing import List, Dict, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from elasticsearch import Elasticsearch
from pinecone import Pinecone
from neo4j import GraphDatabase

class HybridRetriever:
    """Combines vector, keyword, and graph-based retrieval"""
    
    def __init__(self,
                 embedding_model_name: str = "legal-mpnet-base-v2",
                 pinecone_index: str = "legal-cases",
                 es_index: str = "legal-documents",
                 neo4j_uri: str = "bolt://localhost:7687"):
        
        # Vector search
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.pinecone = Pinecone(index=pinecone_index)
        
        # Keyword search
        self.es = Elasticsearch(['localhost:9200'])
        self.es_index = es_index
        
        # Knowledge graph
        self.graph = GraphDatabase.driver(neo4j_uri)
    
    def retrieve(self, 
                query: str,
                context: QueryContext,
                top_k: int = 10) -> List[Dict]:
        """
        Perform hybrid retrieval combining three methods
        
        Returns ranked list of most relevant chunks
        """
        # 1. Vector search
        vector_results = self._vector_search(query, context, top_k=20)
        
        # 2. Keyword search (BM25)
        keyword_results = self._keyword_search(query, context, top_k=20)
        
        # 3. Graph traversal
        graph_results = self._graph_search(query, context, top_k=10)
        
        # 4. Fusion using Reciprocal Rank Fusion
        fused_results = self._reciprocal_rank_fusion(
            [vector_results, keyword_results, graph_results]
        )
        
        # 5. Rerank using cross-encoder
        reranked_results = self._rerank(query, fused_results, top_k=top_k)
        
        return reranked_results
    
    def _vector_search(self, 
                      query: str, 
                      context: QueryContext,
                      top_k: int = 20) -> List[Dict]:
        """Dense vector similarity search"""
        
        # Generate query embedding
        query_vector = self.embedding_model.encode(query).tolist()
        
        # Build filters based on context
        filters = {}
        if context.case_type:
            filters["case_type"] = context.case_type.value
        if context.jurisdiction:
            filters["court"] = context.jurisdiction
        
        # Search in Pinecone
        results = self.pinecone.query(
            vector=query_vector,
            filter=filters,
            top_k=top_k,
            include_metadata=True
        )
        
        return [
            {
                "chunk_id": match["id"],
                "text": match["metadata"]["text"],
                "score": match["score"],
                "metadata": match["metadata"],
                "retrieval_method": "vector"
            }
            for match in results["matches"]
        ]
    
    def _keyword_search(self,
                       query: str,
                       context: QueryContext,
                       top_k: int = 20) -> List[Dict]:
        """BM25 keyword search using Elasticsearch"""
        
        # Build Elasticsearch query
        must_clauses = [
            {"match": {"text": query}}
        ]
        
        filter_clauses = []
        if context.case_type:
            filter_clauses.append(
                {"term": {"case_type": context.case_type.value}}
            )
        if context.relevant_sections:
            filter_clauses.append(
                {"terms": {"sections_involved": context.relevant_sections}}
            )
        
        es_query = {
            "bool": {
                "must": must_clauses,
                "filter": filter_clauses
            }
        }
        
        results = self.es.search(
            index=self.es_index,
            body={
                "query": es_query,
                "size": top_k
            }
        )
        
        return [
            {
                "chunk_id": hit["_id"],
                "text": hit["_source"]["text"],
                "score": hit["_score"],
                "metadata": hit["_source"],
                "retrieval_method": "keyword"
            }
            for hit in results["hits"]["hits"]
        ]
    
    def _graph_search(self,
                     query: str,
                     context: QueryContext,
                     top_k: int = 10) -> List[Dict]:
        """Find related cases using knowledge graph traversal"""
        
        # If user mentioned specific sections, find cases applying those sections
        if context.relevant_sections:
            cypher_query = """
            MATCH (c:Case)-[:APPLIES]->(s:Section)
            WHERE s.section_number IN $sections
            OPTIONAL MATCH (c)<-[cites:CITES]-(citing:Case)
            RETURN c, COUNT(cites) as citation_count
            ORDER BY citation_count DESC
            LIMIT $limit
            """
            
            with self.graph.session() as session:
                result = session.run(
                    cypher_query,
                    sections=context.relevant_sections,
                    limit=top_k
                )
                
                return [
                    {
                        "chunk_id": record["c"]["case_id"],
                        "text": record["c"]["summary"],
                        "score": record["citation_count"] / 100.0,  # Normalize
                        "metadata": dict(record["c"]),
                        "retrieval_method": "graph"
                    }
                    for record in result
                ]
        
        return []
    
    def _reciprocal_rank_fusion(self,
                               result_lists: List[List[Dict]],
                               k: int = 60) -> List[Dict]:
        """
        Combine multiple ranking lists using RRF
        
        RRF formula: score = sum(1 / (k + rank_i))
        where rank_i is the rank in the i-th list
        """
        # Collect all unique documents
        all_docs = {}
        
        for result_list in result_lists:
            for rank, doc in enumerate(result_list, start=1):
                doc_id = doc["chunk_id"]
                
                if doc_id not in all_docs:
                    all_docs[doc_id] = {
                        "doc": doc,
                        "rrf_score": 0.0
                    }
                
                # Add RRF score
                all_docs[doc_id]["rrf_score"] += 1.0 / (k + rank)
        
        # Sort by RRF score
        ranked_docs = sorted(
            all_docs.values(),
            key=lambda x: x["rrf_score"],
            reverse=True
        )
        
        return [item["doc"] for item in ranked_docs]
    
    def _rerank(self,
               query: str,
               candidates: List[Dict],
               top_k: int = 10) -> List[Dict]:
        """
        Rerank candidates using cross-encoder model
        More accurate than bi-encoder but computationally expensive
        """
        from sentence_transformers import CrossEncoder
        
        # Load cross-encoder
        cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-12-v2')
        
        # Create query-document pairs
        pairs = [(query, doc["text"]) for doc in candidates]
        
        # Score pairs
        scores = cross_encoder.predict(pairs)
        
        # Add scores to documents
        for doc, score in zip(candidates, scores):
            doc["rerank_score"] = float(score)
        
        # Sort by rerank score
        reranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
        
        return reranked[:top_k]
```

## 3. Evidence Validation

```python
from typing import List, Dict, Optional

class EvidenceValidator:
    """Validates that sufficient legal evidence exists before generation"""
    
    MINIMUM_CHUNKS_REQUIRED = 3
    MINIMUM_RELEVANCE_SCORE = 0.7
    MINIMUM_UNIQUE_CITATIONS = 2
    
    def __init__(self, knowledge_graph):
        self.kg = knowledge_graph
    
    def validate(self, retrieved_chunks: List[Dict]) -> Dict:
        """
        Check if retrieved evidence is sufficient for generation
        
        Returns:
            {
                "can_proceed": bool,
                "reason": str,
                "relevant_chunks": List[Dict],
                "verified_citations": List[str],
                "confidence": float
            }
        """
        # Filter by relevance threshold
        relevant_chunks = [
            chunk for chunk in retrieved_chunks
            if chunk.get("rerank_score", 0) >= self.MINIMUM_RELEVANCE_SCORE
        ]
        
        # Check minimum chunks
        if len(relevant_chunks) < self.MINIMUM_CHUNKS_REQUIRED:
            return {
                "can_proceed": False,
                "reason": f"Insufficient legal material available. Found {len(relevant_chunks)} relevant chunks, need at least {self.MINIMUM_CHUNKS_REQUIRED}.",
                "relevant_chunks": relevant_chunks,
                "verified_citations": [],
                "confidence": 0.0
            }
        
        # Extract and verify citations
        citations = self._extract_citations_from_chunks(relevant_chunks)
        verified_citations = self._verify_citations_in_kg(citations)
        
        # Check minimum unique citations
        if len(verified_citations) < self.MINIMUM_UNIQUE_CITATIONS:
            return {
                "can_proceed": False,
                "reason": f"No verifiable case law found. Need at least {self.MINIMUM_UNIQUE_CITATIONS} verified citations.",
                "relevant_chunks": relevant_chunks,
                "verified_citations": verified_citations,
                "confidence": 0.0
            }
        
        # Calculate confidence based on evidence quality
        confidence = self._calculate_evidence_confidence(
            relevant_chunks,
            verified_citations
        )
        
        return {
            "can_proceed": True,
            "reason": "Sufficient evidence available",
            "relevant_chunks": relevant_chunks,
            "verified_citations": verified_citations,
            "confidence": confidence
        }
    
    def _extract_citations_from_chunks(self, chunks: List[Dict]) -> List[str]:
        """Extract citation strings from chunk metadata"""
        citations = set()
        
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            
            # Primary citation
            if "citation" in metadata:
                citations.add(metadata["citation"])
            
            # Referenced citations
            if "precedent_citations" in metadata:
                citations.update(metadata["precedent_citations"])
        
        return list(citations)
    
    def _verify_citations_in_kg(self, citations: List[str]) -> List[Dict]:
        """
        Verify each citation exists in knowledge graph
        and is not overruled
        """
        verified = []
        
        for citation in citations:
            # Query knowledge graph
            result = self.kg.verify_case_validity(citation)
            
            if result["exists"] and result["is_valid"]:
                verified.append({
                    "citation": citation,
                    "case_name": result["case_name"],
                    "court": result["court"],
                    "year": result["year"]
                })
        
        return verified
    
    def _calculate_evidence_confidence(self,
                                      chunks: List[Dict],
                                      citations: List[Dict]) -> float:
        """
        Calculate confidence score based on:
        - Number of relevant chunks
        - Relevance scores
        - Number of verified citations
        - Recency of cases
        - Court hierarchy (SC > HC > District)
        """
        # Average relevance score
        avg_relevance = np.mean([c["rerank_score"] for c in chunks])
        
        # Citation count bonus
        citation_factor = min(len(citations) / 5.0, 1.0)  # Cap at 5 citations
        
        # Court hierarchy bonus
        court_weights = {
            "Supreme Court": 1.0,
            "High Court": 0.8,
            "District Court": 0.6
        }
        
        avg_court_weight = np.mean([
            court_weights.get(c.get("court", ""), 0.5)
            for c in citations
        ])
        
        # Combine factors
        confidence = (
            0.4 * avg_relevance +
            0.3 * citation_factor +
            0.3 * avg_court_weight
        )
        
        return min(confidence, 1.0)


class KnowledgeGraphValidator:
    """Validates citations against knowledge graph"""
    
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver
    
    def verify_case_validity(self, citation: str) -> Dict:
        """
        Check if case exists and is still valid (not overruled)
        """
        query = """
        MATCH (c:Case {citation: $citation})
        OPTIONAL MATCH (c)<-[:OVERRULES]-(overruling:Case)
        RETURN c, overruling
        """
        
        with self.driver.session() as session:
            result = session.run(query, citation=citation)
            record = result.single()
            
            if not record or not record["c"]:
                return {
                    "exists": False,
                    "is_valid": False,
                    "reason": "Citation not found in database"
                }
            
            case = record["c"]
            overruling = record.get("overruling")
            
            if overruling:
                return {
                    "exists": True,
                    "is_valid": False,
                    "case_name": case["case_name"],
                    "court": case["court"],
                    "year": case["year"],
                    "reason": f"Overruled by {overruling['citation']}"
                }
            
            return {
                "exists": True,
                "is_valid": True,
                "case_name": case["case_name"],
                "court": case["court"],
                "year": case["year"]
            }
    
    def get_related_precedents(self, 
                              citation: str,
                              relationship_type: str = "CITES",
                              depth: int = 2) -> List[Dict]:
        """
        Find related cases through graph traversal
        """
        query = f"""
        MATCH path = (c:Case {{citation: $citation}})-[:{relationship_type}*1..{depth}]-(related:Case)
        RETURN DISTINCT related
        LIMIT 10
        """
        
        with self.driver.session() as session:
            result = session.run(query, citation=citation)
            
            return [
                {
                    "citation": record["related"]["citation"],
                    "case_name": record["related"]["case_name"],
                    "court": record["related"]["court"]
                }
                for record in result
            ]
```

## 4. Hallucination Detection

```python
import re
from typing import List, Dict, Tuple
from transformers import pipeline

class HallucinationDetector:
    """Detects fabricated citations and unsupported facts"""
    
    def __init__(self, knowledge_graph, nli_model_name="microsoft/deberta-large-mnli"):
        self.kg = knowledge_graph
        self.nli_pipeline = pipeline("text-classification", model=nli_model_name)
    
    def detect_hallucinated_citations(self, 
                                     generated_text: str) -> Tuple[bool, List[str]]:
        """
        Extract citations from generated text and verify against KG
        
        Returns:
            (has_hallucination: bool, hallucinated_citations: List[str])
        """
        # Extract citations using regex
        citations = self._extract_citations(generated_text)
        
        hallucinated = []
        for citation in citations:
            if not self.kg.verify_case_validity(citation)["exists"]:
                hallucinated.append(citation)
        
        return len(hallucinated) > 0, hallucinated
    
    def verify_facts_against_context(self,
                                    generated_text: str,
                                    retrieved_context: str) -> Dict:
        """
        Use NLI model to check if generated facts are entailed by context
        """
        # Split generated text into factual claims
        claims = self._extract_factual_claims(generated_text)
        
        unverified_claims = []
        for claim in claims:
            # Check if claim is entailed by context
            result = self.nli_pipeline({
                "text": retrieved_context,
                "text_pair": claim
            })[0]
            
            # If not entailment, it's potentially hallucinated
            if result["label"] != "ENTAILMENT" or result["score"] < 0.8:
                unverified_claims.append({
                    "claim": claim,
                    "nli_label": result["label"],
                    "confidence": result["score"]
                })
        
        return {
            "verified": len(unverified_claims) == 0,
            "unverified_claims": unverified_claims,
            "total_claims": len(claims)
        }
    
    def _extract_citations(self, text: str) -> List[str]:
        """Extract Indian legal citations using regex"""
        patterns = [
            r'\(\d{4}\)\s+\d+\s+SCC\s+\d+',
            r'\d{4}\s+\d+\s+SCR\s+\d+',
            r'AIR\s+\d{4}\s+SC\s+\d+',
            r'\d{4}\s+\(\d+\)\s+[A-Z]+\s+\d+',  # High Court citations
        ]
        
        citations = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            citations.extend(matches)
        
        return list(set(citations))
    
    def _extract_factual_claims(self, text: str) -> List[str]:
        """
        Split text into individual factual claims
        Simple heuristic: sentences containing specific legal assertions
        """
        import nltk
        nltk.download('punkt', quiet=True)
        
        sentences = nltk.sent_tokenize(text)
        
        # Filter for sentences likely to contain factual claims
        claim_indicators = [
            "held that", "observed that", "stated that",
            "ruled that", "established", "principle",
            "requires", "mandates", "prohibits"
        ]
        
        claims = [
            sent for sent in sentences
            if any(indicator in sent.lower() for indicator in claim_indicators)
        ]
        
        return claims


class SelfConsistencyChecker:
    """Generate response multiple times and check consistency"""
    
    def __init__(self, llm_client):
        self.llm = llm_client
    
    def check_consistency(self,
                         prompt: str,
                         num_samples: int = 3,
                         threshold: float = 0.85) -> Dict:
        """
        Generate multiple responses and check if they're consistent
        
        Returns:
            {
                "is_consistent": bool,
                "consistency_score": float,
                "responses": List[str],
                "majority_response": str
            }
        """
        responses = []
        
        for _ in range(num_samples):
            response = self.llm.generate(
                prompt,
                temperature=0.1,  # Low temperature for consistency
                max_tokens=1000
            )
            responses.append(response)
        
        # Calculate pairwise similarity
        similarities = []
        for i in range(len(responses)):
            for j in range(i + 1, len(responses)):
                sim = self._calculate_semantic_similarity(
                    responses[i],
                    responses[j]
                )
                similarities.append(sim)
        
        avg_similarity = np.mean(similarities)
        
        return {
            "is_consistent": avg_similarity >= threshold,
            "consistency_score": avg_similarity,
            "responses": responses,
            "majority_response": responses[0]  # All should be similar
        }
    
    def _calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts"""
        from sentence_transformers import SentenceTransformer, util
        
        model = SentenceTransformer('all-MiniLM-L6-v2')
        embeddings = model.encode([text1, text2])
        
        similarity = util.cos_sim(embeddings[0], embeddings[1])
        return float(similarity[0][0])
```

## 5. Complete Generation Pipeline

```python
from typing import Dict, Optional

class LegalArgumentGenerator:
    """Main pipeline for generating legal arguments with guardrails"""
    
    def __init__(self,
                 retriever: HybridRetriever,
                 evidence_validator: EvidenceValidator,
                 hallucination_detector: HallucinationDetector,
                 llm_client):
        
        self.retriever = retriever
        self.evidence_validator = evidence_validator
        self.hallucination_detector = hallucination_detector
        self.llm = llm_client
    
    def generate(self, 
                query: str,
                context: QueryContext) -> Dict:
        """
        Full pipeline with all validation layers
        
        Returns structured response with citations or error message
        """
        try:
            # Step 1: Retrieve relevant documents
            retrieved_chunks = self.retriever.retrieve(query, context, top_k=10)
            
            # Step 2: Validate evidence sufficiency
            validation_result = self.evidence_validator.validate(retrieved_chunks)
            
            if not validation_result["can_proceed"]:
                return {
                    "status": "insufficient_evidence",
                    "message": validation_result["reason"],
                    "confidence": 0.0
                }
            
            # Step 3: Assemble context for LLM
            rag_context = self._assemble_context(
                validation_result["relevant_chunks"]
            )
            
            # Step 4: Build prompt
            prompt = self._build_prompt(query, context, rag_context)
            
            # Step 5: Generate response
            generated_text = self.llm.generate(
                prompt,
                temperature=0.0,  # No creativity
                max_tokens=2000
            )
            
            # Step 6: Post-generation validation
            
            # 6a: Check for hallucinated citations
            has_hallucination, fake_citations = \
                self.hallucination_detector.detect_hallucinated_citations(
                    generated_text
                )
            
            if has_hallucination:
                return {
                    "status": "validation_failed",
                    "message": "Generated response contains unverifiable citations.",
                    "fake_citations": fake_citations,
                    "confidence": 0.0
                }
            
            # 6b: Verify facts against context
            fact_verification = \
                self.hallucination_detector.verify_facts_against_context(
                    generated_text,
                    rag_context
                )
            
            if not fact_verification["verified"]:
                return {
                    "status": "validation_failed",
                    "message": "Generated response contains unsupported claims.",
                    "unverified_claims": fact_verification["unverified_claims"],
                    "confidence": 0.0
                }
            
            # Step 7: Format output
            formatted_output = self._format_output(
                generated_text,
                validation_result["verified_citations"],
                validation_result["confidence"]
            )
            
            return {
                "status": "success",
                "output": formatted_output,
                "confidence": validation_result["confidence"],
                "sources": validation_result["verified_citations"]
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Generation failed: {str(e)}",
                "confidence": 0.0
            }
    
    def _assemble_context(self, chunks: List[Dict]) -> str:
        """Format retrieved chunks into context for LLM"""
        context_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk["metadata"]
            context_parts.append(f"""
Source {i}:
Case: {metadata.get('case_name', 'Unknown')}
Citation: {metadata.get('citation', 'Unknown')}
Court: {metadata.get('court', 'Unknown')}
Year: {metadata.get('year', 'Unknown')}

{chunk['text']}

---
            """)
        
        return "\n".join(context_parts)
    
    def _build_prompt(self,
                     query: str,
                     context: QueryContext,
                     rag_context: str) -> str:
        """Build prompt for legal argument generation"""
        
        return f"""You are a senior Indian lawyer. Generate legal arguments based ONLY on the provided legal sources.

CRITICAL INSTRUCTIONS:
1. Use ONLY information from the provided sources
2. Cite case name, citation, and court for every legal point
3. Do NOT fabricate any case law or legal principles
4. If a point lacks source support, do not include it
5. Structure arguments logically with clear headings
6. Be precise and concise

CASE DETAILS:
- Case Type: {context.case_type}
- Jurisdiction: {context.jurisdiction}
- Side Representing: {context.side_representing}
- Legal Issue: {context.legal_issue}

QUERY:
{query}

PROVIDED LEGAL SOURCES:
{rag_context}

Generate defense arguments with proper citations:
"""
    
    def _format_output(self,
                      text: str,
                      citations: List[Dict],
                      confidence: float) -> Dict:
        """Format final output with metadata"""
        
        return {
            "generated_text": text,
            "citations_used": citations,
            "confidence_score": confidence,
            "metadata": {
                "total_sources": len(citations),
                "generation_timestamp": datetime.now().isoformat()
            }
        }
```

This implementation guide provides concrete code examples for the core components of the system. Each component is designed with strict validation to prevent hallucinations and ensure legal accuracy.
