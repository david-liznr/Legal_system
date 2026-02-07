# Indian Legal AI Companion - Complete System Architecture

## 1. Executive Summary

The Indian Legal AI Companion is a production-grade, RAG-based legal assistance system designed for Indian lawyers and legal professionals. The architecture implements strict anti-hallucination measures, verifiable citation requirements, and a structured query refinement system.

**Core Design Principles:**
- **Zero Tolerance for Hallucination**: Every output grounded in retrieved documents
- **Mandatory Query Clarification**: Structured question flow before generation
- **Source Verification**: Multi-layer citation validation
- **Continuous Learning**: Human-in-the-loop feedback system

**Key Differentiators:**
- Knowledge Graph for citation validation and legal relationship mapping
- Hybrid retrieval (vector + keyword + graph traversal)
- Pre-generation validation gates
- Legal-specific chunking and metadata extraction
- Active learning from lawyer feedback

---

## 2. Functional Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE LAYER                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Case Intake  │  │ Document     │  │ Query        │          │
│  │ Forms        │  │ Upload       │  │ Interface    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION LAYER                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Query Completion Engine                      │   │
│  │  • Field Validator                                        │   │
│  │  • Structured Question Generator                          │   │
│  │  • Context Builder                                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      RETRIEVAL LAYER                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Vector       │  │ Keyword      │  │ Knowledge    │          │
│  │ Search       │  │ Search       │  │ Graph Query  │          │
│  │ (Embeddings) │  │ (BM25/Elastic)│ │ (Neo4j)      │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         ↓                  ↓                  ↓                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           Hybrid Fusion & Reranking Engine               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    VALIDATION LAYER (PRE-GEN)                    │
│  • Relevance Checker                                             │
│  • Citation Availability Verifier                                │
│  • Minimum Evidence Threshold Gate                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      GENERATION LAYER                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  LLM with RAG Context                                     │   │
│  │  • Prompt Templates (Task-Specific)                       │   │
│  │  • Citation Format Enforcer                               │   │
│  │  • Legal Tone Adjuster                                    │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   VALIDATION LAYER (POST-GEN)                    │
│  • Citation Existence Checker (vs Knowledge Graph)               │
│  • Hallucination Detector                                        │
│  • Legal Consistency Validator                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    OUTPUT PRESENTATION LAYER                     │
│  • Structured Response with Citations                            │
│  • Confidence Scores                                             │
│  • Source Document Links                                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    FEEDBACK & LEARNING LAYER                     │
│  • Lawyer Feedback Collection                                    │
│  • Error Analysis & Clustering                                   │
│  • Retraining Pipeline Trigger                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Technical Architecture

### 3.1 Component Stack

**Frontend:**
- React/Next.js for web interface
- Mobile-responsive design
- PDF viewer integration
- Structured form components (MCQ, dropdowns)

**Backend Services:**
- FastAPI (Python) for orchestration
- Celery for async task processing
- Redis for caching and session management

**Vector Database:**
- Pinecone or Weaviate
- Separate indices for:
  - Supreme Court judgments
  - High Court judgments
  - Statutes and sections
  - User-uploaded documents

**Knowledge Graph:**
- Neo4j
- Graph schema for legal entities and relationships

**Search Engine:**
- Elasticsearch for keyword/BM25 search
- Custom legal analyzers for Indian legal terminology

**LLM Layer:**
- Claude 3.5 Sonnet / GPT-4 for generation
- Separate fine-tuned models for:
  - Citation extraction
  - Question generation
  - Cross-examination analysis

**Document Processing:**
- Apache Tika for PDF parsing
- Tesseract OCR for scanned documents
- Custom NER models for legal entity extraction

**Storage:**
- PostgreSQL for metadata and user data
- S3/MinIO for document storage
- MongoDB for feedback and logs

---

## 4. RAG Architecture Deep Dive

### 4.1 Query Processing Pipeline

```
User Query
    ↓
┌─────────────────────────────────────┐
│ Query Understanding Module          │
│ • Intent Classification              │
│   - Argument generation              │
│   - Document drafting                │
│   - Cross-examination                │
│   - Case search                      │
│ • Entity Extraction                  │
│   - Case types, parties, statutes    │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Query Completion Check               │
│ • Required Fields Validator          │
│ • Trigger Clarification Flow         │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Query Embedding                      │
│ • Legal-domain embedding model       │
│   (fine-tuned on Indian legal text)  │
│ • Generate dense vector              │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Multi-Channel Retrieval              │
│ • Vector Search (top 20)             │
│ • Keyword Search (top 20)            │
│ • Graph Traversal (related cases)    │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Hybrid Fusion                        │
│ • Reciprocal Rank Fusion             │
│ • Weighted scoring                   │
│ • Deduplicate results                │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Reranking                            │
│ • Cross-encoder model                │
│ • Legal relevance scoring            │
│ • Select top 5-10 chunks             │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Context Assembly                     │
│ • Arrange by relevance               │
│ • Add metadata                       │
│ • Ensure token limit compliance      │
└─────────────────────────────────────┘
```

### 4.2 Document Chunking Strategy

**Legal Document Chunking Logic:**

1. **Judgment Chunking:**
   - Split by logical sections:
     - Case facts
     - Arguments presented
     - Court reasoning
     - Ratio decidendi (binding principle)
     - Obiter dicta
     - Final order
   - Chunk size: 500-800 tokens with 100 token overlap
   - Maintain paragraph integrity
   - Preserve citation references within chunks

2. **Statute Chunking:**
   - Section-level granularity
   - Each section = 1 chunk
   - Include:
     - Section number
     - Section title
     - Full text
     - Explanations and provisos
     - Related sub-sections

3. **Metadata Attached to Each Chunk:**
   ```json
   {
     "chunk_id": "uuid",
     "source_type": "judgment|statute|affidavit",
     "document_id": "reference_id",
     "case_name": "ABC vs XYZ",
     "citation": "2023 SCC 123",
     "court": "Supreme Court of India",
     "bench_strength": 3,
     "judges": ["Justice A", "Justice B"],
     "year": 2023,
     "sections_involved": ["Section 138 NI Act", "Section 420 IPC"],
     "legal_principles": ["Presumption of innocence", "Mens rea"],
     "chunk_type": "facts|arguments|reasoning|conclusion",
     "paragraph_numbers": [12, 13, 14],
     "precedent_citations": ["1998 SC 456", "2010 HC 789"]
   }
   ```

