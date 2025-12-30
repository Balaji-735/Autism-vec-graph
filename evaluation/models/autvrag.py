"""
AUTVRAG: Vector RAG only (ChromaDB).
"""
from langchain_chroma import Chroma
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path to import get_embedding_function
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from get_embedding_function import get_embedding_function

PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""

class AUTVRAG:
    def __init__(self, chroma_path: str = "chroma", model_name: str = None):
        self.chroma_path = chroma_path
        self.model_name = model_name or os.getenv("MODEL_NAME", "mistral")
        self.embedding_function = get_embedding_function()
        self.db = Chroma(persist_directory=chroma_path, embedding_function=self.embedding_function)
        self.model = OllamaLLM(model=self.model_name)
    
    def query(self, question: str, k: int = 5, return_metrics: bool = False):
        """Query using vector RAG only."""
        import time
        start_time = time.time()
        
        # Vector retrieval
        results = self.db.similarity_search_with_score(question, k=k)
        
        # Extract sources
        sources = []
        for doc, score in results:
            sources.append({
                "content": doc.page_content[:200] + "...",
                "score": float(score),
                "metadata": doc.metadata,
                "doc_id": doc.metadata.get("source", ""),
            })
        
        context_text = "\n\n---\n\n".join([doc.page_content for doc, _ in results])
        prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
        prompt = prompt_template.format(context=context_text, question=question)
        
        answer = self.model.invoke(prompt)
        
        metrics = None
        if return_metrics:
            metrics = {
                "response_time": time.time() - start_time,
                "sources_count": len(sources),
            }
        
        return answer, sources, metrics
    
    def retrieve_only(self, question: str, k: int = 10):
        """Retrieve documents only (no LLM generation)."""
        results = self.db.similarity_search_with_score(question, k=k)
        retrieved_docs = []
        for doc, score in results:
            retrieved_docs.append({
                "doc_id": doc.metadata.get("source", ""),
                "content": doc.page_content,
                "score": float(score),
                "metadata": doc.metadata,
            })
        return retrieved_docs

