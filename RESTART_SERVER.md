# How to Restart API Server to Get Metrics

## Problem
The API server is running old code that doesn't return metrics. You need to restart it.

## Solution

### Step 1: Stop the Current Server

**Option A: If running in terminal**
- Press `Ctrl+C` in the terminal where the server is running

**Option B: Kill the process**
```powershell
Get-Process python | Stop-Process -Force
```

### Step 2: Set Environment Variables

```powershell
.\scripts\set_neo4j_env.ps1
```

Or manually:
```powershell
$env:NEO4J_URI="neo4j://127.0.0.1:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="123456789"
```

### Step 3: Start the Server

```powershell
python api_server.py
```

Or use the startup script:
```powershell
.\start_server.ps1
```

### Step 4: Verify Metrics Are Working

After restarting, test the API:
```powershell
$body = @{question="test"} | ConvertTo-Json
$response = Invoke-WebRequest -Uri "http://localhost:8000/api/query" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
$json = $response.Content | ConvertFrom-Json
Write-Host "Has metrics:" ($json.metrics -ne $null)
```

You should see: `Has metrics: True`

### Step 5: Refresh Frontend

1. Refresh your browser (F5 or Ctrl+R)
2. Ask a new question
3. Metrics should now appear below each response

## What Changed

The updated code:
- ✅ Calculates metrics in `query_rag()` function
- ✅ Returns metrics in API response
- ✅ Includes: response_time, memory, CPU, sources, diversity, answer_length
- ✅ Graph RAG also includes: entities_found, graph_traversal_depth

## If Metrics Still Don't Show

1. Check browser console (F12) for errors
2. Verify API is returning metrics (use test command above)
3. Make sure you're using the latest code files
4. Check server logs for any errors










