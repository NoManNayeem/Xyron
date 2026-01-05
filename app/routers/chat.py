"""
Chat endpoints for querying the knowledge graph.
"""

from fastapi import APIRouter
from app.models import ChatRequest, ChatResponse
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat with the restaurant knowledge graph.
    
    Query types:
    - GRAPH_COMPLETION: Graph-aware Q&A (default)
    - RAG_COMPLETION: Standard RAG
    - CHUNKS: Raw text chunks
    - SUMMARIES: Pre-computed summaries
    """
    result = await chat_service.chat(
        query=request.query,
        search_type=request.search_type.value,
        dataset_name=request.dataset_name
    )
    return ChatResponse(**result)

@router.get("/query")
async def quick_query(q: str, search_type: str = "GRAPH_COMPLETION"):
    """Quick query endpoint for simple GET requests."""
    result = await chat_service.chat(query=q, search_type=search_type)
    return result
