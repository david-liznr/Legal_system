# Indian Legal AI Companion - System Flow Diagrams

## 1. High-Level System Architecture

```mermaid
graph TB
    subgraph "User Layer"
        UI[Web/Mobile Interface]
        DOC[Document Upload]
        QUERY[Query Input]
    end
    
    subgraph "Orchestration Layer"
        QCE[Query Completion Engine]
        VALID[Field Validator]
        QB[Query Builder]
    end
    
    subgraph "Retrieval Layer"
        VS[Vector Search<br/>Pinecone/Weaviate]
        KS[Keyword Search<br/>Elasticsearch]
        KG[Knowledge Graph<br/>Neo4j]
        FUSION[Hybrid Fusion<br/>& Reranking]
    end
    
    subgraph "Validation Layer Pre-Gen"
        EVID[Evidence Threshold<br/>Validator]
        CITE_CHECK[Citation Existence<br/>Checker]
    end
    
    subgraph "Generation Layer"
        LLM[LLM with RAG<br/>Claude/GPT-4]
        PROMPT[Task-Specific<br/>Prompts]
    end
    
    subgraph "Validation Layer Post-Gen"
        HALL_DET[Hallucination<br/>Detector]
        FACT_VER[Fact Verifier]
        CITE_VAL[Citation Validator]
    end
    
    subgraph "Output Layer"
        FORMAT[Output Formatter]
        CONF[Confidence Scorer]
        PRES[Presentation Layer]
    end
    
    subgraph "Learning Layer"
        FEEDBACK[Feedback Collection]
        ANALYSIS[Error Analysis]
        RETRAIN[Retraining Pipeline]
    end
    
    UI --> QUERY
    DOC --> QUERY
    QUERY --> QCE
    QCE --> VALID
    VALID -->|Complete| QB
    VALID -->|Incomplete| UI
    
    QB --> VS
    QB --> KS
    QB --> KG
    
    VS --> FUSION
    KS --> FUSION
    KG --> FUSION
    
    FUSION --> EVID
    EVID -->|Sufficient| CITE_CHECK
    EVID -->|Insufficient| UI
    CITE_CHECK -->|Valid| LLM
    CITE_CHECK -->|Invalid| UI
    
    LLM --> PROMPT
    PROMPT --> HALL_DET
    
    HALL_DET --> FACT_VER
    FACT_VER --> CITE_VAL
    CITE_VAL -->|Pass| FORMAT
    CITE_VAL -->|Fail| UI
    
    FORMAT --> CONF
    CONF --> PRES
    PRES --> UI
    
    PRES --> FEEDBACK
    FEEDBACK --> ANALYSIS
    ANALYSIS --> RETRAIN
    RETRAIN --> VS
    RETRAIN --> KG
```

## 2. RAG Pipeline Flow

```mermaid
flowchart TD
    START([User Query]) --> INTENT[Intent Classification<br/>Argument/Draft/Cross-Exam]
    INTENT --> ENTITY[Entity Extraction<br/>Case Type, Sections, Parties]
    ENTITY --> CHECK{All Required<br/>Fields Present?}
    
    CHECK -->|No| CLARIFY[Generate Clarification<br/>Questions - MCQ/Dropdown]
    CLARIFY --> FORM[Present Form to User]
    FORM --> COLLECT[Collect User Input]
    COLLECT --> CHECK
    
    CHECK -->|Yes| ENRICH[Enrich Query Context]
    ENRICH --> EMBED[Generate Query Embedding<br/>Legal-Domain Model]
    
    EMBED --> PARALLEL{Parallel Retrieval}
    
    PARALLEL --> VECTOR[Vector Search<br/>Top 20 chunks]
    PARALLEL --> KEYWORD[Keyword Search BM25<br/>Top 20 results]
    PARALLEL --> GRAPH[Graph Traversal<br/>Related cases via citations]
    
    VECTOR --> FUSE[Reciprocal Rank Fusion]
    KEYWORD --> FUSE
    GRAPH --> FUSE
    
    FUSE --> RERANK[Cross-Encoder Reranking<br/>Legal Relevance Scoring]
    RERANK --> TOP[Select Top 5-10 Chunks]
    
    TOP --> THRESHOLD{Meet Evidence<br/>Threshold?}
    THRESHOLD -->|No| INSUFFICIENT[Return: Insufficient<br/>Legal Material]
    THRESHOLD -->|Yes| KG_VERIFY[Verify Citations in KG]
    
    KG_VERIFY --> ASSEMBLE[Assemble Context<br/>with Metadata]
    ASSEMBLE --> PROMPT_BUILD[Build RAG Prompt<br/>Template]
    
    PROMPT_BUILD --> GENERATE[LLM Generation<br/>Temperature: 0.0]
    GENERATE --> EXTRACT_CITE[Extract Citations<br/>from Output]
    
    EXTRACT_CITE --> VERIFY_CITE[Verify Each Citation<br/>Against KG]
    VERIFY_CITE --> VALID_CITE{All Citations<br/>Valid?}
    
    VALID_CITE -->|No| HALLUCINATION[Flag Hallucination<br/>Reject Output]
    VALID_CITE -->|Yes| FACT_CHECK[NLI-Based Fact<br/>Verification]
    
    FACT_CHECK --> VALID_FACT{Facts Entailed<br/>by Context?}
    VALID_FACT -->|No| REJECT[Reject Output]
    VALID_FACT -->|Yes| CONFIDENCE[Calculate Confidence<br/>Score]
    
    CONFIDENCE --> OUTPUT[Format Output with<br/>Citations & Sources]
    OUTPUT --> END([Present to User])
    
    INSUFFICIENT --> END
    HALLUCINATION --> END
    REJECT --> END
```

