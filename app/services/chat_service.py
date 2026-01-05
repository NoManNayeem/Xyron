"""
Chat service for querying the knowledge graph.
"""

import cognee
from cognee.api.v1.search import SearchType
from typing import Optional
from config import get_settings, configure_databases

settings = get_settings()

async def search(
    query: str,
    search_type: str = "GRAPH_COMPLETION",
    dataset_name: Optional[str] = None
) -> str:
    """Search the knowledge graph and return answer."""
    configure_databases()
    dataset = dataset_name or settings.DATASET_NAME
    
    # Map string to SearchType enum
    search_type_map = {
        "GRAPH_COMPLETION": SearchType.GRAPH_COMPLETION,
        "RAG_COMPLETION": SearchType.RAG_COMPLETION,
        "CHUNKS": SearchType.CHUNKS,
        "SUMMARIES": SearchType.SUMMARIES,
    }
    
    query_type = search_type_map.get(search_type, SearchType.GRAPH_COMPLETION)
    
    try:
        results = await cognee.search(
            query_text=query,
            query_type=query_type,
            datasets=[dataset]
        )
        
        if not results:
            return "I couldn't find information about that. Please try rephrasing your question."
        
        # Handle different response formats
        answer_parts = []
        
        def extract_text(item):
            """Recursively extract text from various data structures. Always returns a string or None."""
            if isinstance(item, str):
                return item
            elif isinstance(item, dict):
                # Try common keys for answer text
                text = (item.get("search_result") or 
                       item.get("answer") or 
                       item.get("text") or 
                       item.get("content"))
                if text:
                    # Recursively extract if text is not a string
                    if isinstance(text, str):
                        return text
                    else:
                        return extract_text(text)
                return str(item)
            elif isinstance(item, list):
                # Extract text from list items - handle nested lists
                texts = []
                for sub_item in item:
                    extracted = extract_text(sub_item)
                    # extract_text always returns string or None
                    if extracted and isinstance(extracted, str) and extracted.strip():
                        texts.append(extracted.strip())
                return "\n".join(texts) if texts else None
            else:
                return str(item) if item else None
        
        for result in results:
            text = extract_text(result)
            # extract_text always returns string or None, so safe to check and strip
            if text and isinstance(text, str) and text.strip():
                answer_parts.append(text.strip())
        
        # Join all parts with double newlines for better readability
        if answer_parts:
            answer = "\n\n".join(answer_parts)
            answer = answer.strip()
        else:
            answer = "I couldn't find information about that. Please try rephrasing your question."
        
        return answer
    
    except Exception as e:
        return f"Search error: {str(e)}"

async def chat(
    query: str,
    search_type: str = "GRAPH_COMPLETION",
    dataset_name: Optional[str] = None
) -> dict:
    """Process a chat query and return structured response."""
    dataset = dataset_name or settings.DATASET_NAME
    
    answer = await search(query, search_type, dataset)
    
    return {
        "query": query,
        "answer": answer,
        "search_type": search_type,
        "dataset": dataset
    }
