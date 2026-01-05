"""
Registry for tracking added files and URLs.
Enables proper removal of data from databases.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

REGISTRY_FILE = "data_registry.json"

def load_registry() -> dict:
    """Load the data registry from file."""
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, "r") as f:
            return json.load(f)
    return {"files": {}, "urls": {}}

def save_registry(registry: dict):
    """Save the data registry to file."""
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=2, default=str)

def register_file(file_path: str, dataset: str) -> dict:
    """Register a file in the registry."""
    registry = load_registry()
    path = Path(file_path)
    abs_path = str(path.absolute())
    
    registry["files"][abs_path] = {
        "name": path.name,
        "type": path.suffix.lower(),
        "added_at": datetime.now().isoformat(),
        "dataset": dataset
    }
    save_registry(registry)
    return registry["files"][abs_path]

def register_url(url: str, dataset: str) -> dict:
    """Register a URL in the registry."""
    registry = load_registry()
    
    registry["urls"][url] = {
        "added_at": datetime.now().isoformat(),
        "dataset": dataset
    }
    save_registry(registry)
    return registry["urls"][url]

def unregister_file(file_path: str) -> bool:
    """Remove a file from the registry."""
    registry = load_registry()
    abs_path = str(Path(file_path).absolute())
    
    if abs_path in registry["files"]:
        del registry["files"][abs_path]
        save_registry(registry)
        return True
    return False

def unregister_url(url: str) -> bool:
    """Remove a URL from the registry."""
    registry = load_registry()
    
    if url in registry["urls"]:
        del registry["urls"][url]
        save_registry(registry)
        return True
    return False

def get_all_files() -> Dict[str, dict]:
    """Get all registered files."""
    return load_registry()["files"]

def get_all_urls() -> Dict[str, dict]:
    """Get all registered URLs."""
    return load_registry()["urls"]

def is_file_registered(file_path: str) -> bool:
    """Check if a file is already registered."""
    registry = load_registry()
    abs_path = str(Path(file_path).absolute())
    return abs_path in registry["files"]

def is_url_registered(url: str) -> bool:
    """Check if a URL is already registered."""
    registry = load_registry()
    return url in registry["urls"]

def clear_registry():
    """Clear all entries from the registry."""
    save_registry({"files": {}, "urls": {}})
