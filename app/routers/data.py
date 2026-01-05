"""
Data management endpoints for adding/removing files and URLs.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import List, Optional
import aiofiles
from pathlib import Path

from app.models import (
    AddTextRequest, AddURLRequest, AddURLsRequest,
    RemoveFileRequest, RemoveURLRequest,
    DataListResponse, MessageResponse
)
from app.services import data_service
from config import get_settings

router = APIRouter(prefix="/data", tags=["Data Management"])
settings = get_settings()

@router.post("/files", response_model=MessageResponse)
async def upload_files(
    files: List[UploadFile] = File(...),
    dataset_name: Optional[str] = Form(None)
):
    """Upload and add files to the dataset."""
    dataset = dataset_name or settings.DATASET_NAME
    data_dir = Path(settings.DATA_FILES_DIR)
    data_dir.mkdir(parents=True, exist_ok=True)
    
    added = 0
    messages = []
    
    for file in files:
        # Save uploaded file
        file_path = data_dir / file.filename
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Add to cognee
        success, msg = await data_service.add_file(str(file_path), dataset)
        messages.append(msg)
        if success:
            added += 1
    
    # Build knowledge graph if files were added
    if added > 0:
        await data_service.build_knowledge_graph(dataset)
    
    return MessageResponse(
        message=f"Added {added} files. " + " | ".join(messages[:3]),
        success=added > 0
    )

@router.post("/files/directory", response_model=MessageResponse)
async def add_files_from_directory(
    directory: Optional[str] = None,
    dataset_name: Optional[str] = None
):
    """Add all files from a directory."""
    count, messages = await data_service.add_files_from_directory(directory, dataset_name)
    
    if count > 0:
        await data_service.build_knowledge_graph(dataset_name)
    
    return MessageResponse(
        message=f"Added {count} files. " + " | ".join(messages[:5]),
        success=count > 0
    )

@router.post("/text", response_model=MessageResponse)
async def add_text(request: AddTextRequest):
    """Add raw text to the dataset."""
    success, msg = await data_service.add_text(request.text, request.dataset_name)
    
    if success:
        await data_service.build_knowledge_graph(request.dataset_name)
    
    return MessageResponse(message=msg, success=success)

@router.post("/url", response_model=MessageResponse)
async def add_url(request: AddURLRequest):
    """Add a URL to the dataset."""
    success, msg = await data_service.add_url(request.url, request.dataset_name)
    
    if success:
        await data_service.build_knowledge_graph(request.dataset_name)
    
    return MessageResponse(message=msg, success=success)

@router.post("/urls", response_model=MessageResponse)
async def add_urls(request: AddURLsRequest):
    """Add multiple URLs to the dataset."""
    added = 0
    messages = []
    
    for url in request.urls:
        success, msg = await data_service.add_url(url, request.dataset_name)
        messages.append(msg)
        if success:
            added += 1
    
    if added > 0:
        await data_service.build_knowledge_graph(request.dataset_name)
    
    return MessageResponse(
        message=f"Added {added} URLs",
        success=added > 0
    )

@router.post("/urls/file", response_model=MessageResponse)
async def add_urls_from_file(
    urls_file: Optional[str] = None,
    dataset_name: Optional[str] = None
):
    """Add URLs from a JSON file."""
    count, messages = await data_service.add_urls_from_file(urls_file, dataset_name)
    
    if count > 0:
        await data_service.build_knowledge_graph(dataset_name)
    
    return MessageResponse(
        message=f"Added {count} URLs",
        success=count > 0
    )

@router.delete("/file", response_model=MessageResponse)
async def remove_file(request: RemoveFileRequest):
    """Remove a file from the registry."""
    success, msg = await data_service.remove_file(request.file_path)
    return MessageResponse(message=msg, success=success)

@router.delete("/url", response_model=MessageResponse)
async def remove_url(request: RemoveURLRequest):
    """Remove a URL from the registry."""
    success, msg = await data_service.remove_url(request.url)
    return MessageResponse(message=msg, success=success)

@router.post("/rebuild", response_model=MessageResponse)
async def rebuild(dataset_name: Optional[str] = None):
    """Rebuild the knowledge graph from registry."""
    success, messages = await data_service.rebuild_from_registry(dataset_name)
    return MessageResponse(
        message=" | ".join(messages[-3:]),
        success=success
    )

@router.post("/build", response_model=MessageResponse)
async def build(dataset_name: Optional[str] = None):
    """Build the knowledge graph."""
    success, msg = await data_service.build_knowledge_graph(dataset_name)
    return MessageResponse(message=msg, success=success)

@router.get("/list", response_model=DataListResponse)
async def list_data():
    """List all registered data."""
    data = data_service.get_data_list()
    return DataListResponse(**data)

@router.post("/reset", response_model=MessageResponse)
async def reset():
    """Reset all data."""
    success, msg = await data_service.reset_all()
    return MessageResponse(message=msg, success=success)
