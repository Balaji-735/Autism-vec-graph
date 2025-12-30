# Metrics Visibility - Troubleshooting Guide

## What Should Be Visible

### 1. Per-Query Metrics (Below Each Response)
After each assistant response, you should see a **"Performance Metrics"** box showing:
- Response Time (seconds)
- Sources (count)
- Diversity (unique documents)
- Answer Length (characters)
- Memory Usage (MB) - if available
- CPU Usage (%) - if available
- **For Graph RAG only:**
  - Entities Found (count)
  - Graph Depth (traversal depth)

### 2. Dashboard View (Average Metrics)
When you click "Dashboard", you should see:
- Average metrics across all queries
- Comparison between Vector RAG and Graph RAG
- Improvement percentages

## If Metrics Are Not Showing

### Check 1: API Response
Open browser DevTools (F12) → Console tab, and look for:
- "Vector RAG Response:" - should show `metrics` field
- "Graph RAG Response:" - should show `metrics` field

If metrics are `null` or `undefined`, the API is not returning them.

### Check 2: Backend API
Test the API directly:
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is autism?"}'
```

Check if the response includes a `metrics` field.

### Check 3: Console Errors
Check browser console for any JavaScript errors that might prevent rendering.

## Quick Fixes

### If Metrics Are Null from API:
1. Make sure the API server is running with the latest code
2. Restart the API server:
   ```powershell
   .\start_server.ps1
   ```

### If Metrics Display Shows "Metrics not available":
This means `message.metrics` is null/undefined. Check:
1. API response includes metrics
2. Metrics are being passed to the message object
3. Check console logs for debug output

## Visual Indicators

The metrics box should have:
- **Border**: 2px solid border
- **Background**: Card background color
- **Icon**: BarChart3 icon next to "Performance Metrics"
- **Grid Layout**: 2 columns with metric cards

If you see "Metrics not available" instead, the API is not returning metrics.

## Testing Steps

1. **Open browser DevTools** (F12)
2. **Go to Console tab**
3. **Ask a question** in the chat
4. **Look for debug logs**:
   - "Vector RAG Response:"
   - "Graph RAG Response:"
   - "Vector Message with metrics:"
   - "Graph Message with metrics:"
5. **Check if metrics object exists** in the logs

## Expected API Response Format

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
    "answer_length": 250
  }
}
```

## Next Steps

If metrics are still not showing:
1. Check API server logs for errors
2. Verify `return_metrics=True` is being passed to query functions
3. Check if psutil is installed: `pip install psutil`
4. Restart both frontend and backend










