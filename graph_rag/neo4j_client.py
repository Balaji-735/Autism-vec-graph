"""
Neo4j client for graph database operations.
"""
import os
from typing import Optional, List, Dict, Any
from neo4j import GraphDatabase, Driver
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Neo4jClient:
    """Client for interacting with Neo4j graph database."""
    
    def __init__(self, uri: str, user: str, password: str):
        """Initialize Neo4j driver."""
        self.uri = uri
        self.user = user
        self.password = password
        self.driver: Optional[Driver] = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Neo4j."""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # Verify connection
            with self.driver.session() as session:
                session.run("RETURN 1")
        except Exception as e:
            print(f"[WARNING] Failed to connect to Neo4j: {e}")
            print("[INFO] Make sure Neo4j is running and credentials are correct.")
            self.driver = None
    
    def close(self):
        """Close the Neo4j driver connection."""
        if self.driver:
            self.driver.close()
    
    def is_connected(self) -> bool:
        """Check if connected to Neo4j."""
        if not self.driver:
            return False
        try:
            with self.driver.session() as session:
                session.run("RETURN 1")
            return True
        except:
            return False
    
    def create_constraints(self):
        """Create unique constraints for nodes."""
        if not self.driver:
            return
        
        with self.driver.session() as session:
            # Constraint for Document nodes
            session.run("""
                CREATE CONSTRAINT IF NOT EXISTS
                FOR (d:Document) REQUIRE d.file_name IS UNIQUE
            """)
            # Constraint for Section nodes
            session.run("""
                CREATE CONSTRAINT IF NOT EXISTS
                FOR (s:Section) REQUIRE s.name IS UNIQUE
            """)
            # Constraint for Entity nodes
            session.run("""
                CREATE CONSTRAINT IF NOT EXISTS
                FOR (e:Entity) REQUIRE e.name IS UNIQUE
            """)
    
    def query_graph(self, query_text: str, limit: int = 5) -> List[str]:
        """
        Query Neo4j graph for relevant sections based on text search.
        
        Args:
            query_text: Search query text
            limit: Maximum number of results
            
        Returns:
            List of text content from matching sections
        """
        if not self.driver:
            return []
        
        try:
            with self.driver.session() as session:
                # Simple text search in sections
                records = session.run("""
                    MATCH (s:Section)
                    WHERE toLower(s.text) CONTAINS toLower($query)
                    RETURN s.text, s.name
                    LIMIT $limit
                """, query=query_text, limit=limit)
                
                results = []
                for record in records:
                    text = record.get("s.text", "")
                    if text:
                        results.append(text)
                return results
        except Exception as e:
            print(f"⚠️ Error querying Neo4j: {e}")
            return []
    
    def query_entities(self, entity_names: List[str], depth: int = 2) -> List[str]:
        """
        Query graph for entities and their related content.
        
        Args:
            entity_names: List of entity names to search for
            depth: Graph traversal depth
            
        Returns:
            List of text content from related sections
        """
        if not self.driver or not entity_names:
            return []
        
        try:
            with self.driver.session() as session:
                # Find entities and traverse relationships
                query = """
                    MATCH path = (e:Entity)-[*1..%d]-(s:Section)
                    WHERE toLower(e.name) IN $entity_names
                    RETURN DISTINCT s.text
                    LIMIT 10
                """ % depth
                
                records = session.run(query, entity_names=[e.lower() for e in entity_names])
                
                results = []
                for record in records:
                    text = record.get("s.text", "")
                    if text:
                        results.append(text)
                return results
        except Exception as e:
            print(f"⚠️ Error querying entities in Neo4j: {e}")
            return []
    
    def add_document(self, file_name: str, text: str, section_name: Optional[str] = None):
        """
        Add a document and its sections to Neo4j.
        
        Args:
            file_name: Name of the document file
            text: Full text content
            section_name: Optional section name (defaults to file_name_FullText)
        """
        if not self.driver or not text:
            return
        
        if not section_name:
            section_name = f"{file_name}_FullText"
        
        try:
            with self.driver.session() as session:
                session.run("""
                    MERGE (d:Document {file_name: $file_name})
                    MERGE (s:Section {name: $section_name})
                    SET s.text = $text
                    MERGE (d)-[:HAS_SECTION]->(s)
                """, file_name=file_name, section_name=section_name, text=text)
        except Exception as e:
            print(f"⚠️ Error adding document to Neo4j: {e}")
    
    def add_entity_relationship(self, entity_name: str, section_name: str, relation_type: str = "MENTIONED_IN"):
        """
        Create relationship between entity and section.
        
        Args:
            entity_name: Name of the entity
            section_name: Name of the section
            relation_type: Type of relationship
        """
        if not self.driver:
            return
        
        try:
            with self.driver.session() as session:
                session.run("""
                    MERGE (e:Entity {name: $entity_name})
                    MERGE (s:Section {name: $section_name})
                    MERGE (e)-[:%s]->(s)
                """ % relation_type, entity_name=entity_name, section_name=section_name)
        except Exception as e:
            print(f"⚠️ Error adding entity relationship: {e}")


# Global Neo4j client instance
_neo4j_client: Optional[Neo4jClient] = None


def get_neo4j_client() -> Optional[Neo4jClient]:
    """Get or create Neo4j client singleton."""
    global _neo4j_client
    
    if _neo4j_client is None:
        uri = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "")
        
        if not password:
            print("[WARNING] NEO4J_PASSWORD not set. Graph RAG will not be available.")
            return None
        
        _neo4j_client = Neo4jClient(uri, user, password)
        if _neo4j_client.is_connected():
            _neo4j_client.create_constraints()
            print("[OK] Neo4j client initialized successfully.")
        else:
            print("[WARNING] Neo4j connection failed. Graph RAG will not be available.")
    
    return _neo4j_client if _neo4j_client and _neo4j_client.is_connected() else None

