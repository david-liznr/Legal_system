
import os
import json
import csv
import sys
from typing import List, Dict, Any
from dotenv import load_dotenv

# Add project root to sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

# Load environment variables - search in multiple parents to find the correct .env
load_dotenv(os.path.join(project_root, ".env"))
load_dotenv(os.path.join(project_root, "..", ".env"))

try:
    from neo4j import GraphDatabase
except ImportError:
    print("Error: neo4j driver not installed. Please run 'pip install neo4j'.")
    sys.exit(1)

# Configure paths
CSV_PATH = r"e:\work\Legal_data\bns_sections.csv"
STAGING_JSON = os.path.join(current_dir, "data", "phase3_graph_staging.json")

class Neo4jPopulator:
    def __init__(self):
        # Prefer values from settings (app.core.config) if available
        try:
            from app.core.config import settings
            self.uri = settings.NEO4J_URI
            self.user = settings.NEO4J_USER
            self.password = settings.NEO4J_PASSWORD
            self.database = settings.NEO4J_DATABASE
            print("Using credentials from app.core.config")
        except Exception:
            self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
            self.user = os.getenv("NEO4J_USER", "neo4j")
            self.password = os.getenv("NEO4J_PASSWORD", "password")
            self.database = os.getenv("NEO4J_DATABASE", "neo4j")
            print("Using credentials from environment (os.getenv)")
        
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            print(f"Connected to Neo4j at {self.uri}")
        except Exception as e:
            print(f"Failed to connect to Neo4j: {e}")
            sys.exit(1)

    def close(self):
        self.driver.close()

    def load_staging_data(self) -> Dict[str, Any]:
        if not os.path.exists(STAGING_JSON):
            print(f"Error: Staging file not found at {STAGING_JSON}")
            return {}
        with open(STAGING_JSON, 'r', encoding='utf-8') as f:
            return json.load(f)

    def load_full_text(self) -> Dict[str, str]:
        """Loads full descriptions from CSV mapped by section number."""
        text_map = {}
        with open(CSV_PATH, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                text_map[row['Section']] = row['Description']
        return text_map

    def populate(self):
        staging_data = self.load_staging_data()
        if not staging_data: return

        full_text_map = self.load_full_text()
        
        nodes = staging_data.get("nodes", [])
        edges = staging_data.get("edges", [])

        with self.driver.session(database=self.database) as session:
            # 1. Clear existing BNS data (optional - use with caution)
            # print("Cleaning existing BNS data from Neo4j...")
            # session.run("MATCH (n) WHERE n.act = 'BNS' DETACH DELETE n")

            # 2. Create Nodes
            print(f"Creating {len(nodes)} nodes in Neo4j...")
            for node in nodes:
                node_id = node['id']
                node_type = node['type']
                props = node['properties']
                
                # Enrich Section nodes with full text from CSV
                if node_type == "Section" and props['number'] in full_text_map:
                    props['full_text'] = full_text_map[props['number']]
                    # Remove preview property
                    if 'full_text_preview' in props: del props['full_text_preview']
                
                # Build Cypher query
                # Using MERGE to avoid duplicates
                query = f"MERGE (n:`{node_type}` {{id: $id}}) SET n += $props"
                session.run(query, id=node_id, props=props)

            # 3. Create Constraints (optional but recommended)
            # session.run("CREATE CONSTRAINT section_id IF NOT EXISTS FOR (s:Section) REQUIRE s.id IS UNIQUE")

            # 4. Create Edges (Relationships)
            print(f"Creating {len(edges)} relationships in Neo4j...")
            for edge in edges:
                from_id = edge['from']
                to_id = edge['to']
                edge_type = edge['type']
                
                # Cypher query for relationship
                query = f"""
                MATCH (a {{id: $from_id}})
                MATCH (b {{id: $to_id}})
                MERGE (a)-[r:`{edge_type}`]->(b)
                """
                session.run(query, from_id=from_id, to_id=to_id)

        print("✅ Neo4j population complete!")

if __name__ == "__main__":
    populator = Neo4jPopulator()
    try:
        print("Starting Neo4j population process...")
        populator.populate()
    finally:
        populator.close()
