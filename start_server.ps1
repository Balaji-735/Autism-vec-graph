# Startup script for API server with Neo4j environment variables

Write-Host "Starting API Server with Graph RAG support..." -ForegroundColor Cyan

# Set Neo4j environment variables
$env:NEO4J_URI="neo4j://127.0.0.1:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="123456789"

Write-Host "[OK] Environment variables set" -ForegroundColor Green
Write-Host "  NEO4J_URI: $env:NEO4J_URI"
Write-Host "  NEO4J_USER: $env:NEO4J_USER"
Write-Host "  NEO4J_PASSWORD: [HIDDEN]"
Write-Host ""

# Start the server
Write-Host "Starting server on http://localhost:8000..." -ForegroundColor Yellow
python api_server.py










