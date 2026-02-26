"""
RAG (Retrieval-Augmented Generation) Engine for HR Policy Questions
Uses SentenceTransformers for semantic search and Groq for answer generation
"""

import os
import numpy as np
from typing import Dict, List
from core.logger import logger

# Try to import RAG dependencies
try:
    from sentence_transformers import SentenceTransformer
    EMBEDDINGS_AVAILABLE = True
except ImportError as e:
    EMBEDDINGS_AVAILABLE = False
    logger.warning(f"SentenceTransformers not installed. Install with: pip install sentence-transformers. Error: {e}")

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("Groq not installed. Install with: pip install groq")


class PolicyRAG:
    """RAG system for HR policy question answering using semantic search"""
    
    def __init__(self):
        self.model = None
        self.groq_client = None
        self.initialized = False
        self.chunks = []
        self.embeddings = None
        
        if EMBEDDINGS_AVAILABLE and GROQ_AVAILABLE:
            self._initialize()
    
    def _initialize(self):
        """Initialize SentenceTransformer and Groq client"""
        try:
            # Initialize SentenceTransformer model (lightweight and fast)
            logger.info("Loading SentenceTransformer model...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Load documents
            self._load_documents()
            
            # Initialize Groq
            api_key = os.getenv("GROQ_API_KEY", "")
            if api_key:
                self.groq_client = Groq(api_key=api_key)
                self.initialized = True
                logger.info(f"RAG Engine initialized successfully with {len(self.chunks)} chunks")
            else:
                logger.warning("GROQ_API_KEY not set in environment variables")
                
        except Exception as e:
            logger.error(f"Failed to initialize RAG: {e}")
            import traceback
            traceback.print_exc()
            self.initialized = False
    
    def _load_documents(self):
        """Load HR policy documents and create embeddings"""
        try:
            doc_path = os.path.join(
                os.path.dirname(__file__), 
                "..", 
                "documents", 
                "hr_policy.txt"
            )
            
            if not os.path.exists(doc_path):
                logger.error(f"Policy document not found: {doc_path}")
                return
            
            with open(doc_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Split into chunks (simple paragraph-based splitting)
            self.chunks = self._split_into_chunks(content)
            
            # Create embeddings for all chunks
            logger.info(f"Creating embeddings for {len(self.chunks)} chunks...")
            self.embeddings = self.model.encode(self.chunks, convert_to_numpy=True)
            
            logger.info(f"Loaded {len(self.chunks)} chunks with embeddings")
            
        except Exception as e:
            logger.error(f"Failed to load documents: {e}")
            import traceback
            traceback.print_exc()
    
    def _split_into_chunks(self, text: str, chunk_size: int = 500) -> List[str]:
        """Split text into chunks based on paragraphs and size"""
        # Split by double newlines (paragraphs)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    
    def query(self, question: str) -> Dict[str, str]:
        """
        Query the RAG system with a question
        
        Args:
            question: User's question about HR policies
        
        Returns:
            Dict with 'answer' and 'source' keys
        """
        if not self.initialized:
            return {
                "answer": "RAG system not initialized. Please set GROQ_API_KEY in backend/.env file.",
                "source": "System Error"
            }
        
        try:
            # Create embedding for the question
            question_embedding = self.model.encode([question], convert_to_numpy=True)[0]
            
            # Calculate similarities with all chunks
            similarities = []
            for chunk_embedding in self.embeddings:
                sim = self._cosine_similarity(question_embedding, chunk_embedding)
                similarities.append(sim)
            
            # Get top 3 most similar chunks
            top_indices = np.argsort(similarities)[-3:][::-1]
            relevant_chunks = [self.chunks[i] for i in top_indices]
            
            if not relevant_chunks:
                return {
                    "answer": "I couldn't find relevant information in the policy documents.",
                    "source": "No matching documents"
                }
            
            # Combine retrieved chunks
            context = "\n\n".join(relevant_chunks)
            
            # Generate answer using Groq
            prompt = f"""You are an HR assistant. Answer the following question based ONLY on the provided policy documents.
If the answer is not in the documents, say so clearly.

Policy Documents:
{context}

Question: {question}

Answer (be concise and professional):"""
            
            response = self.groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",  # Fast and accurate Groq model
                messages=[
                    {"role": "system", "content": "You are a helpful HR assistant. Answer questions based only on the provided policy documents."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            answer = response.choices[0].message.content.strip()
            
            return {
                "answer": answer,
                "source": "HR Policy Document v1.0"
            }
            
        except Exception as e:
            logger.error(f"RAG query error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "answer": f"Error processing your question: {str(e)}",
                "source": "System Error"
            }


# Global RAG instance
_rag_instance = None

def get_rag_instance() -> PolicyRAG:
    """Get or create global RAG instance"""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = PolicyRAG()
    return _rag_instance


def handle_policy_question(question: str) -> Dict[str, str]:
    """
    Handle a policy question using RAG
    
    Args:
        question: User's question
    
    Returns:
        Dict with 'answer' and 'source' keys
    """
    rag = get_rag_instance()
    
    if not rag.initialized:
        # Fallback to simple response if RAG not available
        return {
            "answer": "The RAG system requires SentenceTransformers and Groq API. Please install dependencies (pip install sentence-transformers groq) and set GROQ_API_KEY in backend/.env file.",
            "source": "Configuration Required"
        }
    
    return rag.query(question)
