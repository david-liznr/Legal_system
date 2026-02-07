
import os
import json
import csv
import re
from typing import List, Dict, Any

# Configure paths
CSV_PATH = r"e:\work\Legal_data\bns_sections.csv"
DATA_DIR = r"e:\work\Liznr_legal\backend\app\legal_processing\data"
STAGING_FILE = os.path.join(DATA_DIR, "phase3_graph_staging.json")

# Ensure data dir exists
os.makedirs(DATA_DIR, exist_ok=True)

class BNSGraphExtractor:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.nodes = []
        self.edges = []
        self.node_ids = set()
        self.sections_cache = {} # Map section numbers to IDs
        
    def add_node(self, node_id, node_type, properties):
        if node_id not in self.node_ids:
            self.nodes.append({
                "id": node_id,
                "type": node_type,
                "properties": properties
            })
            self.node_ids.add(node_id)

    def add_edge(self, from_id, to_id, edge_type):
        self.edges.append({
            "from": from_id,
            "to": to_id,
            "type": edge_type
        })

    def load_data(self) -> List[Dict[str, Any]]:
        sections = []
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sections.append(row)
        return sections

    def extract_graph(self):
        print(f"Loading data from {self.csv_path}...")
        raw_data = self.load_data()
        
        # 1. Create the Root Act Node
        act_id = "ACT_BNS_2023"
        self.add_node(act_id, "Act", {
            "name": "Bharatiya Nyaya Sanhita",
            "year": 2023,
            "short_name": "BNS"
        })

        # 2. First Pass: Create Sections and Chapters
        chapters_created = set()
        print("Creating Core Hierarchy (Act -> Chapter -> Section)...")
        for section in raw_data:
            chap_num = section['Chapter']
            chap_name = section['Chapter_name']
            sec_num = section['Section']
            sec_name = section['Section_name']
            
            chap_id = f"CHAP_{chap_num}"
            sec_id = f"SEC_{sec_num.replace(' ', '_')}"
            self.sections_cache[sec_num] = sec_id

            # Create Chapter Node
            if chap_id not in chapters_created:
                self.add_node(chap_id, "Chapter", {
                    "number": chap_num,
                    "name": chap_name
                })
                self.add_edge(act_id, chap_id, "CONTAINS")
                chapters_created.add(chap_id)

            # Create Section Node
            self.add_node(sec_id, "Section", {
                "number": sec_num,
                "name": sec_name,
                "full_text_preview": section['Description'][:300] + "..."
            })
            self.add_edge(chap_id, sec_id, "CONTAINS")

        # 3. Second Pass: Extract Relationships
        print("Extracting Semantic Relationships (CITES, DEFINES, SUPERSEDES, AMENDS)...")
        for section in raw_data:
            sec_num = section['Section']
            text = section['Description']
            current_sec_id = self.sections_cache[sec_num]

            # A. DEFINES (Legal Concepts)
            # Find definitions in double quotes like "public servant"
            concepts = re.findall(r'"([^"]+)"', text)
            for concept in concepts:
                if len(concept) > 3 and len(concept) < 50: # Filter noise
                    concept_id = f"CONC_{concept.upper().replace(' ', '_')}"
                    self.add_node(concept_id, "Legal Concept", {"name": concept})
                    self.add_edge(current_sec_id, concept_id, "DEFINES")

            # B. CITES (Cross-references)
            cited_sections = re.findall(r'[Ss]ection\s+(\d+[A-Z]?)', text)
            for cited_num in cited_sections:
                if cited_num in self.sections_cache and cited_num != sec_num:
                    self.add_edge(current_sec_id, self.sections_cache[cited_num], "CITES")

            # C. SUPERSEDES (IPC Mappings)
            # Logic: If text mentions "Indian Penal Code" and a section number
            if "Indian Penal Code" in text or "IPC" in text:
                ipc_id = "ACT_IPC_1860"
                self.add_node(ipc_id, "Act", {"name": "Indian Penal Code", "short_name": "IPC", "year": 1860})
                
                # Check for "corresponding to section X of IPC" or similar
                ipc_refs = re.findall(r'[Pp]enal [Cc]ode\s+.*section\s+(\d+)', text)
                for ipc_sec in ipc_refs:
                    ipc_sec_node = f"IPC_SEC_{ipc_sec}"
                    self.add_node(ipc_sec_node, "ExternalSection", {"number": ipc_sec, "act": "IPC"})
                    self.add_edge(current_sec_id, ipc_sec_node, "SUPERSEDES")
                
                self.add_edge(current_sec_id, ipc_id, "RELATES_TO")

            # D. AMENDS
            if any(key in text.lower() for key in ["amended by", "substituted by", "repealed by"]):
                # Mark as an amending relationship if an act is mentioned
                act_refs = re.findall(r'[Aa]ct\s+\d+\s+of\s+\d+', text)
                for act_ref in act_refs:
                    ext_act_id = f"ACT_EXT_{act_ref.replace(' ', '_')}"
                    self.add_node(ext_act_id, "ExternalAct", {"name": act_ref})
                    self.add_edge(current_sec_id, ext_act_id, "AMENDS")

            # E. CASES
            # Regex for common Case Law citations (e.g., AIR 2023 SC 123, SCR, etc.)
            case_cites = re.findall(r'([A-Z]+\s+\d{4}\s+[A-Z\s]+\s+\d+)', text)
            for case in case_cites:
                case_id = f"CASE_{case.replace(' ', '_')}"
                self.add_node(case_id, "Case", {"citation": case})
                self.add_edge(current_sec_id, case_id, "CITES")

    def save_staging(self):
        data = {
            "metadata": {
                "act": "BNS 2023",
                "total_nodes": len(self.nodes),
                "total_edges": len(self.edges),
                "status": "Awaiting Verification"
            },
            "nodes": self.nodes,
            "edges": self.edges
        }
        print(f"Saving staging data to {STAGING_FILE}...")
        with open(STAGING_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print("✅ Staging data saved successfully.")

    def run(self):
        self.extract_graph()
        self.save_staging()

if __name__ == "__main__":
    extractor = BNSGraphExtractor(CSV_PATH)
    extractor.run()
