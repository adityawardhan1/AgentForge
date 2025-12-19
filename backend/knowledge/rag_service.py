"""
RAG (Retrieval Augmented Generation) Service

This module provides vector-based document storage and semantic search
using FAISS and sentence-transformers for embeddings.
"""

import os
import json
import logging
from typing import List, Optional
import hashlib
import pickle

logger = logging.getLogger(__name__)

# Lazy loading of heavy dependencies
_embedding_model = None
_faiss_indices = {}  # Cache: agent_id -> (index, metadata)

# Paths for persistent storage
STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'rag_data')


def get_embedding_model():
    """Lazy load the sentence-transformer embedding model."""
    global _embedding_model
    if _embedding_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            # Using a small, fast model that works well for semantic search
            _embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Loaded embedding model: all-MiniLM-L6-v2")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    return _embedding_model


def get_index_path(agent_id: int) -> tuple:
    """Get paths for FAISS index and metadata files."""
    os.makedirs(STORAGE_DIR, exist_ok=True)
    index_path = os.path.join(STORAGE_DIR, f'agent_{agent_id}.index')
    meta_path = os.path.join(STORAGE_DIR, f'agent_{agent_id}.meta')
    return index_path, meta_path


def load_index(agent_id: int):
    """Load FAISS index and metadata from disk."""
    import faiss
    import numpy as np
    
    if agent_id in _faiss_indices:
        return _faiss_indices[agent_id]
    
    index_path, meta_path = get_index_path(agent_id)
    
    if os.path.exists(index_path) and os.path.exists(meta_path):
        try:
            index = faiss.read_index(index_path)
            with open(meta_path, 'rb') as f:
                metadata = pickle.load(f)
            _faiss_indices[agent_id] = (index, metadata)
            return index, metadata
        except Exception as e:
            logger.error(f"Error loading index: {e}")
    
    # Return empty index
    model = get_embedding_model()
    dim = model.get_sentence_embedding_dimension()
    index = faiss.IndexFlatL2(dim)
    metadata = {'documents': [], 'metadatas': []}
    return index, metadata


def save_index(agent_id: int, index, metadata):
    """Save FAISS index and metadata to disk."""
    import faiss
    
    index_path, meta_path = get_index_path(agent_id)
    
    try:
        faiss.write_index(index, index_path)
        with open(meta_path, 'wb') as f:
            pickle.dump(metadata, f)
        _faiss_indices[agent_id] = (index, metadata)
        logger.info(f"Saved index for agent {agent_id}")
    except Exception as e:
        logger.error(f"Error saving index: {e}")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    """
    Split text into overlapping chunks for better retrieval.
    """
    if not text or len(text) <= chunk_size:
        return [text] if text else []
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundaries
        if end < len(text):
            for sep in ['. ', '.\n', '! ', '? ', '\n\n']:
                last_sep = text[start:end].rfind(sep)
                if last_sep > chunk_size // 2:
                    end = start + last_sep + len(sep)
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
    
    return chunks


def index_document(agent_id: int, kb_id: int, title: str, text: str) -> int:
    """
    Index a document into the FAISS vector store.
    """
    import faiss
    import numpy as np
    
    if not text:
        logger.warning(f"Empty text for kb_id={kb_id}, skipping indexing")
        return 0
    
    try:
        model = get_embedding_model()
        index, metadata = load_index(agent_id)
        
        # Remove existing chunks for this kb_id
        if metadata['metadatas']:
            keep_indices = [i for i, m in enumerate(metadata['metadatas']) if m.get('kb_id') != kb_id]
            if len(keep_indices) < len(metadata['metadatas']):
                # Rebuild index without these documents
                if keep_indices:
                    kept_docs = [metadata['documents'][i] for i in keep_indices]
                    kept_metas = [metadata['metadatas'][i] for i in keep_indices]
                    
                    embeddings = model.encode(kept_docs)
                    dim = embeddings.shape[1]
                    index = faiss.IndexFlatL2(dim)
                    index.add(np.array(embeddings).astype('float32'))
                    metadata = {'documents': kept_docs, 'metadatas': kept_metas}
                else:
                    dim = model.get_sentence_embedding_dimension()
                    index = faiss.IndexFlatL2(dim)
                    metadata = {'documents': [], 'metadatas': []}
        
        # Chunk the new text
        chunks = chunk_text(text)
        if not chunks:
            return 0
        
        logger.info(f"Indexing {len(chunks)} chunks for kb_id={kb_id}")
        
        # Generate embeddings
        embeddings = model.encode(chunks)
        
        # Add to index
        index.add(np.array(embeddings).astype('float32'))
        
        # Add metadata
        for i, chunk in enumerate(chunks):
            metadata['documents'].append(chunk)
            metadata['metadatas'].append({
                'kb_id': kb_id,
                'title': title,
                'chunk_index': i,
                'total_chunks': len(chunks)
            })
        
        # Save to disk
        save_index(agent_id, index, metadata)
        
        logger.info(f"Successfully indexed {len(chunks)} chunks for '{title}'")
        return len(chunks)
        
    except Exception as e:
        logger.error(f"Error indexing document: {e}")
        raise


