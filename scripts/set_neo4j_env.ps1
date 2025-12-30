# PowerShell script to set Neo4j environment variables
# Run this script before starting the API server or running setup scripts

$env:NEO4J_URI="neo4j://127.0.0.1:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="123456789"

Write-Host "[OK] Neo4j environment variables set:" -ForegroundColor Green
Write-Host "  NEO4J_URI: $env:NEO4J_URI"
Write-Host "  NEO4J_USER: $env:NEO4J_USER"
Write-Host "  NEO4J_PASSWORD: [HIDDEN]"
Write-Host ""
Write-Host "You can now run:" -ForegroundColor Yellow
Write-Host "  python scripts/setup_graph_rag.py --check"
Write-Host "  python scripts/setup_graph_rag.py --from-pdfs"
Write-Host "  python api_server.py"