### 4.3 Embedding Model

**Recommended Approach:**
- Fine-tune a legal domain embedding model
- Base model: `sentence-transformers/all-mpnet-base-v2`
- Training data:
  - Indian case law corpus
  - Legal query-document pairs
  - Contrastive learning on similar cases

**Training Strategy:**
- Use triplet loss
- Positive pairs: Same case paragraphs, cited cases
- Hard negatives: Different legal domains, unrelated cases

### 4.4 Vector Database Schema

**Pinecone/Weaviate Index Structure:**

```
Index: supreme_court_judgments
  - Namespace: civil_cases
  - Namespace: criminal_cases
  - Namespace: constitutional_cases

Index: high_court_judgments
  - Namespace: delhi_hc
  - Namespace: bombay_hc
  - Namespace: madras_hc
  ... (all HCs)

Index: statutes
  - Namespace: ipc
  - Namespace: crpc
  - Namespace: cpc
  - Namespace: contracts_act
  ... (all acts)

Index: user_documents
  - Namespace: user_{user_id}
```

**Filtering Strategy:**
- Pre-filter by:
  - Case type (civil/criminal/commercial)
  - Court level
  - Year range
  - Relevant statutes
- Apply filters before vector search to reduce search space

---

## 5. Knowledge Graph Design

### 5.1 Graph Schema

**Node Types:**

1. **Case**
   - Properties:
     - `case_id` (unique)
     - `case_name`
     - `citation`
     - `court`
     - `year`
     - `bench`
     - `judges[]`
     - `decision_type` (ratio/obiter)
     - `judgment_text_id`

2. **Statute**
   - Properties:
     - `statute_id`
     - `name` (e.g., "Indian Penal Code")
     - `year_enacted`
     - `last_amended`

3. **Section**
   - Properties:
     - `section_id`
     - `section_number`
     - `title`
     - `text`
     - `parent_statute_id`

4. **Legal_Principle**
   - Properties:
     - `principle_id`
     - `name` (e.g., "Presumption of Innocence")
     - `description`
     - `latin_maxim`

5. **Judge**
   - Properties:
     - `judge_id`
     - `name`
     - `court`
     - `tenure_start`
     - `tenure_end`

6. **Party**
   - Properties:
     - `party_id`
     - `name`
     - `type` (appellant/respondent/petitioner)

**Relationship Types:**

1. **CITES**
   - (Case)-[CITES {context, paragraph}]->(Case)
   - Strength weight based on citation importance

2. **OVERRULES**
   - (Case)-[OVERRULES {date, reasoning}]->(Case)

3. **FOLLOWS**
   - (Case)-[FOLLOWS]->(Case)

4. **DISTINGUISHES**
   - (Case)-[DISTINGUISHES {grounds}]->(Case)

5. **INTERPRETS**
   - (Case)-[INTERPRETS {interpretation}]->(Section)

6. **APPLIES**
   - (Case)-[APPLIES]->(Section)

7. **ESTABLISHES**
   - (Case)-[ESTABLISHES]->(Legal_Principle)

8. **PRESIDED_BY**
   - (Case)-[PRESIDED_BY]->(Judge)

9. **INVOLVES**
   - (Case)-[INVOLVES]->(Party)

10. **PART_OF**
    - (Section)-[PART_OF]->(Statute)

### 5.2 Graph Queries for Retrieval Enhancement

**Query 1: Find Related Precedents**
```cypher
MATCH (query_case:Case {case_id: $case_id})-[:APPLIES]->(section:Section)
MATCH (related_case:Case)-[:APPLIES]->(section)
WHERE related_case.case_id <> query_case.case_id
RETURN related_case, COUNT(section) as relevance_score
ORDER BY relevance_score DESC
LIMIT 10
```

**Query 2: Find Authoritative Precedents (Most Cited)**
```cypher
MATCH (case:Case)-[:APPLIES]->(section:Section {section_id: $section_id})
MATCH (case)<-[cites:CITES]-(citing_case:Case)
RETURN case, COUNT(cites) as citation_count
ORDER BY citation_count DESC
LIMIT 5
```

**Query 3: Check if Case is Still Valid (Not Overruled)**
```cypher
MATCH (case:Case {citation: $citation})
OPTIONAL MATCH (case)<-[:OVERRULES]-(overruling_case:Case)
RETURN case, overruling_case
```

**Query 4: Find Binding Precedents (Higher Courts)**
```cypher
MATCH (case:Case {court: 'Supreme Court of India'})-[:ESTABLISHES]->(principle:Legal_Principle)
WHERE principle.name CONTAINS $principle_keyword
RETURN case, principle
ORDER BY case.year DESC
```

### 5.3 Citation Validation Using KG

**Pre-Generation Validation:**
```python
def validate_retrieved_citations(citations: List[str]) -> Dict:
    """Check if citations exist in knowledge graph"""
    validation_results = {}
    
    for citation in citations:
        query = """
        MATCH (c:Case {citation: $citation})
        OPTIONAL MATCH (c)<-[:OVERRULES]-(overruling:Case)
        RETURN c, overruling
        """
        result = graph.run(query, citation=citation)
        
        if result:
            validation_results[citation] = {
                "exists": True,
                "is_valid": result['overruling'] is None,
                "overruled_by": result['overruling'].citation if result['overruling'] else None
            }
        else:
            validation_results[citation] = {
                "exists": False,
                "is_valid": False
            }
    
    return validation_results
```

**Post-Generation Validation:**
```python
def verify_generated_citations(generated_text: str) -> List[str]:
    """Extract and verify all citations in generated text"""
    # Extract citations using regex
    citation_pattern = r'\d{4}\s+(?:SCC|SCR|AIR|HC)\s+\d+'
    extracted_citations = re.findall(citation_pattern, generated_text)
    
    # Verify each against knowledge graph
    invalid_citations = []
    for citation in extracted_citations:
        if not citation_exists_in_kg(citation):
            invalid_citations.append(citation)
    
    return invalid_citations
```

---

## 6. Data Ingestion Pipeline

### 6.1 Document Processing Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DOCUMENT INGESTION                        │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              PDF/Document Upload (S3/MinIO)                  │
└─────────────────────────────────────────────────────────────┘
                          ↓
                   ┌──────────────┐
                   │ Queue (SQS)  │
                   └──────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  PREPROCESSING PIPELINE                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 1. File Type Detection                               │   │
