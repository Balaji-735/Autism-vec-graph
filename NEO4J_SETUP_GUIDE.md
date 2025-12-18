# Neo4j Desktop Setup Guide

## Step 1: Create a Database in Neo4j Desktop

1. **Open Neo4j Desktop**
2. **Create a new project** (or use default)
3. **Click "Add Database"** → **"Create a Local Database"**
4. **Set database details:**
   - **Name**: `autism-graph` (or any name you prefer)
   - **Password**: Choose a password (remember this!)
   - **Version**: Use the latest stable version (e.g., 5.x)
5. **Click "Create"**

## Step 2: Start the Database

1. **Click the "Start" button** on your database
2. Wait for it to show "Active" status (green indicator)
3. **Note the connection details:**
   - **URI**: Usually `neo4j://localhost:7687` or `bolt://localhost:7687`
   - **Username**: `neo4j` (default)
   - **Password**: The password you set in Step 1

## Step 3: Set Environment Variables

### Windows PowerShell:
```powershell
# Set Neo4j connection details
$env:NEO4J_URI="neo4j://127.0.0.1:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="123456789"
```

### Windows Command Prompt (CMD):
```cmd
set NEO4J_URI=neo4j://localhost:7687
set NEO4J_USER=neo4j
set NEO4J_PASSWORD=your_password_here
```

### Linux/Mac:
```bash
export NEO4J_URI="neo4j://localhost:7687"
export NEO4J_USER="neo4j"
export NEO4J_PASSWORD="your_password_here"
```

**Important**: These environment variables are only set for the current terminal session. If you close the terminal, you'll need to set them again.

### Permanent Setup (Optional):

**Windows (PowerShell Profile):**
```powershell
# Add to your PowerShell profile
notepad $PROFILE
# Add the export lines above
```

**Windows (System Environment Variables):**
1. Search "Environment Variables" in Windows
2. Click "Edit the system environment variables"
3. Click "Environment Variables"
4. Under "User variables", click "New"
5. Add each variable (NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)

**Linux/Mac (.bashrc or .zshrc):**
```bash
# Add to ~/.bashrc or ~/.zshrc
export NEO4J_URI="neo4j://localhost:7687"
export NEO4J_USER="neo4j"
export NEO4J_PASSWORD="your_password_here"
```

## Step 4: Test the Connection

Run the connection test script:

```bash
python scripts/setup_graph_rag.py --check
```

You should see:
```
✅ Neo4j connection successful!
```

If you see an error, check:
- Database is started in Neo4j Desktop
- Password is correct
- Environment variables are set correctly

## Step 5: Populate the Graph Database

Once connected, populate Neo4j with your PDF data:

```bash
# Populate from PDFs in data/ directory
python scripts/setup_graph_rag.py --from-pdfs
```

This will:
- Extract text from all PDFs in `data/` folder
- Create Document and Section nodes in Neo4j
- Extract entities and create Entity nodes
- Create relationships between entities and sections

**Note**: This may take several minutes depending on the number of PDFs.

## Step 6: Verify Data in Neo4j Desktop

1. **Open Neo4j Browser** (click "Open" button in Neo4j Desktop)
2. **Run a test query:**
   ```cypher
   MATCH (d:Document) RETURN d LIMIT 5
   ```
3. **Check entities:**
   ```cypher
   MATCH (e:Entity) RETURN e.name LIMIT 10
   ```
4. **View relationships:**
   ```cypher
   MATCH (e:Entity)-[:MENTIONED_IN]->(s:Section)
   RETURN e, s LIMIT 10
   ```

## Step 7: Start the API Server

```bash
python api_server.py
```

You should see:
```
✅ Neo4j client initialized successfully.
```

If Graph RAG is not available, you'll see a warning but the server will still run (Vector RAG will work).

## Troubleshooting

### "Connection refused" error
- **Solution**: Make sure the database is **started** in Neo4j Desktop (green indicator)

### "Authentication failed" error
- **Solution**: Check your password matches what you set in Neo4j Desktop

### "Module not found: neo4j"
- **Solution**: Install dependencies:
  ```bash
  pip install -r requirements.txt
  ```

### Environment variables not working
- **Solution**: 
  1. Make sure you're in the same terminal session where you set them
  2. Or set them permanently (see Step 3)
  3. Restart your terminal/IDE after setting permanent variables

### No data in Neo4j
- **Solution**: Run the population script:
  ```bash
  python scripts/setup_graph_rag.py --from-pdfs
  ```

## Quick Reference

**Connection Details:**
- **URI**: `neo4j://127.0.0.1:7687`
- **Username**: `neo4j`
- **Password**: `123456789`

**Useful Neo4j Browser Queries:**
```cypher
# Count documents
MATCH (d:Document) RETURN count(d)

# Count entities
MATCH (e:Entity) RETURN count(e)

# View all relationships
MATCH ()-[r]->() RETURN type(r), count(r)

# Find entities related to "autism"
MATCH (e:Entity)-[:MENTIONED_IN]->(s:Section)
WHERE toLower(e.name) CONTAINS "autism"
RETURN e.name, s.name LIMIT 10
```

## Next Steps

Once everything is set up:
1. ✅ Neo4j database is running
2. ✅ Environment variables are set
3. ✅ Connection test passes
4. ✅ Graph database is populated
5. ✅ API server starts successfully

You can now:
- Use the Graph RAG query endpoint: `POST /api/query/graph`
- Compare Vector RAG vs Graph RAG in the frontend dashboard
- Run benchmarks to see performance differences

