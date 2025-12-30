"""
AUTGRAG: Graph-enhanced RAG (Neo4j + ChromaDB).
"""
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from graph_rag.graph_query import query_rag_graph
from langchain_chroma import Chroma
from langchain_ollama import OllamaLLM
from get_embedding_function import get_embedding_function

class AUTGRAG:
    def __init__(self, chroma_path: str = "chroma", model_name: str = None):
        self.chroma_path = chroma_path
        self.model_name = model_name or os.getenv("MODEL_NAME", "mistral")
        self.embedding_function = get_embedding_function()
        self.db = Chroma(persist_directory=chroma_path, embedding_function=self.embedding_function)
        self.model = OllamaLLM(model=self.model_name)
    
    def query(self, question: str, return_metrics: bool = False):
        """Query using Graph RAG."""
        answer, sources, metrics = query_rag_graph(
            question, 
            chroma_db=self.db, 
            model=self.model, 
            return_metrics=return_metrics
        )
        return answer, sources, metrics
    
    def retrieve_only(self, question: str, k: int = 10):
        """Retrieve documents only (vector + graph, no LLM)."""
        from graph_rag.neo4j_client import get_neo4j_client
        from graph_rag.entity_extraction import extract_entities_from_text
        
        retrieved_docs = []
        
        # Vector retrieval
        vector_results = self.db.similarity_search_with_score(question, k=k)
        for doc, score in vector_results:
            retrieved_docs.append({
                "doc_id": doc.metadata.get("source", ""),
                "content": doc.page_content,
                "score": float(score),
                "metadata": doc.metadata,
                "source_type": "vector",
            })
        
        # Graph retrieval
        neo4j_client = get_neo4j_client()
        if neo4j_client:
            entities = extract_entities_from_text(question)
            if entities:
                graph_texts = neo4j_client.query_entities(entities, depth=2)
            else:
                graph_texts = neo4j_client.query_graph(question, limit=2)
            
            for graph_text in graph_texts:
                retrieved_docs.append({
                    "doc_id": "graph_result",
                    "content": graph_text,
                    "score": 0.0,
                    "metadata": {"source": "neo4j_graph"},
                    "source_type": "graph",
                })
        
        return retrieved_docs[:k]  # Return top k