def delete_document(agent_id: int, kb_id: int) -> int:
    """
    Delete a document from the FAISS vector store.
    """
    import faiss
    import numpy as np
    
    try:
        model = get_embedding_model()
        index, metadata = load_index(agent_id)
        
        if not metadata['metadatas']:
            return 0
        
        # Find indices to keep
        keep_indices = [i for i, m in enumerate(metadata['metadatas']) if m.get('kb_id') != kb_id]
        deleted = len(metadata['metadatas']) - len(keep_indices)
        
        if deleted > 0:
            if keep_indices:
                kept_docs = [metadata['documents'][i] for i in keep_indices]
                kept_metas = [metadata['metadatas'][i] for i in keep_indices]
                
                embeddings = model.encode(kept_docs)
                dim = embeddings.shape[1]
                index = faiss.IndexFlatL2(dim)
                index.add(np.array(embeddings).astype('float32'))
                metadata = {'documents': kept_docs, 'metadatas': kept_metas}
            else:
                dim = model.get_sentence_embedding_dimension()
                index = faiss.IndexFlatL2(dim)
                metadata = {'documents': [], 'metadatas': []}
            
            save_index(agent_id, index, metadata)
            logger.info(f"Deleted {deleted} chunks for kb_id={kb_id}")
        
        return deleted
        
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        return 0


def search_knowledge(agent_id: int, query: str, top_k: int = 5) -> List[dict]:
    """
    Search for relevant knowledge chunks using semantic similarity.
    """
    import numpy as np
    
    try:
        model = get_embedding_model()
        index, metadata = load_index(agent_id)
        
        if index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = model.encode([query])
        
        # Search
        k = min(top_k, index.ntotal)
        distances, indices = index.search(np.array(query_embedding).astype('float32'), k)
        
        # Format results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(metadata['documents']):
                distance = distances[0][i]
                similarity = 1 / (1 + distance)  # Convert distance to similarity
                
                results.append({
                    'text': metadata['documents'][idx],
                    'title': metadata['metadatas'][idx].get('title', 'Unknown'),
                    'kb_id': metadata['metadatas'][idx].get('kb_id'),
                    'score': round(similarity, 4),
                    'chunk_index': metadata['metadatas'][idx].get('chunk_index', 0)
                })
        
        logger.info(f"Found {len(results)} relevant chunks for query")
        return results
        
    except Exception as e:
        logger.error(f"Error searching knowledge: {e}")
        return []


def get_relevant_context(agent_id: int, query: str, max_chars: int = 2000) -> str:
    """
    Get relevant context from knowledge base for a query.
    
    This is the main function to call from ai_service.py
    """
    results = search_knowledge(agent_id, query, top_k=5)
    
    if not results:
        return ""
    
    context_parts = []
    total_chars = 0
    
    for result in results:
        if result['score'] < 0.3:
            continue
            
        entry = f"[From: {result['title']}]\n{result['text']}"
        
        if total_chars + len(entry) > max_chars:
            break
            
        context_parts.append(entry)
        total_chars += len(entry)
    
    if context_parts:
        return "\n\n---\n\n".join(context_parts)
    
    return ""