## 3. Knowledge Graph Structure

```mermaid
graph LR
    subgraph "Core Entities"
        CASE[Case Node<br/>case_id, citation, court]
        STATUTE[Statute Node<br/>name, year_enacted]
        SECTION[Section Node<br/>section_number, text]
        PRINCIPLE[Legal Principle<br/>name, description]
        JUDGE[Judge<br/>name, court, tenure]
        PARTY[Party<br/>name, type]
    end
    
    CASE -->|CITES| CASE
    CASE -->|OVERRULES| CASE
    CASE -->|FOLLOWS| CASE
    CASE -->|DISTINGUISHES| CASE
    CASE -->|INTERPRETS| SECTION
    CASE -->|APPLIES| SECTION
    CASE -->|ESTABLISHES| PRINCIPLE
    CASE -->|PRESIDED_BY| JUDGE
    CASE -->|INVOLVES| PARTY
    SECTION -->|PART_OF| STATUTE
    
    style CASE fill:#e1f5ff
    style STATUTE fill:#fff4e1
    style SECTION fill:#f0ffe1
    style PRINCIPLE fill:#ffe1f5
    style JUDGE fill:#e1ffe8
    style PARTY fill:#ffe8e1
```

## 4. Document Ingestion Pipeline

```mermaid
flowchart TD
    UPLOAD[Document Upload<br/>PDF/DOCX/Scan] --> QUEUE[SQS Queue]
    QUEUE --> DETECT[File Type Detection]
    
    DETECT --> NATIVE{Native PDF?}
    NATIVE -->|Yes| PYPDF[PyPDF2 Extraction]
    NATIVE -->|No| OCR[Tesseract OCR]
    
    PYPDF --> CLASSIFY
    OCR --> CLASSIFY
    
    CLASSIFY[Document Classification<br/>ML Model] --> TYPE{Document Type}
    
    TYPE -->|Judgment| META_J[Extract Metadata:<br/>Case name, Citation,<br/>Court, Judges, Sections]
    TYPE -->|Statute| META_S[Extract Metadata:<br/>Act name, Year,<br/>Section numbers]
    TYPE -->|Other| META_O[Basic Metadata]
    
    META_J --> SEGMENT[Judgment Segmentation:<br/>Facts, Arguments,<br/>Reasoning, Ratio, Order]
    META_S --> SECTION_PARSE[Section Parsing]
    META_O --> CHUNK_GEN
    
    SEGMENT --> CITE_EXT[Citation Extraction<br/>Regex + ML Model]
    SECTION_PARSE --> CHUNK_GEN
    
    CITE_EXT --> CHUNK_GEN[Legal-Aware Chunking<br/>500-800 tokens]
    CHUNK_GEN --> EMBED_GEN[Generate Embeddings<br/>Fine-tuned Model]
    
    EMBED_GEN --> STORE_VDB[Store in Vector DB<br/>with Metadata]
    EMBED_GEN --> CREATE_NODES[Create KG Nodes<br/>Case/Statute/Section]
    
    CREATE_NODES --> CREATE_REL[Create Relationships<br/>CITES, APPLIES, etc.]
    CREATE_REL --> STORE_KG[Store in Neo4j]
    
    STORE_VDB --> INDEX_ES[Index in Elasticsearch<br/>for Keyword Search]
    STORE_KG --> STORE_META[Store Metadata<br/>in PostgreSQL]
    
    INDEX_ES --> COMPLETE[Ingestion Complete]
    STORE_META --> COMPLETE
```

