from dotenv import load_dotenv
load_dotenv()  # Add this at the top, before other imports
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM
from get_embedding_function import get_embedding_function
from typing import Optional, List
import os
import time
from urllib.parse import quote

# Graph RAG imports
try:
    from graph_rag.graph_query import query_rag_graph
    from graph_rag.neo4j_client import get_neo4j_client
    GRAPH_RAG_AVAILABLE = True
except ImportError:
    GRAPH_RAG_AVAILABLE = False
    print("⚠️ Graph RAG module not available. Install neo4j package to enable.")

app = FastAPI(title="Autism Chatbot API", version="1.0.0")

# CORS middleware
# For local development, allow all origins so the frontend can run on any port (3000, 3001, 3003, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

CHROMA_PATH = "chroma"
DATA_PATH = "data"

# Model name (can be overridden via environment variable)
MODEL_NAME = os.getenv("MODEL_NAME", "mistral")

PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""

# Initialize DB and model (singleton / cached pattern)
_embedding_function = None
_db = None
_model: Optional[OllamaLLM] = None


def get_db():
    global _db, _embedding_function
    if _db is None:
        _embedding_function = get_embedding_function()
        _db = Chroma(persist_directory=CHROMA_PATH, embedding_function=_embedding_function)
    return _db


def get_model():
    """Get (and cache) the Ollama model."""
    global _model
    if _model is None:
        _model = OllamaLLM(model=MODEL_NAME)
    return _model


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[dict] = []
    metrics: Optional[dict] = None  # Performance metrics for this query


class BenchmarkRequest(BaseModel):
    question: Optional[str] = None
    test_queries: Optional[List[str]] = None


def query_rag(query_text: str, db, model, return_metrics: bool = False):
    """Query the RAG system and return response with sources."""
    import time
    import psutil
    
    start_time = time.time()
    process = psutil.Process()
    memory_before = process.memory_info().rss / 1024 / 1024
    cpu_before = process.cpu_percent(interval=0.1)
    
    # Search the DB.
    results = db.similarity_search_with_score(query_text, k=5)

    # Extract sources
    sources = []
    unique_docs = set()
    total_score = 0
    for doc, score in results:
        source_path = doc.metadata.get("source", "")
        # Create URL for PDF file
        pdf_url = None
        filename = None
        if source_path:
            # Use the source path as-is (it should be relative to project root or absolute)
            # URL encode the path for safety
            pdf_url = f"/api/pdf?file={quote(source_path)}"
            filename = os.path.basename(source_path)
            unique_docs.add(filename)
        
        source_info = {
            "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
            "score": float(score),
            "metadata": doc.metadata,
            "pdf_url": pdf_url,  # Will be None if source_path is empty
            "filename": filename
        }
        sources.append(source_info)
        total_score += float(score)

    context_text = "\n\n---\n\n".join([doc.page_content for doc, _score in results])
    prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    prompt = prompt_template.format(context=context_text, question=query_text)

    response_text = model.invoke(prompt)
    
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
        }
    
    return response_text, sources, metrics


@app.get("/")
def root():
    return {"message": "Autism Chatbot API", "status": "running"}


@app.get("/health")
def health_check():
    """Health check endpoint - simple response for local development."""
    return {
        "status": "healthy",
        "service": "autism-chatbot-backend",
    }


@app.get("/api/pdf")
async def serve_pdf(file: str):
    """Serve PDF files from the data directory."""
    if not file:
        raise HTTPException(status_code=400, detail="File parameter is required")
    
    # Decode URL-encoded path
    from urllib.parse import unquote
    file_path_input = unquote(file)
    
    # Get absolute paths for security checks
    project_root = os.path.abspath(os.path.dirname(__file__))
    data_path = os.path.abspath(os.path.join(project_root, DATA_PATH))
    
    # Normalize path separators (handle both Windows and Unix)
    file_path_input = file_path_input.replace("\\", os.sep).replace("/", os.sep)
    
    # Handle the file path
    if os.path.isabs(file_path_input):
        # If absolute path provided, normalize it
        file_path = os.path.normpath(file_path_input)
    else:
        # If relative path, resolve relative to project root first
        file_path = os.path.normpath(os.path.join(project_root, file_path_input))
        
        # If file doesn't exist, try with just the filename in data directory
        if not os.path.exists(file_path):
            filename = os.path.basename(file_path_input)
            file_path = os.path.normpath(os.path.join(data_path, filename))
    
    # Convert to absolute path for security check
    file_path = os.path.abspath(file_path)
    data_path_abs = os.path.abspath(data_path)
    
    # Security check: ensure file is within data directory
    try:
        # Check that the file path is within the data directory
        common_path = os.path.commonpath([file_path, data_path_abs])
        if common_path != data_path_abs:
            raise HTTPException(status_code=403, detail="Access denied: file must be in data directory")
    except (ValueError, OSError) as e:
        # Paths don't share a common path or other error
        raise HTTPException(status_code=403, detail="Access denied: invalid path")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"PDF file not found: {os.path.basename(file_path)}")
    
    if not file_path.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=os.path.basename(file_path),
        headers={"Content-Disposition": f'inline; filename="{os.path.basename(file_path)}"'}
    )


