@echo off
REM Batch script to set Neo4j environment variables for Windows CMD
REM Run this script before starting the API server or running setup scripts

set NEO4J_URI=neo4j://127.0.0.1:7687
set NEO4J_USER=neo4j
set NEO4J_PASSWORD=123456789

echo [OK] Neo4j environment variables set:
echo   NEO4J_URI=%NEO4J_URI%
echo   NEO4J_USER=%NEO4J_USER%
echo   NEO4J_PASSWORD=[HIDDEN]
echo.
echo You can now run:
echo   python scripts/setup_graph_rag.py --check
echo   python scripts/setup_graph_rag.py --from-pdfs
echo   python api_server.py










