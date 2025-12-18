"""
Populate Neo4j graph database from PDF documents.
"""
import os
import json
from pathlib import Path
from tqdm import tqdm
from PyPDF2 import PdfReader
from .neo4j_client import get_neo4j_client
from .entity_extraction import extract_entities_from_text


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF file."""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        print(f"⚠️ Error reading PDF {pdf_path}: {e}")
        return ""


def populate_graph_from_pdfs(data_path: str = "data"):
    """
    Populate Neo4j graph from PDF files in data directory.
    
    Args:
        data_path: Path to directory containing PDF files
    """
    neo4j_client = get_neo4j_client()
    if not neo4j_client:
        print("❌ Neo4j client not available. Cannot populate graph.")
        return
    
    print("Starting graph population from PDFs...")
    
    data_dir = Path(data_path)
    if not data_dir.exists():
        print(f"[ERROR] Data directory not found: {data_path}")
        return
    
    pdf_files = list(data_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"[WARNING] No PDF files found in {data_path}")
        return
    
    print(f"Found {len(pdf_files)} PDF files")
    
    added = 0
    skipped = 0
    
    for pdf_file in tqdm(pdf_files, desc="Processing PDFs"):
        try:
            # Extract text from PDF
            text = extract_text_from_pdf(str(pdf_file))
            
            if not text or len(text.strip()) < 100:
                print(f"[SKIP] Skipping {pdf_file.name} - text too short or empty.")
                skipped += 1
                continue
            
            file_name = pdf_file.name
            section_name = f"{file_name}_FullText"
            
            # Add document and section to Neo4j
            neo4j_client.add_document(file_name, text, section_name)
            
            # Extract entities and create relationships
            entities = extract_entities_from_text(text)
            for entity in entities[:20]:  # Limit to top 20 entities per document
                neo4j_client.add_entity_relationship(entity, section_name, "MENTIONED_IN")
            
            added += 1
            
        except Exception as e:
            print(f"[ERROR] Error processing {pdf_file.name}: {e}")
            skipped += 1
    
    print(f"\n[OK] Added {added} documents to Neo4j graph.")
    print(f"[INFO] Skipped {skipped} files.")
    print("[OK] Graph population complete!")


def populate_graph_from_json(json_folder: str = "data/processed_json"):
    """
    Populate Neo4j graph from processed JSON files.
    This matches the Graph_RAG project structure.
    
    Args:
        json_folder: Path to directory containing JSON files
    """
    neo4j_client = get_neo4j_client()
    if not neo4j_client:
        print("[ERROR] Neo4j client not available. Cannot populate graph.")
        return
    
    print("Starting graph population from JSON files...")
    
    json_dir = Path(json_folder)
    if not json_dir.exists():
        print(f"[ERROR] JSON directory not found: {json_folder}")
        return
    
    json_files = list(json_dir.glob("*.json"))
    if not json_files:
        print(f"[WARNING] No JSON files found in {json_folder}")
        return
    
    print(f"Found {len(json_files)} JSON files")
    
    added = 0
    skipped = 0
    
    for json_file in tqdm(json_files, desc="Processing JSON"):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            file_name = data.get("file_name", json_file.stem)
            text = data.get("Sections", {}).get("FullText", {}).get("text", "").strip()
            
            if not text or len(text) < 100:
                print(f"[SKIP] Skipping {file_name} - text too short or empty.")
                skipped += 1
                continue
            
            section_name = f"{file_name}_FullText"
            
            # Add document and section to Neo4j
            neo4j_client.add_document(file_name, text, section_name)
            
            # Extract entities and create relationships
            entities = extract_entities_from_text(text)
            for entity in entities[:20]:  # Limit to top 20 entities per document
                neo4j_client.add_entity_relationship(entity, section_name, "MENTIONED_IN")
            
            added += 1
            
        except Exception as e:
            print(f"[ERROR] Error processing {json_file.name}: {e}")
            skipped += 1
    
    print(f"\n[OK] Added {added} documents to Neo4j graph.")
    print(f"[INFO] Skipped {skipped} files.")
    print("[OK] Graph population complete!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--json":
        populate_graph_from_json()
    else:
        populate_graph_from_pdfs()