@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """Query the RAG system with a question."""
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        db = get_db()
        model = get_model()
        answer, sources, metrics = query_rag(request.question.strip(), db, model, return_metrics=True)
        return QueryResponse(answer=answer, sources=sources, metrics=metrics)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.post("/api/query/graph", response_model=QueryResponse)
async def query_graph(request: QueryRequest):
    """Query using Graph RAG (Neo4j + ChromaDB hybrid)."""
    if not GRAPH_RAG_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="Graph RAG is not available. Make sure Neo4j is installed and configured."
        )
    
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        db = get_db()
        model = get_model()
        answer, sources, metrics = query_rag_graph(request.question.strip(), chroma_db=db, model=model, return_metrics=True)
        return QueryResponse(answer=answer, sources=sources, metrics=metrics)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing Graph RAG query: {str(e)}")


@app.post("/api/benchmark/vector_rag")
async def benchmark_vector_rag(request: BenchmarkRequest):
    """Run benchmark on Vector RAG (baseline)."""
    try:
        question = (request.question or 
                   (request.test_queries[0] if request.test_queries else "What is autism?")).strip()
        if not question:
            raise HTTPException(status_code=400, detail="Question for benchmark cannot be empty")

        db = get_db()
        model = get_model()
        
        # Measure performance
        start_time = time.time()
        answer, sources = query_rag(question, db, model)
        response_time = time.time() - start_time
        
        # Calculate metrics
        import psutil
        process = psutil.Process()
        memory_mb = process.memory_info().rss / 1024 / 1024
        cpu_percent = process.cpu_percent(interval=0.1)
        
        # Estimate tokens (rough: ~4 chars per token)
        estimated_tokens = len(answer) / 4
        tokens_per_second = estimated_tokens / response_time if response_time > 0 else 0
        
        return {
            "technique": "vector_rag",
            "model_name": MODEL_NAME,
            "metrics": {
                "response_time": response_time,
                "memory_usage_mb": memory_mb,
                "cpu_usage_percent": cpu_percent,
                "tokens_per_second": tokens_per_second,
                "model_size_mb": None,  # Would need to query Ollama
                "latency_p50": response_time * 1000,  # Convert to ms
                "latency_p95": None,
                "latency_p99": None,
            },
            "answer": answer,
            "sources_count": len(sources)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running vector RAG benchmark: {str(e)}")


@app.post("/api/benchmark/graph_rag")
async def benchmark_graph_rag(request: BenchmarkRequest):
    """Run benchmark on Graph RAG (optimized)."""
    if not GRAPH_RAG_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="Graph RAG is not available. Make sure Neo4j is installed and configured."
        )
    
    try:
        question = (request.question or 
                   (request.test_queries[0] if request.test_queries else "What is autism?")).strip()
        if not question:
            raise HTTPException(status_code=400, detail="Question for benchmark cannot be empty")

        db = get_db()
        model = get_model()
        
        # Measure performance
        start_time = time.time()
        answer, sources = query_rag_graph(question, chroma_db=db, model=model)
        response_time = time.time() - start_time
        
        # Calculate metrics
        import psutil
        process = psutil.Process()
        memory_mb = process.memory_info().rss / 1024 / 1024
        cpu_percent = process.cpu_percent(interval=0.1)
        
        # Estimate tokens (rough: ~4 chars per token)
        estimated_tokens = len(answer) / 4
        tokens_per_second = estimated_tokens / response_time if response_time > 0 else 0
        
        # Get baseline metrics for comparison
        baseline_metrics = None
        try:
            baseline_response = await benchmark_vector_rag(request)
            baseline_metrics = baseline_response.get("metrics")
        except:
            pass
        
        # Calculate improvements
        improvements = {}
        if baseline_metrics:
            if baseline_metrics.get("response_time") and baseline_metrics["response_time"] > 0:
                improvements["response_time"] = ((baseline_metrics["response_time"] - response_time) / 
                                                 baseline_metrics["response_time"]) * 100
            if baseline_metrics.get("memory_usage_mb") and baseline_metrics["memory_usage_mb"] > 0:
                improvements["memory"] = ((baseline_metrics["memory_usage_mb"] - memory_mb) / 
                                         baseline_metrics["memory_usage_mb"]) * 100
            if baseline_metrics.get("cpu_usage_percent") and baseline_metrics["cpu_usage_percent"] > 0:
                improvements["cpu"] = ((baseline_metrics["cpu_usage_percent"] - cpu_percent) / 
                                       baseline_metrics["cpu_usage_percent"]) * 100
            if baseline_metrics.get("tokens_per_second") and baseline_metrics["tokens_per_second"] > 0:
                improvements["throughput"] = ((tokens_per_second - baseline_metrics["tokens_per_second"]) / 
                                            baseline_metrics["tokens_per_second"]) * 100
        
        return {
            "technique": "graph_rag",
            "model_name": MODEL_NAME,
            "metrics": {
                "response_time": response_time,
                "memory_usage_mb": memory_mb,
                "cpu_usage_percent": cpu_percent,
                "tokens_per_second": tokens_per_second,
                "model_size_mb": None,
                "latency_p50": response_time * 1000,
                "latency_p95": None,
                "latency_p99": None,
            },
            "baseline_metrics": baseline_metrics,
            "improvements": improvements,
            "answer": answer,
            "sources_count": len(sources)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running Graph RAG benchmark: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

