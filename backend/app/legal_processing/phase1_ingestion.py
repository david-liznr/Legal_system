
import os
import json
import re
from typing import List, Dict, Any
from .config import DATA_DIR, START_PAGE, END_PAGE

# Check for pypdf availability
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False
    print("WARNING: pypdf not installed. Cannot extract PDF text.")

# --- Hardcoded Paths (As requested) ---
INPUT_FILE_PATH = r"D:\Chrome download\a202345.pdf" 
OUTPUT_FILE_PATH = os.path.join(DATA_DIR, "phase1_output.json")

def extract_text_from_pdf(file_path: str, start_page: int = 1, end_page: int = None) -> str:
    """
    Extracts raw text from PDF file.
    
    Args:
        file_path: Path to the PDF file
        start_page: Starting page number (1-indexed). Default is 1.
        end_page: Ending page number (1-indexed). None means extract until the last page.
    
    Returns:
        Extracted text from the specified page range
    """
    if not HAS_PYPDF:
        raise ImportError("pypdf library is required. Install it with: pip install pypdf")
    
    print(f"Extracting text from PDF: {file_path}")
    reader = PdfReader(file_path)
    total_pages = len(reader.pages)
    
    # Validate and adjust page range
    if start_page < 1:
        start_page = 1
    if end_page is None or end_page > total_pages:
        end_page = total_pages
    
    print(f"Total pages in PDF: {total_pages}")
    print(f"Extracting from page {start_page} to {end_page}")
    
    full_text = ""
    
    # Convert to 0-indexed for iteration
    for page_num in range(start_page - 1, end_page):
        page = reader.pages[page_num]
        text = page.extract_text()
        full_text += text + "\n"
        
        # Progress indicator every 10 pages
        if (page_num + 1) % 10 == 0:
            print(f"  Processed {page_num + 1} pages...")
    
    print(f"Extraction complete: {end_page - start_page + 1} pages extracted")
    return full_text

def parse_sections(text: str, act_name: str = "Bharatiya Nyaya Sanhita") -> List[Dict[str, Any]]:
    """
    Parses legal sections from extracted text using regex patterns.
    
    Pattern matches:
    - Section numbers (e.g., "Section 1.", "1.", "Section 103")
    - Section titles (usually follows section number)
    - Content until next section
    """
    sections = []
    
    # Regex pattern to match section headers
    # Matches: "Section 123." or "123." at start of line, followed by title
    section_pattern = r'(?:Section\s+)?(\d+)\.\s*([^\n]+)'
    
    # Find all section matches
    matches = list(re.finditer(section_pattern, text, re.MULTILINE | re.IGNORECASE))
    
    print(f"Found {len(matches)} potential sections")
    
    for i, match in enumerate(matches):
        section_number = match.group(1)
        section_title = match.group(2).strip()
        
        # Extract content between this section and the next
        start_pos = match.end()
        end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[start_pos:end_pos].strip()
        
        # Skip if content is too short (likely not a real section)
        if len(content) < 20:
            continue
        
        # Extract clauses (subsections like (1), (2), (a), (b))
        clauses = extract_clauses(content, section_number)
        
        sections.append({
            "section_number": section_number,
            "title": section_title,
            "content": content,
            "clauses": clauses
        })
    
    return sections

def extract_clauses(content: str, section_number: str) -> List[str]:
    """
    Extracts clauses/subsections from section content.
    Matches patterns like (1), (2), (a), (b), etc.
    """
    clauses = []
    
    # Pattern for numbered clauses: (1), (2), etc.
    numbered_pattern = r'\((\d+)\)'
    numbered_matches = re.findall(numbered_pattern, content)
    clauses.extend([f"{section_number}({num})" for num in numbered_matches])
    
    # Pattern for lettered clauses: (a), (b), etc.
    lettered_pattern = r'\(([a-z])\)'
    lettered_matches = re.findall(lettered_pattern, content)
    clauses.extend([f"{section_number}({letter})" for letter in lettered_matches])
    
    return clauses

