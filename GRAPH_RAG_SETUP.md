# Graph RAG Integration Setup Guide

This guide explains how to set up and use the Graph RAG integration for comparing Vector RAG vs Graph RAG architectures.

## Overview

The system now supports two RAG architectures:
- **Vector RAG (Baseline)**: ChromaDB vector similarity search
- **Graph RAG (Optimized)**: Neo4j + ChromaDB hybrid retrieval

## Prerequisites

1. **Neo4j Database**: Install and run Neo4j
   - Download from: https://neo4j.com/download/
   - Or use Docker: `docker run -p 7474:7474 -p 7687:7687 neo4j:latest`
   - Default credentials: `neo4j` / `neo4j` (change on first login)

2. **Python Dependencies**: Install required packages
   ```bash
   pip install -r requirements.txt
   ```

## Setup Steps

### 1. Configure Neo4j Connection

Set environment variables:
```bash
# Windows PowerShell
$env:NEO4J_URI="neo4j://127.0.0.1:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="your_password"

# Linux/Mac
export NEO4J_URI="neo4j://127.0.0.1:7687"
export NEO4J_USER="neo4j"
export NEO4J_PASSWORD="your_password"
```

### 2. Populate Graph Database

Run the setup script to populate Neo4j from your PDF files:

```bash
# From PDFs directly
python scripts/setup_graph_rag.py --from-pdfs

# Or from JSON files (if you have processed JSON)
python scripts/setup_graph_rag.py --from-json

# Check Neo4j connection
python scripts/setup_graph_rag.py --check
```

### 3. Start the API Server

```bash
python api_server.py
```

The server will:
- Check for Neo4j connection on startup
- Show a warning if Graph RAG is not available
- Enable Graph RAG endpoints if Neo4j is connected

### 4. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

## Using the Optimization Dashboard

1. **Open the frontend** in your browser (usually http://localhost:3000)

2. **Switch to Comparison View**:
   - Click the "Compare" button in the header
   - Or use the toggle between "Chat" and "Compare"

3. **Run Benchmarks**:
   - First, ask a question in the Chat view (this sets the benchmark question)
   - Switch to Compare view
   - Click "Run" on "Vector RAG (Baseline)" to establish baseline
   - Click "Run" on "Graph RAG (Optimized)" to compare

4. **View Results**:
   - Metrics displayed: Response Time, Memory, CPU, Throughput
   - Improvement percentages shown for Graph RAG vs Vector RAG
   - Green indicators = improvement, Red = regression

## API Endpoints

### Query Endpoints

- `POST /api/query` - Vector RAG query (baseline)
- `POST /api/query/graph` - Graph RAG query (hybrid)

### Benchmark Endpoints

- `POST /api/benchmark/vector_rag` - Benchmark Vector RAG
- `POST /api/benchmark/graph_rag` - Benchmark Graph RAG (includes comparison)

## How Graph RAG Works

1. **Entity Extraction**: Extracts autism-related entities from queries
2. **Vector Retrieval**: Uses ChromaDB for semantic similarity (top 3 results)
3. **Graph Traversal**: Uses Neo4j to find related entities and sections
4. **Context Combination**: Merges both sources for richer context
5. **LLM Generation**: Sends combined context to LLM for answer generation

## Troubleshooting

### Neo4j Connection Issues

- **Error**: "Neo4j connection failed"
  - **Solution**: Make sure Neo4j is running and credentials are correct
  - Check: `python scripts/setup_graph_rag.py --check`

### Graph RAG Not Available

- **Error**: "Graph RAG is not available"
  - **Solution**: 
    1. Install Neo4j: `pip install neo4j`
    2. Set environment variables (NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    3. Start Neo4j server
    4. Restart API server

### Empty Graph Database

- **Issue**: No results from Graph RAG
  - **Solution**: Populate the graph database:
    ```bash
    python scripts/setup_graph_rag.py --from-pdfs
    ```

## Architecture Comparison

### Vector RAG (Baseline)
- **Retrieval**: ChromaDB similarity search
- **Context**: Top K similar chunks
- **Pros**: Fast, simple, good for semantic similarity
- **Cons**: Limited to direct similarity, no relationship awareness

### Graph RAG (Optimized)
- **Retrieval**: Neo4j graph traversal + ChromaDB
- **Context**: Related entities + similar chunks
- **Pros**: Relationship-aware, multi-hop reasoning, richer context
- **Cons**: Slightly slower, requires graph database setup

## Expected Performance

Graph RAG may show:
- **Slightly slower response time** (due to graph traversal)
- **Higher memory usage** (Neo4j overhead)
- **Better answer quality** (richer context from relationships)
- **Better multi-hop reasoning** (can connect related concepts)

## Next Steps

1. **Enhance Entity Extraction**: Use spaCy or LLM-based extraction for better entities
2. **Add More Relationship Types**: Define domain-specific relationships
3. **Optimize Graph Queries**: Tune Neo4j queries for better performance
4. **Add Accuracy Metrics**: Compare answer quality, not just performance

## Files Created

- `graph_rag/` - Graph RAG module
  - `neo4j_client.py` - Neo4j connection and queries
  - `graph_query.py` - Hybrid RAG query function
  - `entity_extraction.py` - Entity extraction for autism domain
  - `populate_graph.py` - Graph population scripts
- `scripts/setup_graph_rag.py` - Unified setup script
- `frontend/components/optimization-dashboard.tsx` - Comparison UI
- `frontend/lib/optimization-api.ts` - Benchmark API client

## Support

For issues or questions:
1. Check Neo4j is running: `python scripts/setup_graph_rag.py --check`
2. Verify environment variables are set
3. Check API server logs for errors
4. Ensure graph database is populated










