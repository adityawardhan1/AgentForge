"""
AI Service for OpenAI/OpenRouter GPT integration.

This module handles all interactions with the OpenAI-compatible API,
including building message context and extracting relevant knowledge.
Supports OpenRouter and other OpenAI-compatible providers.
"""

import os
import time
import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)

# Initialize OpenAI client (supports OpenRouter via base_url)
client = None
if settings.OPENAI_API_KEY:
    # Use OpenRouter base URL if specified, otherwise default to OpenAI
    base_url = getattr(settings, 'OPENAI_BASE_URL', None) or os.getenv('OPENAI_BASE_URL')
    
    if base_url:
        client = OpenAI(api_key=settings.OPENAI_API_KEY, base_url=base_url)
        logger.info(f"AI client initialized with custom base URL: {base_url}")
    else:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        logger.info("AI client initialized with OpenAI")

# Default model (can be overridden via env var for OpenRouter models)
DEFAULT_MODEL = os.getenv('AI_MODEL', 'gpt-4')


def get_ai_response(
    system_prompt: str,
    conversation_history,
    user_message: str,
    knowledge_context: str = "",
    temperature: float = 0.7,
    max_tokens: int = 500
) -> tuple[str, int]:
    """
    Get a response from OpenAI GPT-4.
    
    Args:
        system_prompt: Agent's behavioral instructions
        conversation_history: QuerySet or list of previous Message objects
        user_message: The current user message
        knowledge_context: Relevant knowledge base content
        temperature: AI temperature setting (0-1)
        max_tokens: Maximum response length
    
    Returns:
        tuple: (response_text, response_time_ms)
    
    Raises:
        Exception: If OpenAI API is not configured or fails
    """
    if not client:
        logger.warning("OpenAI API key not configured, returning fallback response")
        return (
            "I apologize, but the AI service is not currently configured. "
            "Please contact the administrator to set up the OpenAI API key.",
            0
        )
    
    try:
        start_time = time.time()
        
        # Build messages for OpenAI
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Add knowledge context if available
        if knowledge_context:
            messages.append({
                "role": "system",
                "content": f"Use the following knowledge base information to help answer questions:\n\n{knowledge_context}"
            })
        
        # Add conversation history (limit to last 10 messages for context window)
        for msg in conversation_history[-10:]:
            role = "user" if msg.sender == "user" else "assistant"
            messages.append({"role": role, "content": msg.content})
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        # Call OpenAI-compatible API
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        end_time = time.time()
        response_time_ms = int((end_time - start_time) * 1000)
        
        response_text = response.choices[0].message.content
        
        logger.info(
            f"OpenAI response received in {response_time_ms}ms "
            f"(tokens: {response.usage.total_tokens})"
        )
        
        return response_text, response_time_ms
        
    except Exception as e:
        logger.error(f"OpenAI API Error: {str(e)}")
        return (
            "I apologize, but I'm having trouble processing your request "
            "right now. Please try again in a moment.",
            0
        )


def extract_relevant_knowledge(agent, user_message: str) -> str:
    """
    Extract relevant parts of knowledge base using RAG semantic search.
    
    Uses ChromaDB vector store and sentence-transformers for semantic similarity.
    Falls back to simple text extraction if RAG is not available.
    
    Args:
        agent: The Agent model instance
        user_message: The user's message for semantic search
    
    Returns:
        str: Relevant knowledge context string
    """
    # Try RAG-based semantic search first
    try:
        from knowledge.rag_service import get_relevant_context
        context = get_relevant_context(
            agent_id=agent.id,
            query=user_message,
            max_chars=2000
        )
        if context:
            logger.info(f"RAG returned {len(context)} chars of context")
            return context
    except ImportError:
        logger.warning("RAG service not available, using fallback")
    except Exception as e:
        logger.error(f"RAG search error: {e}")
    
    # Fallback to simple text extraction
    knowledge_bases = agent.knowledge_bases.filter(is_active=True)
    
    if not knowledge_bases.exists():
        return ""
    
    combined_knowledge = []
    total_chars = 0
    max_total_chars = 2000
    max_per_doc = 800
    
    for kb in knowledge_bases:
        if not kb.extracted_text:
            continue
            
        doc_text = kb.extracted_text[:max_per_doc]
        doc_entry = f"Document: {kb.title}\n{doc_text}"
        
        if total_chars + len(doc_entry) > max_total_chars:
            break
            
        combined_knowledge.append(doc_entry)
        total_chars += len(doc_entry)
    
    return "\n\n".join(combined_knowledge)

