"""
Unified setup script for Graph RAG data pipeline.
"""
import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path to import graph_rag module
sys.path.insert(0, str(Path(__file__).parent.parent))

from graph_rag.populate_graph import populate_graph_from_pdfs, populate_graph_from_json
from graph_rag.neo4j_client import get_neo4j_client


def check_neo4j_connection():
    """Check if Neo4j is available."""
    print("Checking Neo4j connection...")
    client = get_neo4j_client()
    if client and client.is_connected():
        print("[OK] Neo4j connection successful!")
        return True
    else:
        print("[ERROR] Neo4j connection failed!")
        print("Make sure Neo4j is running and set these environment variables:")
        print("   - NEO4J_URI (default: neo4j://127.0.0.1:7687)")
        print("   - NEO4J_USER (default: neo4j)")
        print("   - NEO4J_PASSWORD (required)")
        return False


def main():
    parser = argparse.ArgumentParser(description="Setup Graph RAG data pipeline")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check Neo4j connection only"
    )
    parser.add_argument(
        "--from-pdfs",
        action="store_true",
        help="Populate graph from PDF files in data/ directory"
    )
    parser.add_argument(
        "--from-json",
        action="store_true",
        help="Populate graph from JSON files in data/processed_json/ directory"
    )
    parser.add_argument(
        "--data-path",
        type=str,
        default="data",
        help="Path to data directory (default: data)"
    )
    parser.add_argument(
        "--json-path",
        type=str,
        default="data/processed_json",
        help="Path to JSON directory (default: data/processed_json)"
    )
    
    args = parser.parse_args()
    
    if args.check:
        check_neo4j_connection()
        return
    
    if not args.from_pdfs and not args.from_json:
        print("[ERROR] Please specify --from-pdfs or --from-json")
        parser.print_help()
        return
    
    if not check_neo4j_connection():
        return
    
    if args.from_pdfs:
        print(f"\nPopulating graph from PDFs in {args.data_path}...")
        populate_graph_from_pdfs(args.data_path)
    
    if args.from_json:
        print(f"\nPopulating graph from JSON files in {args.json_path}...")
        populate_graph_from_json(args.json_path)
    
    print("\n[OK] Setup complete!")


if __name__ == "__main__":
    main()