## 5. Feedback & Retraining Loop

```mermaid
flowchart LR
    USER[User Provides Feedback] --> COLLECT[Feedback Collection<br/>Rating + Issues]
    COLLECT --> STORE_FB[Store in Feedback DB<br/>PostgreSQL]
    
    STORE_FB --> WEEKLY[Weekly Analysis]
    WEEKLY --> CLUSTER[Error Clustering:<br/>Missing cases<br/>Wrong citations<br/>Bad retrieval]
    
    CLUSTER --> TASK_GEN[Generate Retraining Tasks]
    
    TASK_GEN --> TASK1[Task 1:<br/>Index Missing Cases]
    TASK_GEN --> TASK2[Task 2:<br/>Adjust Retrieval Weights]
    TASK_GEN --> TASK3[Task 3:<br/>Fine-tune Embeddings]
    TASK_GEN --> TASK4[Task 4:<br/>Update KG]
    
    TASK1 --> REVIEW[Human Expert Review]
    TASK2 --> REVIEW
    TASK3 --> REVIEW
    TASK4 --> REVIEW
    
    REVIEW --> APPROVE{Approved?}
    APPROVE -->|Yes| EXECUTE[Execute Tasks]
    APPROVE -->|No| REJECT[Reject/Modify]
    
    EXECUTE --> UPDATE_VDB[Update Vector DB]
    EXECUTE --> UPDATE_KG[Update Knowledge Graph]
    EXECUTE --> FINETUNE[Fine-tune Models]
    
    UPDATE_VDB --> AB_TEST[A/B Test<br/>10% Traffic]
    UPDATE_KG --> AB_TEST
    FINETUNE --> AB_TEST
    
    AB_TEST --> METRICS{Improved?}
    METRICS -->|Yes| ROLLOUT[Full Rollout]
    METRICS -->|No| ROLLBACK[Rollback]
    
    ROLLOUT --> MONITOR[Monitor Performance]
    REJECT --> END[End]
    ROLLBACK --> END
    MONITOR --> END
```

## 6. Multi-Layer Validation Flow

```mermaid
flowchart TB
    START([Generated Output]) --> L1[Layer 1: Citation Extraction]
    L1 --> L2[Layer 2: KG Verification<br/>Do all citations exist?]
    
    L2 --> CHECK1{Citations<br/>Exist?}
    CHECK1 -->|No| HALT1[REJECT:<br/>Hallucinated Citation]
    CHECK1 -->|Yes| L3[Layer 3: Overruling Check<br/>Are citations still valid?]
    
    L3 --> CHECK2{Still<br/>Valid?}
    CHECK2 -->|No| WARN[WARNING:<br/>Overruled Case]
    CHECK2 -->|Yes| L4[Layer 4: Fact Entailment<br/>NLI Model]
    
    L4 --> CHECK3{Facts Supported<br/>by Context?}
    CHECK3 -->|No| HALT2[REJECT:<br/>Unsupported Claim]
    CHECK3 -->|Yes| L5[Layer 5: Self-Consistency<br/>Generate 3x, Compare]
    
    L5 --> CHECK4{Consistent<br/>Outputs?}
    CHECK4 -->|No| HALT3[REJECT:<br/>Inconsistent Reasoning]
    CHECK4 -->|Yes| L6[Layer 6: Verifier Agent<br/>Secondary LLM Check]
    
    L6 --> CHECK5{Verifier<br/>Approves?}
    CHECK5 -->|No| HALT4[REJECT:<br/>Verification Failed]
    CHECK5 -->|Yes| CONF[Calculate Confidence Score]
    
    CONF --> FINAL{Confidence<br/>> 0.8?}
    FINAL -->|Yes| APPROVE[APPROVED:<br/>Output to User]
    FINAL -->|No| LOW_CONF[LOW CONFIDENCE:<br/>Present with Warning]
    
    HALT1 --> FEEDBACK[Log Failure<br/>for Analysis]
    HALT2 --> FEEDBACK
    HALT3 --> FEEDBACK
    HALT4 --> FEEDBACK
    WARN --> FEEDBACK
    
    APPROVE --> END([End])
    LOW_CONF --> END
    FEEDBACK --> END
```

