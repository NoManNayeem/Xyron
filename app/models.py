"""
Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


# ============================================
# CHAT MODELS
# ============================================

class SearchType(str, Enum):
    """Search type enumeration."""
    GRAPH_COMPLETION = "GRAPH_COMPLETION"
    RAG_COMPLETION = "RAG_COMPLETION"
    CHUNKS = "CHUNKS"
    SUMMARIES = "SUMMARIES"

class ChatRequest(BaseModel):
    """Request model for chat queries."""
    query: str = Field(..., description="User query/question")
    search_type: SearchType = Field(default=SearchType.GRAPH_COMPLETION, description="Search type")
    dataset_name: Optional[str] = Field(default=None, description="Dataset to search")


class ChatResponse(BaseModel):
    """Response model for chat queries."""
    query: str = Field(..., description="Original query")
    answer: str = Field(..., description="Assistant response")
    search_type: str = Field(..., description="Search type used")
    dataset: str = Field(..., description="Dataset used")


class ChatHistoryResponse(BaseModel):
    """Response model for chat history."""
    history: List[Dict[str, Any]] = Field(..., description="Conversation history")


# ============================================
# DATA MANAGEMENT MODELS
# ============================================

class AddTextRequest(BaseModel):
    """Request model for adding raw text."""
    text: str = Field(..., description="Text content to add")
    dataset_name: Optional[str] = Field(default=None, description="Dataset name")


class AddURLRequest(BaseModel):
    """Request model for adding a URL."""
    url: str = Field(..., description="URL to scrape and add")
    dataset_name: Optional[str] = Field(default=None, description="Dataset name")


class AddURLsRequest(BaseModel):
    """Request model for adding multiple URLs."""
    urls: List[str] = Field(..., description="List of URLs to add")
    dataset_name: Optional[str] = Field(default=None, description="Dataset name")


class RemoveFileRequest(BaseModel):
    """Request model for removing a file."""
    file_path: str = Field(..., description="Path to the file to remove")


class RemoveURLRequest(BaseModel):
    """Request model for removing a URL."""
    url: str = Field(..., description="URL to remove")


class DataOperationResponse(BaseModel):
    """Response model for data operations."""
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Operation message")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Additional data")


class DataStatusResponse(BaseModel):
    """Response model for data status."""
    files_registered: int = Field(..., description="Number of registered files")
    urls_registered: int = Field(..., description="Number of registered URLs")
    missing_files: int = Field(..., description="Number of missing files")
    dataset_name: str = Field(..., description="Dataset name")


class DataItemResponse(BaseModel):
    """Response model for a single data item."""
    path: str = Field(..., description="File path or URL")
    name: str = Field(..., description="File name or URL")
    type: str = Field(..., description="File type or 'url'")
    added_at: str = Field(..., description="ISO timestamp when added")
    dataset: str = Field(..., description="Dataset name")

class DataListResponse(BaseModel):
    """Response model for listing data."""
    files: List[DataItemResponse] = Field(..., description="Registered files")
    urls: List[DataItemResponse] = Field(..., description="Registered URLs")
    total_files: int = Field(..., description="Total number of files")
    total_urls: int = Field(..., description="Total number of URLs")


# ============================================
# USER MANAGEMENT MODELS
# ============================================

class UserCreate(BaseModel):
    """Request model for creating a user."""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")
    is_superuser: Optional[bool] = Field(default=False, description="Is superuser")


class UserResponse(BaseModel):
    """Response model for user information."""
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    is_superuser: bool = Field(..., description="Is superuser")


# ============================================
# DATASET MANAGEMENT MODELS
# ============================================

class CreateDatasetRequest(BaseModel):
    """Request model for creating a dataset."""
    dataset_name: str = Field(..., description="Dataset name")
    user_email: Optional[str] = Field(default=None, description="User email (defaults to admin)")


class DatasetResponse(BaseModel):
    """Response model for dataset information."""
    id: str = Field(..., description="Dataset ID")
    name: str = Field(..., description="Dataset name")


# ============================================
# SYSTEM MODELS
# ============================================

class MessageResponse(BaseModel):
    """Generic message response."""
    message: str = Field(..., description="Response message")
    success: bool = Field(..., description="Operation success status")

class StatusResponse(BaseModel):
    """System status response."""
    status: str = Field(..., description="System status")
    files_count: int = Field(..., description="Number of registered files")
    urls_count: int = Field(..., description="Number of registered URLs")
    dataset: str = Field(..., description="Default dataset name")
    databases: Dict[str, str] = Field(..., description="Database configuration")


# ============================================
# HEALTH CHECK MODELS
# ============================================

class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.now)