│  │    • Native PDF vs Scanned PDF                       │   │
│  │    • DOCX/RTF conversion                             │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 2. Text Extraction                                   │   │
│  │    • PyPDF2/pdfplumber for native PDFs              │   │
│  │    • Tesseract OCR for scanned documents            │   │
│  │    • Table detection and extraction                  │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 3. Document Classification                           │   │
│  │    • Judgment / Statute / Affidavit / Notice         │   │
│  │    • Court type classification                       │   │
│  │    • Document type classifier (ML model)             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  METADATA EXTRACTION                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ For Judgments:                                       │   │
│  │  • Case name extraction (NER + regex)                │   │
│  │  • Citation parsing (2023 SCC 456 format)            │   │
│  │  • Court identification                              │   │
│  │  • Judge names extraction                            │   │
│  │  • Date of judgment                                  │   │
│  │  • Bench strength                                    │   │
│  │  • Sections/Acts mentioned (NER)                     │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ For Statutes:                                        │   │
│  │  • Act name and year                                 │   │
│  │  • Section parsing                                   │   │
│  │  • Sub-section hierarchy                             │   │
│  │  • Amendment dates                                   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              LEGAL STRUCTURE ANALYSIS                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Judgment Segmentation:                               │   │
│  │  • Facts section                                     │   │
│  │  • Arguments section                                 │   │
│  │  • Court's reasoning                                 │   │
│  │  • Ratio decidendi (binding principle)              │   │
│  │  • Obiter dicta (observations)                       │   │
│  │  • Final order/judgment                              │   │
│  │                                                      │   │
│  │ Method: Fine-tuned BERT classifier                   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                 CITATION EXTRACTION                          │
│  • Regex patterns for Indian citations                      │
│  • ML-based citation extractor                               │
│  • Citation normalization                                    │
│  • Link to Knowledge Graph nodes                             │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                      CHUNKING ENGINE                         │
│  • Legal-aware chunking (see 4.2)                            │
│  • Preserve semantic units                                   │
│  • Add metadata to chunks                                    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  EMBEDDING GENERATION                        │
│  • Generate vectors for all chunks                           │
│  • Store in Vector DB with metadata                          │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              KNOWLEDGE GRAPH POPULATION                      │
│  • Create Case/Statute/Section nodes                         │
│  • Create relationships (CITES, INTERPRETS, etc.)            │
│  • Link citations between cases                              │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  METADATA STORAGE                            │
│  • Store in PostgreSQL                                       │
│  • Index for fast retrieval                                  │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 Legal NER Model

**Custom Entities for Legal Domain:**
- CASE_NAME
- CITATION
- COURT
- JUDGE
- STATUTE
- SECTION
- LEGAL_PRINCIPLE
- PARTY_NAME
- DATE
- BENCH_STRENGTH

**Training Approach:**
- Base model: Legal-BERT or fine-tuned SpaCy
- Training data: Annotated Indian judgments
- Active learning for continuous improvement

### 6.3 Citation Extraction Regex Patterns

```python
CITATION_PATTERNS = {
    "SCC": r'\(?\d{4}\)?\s+\d+\s+SCC\s+\d+',
    "SCR": r'\(?\d{4}\)?\s+\d+\s+SCR\s+\d+',
    "AIR": r'AIR\s+\d{4}\s+SC\s+\d+',
    "HC": r'\d{4}\s+\(\d+\)\s+[A-Z]+\s+\d+',
    "SLP": r'SLP\s*\(C\)\s*No\.\s*\d+\s*of\s*\d{4}',
}
```

---

## 7. Confirmatory Question System

### 7.1 Required Field Taxonomy

**Minimum Required Fields by Task:**

**For Argument Generation:**
```json
{
  "case_type": ["Civil", "Criminal", "Commercial", "Constitutional", "Writ", "Other"],
  "jurisdiction": ["Supreme Court", "High Court - [State]", "District Court", "Tribunal"],
  "legal_issue": "free_text",
  "relevant_sections": "multi_select_or_text",
  "side_representing": ["Petitioner", "Respondent", "Appellant", "Defendant"],
  "desired_outcome": "text"
}
```

**For Document Drafting:**
```json
{
  "document_type": ["Petition", "Affidavit", "Reply", "Written Statement", "Notice", "Contract"],
  "case_type": "required",
  "jurisdiction": "required",
  "party_details": {
    "petitioner_name": "required",
    "respondent_name": "required"
  },
  "cause_of_action": "required",
  "relief_sought": "required"
}
```

**For Cross-Examination Questions:**
```json
{
  "witness_type": ["Expert", "Fact Witness", "Character Witness"],
  "witness_statement": "upload_or_text",
  "contradictions_to_highlight": "text",
  "case_theory": "text"
}
```

### 7.2 Intelligent Question Flow

```python
class QueryCompletionEngine:
    
    def analyze_query(self, user_query: str, task_type: str) -> Dict:
        """Determine missing fields"""
        required_fields = self.get_required_fields(task_type)
        extracted_entities = self.extract_entities(user_query)
        
        missing_fields = []
        for field in required_fields:
            if field not in extracted_entities:
                missing_fields.append(field)
        
        return {
            "is_complete": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "extracted_data": extracted_entities
        }
    
    def generate_clarification_questions(self, missing_fields: List[str]) -> List[Dict]:
        """Generate structured questions"""
        questions = []
        
        for field in missing_fields:
            question_config = self.QUESTION_TEMPLATES[field]
            questions.append({
                "field": field,
                "question_text": question_config["text"],
                "input_type": question_config["type"],  # "mcq", "dropdown", "yes_no", "text"
                "options": question_config.get("options", []),
                "is_required": question_config["required"]
            })
        
        return questions
    
    QUESTION_TEMPLATES = {
        "case_type": {
            "text": "What type of case is this?",
            "type": "mcq",
            "options": ["Civil", "Criminal", "Commercial", "Constitutional", "Writ"],
            "required": True
        },
        "jurisdiction": {
            "text": "Which court has jurisdiction?",
            "type": "dropdown",
            "options": ["Supreme Court", "Delhi HC", "Bombay HC", "Madras HC", "..."],
            "required": True
        },
        "side_representing": {
            "text": "Which side are you representing?",
            "type": "mcq",
            "options": ["Petitioner", "Respondent", "Appellant", "Defendant"],
            "required": True
        }
    }
```