## 7. Cross-Examination Question Generation

```mermaid
flowchart TD
    WITNESS[Witness Statement] --> PARSE[Parse into Factual Claims]
    PARSE --> TIMELINE[Extract Timeline Events]
    TIMELINE --> CLAIM_LIST[List of Claims]
    
    CLAIM_LIST --> COMPARE[Compare with Case Documents]
    
    subgraph "Contradiction Detection"
        COMPARE --> NLI[NLI Model:<br/>Premise vs Hypothesis]
        NLI --> CONTRA{Contradiction<br/>Detected?}
        CONTRA -->|Yes| RECORD_C[Record Contradiction]
        CONTRA -->|No| NEXT1[Next Claim]
    end
    
    RECORD_C --> SEVERITY[Assess Severity<br/>Central vs Peripheral]
    SEVERITY --> QUESTIONS[Generate Questions<br/>from Templates]
    
    QUESTIONS --> TYPE1[Type 1: Direct Contradiction<br/>"You said X, but Y shows Z"]
    QUESTIONS --> TYPE2[Type 2: Timeline Issues<br/>"X before Y or after?"]
    QUESTIONS --> TYPE3[Type 3: Credibility<br/>"How do you know?"]
    QUESTIONS --> TYPE4[Type 4: Impeachment<br/>"Previous statement differs"]
    
    TYPE1 --> RANK[Rank by Impact Score]
    TYPE2 --> RANK
    TYPE3 --> RANK
    TYPE4 --> RANK
    
    RANK --> PRECEDENT[Link to Relevant<br/>Cross-Exam Strategies<br/>from Case Law]
    PRECEDENT --> OUTPUT[Top 10 Questions<br/>with Sources]
    
    OUTPUT --> END([Present to User])
```

---

## Key Design Principles Visualization

```mermaid
mindmap
    root((Indian Legal AI))
        Zero Hallucination
            Multi-layer validation
            KG citation verification
            Evidence thresholds
            Fact checking
        Structured Input
            Mandatory field completion
            MCQ-based clarification
            No free-text where possible
            Validation gates
        Source Grounding
            Every claim cited
            Paragraph references
            Court metadata
            Verifiable sources
        Continuous Learning
            Lawyer feedback
            Error clustering
            Active learning
            A/B testing
        Conservative Design
            Prefer "I don't know"
            No guessing
            Evidence-based only
            Low temperature generation
```

---

## Technology Stack Overview

```mermaid
graph TB
    subgraph "Frontend"
        REACT[React/Next.js]
        UI_COMP[Form Components<br/>PDF Viewer<br/>Citation Display]
    end
    
    subgraph "Backend"
        API[FastAPI]
        CELERY[Celery Workers]
        REDIS[Redis Cache]
    end
    
    subgraph "ML/AI"
        EMBED[Fine-tuned MPNet<br/>Embeddings]
        LLM_GEN[Claude 3.5 Sonnet<br/>Generation]
        NER[Legal NER Model<br/>SpaCy/BERT]
        RERANK[Cross-Encoder<br/>Reranking]
    end
    
    subgraph "Data Stores"
        VDB[Vector DB<br/>Pinecone/Weaviate]
        KG_DB[Knowledge Graph<br/>Neo4j]
        SEARCH[Elasticsearch<br/>BM25]
        SQL[PostgreSQL<br/>Metadata]
        S3_STORE[S3/MinIO<br/>Documents]
    end
    
    REACT --> API
    API --> CELERY
    API --> REDIS
    
    CELERY --> EMBED
    CELERY --> LLM_GEN
    CELERY --> NER
    CELERY --> RERANK
    
    EMBED --> VDB
    LLM_GEN --> VDB
    NER --> KG_DB
    RERANK --> SEARCH
    
    VDB --> SQL
    KG_DB --> SQL
    SEARCH --> SQL
    SQL --> S3_STORE
```
