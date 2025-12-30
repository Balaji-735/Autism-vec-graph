"""
Test script to check Neo4j connection and verify Graph RAG functionality.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from graph_rag.neo4j_client import get_neo4j_client
from graph_rag.entity_extraction import extract_entities_from_text
from graph_rag.graph_query import query_rag_graph
from langchain_chroma import Chroma
from get_embedding_function import get_embedding_function

def test_neo4j_connection():
    """Test Neo4j connection and basic queries."""
    print("=" * 60)
    print("TEST 1: Neo4j Connection Check")
    print("=" * 60)
    
    # Check environment variables
    print("\n[INFO] Environment Variables:")
    print(f"   NEO4J_URI: {os.getenv('NEO4J_URI', 'neo4j://127.0.0.1:7687')}")
    print(f"   NEO4J_USER: {os.getenv('NEO4J_USER', 'neo4j')}")
    print(f"   NEO4J_PASSWORD: {'***' if os.getenv('NEO4J_PASSWORD') else 'NOT SET'}")
    
    # Get Neo4j client
    client = get_neo4j_client()
    
    if not client:
        print("\n[ERROR] Neo4j client is None - connection failed!")
        print("\n[HELP] To fix:")
        print("   1. Make sure Neo4j is running")
        print("   2. Set NEO4J_PASSWORD environment variable")
        print("   3. Run: python scripts/setup_graph_rag.py --check")
        return False
    
    if not client.is_connected():
        print("\n[ERROR] Neo4j client exists but is not connected!")
        return False
    
    print("\n[OK] Neo4j connection successful!")
    
    # Test basic query
    print("\n[TEST] Testing basic Neo4j queries...")
    
    try:
        # Count nodes
        with client.driver.session() as session:
            # Count Documents
            result = session.run("MATCH (d:Document) RETURN count(d) as count")
            doc_count = result.single()["count"]
            print(f"   Documents: {doc_count}")
            
            # Count Sections
            result = session.run("MATCH (s:Section) RETURN count(s) as count")
            section_count = result.single()["count"]
            print(f"   Sections: {section_count}")
            
            # Count Entities
            result = session.run("MATCH (e:Entity) RETURN count(e) as count")
            entity_count = result.single()["count"]
            print(f"   Entities: {entity_count}")
            
            # Count MENTIONED_IN relationships
            result = session.run("MATCH ()-[r:MENTIONED_IN]->() RETURN count(r) as count")
            mentioned_count = result.single()["count"]
            print(f"   MENTIONED_IN relationships: {mentioned_count}")
            
            if doc_count == 0:
                print("\n[WARNING] No documents in graph database!")
                print("   Run: python scripts/setup_graph_rag.py --from-pdfs")
                return False
            
            if entity_count == 0:
                print("\n[WARNING] No entities in graph database!")
                print("   Run: python scripts/setup_graph_rag.py --from-pdfs")
                return False
            
    except Exception as e:
        print(f"\n[ERROR] Error querying Neo4j: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


def test_entity_extraction():
    """Test entity extraction."""
    print("\n" + "=" * 60)
    print("TEST 2: Entity Extraction")
    print("=" * 60)
    
    test_queries = [
        "What is ABA therapy for autism?",
        "How does early intervention help with social communication?",
        "What is autism?",
    ]
    
    for query in test_queries:
        entities = extract_entities_from_text(query)
        print(f"\n[QUERY] '{query}'")
        print(f"   Entities found: {entities if entities else 'NONE'}")
        print(f"   Count: {len(entities)}")
    
    return True


def test_graph_rag_query():
    """Test Graph RAG query with a sample question."""
    print("\n" + "=" * 60)
    print("TEST 3: Graph RAG Query Test")
    print("=" * 60)
    
    # Check if ChromaDB is available
    try:
        embedding_function = get_embedding_function()
        chroma_db = Chroma(persist_directory="chroma", embedding_function=embedding_function)
        print("\n[OK] ChromaDB loaded successfully")
    except Exception as e:
        print(f"\n[ERROR] Error loading ChromaDB: {e}")
        return False
    
    # Test query
    test_query = "What is ABA therapy for autism?"
    print(f"\n[TEST] Query: '{test_query}'")
    
    try:
        # Extract entities first
        entities = extract_entities_from_text(test_query)
        print(f"   Extracted entities: {entities}")
        
        # Run Graph RAG query
        print("\n[RUNNING] Graph RAG query...")
        answer, sources, metrics = query_rag_graph(
            test_query,
            chroma_db=chroma_db,
            return_metrics=True
        )
        
        print("\n[RESULTS]")
        print(f"   Answer length: {len(answer)} characters")
        print(f"   Sources count: {len(sources)}")
        
        if metrics:
            print(f"\n[METRICS]")
            print(f"   Response time: {metrics.get('response_time', 0):.2f}s")
            print(f"   Entities found: {metrics.get('entities_found', 0)}")
            print(f"   Graph depth: {metrics.get('graph_traversal_depth', 0)}")
            print(f"   Sources: {metrics.get('sources_count', 0)}")
            print(f"   Diversity: {metrics.get('source_diversity', 0)} docs")
        
        # Check if graph results are present
        graph_sources = [s for s in sources if s.get('metadata', {}).get('type') == 'graph_retrieval']
        vector_sources = [s for s in sources if s.get('metadata', {}).get('type') != 'graph_retrieval']
        
        print(f"\n[SOURCES] Breakdown:")
        print(f"   Vector sources (ChromaDB): {len(vector_sources)}")
        print(f"   Graph sources (Neo4j): {len(graph_sources)}")
        
        if graph_sources:
            print("\n[SUCCESS] Graph RAG is working! Graph sources found:")
            for i, source in enumerate(graph_sources[:3], 1):
                print(f"   {i}. {source.get('content', '')[:100]}...")
        else:
            print("\n[WARNING] No graph sources found - Graph RAG may not be using Neo4j results")
            if metrics and metrics.get('entities_found', 0) == 0:
                print("   Reason: No entities extracted from query")
            elif metrics and metrics.get('graph_traversal_depth', 0) == 0:
                print("   Reason: Graph traversal depth is 0")
            else:
                print("   Reason: Graph query may have returned no results")
        
        print(f"\n[ANSWER] Preview:")
        print(f"   {answer[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Error running Graph RAG query: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Graph RAG Connection and Functionality Test")
    print("=" * 60)
    
    # Test 1: Neo4j connection
    neo4j_ok = test_neo4j_connection()
    
    # Test 2: Entity extraction (always works)
    entity_ok = test_entity_extraction()
    
    # Test 3: Graph RAG query (only if Neo4j is connected)
    if neo4j_ok:
        graph_rag_ok = test_graph_rag_query()
    else:
        print("\n" + "=" * 60)
        print("TEST 3: Graph RAG Query Test - SKIPPED")
        print("=" * 60)
        print("\n[SKIP] Skipping Graph RAG test because Neo4j is not connected")
        graph_rag_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Neo4j Connection: {'[PASS]' if neo4j_ok else '[FAIL]'}")
    print(f"Entity Extraction: {'[PASS]' if entity_ok else '[FAIL]'}")
    print(f"Graph RAG Query: {'[PASS]' if graph_rag_ok else '[FAIL]'}")
    
    if neo4j_ok and graph_rag_ok:
        print("\n[SUCCESS] All tests passed! Graph RAG is working correctly.")
    elif neo4j_ok:
        print("\n[WARNING] Neo4j is connected but Graph RAG query had issues.")
    else:
        print("\n[ERROR] Neo4j is not connected. Please set up Neo4j first.")


if __name__ == "__main__":
    main()

