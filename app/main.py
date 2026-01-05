"""
Restaurant RAG API - Main FastAPI Application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from config import get_settings, configure_databases
from app.routers import data, chat, users, datasets, health

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Configure databases on startup."""
    print("\n" + "="*50)
    print("Initializing Restaurant RAG API...")
    print("="*50)
    configure_databases()
    print(f"✓ Dataset: {settings.DATASET_NAME}")
    print(f"✓ Data directory: {settings.DATA_FILES_DIR}")
    print("API ready!\n")
    yield
    print("Shutting down...")

app = FastAPI(
    title="Restaurant RAG API",
    description="""
    A comprehensive RAG API for restaurant data.
    
    Features:
    - Add/remove files (PDF, DOCX, TXT, MD, etc.)
    - Add/remove URLs
    - Chat with your data using natural language
    - Multiple search types (Graph, RAG, Chunks, etc.)
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except Exception:
    pass  # Static directory might not exist in all environments

# Include routers
app.include_router(data.router)
app.include_router(chat.router)
app.include_router(users.router)
app.include_router(datasets.router)
app.include_router(health.router)

@app.get("/")
async def root():
    """API root endpoint - serves frontend if available."""
    from fastapi.responses import HTMLResponse
    import os
    
    # Try to serve the frontend if it exists
    index_path = "static/index.html"
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    
    # Otherwise return API info
    return {
        "name": "Restaurant RAG API",
        "version": "1.0.0",
        "docs": "/docs",
        "frontend": "/static/index.html",
        "endpoints": {
            "chat": "/chat/",
            "data": "/data/",
            "users": "/users/",
            "datasets": "/datasets/",
            "health": "/health"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

@app.get("/status")
async def status():
    """Get system status."""
    from app.services.data_service import get_data_list
    
    data = get_data_list()
    return {
        "status": "running",
        "files_count": data["total_files"],
        "urls_count": data["total_urls"],
        "dataset": settings.DATASET_NAME,
        "databases": {
            "relational": settings.DB_PROVIDER,
            "vector": settings.VECTOR_DB_PROVIDER,
            "graph": settings.GRAPH_DATABASE_PROVIDER
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
