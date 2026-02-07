# Legal Processing Pipeline

A 5-phase data processing pipeline for Indian legal documents (BNS/BNSS).

## Overview

This pipeline handles:
- **Phase 1**: Data ingestion and parsing from PDF documents
- **Phase 2**: Vector database setup with semantic embeddings
- **Phase 3**: Graph database construction (Neo4j)
- **Phase 4**: Hybrid retrieval (Vector + Graph)
- **Phase 5**: Integration and query interface

## Phase 1: Data Preparation & Ingestion

### Features
✅ **PDF Text Extraction**: Uses `pypdf` to extract text from legal documents
✅ **Section Parsing**: Regex-based parsing to identify sections, titles, and content
✅ **Clause Extraction**: Automatically extracts subsections like (1), (2), (a), (b)
✅ **Definition Extraction**: Identifies and extracts legal definitions
✅ **Citation Mapping**: Detects cross-references between sections
✅ **Metadata Structuring**: Adds section type, hierarchy level, and other metadata

### Usage

```bash
# Run Phase 1
python -m backend.app.legal_processing.phase1_ingestion
```

**Input**: PDF file (hardcoded path in script)
**Output**: `data/phase1_output.json` - Structured JSON with sections, clauses, citations

### Configuration

#### 1. Set Input PDF Path
Edit the hardcoded path in `phase1_ingestion.py`:
```python
INPUT_FILE_PATH = r"D:\Chrome download\a202345.pdf"
```

#### 2. Configure Page Range (Optional)
Edit `config.py` to extract from specific pages:

```python
# Extract from page 16 onwards (skip cover, TOC, etc.)
START_PAGE = 16
END_PAGE = None  # None = extract until last page

# Or extract a specific range
START_PAGE = 16
END_PAGE = 100  # Extract pages 16-100 only
```

**Use Cases**:
- Skip cover pages, table of contents, index
- Extract only the main content chapters
- Process large PDFs in chunks

**Default**: If not configured, extracts from page 1 to the last page.

## Phase 2: Vector Database Setup

### Features
- Semantic chunking (500-1000 tokens)
- Embedding generation using `all-mpnet-base-v2` or `legal-bert-base-uncased`
- Vector storage simulation (JSON format)

### Usage

```bash
python -m backend.app.legal_processing.phase2_vector_db
```

**Input**: `data/phase1_output.json`
**Output**: `data/phase2_vectors.json`

## Phase 3: Graph Database Setup

### Features
- Neo4j graph schema design
- Node types: Section, Act, Legal Concepts
- Edge types: CITES, CONTAINS, RELATES_TO
- Hierarchical structure modeling

### Usage

```bash
python -m backend.app.legal_processing.phase3_graph_db
```

**Input**: `data/phase1_output.json`
**Output**: Neo4j graph database (requires Neo4j connection)

## Phase 4: Hybrid Retrieval

### Features
- Vector similarity search
- Graph traversal for citations
- Result merging and re-ranking

### Usage

```bash
python -m backend.app.legal_processing.phase4_retrieval
```

## Phase 5: Integration & Testing

### Features
- Unified query interface
- End-to-end pipeline testing

### Usage

```bash
python -m backend.app.legal_processing.phase5_integration
```

## Data Flow

```
PDF Document
    ↓
[Phase 1] → phase1_output.json
    ↓
[Phase 2] → phase2_vectors.json (Embeddings)
    ↓
[Phase 3] → Neo4j Graph DB
    ↓
[Phase 4] → Hybrid Search Results
    ↓
[Phase 5] → Query Interface
```

## Requirements

- Python 3.8+
- pypdf
- sentence-transformers
- neo4j (for Phase 3)
- All dependencies in `backend/requirements.txt`

## Notes

- Each phase can run independently
- Phases 2-5 depend on Phase 1 output
- File paths are currently hardcoded for testing
- Mock implementations where external services (Neo4j, Vector DB) are not configured