### 7.3 UI Flow for Query Completion

```
User submits query
    ↓
System analyzes query
    ↓
Missing fields detected?
    ↓ YES
┌─────────────────────────────────┐
│ Show Clarification Form          │
│                                  │
│ Question 1: [MCQ options]        │
│ Question 2: [Dropdown]           │
│ Question 3: [Yes/No]             │
│                                  │
│ [Continue] button                │
└─────────────────────────────────┘
    ↓
User fills form
    ↓
Validate responses
    ↓
All required fields filled?
    ↓ YES
Proceed to retrieval and generation
```

### 7.4 Data Completion Gate

```python
def enforce_minimum_requirements(query_context: Dict, task_type: str) -> bool:
    """Block generation if minimum fields not met"""
    
    required_fields = MINIMUM_REQUIRED_FIELDS[task_type]
    
    for field in required_fields:
        if field not in query_context or not query_context[field]:
            raise InsufficientDataException(
                f"Cannot proceed: '{field}' is required for {task_type}"
            )
    
    return True
```

---

## 8. Guardrails & Anti-Hallucination System

### 8.1 Multi-Layer Validation

```
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 1: PRE-RETRIEVAL                    │
│  • Query validation                                          │
│  • Required field check                                      │
│  • Scope validation (only Indian law)                        │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 2: POST-RETRIEVAL                   │
│  • Minimum evidence threshold                                │
│    - Require at least 3 relevant chunks                      │
│    - Relevance score > 0.7                                   │
│  • Source availability check                                 │
│  • Citation existence verification (KG lookup)               │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 3: GENERATION CONTROL               │
│  • Strict prompt engineering                                 │
│  • Citation-mandatory prompts                                │
│  • "Only use provided context" instruction                   │
│  • Temperature: 0.0-0.1 (minimal creativity)                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 4: POST-GENERATION                  │
│  • Citation extraction and verification                      │
│  • Hallucination detection                                   │
│  • Legal consistency check                                   │
│  • Factual accuracy validator                                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 5: OUTPUT FILTERING                 │
│  • Remove unverified claims                                  │
│  • Flag uncertain statements                                 │
│  • Add confidence scores                                     │
└─────────────────────────────────────────────────────────────┘
```

### 8.2 Evidence Threshold Gate

```python
class EvidenceValidator:
    
    MINIMUM_CHUNKS_REQUIRED = 3
    MINIMUM_RELEVANCE_SCORE = 0.7
    
    def validate_retrieval_results(self, retrieved_chunks: List[Dict]) -> Dict:
        """Check if sufficient evidence exists"""
        
        # Filter by relevance score
        relevant_chunks = [
            chunk for chunk in retrieved_chunks 
            if chunk['relevance_score'] >= self.MINIMUM_RELEVANCE_SCORE
        ]
        
        if len(relevant_chunks) < self.MINIMUM_CHUNKS_REQUIRED:
            return {
                "can_proceed": False,
                "reason": "Insufficient legal material available to answer this query.",
                "chunks_found": len(relevant_chunks),
                "chunks_required": self.MINIMUM_CHUNKS_REQUIRED
            }
        
        # Verify citations exist in KG
        citations = self.extract_citations_from_chunks(relevant_chunks)
        verified_citations = self.verify_citations_in_kg(citations)
        
        if len(verified_citations) == 0:
            return {
                "can_proceed": False,
                "reason": "No verifiable case law found for this query."
            }
        
        return {
            "can_proceed": True,
            "relevant_chunks": relevant_chunks,
            "verified_citations": verified_citations
        }
```

### 8.3 Hallucination Detection

**Method 1: Citation Verification**
```python
def detect_hallucinated_citations(generated_text: str, knowledge_graph: Graph) -> List[str]:
    """Identify citations not in knowledge graph"""
    
    # Extract all citations from generated text
    citations = extract_citations(generated_text)
    
    hallucinated = []
    for citation in citations:
        if not knowledge_graph.case_exists(citation):
            hallucinated.append(citation)
    
    return hallucinated
```

**Method 2: Fact Verification Against Retrieved Context**
```python
def verify_facts_against_context(generated_text: str, retrieved_context: str) -> Dict:
    """Use NLI model to check if generated facts are entailed by context"""
    
    # Split generated text into claims
    claims = extract_factual_claims(generated_text)
    
    unverified_claims = []
    for claim in claims:
        entailment_score = nli_model.predict(
            premise=retrieved_context,
            hypothesis=claim
        )
        
        if entailment_score < 0.8:  # Not strongly entailed
            unverified_claims.append(claim)
    
    return {
        "verified": len(unverified_claims) == 0,
        "unverified_claims": unverified_claims
    }
```

**Method 3: Self-Consistency Check**
```python
def check_self_consistency(query: str, context: str) -> str:
    """Generate answer multiple times and check consistency"""
    
    responses = []
    for _ in range(3):
        response = llm.generate(query, context, temperature=0.1)
        responses.append(response)
    
    # Check if all responses agree on key facts
    consistency_score = calculate_similarity(responses)
    
    if consistency_score < 0.9:
        # Responses are inconsistent - possible hallucination
        return None
    
    return responses[0]
```

### 8.4 Output Verifier Agent

```python
class OutputVerifier:
    """Secondary LLM agent to verify primary output"""
    
    def verify_output(self, generated_output: str, retrieved_context: str) -> Dict:
        """Ask verifier LLM to check the output"""
        
        verification_prompt = f"""
        You are a legal fact-checker. Review the following generated legal argument
        and determine if every claim is supported by the provided legal context.
        
        Generated Output:
        {generated_output}
        
        Legal Context:
        {retrieved_context}
        
        For each claim in the output:
        1. Is it directly supported by the context?
        2. Is the citation accurate?
        3. Is the legal reasoning sound?
        
        Respond with:
        - VERIFIED: All claims supported
        - UNVERIFIED: [List unsupported claims]
        """
        
        verification_result = self.verifier_llm.generate(verification_prompt)
        
        return self.parse_verification_result(verification_result)
```

### 8.5 Fallback Policies

