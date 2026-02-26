"""Test script to debug RAG initialization"""
from dotenv import load_dotenv
import os

# Load env first
load_dotenv()

print("=" * 50)
print("RAG Initialization Test")
print("=" * 50)

# Check env var
groq_key = os.getenv("GROQ_API_KEY", "")
print(f"GROQ_API_KEY loaded: {'YES' if groq_key else 'NO'}")
if groq_key:
    print(f"Key preview: {groq_key[:20]}...")

# Check dependencies
try:
    import chromadb
    print("ChromaDB: INSTALLED")
except ImportError as e:
    print(f"ChromaDB: NOT INSTALLED - {e}")

try:
    from groq import Groq
    print("Groq: INSTALLED")
except ImportError as e:
    print(f"Groq: NOT INSTALLED - {e}")

# Try to initialize RAG
print("\n" + "=" * 50)
print("Attempting RAG Initialization...")
print("=" * 50)

try:
    from core.policy import get_rag_instance
    rag = get_rag_instance()
    print(f"RAG Instance Created: {rag is not None}")
    print(f"RAG Initialized: {rag.initialized}")
    print(f"Collection: {rag.collection is not None}")
    print(f"Groq Client: {rag.groq_client is not None}")
    
    if rag.collection:
        print(f"Collection Count: {rag.collection.count()}")
    
    # Test query
    if rag.initialized:
        print("\n" + "=" * 50)
        print("Testing RAG Query...")
        print("=" * 50)
        result = rag.query("What is the work from home policy?")
        print(f"Answer: {result.get('answer', 'NO ANSWER')[:200]}...")
        print(f"Source: {result.get('source', 'NO SOURCE')}")
    else:
        print("\nRAG NOT INITIALIZED - Cannot test query")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
