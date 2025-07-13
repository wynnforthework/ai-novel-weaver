import faiss
import numpy as np
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from .base import MemoryLayer
from ...db.models.novel import Chapter

class SemanticLayer(MemoryLayer):
    """
    Provides long-term memory by storing text chunks and their vector embeddings,
    allowing for efficient semantic search over the entire novel.
    """
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        print("Initializing SemanticLayer...")
        # Load a pre-trained sentence transformer model and move it to the CPU
        self.model = SentenceTransformer(model_name).to('cpu')
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        # Initialize a FAISS index for efficient similarity search
        self.index = faiss.IndexFlatL2(self.dimension)
        
        # Store the actual text chunks corresponding to the vectors
        self.chunks: List[str] = []
        print(f"SemanticLayer initialized with model '{model_name}' (dimension: {self.dimension}).")

    @property
    def weight(self) -> float:
        return 1.0

    def fetch(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Finds the most semantically similar chunks to the query.
        """
        if self.index.ntotal == 0:
            return [] # No memories to fetch yet

        print(f"Fetching from SemanticLayer with query: '{query}'")
        query_vector = self.model.encode([query])
        
        # Search the FAISS index
        distances, indices = self.index.search(query_vector, top_k)
        
        # Retrieve the corresponding chunks
        results = [
            {"content": self.chunks[i], "distance": float(d)}
            for d, i in zip(distances[0], indices[0]) if i != -1
        ]
        
        print(f"Found {len(results)} relevant chunks in semantic memory.")
        return results

    def update(self, chapter: Chapter) -> None:
        """
        Splits a chapter into chunks, embeds them, and adds them to the index.
        """
        print(f"Updating SemanticLayer with new chapter: '{chapter.title}'")
        # Simple text splitting strategy (by paragraph)
        new_chunks = [p.strip() for p in chapter.content.split('\n') if p.strip()]
        if not new_chunks:
            return

        # Generate embeddings for the new chunks
        chunk_embeddings = self.model.encode(new_chunks)
        
        # Add the new vectors to the FAISS index and store the text
        self.index.add(chunk_embeddings)
        self.chunks.extend(new_chunks)
        
        print(f"Added {len(new_chunks)} new chunks to semantic memory. Total chunks: {self.index.ntotal}.")

    def _split_into_chunks(self, text: str, chunk_size: int = 256, overlap: int = 32) -> List[str]:
        """A more sophisticated text splitter (can be used later)."""
        # This is a placeholder for a more advanced chunking strategy if needed.
        # For now, we use simple paragraph splitting.
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
        return text_splitter.split_text(text) 