**Policy 1: Insufficient Evidence**
```python
if not evidence_validator.validate(retrieved_chunks)["can_proceed"]:
    return {
        "status": "insufficient_evidence",
        "message": "Insufficient legal material available to answer this query.",
        "suggestions": [
            "Try rephrasing your query",
            "Provide more specific case details",
            "Upload relevant documents"
        ],
        "partial_results": {
            "related_sections": ["Section 138 NI Act", "Section 420 IPC"],
            "similar_cases": ["2020 SCC 123 (related but not directly applicable)"]
        }
    }
```

**Policy 2: Hallucination Detected**
```python
if hallucination_detector.detect(generated_output):
    return {
        "status": "verification_failed",
        "message": "Unable to generate response with verified citations only.",
        "action": "Please consult the following verified sources manually:",
        "verified_sources": list_verified_sources(retrieved_chunks)
    }
```

**Policy 3: Low Confidence**
```python
if confidence_score < 0.8:
    return {
        "status": "low_confidence",
        "message": "The following response is generated with moderate confidence. Please verify independently.",
        "confidence_score": confidence_score,
        "output": generated_output,
        "warning": "Review citations carefully before use in legal proceedings."
    }
```

---

## 9. Cross-Examination Engine

### 9.1 Architecture

```
Witness Statement (Input)
    ↓
┌─────────────────────────────────────────┐
│   Statement Analysis Module              │
│   • Parse into factual claims            │
│   • Extract timeline                     │
│   • Identify key assertions              │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│   Contradiction Detection                │
│   • Compare with case documents          │
│   • Identify inconsistencies             │
│   • Find logical gaps                    │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│   Question Generation                    │
│   • Leading questions                    │
│   • Impeachment questions                │
│   • Credibility challenges               │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│   Legal Precedent Linking                │
│   • Find cases with similar facts        │
│   • Retrieve cross-examination strategies│
└─────────────────────────────────────────┘
```

### 9.2 Contradiction Detection Algorithm

```python
class ContradictionDetector:
    
    def detect_contradictions(self, 
                             witness_statement: str, 
                             case_documents: List[str]) -> List[Dict]:
        """Find factual contradictions"""
        
        # Parse witness statement into claims
        witness_claims = self.extract_factual_claims(witness_statement)
        
        # Parse case documents
        case_facts = []
        for doc in case_documents:
            case_facts.extend(self.extract_factual_claims(doc))
        
        contradictions = []
        
        for witness_claim in witness_claims:
            for case_fact in case_facts:
                # Use NLI model to detect contradiction
                relationship = self.nli_model.predict(
                    premise=witness_claim,
                    hypothesis=case_fact
                )
                
                if relationship == "contradiction":
                    contradictions.append({
                        "witness_claim": witness_claim,
                        "contradicts": case_fact,
                        "source_document": case_fact.source,
                        "severity": self.assess_severity(witness_claim, case_fact)
                    })
        
        return contradictions
```

### 9.3 Question Generation Templates

```python
CROSS_EXAMINATION_TEMPLATES = {
    "contradiction": [
        "You stated {witness_claim}. However, {contradicting_evidence} shows {opposite_fact}. Can you explain this discrepancy?",
        "In your statement, you mentioned {claim_1}. But earlier you said {claim_2}. Which is accurate?",
    ],
    "timeline": [
        "You claim {event_1} happened before {event_2}. But {evidence} suggests the opposite. Can you clarify?",
    ],
    "credibility": [
        "You testified that {fact}. What is the basis of your knowledge?",
        "Were you present when {event} occurred?",
    ],
    "impeachment": [
        "In your previous statement dated {date}, you said {old_claim}. Today you're saying {new_claim}. Why the change?",
    ]
}
```

### 9.4 Question Ranking and Selection

```python
def rank_questions(questions: List[Dict]) -> List[Dict]:
    """Prioritize most impactful questions"""
    
    for question in questions:
        question['impact_score'] = calculate_impact_score(
            severity=question['contradiction_severity'],
            centrality=question['claim_centrality'],  # How central to case theory
            verifiability=question['evidence_strength']
        )
    
    return sorted(questions, key=lambda x: x['impact_score'], reverse=True)
```

---

## 10. Feedback & Retraining System

