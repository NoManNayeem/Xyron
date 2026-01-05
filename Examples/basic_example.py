import cognee
import asyncio

async def main():
    # Reset for a clean slate
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)
    
    # Add sample text
    text = """Natural language processing (NLP) is an interdisciplinary 
    subfield of computer science and information retrieval. It is primarily 
    concerned with giving computers the ability to support and manipulate 
    human language. It involves processing natural language datasets, such 
    as text corpora or speech corpora, using either rule-based or 
    probabilistic machine learning approaches."""
    
    await cognee.add(text)
    
    # Build knowledge graph
    await cognee.cognify()
    
    # Search
    results = await cognee.search(query_text="Tell me about NLP")
    
    for result in results:
        print(result)

if __name__ == '__main__':
    asyncio.run(main())