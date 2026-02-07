
import os
import json
from .config import DATA_DIR

# Placeholder for Neo4j driver
# from neo4j import GraphDatabase

INPUT_FILE = os.path.join(DATA_DIR, "phase1_output.json") # Using structured data from Phase 1

class GraphBuilder:
    def __init__(self, uri, user, password):
        self.uri = uri
        self.user = user
        self.password = password
        # self.driver = GraphDatabase.driver(uri, auth=(user, password))
        print(f"Initialized GraphBuilder for {uri}")

    def close(self):
        # self.driver.close()
        print("Closed GraphBuilder connection")

    def create_constraints(self):
        query = """
        CREATE CONSTRAINT IF NOT EXISTS FOR (s:Section) REQUIRE s.id IS UNIQUE;
        CREATE CONSTRAINT IF NOT EXISTS FOR (a:Act) REQUIRE a.name IS UNIQUE;
        """
        print(f"Executing Cypher: {query.strip()}")
        # with self.driver.session() as session:
        #     session.run(query)

    def populate_graph(self, data):
        print(f"Populating graph with {len(data)} items...")
        
        for item in data:
            # 1. Create Act Node
            act_name = item['metadata']['act']
            self._create_act(act_name)
            
            # 2. Create Section Node
            section_id = item['id']
            self._create_section(section_id, item['metadata'])
            
            # 3. Link Act -> Section
            self._create_relationship("Act", "name", act_name, "Section", "id", section_id, "CONTAINS")
            
            # 4. Handle Citations (Edges)
            for citation in item.get('citations', []):
                # Mock logic: Assuming citation matches some Section ID logic
                # In real app, resolve citation text to ID
                target_id = f"{act_name.replace(' ', '_')}_Sec_{citation.split()[-1]}"
                self._create_relationship("Section", "id", section_id, "Section", "id", target_id, "CITES")

    def _create_act(self, name):
        query = "MERGE (a:Act {name: $name})"
        # print(f"Creating Act: {name}")
        # session.run(query, name=name)

    def _create_section(self, section_id, metadata):
        query = """
        MERGE (s:Section {id: $id})
        SET s.number = $number, s.title = $title, s.text = $text
        """
        # print(f"Creating Section: {section_id}")
        # session.run(query, ...)

    def _create_relationship(self, label1, key1, val1, label2, key2, val2, rel_type):
        query = f"""
        MATCH (a:{label1} {{{key1}: $val1}})
        MATCH (b:{label2} {{{key2}: $val2}})
        MERGE (a)-[:{rel_type}]->(b)
        """
        # print(f"Creating Relationship: ({val1}) -[{rel_type}]-> ({val2})")

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: Phase 1 output not found at {INPUT_FILE}")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # connection = GraphBuilder("bolt://localhost:7687", "neo4j", "password")
    connection = GraphBuilder("mock_uri", "mock_user", "mock_pass")
    
    connection.create_constraints()
    connection.populate_graph(data)
    
    connection.close()

if __name__ == "__main__":
    main()