### 10.1 Feedback Collection Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   USER FEEDBACK INTERFACE                    │
│  For each generated output, lawyers can provide:             │
│  ┌────────────────────────────────────────────────────┐     │
│  │ 1. Correctness Rating                              │     │
│  │    • Accurate ⭐⭐⭐⭐⭐                              │     │
│  │    • Partially accurate ⭐⭐⭐                        │     │
│  │    • Inaccurate ⭐                                  │     │
│  └────────────────────────────────────────────────────┘     │
│  ┌────────────────────────────────────────────────────┐     │
│  │ 2. Specific Feedback                               │     │
│  │    □ Incorrect case citation                       │     │
│  │    □ Misinterpreted legal principle                │     │
│  │    □ Missing relevant precedent                    │     │
│  │    □ Irrelevant case cited                         │     │
│  │    □ Incorrect statutory reference                 │     │
│  │    □ Logical reasoning error                       │     │
│  │    □ Other: [text field]                           │     │
│  └────────────────────────────────────────────────────┘     │
│  ┌────────────────────────────────────────────────────┐     │
│  │ 3. Missing Information                             │     │
│  │    "What should have been included?"               │     │
│  │    [Text field for missing cases/arguments]        │     │
│  └────────────────────────────────────────────────────┘     │
│  ┌────────────────────────────────────────────────────┐     │
│  │ 4. Upload Correct Version (Optional)               │     │
│  │    [File upload for lawyer's corrected version]    │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### 10.2 Feedback Storage Schema

```sql
CREATE TABLE feedback (
    feedback_id UUID PRIMARY KEY,
    user_id UUID,
    query_id UUID,
    generated_output_id UUID,
    
    -- Ratings
    accuracy_rating INTEGER CHECK (accuracy_rating BETWEEN 1 AND 5),
    relevance_rating INTEGER,
    completeness_rating INTEGER,
    
    -- Specific issues
    has_incorrect_citation BOOLEAN,
    has_misinterpretation BOOLEAN,
    has_missing_precedent BOOLEAN,
    has_irrelevant_case BOOLEAN,
    
    -- Details
    incorrect_citations TEXT[],
    missing_cases TEXT[],
    irrelevant_cases TEXT[],
    other_feedback TEXT,
    
    -- Corrected version
    corrected_output_text TEXT,
    corrected_output_file_url TEXT,
    
    -- Metadata
    created_at TIMESTAMP,
    lawyer_expertise_level VARCHAR(50),
    case_type VARCHAR(50)
);

CREATE TABLE retrieval_feedback (
    feedback_id UUID PRIMARY KEY,
    query_id UUID,
    chunk_id UUID,
    
    is_relevant BOOLEAN,
    relevance_score_override FLOAT,
    
    feedback_type VARCHAR(50), -- 'relevant', 'irrelevant', 'partially_relevant'
    created_at TIMESTAMP
);
```

### 10.3 Error Analysis & Clustering

```python
class FeedbackAnalyzer:
    
    def analyze_feedback_patterns(self, time_period: str = "last_30_days") -> Dict:
        """Identify common error patterns"""
        
        feedbacks = self.get_feedbacks(time_period)
        
        # Cluster by error type
        error_clusters = {
            "incorrect_citations": [],
            "missing_precedents": [],
            "irrelevant_retrievals": [],
            "reasoning_errors": []
        }
        
        for feedback in feedbacks:
            if feedback.has_incorrect_citation:
                error_clusters["incorrect_citations"].append(feedback)
            if feedback.has_missing_precedent:
                error_clusters["missing_precedents"].append(feedback)
            # ... etc
        
        # Identify patterns
        patterns = {
            "most_common_missing_cases": self.find_frequently_missing_cases(
                error_clusters["missing_precedents"]
            ),
            "commonly_misretrieved_queries": self.cluster_similar_queries(
                error_clusters["irrelevant_retrievals"]
            ),
            "citation_error_patterns": self.analyze_citation_errors(
                error_clusters["incorrect_citations"]
            )
        }
        
        return patterns
    
    def find_frequently_missing_cases(self, feedbacks: List) -> List[Dict]:
        """Which cases are often missing from results?"""
        missing_cases = []
        for feedback in feedbacks:
            missing_cases.extend(feedback.missing_cases)
        
        # Count frequency
        case_frequency = Counter(missing_cases)
        
        return [
            {"case": case, "frequency": freq}
            for case, freq in case_frequency.most_common(20)
        ]
```

### 10.4 Retraining Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                  WEEKLY FEEDBACK ANALYSIS                    │
│  • Aggregate all feedback                                    │
│  • Identify error patterns                                   │
│  • Generate retraining tasks                                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              RETRAINING TASK GENERATION                      │
│  Task Type 1: Re-index Missing Cases                         │
│    • Cases frequently mentioned as missing                   │
│    • Add to vector DB and KG                                 │
│                                                              │
│  Task Type 2: Update Retrieval Weights                       │
│    • Cases marked as irrelevant → lower weight              │
│    • Cases marked as highly relevant → boost weight         │
│                                                              │
│  Task Type 3: Fine-tune Embedding Model                      │
│    • Use corrected query-document pairs                      │
│    • Improve semantic similarity                             │
│                                                              │
│  Task Type 4: Update Prompt Templates                        │
│    • If reasoning errors detected                            │
│    • Refine prompts for clarity                              │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                 HUMAN REVIEW LAYER                           │
│  • Senior lawyer reviews proposed changes                    │
│  • Approves retraining tasks                                 │
│  • Flags any concerns                                        │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              AUTOMATED RETRAINING EXECUTION                  │
│  • Re-index approved cases                                   │
│  • Update vector DB weights                                  │
│  • Fine-tune models on new data                              │
│  • Update knowledge graph                                    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    A/B TESTING                               │
│  • Deploy updated model to 10% of users                      │
│  • Compare performance metrics                               │
│  • If improved → full rollout                                │
│  • If degraded → rollback                                    │
└─────────────────────────────────────────────────────────────┘
```

### 10.5 Active Learning Loop

```python
class ActiveLearningSystem:
    
    def identify_uncertain_predictions(self) -> List[Dict]:
        """Find queries where system was uncertain"""
        
        # Low confidence generations
        uncertain_queries = Query.objects.filter(
            confidence_score__lt=0.8
        ).order_by('confidence_score')[:100]
        
        return [
            {
                "query_id": q.id,
                "query_text": q.text,
                "confidence": q.confidence_score,
                "generated_output": q.output
            }
            for q in uncertain_queries
        ]
    
    def request_expert_annotation(self, uncertain_queries: List[Dict]):
        """Send to lawyers for manual review"""
        
        for query in uncertain_queries:
            task = ReviewTask.create(
                query=query['query_text'],
                system_output=query['generated_output'],
                assigned_to=self.get_expert_reviewer(),
                priority="high" if query['confidence'] < 0.5 else "medium"
            )
            task.save()
    
    def incorporate_expert_annotations(self):
        """Use reviewed examples for retraining"""
        
        reviewed_tasks = ReviewTask.objects.filter(status="completed")
        
        training_examples = []
        for task in reviewed_tasks:
            training_examples.append({
                "query": task.query,
                "correct_output": task.expert_corrected_output,
                "retrieval_context": task.retrieval_context
            })
        
        # Use for fine-tuning
        self.fine_tune_model(training_examples)
```

### 10.6 Metrics Tracking

```python
class PerformanceMetrics:
    
    def calculate_system_metrics(self, time_period: str) -> Dict:
        """Track system performance over time"""
        
        queries = Query.objects.filter(
            created_at__gte=time_period
        )
        
        feedbacks = Feedback.objects.filter(
            created_at__gte=time_period
        )
        
        return {
            "total_queries": queries.count(),
            "avg_accuracy_rating": feedbacks.aggregate(Avg('accuracy_rating'))['accuracy_rating__avg'],
            "hallucination_rate": feedbacks.filter(has_incorrect_citation=True).count() / feedbacks.count(),
            "insufficient_evidence_rate": queries.filter(status="insufficient_evidence").count() / queries.count(),
            "avg_response_time": queries.aggregate(Avg('response_time_seconds'))['response_time_seconds__avg'],
            "user_satisfaction": feedbacks.filter(accuracy_rating__gte=4).count() / feedbacks.count(),
            
            # Retrieval metrics
            "avg_chunks_retrieved": queries.aggregate(Avg('chunks_retrieved'))['chunks_retrieved__avg'],
            "avg_retrieval_relevance": queries.aggregate(Avg('avg_relevance_score'))['avg_relevance_score__avg'],
            
            # Citation metrics
            "citations_per_response": queries.aggregate(Avg('citation_count'))['citation_count__avg'],
            "verified_citation_rate": self.calculate_verified_citation_rate()
        }
```

---

## 11. Example End-to-End Flow

### Scenario: Lawyer Needs Arguments for Cheque Bounce Case

**Step 1: Initial Query**
```
User Input:
"I need arguments for defending a cheque bounce case. My client issued a cheque 
that bounced due to insufficient funds."
```

**Step 2: Query Analysis & Completion Check**
```python
# System detects missing fields
missing_fields = [
    "case_type",  # Detected as "Criminal" from "cheque bounce"
    "jurisdiction",
    "side_representing",
    "specific_section",
    "defenses_to_explore"
]
```

**Step 3: Clarification Questions**
```
System presents form:

1. Which court has jurisdiction over this case?
   [ ] Supreme Court
   [x] High Court - Delhi
   [ ] District Court - Tis Hazari
   
2. You are representing:
   [ ] Complainant
   [x] Accused (Drawer of cheque)
   
3. Which section is the case filed under?
   [x] Section 138 of Negotiable Instruments Act
   [ ] Section 420 IPC
   
4. What defense strategy are you considering?
   [x] Cheque was given as security
   [x] Legally enforceable debt did not exist
   [ ] Notice was not properly served
   [ ] Cheque was filled by complainant
```

**Step 4: Query Enrichment**
```python
enriched_query = {
    "original_query": "...",
    "case_type": "Criminal - Cheque Bounce",
    "jurisdiction": "Delhi High Court",
    "section": "Section 138 NI Act",
    "side": "Accused/Defendant",
    "defenses": ["Cheque as security", "No legally enforceable debt"],
    "semantic_query": "Defenses for Section 138 NI Act cheque bounce case, 
                       arguments that cheque was given as security and no 
                       legally enforceable debt existed"
}
```

**Step 5: Multi-Channel Retrieval**

**Vector Search Results:**
```
Top 5 chunks:
1. Kumar vs. Sharma (2019 SC) - Cheque as security defense (Score: 0.92)
2. NEPC Micon vs. Magma Leasing (2000 SC) - Legally enforceable debt (Score: 0.89)
3. Rangappa vs. Mohan (2010 SC) - Presumption under S.138 (Score: 0.87)
4. Vijay vs. Lakshmi (2017 Delhi HC) - Security cheque defense (Score: 0.85)
5. M.S. Narayana vs. Sushila (2012 SC) - Burden of proof (Score: 0.83)
```

**Keyword Search Results:**
```
Top 5 results:
1. NEPC Micon vs. Magma Leasing (overlaps with vector)
2. Section 138 NI Act full text
3. SMS Pharmaceuticals vs. Neeta Bhalla (2005 SC)
4. C.C. Alavi vs. Palapetty Muhammed (2007 SC)
5. Hiten P. Dalal vs. Bratindranath Banerjee (2001 SC)
```

**Knowledge Graph Query:**
```cypher
MATCH (case:Case)-[:APPLIES]->(section:Section {section_number: "138"})
WHERE case.court IN ["Supreme Court", "Delhi High Court"]
MATCH (case)-[:ESTABLISHES]->(principle:Legal_Principle)
WHERE principle.name CONTAINS "security" OR principle.name CONTAINS "debt"
RETURN case, principle
ORDER BY case.citation_count DESC
LIMIT 10
```

**Step 6: Hybrid Fusion & Reranking**
```python
# Combine results, deduplicate, rerank
final_chunks = [
    {
        "case": "NEPC Micon Ltd. vs. Magma Leasing Ltd. (2000) 2 SCC 159",
        "paragraph": 23,
        "text": "The complainant has to prove the existence of a legally 
                 enforceable debt or liability...",
        "relevance": 0.94
    },
    {
        "case": "Kumar vs. Sharma (2019) 5 SCC 268",
        "paragraph": 15,
        "text": "When the cheque is given as security, the mere dishonor 
                 does not attract Section 138...",
        "relevance": 0.92
    },
    # ... 5 more chunks
]
```

**Step 7: Pre-Generation Validation**
```python
validation_result = {
    "sufficient_evidence": True,
    "chunks_found": 7,
    "verified_citations": 7,
    "all_citations_valid": True,
    "can_proceed": True
}
```

**Step 8: Generation with RAG Context**
```python
prompt = f"""
You are a senior Indian lawyer. Generate legal arguments for defending an 
accused in a Section 138 NI Act case.

Case Details:
{enriched_query}

Retrieved Legal Precedents:
{format_chunks_for_context(final_chunks)}

Instructions:
- Use ONLY the provided precedents
- Cite case name, citation, and paragraph number for every legal point
- Structure arguments logically
- Do not fabricate any case law
- If a defense strategy lacks precedent support, explicitly state this

Generate defense arguments:
"""

generated_output = llm.generate(prompt, temperature=0.0)
```

**Step 9: Post-Generation Validation**
```python
# Extract citations from generated text
generated_citations = extract_citations(generated_output)
# ['2000 2 SCC 159', '2019 5 SCC 268', '2010 1 SCC 641']

# Verify each against knowledge graph
for citation in generated_citations:
    if not knowledge_graph.verify_citation(citation):
        flag_hallucination(citation)

# Check fact entailment
verify_facts_against_context(generated_output, final_chunks)
```

**Step 10: Final Output to User**
```
DEFENSE ARGUMENTS FOR SECTION 138 NI ACT CASE

1. BURDEN OF PROOF - LEGALLY ENFORCEABLE DEBT

The Supreme Court in NEPC Micon Ltd. vs. Magma Leasing Ltd. [(2000) 2 SCC 159] 
held that the complainant must prove the existence of a legally enforceable 
debt or liability. The Court stated at paragraph 23:

"The complainant has to prove the existence of a legally enforceable debt or 
liability. The presumption under Section 139 is a rebuttable presumption and 
the accused can prove that the cheque was not issued for the discharge of a 
debt or liability."

Argument: Challenge the complainant to prove the underlying debt was legally 
enforceable. If the transaction was illegal, void, or unenforceable (e.g., 
wagering contract, lack of consideration), Section 138 cannot be invoked.

[Confidence: High]
[Supporting Cases: 3]

---

2. CHEQUE ISSUED AS SECURITY

In Kumar vs. Sharma [(2019) 5 SCC 268], the Supreme Court clarified that when 
a cheque is given as security, the mere dishonor does not automatically attract 
Section 138 liability. The Court observed at paragraph 15:

"Where a cheque is given as security and not towards discharge of any existing 
liability, the dishonor of such cheque would not attract the penal provisions 
of Section 138."

Argument: If your client can establish that the cheque was issued as security 
for a future transaction or contingent liability, and not for immediate 
discharge of debt, the prosecution under Section 138 may fail.

[Confidence: High]
[Supporting Cases: 2]

---

3. REBUTTING THE PRESUMPTION UNDER SECTION 139

[... continues with more arguments ...]

---

CASE LAW SUMMARY:
• NEPC Micon Ltd. vs. Magma Leasing Ltd. (2000) 2 SCC 159 - Burden of proof
• Kumar vs. Sharma (2019) 5 SCC 268 - Security cheque defense
• Rangappa vs. Mohan (2010) 1 SCC 641 - Rebutting presumption

[Download Full Citations] [View Source Documents] [Provide Feedback]
```

**Step 11: User Feedback**
```
User rates: ⭐⭐⭐⭐⭐ (5/5)
Comments: "Excellent arguments. Could you also add the recent 2023 Delhi HC 
judgment on this issue?"

System: 
- Records positive feedback
- Flags missing 2023 Delhi HC judgment for review
- Triggers retraining task to index this case
```

---

## 12. Future Scalability Plan

### 12.1 Short-Term (3-6 months)

1. **Expand Legal Coverage:**
   - Index all Supreme Court judgments (1950-present)
   - Index High Court judgments (last 10 years)
   - Add specialized domains:
     - Taxation law
     - Corporate law
     - IP law
     - Family law

2. **Improve Retrieval:**
   - Deploy fine-tuned legal embedding model
   - Implement dense-sparse hybrid retrieval
   - Add citation graph traversal to retrieval

3. **Add Features:**
   - Legal research assistant mode
   - Precedent comparison tool
   - Draft document editor with AI suggestions

### 12.2 Medium-Term (6-12 months)

1. **Multi-Modal Support:**
   - Accept scanned documents via OCR
   - Voice input for queries
   - Generate visual case timelines

2. **Collaborative Features:**
   - Multi-user workspaces
   - Shared case repositories
   - Peer review system

3. **Advanced Analytics:**
   - Judge tendency analysis
   - Success rate prediction
   - Legal strategy recommendations

4. **API Platform:**
   - Expose APIs for legal tech integrations
   - Build marketplace for specialized legal tools

### 12.3 Long-Term (12-24 months)

1. **Predictive Capabilities:**
   - Case outcome prediction
   - Judgment time estimation
   - Settlement probability analysis

2. **Autonomous Workflows:**
   - Automatic document generation pipelines
   - Scheduled legal compliance checks
   - Smart alerts for relevant new judgments

3. **Specialized AI Models:**
   - Fine-tuned models per legal domain
   - Court-specific language models
   - Judge writing style models

4. **Global Expansion:**
   - Support for other jurisdictions
   - Comparative law features
   - International treaty analysis

### 12.4 Technical Scalability

**Infrastructure:**
```
Current (MVP):
- 1M documents indexed
- 10K queries/day
- 100 concurrent users

6 Months:
- 5M documents indexed
- 50K queries/day
- 500 concurrent users
- Multi-region deployment

12 Months:
- 20M documents indexed
- 200K queries/day
- 2000 concurrent users
- Auto-scaling infrastructure
```

**Database Scaling:**
- Shard vector database by court/year
- Partition knowledge graph by legal domain
- Implement caching layers (Redis)
- Use read replicas for PostgreSQL

**Cost Optimization:**
- Cache frequent queries
- Batch processing for non-urgent tasks
- Optimize embedding model size
- Use spot instances for batch jobs

---

## 13. Key Architectural Decisions Summary

| Component | Technology Choice | Rationale |
|-----------|------------------|-----------|
| Vector DB | Pinecone/Weaviate | Managed, scalable, good for legal-scale corpus |
| Knowledge Graph | Neo4j | Native graph DB, excellent for citation networks |
| Search Engine | Elasticsearch | BM25, legal terminology analyzers |
| LLM | Claude 3.5 Sonnet | Best instruction-following, low hallucination |
| Embedding | Fine-tuned MPNet | Domain-adapted for legal text |
| OCR | Tesseract + AWS Textract | Cost-effective for scanned judgments |
| Backend | FastAPI (Python) | Async support, fast, integrates well with ML stack |
| Frontend | React/Next.js | Rich UI, good document viewer support |
| Queue | Celery + Redis | Reliable async task processing |
| Storage | S3 + PostgreSQL | Cost-effective, reliable |

---

## 14. Critical Success Factors

1. **Zero Hallucination Tolerance:**
   - Every output must be verifiable
   - Multiple validation layers
   - Human-in-the-loop for edge cases

2. **Comprehensive Legal Coverage:**
   - All major Indian courts
   - Historical and recent judgments
   - Regular updates with new judgments

3. **User Trust:**
   - Transparent citation sources
   - Clear confidence indicators
   - Easy feedback mechanism

4. **Continuous Improvement:**
   - Active learning from lawyer feedback
   - Regular model updates
   - A/B testing new features

5. **Legal Accuracy Over Speed:**
   - Prefer saying "I don't know"
   - Never guess or extrapolate
   - Evidence-based responses only

---

## 15. Risk Mitigation

| Risk | Mitigation Strategy |
|------|-------------------|
| Hallucinated citations | Multi-layer validation, KG verification, output verifier agent |
| Outdated case law | Weekly ingestion of new judgments, overruling detection |
| Misinterpretation | Lawyer feedback loop, human review of uncertain outputs |
| Data privacy | End-to-end encryption, data anonymization, access controls |
| System downtime | Multi-region deployment, auto-scaling, health monitoring |
| Bias in outputs | Diverse training data, fairness metrics, regular audits |

---

This architecture prioritizes **accuracy, verifiability, and legal reliability** over speed or creativity. The system is designed to be a trustworthy assistant to legal professionals, not a replacement for human legal expertise.

**End of Architecture Document**
