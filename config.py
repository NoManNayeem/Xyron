"""
Database and LLM configuration for Restaurant RAG API.
"""

import os
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv()

class Settings:
    """Application settings from environment variables."""
    
    # API Settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    DATASET_NAME: str = os.getenv("DATASET_NAME", "restaurant")
    DATA_FILES_DIR: str = os.getenv("DATA_FILES_DIR", "./data_files")
    URLS_FILE: str = os.getenv("URLS_FILE", "./urls.json")
    
    # Database Settings
    DB_PROVIDER: str = os.getenv("DB_PROVIDER", "sqlite")
    DB_NAME: str = os.getenv("DB_NAME", "restaurant_db")
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: str = os.getenv("DB_PORT", "5432")
    DB_USERNAME: str = os.getenv("DB_USERNAME", "postgres")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    
    # Vector DB Settings
    VECTOR_DB_PROVIDER: str = os.getenv("VECTOR_DB_PROVIDER", "lancedb")
    VECTOR_DB_URL: str = os.getenv("VECTOR_DB_URL", "")
    
    # Graph DB Settings
    GRAPH_DATABASE_PROVIDER: str = os.getenv("GRAPH_DATABASE_PROVIDER", "kuzu")
    GRAPH_DATABASE_URL: str = os.getenv("GRAPH_DATABASE_URL", "")
    GRAPH_DATABASE_NAME: str = os.getenv("GRAPH_DATABASE_NAME", "neo4j")
    GRAPH_DATABASE_USERNAME: str = os.getenv("GRAPH_DATABASE_USERNAME", "neo4j")
    GRAPH_DATABASE_PASSWORD: str = os.getenv("GRAPH_DATABASE_PASSWORD", "")

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

def configure_databases():
    """Configure all databases based on settings."""
    import cognee
    from cognee import config
    
    settings = get_settings()
    
    # Relational Database
    if settings.DB_PROVIDER == "sqlite":
        config.set_relational_db_config({
            "db_provider": "sqlite",
            "db_name": settings.DB_NAME
        })
        print(f"✓ Relational DB: SQLite ({settings.DB_NAME})")
    elif settings.DB_PROVIDER == "postgres":
        config.set_relational_db_config({
            "db_provider": "postgres",
            "db_host": settings.DB_HOST,
            "db_port": settings.DB_PORT,
            "db_name": settings.DB_NAME,
            "db_username": settings.DB_USERNAME,
            "db_password": settings.DB_PASSWORD
        })
        print(f"✓ Relational DB: PostgreSQL ({settings.DB_HOST}:{settings.DB_PORT})")
    
    # Vector Database
    if settings.VECTOR_DB_PROVIDER == "lancedb":
        config.set_vector_db_config({"vector_db_provider": "lancedb"})
        print("✓ Vector DB: LanceDB (local)")
    elif settings.VECTOR_DB_PROVIDER == "chromadb":
        config.set_vector_db_config({
            "vector_db_provider": "chromadb",
            "vector_db_url": settings.VECTOR_DB_URL
        })
        print(f"✓ Vector DB: ChromaDB ({settings.VECTOR_DB_URL})")
    elif settings.VECTOR_DB_PROVIDER == "qdrant":
        config.set_vector_db_config({
            "vector_db_provider": "qdrant",
            "vector_db_url": settings.VECTOR_DB_URL
        })
        print(f"✓ Vector DB: Qdrant ({settings.VECTOR_DB_URL})")
    
    # Graph Database
    if settings.GRAPH_DATABASE_PROVIDER == "kuzu":
        config.set_graph_db_config({"graph_database_provider": "kuzu"})
        print("✓ Graph DB: Kuzu (local)")
    elif settings.GRAPH_DATABASE_PROVIDER == "neo4j":
        config.set_graph_db_config({
            "graph_database_provider": "neo4j",
            "graph_database_url": settings.GRAPH_DATABASE_URL,
            "graph_database_name": settings.GRAPH_DATABASE_NAME,
            "graph_database_username": settings.GRAPH_DATABASE_USERNAME,
            "graph_database_password": settings.GRAPH_DATABASE_PASSWORD
        })
        print(f"✓ Graph DB: Neo4j ({settings.GRAPH_DATABASE_URL})")
    
    print("")

if __name__ == "__main__":
    configure_databases()
    print("=== Configuration Complete ===")