def extract_definitions(sections: List[Dict[str, Any]]) -> Dict[str, str]:
    """
    Extracts definitions from sections (usually Section 2 or similar).
    """
    definitions = {}
    
    for section in sections:
        if "definition" in section["title"].lower():
            # Look for definition patterns: "term" means ...
            def_pattern = r'["\']([^"\']+)["\']\s+means\s+([^.;]+)'
            matches = re.findall(def_pattern, section["content"], re.IGNORECASE)
            
            for term, meaning in matches:
                definitions[term.strip()] = meaning.strip()
    
    return definitions

def detect_citations(content: str) -> List[str]:
    """
    Detects citations to other sections within the content.
    Patterns: "Section 123", "under section 45", "as per Section 67"
    """
    citations = []
    
    # Pattern to match section references
    citation_pattern = r'[Ss]ection\s+(\d+)'
    matches = re.findall(citation_pattern, content)
    
    # Remove duplicates and return
    return list(set(matches))

def parse_document(file_path: str) -> List[Dict[str, Any]]:
    """
    Main parsing function that orchestrates PDF extraction and section parsing.
    """
    if not os.path.exists(file_path):
        print(f"ERROR: File not found at {file_path}")
        return []
    
    # Extract text from PDF
    try:
        raw_text = extract_text_from_pdf(file_path, start_page=START_PAGE, end_page=END_PAGE)
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return []
    
    # Determine act name from filename or content
    act_name = "Bharatiya Nyaya Sanhita"  # Default
    if "bnss" in file_path.lower() or "procedure" in raw_text[:1000].lower():
        act_name = "Bharatiya Nagarik Suraksha Sanhita"
    
    # Parse sections
    sections = parse_sections(raw_text, act_name)
    
    # Extract definitions
    definitions = extract_definitions(sections)
    print(f"Extracted {len(definitions)} definitions")
    
    return [{
        "act_name": act_name,
        "sections": sections,
        "definitions": definitions
    }]

def structure_data(raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Structures the parsed data with metadata and citation mappings.
    """
    print("Structuring data and adding metadata...")
    structured_output = []
    
    for act in raw_data:
        act_name = act["act_name"]
        
        for section in act["sections"]:
            # Detect citations in this section
            citations = detect_citations(section["content"])
            
            # Determine section type
            section_type = "Provision"
            if "definition" in section["title"].lower():
                section_type = "Definition"
            elif "punishment" in section["title"].lower() or "penalty" in section["title"].lower():
                section_type = "Penalty"
            elif "procedure" in section["title"].lower():
                section_type = "Procedure"
            
            item = {
                "id": f"{act_name.replace(' ', '_')}_Sec_{section['section_number']}",
                "metadata": {
                    "act": act_name,
                    "section_number": section["section_number"],
                    "title": section["title"],
                    "type": section_type,
                    "hierarchy_level": "Section",
                    "num_clauses": len(section["clauses"])
                },
                "content": section["content"],
                "clauses": section["clauses"],
                "citations": citations  # Cross-references to other sections
            }
            structured_output.append(item)
    
    print(f"Structured {len(structured_output)} sections")
    return structured_output

def save_intermediate(data: List[Dict[str, Any]], output_path: str):
    """
    Saves the structured data to a JSON file for the next phase.
    """
    print(f"Saving intermediate processed data to: {output_path}")
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Phase 1 Complete: {len(data)} sections saved successfully.")
    except Exception as e:
        print(f"Error saving file: {e}")

def main():
    print("="*60)
    print("PHASE 1: Data Preparation & Ingestion")
    print("="*60)
    
    # 1. Parse document
    raw_data = parse_document(INPUT_FILE_PATH)
    
    if not raw_data or not raw_data[0].get("sections"):
        print("ERROR: No sections extracted. Check PDF file and parsing logic.")
        return
    
    # 2. Structure with metadata
    processed_data = structure_data(raw_data)
    
    # 3. Save for Phase 2
    save_intermediate(processed_data, OUTPUT_FILE_PATH)
    
    print("="*60)

if __name__ == "__main__":
    main()
