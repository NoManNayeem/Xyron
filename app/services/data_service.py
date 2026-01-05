"""
Data management service for adding/removing files and URLs.
"""

import cognee
import json
import os
from pathlib import Path
from typing import List, Optional, Tuple
from config import get_settings, configure_databases
from app.utils.registry import (
    register_file, register_url, unregister_file, unregister_url,
    get_all_files, get_all_urls, is_file_registered, is_url_registered,
    load_registry, clear_registry
)

settings = get_settings()

async def add_file(file_path: str, dataset_name: Optional[str] = None) -> Tuple[bool, str]:
    """Add a single file to the dataset."""
    configure_databases()
    dataset = dataset_name or settings.DATASET_NAME
    
    path = Path(file_path)
    if not path.exists():
        return False, f"File not found: {file_path}"
    
    abs_path = str(path.absolute())
    
    if is_file_registered(abs_path):
        return False, f"File already added: {path.name}"
    
    try:
        await cognee.add(abs_path, dataset_name=dataset)
        register_file(abs_path, dataset)
        return True, f"File added: {path.name}"
    except Exception as e:
        return False, f"Failed to add {path.name}: {str(e)}"

async def add_files_from_directory(
    directory: str = None, 
    dataset_name: Optional[str] = None
) -> Tuple[int, List[str]]:
    """Add all supported files from a directory."""
    configure_databases()
    
    data_dir = directory or settings.DATA_FILES_DIR
    dataset = dataset_name or settings.DATASET_NAME
    
    data_path = Path(data_dir)
    if not data_path.exists():
        data_path.mkdir(parents=True, exist_ok=True)
        return 0, [f"Created directory: {data_dir}"]
    
    extensions = [".pdf", ".docx", ".txt", ".md", ".csv", ".json"]
    files = [f for f in data_path.iterdir() if f.suffix.lower() in extensions]
    
    if not files:
        return 0, [f"No supported files in {data_dir}"]
    
    added = 0
    messages = []
    
    for file_path in files:
        success, msg = await add_file(str(file_path), dataset)
        messages.append(msg)
        if success:
            added += 1
    
    return added, messages

async def add_url(url: str, dataset_name: Optional[str] = None) -> Tuple[bool, str]:
    """Add a single URL to the dataset."""
    configure_databases()
    dataset = dataset_name or settings.DATASET_NAME
    
    if is_url_registered(url):
        return False, f"URL already added: {url}"
    
    try:
        await cognee.add(url, dataset_name=dataset)
        register_url(url, dataset)
        return True, f"URL added: {url}"
    except Exception as e:
        return False, f"Failed to add URL: {str(e)}"

async def add_urls_from_file(
    urls_file: str = None, 
    dataset_name: Optional[str] = None
) -> Tuple[int, List[str]]:
    """Add all URLs from a JSON file."""
    configure_databases()
    
    file_path = urls_file or settings.URLS_FILE
    dataset = dataset_name or settings.DATASET_NAME
    
    if not os.path.exists(file_path):
        return 0, [f"URLs file not found: {file_path}"]
    
    with open(file_path, "r") as f:
        data = json.load(f)
    
    urls = data.get("urls", [])
    if not urls:
        return 0, ["No URLs found in file"]
    
    added = 0
    messages = []
    
    for url in urls:
        success, msg = await add_url(url, dataset)
        messages.append(msg)
        if success:
            added += 1
    
    return added, messages

async def add_text(text: str, dataset_name: Optional[str] = None) -> Tuple[bool, str]:
    """Add raw text to the dataset."""
    configure_databases()
    dataset = dataset_name or settings.DATASET_NAME
    
    try:
        await cognee.add(text, dataset_name=dataset)
        return True, "Text added successfully"
    except Exception as e:
        return False, f"Failed to add text: {str(e)}"

async def remove_file(file_path: str) -> Tuple[bool, str]:
    """Remove a file from the registry (requires rebuild)."""
    path = Path(file_path)
    abs_path = str(path.absolute())
    
    if unregister_file(abs_path):
        return True, f"File removed from registry: {path.name}. Run rebuild to update knowledge graph."
    return False, f"File not in registry: {file_path}"

async def remove_url(url: str) -> Tuple[bool, str]:
    """Remove a URL from the registry (requires rebuild)."""
    if unregister_url(url):
        return True, f"URL removed from registry. Run rebuild to update knowledge graph."
    return False, f"URL not in registry: {url}"

async def build_knowledge_graph(dataset_name: Optional[str] = None) -> Tuple[bool, str]:
    """Build the knowledge graph from all added data."""
    configure_databases()
    dataset = dataset_name or settings.DATASET_NAME
    
    try:
        await cognee.cognify(datasets=[dataset])
        return True, "Knowledge graph built successfully"
    except Exception as e:
        return False, f"Failed to build knowledge graph: {str(e)}"

async def rebuild_from_registry(dataset_name: Optional[str] = None) -> Tuple[bool, List[str]]:
    """Rebuild the entire knowledge graph from registry."""
    configure_databases()
    dataset = dataset_name or settings.DATASET_NAME
    
    messages = ["Starting rebuild..."]
    
    try:
        # Reset data
        await cognee.prune.prune_data()
        await cognee.prune.prune_system(metadata=True)
        messages.append("Data reset complete")
        
        registry = load_registry()
        
        # Re-add files
        for file_path, info in registry["files"].items():
            if os.path.exists(file_path):
                try:
                    await cognee.add(file_path, dataset_name=dataset)
                    messages.append(f"Re-added: {info['name']}")
                except Exception as e:
                    messages.append(f"Failed to re-add {info['name']}: {str(e)}")
            else:
                messages.append(f"File missing: {info['name']}")
        
        # Re-add URLs
        for url, info in registry["urls"].items():
            try:
                await cognee.add(url, dataset_name=dataset)
                messages.append(f"Re-added: {url}")
            except Exception as e:
                messages.append(f"Failed to re-add URL: {str(e)}")
        
        # Build knowledge graph
        await cognee.cognify(datasets=[dataset])
        messages.append("Knowledge graph rebuilt successfully")
        
        return True, messages
    except Exception as e:
        messages.append(f"Rebuild failed: {str(e)}")
        return False, messages

async def reset_all() -> Tuple[bool, str]:
    """Reset everything - remove all data."""
    configure_databases()
    
    try:
        await cognee.prune.prune_data()
        await cognee.prune.prune_system(metadata=True)
        clear_registry()
        return True, "All data reset successfully"
    except Exception as e:
        return False, f"Reset failed: {str(e)}"

def get_data_list() -> dict:
    """Get all registered data."""
    files = get_all_files()
    urls = get_all_urls()
    
    return {
        "files": [
            {
                "path": path,
                "name": info["name"],
                "type": info["type"],
                "added_at": info["added_at"],
                "dataset": info["dataset"]
            }
            for path, info in files.items()
        ],
        "urls": [
            {
                "path": url,
                "name": url,
                "type": "url",
                "added_at": info["added_at"],
                "dataset": info["dataset"]
            }
            for url, info in urls.items()
        ],
        "total_files": len(files),
        "total_urls": len(urls)
    }
