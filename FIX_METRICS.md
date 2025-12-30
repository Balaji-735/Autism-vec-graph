# Fix: Metrics Not Showing

## ✅ Problem Identified
The API server was running **old code** that doesn't include metrics functionality. I've restarted it, but you may need to verify it's working.

## 🔧 What I Did
1. ✅ Stopped the old server process
2. ✅ Started new server with updated code
3. ✅ Set Neo4j environment variables

## 📋 Next Steps

### 1. Verify Server is Running
Check if you see a new terminal window with the API server running, or run:
```powershell
Get-Process python
```

### 2. Test the API
Open a new PowerShell window and test:
```powershell
$body = @{question="What is autism?"} | ConvertTo-Json
$response = Invoke-WebRequest -Uri "http://localhost:8000/api/query" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
$json = $response.Content | ConvertFrom-Json
Write-Host "Has metrics:" ($json.metrics -ne $null)
```

**Expected:** `Has metrics: True`

### 3. Refresh Your Browser
1. **Hard refresh** the frontend page: `Ctrl+Shift+R` or `Ctrl+F5`
2. **Clear browser cache** if needed
3. Ask a **new question** (old responses won't have metrics)

### 4. Check Browser Console
1. Press **F12** to open DevTools
2. Go to **Console** tab
3. Look for debug logs:
   - "Vector RAG Response:" - should show `metrics` field
   - "Graph RAG Response:" - should show `metrics` field

## ✅ What You Should See

### After Each Response:
A **"Performance Metrics"** box showing:
- ⏱️ Response Time (seconds)
- 📄 Sources (count)
- 🔀 Diversity (unique documents)
- 📏 Answer Length (characters)
- 💾 Memory Usage (MB)
- 🖥️ CPU Usage (%)
- **For Graph RAG:**
  - 🏷️ Entities Found
  - 🔗 Graph Depth

### In Dashboard View:
- Average metrics across all queries
- Comparison percentages
- Total query count

## 🐛 If Still Not Working

### Option 1: Manual Restart
```powershell
# Stop all Python processes
Get-Process python | Stop-Process -Force

# Set environment
.\scripts\set_neo4j_env.ps1

# Start server
python api_server.py
```

### Option 2: Check Server Logs
Look at the server terminal window for any errors. You should see:
```
[OK] Neo4j client initialized successfully.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Option 3: Verify Code is Updated
Make sure these files have the latest code:
- `api_server.py` - should have `return_metrics=True` in query endpoints
- `graph_rag/graph_query.py` - should return metrics tuple
- `frontend/app/page.tsx` - should display metrics

## 📊 Expected Metrics Structure

```json
{
  "answer": "...",
  "sources": [...],
  "metrics": {
    "response_time": 2.5,
    "memory_usage_mb": 512.0,
    "cpu_usage_percent": 45.2,
    "tokens_per_second": 25.3,
    "sources_count": 5,
    "source_diversity": 4,
    "average_relevance_score": 0.35,
    "answer_length": 250,
    "entities_found": 3,        // Graph RAG only
    "graph_traversal_depth": 2  // Graph RAG only
  }
}
```

## 🎯 Quick Test

1. **Refresh browser** (Ctrl+Shift+R)
2. **Ask a question**: "What is autism?"
3. **Check below each response** - should see metrics box
4. **Click "Dashboard"** - should see average metrics

If metrics still don't show, check the browser console (F12) for the debug logs I added.










