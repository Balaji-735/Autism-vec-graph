"""
Graph RAG query function that combines Neo4j and ChromaDB retrieval.
"""
import os
from typing import List, Dict, Optional, Tuple
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM
from langchain_chroma import Chroma
import chromadb
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from .neo4j_client import get_neo4j_client
from .entity_extraction import extract_entities_from_text


PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""


def get_chroma_collection(collection_name: str = "autism_papers"):
    """Get ChromaDB collection for vector retrieval."""
    try:
        chroma_client = chromadb.PersistentClient(path="chroma")
        collection = chroma_client.get_or_create_collection(collection_name)
        return collection
    except Exception as e:
        print(f"⚠️ Error accessing ChromaDB collection: {e}")
        return None


def query_rag_graph(
    query_text: str,
    chroma_db: Optional[Chroma] = None,
    model: Optional[OllamaLLM] = None,
    return_metrics: bool = False
) -> Tuple[str, List[Dict], Optional[Dict]]:
    """
    Query using hybrid Graph RAG (Neo4j + ChromaDB).
    
    Args:
        query_text: User's question
        chroma_db: ChromaDB instance (optional, will create if needed)
        model: LLM model (optional, will create if needed)
        return_metrics: Whether to return performance metrics
        
    Returns:
        Tuple of (answer, sources, metrics)
    """
    import time
    import psutil
    
    start_time = time.time()
    process = psutil.Process()
    memory_before = process.memory_info().rss / 1024 / 1024
    cpu_before = process.cpu_percent(interval=0.1)
    
    context_texts = []
    sources = []
    unique_docs = set()
    total_score = 0
    entities_found = []
    graph_depth = 0
    
    # Extract entities early (before Neo4j check) to always track them
    try:
        entities_found = extract_entities_from_text(query_text)
        graph_depth = 2 if entities_found else 0
        if entities_found:
            print(f"[DEBUG] Extracted entities: {entities_found}")
    except Exception as e:
        print(f"⚠️ Error extracting entities: {e}")
        entities_found = []
        graph_depth = 0
    
    # 1. Vector retrieval from ChromaDB
    try:
        if chroma_db:
            # Use LangChain Chroma interface
            results = chroma_db.similarity_search_with_score(query_text, k=3)
            for doc, score in results:
                context_texts.append(doc.page_content)
                source_path = doc.metadata.get("source", "")
                pdf_url = None
                filename = None
                if source_path:
                    from urllib.parse import quote
                    pdf_url = f"/api/pdf?file={quote(source_path)}"
                    filename = os.path.basename(source_path) if os.path.exists(source_path) else source_path.split("/")[-1] if "/" in source_path else source_path.split("\\")[-1]
                
                if filename:
                    unique_docs.add(filename)
                total_score += float(score)
                sources.append({
                    "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                    "score": float(score),
                    "metadata": doc.metadata,
                    "pdf_url": pdf_url,
                    "filename": filename
                })
        else:
            # Fallback to direct ChromaDB client
            collection = get_chroma_collection()
            if collection:
                results = collection.query(query_texts=[query_text], n_results=3)
                for i, doc in enumerate(results.get("documents", [[]])[0]):
                    if doc:
                        context_texts.append(doc)
                        sources.append({
                            "content": doc[:200] + "..." if len(doc) > 200 else doc,
                            "score": 0.0,  # ChromaDB client doesn't return scores directly
                            "metadata": results.get("metadatas", [[]])[0][i] if results.get("metadatas") else {},
                            "pdf_url": None,
                            "filename": None
                        })
    except Exception as e:
        print(f"⚠️ Error querying ChromaDB: {e}")
    
    # 2. Graph retrieval from Neo4j
    neo4j_client = get_neo4j_client()
    if neo4j_client:
        try:
            # Use entities already extracted above
            if entities_found:
                print(f"[DEBUG] Querying graph with entities: {entities_found}")
                graph_texts = neo4j_client.query_entities(entities_found, depth=2)
                print(f"[DEBUG] Graph query returned {len(graph_texts)} results")
            else:
                # Fallback to text search if no entities found
                print(f"[DEBUG] No entities found, using text search fallback")
                graph_texts = neo4j_client.query_graph(query_text, limit=2)
                print(f"[DEBUG] Graph text search returned {len(graph_texts)} results")
            
            # Add graph results to context
            for graph_text in graph_texts:
                if graph_text and graph_text not in context_texts:
                    context_texts.append(graph_text)
                    sources.append({
                        "content": graph_text[:200] + "..." if len(graph_text) > 200 else graph_text,
                        "score": 0.0,  # Graph results don't have similarity scores
                        "metadata": {"source": "neo4j_graph", "type": "graph_retrieval"},
                        "pdf_url": None,
                        "filename": "Graph Database"
                    })
        except Exception as e:
            print(f"⚠️ Error querying Neo4j: {e}")
            import traceback
            traceback.print_exc()
    
    # 3. Combine contexts
    if not context_texts:
        return "I couldn't find relevant information to answer your question.", sources
    
    combined_context = "\n\n---\n\n".join(context_texts[:5])  # Limit to top 5
    
    # 4. Generate answer using LLM
    if not model:
        model_name = os.getenv("MODEL_NAME", "mistral")
        model = OllamaLLM(model=model_name)
    
    prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    prompt = prompt_template.format(context=combined_context, question=query_text)
    
    try:
        response_text = model.invoke(prompt)
    except Exception as e:
        response_text = f"Error generating response: {str(e)}"
    
    response_time = time.time() - start_time
    memory_after = process.memory_info().rss / 1024 / 1024
    # Use a longer interval for more accurate CPU measurement
    cpu_after = process.cpu_percent(interval=0.2) if response_time > 0.2 else process.cpu_percent(interval=0.1)
    
    # Calculate metrics
    metrics = None
    if return_metrics:
        estimated_tokens = len(response_text) / 4
        tokens_per_second = estimated_tokens / response_time if response_time > 0 else 0
        avg_score = total_score / len(sources) if sources else 0
        
        # Calculate memory delta (can be negative if memory was freed)
        memory_delta = memory_after - memory_before
        
        # Calculate CPU usage (handle case where both are 0)
        cpu_usage = (cpu_before + cpu_after) / 2
        if cpu_usage < 0:
            cpu_usage = 0.0
        
        metrics = {
            "response_time": response_time,
            "memory_usage_mb": round(memory_delta, 1),  # Round to 1 decimal place
            "cpu_usage_percent": round(cpu_usage, 1),  # Round to 1 decimal place
            "tokens_per_second": round(tokens_per_second, 2),
            "sources_count": len(sources),
            "source_diversity": len(unique_docs),
            "average_relevance_score": round(avg_score, 4),
            "answer_length": len(response_text),
            "entities_found": len(entities_found),
            "graph_traversal_depth": graph_depth,
        }
        return response_text, sources, metrics
    
    return response_text, sources, None

