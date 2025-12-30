"""
Quick test to verify Graph RAG is working.
"""
import os
import requests

# Set environment variables
os.environ["NEO4J_URI"] = "neo4j://127.0.0.1:7687"
os.environ["NEO4J_USER"] = "neo4j"
os.environ["NEO4J_PASSWORD"] = "123456789"

API_URL = "http://localhost:8000"

print("Testing API Server...")
print("=" * 50)

# Test 1: Health check
print("\n1. Health Check:")
try:
    response = requests.get(f"{API_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   Error: {e}")

# Test 2: Check Neo4j connection (via Graph RAG endpoint)
print("\n2. Graph RAG Availability:")
try:
    # Try a simple Graph RAG query
    response = requests.post(
        f"{API_URL}/api/query/graph",
        json={"question": "What is autism?"},
        timeout=30
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   [OK] Graph RAG is working!")
        print(f"   Answer length: {len(data.get('answer', ''))} characters")
        print(f"   Sources: {len(data.get('sources', []))}")
    elif response.status_code == 503:
        print(f"   [WARNING] Graph RAG not available: {response.json().get('detail', 'Unknown error')}")
    else:
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"   Error: {e}")

# Test 3: Vector RAG (baseline)
print("\n3. Vector RAG (Baseline):")
try:
    response = requests.post(
        f"{API_URL}/api/query",
        json={"question": "What is autism?"},
        timeout=30
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   [OK] Vector RAG is working!")
        print(f"   Answer length: {len(data.get('answer', ''))} characters")
        print(f"   Sources: {len(data.get('sources', []))}")
    else:
        print(f"   Status: {response.status_code}")
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "=" * 50)
print("Test complete!")










