from neo4j import GraphDatabase
from app.core.config import settings
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class KGWriter:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI, 
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
        self.database = settings.NEO4J_DATABASE

    def close(self):
        self.driver.close()

    def create_statute_section(self, act_name: str, section: str):
        # MVP: Create strict StatuteSection node
        query = """
        MERGE (s:StatuteSection {code: $act_name, section: $section})
        """
        with self.driver.session(database=self.database) as session:
            session.run(query, act_name=act_name, section=section)

    def write_case_nodes(self, case_metadata: Dict[str, Any], paragraph_nodes: List[Dict[str, Any]]):
        """
        Writes Case and Paragraph nodes, and their relationships.
        Transactions are used for atomicity.
        """
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._create_case_and_paras, case_metadata, paragraph_nodes)

    @staticmethod
    def _create_case_and_paras(tx, case_meta: Dict[str, Any], paras: List[Dict[str, Any]]):
        # 1. Create Case Node
        create_case_query = """
        MERGE (c:Case {case_id: $case_id})
        SET c.court = $court,
            c.date = $date,
            c.authority_level = $authority_level,
            c.status = $status,
            c.title = $title
        """
        tx.run(create_case_query, 
               case_id=case_meta.get("case_id"),
               court=case_meta.get("court"),
               date=case_meta.get("date"),
               authority_level=case_meta.get("authority_level", "SC"),
               status="verified",
               title=case_meta.get("title", "Unknown Case"))

        # 2. Create Paragraph Nodes and link to Case
        # We process paragraphs in batch if possible, but loop is fine for MVP
        for p in paras:
            cypher = """
            MATCH (c:Case {case_id: $case_id})
            MERGE (p:Paragraph {para_id: $para_id})
            SET p.para_number = $para_number,
                p.text = $text,
                p.page_number = $page_number
            MERGE (c)-[:HAS_PARAGRAPH]->(p)
            """
            tx.run(cypher,
                   case_id=case_meta.get("case_id"),
                   para_id=p["paragraph_id"],
                   para_number=p["paragraph_number"],
                   text=p["raw_text"],
                   page_number=p["page_number"])
            
            # 3. Create Reference Links (Paragraph -> StatuteSection or Case)
            # This requires 'statutes' and 'citations' to be populated in 'p' by the pipeline prior to calling this
            if "statutes" in p:
                for stat_ref in p["statutes"]:
                    # Assume format "Section <sec> <Act>"
                    # Simple parsing again or passed as struct?
                    # For MVP, let's assume raw string matching for creating relationships
                    # Ideally we resolve these to IDs first.
                    pass 
                    # logic to parse "Section 302 IPC" -> merge StatuteSection and create REFERS_TO
                    
            if "citations" in p:
                 for cite in p["citations"]:
                     # Merge Cited Case (stub)
                     # MERGE (target:Case {citation: $cite})
                     # MERGE (p)-[:CITES]->(target)
                     pass

    def create_references(self, para_id: str, references: Dict[str, List[str]]):
        """
        Connects a Paragraph to Statutes or other Cases based on detected references.
        """
        with self.driver.session(database=self.database) as session:
            # 1. Statutes
            for stat in references.get("statutes", []):
                # We need to parse "Section 302 IPC" into proper fields
                # This logic duplicates ReferenceDetector logic slightly, ideally passed structured.
                # Assuming ReferenceDetector output is consistent "Section X ActName"
                parts = stat.split(" ", 2)
                if len(parts) >= 3:
                     # parts[0] = Section, parts[1] = Number, parts[2] = Act
                     sec = parts[1]
                     act = parts[2]
                     
                     cypher = """
                     MATCH (p:Paragraph {para_id: $para_id})
                     MERGE (s:StatuteSection {code: $act, section: $sec})
                     MERGE (p)-[:REFERS_TO]->(s)
                     """
                     session.run(cypher, para_id=para_id, act=act, sec=sec)
            
            # 2. Citations
            for citation in references.get("citations", []):
                cypher = """
                MATCH (p:Paragraph {para_id: $para_id})
                MERGE (c:Case {citation: $citation})
                ON CREATE SET c.status = 'stub'
                MERGE (c)-[:CITES]->(c) 
                """
                # Wait, Paragraph cites Case? or Case cites Case?
                # User req: (Case)-[:CITES]->(Case) AND (Paragraph)-[:REFERS_TO]->(StatuteSection)
                # But typically atomic references come from the text (paragraph).
                # Logic: If Para P belongs to Case A, and P mentions Case B, then Case A cites Case B.
                # AND Para P cites Case B (more granular).
                # Let's do Para cites Case for granularity if the model supports, 
                # but User req said: (Case)-[:CITES]->(Case).
                # I will implement (Case)-[:CITES]->(Case) by finding the parent Case of the Para.
                
                cite_cypher = """
                MATCH (p:Paragraph {para_id: $para_id})<-[:HAS_PARAGRAPH]-(src:Case)
                MERGE (dest:Case {case_id: $citation}) 
                ON CREATE SET dest.status = 'stub'
                MERGE (src)-[:CITES]->(dest)
                """
                session.run(cite_cypher, para_id=para_id, citation=citation)

