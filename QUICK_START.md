# Quick Start Guide - Graph RAG Setup

## ✅ Neo4j Connection Configured

Your Neo4j connection is already set up:
- **URI**: `neo4j://127.0.0.1:7687`
- **Username**: `neo4j`
- **Password**: `123456789`

## Next Steps

### 1. Set Environment Variables (Each Session)

**PowerShell:**
```powershell
.\scripts\set_neo4j_env.ps1
```

**Or manually:**
```powershell
$env:NEO4J_URI="neo4j://127.0.0.1:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="123456789"
```

### 2. Verify Connection

```powershell
python scripts/setup_graph_rag.py --check
```

Expected output: `[OK] Neo4j connection successful!`

### 3. Populate Graph Database

This will process all PDFs in your `data/` folder and may take several minutes:

```powershell
python scripts/setup_graph_rag.py --from-pdfs
```

### 4. Start API Server

```powershell
python api_server.py
```

You should see: `[OK] Neo4j client initialized successfully.`

### 5. Start Frontend

In a new terminal:
```powershell
cd frontend
npm run dev
```

### 6. Use the Dashboard

1. Open http://localhost:3000
2. Ask a question in the Chat view
3. Click "Compare" button to switch to comparison view
4. Run "Vector RAG" benchmark first (baseline)
5. Run "Graph RAG" benchmark to see comparison

## Troubleshooting

**Connection fails?**
- Make sure Neo4j Desktop database is **started** (green indicator)
- Run the environment setup script again
- Check password is correct: `123456789`

**No data in graph?**
- Run: `python scripts/setup_graph_rag.py --from-pdfs`
- Wait for completion (may take 5-10 minutes for many PDFs)

**Environment variables not working?**
- Run the setup script in the same terminal session
- Or set them manually each time you open a new terminal

## Helper Scripts

- `scripts/set_neo4j_env.ps1` - Set environment variables (PowerShell)
- `scripts/set_neo4j_env.bat` - Set environment variables (CMD)
- `scripts/setup_graph_rag.py --check` - Test connection
- `scripts/setup_graph_rag.py --from-pdfs` - Populate graph database










